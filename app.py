"""Local research dashboard. Launch: python -m streamlit run app.py"""

from copy import deepcopy
import json
from pathlib import Path
from time import perf_counter
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st
from src.baseline import traditional_training_load, solve_fbsm
from src.bonus.common import default_configuration, solve_nominal, evaluate_schedule, feasible
from src.bonus.multi_objective import pareto_frontier
from src.bonus.robust import solve_robust, recovery_scenarios, evaluate_scenarios
from src.bonus.rolling_horizon import execute_training
from src.bonus.ai_surrogate import configuration_features, load_bundle, repair_schedule

ROOT=Path(__file__).resolve().parent
METHODS=['Traditional training','Original FBSM','Constrained SLSQP','Multi-objective LP',
         'Robust SLSQP','Rolling horizon','AI raw prediction','AI-assisted SLSQP']


@st.cache_resource
def local_surrogate(model_digest):
    manifest_path=ROOT/'results/tables/bonus/ai_manifest.json'
    if not manifest_path.exists():
        raise ValueError('Train the local surrogate first: python -m scripts.train_surrogate')
    manifest=json.loads(manifest_path.read_text(encoding='utf-8'))
    return load_bundle(ROOT/manifest['model_path'],model_digest)


@st.cache_data(show_spinner=False,max_entries=8)
def run_method(config,method,disturbance='None',model_digest=None):
    """Explicit-run backend; compare only outcomes with stated objective meanings."""
    start=perf_counter();extra={};comparison=[]
    if method=='Traditional training':
        trajectory,metrics=evaluate_schedule(config,traditional_training_load(config['time'])[:-1])
        result={'trajectory':trajectory,'metrics':metrics,'converged':True,'status':'prescribed_schedule'}
        extra['note']='Prescribed paper schedule; selected extra constraints are evaluated, not enforced.'
    elif method=='Original FBSM':
        original={k:v for k,v in config.items() if k!='constraints'}
        result=solve_fbsm(**original,options={'initial_control':50.,'relaxation':.5,'tolerance':1e-6,'max_iterations':500})
        if result['trajectory'] is not None:
            _,result['metrics']=evaluate_schedule(config,result['trajectory']['training_load'][:-1])
        extra['note']='Original effort-penalized problem; extra restrictions are evaluated, not enforced.'
    elif method=='Constrained SLSQP':
        result=solve_nominal(config)
    elif method=='Multi-objective LP':
        frontier=pareto_frontier(config,np.linspace(0,config['constraints']['max_fatigue'],25))
        for i,row in enumerate(frontier['results']):
            comparison.append({'ceiling':row['fatigue_ceiling'],'status':row['status'],
                'nondominated':i in frontier['frontier_indices'],
                'performance':row.get('metrics',{}).get('final_performance'),
                'peak_fatigue':row.get('metrics',{}).get('max_fatigue')})
        if not frontier['selected']:
            raise ValueError('No feasible fatigue-ceiling configuration was found.')
        result=frontier['results'][frontier['selected']['balanced']]
        extra['pareto']=comparison
        extra['selected_ceiling']=result['fatigue_ceiling']
        extra['note']='LP maximizes pure terminal performance. J is an additional reporting metric. Balanced = nearest normalized sampled ideal; preference dependent.'
    elif method=='Robust SLSQP':
        scenarios=recovery_scenarios(config['parameters']);result=solve_robust(config,scenarios)
        nominal=solve_nominal(config)
        for label,candidate in [('Nominal',nominal),('Robust',result)]:
            if candidate['trajectory'] is None:continue
            for row in evaluate_scenarios(config,candidate['trajectory']['training_load'][:-1],scenarios):
                comparison.append({'method':label,'scenario':row['scenario'],'feasible':row['feasible'],
                    **{key:row['metrics'][key] for key in ['final_performance','objective_value','max_fatigue']}})
        extra['robust_summary']=[{'method':label,
            'worst_J':min(r['objective_value'] for r in comparison if r['method']==label),
            'worst_performance':min(r['final_performance'] for r in comparison if r['method']==label),
            'maximum_fatigue':max(r['max_fatigue'] for r in comparison if r['method']==label),
            'feasible_all':all(r['feasible'] for r in comparison if r['method']==label)}
            for label in ['Nominal','Robust'] if any(r['method']==label for r in comparison)]
        extra['note']='One common robust schedule; hypothetical tau2 factors 0.8, 1, 1.2 and one fixed absolute fatigue ceiling.'
    elif method=='Rolling horizon':
        n=len(config['time'])-1;first=max(1,n//3);second=max(1,2*n//3)
        rules={'None':{},'Missed day':{first:{'factor':0.}},
               'Unexpected workload':{second:{'actual':95.}},
               'Multiple events':{first:{'factor':0.},second:{'offset':15.}}}[disturbance]
        result=execute_training(config,rules,True);fixed=execute_training(config,rules,False)
        for label,candidate in [('Fixed',fixed),('Adaptive',result)]:
            comparison.append({'method':label,'complete':candidate['complete'],'status':candidate['status'],
                'executed_days':candidate.get('executed_days',0),
                'terminal_performance':candidate.get('terminal_performance'),
                'full_horizon_objective':candidate.get('full_horizon_objective'),
                'executed_feasible':candidate.get('executed_feasible')})
        extra.update(execution=result.get('daily',[]),events=result.get('events',[]),
                     note='Same disturbance rules for both methods; adaptive plans never see future events. Failed replanning stops execution without relaxing constraints.')
    elif method in ['AI raw prediction','AI-assisted SLSQP']:
        if model_digest is None:
            path=ROOT/'results/tables/bonus/ai_manifest.json'
            if not path.exists():raise ValueError('Train the local surrogate first: python -m scripts.train_surrogate')
            model_digest=json.loads(path.read_text(encoding='utf-8'))['model_sha256']
        bundle=local_surrogate(model_digest);features=configuration_features(config).reshape(1,-1)
        prediction=bundle['models']['mlp'].predict(features)[0]
        trajectory,metrics=evaluate_schedule(config,prediction)
        raw={'trajectory':trajectory,'metrics':metrics,'converged':True,'status':'raw_surrogate_prediction'}
        outside=bool(np.any(features<bundle['training_min']) or np.any(features>bundle['training_max']))
        repaired=repair_schedule(config,prediction)
        _,repaired_metrics=evaluate_schedule(config,repaired)
        exact=solve_nominal(config)
        result=raw if method=='AI raw prediction' else solve_nominal(config,repaired)
        if not exact['converged'] or result.get('metrics') is None:
            raise RuntimeError('Numerical comparison or AI-assisted optimization failed; no accepted comparison is available.')
        for label,candidate in [('Raw MLP',raw),('LP repaired',{'metrics':repaired_metrics}),('Numerical SLSQP',exact),('Selected result',result)]:
            comparison.append({'method':label,'feasible':feasible(candidate['metrics']),
                **{key:candidate['metrics'][key] for key in ['final_performance','max_fatigue','objective_value']}})
        extra.update(outside_training_box=outside,
            schedule_comparison={'day':list(range(1,129)),'Raw MLP':prediction,
                                 'LP repaired':repaired,'SLSQP':exact['trajectory']['training_load'][:-1]},
            note='Synthetic optimizer surrogate with a bounded output link. Raw scheduling feasibility is checked separately; AI-assisted output includes LP repair and final numerical optimization.')
    else:
        raise ValueError('Unsupported method')
    return {'result':result,'comparison':comparison,'extra':extra,'seconds':perf_counter()-start}


def main():
    st.set_page_config(page_title='Training optimization research',layout='wide')
    st.title('Training optimization research')
    st.caption('Simulation-based OR demonstration. No physiological validation or clinical exercise prescription.')
    athlete=st.sidebar.selectbox('Athlete',['athlete_1','athlete_2'])
    with st.sidebar.form('configuration'):
        config=default_configuration(athlete)
        method=st.selectbox('Method',METHODS,index=2)
        horizon=st.number_input('Training horizon (days)',min_value=1,max_value=180,value=128,step=1)
        for key in ['tau1','tau2','k1','k2']:
            config['parameters'][key]=st.number_input(key,min_value=.01,value=float(config['parameters'][key]))
        lower=st.number_input('Minimum load (%)',min_value=0.,max_value=100.,value=0.)
        upper=st.number_input('Maximum load (%)',min_value=0.,max_value=100.,value=100.)
        config['objective']['A']=st.number_input('Effort penalty A',min_value=.000001,value=.0003,format='%.6f')
        config['constraints']['max_fatigue']=st.number_input('Absolute fatigue ceiling (a.u.)',min_value=0.,value=float(config['constraints']['max_fatigue']))
        recovery=st.checkbox('Weekly recovery restriction',value=True)
        recovery_limit=st.number_input('Recovery maximum load (%)',min_value=0.,max_value=100.,value=20.)
        config['constraints']['max_daily_load_change']=st.number_input('Maximum daily change (pp)',min_value=0.,max_value=100.,value=30.)
        disturbance=st.selectbox('Rolling disturbance',['None','Missed day','Unexpected workload','Multiple events'])
        run=st.form_submit_button('Run analysis')
    config['time']=np.arange(int(horizon)+1,dtype=float)
    config['bounds']={'lower':lower,'upper':upper}
    days=list(range(7,int(horizon)+1,7))
    config['constraints'].pop('recovery_days',None);config['constraints'].pop('recovery_max_load',None)
    if recovery and days:config['constraints'].update(recovery_days=days,recovery_max_load=recovery_limit)
    if run:
        try:
            if lower>upper:raise ValueError('Minimum load must not exceed maximum load.')
            if method=='Traditional training' and horizon!=128:
                raise ValueError('The source traditional schedule requires exactly 128 days.')
            digest=None
            if method.startswith('AI'):
                manifest_path=ROOT/'results/tables/bonus/ai_manifest.json'
                if not manifest_path.exists():raise ValueError('Train the local surrogate first: python -m scripts.train_surrogate')
                digest=json.loads(manifest_path.read_text(encoding='utf-8'))['model_sha256']
            with st.spinner('Running selected research method...'):
                st.session_state['analysis']=run_method(config,method,disturbance,digest)
            st.session_state['selected_method']=method
        except (ValueError,RuntimeError,FileNotFoundError) as exc:
            st.session_state.pop('analysis',None);st.error(str(exc))
    if 'analysis' not in st.session_state:
        st.info('Choose a method and run analysis. AI modes require the locally trained model.')
        return
    output=st.session_state['analysis'];result=output['result'];extra=output['extra']
    st.subheader(st.session_state['selected_method'])
    if 'note' in extra:st.info(extra['note'])
    if 'selected_ceiling' in extra:
        st.write('Selected LP fatigue ceiling:',extra['selected_ceiling'],
                 '(the entered ceiling is the maximum of the frontier search range)')
    if extra.get('outside_training_box'):st.warning('This scenario is outside at least one fitted training-feature range; prediction quality is uncertain.')
    st.write('Status:',result['status'])
    if result.get('trajectory') is None:
        st.error('No accepted trajectory is available. Inspect the reported solver status.')
        return
    metrics=result['metrics'];complete=result.get('complete',True)
    if not complete:st.warning('Execution stopped early. Metrics below refer only to the executed prefix, not competition-day outcomes.')
    if result.get('converged') is False:st.warning('Solver did not meet its acceptance conditions.')
    columns=st.columns(4)
    for column,label,key in zip(columns,['Terminal performance' if complete else 'Last executed performance',
        'Peak modeled fatigue','Cumulative load (pp day)','Original J' if complete else 'Executed-prefix J'],
        ['final_performance','max_fatigue','cumulative_load','objective_value']):
        column.metric(label,f'{metrics[key]:.3f}')
    st.write('Training efficiency:',metrics['training_efficiency'],'| Scheduling feasible:',feasible(metrics))
    st.dataframe(pd.DataFrame([{k:metrics[k] for k in ['max_bound_violation','max_fatigue_violation',
                    'max_recovery_violation','max_daily_load_change_violation']}]))
    trajectory=result['trajectory'];fig,axes=plt.subplots(2,2,figsize=(11,7),layout='constrained')
    for ax,key,label in zip(axes.flat,['training_load','fitness','fatigue','performance'],
                            ['Load (%)','Fitness (a.u.)','Fatigue (a.u.)','Performance (a.u.)']):
        if key=='training_load':ax.step(trajectory['time'],trajectory[key],where='post')
        else:ax.plot(trajectory['time'],trajectory[key])
        ax.set(xlabel='Day',ylabel=label);ax.grid(alpha=.2)
    st.pyplot(fig);plt.close(fig)
    frame=pd.DataFrame({k:trajectory[k] for k in ['time','training_load','fitness','fatigue','performance']})
    st.download_button('Download selected trajectory CSV',frame.to_csv(index=False),'training_trajectory.csv','text/csv')
    if output['comparison']:
        comparison=pd.DataFrame(output['comparison']);st.dataframe(comparison)
        st.download_button('Download comparison CSV',comparison.to_csv(index=False),'comparison.csv','text/csv')
    if 'robust_summary' in extra:st.dataframe(pd.DataFrame(extra['robust_summary']))
    if 'pareto' in extra:
        data=pd.DataFrame(extra['pareto']);data=data[data.nondominated]
        st.scatter_chart(data,x='peak_fatigue',y='performance')
    if 'execution' in extra:
        execution=pd.DataFrame(extra['execution'])
        if not execution.empty:st.line_chart(execution.set_index('day')[['initial_plan','planned','actual']])
        st.dataframe(pd.DataFrame(extra['events']))
    if 'schedule_comparison' in extra:
        st.line_chart(pd.DataFrame(extra['schedule_comparison']).set_index('day'))


if __name__=='__main__':main()
