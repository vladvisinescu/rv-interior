"""Installed assembly conservation and source-derived guard corruption checks."""
from pathlib import Path
import copy,hashlib,json,shutil,sys,tempfile
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools/motorhome'))
from bodywork_contract import check_assembly,corner_signature
from door_geometry import faces
from door_fbx import rewrite_geometry
manifest=json.loads((ROOT/'tools/motorhome/finished-native-assets.json').read_text())
if not manifest.get('assembly'):
    print('Nomad assembly promotion not installed; predecessor contracts apply')
    raise SystemExit
reference=ROOT/'tools/motorhome/windshield-guard-reference.json'
assert hashlib.sha256(reference.read_bytes()).hexdigest()=='b916cf426d25a3815e652610423323a89f3bfeb248b463073721c838635d7b3c'
guards=json.loads(reference.read_text())['assets']
assert len(guards)==4
for asset in manifest['assets']:
    guard=asset.get('windshield_guard')
    assert bool(guard)==('Armored' in asset['name'])
    if guard:assert guard==guards[asset['name']]
    assert len(asset['parts'])==4 and {p['group'] for p in asset['parts']}=={'fixed','left_cab','right_cab','rear'}
    assert all(0<p['imported_vertices']<65000 for p in asset['parts'])
    check_assembly(ROOT,asset,guard)
asset=next(a for a in manifest['assets'] if a.get('windshield_guard'))
with tempfile.TemporaryDirectory(prefix='nomad-assembly-corrupt-') as folder:
    stage=Path(folder)
    for f in asset['files']:
        if f['path'].endswith('.fbx') or f['path'].endswith('_Mask.png'):
            dest=stage/f['path'];dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/f['path'],dest)
    path=stage/'common/media/models_X/vehicles'/(asset['name']+'.fbx');blob=path.read_bytes();polygons,fields=faces(blob)
    positions=[list(fields['Vertices'][i:i+3]) for i in range(0,len(fields['Vertices']),3)]
    for fault,index in [('moved original corner',0),('detached guard foot',polygons[-1][-1]['vi'])]:
        broken=copy.deepcopy(positions);broken[index][0]+=.2;path.write_bytes(rewrite_geometry(blob,broken))
        try:check_assembly(stage,asset,asset['windshield_guard'])
        except AssertionError:pass
        else:raise AssertionError('Accepted '+fault)
    path.write_bytes(blob)
    try:check_assembly(stage,asset,None)
    except AssertionError:pass
    else:raise AssertionError('Accepted unowned added faces')
print('Eight native assemblies conserve original corner data; four source-derived guards; moved source, detached guard and unowned additions rejected')
