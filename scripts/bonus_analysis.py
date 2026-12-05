"""Run separate Pareto, robust and adaptive synthetic research experiments."""

import argparse
from copy import deepcopy
from pathlib import Path
import hashlib
import json
import platform
from time import perf_counter
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from src.bonus.common import default_configuration, solve_nominal
from src.bonus.multi_objective import pareto_frontier, solve_epsilon
from src.bonus.robust import solve_robust, recovery_scenarios, evaluate_scenarios
from src.bonus.rolling_horizon import execute_training

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT/'results/tables/bonus'
FIGURES = ROOT/'results/figures/bonus'


def save_figure(figure, name):
    FIGURES.mkdir(parents=True,exist_ok=True)
    figure.savefig(FIGURES/f'{name}.png',dpi=180,bbox_inches='tight')
    figure.savefig(FIGURES/f'{name}.svg',bbox_inches='tight')
    plt.close(figure)


def run_pareto():
    rows, schedules, probes = [], [], []
    for athlete in ['athlete_1','athlete_2']:
        config = default_configuration(athlete)
        equilibrium = config['parameters']['k2']*config['parameters']['tau2']*100
        frontier = pareto_frontier(config,np.linspace(0,equilibrium,25))
        selected = frontier['selected']
        for i,result in enumerate(frontier['results']):
            row = {'athlete':athlete,'ceiling_index':i,'ceiling':result['fatigue_ceiling'],
                   'status':result['status'],'nondominated':i in frontier['frontier_indices'],
                   'selection':';'.join(k for k,v in selected.items() if v==i)}
            if result['converged']:
                row.update(result['metrics'])
                row['lexicographic_performance_loss']=result['lexicographic_performance_loss']
            rows.append(row)
        fig,axes=plt.subplots(1,2,figsize=(12,4.5),layout='constrained')
        valid=[frontier['results'][i] for i in frontier['frontier_indices']]
        axes[0].plot([r['metrics']['max_fatigue'] for r in valid],
                     [r['metrics']['final_performance'] for r in valid],'o-',label='Nondominated LP sample')
        axes[0].set(xlabel='Actual peak modeled fatigue (a.u.)',ylabel='Terminal performance (a.u.)')
        for label,i in selected.items():
            r=frontier['results'][i]; trajectory=r['trajectory']
            axes[0].scatter(r['metrics']['max_fatigue'],r['metrics']['final_performance'],label=label)
            axes[1].step(trajectory['time'],trajectory['training_load'],where='post',label=label)
            for j in range(129):
                schedules.append({'athlete':athlete,'selection':label,'node':j,
                    **{field:float(trajectory[field][j]) for field in
                       ['time','training_load','fitness','fatigue','performance']}})
        axes[0].legend(fontsize=9);axes[1].legend(fontsize=9)
        axes[1].set(xlabel='Day',ylabel='Planned load (%)')
        fig.suptitle(f'{athlete}: pure-performance epsilon-constraint optimization')
        save_figure(fig,f'{athlete}_pareto')
        fig,axes=plt.subplots(2,1,figsize=(9,6),layout='constrained')
        for label,i in selected.items():
            tr=frontier['results'][i]['trajectory']
            axes[0].plot(tr['time'],tr['performance'],label=label)
            axes[1].plot(tr['time'],tr['fatigue'],label=label)
        axes[0].set(ylabel='Performance (a.u.)');axes[1].set(xlabel='Day',ylabel='Fatigue (a.u.)')
        axes[0].legend();save_figure(fig,f'{athlete}_pareto_states')
        # Explicit separate infeasibility probe, not mixed into the frontier.
        probe=deepcopy(config);probe['initial_state']['fatigue']=1.
        result=solve_epsilon(probe,0.)
        probes.append({'athlete':athlete,'initial_fatigue':1.,'fatigue_ceiling':0.,'status':result['status']})
    pd.DataFrame(rows).to_csv(TABLES/'pareto_summary.csv',index=False)
    pd.DataFrame(schedules).to_csv(TABLES/'pareto_selected_trajectories.csv',index=False)
    pd.DataFrame(probes).to_csv(TABLES/'pareto_infeasibility_probes.csv',index=False)
    return {'tested':len(rows),'accepted':sum(r['status']=='converged' for r in rows),
            'nondominated':sum(r['nondominated'] for r in rows),'infeasibility_probes':probes}


def run_robust():
    rows,summary,schedules,single_checks,perfect_information=[],[],[],[],[]
    for athlete in ['athlete_1','athlete_2']:
        config=default_configuration(athlete);scenarios=recovery_scenarios(config['parameters'])
        nominal=solve_nominal(config);robust=solve_robust(config,scenarios)
        single=solve_robust(config,[scenarios[0]])
        single_checks.append({'athlete':athlete,'converged':single['converged'],
            'objective_difference':single['metrics']['objective_value']-nominal['metrics']['objective_value'],
            'max_load_difference':float(np.max(abs(single['trajectory']['training_load']-nominal['trajectory']['training_load'])))})
        for scenario in scenarios:
            adjusted=deepcopy(config);adjusted['parameters']=scenario['parameters']
            reference=solve_nominal(adjusted)
            perfect_information.append({'athlete':athlete,'scenario':scenario['name'],
                'converged':reference['converged'],'objective_value':reference['metrics']['objective_value'],
                'max_load_difference_from_robust':float(np.max(abs(reference['trajectory']['training_load']-robust['trajectory']['training_load'])))})
        fig,axes=plt.subplots(1,2,figsize=(12,4.5),layout='constrained')
        for method,result in [('nominal',nominal),('robust',robust)]:
            if not result['converged']:
                raise RuntimeError(f'{athlete} {method} optimization failed: {result["status"]}')
            load=result['trajectory']['training_load'][:-1]
            outcomes=evaluate_scenarios(config,load,scenarios)
            for evaluation in outcomes:
                row={'athlete':athlete,'method':method,'parameter_scenario':evaluation['scenario'],
                     'feasible':evaluation['feasible'],**evaluation['metrics']}
                rows.append(row)
            summary.append({'athlete':athlete,'method':method,
                'nominal_objective':outcomes[0]['metrics']['objective_value'],
                'nominal_performance':outcomes[0]['metrics']['final_performance'],
                'worst_objective':min(r['metrics']['objective_value'] for r in outcomes),
                'worst_performance':min(r['metrics']['final_performance'] for r in outcomes),
                'maximum_fatigue_across_scenarios':max(r['metrics']['max_fatigue'] for r in outcomes),
                'feasible_all_scenarios':all(r['feasible'] for r in outcomes),
                'absolute_fatigue_ceiling':config['constraints']['max_fatigue']})
            axes[0].step(config['time'],np.r_[load,load[-1]],where='post',label=method)
            axes[1].plot([r['scenario'] for r in outcomes],
                         [r['metrics']['objective_value'] for r in outcomes],'o-',label=method)
            for i,q in enumerate(load):schedules.append({'athlete':athlete,'method':method,'day':i+1,'load':q})
        axes[0].set(xlabel='Day',ylabel='Common schedule load (%)');axes[1].set(ylabel='Original J (a.u.)')
        for ax in axes:ax.legend()
        fig.suptitle(f'{athlete}: hypothetical fatigue-time uncertainty +/-20%')
        save_figure(fig,f'{athlete}_robust')
    pd.DataFrame(rows).to_csv(TABLES/'robust_scenario_evaluation.csv',index=False)
    pd.DataFrame(summary).to_csv(TABLES/'robust_summary.csv',index=False)
    pd.DataFrame(schedules).to_csv(TABLES/'robust_schedules.csv',index=False)
    pd.DataFrame(single_checks).to_csv(TABLES/'robust_single_scenario_checks.csv',index=False)
    pd.DataFrame(perfect_information).to_csv(TABLES/'robust_perfect_information.csv',index=False)
    if any(not r['converged'] or abs(r['objective_difference'])>1e-5 or r['max_load_difference']>.05 for r in single_checks):
        raise RuntimeError('single-scenario robust equivalence check failed')
    return {'comparisons':summary,'single_scenario_checks':single_checks}


def run_rolling():
    cases={'none':{},'missed':{49:{'factor':0.}},'increased':{50:{'actual':95.}},
           'reduced':{75:{'factor':.5}},
           'multiple':{20:{'factor':.5},49:{'factor':0.},80:{'offset':15.}},
           'infeasible_boundary':{6:{'actual':95.}}}
    rows,daily,events=[],[],[]
    for athlete in ['athlete_1','athlete_2']:
        config=default_configuration(athlete)
        selected={}
        for case,rules in cases.items():
            for adaptive in [False,True]:
                result=execute_training(config,rules,adaptive)
                method='adaptive' if adaptive else 'fixed'
                row={'athlete':athlete,'disturbance':case,'method':method,
                     'complete':result['complete'],'status':result['status'],
                     'executed_days':result['executed_days'],
                     'terminal_performance':result['terminal_performance'],
                     'full_horizon_objective':result['full_horizon_objective'],
                     'executed_feasible':result['executed_feasible'],
                     'runtime_seconds':result['runtime_seconds'],
                     'infeasible_events':sum(not e['converged'] for e in result['events'])}
                row['violating_disturbed_days']=sum(d['violation_today'] and d['disturbed_today'] for d in result['daily'])
                row['violating_undisturbed_days']=sum(d['violation_today'] and not d['disturbed_today'] for d in result['daily'])
                row.update({'executed_'+k:v for k,v in result['metrics'].items()})
                rows.append(row)
                for entry in result['daily']:daily.append({'athlete':athlete,'disturbance':case,'method':method,**entry})
                for entry in result['events']:events.append({'athlete':athlete,'disturbance':case,'method':method,**entry})
                if case=='multiple':selected[method]=result
                if case=='none' and adaptive:
                    error=float(np.max(abs(result['trajectory']['training_load'][:-1]-result['initial_plan'])))
                    row['no_disturbance_max_plan_difference']=error
                    if not result['complete'] or error>.05:
                        raise RuntimeError('no-disturbance rolling agreement failed')
                print(f'{athlete} rolling {case} {method}: {result["status"]}',flush=True)
        fig,axes=plt.subplots(3,1,figsize=(10,8),layout='constrained')
        for method,result in selected.items():
            tr=result['trajectory'];t=tr['time']
            axes[0].step(t,tr['training_load'],where='post',label=method)
            axes[1].plot(t,tr['fatigue'],label=method);axes[2].plot(t,tr['performance'],label=method)
        axes[0].set(ylabel='Executed load (%)');axes[1].set(ylabel='Fatigue (a.u.)')
        axes[2].set(xlabel='Day',ylabel='Performance (a.u.)')
        for ax in axes:ax.legend()
        fig.suptitle(f'{athlete}: same unannounced disturbance rules for both methods')
        save_figure(fig,f'{athlete}_rolling')
    pd.DataFrame(rows).to_csv(TABLES/'rolling_summary.csv',index=False)
    pd.DataFrame(daily).to_csv(TABLES/'rolling_daily_execution.csv',index=False)
    pd.DataFrame(events).to_csv(TABLES/'rolling_reoptimization.csv',index=False)
    return {'runs':len(rows),'completed':sum(r['complete'] for r in rows),
            'stopped':sum(not r['complete'] for r in rows),'disturbances':cases}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--section',choices=['all','pareto','robust','rolling'],default='all')
    args=parser.parse_args();TABLES.mkdir(parents=True,exist_ok=True)
    plt.rcParams.update({'font.size':11,'axes.grid':True,'grid.alpha':.2,'svg.fonttype':'none'})
    from threadpoolctl import threadpool_limits
    start=perf_counter(); outcomes={}
    with threadpool_limits(limits=1):
        for name,function in [('pareto',run_pareto),('robust',run_robust),('rolling',run_rolling)]:
            if args.section in ['all',name]:
                outcomes[name]=function();print(name,'completed',flush=True)
    manifest={'seed':20261204,'python':platform.python_version(),'numpy':np.__version__,
              'horizon_days':128,'control':'exact/left, 128 effective decisions',
              'thread_limit':1,'hypothetical_uncertainty':True,
              'runtime_seconds':perf_counter()-start,'outcomes':outcomes,
              'bonus_source_hashes':{str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest()
                                    for p in sorted((ROOT/'src/bonus').glob('*.py'))}}
    (TABLES/f'{args.section}_analysis_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')


if __name__=='__main__':main()
