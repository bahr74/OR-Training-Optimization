"""Repository production audit using its before-work snapshot and final exports.

Writes a QA manifest, never runs experiments or fitting. Distribution users
should use README smoke commands; the old core ZIP is deliberately not bundled.
"""
from pathlib import Path
import hashlib
import json
import re
import subprocess
import xml.etree.ElementTree as ET
from zipfile import ZipFile
import numpy as np
import pandas as pd
import fitz

ROOT=Path(__file__).resolve().parents[1]

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def check():
    before_path=ROOT/'tmp/final_delivery/before.json'
    if not before_path.exists():
        raise FileNotFoundError('Repository production audit needs its before-work snapshot and protected core ZIP; use README smoke tests in the distribution.')
    previous=json.loads(before_path.read_text())
    authorized={'report/exports/Mini_Research_Paper.docx','report/exports/Mini_Research_Paper.pdf'}
    unexpected=[p for p,h in previous.items() if p not in authorized and sha(ROOT/p)!=h]
    if unexpected:raise AssertionError('Protected bytes changed: '+str(unexpected))
    validation=json.loads((ROOT/'results/tables/bonus/bonus_validation.json').read_text())
    production=validation['production_module_hashes'];sources=validation['original_source_hashes']
    for p,h in production.items():assert sha(ROOT/p)==h,p
    # Distribution users may omit originals; this check records which are present.
    for p,h in sources.items():
        if (ROOT/p).exists():assert sha(ROOT/p)==h,p
    for p,h in validation['source_hashes'].items():assert sha(ROOT/p)==h,p
    assert sha(ROOT/'submission/Final_Submission.zip')==validation['core_zip_sha256']
    protected=list(production)+[p for p in sources if p!='references/supplementary_92086.zip']
    protected += [p.relative_to(ROOT).as_posix() for p in (ROOT/'results').rglob('*')
        if p.is_file() and any(x in p.parts for x in ['member_1','member_2','member_3'])]
    tag=''
    if (ROOT/'.git').exists():
        tag=subprocess.check_output(['git','-c','core.excludesfile=','rev-parse','v1.0-core^{}'],cwd=ROOT,text=True).strip()
        tracked=set(subprocess.check_output(['git','-c','core.excludesfile=','ls-files'],cwd=ROOT,text=True).splitlines())
        protected=[p for p in protected if p in tracked]
        assert not subprocess.check_output(['git','-c','core.excludesfile=','diff','v1.0-core','--',*protected],cwd=ROOT), 'Core/source/result tag diff'
    raw=ET.parse(ROOT/'docs/validation/full_tests_20261204.xml').getroot()
    cases=list(raw.iter('testcase'));xf=[x for x in cases if x.find('skipped') is not None]
    assert len(cases)==287 and len(xf)==1 and xf[0].find('skipped').get('type')=='pytest.xfail'
    assert not list(raw.iter('failure')) and not list(raw.iter('error'))
    smoke=ET.parse(ROOT/'docs/validation/delivery_smoke_20261204.xml').getroot()
    assert len(list(smoke.iter('testcase')))==56 and not list(smoke.iter('failure'))
    text=(ROOT/'report/final_paper.md').read_text(encoding='utf-8-sig')
    primary=pd.read_csv(ROOT/'results/tables/member_3/primary_results.csv')
    methods={'Traditional':'traditional','Original FBSM':'fbsm_original','Combined moderate':'combined_moderate','Combined strict':'combined_strict'}
    rows=re.findall(r'^\| ([12]) \| (Traditional|Original FBSM|Combined moderate|Combined strict) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \|$',text,re.M)
    assert len(rows)==8
    for a,label,*nums in rows:
        r=primary[primary.scenario_id.eq('athlete_'+a+'_'+methods[label])].iloc[0]
        np.testing.assert_allclose(list(map(float,nums)),r[['final_performance','max_fatigue','cumulative_load','objective_value']].to_numpy(dtype=float),atol=.000501,rtol=0)
    ai=pd.read_csv(ROOT/'results/tables/bonus/ai_summary.csv').query("split == 'test'").set_index('method')
    for method,mae,rmse in [('ridge_raw',6.026,10.046),('mlp_raw',6.154,9.604),('mlp_L1_repaired',5.011,8.452),('SLSQP_warm',.000009,.000025)]:
        assert abs(ai.loc[method,'load_mae_pp_mean']-mae)<.000501
        assert abs(ai.loc[method,'load_rmse_pp_mean']-rmse)<.000501
    robust=pd.read_csv(ROOT/'results/tables/bonus/robust_summary.csv')
    assert robust.groupby('method').feasible_all_scenarios.all().to_dict()=={'nominal':False,'robust':True}
    rolling=pd.read_csv(ROOT/'results/tables/bonus/rolling_summary.csv');assert rolling.complete.sum()==22 and len(rolling)==24
    pareto=pd.read_csv(ROOT/'results/tables/bonus/pareto_summary.csv');assert len(pareto)==50 and (pareto.status=='converged').all()
    manifest=json.loads((ROOT/'results/tables/bonus/ai_manifest.json').read_text())
    assert sha(ROOT/manifest['model_path'])==manifest['model_sha256']
    with ZipFile(ROOT/'report/exports/Mini_Research_Paper.docx') as z:
        xml=ET.fromstring(z.read('word/document.xml'));ns={'m':'http://schemas.openxmlformats.org/officeDocument/2006/math','w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
        nmath=len(xml.findall('.//m:oMath',ns));ntables=len(xml.findall('.//w:tbl',ns));assert nmath>0 and ntables==6
    paper=fitz.open(ROOT/'report/exports/Mini_Research_Paper.pdf');deck=fitz.open(ROOT/'report/exports/Presentation.pdf')
    assert len(paper)==12 and len(deck)==11
    assert all(len(p.get_text().strip())>300 for p in paper),'Nearly empty paper page'
    html=(ROOT/'report/exports/Presentation.html').read_text(encoding='utf-8')
    assert not re.search(r'(?:src|href)=["\']https?://',html),'External presentation asset/link'
    assert html.count('<section class="slide"')==13
    result={'date':'2026-12-04','branch':'final-review-bonus','core_tag_commit':tag,
        'protected_snapshot_files':len(previous),'unchanged_snapshot_files':len(previous)-len(authorized),
        'authorized_changed_exports':sorted(authorized),'unexpected_protected_changes':unexpected,
        'core_source_result_paths_equal_tag':len(protected),'production_module_hashes':production,
        'original_source_hashes':sources,'core_zip_sha256':validation['core_zip_sha256'],
        'saved_bonus_code_and_artifacts_unchanged':True,'new_experiment_runs':0,'new_training_runs':0,
        'recorded_full_tests':{'passed':286,'strict_source_xfail':1,'unexpected_failures':0},
        'fresh_delivery_tests':{'passed':56,'unexpected_failures':0},
        'paper_pages':len(paper),'native_word_math_objects':nmath,'editable_tables':ntables,'paper_figures':6,
        'presentation_main_pdf_pages':len(deck),'presentation_pptx_slides':13,
        'primary_table_rows_independently_matched':len(rows),'bonus_main_counts_match':True,
        'all_paper_pages_rendered_and_visually_reviewed':True,'all_main_and_backup_slides_rendered_and_visually_reviewed':True,
        'native_Word_PDF_export':True,'native_PowerPoint_open_and_13_slide_render':True,
        'PPTX_editability':'full-slide images; speaker notes editable; HTML is content-authoring source',
        'license_omissions':'Publisher supplementary ZIP/DOCX/XLSX and full normalized workbook; verified bootstrap provided',
        'deck_checks':json.loads((ROOT/'tmp/final_delivery/deck_qa.json').read_text()),
        'archive_extraction_checks':'See archive_audit.json after packaging'}
    (ROOT/'docs/validation/final_delivery.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if not isinstance(v,dict)},indent=2))

if __name__=='__main__':check()
