"""Read-only bundled Assimp verification. Uses existing pinned compiler/runtime."""
from pathlib import Path
import hashlib,json,subprocess,sys

root=Path(__file__).resolve().parents[2];out=Path(sys.argv[1]).resolve()
game=Path('/Users/visinescu/Applications/PZ Testing/Game/PZ Testing.app/Contents')
java=game/'PlugIns/jre-aarch64/Contents/Home/bin/java';jar=game/'Java/projectzomboid.jar'
lib=game/'Java/libjassimp.dylib';compiler=root/'.local/bridge-prototype/ecj-3.44.0.jar'
assert hashlib.sha256(compiler.read_bytes()).hexdigest()=='14c46ddc2e511c46c998da728f6a80f13a689c920f3832402f7ad150f6a6188d'
output=out/(sys.argv[2] if len(sys.argv)>2 else 'native-verification.json')
assert not output.exists();classes=out/'native-check';classes.mkdir(exist_ok=True)
subprocess.run([str(java),'-jar',str(compiler),'-17','-cp',str(jar),'-d',str(classes),str(Path(__file__).with_name('CheckT2Assets.java'))],check=True)
exports=json.loads((out/'exports.json').read_text())
result=subprocess.run([str(java),'--enable-native-access=ALL-UNNAMED','-cp',str(classes)+':'+str(jar),
    'CheckT2Assets',str(lib),*[str(out/a['path']) for a in exports['assets']]],capture_output=True,text=True)
(out/'native-check.log').write_text(result.stdout+'\n'+result.stderr)
assert result.returncode==0,result.stderr
rows=[json.loads(line) for line in result.stdout.splitlines() if line.startswith('{')]
assert len(rows)==len(exports['assets'])
reference=(out/'native-corners.tsv').read_text().splitlines()
bad=reference[0].split('\t');bad[5]=str(float(bad[5])+.25)
negative=classes/'bad-uv-corner.tsv';negative.write_text('\t'.join(bad)+'\n')
control=subprocess.run([str(java),'--enable-native-access=ALL-UNNAMED','-cp',str(classes)+':'+str(jar),
    'CheckT2Assets',str(lib),'--expected',str(negative),str(out/exports['assets'][0]['path'])],capture_output=True,text=True)
assert control.returncode!=0 and 'UV/normal/axis corner mismatch' in control.stderr
report=dict(scope='Offline actual bundled B42 importer; game not launched',models=rows,
    importer_flags=['FIND_INSTANCES','MAKE_LEFT_HANDED','LIMIT_BONE_WEIGHTS','TRIANGULATE',
                    'OPTIMIZE_MESHES','REMOVE_REDUNDANT_MATERIALS','JOIN_IDENTICAL_VERTICES'],
    single_mesh_per_fbx=True,all_native_meshes_below_65000=True,
    unit_normals_and_uv0=True,normalized_weights_max_four=True,
    exact_sampled_source_xyz_normals_engine_uv0=True,source_corners_checked=len(reference),
    bad_uv_corner_rejected=True,game_testing=False)
output.write_text(json.dumps(report,indent=2)+'\n')
print('T2_NATIVE_ASSET_PASS',len(rows),'files; maximum native vertices',max(r['vertices'] for r in rows))
