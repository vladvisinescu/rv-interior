"""Import the user-provided TheoClarke T2 into a fresh offline review.

Blender --background --factory-startup --disable-autoexec --python THIS -- SOURCE OUT
SOURCE contains source/VWvan.fbx and textures/. Never modifies the input assets.
"""
from pathlib import Path
import hashlib
import json
import sys

import bpy
from mathutils import Vector

source, out = map(lambda p: Path(p).resolve(), sys.argv[sys.argv.index('--') + 1:])
assert not out.exists(), 'Use a fresh review directory'
out.mkdir(parents=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.fbx(filepath=str(source / 'source/VWvan.fbx'), use_custom_normals=True)
objects = [o for o in bpy.context.scene.objects if o.type == 'MESH']
assert objects
report = {'source_fbx_sha256': hashlib.sha256((source / 'source/VWvan.fbx').read_bytes()).hexdigest(),
          'scope': 'Blender authoring inspection only; no native/game tests', 'objects': [], 'images': []}
for o in objects:
    mesh = o.data
    mesh.calc_loop_triangles()
    points = [o.matrix_world @ v.co for v in mesh.vertices]
    # Topological islands reveal which fused source pieces can be separated safely.
    parents = list(range(len(mesh.vertices)))
    def find(i):
        while parents[i] != i:
            parents[i] = parents[parents[i]]
            i = parents[i]
        return i
    for e in mesh.edges:
        a, b = map(find, e.vertices)
        parents[b] = a
    islands = {}
    for i, p in enumerate(points):
        islands.setdefault(find(i), []).append(p)
    rows = []
    for pts in islands.values():
        rows.append({'vertices': len(pts), 'bounds': [[min(p[i] for p in pts) for i in range(3)],
                                                    [max(p[i] for p in pts) for i in range(3)]]})
    report['objects'].append({'name': o.name, 'vertices': len(mesh.vertices),
        'triangles': len(mesh.loop_triangles), 'polygons': len(mesh.polygons),
        'bounds': [[min(p[i] for p in points) for i in range(3)], [max(p[i] for p in points) for i in range(3)]],
        'materials': [m.name if m else None for m in mesh.materials],
        'uv_maps': [uv.name for uv in mesh.uv_layers], 'custom_normals': mesh.has_custom_normals,
        'island_count': len(rows), 'largest_islands': sorted(rows, key=lambda r: -r['vertices'])[:40]})

# Original maps remain external to the source archive; pack a review copy below.
maps = {}
for role, filename in [('diffuse', 'VWvan_D.tga.png'), ('normal', 'VWvan_N2.tga.png'),
                       ('metallic', 'VWvan_M2.tga.png'), ('roughness', 'VWvan_R2.tga.png')]:
    img = bpy.data.images.load(str(source / 'textures' / filename), check_existing=True)
    img.colorspace_settings.name = 'sRGB' if role == 'diffuse' else 'Non-Color'
    maps[role] = img
    report['images'].append({'role': role, 'file': filename, 'size': list(img.size),
                            'channels': img.channels, 'sha256': hashlib.sha256((source / 'textures' / filename).read_bytes()).hexdigest()})

material = bpy.data.materials.new('TheoClarke | Original PBR textures | review')
material.use_nodes = True
nodes, links = material.node_tree.nodes, material.node_tree.links
bsdf = next(n for n in nodes if n.type == 'BSDF_PRINCIPLED')
for role, socket in [('diffuse', 'Base Color'), ('metallic', 'Metallic'), ('roughness', 'Roughness')]:
    node = nodes.new('ShaderNodeTexImage'); node.image = maps[role]; node.label = role
    links.new(node.outputs['Color'], bsdf.inputs[socket])
normal = nodes.new('ShaderNodeNormalMap')
normal.inputs['Strength'].default_value = 1.0
node = nodes.new('ShaderNodeTexImage'); node.image = maps['normal']; node.label = 'normal (convention unverified)'
links.new(node.outputs['Color'], normal.inputs['Color'])
links.new(normal.outputs['Normal'], bsdf.inputs['Normal'])
for o in objects:
    o['source_creator'] = 'TheoClarke'
    o['source_license'] = 'CC BY 4.0'
    o['source_url'] = 'https://sketchfab.com/3d-models/volkswagen-t2-campervan-96ec638bcdbd44a08be3197d9dece5d5'
    o.data.materials.clear(); o.data.materials.append(material)
    for p in o.data.polygons: p.material_index = 0
for img in maps.values(): img.pack()
bpy.context.scene['review_scope'] = 'Offline source review; no PZ export or native acceptance'
bpy.context.scene['source_attribution'] = 'Volkswagen T2 Campervan by TheoClarke, CC BY 4.0'
bpy.ops.wm.save_as_mainfile(filepath=str(out / 'T2_Source_Review.blend'))
(out / 'audit.json').write_text(json.dumps(report, indent=2) + '\n')
print('T2_AUDIT', json.dumps({'objects': [{k: v for k, v in r.items() if k != 'largest_islands'} for r in report['objects']],
                            'images': report['images']}))
