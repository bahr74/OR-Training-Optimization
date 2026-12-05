"""Generate synthetic SLSQP labels, train small surrogates and audit held-out use."""

import argparse
import csv
from pathlib import Path
import hashlib
import importlib.metadata
import json
import platform
from statistics import median
from time import perf_counter
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from src.bonus.ai_surrogate import (FEATURES,SEED,generate_dataset,configuration_from_features,
    configuration_features,split_scenarios,train_models,repair_schedule,evaluate_predictions,save_bundle)
from src.bonus.common import solve_nominal,evaluate_schedule

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data/processed/bonus'
TABLES=ROOT/'results/tables/bonus'
FIGURES=ROOT/'results/figures/bonus'
MODEL=ROOT/'results/models/bonus/surrogate.joblib'
LOAD_COLUMNS=[f'load_day_{day:03d}' for day in range(1,129)]


def dataset_frame(dataset):
    """Keep input caps distinct from teacher output peaks; reject name collisions."""
    frame=pd.concat([pd.DataFrame(dataset['metadata']),
                     pd.DataFrame(dataset['features'],columns=FEATURES),
                     pd.DataFrame(dataset['targets'],columns=LOAD_COLUMNS)],axis=1)
    if not frame.columns.is_unique:
        raise ValueError('synthetic dataset has duplicate input/target metadata names')
    return frame


def generate_and_save(count, seed):
    """Save auditable complete scenarios, including all 128 effective labels."""
    pilot=generate_dataset(min(12,count),seed+1)
    print(f'Pilot: {len(pilot["targets"])}/{pilot["attempted"]} valid, {pilot["runtime_seconds"]:.2f}s',flush=True)
    dataset=generate_dataset(count,seed)
    frame=dataset_frame(dataset)
    frame.to_csv(DATA/'synthetic_scenarios.csv',index=False,float_format='%.17g')
    pd.DataFrame(dataset['rejected'],columns=['sample_id','base_athlete','solver_status',
               'iterations','solver_runtime_seconds']).to_csv(DATA/'rejected_scenarios.csv',index=False)
    manifest={'schema_version':2,'seed':seed,'attempted':count,'valid':len(frame),'rejected':len(dataset['rejected']),
        'input_feature_provenance':'configuration values only; teacher outputs use teacher_ prefix',
        'generation_seconds':dataset['runtime_seconds'],
        'pilot':{'attempted':pilot['attempted'],'valid':len(pilot['targets']),
                 'seconds':pilot['runtime_seconds']},
        'source':'synthetic optimization scenarios; no athlete measurements',
        'horizon_days':128,'effective_targets_per_scenario':128,
        'features':FEATURES,'fixed_schema':'zero state, bounds 0..100, weekly recovery',
        'hypothetical_ranges':{'base_athletes':['athlete_1','athlete_2'],
            'tau1_tau2_multiplier':[.85,1.15],'k1_k2_multiplier':[.9,1.1],
            'A_log_uniform':[.00015,.0006],'fatigue_fraction_of_scenario_equilibrium':[.55,.95],
            'recovery_max_load':[10,30],'daily_change':[15,40]},
        'sampling':'seeded eight-dimensional Latin hypercube, alternating base athlete',
        'dataset_sha256':hashlib.sha256((DATA/'synthetic_scenarios.csv').read_bytes()).hexdigest(),
        'teacher_source_sha256':hashlib.sha256((ROOT/'src/improvement.py').read_bytes()).hexdigest()}
    (DATA/'dataset_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    print(f'Synthetic labels: {len(frame)}/{count} valid',flush=True)


def benchmark(config, target, bundle, sample_id, split, repetitions):
    """Same machine and settings; alternating cold/warm order; include AI costs."""
    feature=configuration_features(config).reshape(1,-1)
    rows=[]
    for family,model in bundle['models'].items():
        start=perf_counter();prediction=model.predict(feature)[0];prediction_seconds=perf_counter()-start
        rows.append({'sample_id':sample_id,'split':split,'method':family+'_raw',
                     'prediction_seconds':prediction_seconds,**evaluate_predictions(config,target,prediction)})
    neural=bundle['models']['mlp']
    prediction=neural.predict(feature)[0]
    start=perf_counter(); repaired=repair_schedule(config,prediction);repair_seconds=perf_counter()-start
    rows.append({'sample_id':sample_id,'split':split,'method':'mlp_L1_repaired',
                 'repair_seconds':repair_seconds,**evaluate_predictions(config,target,repaired)})
    trials=[]; final_cold=final_warm=None
    for repetition in range(repetitions):
        for mode in (['cold','warm'] if repetition%2==0 else ['warm','cold']):
            start=perf_counter()
            if mode=='cold':
                result=solve_nominal(config)
                final_cold=result
            else:
                # Include feature construction, inference, LP repair and core SLSQP.
                guess=neural.predict(configuration_features(config).reshape(1,-1))[0]
                guess=repair_schedule(config,guess)
                result=solve_nominal(config,guess)
                final_warm=result
            trials.append({'sample_id':sample_id,'split':split,'repetition':repetition,
                           'mode':mode,'seconds':perf_counter()-start,'iterations':result['iterations'],
                           'converged':result['converged'],'status':result['status'],
                           'initialization':result['diagnostics']['initialization']})
    for mode,result in [('cold',final_cold),('warm',final_warm)]:
        item={'sample_id':sample_id,'split':split,'method':'SLSQP_'+mode,
              'converged':result['converged'],'status':result['status'],
              'end_to_end_seconds':median(t['seconds'] for t in trials if t['mode']==mode),
              'iterations_median':median(t['iterations'] for t in trials if t['mode']==mode)}
        if result['trajectory'] is not None:
            item.update(evaluate_predictions(config,target,result['trajectory']['training_load'][:-1]))
        rows.append(item)
    return rows,trials


def train_and_evaluate(seed,repetitions):
    from threadpoolctl import threadpool_limits
    dataset_manifest=json.loads((DATA/'dataset_manifest.json').read_text(encoding='utf-8'))
    if hashlib.sha256((DATA/'synthetic_scenarios.csv').read_bytes()).hexdigest()!=dataset_manifest['dataset_sha256']:
        raise ValueError('synthetic dataset differs from its recorded fingerprint')
    with (DATA/'synthetic_scenarios.csv').open(newline='',encoding='utf-8') as file:
        header=next(csv.reader(file))
    if len(header)!=len(set(header)):
        raise ValueError('synthetic CSV contains duplicate column names; regenerate it')
    frame=pd.read_csv(DATA/'synthetic_scenarios.csv')
    features=frame[FEATURES].to_numpy();targets=frame[LOAD_COLUMNS].to_numpy()
    splits=split_scenarios(len(frame),seed)
    split_rows=[{'sample_id':frame.iloc[i].sample_id,'split':name,'row_index':int(i)}
                for name,indices in splits.items() for i in indices]
    pd.DataFrame(split_rows).to_csv(TABLES/'ai_scenario_split.csv',index=False)
    with threadpool_limits(limits=1):
        bundle=train_models(features,targets,splits,seed)
        rows,trials=[],[]
        for i in splits['test']:
            config=configuration_from_features(features[i])
            values,times=benchmark(config,targets[i],bundle,frame.iloc[i].sample_id,'test',repetitions)
            rows.extend(values);trials.extend(times)
        ood=generate_dataset(8,seed+99,out_of_distribution=True)
        dataset_frame(ood).to_csv(DATA/'ood_scenarios.csv',index=False,float_format='%.17g')
        for i,config in enumerate(ood['configs']):
            values,times=benchmark(config,ood['targets'][i],bundle,ood['metadata'][i]['sample_id'],'OOD',repetitions)
            rows.extend(values);trials.extend(times)
    evaluation=pd.DataFrame(rows);timings=pd.DataFrame(trials)
    evaluation.to_csv(TABLES/'ai_evaluation.csv',index=False)
    timings.to_csv(TABLES/'ai_timing_trials.csv',index=False)
    candidates=pd.DataFrame([{**r,'warnings':'; '.join(r['warnings'])} for r in bundle['candidates']])
    candidates.to_csv(TABLES/'ai_validation_candidates.csv',index=False)
    aggregates=[]
    for (split,method),group in evaluation.groupby(['split','method']):
        row={'split':split,'method':method,'scenarios':len(group),
             'feasible_fraction':float(group.feasible.fillna(False).mean())}
        for key in ['load_mae_pp','load_rmse_pp','performance_error','peak_fatigue_error','objective_gap',
                    'max_fatigue_violation','max_recovery_violation','max_daily_load_change_violation',
                    'prediction_seconds','repair_seconds','end_to_end_seconds','iterations_median']:
            if key in group:
                row[key+'_mean']=float(group[key].mean()) if group[key].notna().any() else None
                if key.startswith('max_'):
                    row[key+'_maximum']=float(group[key].max())
        aggregates.append(row)
    pd.DataFrame(aggregates).to_csv(TABLES/'ai_summary.csv',index=False)
    digest=save_bundle(bundle,MODEL)
    model_manifest={'seed':seed,'python':platform.python_version(),
        'versions':{p:importlib.metadata.version(p) for p in
                    ['numpy','scipy','scikit-learn','joblib','threadpoolctl']},
        'split_counts':{k:len(v) for k,v in splits.items()},
        'preprocessing':'input StandardScaler fitted on training scenarios only',
        'output_link':'100*sigmoid(6*latent); label logits use probabilities clipped to [1e-4,1-1e-4]',
        'selected':bundle['selected'],'candidates':bundle['candidates'],
        'model_path':'results/models/bonus/surrogate.joblib','model_sha256':digest,
        'trusted_local_serialization_only':True,'timing_repetitions':repetitions,
        'timing_policy':'one BLAS thread; alternating cold/warm; warm includes features, inference, LP repair and solve',
        'OOD':{'attempted':ood['attempted'],'accepted':len(ood['targets']),
               'rejected':len(ood['rejected']),'parameter_multipliers':[1.25,1.35]},
        'dataset_sha256':hashlib.sha256((DATA/'synthetic_scenarios.csv').read_bytes()).hexdigest(),
        'training_source_hashes':{name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
             for name in ['src/bonus/ai_surrogate.py','src/bonus/common.py',
                          'scripts/train_surrogate.py','src/improvement.py','src/model.py']},
        'test_used_for_model_selection':False,'retained_failed_timing_trials':int((~timings.converged).sum())}
    (TABLES/'ai_manifest.json').write_text(json.dumps(model_manifest,indent=2),encoding='utf-8')
    # Fixed first test scenario, selected without looking at its prediction quality.
    i=int(splits['test'][0]);config=configuration_from_features(features[i]);target=targets[i]
    prediction=bundle['models']['mlp'].predict(features[i:i+1])[0]
    repaired=repair_schedule(config,prediction)
    fig,axes=plt.subplots(3,1,figsize=(10,8),layout='constrained')
    for label,load in [('SLSQP teacher',target),('Raw bounded-link MLP',prediction),('LP repaired MLP',repaired)]:
        tr,_=evaluate_schedule(config,load)
        axes[0].step(tr['time'],tr['training_load'],where='post',label=label)
        axes[1].plot(tr['time'],tr['fatigue'],label=label);axes[2].plot(tr['time'],tr['performance'],label=label)
    axes[0].set(ylabel='Load (%)');axes[1].set(ylabel='Fatigue (a.u.)')
    axes[2].set(xlabel='Day',ylabel='Performance (a.u.)')
    axes[0].legend();fig.suptitle(f'Held-out synthetic scenario: {frame.iloc[i].sample_id}')
    for suffix in ['png','svg']:fig.savefig(FIGURES/f'ai_prediction_example.{suffix}',dpi=180,bbox_inches='tight')
    plt.close(fig)
    summary=pd.DataFrame(aggregates);test=summary[summary.split=='test'].set_index('method')
    fig,axes=plt.subplots(1,2,figsize=(11,4.5),layout='constrained')
    axes[0].bar(['Ridge raw','MLP raw','MLP repaired'],
                [test.loc[m,'load_mae_pp_mean'] for m in ['ridge_raw','mlp_raw','mlp_L1_repaired']])
    axes[0].set(ylabel='Mean schedule MAE (pp)')
    axes[1].bar(['Cold SLSQP','AI + repair + SLSQP'],
                [test.loc[m,'end_to_end_seconds_mean'] for m in ['SLSQP_cold','SLSQP_warm']])
    axes[1].set(ylabel='Mean per-scenario median runtime (s)')
    for suffix in ['png','svg']:fig.savefig(FIGURES/f'ai_accuracy_runtime.{suffix}',dpi=180,bbox_inches='tight')
    plt.close(fig)
    print(json.dumps(model_manifest['split_counts']),flush=True)
    print(test[['feasible_fraction','load_mae_pp_mean','end_to_end_seconds_mean','iterations_median_mean']].to_string(),flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--samples',type=int,default=180)
    parser.add_argument('--seed',type=int,default=SEED)
    parser.add_argument('--generate-only',action='store_true')
    parser.add_argument('--reuse-dataset',action='store_true')
    parser.add_argument('--timing-repetitions',type=int,default=3)
    args=parser.parse_args()
    if args.timing_repetitions<1:raise ValueError('timing repetitions must be positive')
    for p in [DATA,TABLES,FIGURES]:p.mkdir(parents=True,exist_ok=True)
    if not args.reuse_dataset:generate_and_save(args.samples,args.seed)
    if not args.generate_only:train_and_evaluate(args.seed,args.timing_repetitions)


if __name__=='__main__':main()
