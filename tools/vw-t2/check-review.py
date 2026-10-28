"""Compare a saved T2 proposal with its untouched imported baseline.

Background Blender REVIEW.blend --python THIS -- BASELINE.blend OUTPUT.json
No source/review saves, game import, gameplay checks or native-fit claims.
"""
from collections import Counter
from pathlib import Path
import json
import sys

import bpy

baseline, output = map(Path, sys.argv[sys.argv.index('--')+1:])
assert not output.exists()
actual = next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.get('source_creator')=='TheoClarke')
with bpy.data.libraries.load(str(baseline.resolve()), link=False) as (available, selected):
    selected.objects=['pCube134']
reference = selected.objects[0]
assert reference is not None
temporary=bpy.data.collections.new('Temporary comparison only')
bpy.context.scene.collection.children.link(temporary)
temporary.objects.link(reference)
bpy.context.view_layer.update()

def geometry(o):
    m=o.data
    return {'positions': [list(v.co) for v in m.vertices],
            'faces': [list(p.vertices) for p in m.polygons],
            'uvs': [[list(v.uv) for v in uv.data] for uv in m.uv_layers],
            'normals': [list(n.vector) for n in m.corner_normals],
            'world_matrix': [list(row) for row in o.matrix_world]}

expected, observed = geometry(reference), geometry(actual)
if observed!=expected:
    for key in expected:
        if observed[key]!=expected[key]:
            print('DIFFERENCE',key,'lengths',len(observed[key]),len(expected[key]))
            for i,(a,b) in enumerate(zip(observed[key],expected[key])):
                if a!=b:
                    print('FIRST_DIFFERENCE',i,str(a)[:180],str(b)[:180]);break
    raise AssertionError('Source positions/topology/UVs/normals/transform changed')
# This independent source-conservation check must detect a 1 mm body edit.
probe=actual.copy();probe.data=actual.data.copy();probe.data.vertices[0].co.x+=.001
assert geometry(probe)!=expected
probe_mesh=probe.data
bpy.data.objects.remove(probe,do_unlink=True);bpy.data.meshes.remove(probe_mesh)
bpy.data.objects.remove(reference,do_unlink=True)
bpy.data.collections.remove(temporary)
costs={}; totals=Counter(); dep=bpy.context.evaluated_depsgraph_get()
for collection in bpy.context.scene.collection.children:
    if collection.name.startswith('90'):continue
    cost=Counter()
    for o in collection.all_objects:
        if o.type!='MESH':continue
        evaluated=o.evaluated_get(dep);mesh=evaluated.to_mesh();mesh.calc_loop_triangles()
        cost.update(objects=1,vertices=len(mesh.vertices),triangles=len(mesh.loop_triangles))
        evaluated.to_mesh_clear()
    if cost:costs[collection.name]=dict(cost);totals.update(cost)
images=[]
for material in bpy.data.materials:
    if not material.use_nodes or material.users==0:continue
    for node in material.node_tree.nodes:
        if node.type=='TEX_IMAGE' and node.image:
            image=node.image
            # Packed images can be lazily decoded after a background file load.
            assert image.packed_file, (image.name,image.filepath,image.has_data)
            assert len(image.pixels)>0, image.name
            images.append(image.name)
report=dict(scope='Offline source conservation and authoring cost only; no game/native/physics evidence',
            original_mesh_exact=True,original_uvs_exact=True,original_normals_exact=True,
            body_edit_negative_control_rejected=True,packed_texture_images=sorted(set(images)),
            costs_by_collection=costs,all_vehicle_authoring_cost=dict(totals),
            original_wheels_retained=True,game_export=False,game_testing=False)
output.write_text(json.dumps(report,indent=2)+'\n')
print('T2_SOURCE_CONSERVATION_PASS',json.dumps(dict(cost=report['all_vehicle_authoring_cost'],packed_images=len(report['packed_texture_images']))))
