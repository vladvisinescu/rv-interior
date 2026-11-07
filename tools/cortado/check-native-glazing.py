"""Check all installed Cortado glazing with B42's actual FBX importer flags.

Usage: python3 THIS FRESH_OUTPUT
Writes actual imported vertices/cells for the GPU probe, not source-space guesses.
Uses immutable owner/face references; neither game nor Blender is launched.
"""
from pathlib import Path
import json,subprocess,sys
import review_contract as rc

out=Path(sys.argv[1]).resolve();assert not out.exists();out.mkdir(parents=True)
owners={'Split windshield -1 glass':10,'Split windshield 1 glass':10,
    'Rear door divided glass glass':14,'Driver cab door glass':2,'Passenger cab door glass':9,
    'Driver living window glass':6,'Passenger living window glass':13}
rows=[];records=[];coverage={}
for edition,ref in rc.reference()['editions'].items():
    found=set()
    for model,contract in ref['models'].items():
        path=rc.MOD_ROOT/'common/media/models_X/vehicles'/(model+'.fbx')
        faces,_=rc.assembly()['geometry'](path)
        points=set()
        for owner in contract['owners']:
            if owner['owner'] not in owners:continue
            found.add(owner['owner']);cell=owners[owner['owner']]
            group=faces[owner['start']:owner['start']+owner['count']]
            points.update((*c['p'],cell) for face in group for c in face)
        if not points:continue
        rows.extend(str(path)+'\t'+'\t'.join(map(str,p)) for p in sorted(points))
        records.append(dict(model=model,sha256=rc.sha(path),unique_glass_corners=len(points)))
    assert found==set(owners),(edition,found)
    coverage[edition]=len(found)
assert len(records)==24
fixture=out/'source-points.tsv';fixture.write_text('\n'.join(rows)+'\n')
game=Path('/Users/visinescu/Applications/PZ Testing/Game/PZ Testing.app/Contents')
java=game/'PlugIns/jre-aarch64/Contents/Home/bin/java';jar=game/'Java/projectzomboid.jar'
compiler=rc.ROOT/'.local/bridge-prototype/ecj-3.44.0.jar'
assert rc.sha(compiler)=='14c46ddc2e511c46c998da728f6a80f13a689c920f3832402f7ad150f6a6188d'
subprocess.run([str(java),'-jar',str(compiler),'-17','-cp',str(jar),'-d',str(out),
    str(rc.ROOT/'tools/cortado/CheckNativeCoordinates.java')],check=True)
command=[str(java),'--enable-native-access=ALL-UNNAMED','-cp',str(out)+':'+str(jar),
    'CheckNativeCoordinates',str(game/'Java/libjassimp.dylib'),str(fixture),str(out/'native-points.tsv')]
result=subprocess.run(command,capture_output=True,text=True)
(out/'native.txt').write_text(result.stdout+result.stderr)
assert result.returncode==0,result.stdout+result.stderr
negative=subprocess.run(command+['omit-handedness-control'],capture_output=True,text=True)
(out/'negative-control.txt').write_text(negative.stdout+negative.stderr)
assert negative.returncode!=0 and 'B42 handedness/source corner mismatch' in negative.stderr
(out/'checks.json').write_text(json.dumps(dict(importer='B42 FileTask_LoadMesh.loadFBX default flags',
    native_xyz='source X,Y,-Z',native_game_verified=False,assets=records,owners=coverage,
    source_points_sha256=rc.sha(fixture),native_points_sha256=rc.sha(out/'native-points.tsv'),
    omitted_handedness_rejected=True),indent=2)+'\n')
print('PASS 24 actual B42 glass meshes,',len(rows),'unique corners, 42 owners; omitted handedness rejected')
