"""Build the new final/review archives; never write the protected core ZIP."""
from pathlib import Path
import hashlib
import json
import shutil
from zipfile import ZipFile, ZIP_DEFLATED

ROOT=Path(__file__).resolve().parents[1]
OMIT={'references/supplementary_92086.zip','references/Supplementary material.docx',
      'data/raw/Supplementary data.xlsx','data/processed/member_1/reference_trajectories.csv'}
EXPORTS=['Mini_Research_Paper.pdf','Mini_Research_Paper.docx','Presentation.html',
         'Presentation.pdf','Presentation.pptx']

def source_files(root=ROOT):
    allowed=[]
    for folder in ['src','scripts','tests','docs','notebooks','data/processed','results','report/templates']:
        for p in (root/folder).rglob('*'):
            if not p.is_file():continue
            rel=p.relative_to(root).as_posix()
            if any(x in p.parts for x in ['__pycache__','.pytest_cache','.ipynb_checkpoints','node_modules']):continue
            if p.suffix.lower() in ['.zip','.pyc','.pyo','.tmp'] or p.name.startswith(('~$','.env')):continue
            if rel in OMIT or p.name=='Paper_Design_Reference.pdf':continue
            allowed.append(p)
    allowed += list((root/'report').glob('*.md'))
    allowed += [p for p in root.glob('requirements*.txt')]
    allowed += [root/x for x in ['README.md','AGENTS.md','app.py','pytest.ini',
        'references/SOURCES.md','references/OR Final Project.pdf'] if (root/x).is_file()]
    return sorted(set(allowed))

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def build():
    submission=ROOT/'submission';review=ROOT/'review_package'
    submission.mkdir(exist_ok=True);review.mkdir(exist_ok=True)
    core=submission/'Final_Submission.zip';core_before=digest(core) if core.exists() else None
    sources=source_files()
    top={name:ROOT/'report/exports'/name for name in EXPORTS}
    top['Original_Research_Paper.pdf']=ROOT/'references/Yang_Lin_2025.pdf'
    top['Mini_Research_Paper.md']=ROOT/'report/final_paper.md'
    top['Presentation_Guide.md']=ROOT/'report/presentation_guide.md'
    source_hashes={p.relative_to(ROOT).as_posix():digest(p) for p in sources}
    outer_readme='''# Team 4 — final university submission

Mandatory deliverables: Mini_Research_Paper.pdf, Source_Code/ (Python source),
and Original_Research_Paper.pdf. Editable paper, offline presentation and guide
are supporting materials. Open Presentation.html directly; no internet is needed.
PDF has 11 main slides. PPTX includes two optional backups as faithful slide images.

Enter Source_Code/ for setup and commands in its README. All saved scientific
tables, figures, corrected synthetic data and trusted AI models are inside that
folder, avoiding duplicate Results copies. Results are simulations, not clinical
evidence. Complete publisher-workbook replay requires the documented official
supplement download; its separate reuse terms are unclear. The supplied original
article is CC BY 4.0, attributed to Yi Yang and Che-Yu Lin (2025), DOI
https://doi.org/10.32604/cmes.2025.064459. Source rights: Source_Code/docs/REDISTRIBUTION.md.

Team: Ahmed Attay Kamal 1230011; Ali Mahmoud Ahmed 1230338;
Ahmed Hassan Bahr 2210002. Team/reference/OCT methodology approved according
to the owner-supplied instructor record. No clinical validation is implied.
Repository: https://github.com/bahr74/OR-Training-Optimization
Deadline: 28 December 2026. No external submission has been performed.
'''
    review_manifest='''# Independent review manifest

Final paper (DOCX/PDF/Markdown), offline HTML deck, PDF/PPTX and ten-minute guide
are at the package root. Source_Code contains the full core/bonus source, tests,
dependencies, data/model manifests, saved result tables/figures, provenance,
individual reports, theory, validation records and document-generation scripts.
Original HTML design and embedded font assets are under Source_Code/report/templates.
The supplied paper design PDF is under Design_References/. These are owner-provided
private review assets, not independent instruction authority.

University assignment: Source_Code/references/OR Final Project.pdf.
Approved reference: Original_Research_Paper.pdf, CC BY 4.0.
Full test record: Source_Code/docs/validation/full_tests_20261204.xml.
Final QA: Source_Code/docs/validation/final_delivery.json.
Article/supplement rights and bootstrap: Source_Code/docs/REDISTRIBUTION.md.
No nested ZIPs, virtual environments, caches, credentials or publisher supplement
are included. Complete normalized publisher workbook data are also omitted.
All hashes are in SOURCE_SHA256.json and SHA256SUMS.json. Core ZIP is intentionally
excluded; its preservation fingerprint is in the final QA record.
'''
    def write_archive(path,prefix,is_review=False):
        with ZipFile(path,'w',ZIP_DEFLATED,compresslevel=7) as z:
            for name,p in top.items():z.write(p,prefix+name)
            for p in sources:z.write(p,prefix+'Source_Code/'+p.relative_to(ROOT).as_posix())
            z.writestr(prefix+'README.md',outer_readme)
            z.writestr(prefix+'SOURCE_SHA256.json',json.dumps(source_hashes,indent=2))
            z.writestr(prefix+'SHA256SUMS.json',json.dumps({n:digest(p) for n,p in top.items()},indent=2))
            if is_review:
                z.writestr(prefix+'REVIEW_MANIFEST.md',review_manifest)
                z.write(ROOT/'report/templates/Paper_Design_Reference.pdf',prefix+'Design_References/Paper_Design_Reference.pdf')
    with ZipFile(submission/'Python_Source_Code.zip','w',ZIP_DEFLATED,compresslevel=7) as z:
        for p in sources:z.write(p,'Source_Code/'+p.relative_to(ROOT).as_posix())
        z.writestr('Source_Code/SOURCE_SHA256.json',json.dumps(source_hashes,indent=2))
    write_archive(submission/'Team_4_OR_Final_Submission.zip','Team_4_OR_Final_Submission/')
    write_archive(review/'OR_Final_Review_Package.zip','OR_Final_Review_Package/',True)
    for name in ['Mini_Research_Paper.pdf','Mini_Research_Paper.docx','Original_Research_Paper.pdf']:
        shutil.copyfile(top[name],submission/name)
    (review/'REVIEW_MANIFEST.md').write_text(review_manifest,encoding='utf-8')
    if core.exists() and digest(core)!=core_before:raise RuntimeError('Protected core ZIP changed')
    receipt={p.relative_to(ROOT).as_posix():{'bytes':p.stat().st_size,'sha256':digest(p)} for p in [submission/'Team_4_OR_Final_Submission.zip',review/'OR_Final_Review_Package.zip',submission/'Python_Source_Code.zip']}
    (submission/'FINAL_PACKAGE_RECEIPT.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
    print(json.dumps({'source_files':len(sources),'archives':receipt},indent=2))

if __name__=='__main__':build()
