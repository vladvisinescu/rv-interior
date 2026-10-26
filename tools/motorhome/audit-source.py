"""Read an approved finished source in background Blender; never save it.

Blender --background SOURCE.blend --python-exit-code 1 --python THIS -- OUTPUT.json
Counts evaluated geometry (including all road wheels), not native draw calls.
"""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from model_geometry import model_matrix


def door_owner(obj):
    while obj is not None:
        if obj.get('door_group'):
            return obj['door_group']
        obj = obj.parent
    return 'fixed'


source = Path(bpy.data.filepath)
report = dict(source=source.name, source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
              scope='evaluated authoring geometry; no native performance/physics result', variants=[])
for name in ('01 Ivory Base', '02 Forest Base', '03 Ivory Armored', '04 Forest Armored'):
    scene = bpy.data.scenes[name]
    bpy.context.window.scene = scene
    scene.frame_set(1)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    objects = list(bpy.data.collections[name].objects)
    components, totals, ownership = [], Counter(), Counter()
    for obj in sorted(objects, key=lambda o: o.name):
        if obj.type != 'MESH':
            continue
        evaluated = obj.evaluated_get(depsgraph)
        mesh = evaluated.to_mesh()
        mesh.calc_loop_triangles()
        cost = dict(vertices=len(mesh.vertices), polygons=len(mesh.polygons), triangles=len(mesh.loop_triangles))
        totals.update(cost)
        owner = door_owner(obj)
        ownership[owner] += cost['triangles']
        matrix = model_matrix(obj)
        points = [matrix @ v.co for v in mesh.vertices]
        components.append(dict(name=obj.name, role=obj.get('model_role'), door_owner=owner,
                               wheel_axle_y=obj.get('wheel_axle_y'), **cost,
                               bounds_m=[[min(p[i] for p in points) for i in range(3)],
                                         [max(p[i] for p in points) for i in range(3)]],
                               materials=[m.name for m in obj.data.materials]))
        evaluated.to_mesh_clear()
    wheel_cost = Counter()
    for obj in components:
        if obj['wheel_axle_y'] is not None:
            wheel_cost.update({k: obj[k] for k in ('vertices', 'polygons', 'triangles')})
    pivots = [dict(name=o.name, group=o['door_group'], local_position=list(model_matrix(o).translation),
                   open_angle_deg=o.get('open_angle_deg'))
              for o in objects if o.type == 'EMPTY' and o.get('door_group')]
    assert len(pivots) == 3
    report['variants'].append(dict(scene=name, large=bool(scene.get('large_review')),
                                   mesh_objects=len(components), evaluated=dict(totals),
                                   all_authored_wheels=dict(wheel_cost), triangles_by_owner=dict(ownership),
                                   pivots=pivots, components=components))
target = Path(sys.argv[sys.argv.index('--') + 1])
assert not target.exists(), 'Use a fresh audit output'
target.write_text(json.dumps(report, indent=2) + '\n')
print('SOURCE_AUDIT', json.dumps([{k: v for k, v in row.items() if k != 'components'}
                                for row in report['variants']]))
