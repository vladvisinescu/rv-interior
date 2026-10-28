"""Check saved conduit routing against the untouched v9 checkpoint.

Background Blender REVIEW.blend --python THIS -- INPUT.blend MANIFEST OUTPUT
This checks visual mesh connections, not functional wiring or game behavior.
"""
from pathlib import Path
import json
import sys

import bpy
from mathutils import Vector

baseline, manifest, output = map(Path, sys.argv[sys.argv.index('--')+1:])
assert not output.exists()
rows = json.loads(manifest.read_text())['returns']
current = {o.name: o for o in bpy.context.scene.objects if o.type == 'MESH'}
trimmed = {row['stem']: row for row in rows if row['cut_vertices']}
with bpy.data.libraries.load(str(baseline.resolve()), link=False) as (available, loaded):
    names = tuple(name for name in available.objects if name in current)
    loaded.objects = list(names)
temporary = bpy.data.collections.new('Temporary conduit comparison')
bpy.context.scene.collection.children.link(temporary)
for ref in loaded.objects:
    temporary.objects.link(ref)
bpy.context.view_layer.update()

def records(o):
    mesh = o.data
    return dict(faces=[tuple(p.vertices) for p in mesh.polygons],
                uv=[[tuple(v.uv) for v in layer.data] for layer in mesh.uv_layers],
                normals=[tuple(n.vector) for n in mesh.corner_normals])

preserved = 0
trimmed_normal_error = 0.0
for name, ref in zip(names, loaded.objects):
    actual = current[name]
    if actual.type != 'MESH':
        continue
    a_records, b_records = records(actual), records(ref)
    for key in a_records:
        if key == 'normals' and name in trimmed:
            # Shortening a cylinder recomputes its geometric corner normals.
            # Allow float noise only; all untouched meshes remain exact.
            assert len(a_records[key]) == len(b_records[key])
            error = max((Vector(a)-Vector(b)).length for a, b in zip(a_records[key], b_records[key]))
            assert error < .0001, (name, error)
            trimmed_normal_error = max(trimmed_normal_error, error)
        else:
            assert a_records[key] == b_records[key], (name, key)
    assert actual.matrix_world == ref.matrix_world, name
    changed = set(trimmed.get(name, {}).get('cut_vertices', []))
    assert len(actual.data.vertices) == len(ref.data.vertices), name
    for i, (a, b) in enumerate(zip(actual.data.vertices, ref.data.vertices)):
        if i in changed:
            aw = actual.matrix_world @ a.co
            bw = ref.matrix_world @ b.co
            assert abs(aw.x-bw.x) < 1e-6 and abs(aw.y-bw.y) < 1e-6, name
            assert abs(aw.z-trimmed[name]['cut_center'][2]) < 1e-6, name
            assert aw.z > bw.z, name
        else:
            assert (a.co-b.co).length < 1e-7, (name, i)
    preserved += not bool(changed)

connections = []
for row in rows:
    elbow = current[row['elbow']]
    paths = [Vector(p) for p in row['path']]
    assert len(elbow.data.vertices) == len(paths)*12
    for i, expected in enumerate(paths):
        ring = [elbow.matrix_world @ v.co for v in elbow.data.vertices[i*12:(i+1)*12]]
        center = sum(ring, Vector())/12
        assert (center-expected).length < 1e-6, row['stem']
    cut = Vector(row['cut_center'])
    assert abs((paths[0]-cut).length-.002) < 1e-6
    assert (paths[1]-cut).length < 1e-6
    entry = Vector(row['entry'])
    normal = Vector(row['entry_normal'])
    plate = current[row['plate']]
    inv = plate.matrix_world.inverted()
    hit, point, _, _ = plate.ray_cast(inv @ Vector((3, entry.y, entry.z)),
                                     (inv.to_3x3() @ Vector((-1, 0, 0))).normalized())
    assert hit and (plate.matrix_world @ point-entry).length < 1e-5
    assert abs(paths[-1].x-entry.x+.012) < 1e-6
    seal = current[row['seal']]
    assert (seal.matrix_world.translation-entry-normal*.005).length < 1e-6
    assert (seal.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized().dot(normal) > .99999
    assert all(.35 < p.z < 1.27 for p in paths)
    assert elbow.data.materials[0] == current[row['stem']].data.materials[0]
    connections.append(dict(stem=row['stem'], wall=plate.name,
                            entry=list(entry), embedded_depth_m=.012))

report = dict(scope='Offline visual routing only', connected_ends=len(connections),
              connections=connections, preserved_prior_meshes=preserved,
              trimmed_stems=sorted(trimmed), trimmed_vertices_per_stem=12,
              prior_topology_uvs_transforms_unchanged=True,
              untouched_mesh_normals_exact=True,
              shortened_stem_max_normal_vector_error=trimmed_normal_error,
              cut_ring_xy_unchanged=True, source_joint_overlap_m=.002,
              all_six_seals_follow_actual_wall=True, game_testing=False)
assert len(connections) == 6 and len(trimmed) == 4
output.write_text(json.dumps(report, indent=2)+'\n')
print('T2_CONDUIT_CHECK_PASS', json.dumps(report))
