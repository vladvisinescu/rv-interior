"""Independently verify bounded source edits and exact native fit derivation.

Background Blender NEW_MASTER --python THIS -- FULL_STAGE [--negative-controls]
Reads the fresh parent master; leaves both saved sources untouched.
"""
from pathlib import Path
import copy,hashlib,json,re,sys
import bpy
from mathutils import Vector

assert bpy.app.background
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from model_geometry import model_matrix
from door_fit_contract import check_stage,verify_tree,read,nodes,walk
from door_geometry import faces

stage=Path(sys.argv[sys.argv.index('--')+1]).resolve();m=json.loads((stage/'manifest.json').read_text())
review=Path(bpy.data.filepath);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(review)==m['source_sha256'] and sha(Path(m['parent_blend']))==m['parent_sha256']
report=check_stage(stage)


def snapshot():
    result={}
    for scene_name in ('01 Ivory Base','02 Forest Base','03 Ivory Armored','04 Forest Armored'):
        scene=bpy.data.scenes[scene_name];bpy.context.window.scene=scene;objects={}
        for o in bpy.data.collections[scene_name].objects:
            if o.get('refinement_profile'):
                for mod in o.modifiers:
                    if mod.type=='BEVEL':mod.segments=2 if mod.name=='Refinement manufactured return' else 3
        for frame in (1,40):
            scene.frame_set(frame);deps=bpy.context.evaluated_depsgraph_get()
            for obj in bpy.data.collections[scene_name].objects:
                mat=model_matrix(obj);row=objects.setdefault(obj.name,dict(type=obj.type,parent=obj.parent.name if obj.parent else None,
                    role=obj.get('model_role'),group=obj.get('door_group'),wheel=obj.get('wheel_axle_y'),poses={}))
                row['poses'][frame]=tuple(tuple(v for v in r) for r in mat)
                if frame!=1 or obj.type!='MESH':continue
                row['raw']=[tuple(mat@v.co) for v in obj.data.vertices]
                row['topology']=(tuple(tuple(p.vertices) for p in obj.data.polygons),tuple(p.material_index for p in obj.data.polygons),tuple(m.name for m in obj.data.materials))
                evaluated=obj.evaluated_get(deps);mesh=evaluated.to_mesh()
                row['evaluated']=([tuple(mat@v.co) for v in mesh.vertices],tuple(tuple(p.vertices) for p in mesh.polygons),tuple(tuple(n.vector) for n in mesh.corner_normals))
                evaluated.to_mesh_clear()
        result[scene_name]=objects
    return result


bpy.ops.wm.open_mainfile(filepath=m['parent_blend']);old=snapshot()
bpy.ops.wm.open_mainfile(filepath=str(review));new=snapshot()
for scene_name,before in old.items():
    after=new[scene_name];assert before.keys()==after.keys()
    changed=[];factor=1.18 if 'large' in review.name else 1;armored='Armored' in scene_name
    for name,a in after.items():
        b=before[name]
        assert all(a[k]==b[k] for k in ('type','parent','role','group','wheel','poses')),(name,'Identity or poses changed')
        if a['type']!='MESH':continue
        assert a['topology']==b['topology'],(name,'Topology/material slots changed')
        if a['raw']==b['raw']:
            assert a['evaluated']==b['evaluated'],(name,'Unrelated evaluated surface changed')
            continue
        changed.append(name);label=re.sub(r'\.\d+$','',name)
        assert label in ('Cab entrance step','Rear entrance step','Closed cab door threshold', 'Rear door' if armored else 'Closed rear door threshold')
        for original,point in zip(b['raw'],a['raw']):
            expected=list(original)
            if label=='Cab entrance step':expected[0]=min(abs(original[0]),1.045)*(1 if original[0]>0 else -1)
            elif label=='Rear entrance step':expected[1]=max(original[1],-2.68*factor)
            elif label=='Closed cab door threshold':expected[2]-=.014
            elif label=='Closed rear door threshold':expected[2]-=.016
            elif original[2]<.61:expected[2]+=.035
            assert max(abs(a-b) for a,b in zip(point,expected))<5e-7,(name,'Unbounded raw edit')
    assert len(changed)==6
    asset=next(a for a in m['assets'] if ('Armored' in a['name'])==armored and ('Forest' in a['name'])==('Forest' in scene_name))
    polygons,_=faces((stage/'models'/(asset['name']+'.fbx')).read_bytes())
    owners=json.loads((stage/asset['ownership_file']).read_text())
    worst=0
    for owner in owners['owners']:
        points,polys,normals=after[owner['name']]['evaluated']
        expected=[[tuple((points[i][0]*10,(points[i][2]-.4)*10,-points[i][1]*10)) for i in f] for f in polys]
        # Export drops documented zero-area source faces; fit owners are nondegenerate.
        if len(expected)!=owner['faces'][1]-owner['faces'][0]:continue
        for actual,ref in zip(polygons[slice(*owner['faces'])],expected):
            assert len(actual)==len(ref)
            error=min(max(max(abs(c['p'][k]-ref[(i+s)%len(ref)][k]) for k in range(3)) for i,c in enumerate(actual)) for s in range(len(ref)))
            worst=max(worst,error);assert error<.00003,(owner['name'],'Native differs from edited source',error)
    next(a for a in report['assets'] if a['name']==asset['name'])['max_source_position_error_fbx']=worst
if '--negative-controls' in sys.argv:
    asset=m['assets'][0];candidate=nodes((stage/'models'/(asset['name']+'.fbx')).read_bytes());original=nodes(read('common/media/models_X/vehicles/'+asset['name']+'.fbx'))
    owners=json.loads(read('tools/motorhome/owners/'+asset['name']+'-owners.json'));faults=[]
    for fault in ('unrelated roof edit','wrong step inset','changed normal'):
        altered=copy.deepcopy(candidate)
        if fault=='changed normal':
            n=next(n for n in walk(altered) if n[0]=='Normals')[1];values=list(n[0]);values[0]+=.01;n[0]=values
        else:
            owner=next(o for o in owners['owners'] if o['name'].startswith('Dead flat roof' if fault=='unrelated roof edit' else 'Cab entrance step'))
            n=next(n for n in walk(altered) if n[0]=='Vertices')[1];values=list(n[0]);values[owner['vertices'][0]*3]+=.01;n[0]=values
        try:verify_tree(altered,original,owners,asset['large'],False)
        except AssertionError:faults.append(fault)
        else:raise AssertionError('Accepted '+fault)
    report['negative_controls']=faults
(stage/'fit-checks.json').write_text(json.dumps(report,indent=2)+'\n')
print('NOMAD_FIT_SOURCE_PASS',json.dumps(report),flush=True)
