"""Promote a checked combined Nomad candidate into this repository only.

Usage: python3 THIS BODY_STAGE ROOM_STAGE NATIVE_IMPORT_JSON ROOM_RUNTIME_RECEIPT EXTERIOR_RECEIPT [SHADER_VISUAL_RECEIPT]
Game/Deck synchronization remains the established separate checksum workflow.
"""
from pathlib import Path
import hashlib,json,shutil,sys
from bodywork_contract import ROOT,check_assembly
from door_geometry import faces

body,rooms,native_path,receipt_path,exterior_path=map(lambda p:Path(p).resolve(),sys.argv[1:6])
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
bm=json.loads((body/'manifest.json').read_text());rm=json.loads((rooms/'manifest.json').read_text())
assert not bm.get('diagnostic_base_manifest_sha256') and 'diagnostic' not in bm.get('purpose','').lower(),'Never promote diagnostic colors'
delivery=json.loads((body/'delivery.json').read_text());native=json.loads(native_path.read_text());receipt=json.loads(receipt_path.read_text())
source_stage=bm['source_stages'][0]
source_manifest=Path(source_stage['path'])/'manifest.json'
assert sha(source_manifest)==source_stage['manifest_sha256']
source_body=json.loads(source_manifest.read_text())
exterior=json.loads(exterior_path.read_text())
accepted_stages={sha(body/'manifest.json'),sha(rooms/'manifest.json')}
if len(sys.argv)==7:
    visual=json.loads(Path(sys.argv[6]).read_text())
    for p,digest in visual['evidence'].items():assert sha(Path(p))==digest
    assert {r['manifest_sha256'] for r in visual['source_stages']}==accepted_stages
    assert len(visual['observations'])==8 and {r['fixture'] for r in visual['observations']}==set(range(1,9))
    assert all(r['cab_cracks_readable'] and r['approved_body_identity_preserved'] for r in visual['observations'])
    allowed={'common/media/shaders/'+n+'.frag' for n in ('NW_MotorhomeBody','NW_MotorhomeLargeBody','NW_MotorhomeDriverDoor','NW_MotorhomePassengerDoor','NW_MotorhomeRearDoor')}
    assert set(visual['changed_files'])==allowed
    baseline_path=next(Path(r['path']) for r in exterior['source_stages'] if r['manifest_sha256']!=sha(rooms/'manifest.json'))
    assert sha(baseline_path/'manifest.json')==visual['baseline_manifest_sha256']==bm['shader_revision']['baseline_manifest_sha256']
    old=json.loads((baseline_path/'manifest.json').read_text())
    assert old['files'].keys()==bm['files'].keys()
    assert {p for p,h in bm['files'].items() if old['files'][p]!=h}==allowed
    accepted_stages={visual['baseline_manifest_sha256'],sha(rooms/'manifest.json')}
assert exterior['native_door_actions']==48 and exterior['native_glass_remove_refit_actions']==24 and exterior['original_item_identity_preserved']
assert {r['manifest_sha256'] for r in exterior['source_stages']}==accepted_stages
for p,digest in exterior['evidence'].items():assert sha(Path(p))==digest
exterior_session=next(Path(p) for p in exterior['evidence'] if p.endswith('session.json'))
assert all(json.loads((exterior_session.parent/'cleanup.json').read_text())[k] for k in ('normal_quit','exact_preferences','helper_removed','enabled_lists_unchanged','source_save_unchanged'))
assert len(native)==34 and receipt['world'].startswith('RVInteriorRepair_NomadLiving_')
assert {r['fixture'] for r in receipt['fixtures']}==set(range(1,9)) and receipt['container_round_trips_per_phase']==92
for p,digest in receipt['evidence'].items():assert sha(Path(p))==digest,'Native evidence changed: '+p
session_path=next(Path(p) for p in receipt['evidence'] if p.endswith('session.json'))
session=json.loads(session_path.read_text())
assert sha(session_path)==receipt['evidence'][str(session_path)]
assert {r['manifest_sha256'] for r in session['stages']}==accepted_stages
cleanup=json.loads((session_path.parent/'cleanup.json').read_text())
assert all(cleanup[k] for k in ('normal_quit','exact_preferences','helper_removed','enabled_lists_unchanged','source_save_unchanged'))
assert (body/'script-checks.json').is_file()
pending=[]
for stage,manifest in ((body,bm),(rooms,rm)):
    for rel,digest in manifest['files'].items():
        p=stage/rel;assert p.is_relative_to(stage) and rel.startswith(('common/','42/')) and sha(p)==digest
        pending.append((p,ROOT/rel))
for a in delivery['assets']:
    check_assembly(body,a,a.get('windshield_guard'))
    a['editable_master_sha256']=next(r['source_master_sha256'] for r in source_body['assets'] if r['name']==a['name'])
    a['source_fused_fbx_sha256']=a['fbx_sha256']
    for p in a['parts']:
        match=next(n for n in native if n['name']==p['name'])
        assert match['sha256']==p['sha256'] and match['imported_vertices']<65000
        p['imported_vertices']=match['imported_vertices']
        polygons,_=faces((body/'common/media/models_X/vehicles'/(p['name']+'.fbx')).read_bytes())
        p['triangles']=sum(len(f)-2 for f in polygons)
    fixed=next(p for p in a['parts'] if p['group']=='fixed')
    a['fbx_sha256']=fixed['sha256'];a['native_imported_vertices']=fixed['imported_vertices']
    a['assembly_triangles_excluding_road_wheels']=sum(p['triangles'] for p in a['parts'])
    a['assembly_imported_vertices_excluding_road_wheels']=sum(p['imported_vertices'] for p in a['parts'])
    a['original_owner_certificate_scope']='Complete predecessor surface; fixed/leaf partition conserves it, then appends separately certified guards'
    for f in a['files']:
        source=body/f['path'] if (body/f['path']).exists() else ROOT/f['path']
        assert sha(source)==f['sha256']
for source,target in pending:
    target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
delivery['assembly']['native_room_evidence']='docs/evidence/motorhome-integrated-20261027/native-warm-cold.json'
delivery['assembly']['native_doors']='24 rigged native leaves; fixed cab glazing; rear leaf owns central rear glass'
delivery['assembly']['native_acceptance']='combined Mac SP warm/cold rooms; exterior visual/action scope in dated integration record'
delivery['assembly']['native_exterior_evidence']='docs/evidence/motorhome-integrated-20261027/native-exterior-actions.json'
if len(sys.argv)==7:
    delivery['rendering']['native_acceptance']='Run64: all eight native daylight front/side views; moderate/severe cab fracture contrast; four fixed guards with three intermediate horizontal bars'
    delivery['rendering']['native_evidence']='docs/evidence/motorhome-integrated-20261027/native-visual-revalidation.json'
(ROOT/'tools/motorhome/finished-native-assets.json').write_text(json.dumps(delivery,indent=2)+'\n')
record=dict(pools=rm['pools'],payload_files=rm['files'],files=[dict(path=Path(p).name,bytes=(rooms/p).stat().st_size,sha256=d) for p,d in rm['files'].items() if '/maps/' in p],
    native_evidence='docs/evidence/motorhome-integrated-20261027/native-warm-cold.json',
    scope='Two new independent Nomad pools; existing pool coordinates/allocations unchanged')
assert len(record['files'])==54
(ROOT/'docs/nomad-interiors-map.json').write_text(json.dumps(record,indent=2)+'\n')
print('Installed all eight checked Nomad assemblies, four fixed guards, 54 maps and exact registration; repository only')
