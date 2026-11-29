"""Reproduce Member 1 data audit and fixed-schedule experiments; no optimizer."""

from pathlib import Path
import importlib.metadata
import json
import platform
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from src.data_loader import load_workbook_data, reference_scenario, export_processed, source_hashes
from src.model import athlete_parameters, simulate

ZERO = {'fitness': 0., 'fatigue': 0., 'performance_offset': 0.}
SETTINGS = {'method':'exact','control':'left','time_unit':'day',
            'load_unit':'percent','state_unit':'arbitrary'}
METHODS = ['exact_left','exact_right','exact_linear', 'euler_left','euler_right',
           'rk4_left','rk4_right','rk4_linear', 'impulse_left','impulse_right',
           'exact_linear_next','rk4_linear_next']


def candidate(time, load, parameters, method):
    """Diagnostic numerical hypotheses. Shifted controls are explicitly derived."""
    t, load = np.asarray(time), np.asarray(load)
    if method.startswith('exact_'):
        control = method.split('_')[1]
        if method.endswith('_next'):
            load = np.r_[load[1:],load[-1]]
        return simulate(t, load, parameters, ZERO, {**SETTINGS,'control':control})
    output = {'time':t.copy(),'training_load':load.copy()}
    for name,tau,k in [('fitness',parameters['tau1'],parameters['k1']),
                       ('fatigue',parameters['tau2'],parameters['k2'])]:
        x = np.zeros(len(t))
        for i,h in enumerate(np.diff(t)):
            if method.endswith('_next'):
                q0,q1 = load[i+1],load[min(i+2,len(t)-1)]
            elif method.endswith('_left'):
                q0=q1=load[i]
            elif method.endswith('_right'):
                q0=q1=load[i+1]
            else:
                q0,q1 = load[i],load[i+1]
            if method.startswith('impulse'):
                x[i+1] = np.exp(-h/tau)*x[i]+k*h*q0
            elif method.startswith('euler'):
                x[i+1] = x[i]+h*(-x[i]/tau+k*q0)
            else:
                rhs = lambda value,q: -value/tau+k*q
                a = rhs(x[i],q0)
                b = rhs(x[i]+h*a/2,(q0+q1)/2)
                c = rhs(x[i]+h*b/2,(q0+q1)/2)
                d = rhs(x[i]+h*c,q1)
                x[i+1] = x[i]+h*(a+2*b+2*c+d)/6
        output[name] = x
    output['performance'] = output['fitness']-output['fatigue']
    return output


def errors(reference, computed):
    difference = np.asarray(computed)-np.asarray(reference)
    return {'mae':float(np.mean(abs(difference))),
            'rmse':float(np.sqrt(np.mean(difference**2))),
            'max_abs_error':float(np.max(abs(difference))),
            'terminal_error':float(difference[-1])}


def published_tables():
    """Transcribed source values; integer/decimal display precision is retained."""
    # sheet, table, alpha, beta, efficiency, displayed efficiency decimal places
    return [(1,'1',598,12390,.0483,4),(2,'1',866,8018,.1080,4),
            (3,'1',778,8362,.093,3),(4,'1',695,9168,.0758,4),
            (10,'2',917,10374,.0884,4),(11,'2',635,4640,.1368,4),
            (12,'2',598,12390,.0483,4),(13,'S1',2012,12390,.1624,4),
            (14,'S1',2080,10300,.2019,4),(15,'S1',2045,10400,.1966,4),
            (16,'S1',2013,10654,.1889,4),(17,'S2',866,8018,.1080,4),
            (18,'S2',433,12800,.034,3),(19,'S2',527,6500,.0811,4),
            (20,'S2',476,9550,.0498,4),(21,'S2',606,11150,.0544,4)]


def audit(data, catalog):
    records=[]
    for scenario in catalog:
        d=reference_scenario(data,scenario['scenario_id'])
        t=d.time_days.to_numpy(); load=d.training_load_pct.to_numpy()
        row={**scenario,'n_observations':len(d),'source_rows':f'{d.source_row.min()}:{d.source_row.max()}',
             'time_min_days':min(t),'time_max_days':max(t),'spacing_min_days':min(np.diff(t)),
             'spacing_max_days':max(np.diff(t)),'duplicate_times':int(d.time_days.duplicated().sum()),
             'duplicate_observations':int(d[['time_days','training_load_pct','performance','fitness','fatigue']].duplicated().sum()),
             'load_min_pct':min(load),'load_max_pct':max(load),
             'day0_load_pct':load[0], 'daily_sum_pct':sum(load),
             'left_integral_pct_day':float(np.dot(np.diff(t),load[:-1])),
             'right_integral_pct_day':float(np.dot(np.diff(t),load[1:])),
             'trapezoid_pct_day':float(np.trapezoid(load,t))}
        for field in ['training_load_pct','performance','fitness','fatigue']:
            row[field+'_missing']=int(d[field].isna().sum())
            row[field+'_initial']=None if pd.isna(d[field].iloc[0]) else float(d[field].iloc[0])
            row[field+'_terminal']=None if pd.isna(d[field].iloc[-1]) else float(d[field].iloc[-1])
        row['available_variables']=','.join(c for c in ['performance','fitness','fatigue','training_load_pct'] if d[c].notna().any())
        full=d[['fitness','fatigue','performance']].notna().all(axis=1)
        row['identity_max_abs_error']=float(abs(d.loc[full,'performance']-d.loc[full,'fitness']+d.loc[full,'fatigue']).max()) if full.any() else None
        lo=scenario['lower_bound_pct']
        row['max_lower_violation_after_day0_pct']=float(max(0,lo-min(load[1:]))) if lo is not None else None
        records.append(row)
    return pd.DataFrame(records)


def plot_scenario(d, scenario, primary, diagnostic, diagnostic_name, path):
    t=d.time_days.to_numpy()
    fig,axes=plt.subplots(3,2,figsize=(12,10),layout='constrained')
    for ax,field,label in zip(axes.flat,['training_load_pct','fitness','fatigue','performance'],
                             ['Training load (%)','Fitness (a.u.)','Fatigue (a.u.)','Performance (a.u.)']):
        if field=='training_load_pct':
            ax.step(t,d[field],where='pre',label='Workbook load; right hold',color='black',linewidth=1.2)
        else:
            if d[field].notna().all():
                ax.plot(t,d[field],label='Published simulation',color='black',linewidth=1.6)
            ax.plot(t,primary[field],label='Continuous exact; right hold',color='#1976b9',linestyle='--')
            ax.plot(t,diagnostic[field],label=diagnostic_name,color='#c05621',linestyle=':')
        ax.set(xlabel='Time (days)',ylabel=label)
        ax.grid(alpha=.2); ax.legend(fontsize=8)
    for ax,result,label in [(axes[2,0],primary,'Continuous exact; right hold'),
                            (axes[2,1],diagnostic,diagnostic_name)]:
        for field in ['fitness','fatigue','performance']:
            if d[field].notna().all():
                ax.plot(t,result[field]-d[field].to_numpy(),label=field)
        ax.axhline(0,color='black',linewidth=.5)
        ax.set(xlabel='Time (days)',ylabel='Simulation minus reference (a.u.)',title=label)
        if d.performance.notna().all(): ax.legend(fontsize=8)
        else: ax.text(.5,.5,'No source states available',ha='center',transform=ax.transAxes)
        ax.grid(alpha=.2)
    fig.suptitle(scenario['scenario_id']+' | Fixed source schedule; simulation evidence',fontsize=12)
    fig.savefig(path,dpi=140)
    plt.close(fig)


def main():
    root=Path.cwd()
    if not (root/'references/OR Final Project.pdf').exists():
        raise RuntimeError('run from the repository root')
    before=source_hashes(root)
    # Fingerprints from pre-implementation source record, not regenerated expectations.
    expected={'references/OR Final Project.pdf':'949f81258c7e16148a0c917fdb93d3641914054d6b92fddbde62be08e60718af',
              'references/Yang_Lin_2025.pdf':'f096f721bcfa51b60279fef6bf793d7b87fea884e604cea2e486cadce047af3f',
              'references/Supplementary material.docx':'ead0385cf2e2b24a45a9c4d05280f0b26de6cf06bab14506e979f89ea8480191',
              'data/raw/Supplementary data.xlsx':'47fefddab44b1d9c4eb9f1783aedd13b4a621a76fa78f61fc109c77fbdde4974',
              'references/supplementary_92086.zip':'9a22b6e200b0157ecac645f6067a55566fe0ca0c808b117217b9c77c46d83b55'}
    if any(before.get(p)!=h for p,h in expected.items()):
        raise RuntimeError('original source fingerprints differ from recorded evidence')
    tables=root/'results/tables/member_1'; tables.mkdir(parents=True,exist_ok=True)
    figures=root/'results/figures/member_1'; figures.mkdir(parents=True,exist_ok=True)
    data,catalog=load_workbook_data(root/'data/raw/Supplementary data.xlsx')
    export_processed(data,catalog,root/'data/processed/member_1')
    inventory=audit(data,catalog)
    inventory.to_csv(tables/'sheet_inventory.csv',index=False)
    metrics=[]; curves=[]; effective=[]
    for scenario in catalog:
        d=reference_scenario(data,scenario['scenario_id'])
        t=d.time_days.to_numpy();load=d.training_load_pct.to_numpy()
        pars=athlete_parameters(scenario['athlete_id'])
        outputs={name:candidate(t,load,pars,name) for name in METHODS}
        diagnostic_name='exact_linear_next' if scenario['source_method']=='published_oct' else 'impulse_right'
        for method,result in outputs.items():
            for field in ['fitness','fatigue','performance']:
                if d[field].notna().all():
                    metrics.append({'scenario_id':scenario['scenario_id'],'source_sheet':scenario['source_sheet'],
                                    'method':method,'variable':field,**errors(d[field],result[field])})
            if method in ['exact_right',diagnostic_name]:
                curves.append(pd.DataFrame({'scenario_id':scenario['scenario_id'],'method':method,
                                            'time_days':t,'source_row':d.source_row,
                                            **{k:result[k] for k in ['fitness','fatigue','performance']}}))
        if d.fitness.notna().all():
            # Algebraic inverse of the impulse recurrence, diagnostic only, never source replacements.
            fload=(d.fitness.to_numpy()[1:]-np.exp(-np.diff(t)/pars['tau1'])*d.fitness.to_numpy()[:-1])/(pars['k1']*np.diff(t))
            uload=(d.fatigue.to_numpy()[1:]-np.exp(-np.diff(t)/pars['tau2'])*d.fatigue.to_numpy()[:-1])/(pars['k2']*np.diff(t))
            effective.append(pd.DataFrame({'scenario_id':scenario['scenario_id'],'source_row':d.source_row.iloc[1:],
                                           'time_days':t[1:],'source_load_pct':load[1:],
                                           'fitness_implied_impulse_pct':fload,'fatigue_implied_impulse_pct':uload,
                                           'implied_load_difference_pct':fload-uload}))
        plot_scenario(d,scenario,outputs['exact_right'],outputs[diagnostic_name],
                      diagnostic_name.replace('_',' '),figures/(scenario['scenario_id']+'.png'))
    pd.DataFrame(metrics).to_csv(tables/'numerical_method_errors.csv',index=False)
    pd.concat(curves,ignore_index=True).to_csv(tables/'simulated_trajectories.csv',index=False)
    pd.concat(effective,ignore_index=True).to_csv(tables/'implied_impulse_loads.csv',index=False)
    comparison=[]
    for sheet,table,alpha,beta,ratio,places in published_tables():
        r=inventory.loc[inventory.source_sheet==f'Sheet {sheet}'].iloc[0]
        p=float(r.performance_terminal); load_sum=float(r.daily_sum_pct)
        comparison.append({'scenario_id':r.scenario_id,'table':table,'published_alpha':alpha,
                           'workbook_alpha':p,'alpha_difference':p-alpha,'alpha_within_display_rounding':abs(p-alpha)<=.5,
                           'published_beta':beta,'workbook_daily_sum':load_sum,'sum_difference':load_sum-beta,
                           'sum_within_display_rounding':abs(load_sum-beta)<=.5,
                           'sum_plus_nominal_lower_hypothesis':load_sum+(0 if pd.isna(r.lower_bound_pct) else r.lower_bound_pct),
                           'sum_plus_lower_within_display_rounding':abs(load_sum+(0 if pd.isna(r.lower_bound_pct) else r.lower_bound_pct)-beta)<=.5,
                           'left_integral':r.left_integral_pct_day,'right_integral':r.right_integral_pct_day,
                           'trapezoid_integral':r.trapezoid_pct_day,'published_efficiency':ratio,
                           'workbook_efficiency':p/load_sum,'efficiency_difference':p/load_sum-ratio,
                           'ratio_of_published_alpha_beta':alpha/beta,
                           'ratio_within_display_rounding':abs(p/load_sum-ratio)<=.5*10**(-places)})
    pd.DataFrame(comparison).to_csv(tables/'published_table_comparison.csv',index=False)
    verify=[]; convergence=[]
    for athlete in ['athlete_1','athlete_2']:
        pars=athlete_parameters(athlete)
        t=np.linspace(0,128,129)
        for label,load,initial in [('zero',np.zeros_like(t),ZERO),
                                   ('recovery',np.zeros_like(t),{'fitness':500.,'fatigue':300.,'performance_offset':10.}),
                                   ('constant50',np.full_like(t,50.),ZERO),
                                   ('alternating',np.where((t.astype(int)//8)%2,80.,20.),ZERO)]:
            output=simulate(t,load,pars,initial,SETTINGS)
            record={'athlete_id':athlete,'schedule':label,'terminal_fitness':output['fitness'][-1],
                    'terminal_fatigue':output['fatigue'][-1],'terminal_performance':output['performance'][-1]}
            if label!='alternating':
                q=load[0]
                for field,tau,k in [('fitness',pars['tau1'],pars['k1']),('fatigue',pars['tau2'],pars['k2'])]:
                    analytical=initial[field]*np.exp(-t/tau)+k*q*tau*(1-np.exp(-t/tau))
                    record[field+'_analytical_max_error']=float(max(abs(output[field]-analytical)))
            verify.append(record)
            fig,axes=plt.subplots(2,1,figsize=(9,6),layout='constrained')
            axes[0].step(t,load,where='post');axes[0].set(ylabel='Load (%)',xlabel='Time (days)')
            for field in ['fitness','fatigue','performance']: axes[1].plot(t,output[field],label=field)
            axes[1].set(xlabel='Time (days)',ylabel='Model output (a.u.)');axes[1].legend()
            fig.suptitle(f'{athlete}: {label} | Continuous exact left hold')
            fig.savefig(figures/f'{athlete}_verification_{label}.png',dpi=140);plt.close(fig)
        # Smooth, affine forcing: independent closed-form reference; no workbook fitting.
        for count in [17,33,65,129,257]:
            grid=np.linspace(0,16,count);load=10+2*grid
            truth=[]
            for tau,k in [(pars['tau1'],pars['k1']),(pars['tau2'],pars['k2'])]:
                truth.append(k*(10*tau*(1-np.exp(-grid/tau))+2*(tau*grid-tau*tau*(1-np.exp(-grid/tau)))))
            for method in ['euler_left','rk4_linear','exact_linear','exact_left']:
                result=candidate(grid,load,pars,method)
                convergence.append({'athlete_id':athlete,'n_nodes':count,'step_days':grid[1],
                                    'method':method,**errors(truth[0]-truth[1],result['performance'])})
    pd.DataFrame(verify).to_csv(tables/'verification_experiments.csv',index=False)
    pd.DataFrame(convergence).to_csv(tables/'grid_refinement.csv',index=False)
    after=source_hashes(root)
    if before!=after:
        raise RuntimeError('source files changed during the run')
    versions={p:importlib.metadata.version(p) for p in ['numpy','scipy','pandas','matplotlib','openpyxl','pytest']}
    manifest={'date':'2026-11-29','status':'exploratory Member 1; academic approvals unconfirmed',
              'python':platform.python_version(),'platform':platform.platform(),'package_versions':versions,
              'source_hashes_before':before,'source_hashes_after':after,'source_hashes_match':before==after,
              'recommended_shared_settings':SETTINGS,'source_primary_comparison':'exact_right',
              'primary_experiment_configuration':{
                  'time_days':'0..128 inclusive', 'step_days':1.0, 'n_nodes':129,
                  'n_effective_interval_controls':128,
                  'terminal_load':'copy the last effective interval load for bookkeeping',
                  'initial_state':ZERO,
                  'load_interpretation':'load[i] applies on [time[i], time[i+1]); no source day-zero shift'},
              'diagnostic_methods':METHODS,'n_sheets':len(catalog),'n_observations':len(data),
              'scope':'fixed workbook schedules only; no FBSM or improved optimization',
              'tolerances':{'analytical_atol_au':1e-9,'impulse_subset_atol_au':1e-8,
                            'source_identity_audit_au':1e-8,'full_continuous_reproduction':'not established'},
              'figure_count':len(list(figures.glob('*.png')))}
    (tables/'run_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    (tables/'environment.txt').write_text('Python '+platform.python_version()+'\n'+'\n'.join(f'{p}=={v}' for p,v in versions.items())+'\n',encoding='utf-8')
    print(json.dumps({'sheets':len(catalog),'rows':len(data),'figures':manifest['figure_count'],
                      'hashes_unchanged':before==after,'comparison_rows':len(metrics)},indent=2))


if __name__=='__main__':
    main()
