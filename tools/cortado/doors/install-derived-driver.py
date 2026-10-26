"""Install independently accepted derived meshes into source, without a rebake.

Only two edition FBXs and its asset manifest are written. Textures, wheels,
shaders, scripts and game profiles are untouched. --check performs no writes.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import importlib.util
import json
import shutil

from cab_contents import CAB_CONTENT_OWNERS,EXPECTED_CAB_FACES

ROOT=Path(__file__).resolve().parents[3]
spec=importlib.util.spec_from_file_location('cortado_assembly',Path(__file__).with_name('check-assembly.py'))
assembly=importlib.util.module_from_spec(spec);spec.loader.exec_module(assembly)

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def stats(path,name):
    faces,fields=assembly.geometry(path)
    corners=[c for face in faces for c in face]
    split={(tuple(c['p']),tuple(c['n']),tuple(c['uv'][0]),tuple(c['uv'][1])) for c in corners}
    # Native stores Y-up; asset bounds retain the established export Z-up basis.
    points=[(c['p'][0],-c['p'][2],c['p'][1]) for c in corners]
    triangles=sum(len(face)-2 for face in faces)
    assert len(split)<65000 and triangles<75000,(name,'native mesh ceiling')
    return dict(name=name,vertices=len(fields['Vertices'])//3,faces=len(faces),
        triangles=triangles,split_vertices=len(split),discarded_degenerate=0,
        min_m=[min(p[i] for p in points)/10 for i in range(3)],
        max_m=[max(p[i] for p in points)/10 for i in range(3)])

def prepare(stage):
    stage=stage.resolve();derived=json.loads((stage/'manifest.json').read_text())
    edition=derived['edition'];assert edition in ('Nightcap','Sunbrew','CriticalBrew')
    prefix='Cortado_'+edition
    manifest_path=ROOT/'tools/cortado'/('native-assets.json' if edition=='Nightcap' else 'assets-'+edition.lower()+'.json')
    current=json.loads(manifest_path.read_text());candidate=copy.deepcopy(current)
    assert current['vehicle']=='Base.Cortado65'+edition
    assert current['source_sha256']==derived['source_master_sha256']
    original=next(a for a in current['assets'] if a['name']==prefix)
    body_path=ROOT/'common/media/models_X/vehicles'/(prefix+'.fbx')
    body_record=next(f for f in current['files'] if f['path']==str(body_path.relative_to(ROOT)))
    assert sha(body_path)==body_record['sha256'],'Current body differs from its reviewed manifest'
    full=copy.deepcopy(current.get('source_full_body',dict(geometry=original,
        fbx_sha256=body_record['sha256'],source_master_sha256=current['source_sha256'])))
    assert derived['source_sha256']==full['fbx_sha256'],'Derived source is not the approved complete body'
    # The immutable baseline verifies actual geometry/UVs/normals and exact
    # bounded ownership; a changed aggregate body hash cannot bless a new mesh.
    reference_path=Path(__file__).with_name('closed-reference-'+edition.lower()+'.json')
    reference=json.loads(reference_path.read_text())
    assert reference['baseline_fbx_sha256']==full['fbx_sha256']
    actual,_=assembly.records(stage,reference)
    checked=assembly.check_assembly(actual,reference)
    omission=derived.get('omitted_cab_faces',0)
    if omission:
        assert omission==EXPECTED_CAB_FACES
        assert set(derived['omitted_cab_owners'])==CAB_CONTENT_OWNERS
        assert len(set(derived['omitted_cab_source_faces']))==EXPECTED_CAB_FACES
        leaf_path=body_path.with_name(prefix+'_DriverDoor.fbx')
        leaf_record=next(f for f in current['files'] if f['path']==str(leaf_path.relative_to(ROOT)))
        leaf_sha=sha(leaf_path)
        assert leaf_sha==leaf_record['sha256']==derived['parent_driver_leaf_sha256']
        assert sha(stage/'models'/(prefix+'_DriverDoor.fbx'))==leaf_sha,'Cab omission must retain the animated leaf byte-for-byte'
        parent_static=current.get('driver_door',{}).get('source_static_sha256',body_record['sha256'])
        assert derived['source_static_sha256']==parent_static,'Cab omission must derive from the approved current driver body'
    # Refuse to absorb any palette or shared-wheel changes into this operation.
    for record in current['files']:
        if record['path'].endswith('.png') or 'Wheel' in Path(record['path']).name and record['path'].endswith('.fbx'):
            assert sha(ROOT/record['path'])==record['sha256'],'Existing texture/wheel drift: '+record['path']
    fixed=stats(stage/'models'/(prefix+'.fbx'),prefix)
    fixed.update(surface_bake=full['geometry']['surface_bake'],
        objects=full['geometry']['objects'],derived_driver_assembly=True)
    if omission:
        fixed['objects']=[o for o in fixed['objects'] if o['object'] not in CAB_CONTENT_OWNERS]
        fixed['omitted_cab_owners']=derived['omitted_cab_owners']
    leaf=stats(stage/'models'/(prefix+'_DriverDoor.fbx'),prefix+'_DriverDoor')
    leaf.update(derived_driver_assembly=True,rig=derived['rig'],hinge_bone=derived['hinge_bone'],
        clip=derived['clip'],seconds=derived['seconds'],open_degrees=derived['open_degrees'])
    candidate['assets']=[fixed if a['name']==prefix else a for a in candidate['assets'] if a['name']!=prefix+'_DriverDoor']+[leaf]
    candidate['source_full_body']=full
    candidate['driver_door']=copy.deepcopy(derived)
    candidate['driver_door'].update(preservation_reference=str(reference_path.relative_to(ROOT)),
        preservation_reference_sha256=sha(reference_path),host_assembly=checked)
    if omission:
        for key in ('omitted_cab_faces','omitted_cab_owners','omitted_cab_source_faces'):candidate[key]=copy.deepcopy(derived[key])
    candidate['native_doors']='native driver cab door; passenger and rear remain closed visual'
    candidate['runtime_status']='Native driver-door runtime acceptance is recorded separately; host assembly/import checks are not an in-game pass'
    copies=[]
    for suffix in ('','_DriverDoor'):
        source=stage/'models'/(prefix+suffix+'.fbx');target=body_path.with_name(source.name)
        record=dict(path=str(target.relative_to(ROOT)),sha256=sha(source))
        candidate['files']=[r for r in candidate['files'] if r['path']!=record['path']]+[record]
        if not target.is_file() or sha(target)!=record['sha256']:copies.append((source,target))
    return edition,manifest_path,candidate,copies

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('stages',nargs='+',type=Path)
    args=parser.parse_args();plans=[prepare(p) for p in args.stages]
    assert len({edition for edition,_,_,_ in plans})==len(plans),'An edition was supplied twice'
    for edition,path,candidate,copies in plans:
        if not args.check:
            for source,target in copies:shutil.copy2(source,target)
            path.write_text(json.dumps(candidate,indent=2)+'\n')
        print(('Checked' if args.check else 'Installed source meshes for'),edition,
            [(a['name'],a['faces'],a['triangles']) for a in candidate['assets'] if 'Wheel' not in a['name']])
    print('No textures, wheels, shaders, scripts, game profiles or enabled lists changed.')

if __name__=='__main__':main()
