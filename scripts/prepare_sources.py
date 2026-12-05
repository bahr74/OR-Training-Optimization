"""Verify immutable inputs; explicitly retrieve only the missing publisher ZIP."""

import argparse
import hashlib
import io
from pathlib import Path
import re
from urllib.request import Request, urlopen
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = 'references/supplementary_92086.zip'
URL = 'https://www.techscience.com/uploads/attached/file/20250605/20250605155259_92086.zip'


def verify_sources(root=ROOT, download_missing_archive=False):
    """Check recorded SHA-256 and ZIP members without replacing original inputs."""
    root = Path(root)
    records = re.findall(r'\| `([^`]+)` \| (\d+) \| `([0-9a-f]{64})` \|',
                         (root/'references/SOURCES.md').read_text(encoding='utf-8'))
    if len(records) != 5:
        raise ValueError('expected all five immutable source fingerprints')
    hashes = {}
    for relative, size, expected in records:
        path = root/relative
        if not path.exists() and relative == ARCHIVE and download_missing_archive:
            request = Request(URL, headers={'User-Agent': 'Mozilla/5.0',
                              'Referer': 'https://www.techscience.com/CMES/v143n3/62812/html'})
            with urlopen(request, timeout=60) as response:
                content = response.read()
            if len(content) != int(size) or hashlib.sha256(content).hexdigest() != expected:
                raise ValueError('download fingerprint mismatch; no source file was written')
            with ZipFile(io.BytesIO(content)) as archive:
                if archive.testzip() is not None:
                    raise ValueError('download archive CRC failure')
            with path.open('xb') as file:
                file.write(content)
        if not path.is_file():
            raise FileNotFoundError(f'Missing input: {relative}. See docs/REPRODUCIBILITY.md; '
                                    'use --download-missing-archive for the publisher ZIP.')
        content = path.read_bytes()
        actual = hashlib.sha256(content).hexdigest()
        if len(content) != int(size) or actual != expected:
            raise ValueError(f'Immutable source mismatch: {relative}; original was not overwritten')
        hashes[relative] = actual
    with ZipFile(root/ARCHIVE) as archive:
        if archive.testzip() is not None:
            raise ValueError('publisher ZIP CRC failure')
        for name, target in [('Supplementary material.docx', 'references/Supplementary material.docx'),
                             ('Supplementary data.xlsx', 'data/raw/Supplementary data.xlsx')]:
            if archive.read('TSP_CMES_64459-s001/'+name) != (root/target).read_bytes():
                raise ValueError(f'Extracted source differs from publisher ZIP: {target}')
    return hashes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--download-missing-archive', action='store_true')
    args = parser.parse_args()
    for path, digest in verify_sources(download_missing_archive=args.download_missing_archive).items():
        print(f'{digest}  {path}')
    print('All five source hashes, archive CRC and both extracted members verified.')


if __name__ == '__main__':
    main()
