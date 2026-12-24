"""Check, zip and stage a candidate. No extraction, mod selection or game launch."""
import hashlib
import io
import json
from pathlib import Path
import shlex
import subprocess
import zipfile
from check import check

REMOTE = """
from pathlib import Path
import hashlib, io, json, os, sys, tempfile, zipfile

root = Path('/home/deck/PZ-Instances/LivingWorld-42.23')
assert root.resolve() == root and (root / 'launch-living-world').is_file()
live = root / 'UserHome/Zomboid/mods'
old = live / 'RVInteriorRepair'
assert 'id=NomadWheels' in (old / '42/mod.info').read_text().splitlines()

def digest(data):
    return hashlib.sha256(data).hexdigest()

def active():
    files = [live / 'default.txt'] + sorted(p for p in old.rglob('*') if p.is_file())
    return {str(p.relative_to(live)): digest(p.read_bytes()) for p in files}

before = active()
blob = sys.stdin.buffer.read()
assert digest(blob) == sys.argv[1]
with zipfile.ZipFile(io.BytesIO(blob)) as archive:
    manifest = json.loads(archive.read("manifest.json"))
    assert len(archive.namelist()) == len(manifest)+1
    for name, sha in manifest.items():
        assert name.startswith(('42/', 'common/')) and '..' not in Path(name).parts
        assert digest(archive.read('NomadWheels/' + name)) == sha
folder = root / 'Staging' / 'NomadWheels'
assert folder.resolve() == folder
folder.mkdir(parents=True, exist_ok=True)
target = folder / (sys.argv[1][:16] + ".zip")
assert target.resolve() == target
if not target.exists():
    with tempfile.NamedTemporaryFile(dir=folder,delete=False) as tmp:
        tmp.write(blob)
    os.rename(tmp.name, target)
assert digest(target.read_bytes()) == sys.argv[1]
assert active() == before
print(target, sys.argv[1])
print(len(manifest),"staged files verified;",len(before),"active files and selection unchanged")
"""

def pack(stage):
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w") as archive:
        for path in sorted(stage.rglob("*")):
            if path.is_file():
                info = zipfile.ZipInfo(path.relative_to(stage).as_posix())
                archive.writestr(info, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED)
    return output.getvalue()

if __name__=="__main__":
    stage = check(Path.home() / "Zomboid/mods")
    data = pack(stage)
    checksum = hashlib.sha256(data).hexdigest()
    subprocess.run(["ssh","-o","BatchMode=yes","-o","ConnectTimeout=10","steamdeck",
                    "python3 -c "+shlex.quote(REMOTE)+" "+checksum], input=data, check=True)
