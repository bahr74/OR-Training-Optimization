"""Update the supplied stadium deck; embed saved figures and local font assets."""
from pathlib import Path
import base64
import html
import json
import re

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'report/exports'
NAMES={0:'Team 4',1:'Ahmed Hassan Bahr',2:'Ahmed Attay Kamal',3:'Ali Mahmoud Ahmed'}
INITIALS={0:'T4',1:'AH',2:'AA',3:'AM'}
SLIDES=[]

def image(path, height=350):
    p=ROOT/path
    return '<img class="evidence" style="height:'+str(height)+'px" alt="'+html.escape(p.stem.replace('_',' '))+'" src="data:image/png;base64,'+base64.b64encode(p.read_bytes()).decode()+'">'

def panel(title, text):
    return '<div class="panel"><div class="h3">'+title+'</div><p>'+text+'</p></div>'

def slide(title, owner, seconds, body, note, appendix=False):
    SLIDES.append(dict(title=title,owner=owner,seconds=seconds,body=body,note=note,appendix=appendix))

def main():
    OUT.mkdir(exist_ok=True,parents=True)
    template=(ROOT/'report/templates/Original_Presentation.html').read_text(encoding='utf-8')
    style=re.search(r'<style>(.*?)</style>',template,re.S).group(1)
    fonts=(ROOT/'report/templates/fonts/embedded.css').read_text(encoding='utf-8')
    fig='results/figures/final_delivery/'
    slide('Optimal training load & fatigue management',0,25,
        '<div class="grid g2" style="grid-template-columns:1.03fr 1fr"><div><div class="lab">Operations Research in Healthcare</div><h1 style="font:700 66px/.98 var(--f-head);text-transform:uppercase;margin:18px 0">Better schedules.<br>Explicit trade-offs.</h1><p>Constrained optimal control using Python / SciPy</p><div class="band">Team 4 · Approved reference and OCT methodology</div></div><div class="panel"><div class="lab">Cairo University · Faculty of Engineering</div><h3>Ahmed Attay Kamal</h3><p>1230011</p><h3>Ali Mahmoud Ahmed</h3><p>1230338</p><h3>Ahmed Hassan Bahr</h3><p>2210002</p></div></div>',
        'Introduce the approved project and all three students. The question is how to enforce practical training restrictions and quantify their costs. Approval concerns the academic topic and reference, not clinical efficacy.')
    slide('The problem, the reference, the gap',1,45,
        '<div class="grid g3">'+panel('The decision','Allocate daily load over 128 days to prepare for a competition.')+panel('The reference','Yang & Lin (2025)<br><em>Feasibility of Using Optimal Control Theory and Training-Performance Model…</em><br><span class="small">DOI 10.32604/cmes.2025.064459</span>')+panel('Our main contribution','Retain the model and objective; add fatigue ceilings, recovery limits and daily-change constraints.')+'</div><div class="band" style="margin-top:26px">Research question: what does operational feasibility cost in modeled performance?</div><p>Potential relevance: supervised exercise and rehabilitation scheduling.<br><b>Evidence here is simulation only.</b></p>',
        'Explain the fitness versus fatigue tension. The reference uses optimal control but lacks our explicit intermediate scheduling restrictions. Healthcare relevance is methodological and prospective; there are no patient outcomes.')
    slide('One model, two simulated athletes',1,60,
        '<div class="grid g2"><div class="panel"><div class="math">ḟ = −f/τ₁ + k₁w<br>u̇ = −u/τ₂ + k₂w<br>p = f − u</div><div class="band">max J = p(T) − A ∫ w(t)² dt</div><p>Load 0–100% · time in days<br>States in arbitrary units (a.u.)<br>Zero initial states; A = 0.0003</p></div><div><table><tr><th>Parameter</th><th>Athlete 1</th><th>Athlete 2</th></tr><tr><td>τ₁ (days)</td><td>25</td><td>30</td></tr><tr><td>τ₂ (days)</td><td>10</td><td>5</td></tr><tr><td>k₁ / k₂</td><td>1 / 2</td><td>1 / 2</td></tr></table><p><b>129 nodes → 128 effective daily decisions</b><br>Exact propagation for held daily loads.</p><p>Publisher workbook: 21 sheets, 2,709 simulated records.<br>AI dataset: a separate 180 synthetic configurations.</p></div></div>',
        'Fitness decays more slowly than fatigue. Performance is their difference. J also subtracts squared effort, so terminal performance and objective are different. Terminal stored load is bookkeeping. Neither source is observed athlete data.')
    slide('Original method: traditional training and FBSM',2,55,
        '<div class="grid g2"><div>'+panel('Traditional schedule','100% for 120 days, then eight-day taper to 30%.<br>Cumulative load: 12,485 pp-days.')+'<div class="band" style="margin-top:18px">FBSM: forward states → backward adjoints → relaxed bounded load update</div><p>Exact discrete analytical solution supplies an independent check.<br><b>8/8 FBSM scenarios converge; 24/24 cross-solver trials pass.</b></p></div><div>'+image(fig+'state_comparison.png',265)+'<p class="small">The plotted states are actual saved Athlete 1 outputs.<br>Box-only SLSQP matches FBSM; added constraints change feasibility.</p></div></div><p class="small">Source limit: workbook taper is 25%, versus paper 30%; full continuous-workbook reproduction remains unresolved.</p>',
        'Describe the two baselines. FBSM implements the original OCT problem consistently on the daily grid. Our independent analytical optimum prevents relying only on solver agreement. Explain the published taper discrepancy and preserved expected failure.')
    slide('The main improvement: three explicit constraints',3,60,
        '<div class="grid g3">'+panel('Fatigue ceiling','uᵢ ≤ Umax<br>Moderate: 1600 / 800 a.u.')+panel('Weekly recovery','wᵢ ≤ 20%<br>Days 7, 14, …, 126')+panel('Daily load change','|wᵢ − wᵢ₋₁| ≤ 30 pp<br>Both increases and decreases')+'</div><div class="band" style="margin-top:26px">Same dynamics + same J + smaller feasible set → constrained SLSQP</div><p>Affine state responses · analytical gradients · independent feasibility checks</p><p><b>40/40 comparative cases accepted</b> · 36 matched comparisons · 22 nested-objective checks</p><p class="small">Thresholds are hypothetical policies. Enforcing them does not establish medical safety.</p>',
        'This is the main meaningful improvement beyond changing solvers. Explain the three operational requirements. Exact state matrices make restrictions linear in controls; SLSQP handles the shared objective and restrictions. We verify raw violations independently.')
    slide('Core results: less fatigue has a performance cost',3,70,
        image(fig+'core_trajectories.png',355)+'<div class="grid g2"><div class="band">Athlete 1: peak fatigue −27.27%<br>Terminal performance −30.43%</div><div class="band">Athlete 2: peak fatigue −23.56%<br>Terminal performance −31.05%</div></div><p class="small">Moderate constrained SLSQP relative to original FBSM. J also decreases. This is a trade-off, not unconditional superiority.</p>',
        'Read the actual schedules and fatigue curves. Moderate constraints reduce cumulative load by 25.92 and 27.28 percent as well. Performance and J are sacrificed. Daily smoothing alone preserves performance but barely reduces fatigue. FBSM is usually faster on the original problem.')
    slide('Preferences and uncertainty: two different questions',0,65,
        '<div class="grid g2"><div>'+image(fig+'pareto_frontiers.png',235)+'<div class="h3">What trade-off do we prefer?</div><p>50/50 main LP runs feasible.<br>Athlete 1: peak 750 → 1454 a.u.<br>Performance 348 → 636 a.u.</p><p class="small">Stars are preference-based balanced samples.<br>Sampled frontier; objective is pure terminal performance.</p></div><div>'+image(fig+'robust_tradeoffs.png',235)+'<div class="h3">What if recovery is slower?</div><p>Nominal / ±20% τ₂; same absolute caps.<br>Robust: all tested scenarios feasible.<br>Nominal: some scenario violations.</p><p class="small">Athlete 2 worst J falls despite better feasibility.<br>Protection is limited to three tested scenarios.</p></div></div>',
        'These extensions answer distinct questions. Pareto choices trade fatigue for terminal performance with a changed objective. Robust optimization retains J and protects a common schedule across three hypothetical scenarios. Athlete 1 worst J improves from 291.411 to 304.880, whereas Athlete 2 drops from 1151.431 to 1074.474; its nominal schedule was infeasible.')
    slide('Adapt the future; preserve the actual past',0,50,
        image(fig+'rolling_example.png',320)+'<div class="grid g3">'+panel('22 / 24 complete','Two conflicting overload cases correctly stop.')+panel('Missed day: Athlete 2','Fixed / adaptive performance:<br>1432.953 / 1429.201 a.u.')+panel('Valid recourse','Adaptation removes the next-day violation at a small performance cost.')+'</div>',
        'Fixed and adaptive methods receive the same unannounced events. State memory, calendar and previous actual load are preserved. There are zero new violations on undisturbed adaptive days, but an exogenous violation remains in the past. Load 95 before a recovery limit 20 conflicts with a ramp limit 30: stop rather than silently relax.')
    slide('AI helps initialize; SLSQP still validates the answer',0,75,
        '<div class="band">180 synthetic cases · 8 inputs → 128 loads · split 126 / 27 / 27 · MLP 8–32–128</div>'+image(fig+'ai_evidence.png',280)+'<div class="grid g3">'+panel('Raw Ridge / MLP','0 / 27 fully feasible<br>MAE 6.026 / 6.154 pp')+panel('Repair + SLSQP','27 / 27 feasible<br>Max |ΔJ| ≈ 2.15 × 10⁻¹⁰')+panel('Local query benchmark','0.1781 → 0.1551 s<br>Faster in 17 / 27 cases')+'</div><p class="small">LP repair alone: 27/27 feasible, MAE 5.011 pp. Preparation ≈38 s; limited unseen-domain generalization. No neural necessity established.</p>',
        'The data describe optimizer solutions, not physiological observations. Raw predictions are fast but all violate scheduling restrictions. LP repair makes predictions feasible; final SLSQP recovers the optimum. Final MAE is 0.000009 pp. The mean time reduction is 12.96 percent including repair. Ridge is competitive and raw OOD models fail. Preparation needs roughly 1650 similar queries to amortize optimistically.')
    slide('A working local decision-support dashboard',0,45,
        '<div class="grid g2" style="grid-template-columns:2.05fr 1fr"><div>'+image(fig+'dashboard.png',465)+'</div><div class="panel"><div class="h3">Eight implemented methods</div><p>Choose a simulated configuration.<br>Run explicitly.<br>Inspect states and violations.<br>Export trajectory CSV.</p><div class="lab">Launch from Source_Code</div><code>python -m streamlit<br>run app.py</code><p class="small">Saved models included.<br>No retraining needed to inspect.<br>Research use only.</p></div></div>',
        'Show the actual screenshot rather than a conceptual mockup. A live demonstration is optional within the time limit. The application exposes feasibility and solver outcomes; unsupported configurations report errors. Outputs are research simulations, not athlete-specific advice.')
    slide('Verified methods, explicit limits, clear contributions',0,50,
        '<div class="grid g3">'+panel('Ahmed Hassan Bahr','Model, source/data analysis,<br>shared simulation and integration.')+panel('Ahmed Attay Kamal','Traditional training, FBSM,<br>analytical baseline verification.')+panel('Ali Mahmoud Ahmed','Constrained SLSQP, evaluation,<br>comparative experiments and figures.')+'</div><div class="band" style="margin-top:24px">Recorded verification: 286 passed + 1 preserved strict expected source-reproduction failure</div><p><b>Achieved:</b> enforceable operational constraints and quantified trade-offs.<br><b>Limits:</b> simulated parameters/data, hypothetical caps, finite scenarios, small surrogate domain.</p><p>No clinical efficacy, injury-prevention or physiological safety claim.</p><p class="small">Bonus: joint project integration. Code and evidence: github.com/bahr74/OR-Training-Optimization<br>Main reference: Yang & Lin (2025), DOI 10.32604/cmes.2025.064459</p>',
        'Conclude that constraints make the problem operationally richer, with explicit costs. Name documented individual contributions; joint bonus work does not invent additional personal roles. The recorded expected failure transparently limits exact publisher reproduction. Thank the audience and invite questions.')
    slide('Backup: primary numerical comparison',3,0,
        '<table><tr><th>Athlete / method</th><th>Performance</th><th>Peak fatigue</th><th>J</th></tr>'+''.join('<tr><td>'+x[0]+'</td><td>'+x[1]+'</td><td>'+x[2]+'</td><td>'+x[3]+'</td></tr>' for x in [('1 · Traditional','686.642','1999.988','316.856'),('1 · FBSM','866.561','1998.048','657.798'),('1 · Moderate','602.878','1453.084','481.780'),('2 · Traditional','2055.261','1000.000','1685.476'),('2 · FBSM','2080.220','1000.000','1797.678'),('2 · Moderate','1434.366','764.373','1271.164')])+'</table><p>All values are saved daily simulations at A = 0.0003. States in a.u.</p><p>Box-only SLSQP matches original FBSM; constrained SLSQP solves a smaller feasible set.</p>',
        'Use only if asked for exact primary numbers. Full tables and feasibility residuals are supplied in Source_Code/results/tables.',True)
    slide('Backup: sources, code and reproducibility',0,0,
        '<div class="grid g2"><div>'+image('results/figures/bonus/ai_prediction_example.png',360)+'<p class="small">Actual first held-out configuration: raw prediction, LP repair and optimized SLSQP teacher schedules.</p></div>'+panel('Implementation','src/model.py → baseline.py / improvement.py<br>src/evaluation.py scores schedules independently.<br>src/bonus/ reuses those modules.<br>app.py presents results and CSV.<br><br>Yang & Lin (2025)<br>DOI 10.32604/cmes.2025.064459<br><br>Original article: CC BY 4.0.<br>Supplementary inputs: official download instructions supplied.')+'</div><div class="band">Numerical validity ≠ exact publisher reproduction ≠ clinical validation</div>',
        'Explain the repository pipeline and licensed-input bootstrap if asked. The new package is portable and uses relative paths. The preserved expected failure is a source reproduction limit, not a suppressed optimizer failure.',True)
    sections=[]
    for s in SLIDES:
        m=s['owner'];t=html.escape(s['title'])
        sections.append(f'<section class="slide" data-m="{m}" data-title="{t}"><div class="fit"><div class="stage m{m}"><div class="top"><h2>{t}</h2><div class="who m{m}"><i>{INITIALS[m]}</i>{NAMES[m]}</div></div><div class="body">{s["body"]}</div><div class="foot"><span>Team 4 · Yang &amp; Lin (2025) · simulated data only</span><span class="bib num"></span></div></div></div></section>')
    controls=template[template.rfind('</section>')+len('</section>'):template.index('<script id=')]
    controls=re.sub(r'<a class="btn download".*?</a>','<a class="btn download" href="Presentation.pptx" download>Download PPTX</a>',controls,flags=re.S)
    engine=template[template.index("var deck=$('#deck')"):template.index('</script>',template.index("var deck=$('#deck')"))]
    # Export mode includes main slides by default; appendix remains opt-in.
    engine=engine.replace("appendixSlides.forEach(function(sl){sl.hidden=false});\n  slides=mainSlides.concat(appendixSlides);N=slides.length;",'slides=mainSlides.slice();N=slides.length;')
    engine=engine.replace('setTimeout(function(){goto(cur,true)},60);', 'setTimeout(function(){goto(cur,true)},60); window.deckGoto=goto; window.deckMainCount=mainSlides.length;')
    route=[{k:s[k] for k in ['title','owner','seconds']} for s in SLIDES if not s['appendix']]
    pre="(function(){var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return Array.from((r||document).querySelectorAll(s))};var NOTES={};var MAIN_ROUTE="+json.dumps(route)+';var MAIN_NOTES='+json.dumps({s['title']:s['note'] for s in SLIDES})+';\n'
    extra='''
.m0{--m:var(--ink)}.evidence{display:block;width:100%;object-fit:contain;background:white;border-radius:5px}
.top h2{font-size:43px;max-width:910px}.top .who{font-size:15px;max-width:235px}.body{font-size:21px}.body p{font-size:21px;line-height:1.32;margin:13px 0}.body .small{font-size:16px;line-height:1.35}.body .h3{font-size:28px;line-height:1.1}.body .panel{padding:19px}.body table{font-size:20px}.body .band{font-size:23px;line-height:1.25;padding:13px 18px}.body .math{line-height:1.8;font-size:32px}.body code{font:16px/1.6 var(--f-mono)}
.notes .txt{direction:ltr;text-align:left;font:19px/1.6 var(--f-body)}
#printDeck{display:none}
@media print{@page{size:20in 11.25in;margin:0}html,body{overflow:visible!important;height:auto!important;margin:0!important;background:white!important}.app,.ov{display:none!important}#printDeck{display:block!important}.printpage{width:1920px;height:1080px;position:relative;overflow:hidden;break-after:page;background:var(--bg)}.printpage:last-child{break-after:auto}.printpage .stage{transform:scale(1.5);transform-origin:top left;position:absolute;left:0;top:0}.printpage *{animation:none!important;transition:none!important}}
'''
    printjs="window.addEventListener('beforeprint',function(){var d=document.getElementById('printDeck');d.innerHTML='';Array.from(document.querySelectorAll('.slide')).slice(0,11).forEach(function(s){var p=document.createElement('div');p.className='printpage';p.appendChild(s.querySelector('.stage').cloneNode(true));d.appendChild(p)})});"
    document='<!doctype html><html lang="en" data-theme="light"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Team 4 · Optimal Training Load</title><style>'+fonts+style+extra+'</style></head><body><div class="app"><div class="main"><div class="deck" id="deck">'+''.join(sections)+controls+'<div id="printDeck"></div><script>'+pre+engine+printjs+'</script></body></html>'
    (OUT/'Presentation.html').write_text(document,encoding='utf-8')
    (OUT/'presentation_manifest.json').write_text(json.dumps([{k:v for k,v in s.items() if k!='body'} for s in SLIDES],indent=2),encoding='utf-8')
    guide='# Team 4 presentation guide\n\n11 main slides, 600 seconds total. Two optional backup slides are excluded from the main PDF. Speaker assignments below are delivery suggestions; bonus authorship remains joint.\n\nNavigation: arrows / Page Up–Down / Space; N notes, A appendix, O overview, T theme, F fullscreen, Home/End. Open Presentation.html directly after extraction; no server or network is needed. HTML is the primary editable presentation. The PPTX uses full-slide images for visual fidelity; edit content in the HTML builder and re-export.\n\n'
    guide+='Suggested rehearsal allocation (presentation duties, not new research ownership): Ahmed Hassan Bahr speaks slides 1–3 and 10 plus 25 seconds of slide 11 (200 s); Ahmed Attay Kamal speaks slides 4, 7–8 plus the other 25 seconds of slide 11 (195 s); Ali Mahmoud Ahmed speaks slides 5–6 and 9 (205 s). The joint-work slides retain Team 4 badges. Keep live interaction optional; use the actual screenshot if time is tight.\n\n'
    for i,s in enumerate(SLIDES,1):guide+=f'## {i}. {s["title"]}\n\n{NAMES[s["owner"]]} · '+('optional backup' if s['appendix'] else str(s['seconds'])+' seconds')+'\n\n'+s['note']+'\n\n'
    (ROOT/'report/presentation_guide.md').write_text(guide,encoding='utf-8')
    print('Built original-theme deck:',len(route),'main +',len(SLIDES)-len(route),'backup; seconds',sum(x['seconds'] for x in route))

if __name__=='__main__':main()
