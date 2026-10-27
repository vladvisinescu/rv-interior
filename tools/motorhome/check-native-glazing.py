"""Native handedness regression; raw Assimp defaults are insufficient evidence.

Use the isolated FileTask_LoadMesh B42 flags, checking every unique authored
glass corner in the static bodies and rear leaves. Omitted handedness must fail.
Usage: python3 THIS PAYLOAD FRESH_OUTPUT
"""
from pathlib import Path
import hashlib,json,subprocess,sys
from bodywork_contract import committed
from door_geometry import ROOT,faces

payload=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve();assert not out.exists();out.mkdir(parents=True)
manifest=json.loads((payload/'manifest.json').read_text())
reference=json.loads(committed('7f1816e','tools/motorhome/finished-native-assets.json'))
rows=[];records=[]
for asset in manifest['assets']:
    ref=next(a for a in reference['assets'] if a['name']==asset['name'])
    glass={a['tile'] for a in ref['materials'] if a['surface']=='glass'}
    for part in asset['parts']:
        path=payload/'common/media/models_X/vehicles'/(part['name']+'.fbx')
        polygons,_=faces(path.read_bytes())
        points={tuple(c['p']) for face in polygons
            if int(face[0]['uv'][0][0]*8)+int(face[0]['uv'][0][1]*16)*8 in glass for c in face}
        if not points:continue
        rows += [str(path)+'\t'+'\t'.join(map(str,p)) for p in sorted(points)]
        records.append(dict(name=part['name'],sha256=part['sha256'],unique_glass_corners=len(points)))
assert len(records)==16
fixture=out/'source-points.tsv';fixture.write_text('\n'.join(rows)+'\n')
game=Path('/Users/visinescu/Applications/PZ Testing/Game/PZ Testing.app/Contents')
java=game/'PlugIns/jre-aarch64/Contents/Home/bin/java';jar=game/'Java/projectzomboid.jar'
compiler=ROOT/'.local/bridge-prototype/ecj-3.44.0.jar'
assert hashlib.sha256(compiler.read_bytes()).hexdigest()=='14c46ddc2e511c46c998da728f6a80f13a689c920f3832402f7ad150f6a6188d'
subprocess.run([str(java),'-jar',str(compiler),'-17','-cp',str(jar),'-d',str(out),str(ROOT/'tools/motorhome/CheckNomadGlazing.java')],check=True)
command=[str(java),'--enable-native-access=ALL-UNNAMED','-cp',str(out)+':'+str(jar),'CheckNomadGlazing',str(game/'Java/libjassimp.dylib'),str(fixture)]
checked=subprocess.run(command,capture_output=True,text=True);(out/'native.txt').write_text(checked.stdout+checked.stderr)
assert checked.returncode==0,checked.stdout+checked.stderr
control=subprocess.run(command+['omit-handedness-control'],capture_output=True,text=True);(out/'negative-control.txt').write_text(control.stdout+control.stderr)
assert control.returncode!=0 and 'handedness/source corner mismatch' in control.stderr
result=dict(importer='B42 FileTask_LoadMesh exact default FBX flags',native_xyz='source X,Y,-Z',
    source_space_recovery='vec3(vertex.x,vertex.y,-vertex.z)',assets=records,omitted_handedness_rejected=True)
(out/'checks.json').write_text(json.dumps(result,indent=2)+'\n')
print('PASS',len(records),'native glass meshes,',len(rows),'unique glass corners; omitted handedness rejected')
