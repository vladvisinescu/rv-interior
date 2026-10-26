"""Run the isolated B42 importer against motorhome bodies and road wheels.

Does not launch a game. Uses the existing hash-pinned development compiler.
Logs/classes remain ignored. Historical normals must not be inferred from FBX
syntax alone: the motorhome's indexed per-corner layer is already supported.
"""
import hashlib
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
GAME = Path('/Users/visinescu/Applications/PZ Testing/Game/PZ Testing.app/Contents')
JAVA = GAME / 'PlugIns/jre-aarch64/Contents/Home/bin/java'
JAR = GAME / 'Java/projectzomboid.jar'
COMPILER = ROOT / '.local/bridge-prototype/ecj-3.44.0.jar'
assert hashlib.sha256(COMPILER.read_bytes()).hexdigest() == '14c46ddc2e511c46c998da728f6a80f13a689c920f3832402f7ad150f6a6188d'
out = Path(sys.argv[1]).resolve()
out.mkdir(parents=True, exist_ok=True)
subprocess.run([str(JAVA), '-jar', str(COMPILER), '-17', '-cp', str(JAR), '-d', str(out),
                str(ROOT / 'tools/cortado/CheckNativeNormals.java')], check=True)
models = ROOT / 'common/media/models_X/vehicles'
paths = sorted(models.glob('NW_Finished*.fbx')) + [models / ('NW_CamperWheel' + s + '.fbx') for s in ('Left', 'Right')]
assert len(paths) == 10
result = subprocess.run([str(JAVA), '--enable-native-access=ALL-UNNAMED', '-cp', str(out) + ':' + str(JAR),
                         'CheckNativeNormals', str(GAME / 'Java/libjassimp.dylib'), *map(str, paths)],
                        capture_output=True, text=True)
(out / 'native-import.txt').write_text(result.stdout + result.stderr)
print(result.stdout, end='')
assert result.returncode == 0, result.stderr
