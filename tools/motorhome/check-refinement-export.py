"""Independently compare staged FBX corners/ownership to an editable Nomad.

Background Blender REVIEW.blend --python THIS -- STAGE [--negative-controls]
Reads the binary FBX without Blender's importer. Never installs or saves a blend.
The gameplay profile changes only bevel segment counts on 32 named components.
"""
import copy
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy

assert bpy.app.background
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'tests'), str(Path(__file__).resolve().parent)]
from fbx_mesh import nodes, walk
from model_geometry import model_matrix
from finished_native import face_uvs, surface_role, wheel_role
from camper_materials import light_role_for_object


def decode(path):
    geometries = [n for n in walk(nodes(path.read_bytes())) if n[0] == 'Geometry']
    assert len(geometries) == 1
    fields = {n: p[0] for n, p, c in geometries[0][2] if n in ('Vertices', 'PolygonVertexIndex')}
    normal = next(c for n, p, c in geometries[0][2] if n == 'LayerElementNormal')
    normal = {n: p[0] for n, p, c in normal}
    uv = [c for n, p, c in geometries[0][2] if n == 'LayerElementUV']
    assert len(uv) == 1, 'This iteration retains the primary atlas; contact UV is pending'
    uv = {n: p[0] for n, p, c in uv[0]}
    assert normal['MappingInformationType'] == uv['MappingInformationType'] == b'ByPolygonVertex'
    assert all(layer['ReferenceInformationType'] in (b'Direct', b'IndexToDirect') for layer in (normal,uv))
    result, face = [], []
    for ci, raw in enumerate(fields['PolygonVertexIndex']):
        vi = raw if raw >= 0 else -raw-1
        ni = normal['NormalsIndex'][ci] if normal['ReferenceInformationType'] == b'IndexToDirect' else ci
        ui = uv['UVIndex'][ci] if uv['ReferenceInformationType'] == b'IndexToDirect' else ci
        corner = dict(p=list(fields['Vertices'][vi*3:vi*3+3]),
                      n=list(normal['Normals'][ni*3:ni*3+3]), uv=list(uv['UV'][ui*2:ui*2+2]))
        assert all(math.isfinite(v) for v in corner['p']+corner['n']+corner['uv'])
        assert abs(sum(v*v for v in corner['n'])-1) < .002
        face.append(corner)
        if raw < 0:
            assert len(face) >= 3
            result.append(face)
            face = []
    assert not face
    return result, len(fields['Vertices'])//3


def corresponding(actual, expected):
    assert len(actual) == len(expected), 'Face coverage changed'
    worst = dict(p=0., n=0., uv=0.)
    for fi, (face, reference) in enumerate(zip(actual, expected)):
        assert len(face) == len(reference), 'Corner inventory changed'
        for a, b in zip(face, reference):
            for field, tolerance in (('p', .00003), ('n', .0003), ('uv', .000001)):
                error = max(abs(x-y) for x, y in zip(a[field], b[field]))
                worst[field] = max(worst[field], error)
                assert error < tolerance, ('Export changed '+field+' or polygon winding', fi, error, a[field], b[field])
    return worst


def partition(owners, counts):
    cursor = dict(vertices=0, faces=0, corners=0)
    assert len({o['name'] for o in owners}) == len(owners), 'Duplicate owner'
    for owner in owners:
        assert owner['door_group'] in ('fixed', 'left_cab', 'right_cab', 'rear')
        for key in cursor:
            lo, hi = owner[key]
            assert lo == cursor[key] and hi > lo, 'Owner coverage gap/overlap'
            cursor[key] = hi
    assert cursor == counts, 'Unowned export data'


def native_vector(v):
    return [v.x, v.z, -v.y]


stage = Path(sys.argv[sys.argv.index('--')+1]).resolve()
manifest = json.loads((stage/'manifest.json').read_text())
digest = hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
assert digest == manifest['source_sha256']
reports = []
for name, asset in zip(('01 Ivory Base', '02 Forest Base', '03 Ivory Armored', '04 Forest Armored'), manifest['assets']):
    scene = bpy.data.scenes[name]
    bpy.context.window.scene = scene
    scene.frame_set(1)
    objects = [o for o in bpy.data.collections[name].objects if o.type == 'MESH'
               and (o.get('wheel_axle_y') is None or wheel_role(o['wheel_axle_y'], bool(scene.get('large_review'))) == 'cosmetic')]
    objects.sort(key=lambda o: (any(surface_role(m.name, o.name) == 'glass' for m in o.data.materials), o.name))
    assert len(asset['native_lod']) == 32
    revised = [o for o in objects if o.get('refinement_profile')]
    assert {o.name for o in revised} == {o['owner'] for o in asset['native_lod']}
    for obj in revised:
        bevel = next(m for m in obj.modifiers if m.type == 'BEVEL')
        bevel.segments = 2 if bevel.name == 'Refinement manufactured return' else 3
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    owners_path = stage/asset['ownership_file']
    assert hashlib.sha256(owners_path.read_bytes()).hexdigest() == asset['ownership_sha256']
    ownership = json.loads(owners_path.read_text())
    assert ownership['source_sha256'] == digest
    assert [o.name for o in objects] == [o['name'] for o in ownership['owners']]
    fbx = stage/'models'/(asset['name']+'.fbx')
    assert hashlib.sha256(fbx.read_bytes()).hexdigest() == asset['fbx_sha256']
    actual, vertex_count = decode(fbx)
    counts = dict(vertices=vertex_count, faces=len(actual), corners=sum(map(len, actual)))
    partition(ownership['owners'], counts)
    expected, cursor = [], dict(vertices=0, faces=0, corners=0)
    for obj, owner in zip(objects, ownership['owners']):
        parent = obj
        while parent is not None and not parent.get('door_group'):
            parent = parent.parent
        assert owner['door_group'] == (parent['door_group'] if parent else 'fixed'), 'Door provenance changed'
        evaluated = obj.evaluated_get(depsgraph)
        data = evaluated.to_mesh()
        matrix = model_matrix(obj)
        normals = matrix.to_3x3().inverted().transposed()
        points = [matrix@v.co for v in data.vertices]
        center = tuple(sum((model_matrix(obj)@v.co)[i] for v in obj.data.vertices)/len(obj.data.vertices) for i in range(3))
        lamp = light_role_for_object(obj.name, center)
        start = len(expected)
        for face in data.polygons:
            if face.area <= 1e-12:
                continue
            mat = obj.data.materials[min(face.material_index, len(obj.data.materials)-1)]
            role = surface_role(mat.name, obj.name)
            alias = mat.name+(' ['+lamp+']' if lamp else (' ['+role+']' if role else ''))
            tile = next(t['tile'] for t in asset['materials'] if t['alias'] == alias)
            uv = face_uvs([points[i] for i in face.vertices], (normals@face.normal).normalized(), tile)
            row = []
            for vi, li, texcoord in zip(face.vertices, face.loop_indices, uv):
                point = points[vi].copy()
                point.z -= .4
                row.append(dict(p=native_vector(point*10), n=native_vector((normals@data.corner_normals[li].vector).normalized()), uv=list(texcoord)))
            expected.append(row)
        cursor['vertices'] += len(data.vertices)
        cursor['faces'] = len(expected)
        cursor['corners'] = sum(map(len, expected))
        assert all(owner[k][1] == cursor[k] for k in cursor), 'Incorrect owner face/vertex span'
        assert owner['triangles'] == sum(len(p)-2 for p in expected[start:])
        evaluated.to_mesh_clear()
    worst = corresponding(actual, expected)
    assert asset['triangles'] == sum(len(p)-2 for p in actual)
    # Palette, alpha, lamp artwork and role masks must remain byte-identical.
    for suffix in ('', '_Mask', '_Lights'):
        filename = asset['name']+suffix+'.png'
        assert (stage/'textures'/filename).read_bytes() == (ROOT/'common/media/textures/Vehicles'/filename).read_bytes(), 'Palette/optical/lamp atlas changed'
    controls = []
    if '--negative-controls' in sys.argv and len(reports) == 0:
        for field in ('p', 'n', 'uv', 'winding'):
            broken = copy.deepcopy(actual[:1])
            if field == 'winding':
                broken[0].reverse()
            else:
                broken[0][0][field][0] += .1
            try:
                corresponding(broken, expected[:1])
            except AssertionError:
                controls.append(field)
            else:
                raise AssertionError('Accepted corrupt '+field)
        broken = copy.deepcopy(ownership['owners'])
        broken[1]['faces'][0] += 1
        try:
            partition(broken, counts)
        except AssertionError:
            controls.append('ownership')
        else:
            raise AssertionError('Accepted owner coverage gap')
    reports.append(dict(name=asset['name'], owners=len(objects), **counts, triangles=asset['triangles'],
                        fbx_sha256=asset['fbx_sha256'],ownership_sha256=asset['ownership_sha256'],
                        maximum_corner_errors=worst, negative_controls=controls))
report = dict(source_sha256=digest, scope='staged source/FBX agreement; native game acceptance pending', assets=reports)
(stage/'export-checks.json').write_text(json.dumps(report, indent=2)+'\n')
print('REFINEMENT_EXPORT_PASS', json.dumps(report))
