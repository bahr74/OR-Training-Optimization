"""Build a local academic handoff archive; never upload or mutate sources."""

import hashlib
import io
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from scripts.prepare_sources import verify_sources

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT/'submission/Final_Submission.zip'


def source_files():
    """Use an explicit allowlist to exclude environments, secrets and Git data."""
    files = []
    for name in ['src', 'scripts', 'tests', 'docs', 'data', 'references', 'results']:
        files += [p for p in (ROOT/name).rglob('*') if p.is_file()
                  and '__pycache__' not in p.parts
                  and p.suffix.lower() in {'.py', '.ps1', '.md', '.csv', '.json', '.png',
                                            '.svg', '.pdf', '.docx', '.xlsx', '.zip'}]
    files += list((ROOT/'report').glob('*.md'))
    files += [ROOT/name for name in ['README.md', 'AGENTS.md', 'pytest.ini',
              'requirements.txt', 'requirements-member1-lock.txt', 'requirements-documents.txt']]
    return sorted(set(files))


def main():
    verify_sources()
    contents = {}
    exports = ROOT/'report/exports'
    for name in ['Mini_Research_Paper.pdf', 'Mini_Research_Paper.docx', 'Project_Presentation.pptx']:
        contents[name] = (exports/name).read_bytes()
    contents['Yang_Lin_2025.pdf'] = (ROOT/'references/Yang_Lin_2025.pdf').read_bytes()
    # ZIP bytes remain in memory, avoiding a duplicate loose source-code archive.
    buffer = io.BytesIO()
    source = source_files()
    with ZipFile(buffer, 'w', ZIP_DEFLATED) as archive:
        for path in source:
            archive.write(path, path.relative_to(ROOT).as_posix())
    contents['Python_Source_Code.zip'] = buffer.getvalue()
    contents['SUBMISSION_README.txt'] = (
        'LOCAL ACADEMIC HANDOFF - 4 December 2026\n\n'
        'Mandatory university deliverables: individual mini research paper, Python code, '
        'main reference. This package includes the consolidated Mini_Research_Paper.pdf, '
        'Python_Source_Code.zip and Yang_Lin_2025.pdf. The university specifies individual '
        'papers; joint submission permission remains unconfirmed. Individual contribution '
        'reports are in report/member_1.md, member_2.md and member_3.md inside the source ZIP.\n\n'
        'Supporting optional files: editable DOCX and presentation PPTX. The source ZIP '
        'also contains source inputs, processed data, tests, results, figures, defense notes, '
        'instructions and final validation evidence. Unzip Python_Source_Code.zip into a '
        'new folder and follow README.md and docs/REPRODUCIBILITY.md.\n\n'
        'Original paper attribution and source rights: references/SOURCES.md. The local '
        'package grants no new rights to redistribute supplementary assets or the university '
        'statement publicly. Confirm permissions before external redistribution.\n\n'
        'Pending human decisions: instructor/reference approval, healthcare eligibility, '
        'team confirmation of exploratory constraints and individual/team arrangement. '
        'No clinical efficacy or physiological validation is claimed. No external upload '
        'or submission was performed. SHA256SUMS.txt checks all other outer package files.\n'
    ).encode('utf-8')
    contents['SHA256SUMS.txt'] = ''.join(
        f'{hashlib.sha256(data).hexdigest()}  {name}\n'
        for name, data in sorted(contents.items())
    ).encode('ascii')
    OUTPUT.parent.mkdir(exist_ok=True)
    with ZipFile(OUTPUT, 'w', ZIP_DEFLATED) as archive:
        for name, data in contents.items():
            archive.writestr(name, data)
    with ZipFile(OUTPUT) as archive:
        if archive.testzip() is not None:
            raise ValueError('submission archive CRC failure')
    print(f'Local package: {OUTPUT}')
    print(f'Source files: {len(source)}; outer entries: {len(contents)}')
    print(f'SHA-256: {hashlib.sha256(OUTPUT.read_bytes()).hexdigest()}')


if __name__ == '__main__':
    main()
