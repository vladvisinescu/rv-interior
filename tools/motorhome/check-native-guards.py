"""Check every guard owner's extrema through the actual B42 import flags."""
from pathlib import Path
import hashlib,json,subprocess,sys
from bodywork_contract import ROOT

payload,guard_stage,out=map(lambda p:Path(p).resolve(),sys.argv[1:]);assert not out.exists();out.mkdir(parents=True)
gm=json.loads((guard_stage/'manifest.json').read_text());rows=[];records=[]
for a in gm['assets']:
    source=guard_stage/a['file'];assert hashlib.sha256(source.read_bytes()).hexdigest()==a['sha256']
    data=json.loads(source.read_text());points=set()
    for owner in data['owners']:
        corners=[tuple(c['p']) for f in data['faces'][slice(*owner['faces'])] for c in f]
        for axis in range(3):
            points.add(min(corners,key=lambda p:p[axis]));points.add(max(corners,key=lambda p:p[axis]))
    model=payload/'common/media/models_X/vehicles'/(a['name']+'.fbx')
    rows.extend(str(model)+'\t'+'\t'.join(map(str,p)) for p in sorted(points))
    records.append(dict(name=a['name'],owners=len(data['owners']),extreme_points=len(points),sha256=hashlib.sha256(model.read_bytes()).hexdigest()))
fixture=out/'source-points.tsv';fixture.write_text('\n'.join(rows)+'\n')
game=Path('/Users/visinescu/Applications/PZ Testing/Game/PZ Testing.app/Contents')
java=game/'PlugIns/jre-aarch64/Contents/Home/bin/java';jar=game/'Java/projectzomboid.jar';compiler=ROOT/'.local/bridge-prototype/ecj-3.44.0.jar'
assert hashlib.sha256(compiler.read_bytes()).hexdigest()=='14c46ddc2e511c46c998da728f6a80f13a689c920f3832402f7ad150f6a6188d'
subprocess.run([str(java),'-jar',str(compiler),'-17','-cp',str(jar),'-d',str(out),str(ROOT/'tools/motorhome/CheckNomadGlazing.java')],check=True)
command=[str(java),'--enable-native-access=ALL-UNNAMED','-cp',str(out)+':'+str(jar),'CheckNomadGlazing',str(game/'Java/libjassimp.dylib'),str(fixture)]
result=subprocess.run(command,capture_output=True,text=True);(out/'native.txt').write_text(result.stdout+result.stderr)
assert result.returncode==0,result.stdout+result.stderr
negative=subprocess.run(command+['omit-handedness-control'],capture_output=True,text=True)
assert negative.returncode!=0 and 'handedness/source corner mismatch' in negative.stderr
(out/'checks.json').write_text(json.dumps(dict(assets=records,omitted_handedness_rejected=True,scope='Every guard owner sampled at XYZ extrema; source corner signature separately covers every face/normal/UV'),indent=2)+'\n')
print('PASS actual B42 guard import:',len(records),'variants,',sum(r['owners'] for r in records),'owners,',len(rows),'extreme points; omitted handedness rejected')
