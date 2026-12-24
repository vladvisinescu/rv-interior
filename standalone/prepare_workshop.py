"""Generate one unpublished, private Workshop draft from the reviewed build.
No Steam connection, publishing identity, active mod installation or Deck access.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import struct
import tempfile
from audit import sha, review
from build import HERE, ROOT
from check import check

ART = HERE / 'workshop'
MOD = 'NomadWheels'
GAME = Path.home() / 'Applications/PZ Testing/Game/PZ Testing.app/Contents/Java'
PIN = 'a154930400196b2440cb677dc233871bd1f98328eae8810ac5c1ff2d8a3e5386'

def checksums(root):
    if root.is_symlink() or any(p.is_symlink() for p in root.rglob('*')):
        raise ValueError('Symlink in draft')
    return {str(p.relative_to(root)):sha(p) for p in sorted(root.rglob('*')) if p.is_file()}

def media():
    preview=ART/'preview.png'
    data=preview.read_bytes()
    if data[:8]!=b'\x89PNG\r\n\x1a\n' or struct.unpack('>II',data[16:24])!=(256,256) or len(data)>1000000:
        raise ValueError('Invalid Workshop preview')
    listing=(ART/'workshop.txt').read_text().splitlines()
    if [v for v in listing if v.startswith('visibility=')]!=['visibility=private'] or any(
            not line.startswith(('version=','title=','description=','tags=','visibility=')) for line in listing):
        raise ValueError('Draft must be private and have no Workshop ID')
    metadata=(ART/'mod.info').read_text().splitlines()
    if [v for v in metadata if v.startswith('id=')]!=['id='+MOD] or 'poster=poster.png' not in metadata:
        raise ValueError('Wrong mod ID or poster')
    archived={f['sha256'] for f in json.loads((ROOT/'upstream/manifest.json').read_text())['files']}
    for f in (preview,ART/'workshop.txt',ART/'mod.info'):
        if f.is_symlink() or sha(f) in archived:
            raise ValueError('Unexpected release asset')
    return preview

def prepare(stage,destination):
    preview=media()
    audit=review(stage,GAME)
    if audit['zip_sha256']!=PIN or audit!=json.loads((ART/'review.json').read_text()):
        raise ValueError('Build or audit changed. Review before preparing another draft.')
    base=stage/MOD
    source=checksums(base)
    dest=destination.expanduser().absolute()
    if dest.name!=MOD or dest.parent.name!='Workshop' or dest.is_symlink() or dest.parent.is_symlink():
        raise ValueError('Use a regular Workshop/NomadWheels directory')
    dest.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent,prefix='.nomad-') as tmp:
        draft=Path(tmp)/MOD
        content=draft/'Contents/mods'/MOD
        shutil.copytree(base,content,copy_function=shutil.copyfile)
        shutil.copyfile(ART/'mod.info',content/'42/mod.info')
        shutil.copyfile(preview,content/'42/poster.png')
        shutil.copyfile(preview,draft/'preview.png')
        shutil.copyfile(ART/'workshop.txt',draft/'workshop.txt')
        source['42/mod.info']=sha(ART/'mod.info')
        source['42/poster.png']=sha(preview)
        expected={'Contents/mods/'+MOD+'/'+path:digest for path,digest in source.items()}
        expected.update({'preview.png':sha(preview),'workshop.txt':sha(ART/'workshop.txt')})
        if checksums(draft)!=expected:
            raise ValueError('Unreviewed files in draft')
        if dest.exists():
            if checksums(dest)!=expected:
                raise FileExistsError('Existing draft differs. Preserving its metadata, ID and edits.')
        else:
            draft.rename(dest)
        if checksums(dest)!=expected:
            raise ValueError('Verification failed')
        print('Private draft verified',dest,len(expected),'files')
        print('Manifest digest',hashlib.sha256(json.dumps(expected,sort_keys=True).encode()).hexdigest())

if __name__=='__main__':
    if not __debug__:raise SystemExit('Run with assertions enabled')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--destination',type=Path,default=ROOT/'.local/Workshop'/MOD)
    args=parser.parse_args()
    prepare(check(Path.home()/'Zomboid/mods'),args.destination)
