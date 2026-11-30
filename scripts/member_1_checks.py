"""Run the full suite and write portable test and publication-review evidence."""

from pathlib import Path
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from src.data_loader import source_hashes


def git(*arguments):
    """Read repository state without changing Git configuration or the index."""
    return subprocess.check_output(
        ['git', '-c', 'core.excludesfile=', *arguments], text=True,
    ).strip()


def main():
    root = Path.cwd()
    tables = root/'results/tables/member_1'
    scratch = root/'tmp/member_1_review'
    scratch.mkdir(parents=True, exist_ok=True)
    for name in ('pytest_summary.txt', 'pytest_results.xml', 'delivery_checks.json'):
        previous = tables/name
        archive = scratch/('previous_'+name)
        if previous.exists() and not archive.exists():
            archive.write_bytes(previous.read_bytes())

    run = subprocess.run(
        [sys.executable, '-m', 'pytest', '-ra',
         '--junitxml=tmp/member_1_review/pytest_results.xml'],
        text=True, capture_output=True,
    )
    raw_log = run.stdout+run.stderr
    (scratch/'pytest_raw.txt').write_text(raw_log, encoding='utf-8')

    def portable(text):
        for location in (str(root), root.as_posix()):
            text = text.replace(location, '.')
        return text

    (tables/'pytest_summary.txt').write_text(portable(raw_log), encoding='utf-8')
    xml_text = (scratch/'pytest_results.xml').read_text(encoding='utf-8')
    xml = ET.fromstring(portable(xml_text))
    for element in xml.iter():
        element.attrib.pop('hostname', None)
    ET.ElementTree(xml).write(tables/'pytest_results.xml', encoding='utf-8', xml_declaration=True)
    cases = list(xml.iter('testcase'))
    expected = sum(c.find('skipped') is not None and c.find('skipped').get('type') == 'pytest.xfail' for c in cases)
    skipped = sum(c.find('skipped') is not None for c in cases)-expected
    failures = sum(c.find('failure') is not None for c in cases)
    errors = sum(c.find('error') is not None for c in cases)
    summary = {'passed': len(cases)-expected-skipped-failures-errors,
               'expected_source_reproduction_failures': expected, 'ordinary_skips': skipped,
               'failures': failures, 'errors': errors, 'pytest_exit_code': run.returncode}

    manifest = json.loads((tables/'run_manifest.json').read_text(encoding='utf-8'))
    candidates = git('ls-files', '--cached', '--others', '--exclude-standard').splitlines()
    excluded_parts = {'.venv', 'venv', '__pycache__', '.pytest_cache', 'tmp', '.ipynb_checkpoints'}
    unwanted = [p for p in candidates if set(Path(p).parts).intersection(excluded_parts)
                or Path(p).name == '.env' or Path(p).suffix in {'.pyc', '.tmp'}]
    local_paths = []
    for name in candidates:
        file = Path(name)
        if file.suffix in {'.py', '.md', '.json', '.xml', '.txt', '.csv', '.ini'} and file.is_file():
            if re.search(r'(?<!\w)[A-Za-z]:[\\/]', file.read_text(encoding='utf-8-sig')):
                local_paths.append(name)
    # Only validate written Markdown links; ordinary code-span paths use root semantics.
    broken = []
    from urllib.parse import unquote
    for name in ['README.md', *[str(p) for p in Path('docs').glob('*.md')], 'report/member_1.md']:
        file = Path(name)
        for target in re.findall(r'!?\[[^\]]*\]\(([^)]+)\)', file.read_text(encoding='utf-8')):
            if '://' not in target and not target.startswith('#'):
                if not (file.parent/unquote(target.split('#')[0])).exists():
                    broken.append([name, target])
    protected = ['src/baseline.py', 'src/improvement.py', 'src/evaluation.py',
                 'docs/MEMBER_2.md', 'docs/MEMBER_3.md']
    branch = git('branch', '--show-current')
    checks = {'branch': branch, 'test_summary': summary,
              'original_sources_still_match': source_hashes(root) == manifest['source_hashes_before'],
              'other_member_files_unchanged': not bool(git('diff', 'HEAD', '--', *protected)),
              'staged_files': git('diff', '--cached', '--name-only').splitlines(),
              'unwanted_publication_candidates': unwanted, 'machine_specific_path_files': local_paths,
              'markdown_broken_links': broken,
              'figure_count': len(list((root/'results/figures/member_1').glob('*.png'))),
              'publication_actions_performed': False}
    (tables/'delivery_checks.json').write_text(json.dumps(checks, indent=2)+'\n', encoding='utf-8')
    (tables/'git_status.txt').write_text(git('status', '--short')+'\n', encoding='utf-8')
    print(portable(raw_log))
    print(json.dumps(checks, indent=2))
    if (run.returncode or not checks['original_sources_still_match']
            or not checks['other_member_files_unchanged'] or branch != 'member-1-model'
            or unwanted or local_paths or broken):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
