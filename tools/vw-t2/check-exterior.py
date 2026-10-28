"""Inspect a saved exterior finish against its complete pre-edit checkpoint.

Background Blender REVIEW.blend --python THIS -- INPUT.blend MANIFEST OUTPUT
No model saves, game acceptance or structural-strength claims.
"""
from pathlib import Path
import json
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

baseline, manifest, output = map(Path, sys.argv[sys.argv.index('--')+1:])
assert not output.exists()
record=json.loads(manifest.read_text());scene=bpy.context.scene;scene.frame_set(1)
current={o.name:o for o in scene.objects if o.type=='MESH'}
with bpy.data.libraries.load(str(baseline.resolve()),link=False) as (available,loaded):
    names=tuple(name for name in available.objects if name in current)
    loaded.objects=list(names)
temporary=bpy.data.collections.new('Temporary exterior reference')
scene.collection.children.link(temporary)
for ref in loaded.objects:temporary.objects.link(ref)
bpy.context.view_layer.update()
def records(o):
    m=o.data
    return ([tuple(v.co) for v in m.vertices],[tuple(p.vertices) for p in m.polygons],
            [[tuple(v.uv) for v in uv.data] for uv in m.uv_layers],
            [tuple(n.vector) for n in m.corner_normals],[tuple(row) for row in o.matrix_world])
for name,ref in zip(names,loaded.objects):
    assert records(current[name])==records(ref),name
assert len(names)==record['protected_prior_meshes']
for ref in loaded.objects:bpy.data.objects.remove(ref,do_unlink=True)
bpy.data.collections.remove(temporary)
scene.frame_set(1);bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get()
trees={}
for o in current.values():
    if not o.get('side_only'):continue
    e=o.evaluated_get(dep);m=e.to_mesh()
    trees[o.name]=BVHTree.FromPolygons([e.matrix_world@v.co for v in m.vertices],
                                     [tuple(p.vertices) for p in m.polygons])
    e.to_mesh_clear()
washer=current['Finish | armor fastener backing washers']
assert len(washer.data.vertices)==64*len(record['washers'])
max_contact_error=0
for i,row in enumerate(record['washers']):
    p,n=Vector(row['point']),Vector(row['normal']);side=1 if p.x>0 else -1
    hit,normal,_,_=trees[row['plate']].ray_cast(Vector((side*3,p.y,p.z)),Vector((-side,0,0)))
    assert hit is not None and (hit-p).length<.00001
    ring=[washer.matrix_world@v.co for v in washer.data.vertices[i*64:i*64+16]]
    measured=sum(ring,Vector())/16
    error=(measured-(p-n*.0003)).length
    assert error<1e-6
    max_contact_error=max(max_contact_error,error)
def bounds(o,dep):
    e=o.evaluated_get(dep);pts=[e.matrix_world@Vector(p) for p in e.bound_box]
    return ([min(p[i] for p in pts) for i in range(3)],
            [max(p[i] for p in pts) for i in range(3)])
def overlap(a,b):
    return all(a[0][i]<b[1][i] and a[1][i]>b[0][i] for i in range(3))
new=next(c for c in scene.collection.children if c.name.startswith('09 |'))
new_meshes=[o for o in new.objects if o.type=='MESH']
for o in new_meshes:
    assert all(p.area>1e-12 for p in o.data.polygons),o.name
    assert min((o.matrix_world@v.co).z for v in o.data.vertices)>.28,o.name
for row in record['recovery_points']:
    mount=next(o for o in current.values() if o.name.startswith('Front bumper guard | contacting bumper mount')
               and abs(o.matrix_world.translation.x-row['x'])<.01)
    assert overlap(bounds(current[row['lug']],dep),bounds(mount,dep))
    assert overlap(bounds(current[row['lug']],dep),bounds(current[row['bow']],dep))
work=record['work_light'];source=next(o for o in current.values() if o.get('source_creator')=='TheoClarke')
inv=source.matrix_world.inverted();p=Vector(work['roof_point'])
ok,hit,n,face=source.ray_cast(inv@Vector((p.x,p.y,3)),(inv.to_3x3()@Vector((0,0,-1))).normalized())
assert ok and face==work['source_face'] and (source.matrix_world@hit-p).length<1e-5
cable=current[work['cable']]
end=sum((v.co for v in cable.data.vertices[-8:]),Vector())/8
assert (end-(p-Vector(work['roof_normal'])*.004)).length<1e-6
assert all(not socket.default_value for o in new_meshes for mat in o.data.materials
           if mat.use_nodes for node in mat.node_tree.nodes if node.type=='BSDF_PRINCIPLED'
           for socket in [node.inputs['Emission Strength']])
# New detail hardware must clear all window guards and the full awning motion.
window=next(c for c in scene.collection.children if c.name.startswith('02 |'))
awning=next(c for c in scene.collection.children if c.name.startswith('04 |'))
new_bounds=[(o.name,bounds(o,dep)) for o in new_meshes]
for o in window.objects:
    if o.type=='MESH':
        bb=bounds(o,dep)
        for name,other in new_bounds:assert not overlap(bb,other),(o.name,name)
for frame in range(1,136):
    scene.frame_set(frame);dep=bpy.context.evaluated_depsgraph_get()
    for o in awning.objects:
        if o.type!='MESH':continue
        bb=bounds(o,dep)
        for name,other in new_bounds:assert not overlap(bb,other),(frame,o.name,name)
report=dict(scope='Saved Blender art checks only',prior_mesh_records_exact=len(names),
            original_t2_and_all_prior_hardware_unchanged=True,
            washers_seated=len(record['washers']),max_washer_contact_error_m=max_contact_error,
            local_rust_decals=len(record['localized_rust_decals']),recovery_lugs_contact_existing_mounts=True,
            new_meshes_non_degenerate=True,new_details_above_280mm=True,
            roof_cable_entry_verified=True,work_lamp_unlit=True,window_clearance=True,
            awning_frames_clear=135,game_testing=False)
output.write_text(json.dumps(report,indent=2)+'\n')
print('T2_EXTERIOR_CHECK_PASS',json.dumps(report))
