"""Check all staged Nomad fixed/rigid meshes using the isolated B42 importer."""
import hashlib,json,subprocess,sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
GAME=Path('/Users/visinescu/Applications/PZ Testing/Game/PZ Testing.app/Contents')
JAVA=GAME/'PlugIns/jre-aarch64/Contents/Home/bin/java';JAR=GAME/'Java/projectzomboid.jar'
COMPILER=ROOT/'.local/bridge-prototype/ecj-3.44.0.jar'
assert hashlib.sha256(COMPILER.read_bytes()).hexdigest()=='14c46ddc2e511c46c998da728f6a80f13a689c920f3832402f7ad150f6a6188d'
out=Path(sys.argv[1]).resolve();out.mkdir(parents=True,exist_ok=True)
stages=[Path(p).resolve() for p in sys.argv[2:]];assert stages
subprocess.run([str(JAVA),'-jar',str(COMPILER),'-17','-cp',str(JAR),'-d',str(out),
    str(ROOT/'tools/motorhome/CheckNomadDoor.java'),str(ROOT/'tools/cortado/CheckNativeNormals.java')],check=True)
paths=[];reports=[];logs=[];negative_reports=[]
for stage in stages:
    manifest=json.loads((stage/'manifest.json').read_text());assets=[]
    for row in manifest['assets']:
        for part in row['parts']:
            path=stage/'models'/(part['name']+'.fbx');assert hashlib.sha256(path.read_bytes()).hexdigest()==part['sha256'];paths.append(path)
            if part['group']=='fixed':continue
            args=[str(JAVA),'--enable-native-access=ALL-UNNAMED','-cp',str(out)+':'+str(JAR),'CheckNomadDoor',str(GAME/'Java/libjassimp.dylib'),
                '--side',part['side'],'--clip',part['clip'],'--pivot',*map(str,part['pivot_fbx']),str(path)]
            r=subprocess.run(args,capture_output=True,text=True);logs.append(r.stdout+r.stderr)
            (out/'native-doors.txt').write_text(''.join(logs));assert r.returncode==0,r.stdout+r.stderr
            assets.append(dict(name=part['name'],sha256=part['sha256'],result=r.stdout.strip()))
            if len(assets)==1:
                faults=[]
                wrong_pivot=args.copy();idx=wrong_pivot.index('--pivot')+1;wrong_pivot[idx]=str(float(wrong_pivot[idx])+1)
                wrong_side=args.copy();wrong_side[wrong_side.index('--side')+1]='Passenger'
                fixed_mesh=args.copy();fixed_mesh[-1]=str(stage/'models'/(row['name']+'.fbx'))
                for fault,command,reason in (('wrong family pivot',wrong_pivot,'Unexpected hinge pivot'),
                    ('wrong hinge identity',wrong_side,'Expected VehicleSkeleton'),('static mesh in leaf slot',fixed_mesh,'Native vehicle skeleton marker missing')):
                    rejected=subprocess.run(command,capture_output=True,text=True)
                    assert rejected.returncode!=0 and reason in rejected.stderr,rejected.stdout+rejected.stderr
                    faults.append(dict(fault=fault,rejected=True,reason=reason))
                negative_reports.append(dict(stage=str(stage),model=part['name'],controls=faults))
    reports.append((stage,assets))
r=subprocess.run([str(JAVA),'--enable-native-access=ALL-UNNAMED','-cp',str(out)+':'+str(JAR),'CheckNativeNormals',str(GAME/'Java/libjassimp.dylib'),*map(str,paths)],capture_output=True,text=True)
(out/'native-normals.txt').write_text(r.stdout+r.stderr);assert r.returncode==0,r.stdout+r.stderr
for stage,assets in reports:(stage/'native-door-checks.json').write_text(json.dumps(assets,indent=2)+'\n')
(out/'native-negative-controls.json').write_text(json.dumps(negative_reports,indent=2)+'\n')
print(''.join(logs)+r.stdout,end='')
