"""Saved v12 fitting, source conservation and moving-detail checks.

Background Blender REVIEW.blend --python THIS -- INPUT.blend MANIFEST OUTPUT
No gameplay or physical capacity claims.
"""
from pathlib import Path
import json
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

baseline,manifest,output=map(Path,sys.argv[sys.argv.index('--')+1:]);assert not output.exists()
record=json.loads(manifest.read_text());scene=bpy.context.scene;scene.frame_set(1)
current={o.name:o for o in scene.objects if o.type=='MESH'}
with bpy.data.libraries.load(str(baseline.resolve()),link=False) as (available,loaded):
    names=tuple(n for n in available.objects if n in current);loaded.objects=list(names)
temporary=bpy.data.collections.new('Temporary camp reference');scene.collection.children.link(temporary)
for o in loaded.objects:temporary.objects.link(o)
bpy.context.view_layer.update()
def records(o):
    m=o.data
    return ([tuple(v.co) for v in m.vertices],[tuple(p.vertices) for p in m.polygons],
            [[tuple(v.uv) for v in uv.data] for uv in m.uv_layers],
            [tuple(n.vector) for n in m.corner_normals],[tuple(r) for r in o.matrix_world])
for name,reference in zip(names,loaded.objects):assert records(current[name])==records(reference),name
assert len(names)==record['protected_prior_meshes']
for o in loaded.objects:bpy.data.objects.remove(o,do_unlink=True)
bpy.data.collections.remove(temporary)
bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get()
trees={}
for o in current.values():
    if not o.get('side_only'):continue
    e=o.evaluated_get(dep);m=e.to_mesh()
    trees[o.name]=BVHTree.FromPolygons([e.matrix_world@v.co for v in m.vertices],
                                     [tuple(p.vertices) for p in m.polygons]);e.to_mesh_clear()
for row in record['shovel_mounts']+[record['water_filler']]:
    point=Vector(row['point'])
    p,n,_,_=trees[row['plate']].ray_cast(Vector((-3,point.y,point.z)),Vector((1,0,0)))
    assert p is not None and (p-point).length<.00001
    if 'pad' in row:
        pad=current[row['pad']]
        assert (pad.matrix_world.translation-point-Vector(row['normal'])*.004).length<1e-6
def bounds(o,dep):
    e=o.evaluated_get(dep);pts=[e.matrix_world@Vector(p) for p in e.bound_box]
    return ([min(p[i] for p in pts) for i in range(3)],[max(p[i] for p in pts) for i in range(3)])
def overlap(a,b):return all(a[0][i]<b[1][i] and a[1][i]>b[0][i] for i in range(3))
for row in record['cargo_ratchets']:
    assert overlap(bounds(current[row['source']],dep),bounds(current[row['backing']],dep)),row['source']
collection=next(c for c in scene.collection.children if c.name.startswith('10 |'))
new=[o for o in collection.objects if o.type=='MESH']
moving=[current[name] for name in record['awning_details']]
fixed=[o for o in new if o not in moving]
for o in new:assert all(p.area>1e-12 for p in o.data.polygons),o.name
for o in moving:assert o.parent.name==record['moving_parent']
window=next(c for c in scene.collection.children if c.name.startswith('02 |'))
awning=next(c for c in scene.collection.children if c.name.startswith('04 |'))
fixed_bounds=[(o.name,bounds(o,dep)) for o in fixed]
window_bounds=[(o.name,bounds(o,dep)) for o in window.objects if o.type=='MESH']
for name,a in fixed_bounds:
    for other,b in window_bounds:assert not overlap(a,b),(name,other)
start=None;finish=None
for frame in range(1,136):
    scene.frame_set(frame);dep=bpy.context.evaluated_depsgraph_get()
    for o in awning.objects:
        if o.type!='MESH':continue
        bb=bounds(o,dep)
        for name,other in fixed_bounds:assert not overlap(bb,other),(frame,o.name,name)
    for o in moving:
        bb=bounds(o,dep)
        for name,other in window_bounds:assert not overlap(bb,other),(frame,o.name,name)
    pull=current['Awning detail | webbing pull loop'].evaluated_get(dep)
    root=pull.matrix_world@pull.data.vertices[0].co
    rail=bpy.data.objects[record['moving_parent']].evaluated_get(dep)
    local=rail.matrix_world.inverted()@root
    assert (local-Vector((-.018,-.013,-.008))).length<1e-6
    if frame==1:start=root.copy()
    if frame==50:finish=root.copy()
assert abs((finish-start).x+1.655)<1e-5 and abs((finish-start).z+.11)<1e-5
report=dict(scope='Saved Blender art only',prior_mesh_records_exact=len(names),
            shovel_padded_mount_contacts=2,water_cap_contact=True,cargo_ratchet_backings_seated=3,
            new_faces_non_degenerate=True,window_clearance=True,awning_frames_clear=135,
            moving_details_follow_existing_rail=True,pull_loop_travel=list(finish-start),
            original_t2_preserved=True,game_testing=False)
output.write_text(json.dumps(report,indent=2)+'\n')
print('T2_CAMP_SIDE_CHECK_PASS',json.dumps(report))
