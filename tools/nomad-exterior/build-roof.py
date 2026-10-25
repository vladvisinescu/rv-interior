"""Export the reviewed single-draw-call roof gear and the uncovered native rack.

Blender --background --factory-startup --python tools/nomad-exterior/build-roof.py
The geometry is in metres and uses the accepted KI5 x10 local-vertex convention.
Only native FBX/PNG assets ship. No Blender or Python gameplay dependency.
"""
from pathlib import Path
import hashlib
import json
import bpy
import bmesh

ROOT = Path(__file__).resolve().parents[2]
SOURCE = Path(__file__).with_name('roof-geometry.json')
data = json.loads(SOURCE.read_text())
scene = bpy.data.scenes.new('NW_Nomad_Roof_Export')
output_dir = ROOT / 'common/media/models_X/vehicles'
output_dir.mkdir(parents=True, exist_ok=True)
records = []
for key, name in [('gear', 'NW_NomadSolar'), ('rack', 'NW_NomadRoofrack')]:
    source = data[key]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(c*10 for c in v) for v in source['verts']], [], source['faces'])
    mesh.update()
    if key == 'gear':
        # Design cubes have double-sided studio materials; ship outward normals.
        bm = bmesh.new(); bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(mesh); bm.free()
    uv = mesh.uv_layers.new(name='UVMap')
    for i, polygon in enumerate(mesh.polygons):
        for j, loop in enumerate(polygon.loop_indices):
            uv.data[loop].uv = ((source['colors'][i]+.5)/16, .5) if key == 'gear' else source['uvs'][i][j]
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    output = output_dir / (name+'.fbx')
    with bpy.context.temp_override(scene=scene, view_layer=scene.view_layers[0],
                                  selected_objects=[obj], selected_editable_objects=[obj],
                                  active_object=obj, object=obj):
        bpy.ops.export_scene.fbx(filepath=str(output), use_selection=True,
            object_types={'MESH'}, global_scale=1, apply_unit_scale=False,
            apply_scale_options='FBX_SCALE_NONE', bake_space_transform=False,
            axis_forward='-Z', axis_up='Y', add_leaf_bones=False, bake_anim=False)
    records.append({'file': output.relative_to(ROOT).as_posix(), 'vertices': len(mesh.vertices),
                    'faces': len(mesh.polygons), 'sha256': hashlib.sha256(output.read_bytes()).hexdigest(),
                    'bounds_m': [[min(v[i] for v in source['verts']) for i in range(3)],
                                 [max(v[i] for v in source['verts']) for i in range(3)]]})
    print(name, len(mesh.vertices), 'vertices;', len(mesh.polygons), 'faces')
(SOURCE.parent/'roof-manifest.json').write_text(json.dumps({
    'source_sha256': hashlib.sha256(SOURCE.read_bytes()).hexdigest(), 'assets': records,
    'visual_only': True, 'native_rack_cargo_rules_preserved': True,
    'native_reference': 'KI5 Vehicles_85chevyStepVan_Body.fbx; only cargo cover component removed',
    'attribution': 'Native rack/ladder geometry and UVs remain KI5; private derived visual',
}, indent=2)+'\n')
