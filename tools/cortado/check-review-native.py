"""Import staged review models with isolated PZ's bundled Assimp; no game launch.

Read /Users/visinescu/Applications/PZ Testing/AGENTS.md before use.
Usage: python3 tools/cortado/check-review-native.py STAGE_ROOT [EDITION ...]
Uses only the existing pinned compiler; never downloads or installs Java.
"""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[2]
GAME=Path('/Users/visinescu/Applications/PZ Testing/Game/PZ Testing.app/Contents')
JAVA=GAME/'PlugIns/jre-aarch64/Contents/Home/bin/java'
JAR=GAME/'Java/projectzomboid.jar';LIB=GAME/'Java/libjassimp.dylib'
COMPILER=ROOT/'.local/bridge-prototype/ecj-3.44.0.jar'
assert hashlib.sha256(COMPILER.read_bytes()).hexdigest()=='14c46ddc2e511c46c998da728f6a80f13a689c920f3832402f7ad150f6a6188d'
stage=Path(sys.argv[1]).resolve();classes=stage/'native';classes.mkdir(exist_ok=True)
subprocess.run([str(JAVA),'-jar',str(COMPILER),'-17','-cp',str(JAR),'-d',str(classes),
    str(ROOT/'tools/cortado/doors/CheckNativeDoor.java'),str(ROOT/'tools/cortado/CheckNativeNormals.java'),str(ROOT/'tools/cortado/CheckNativeScripts.java')],check=True)
base=[str(JAVA),'--enable-native-access=ALL-UNNAMED','-cp',str(classes)+':'+str(JAR)]
logs=[]
sys.path.insert(0,str(ROOT/'tools/cortado'))
from six_variants import EDITIONS
editions=tuple(sys.argv[2:]) or (EDITIONS if (stage/'NightcapStock').exists() else ('Nightcap','Sunbrew','CriticalBrew'))
assert editions and set(editions)<=set(EDITIONS)
for edition in editions:
    models=stage/edition/'models';prefix='Cortado_'+edition
    manifest=json.loads((stage/edition/'manifest.json').read_text())
    names=[prefix,prefix+'_FixedShell','Cortado_WheelDriver','Cortado_WheelPassenger']
    result=subprocess.run(base+['CheckNativeNormals',str(LIB)]+[str(models/(n+'.fbx')) for n in names],
                          check=True,capture_output=True,text=True)
    logs.append(result.stdout)
    for side in ('Driver','Passenger','Rear'):
        asset=next(a for a in manifest['assets'] if a['name']==prefix+'_'+side+'Door')
        pivot=[str(v) for v in asset['pivot_fbx']]
        result=subprocess.run(base+['CheckNativeDoor',str(LIB),'--side',side,'--pivot',*pivot,
                str(models/(prefix+'_'+side+'Door.fbx'))],check=True,capture_output=True,text=True)
        logs.append(result.stdout)
# Deliberately wrong source pivot must fail the same native skinning check.
negative=subprocess.run(base+['CheckNativeDoor',str(LIB),'--pivot','0','0','0',
    str(stage/editions[0]/'models'/('Cortado_'+editions[0]+'_DriverDoor.fbx'))],capture_output=True,text=True)
assert negative.returncode!=0 and 'Unexpected hinge pivot' in negative.stderr, 'Wrong pivot accepted'
logs.append('PASS negative control: incorrect native hinge pivot rejected\n')
result=subprocess.run(base+['CheckNativeScripts']+[str((ROOT/'packages/Cortado')/'common/media/scripts/vehicles'/('Cortado65'+e+'.txt')) for e in editions],capture_output=True,text=True)
assert result.returncode == 0, result.stderr
logs.append(result.stdout)
(stage/'native-verification.log').write_text(''.join(logs))
print(''.join(logs))
