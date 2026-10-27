"""Combine preserved bodywork, checked rooms and additive fixed guards.

Usage: python3 THIS BODY_STAGE ROOM_STAGE GUARD_STAGE FRESH_STAGE
This stages candidates only; installation is a separate reviewed operation.
"""
from pathlib import Path
import copy,hashlib,json,shutil,sys
from bodywork_contract import ROOT,check_assembly,corner_signature,committed
from append_guard_fbx import append_guard
from door_geometry import faces

body,rooms,guards,out=map(lambda p:Path(p).resolve(),sys.argv[1:])
assert not out.exists();out.mkdir(parents=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
bm=json.loads((body/'manifest.json').read_text());rm=json.loads((rooms/'manifest.json').read_text());gm=json.loads((guards/'manifest.json').read_text())
baseline=json.loads(committed('7f1816e','tools/motorhome/finished-native-assets.json'))
assert bm['expected_parts']==37 and len(rm['files'])==55 and len(gm['assets'])==4
assert (body/'asset-checks.json').is_file() and (body/'script-checks.json').is_file() and (rooms/'map-checks.json').is_file()
for stage,manifest in ((body,bm),(rooms,rm)):
    for rel,digest in manifest['files'].items():
        source=stage/rel;assert source.is_relative_to(stage) and rel.startswith(('common/','42/')) and sha(source)==digest
        if stage==rooms:continue # Paired immutable room stage is installed separately.
        dest=out/rel;assert not dest.exists();dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,dest)
guard_records={}
for g in gm['assets']:
    path=guards/g['file'];assert sha(path)==g['sha256'];data=json.loads(path.read_text())
    path=out/'common/media/models_X/vehicles'/(g['name']+'.fbx');before=path.read_bytes();check=faces(before)[0]
    path.write_bytes(append_guard(before,data['faces']));actual=faces(path.read_bytes())[0]
    assert corner_signature(actual[:len(check)])==corner_signature(check)
    assert corner_signature(actual[len(check):])==corner_signature(data['faces'])
    guard_records[g['name']]=dict(g,corner_signature=corner_signature(data['faces']),source_gallery_sha256=gm['source_sha256'],fixed_owner=True,contact_excluded=True)
reports=[]
for a in baseline['assets']:
    source=next(r for r in bm['assets'] if r['name']==a['name'])
    a['editable_master_sha256']=source['source_master_sha256']
    a['parts']=copy.deepcopy(source['parts']);a['native_parts']=37
    a['files']=[r for r in a['files'] if not r['path'].endswith('.fbx')]
    for p in a['parts']:
        rel='common/media/models_X/vehicles/'+p['name']+'.fbx';p['sha256']=sha(out/rel)
        p['native_corners']=len(faces((out/rel).read_bytes())[1]['PolygonVertexIndex'])
        a['files'].append(dict(path=rel,sha256=p['sha256']))
    rel='common/media/textures/Vehicles/'+a['name']+'_Mask.png'
    a['texture_sha256']['mask']=sha(out/rel)
    next(r for r in a['files'] if r['path']==rel)['sha256']=sha(out/rel)
    a['windshield_guard']=guard_records.get(a['name'])
    reports.append(check_assembly(out,a,a['windshield_guard']))
baseline['assembly']=dict(revision='nomad-integrated-v1',original_predecessor='7f1816e',rig_certificate='09fdbba',guards=gm,
    native_doors='24 rigged native leaves; fixed cab glazing; rear leaf owns central rear glass',
    native_acceptance='pending combined Mac trial; earlier evidence remains scoped')
baseline['rendering']['shader_files']=[dict(path=p,sha256=d) for p,d in bm['files'].items() if '/shaders/' in p]
baseline['rendering']['native_acceptance']='pending combined Mac trial'
files={str(p.relative_to(out)):sha(p) for p in out.rglob('*') if p.is_file()}
(out/'delivery.json').write_text(json.dumps(baseline,indent=2)+'\n')
(out/'asset-checks.json').write_text(json.dumps(reports,indent=2)+'\n')
(out/'manifest.json').write_text(json.dumps(dict(expected_parts=37,assets=baseline['assets'],files=files,
    source_stages=[dict(path=str(p),manifest_sha256=sha(p/'manifest.json')) for p in (body,rooms,guards)],native_acceptance='pending'),indent=2)+'\n')
print('PASS body stage:',len(files),'payload files; all eight preserved rigs and four fixed armored guards; checked room stage paired')
