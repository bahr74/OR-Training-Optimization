"""Replot saved evidence only; never solve, generate labels or fit models."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'results/figures/final_delivery'
COLORS = {'Traditional':'#8797a4','Original FBSM':'#3159c9',
          'Combined moderate':'#078477','Combined strict':'#d9573b'}

def save(fig, name):
    fig.savefig(OUT/(name+'.png'), dpi=190, facecolor='white')
    fig.savefig(OUT/(name+'.svg'), facecolor='white')
    plt.close(fig)

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':13,
        'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,
        'grid.alpha':.17,'svg.fonttype':'none','axes.labelcolor':'#10212d',
        'text.color':'#10212d','axes.titleweight':'bold'})
    tr=pd.read_csv(ROOT/'results/tables/member_3/comparison_trajectories.csv')
    ids={'traditional':'Traditional','fbsm_original':'Original FBSM',
         'combined_moderate':'Combined moderate'}
    fig,axs=plt.subplots(2,2,figsize=(12.6,7.5),layout='constrained')
    for j,a in enumerate(['athlete_1','athlete_2']):
        for suffix,label in ids.items():
            d=tr[tr.scenario_id.eq(a+'_'+suffix)]
            axs[0,j].step(d.time_days,d.training_load_pct,where='post',color=COLORS[label],label=label,lw=2)
            axs[1,j].plot(d.time_days,d.fatigue,color=COLORS[label],lw=2)
        axs[0,j].set(title='Athlete '+str(j+1),ylabel='Training load (%)',ylim=(-3,105))
        axs[1,j].set(xlabel='Day',ylabel='Modeled fatigue (a.u.)')
    axs[0,0].legend(fontsize=10,loc='lower left')
    save(fig,'core_trajectories')
    fig,axs=plt.subplots(1,2,figsize=(12.6,4.4),layout='constrained')
    for field,label,c in [('fitness','Fitness','#078477'),('fatigue','Fatigue','#d9573b'),('performance','Performance','#3159c9')]:
        for j,s in enumerate(['fbsm_original','combined_moderate']):
            d=tr[tr.scenario_id.eq('athlete_1_'+s)]
            axs[j].plot(d.time_days,d[field],color=c,label=label,lw=2.3)
    for j,title in enumerate(['Original FBSM','Constrained SLSQP (moderate)']):
        axs[j].set(title=title,xlabel='Day',ylabel='Model state (a.u.)');axs[j].legend(fontsize=11)
    save(fig,'state_comparison')
    p=pd.read_csv(ROOT/'results/tables/bonus/pareto_summary.csv')
    fig,axs=plt.subplots(1,2,figsize=(12.6,4.7),layout='constrained')
    for j,a in enumerate(['athlete_1','athlete_2']):
        d=p[p.athlete.eq(a)&p.nondominated].sort_values('max_fatigue')
        axs[j].plot(d.max_fatigue,d.final_performance,'o-',c='#078477',ms=4,label='Sampled nondominated')
        b=p[p.athlete.eq(a)&p.selection.fillna('').str.contains('balanced')]
        axs[j].scatter(b.max_fatigue,b.final_performance,c='#b87b00',s=120,marker='*',zorder=4,label='Preference-based balance')
        axs[j].set(title='Athlete '+str(j+1),xlabel='Actual peak fatigue (a.u.)',ylabel='Terminal performance (a.u.)')
        axs[j].legend(fontsize=10)
    save(fig,'pareto_frontiers')
    r=pd.read_csv(ROOT/'results/tables/bonus/robust_summary.csv')
    fig,axs=plt.subplots(1,2,figsize=(12.6,4.5),layout='constrained')
    for j,a in enumerate(['athlete_1','athlete_2']):
        d=r[r.athlete.eq(a)]
        bars=axs[j].bar(['Nominal schedule','Robust schedule'],d.worst_objective,color=['#3159c9','#078477'],width=.56)
        axs[j].bar_label(bars,fmt='%.3f',padding=4)
        axs[j].set(title='Athlete '+str(j+1),ylabel='Worst tested objective J',ylim=(0,d.worst_objective.max()*1.25))
        for k,feas in enumerate(d.feasible_all_scenarios):
            axs[j].text(k, d.worst_objective.max()*1.16,'Scenario feasible' if feas else 'Scenario INFEASIBLE',ha='center',fontsize=11,color='#078477' if feas else '#d9573b')
    save(fig,'robust_tradeoffs')
    d=pd.read_csv(ROOT/'results/tables/bonus/rolling_daily_execution.csv')
    cases=d.disturbance.unique(); print('Rolling cases:',cases)
    case=next(x for x in cases if 'miss' in x)
    fig,axs=plt.subplots(1,2,figsize=(12.6,4.5),layout='constrained')
    for m,c in [('fixed','#3159c9'),('adaptive','#078477')]:
        q=d[d.athlete.eq('athlete_2')&d.disturbance.eq(case)&d.method.eq(m)]
        axs[0].step(q.day,q.actual,where='post',color=c,label=m.title(),lw=2)
        axs[1].plot(q.day,q.performance,color=c,label=m.title(),lw=2)
        events=q[q.disturbed_today]
        for day in events.day:axs[0].axvline(day,color='#d9573b',ls=':',lw=1.5)
    axs[0].set(xlabel='Executed day',ylabel='Actual load (%)',title='Athlete 2: missed session')
    axs[1].set(xlabel='Executed day',ylabel='Performance (a.u.)',title='Adaptation has a performance cost')
    for ax in axs:ax.legend()
    save(fig,'rolling_example')
    s=pd.read_csv(ROOT/'results/tables/bonus/ai_summary.csv').query("split == 'test'").set_index('method')
    methods=['ridge_raw','mlp_raw','mlp_L1_repaired','SLSQP_warm']; labels=['Ridge\nraw','MLP\nraw','MLP +\nLP repair','MLP + repair\n+ SLSQP']
    fig,axs=plt.subplots(1,2,figsize=(12.6,4.6),layout='constrained')
    bars=axs[0].bar(labels,[s.loc[m,'load_mae_pp_mean'] for m in methods],color=['#8797a4','#d9573b','#b87b00','#078477'])
    axs[0].bar_label(bars,labels=['6.026','6.154','5.011','0.000009'],padding=4,fontsize=11)
    axs[0].set(ylabel='Mean schedule MAE (pp)',ylim=(0,7.8),title='Accuracy does not imply feasibility')
    b=axs[1].bar(['Cold SLSQP','AI-assisted SLSQP'],[s.loc[m,'end_to_end_seconds_mean'] for m in ['SLSQP_cold','SLSQP_warm']],color=['#3159c9','#078477'],width=.6)
    axs[1].bar_label(b,fmt='%.4f s',padding=4);axs[1].set(ylabel='Mean end-to-end time (s)',ylim=(0,.23),title='12.96% mean time reduction')
    save(fig,'ai_evidence')
    print('Saved six figures from existing CSV files; no optimization/training.')

if __name__=='__main__':main()
