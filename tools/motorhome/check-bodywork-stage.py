"""Verify the candidate against the independently committed Run45 asset proof."""
from pathlib import Path
import hashlib,json,subprocess,sys
from door_geometry import ROOT,faces
from bodywork_contract import check_assembly
stage=Path(sys.argv[1]).resolve();manifest=json.loads((stage/'manifest.json').read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()
read=lambda p:subprocess.check_output(['git','show','09fdbba:'+p],cwd=ROOT)
assert manifest['expected_parts']==37 and manifest['added_parts']==['WindowRearLeft','WindowRearRight']
assert len(manifest['assets'])==8 and len(manifest['files'])==51
for name,digest in manifest['files'].items():
    p=stage/name;assert p.is_relative_to(stage) and p.is_file() and sha(p.read_bytes())==digest
reports=[]
for family in ('compact','large'):
    reference=json.loads(read('docs/evidence/motorhome-door-fit-20261027/'+family+'-rig-manifest.json'))
    masks=json.loads(read('docs/evidence/motorhome-door-fit-20261027/'+family+'-self-contact-checks.json'))
    for original in reference['assets']:
        asset=next(a for a in manifest['assets'] if a['name']==original['name'])
        assert asset['source_master_sha256']==reference['source_master_sha256']
        count=0
        for previous in original['parts']:
            part=next(p for p in asset['parts'] if p['name']==previous['name'])
            path=stage/'common/media/models_X/vehicles'/(part['name']+'.fbx')
            assert sha(path.read_bytes())==previous['sha256']==part['sha256'],'Geometry/rig changed since native acceptance'
            polygons,_=faces(path.read_bytes());assert len(polygons)==previous['faces']
            assert part['group']==previous['group'];count+=len(polygons)
            for key in ('pivot_fbx','clip','hinge_bone','open_degrees'):
                if key in previous:assert part[key]==previous[key]
        assert count==original['source_faces']
        mask=stage/'common/media/textures/Vehicles'/(asset['name']+'_Mask.png')
        expected=next(a for a in masks if a['name']==asset['name'])['mask_sha256']
        assert sha(mask.read_bytes())==expected==asset['mask_sha256']
        reports.append(dict(name=asset['name'],complete_closed_faces=count,exact_run45_rigs_and_self_contact=True))
baseline=json.loads(read('tools/motorhome/finished-native-assets.json'))
for record in reports:
    source=next(a for a in baseline['assets'] if a['name']==record['name'])
    record['source_preservation']=check_assembly(stage,source)
(stage/'asset-checks.json').write_text(json.dumps(dict(assets=reports,scope='exact accepted predecessor corners/rigs/masks; native state shaders and runtime separate'),indent=2)+'\n')
print('PASS',len(reports),'exact native assemblies, original pivots/clips and per-part self-contact masks')
