"""Run the isolated B42 importer against motorhome bodies and road wheels.

Does not launch a game. Uses the existing hash-pinned development compiler.
Logs/classes remain ignored. Historical normals must not be inferred from FBX
syntax alone: the motorhome's indexed per-corner layer is already supported.
"""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
GAME = Path('/Users/visinescu/Applications/PZ Testing/Game/PZ Testing.app/Contents')
JAVA = GAME / 'PlugIns/jre-aarch64/Contents/Home/bin/java'
JAR = GAME / 'Java/projectzomboid.jar'
COMPILER = ROOT / '.local/bridge-prototype/ecj-3.44.0.jar'
assert hashlib.sha256(COMPILER.read_bytes()).hexdigest() == '14c46ddc2e511c46c998da728f6a80f13a689c920f3832402f7ad150f6a6188d'
args=sys.argv[1:];assembly='--assembly' in args
if assembly:args.remove('--assembly')
out = Path(args[0]).resolve()
out.mkdir(parents=True, exist_ok=True)
subprocess.run([str(JAVA), '-jar', str(COMPILER), '-17', '-cp', str(JAR), '-d', str(out),
                str(ROOT / 'tools/cortado/CheckNativeNormals.java')], check=True)
models = ROOT / 'common/media/models_X/vehicles'
paths = ([p for directory in args[1:] for p in sorted(Path(directory).glob('NW_Finished*.fbx'))]
         if len(args)>1 else sorted(models.glob('NW_Finished*.fbx')))
paths += [models / ('NW_CamperWheel' + s + '.fbx') for s in ('Left', 'Right')]
assert len(paths) == (34 if assembly else 10)
result = subprocess.run([str(JAVA), '--enable-native-access=ALL-UNNAMED', '-cp', str(out) + ':' + str(JAR),
                         'CheckNativeNormals', str(GAME / 'Java/libjassimp.dylib'), *map(str, paths)],
                        capture_output=True, text=True)
(out / 'native-import.txt').write_text(result.stdout + result.stderr)
print(result.stdout, end='')
assert result.returncode == 0, result.stderr
records=[]
for path in paths:
    match=re.search(r'^PASS '+re.escape(str(path))+r': (\d+) imported vertices,',result.stdout,re.M)
    assert match, 'Missing actual import result: '+str(path)
    records.append(dict(path=str(path),name=path.stem,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                        imported_vertices=int(match.group(1))))
(out/'native-import.json').write_text(json.dumps(records,indent=2)+'\n')
for directory in args[1:]:
    stage=Path(directory).parent
    selected=[r for r in records if Path(r['path']).parent==Path(directory)]
    assert len(selected)==(32 if assembly else 4)
    (stage/'native-import-checks.json').write_text(json.dumps(selected,indent=2)+'\n')
