"""Restore omitted publisher inputs, verify their hashes, never overwrite sources."""
import argparse
import hashlib
import io
from pathlib import Path
import re
from urllib.request import Request, urlopen
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
URL='https://www.techscience.com/uploads/attached/file/20250605/20250605155259_92086.zip'

def restore(root=ROOT, download=False):
    root=Path(root)
    rows=re.findall(r'\| `([^`]+)` \| (\d+) \| `([0-9a-f]{64})` \|',
                    (root/'references/SOURCES.md').read_text(encoding='utf-8'))
    expected={name:(int(size),digest) for name,size,digest in rows}
    if len(expected)!=5:raise ValueError('Expected five source provenance records')
    def checked_write(relative,data):
        size,digest=expected[relative]
        if len(data)!=size or hashlib.sha256(data).hexdigest()!=digest:
            raise ValueError('Fingerprint mismatch: '+relative)
        target=root/relative
        if target.exists():
            if target.read_bytes()!=data:raise ValueError('Existing source differs: '+relative)
        else:
            target.parent.mkdir(parents=True,exist_ok=True)
            with target.open('xb') as file:file.write(data)
    paper=root/'references/Yang_Lin_2025.pdf'
    if not paper.exists():
        supplied=root.parent/'Original_Research_Paper.pdf'
        if not supplied.exists():raise FileNotFoundError('Place the supplied Original_Research_Paper.pdf next to Source_Code')
        checked_write('references/Yang_Lin_2025.pdf',supplied.read_bytes())
    archive=root/'references/supplementary_92086.zip'
    if not archive.exists():
        if not download:raise FileNotFoundError('Supplementary inputs omitted for unclear reuse terms. Re-run with --download to retrieve official publisher files for local research.')
        request=Request(URL,headers={'User-Agent':'Mozilla/5.0','Referer':'https://www.techscience.com/CMES/v143n3/62812/html'})
        with urlopen(request,timeout=60) as response:data=response.read()
        checked_write('references/supplementary_92086.zip',data)
    with ZipFile(io.BytesIO(archive.read_bytes())) as z:
        if z.testzip():raise ValueError('Publisher archive CRC failure')
        for name,target in [('Supplementary material.docx','references/Supplementary material.docx'),
                            ('Supplementary data.xlsx','data/raw/Supplementary data.xlsx')]:
            checked_write(target,z.read('TSP_CMES_64459-s001/'+name))
    from scripts.prepare_sources import verify_sources
    print('Verified',len(verify_sources(root)),'immutable sources; original files never overwritten.')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--download',action='store_true',help='Retrieve publisher supplement for local research')
    args=parser.parse_args();restore(download=args.download)
