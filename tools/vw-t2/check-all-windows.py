"""Check eight source-fitted guards, stronger bumper tubes and awning clearance.

Background Blender REVIEW.blend --python THIS -- OUTPUT.json
Saved Blender geometry only; no engineering/native protection certification.
"""
from collections import Counter
from pathlib import Path
import json
import sys

import bpy
from mathutils import Matrix,Vector

out=Path(sys.argv[sys.argv.index('--')+1]);assert not out.exists()
scene=bpy.context.scene
source=next(o for o in scene.objects if o.get('source_creator')=='TheoClarke')
frames=[o for o in scene.objects if 'source_boundary_vertices' in o]
assert len(frames)==8
plates=[o for o in scene.objects if o.get('side_only')]
assert len(plates)==6
for o in plates:
    pts=[o.matrix_world@v.co for v in o.data.vertices]
    side=1 if sum(p.x for p in pts)>0 else -1
    assert all(p.x*side>.70 and p.z<=1.274001 for p in pts)
roles=Counter(o.get('window_role','living side') for o in frames)
assert roles=={'living side':4,'cab side':2,'windshield':1,'rear window':1},roles
frame_errors=[]
for frame in frames:
    indices=list(frame['source_boundary_vertices']);sides=frame['ring_sides']
    assert len(frame.data.vertices)==len(indices)*sides
    def error():
        maximum=0
        for i,index in enumerate(indices):
            ring=[frame.matrix_world@frame.data.vertices[i*sides+j].co for j in range(sides)]
            center=sum(ring,Vector())/sides
            target=source.matrix_world@source.data.vertices[index].co+Vector(frame['source_offset'])
            maximum=max(maximum,(center-target).length)
        return maximum
    measured=error();assert measured<.000005
    saved=frame.matrix_world.copy();frame.matrix_world=Matrix.Translation((0,0,.04))@saved
    assert error()>.039
    frame.matrix_world=saved
    prefix=' '.join(frame.name.split(' ')[:2])+' | coarse horizontal bar'
    assert len([o for o in scene.objects if o.name.startswith(prefix)])==3
    frame_errors.append(dict(name=frame.name,role=frame.get('window_role','living side'),max_centerline_error_m=measured))
tubes=[o for o in scene.objects if o.name.startswith('Front bumper guard |') and
       ('crossbar' in o.name or 'upright' in o.name)]
assert len(tubes)==7
radii=[]
for o in tubes:
    assert len(o.data.vertices)%12==0
    for i in range(0,len(o.data.vertices),12):
        ring=list(o.data.vertices)[i:i+12];center=sum((v.co for v in ring),Vector())/12
        for v in ring:
            radius=(v.co-center).length;assert abs(radius-.034)<.00001;radii.append(radius)
for prefix in ['lower diagonal brace','chassis tie','triangular mount gusset']:
    assert len([o for o in scene.objects if o.name.startswith('Front bumper guard | '+prefix)])==2
mounts=[o for o in scene.objects if o.name.startswith('Front bumper guard | contacting bumper mount')]
assert len(mounts)==2
for o in mounts:
    for axis in [0,1]:
        values=[v.co[axis] for v in o.data.vertices];assert abs(max(values)-min(values)-.065)<.00001
def bounds(o,dep):
    e=o.evaluated_get(dep);pts=[e.matrix_world@Vector(p) for p in e.bound_box]
    return ([min(p[i] for p in pts) for i in range(3)],[max(p[i] for p in pts) for i in range(3)])
def overlap(a,b):return all(a[0][i]<b[1][i] and a[1][i]>b[0][i] for i in range(3))
window_objects=[o for c in scene.collection.children if c.name.startswith('02 |') for o in c.objects if o.type=='MESH']
awning_objects=[o for c in scene.collection.children if c.name.startswith('04 |') for o in c.objects if o.type=='MESH']
scene.frame_set(1);dep=bpy.context.evaluated_depsgraph_get()
window_bounds=[(o.name,bounds(o,dep)) for o in window_objects]
roof_mounts=[o for o in scene.objects if o.name.startswith(('Rack | rubber foot pad','Rack | contacting gutter foot'))]
for mount in roof_mounts:
    bb=bounds(mount,dep)
    for name,window in window_bounds:assert not overlap(bb,window),(mount.name,name)
for frame in range(1,136):
    scene.frame_set(frame);dep=bpy.context.evaluated_depsgraph_get()
    for awning in awning_objects:
        bb=bounds(awning,dep)
        for name,window in window_bounds:
            assert not overlap(bb,window),(frame,awning.name,name)
report=dict(scope='Blender saved geometry; no native strength/visibility/collision/game claim',
            pane_roles=dict(roles),source_fitted_frames=frame_errors,shifted_frame_controls_rejected=8,
            strengthened_primary_tubes=7,tube_diameter_m=.068,mount_gauge_m=.065,
            diagonal_braces=2,chassis_ties=2,gussets=2,awning_frames_checked=135,
            window_guards_clear_of_awning=True,roof_supports_clear=True,no_front_rear_plating=True)
out.write_text(json.dumps(report,indent=2)+'\n')
print('T2_ALL_WINDOWS_CHECK_PASS',json.dumps(report))
