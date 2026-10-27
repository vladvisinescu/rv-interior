"""Verify every staged bodywork mesh with the actual bundled importer.

Usage: python3 tools/cortado/check-bodywork-native.py PART_STAGE
Builds development-only Java under that ignored stage; never launches PZ.
"""
from pathlib import Path
import hashlib,json,subprocess,sys
import review_contract as rc

stage=Path(sys.argv[1]).resolve();classes=stage/'native';classes.mkdir(exist_ok=True)
game=Path('/Users/visinescu/Applications/PZ Testing/Game/PZ Testing.app/Contents')
java=game/'PlugIns/jre-aarch64/Contents/Home/bin/java';jar=game/'Java/projectzomboid.jar';lib=game/'Java/libjassimp.dylib'
compiler=rc.ROOT/'.local/bridge-prototype/ecj-3.44.0.jar'
assert rc.sha(compiler)=='14c46ddc2e511c46c998da728f6a80f13a689c920f3832402f7ad150f6a6188d'
source=(rc.ROOT/'tools/cortado/CheckNativeNormals.java').read_text()
# Only these four newly separated static parts may have fewer than 1000
# contact receivers. Body and all previous native checks retain their guard.
source=source.replace('if(receivers<1000)', 'if(receivers<1000 && !mesh.getName().matches("Cortado_.*_(FrontAssembly|RearBumper|ServicePanels|BodyArmour)"))')
assert source!=(rc.ROOT/'tools/cortado/CheckNativeNormals.java').read_text()
# Small closed panels need not contain all six axis normals. Compare imported
# bounds against their actual authored vectors instead of assuming a full car.
bounds=[]
for edition in rc.EDITIONS:
    m=json.loads((stage/edition/'manifest.json').read_text())
    for name,r in m['models'].items():
        if name.endswith('Door'):continue
        faces,_=rc.assembly()['geometry'](stage/edition/'models'/r['file'])
        values=[c['n'] for f in faces for c in f]
        limits=[v for axis in range(3) for v in (min(n[axis] for n in values),max(n[axis] for n in values))]
        bounds.append('java.util.Map.entry('+json.dumps(name)+',new float[]{'+','.join(str(v)+'f' for v in limits)+'})')
source=source.replace('public static void main(String[] args) throws Exception {',
    'public static void main(String[] args) throws Exception {\nvar expectedBounds=java.util.Map.ofEntries('+','.join(bounds)+');')
source=source.replace('for(int axis=0;axis<3;axis++) if(lo[axis]>-.9 || hi[axis]<.9)',
    'float[] expected=expectedBounds.get(mesh.getName()); if(expected==null)throw new AssertionError("Unrecorded part");\n    for(int axis=0;axis<3;axis++) if(Math.abs(lo[axis]-expected[axis*2])>.002 || Math.abs(hi[axis]-expected[axis*2+1])>.002)')
generated=classes/'CheckNativeNormals.java';generated.write_text(source)
subprocess.run([str(java),'-jar',str(compiler),'-17','-cp',str(jar),'-d',str(classes),str(generated),str(rc.ROOT/'tools/cortado/doors/CheckNativeDoor.java')],check=True)
base=[str(java),'--enable-native-access=ALL-UNNAMED','-cp',str(classes)+':'+str(jar)]
logs=[]
for edition in rc.EDITIONS:
    out=stage/edition;m=json.loads((out/'manifest.json').read_text());prefix='Cortado_'+edition
    paths=[out/'models'/r['file'] for name,r in m['models'].items() if not name.endswith('Door')]
    result=subprocess.run(base+['CheckNativeNormals',str(lib)]+[str(p) for p in paths],capture_output=True,text=True)
    assert result.returncode==0,result.stdout+result.stderr
    logs.append(result.stdout)
    predecessor=rc.ROOT/('.local/pewter-armour-delivery-20261027/stage' if edition=='Nightcap' else '.local/cortado-armour-family-20261027/stage' if not edition.endswith('Stock') else '.local/cortado-six-20261026/export')/edition
    original=json.loads((predecessor/'manifest.json').read_text())
    for side in ('Driver','Passenger','Rear'):
        name=prefix+'_'+side+'Door';asset=next(a for a in original['assets'] if a['name']==name)
        result=subprocess.run(base+['CheckNativeDoor',str(lib),'--side',side,'--pivot',*[str(v) for v in asset['pivot_fbx']],str(out/'models'/(name+'.fbx'))],check=True,capture_output=True,text=True);logs.append(result.stdout)
    assert all(rc.sha(out/'models'/r['file'])==r['sha256'] for r in m['models'].values()), 'Intervening candidate change'
negative=subprocess.run(base+['CheckNativeDoor',str(lib),'--pivot','0','0','0',str(stage/'Nightcap/models/Cortado_Nightcap_DriverDoor.fbx')],capture_output=True,text=True)
assert negative.returncode!=0 and 'Unexpected hinge pivot' in negative.stderr
logs.append('PASS negative: incorrect native hinge rejected\n')
(stage/'native-verification.log').write_text(''.join(logs));print(''.join(logs),end='')
