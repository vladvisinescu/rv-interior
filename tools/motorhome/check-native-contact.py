"""Check actual B42 contact UV import without launching a game; classes ignored."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[2]
GAME=Path('/Users/visinescu/Applications/PZ Testing/Game/PZ Testing.app/Contents')
JAVA=GAME/'PlugIns/jre-aarch64/Contents/Home/bin/java'
JAR=GAME/'Java/projectzomboid.jar'
COMPILER=ROOT/'.local/bridge-prototype/ecj-3.44.0.jar'
assert hashlib.sha256(COMPILER.read_bytes()).hexdigest()=='14c46ddc2e511c46c998da728f6a80f13a689c920f3832402f7ad150f6a6188d'
out=Path(sys.argv[1]).resolve();out.mkdir(parents=True,exist_ok=True)
stages=[Path(s).resolve() for s in sys.argv[2:]]
paths=[p for stage in stages for p in sorted((stage/'models').glob('NW_Finished*.fbx'))]
assert paths
subprocess.run([str(JAVA),'-jar',str(COMPILER),'-17','-cp',str(JAR),'-d',str(out),str(ROOT/'tools/motorhome/CheckNativeContact.java')],check=True)
r=subprocess.run([str(JAVA),'--enable-native-access=ALL-UNNAMED','-cp',str(out)+':'+str(JAR),'CheckNativeContact',str(GAME/'Java/libjassimp.dylib'),*map(str,paths)],capture_output=True,text=True)
(out/'native-contact.txt').write_text(r.stdout+r.stderr);print(r.stdout,end='');assert r.returncode==0,r.stderr
records=[]
for path in paths:
    match=re.search(r'^PASS '+re.escape(str(path))+r': (\d+) imported vertices; (\d+) contact receivers; (\d+) unbaked sentinels',r.stdout,re.M)
    assert match
    records.append(dict(name=path.stem,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                        imported_vertices=int(match[1]),receivers=int(match[2]),sentinels=int(match[3])))
for stage in stages:
    names={p.stem for p in (stage/'models').glob('*.fbx')}
    (stage/'native-contact-checks.json').write_text(json.dumps([r for r in records if r['name'] in names],indent=2)+'\n')
