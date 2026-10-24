"""Blender development helper; ships only the exported FBX.
Run: Blender --background --factory-startup --python build-solar.py -- OUTPUT.fbx
Coordinates are metres in the preview; bake the KI5 vehicle-mesh convention and
FBX unit conversion explicitly. Never import or overwrite another live project.
"""
import sys
from pathlib import Path
import bpy

faces = ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1),
         (1, 5, 6, 2), (2, 6, 7, 3), (4, 0, 3, 7))
# Frame, cells, ten cell dividers and four mounting feet form ONE solar panel.
boxes = [((0, -.72, 2.18), (1.1, 1.7, .045), .15),
         ((0, -.72, 2.205), (1.04, 1.64, .006), .45)]
boxes += [((x, -.72, 2.209), (.004, 1.64, .001), .8)
          for x in (-.312, -.104, .104, .312)]
boxes += [((0, -.72 + (i / 7 - .5) * 1.64, 2.209), (1.04, .004, .001), .8)
          for i in range(1, 7)]
boxes += [((x, y, 2.139), (.09, .09, .04), .15)
          for x in (-.44, .44) for y in (-1.35, -.09)]
verts, polygons, bands = [], [], []
for center, dims, band in boxes:
    start = len(verts)
    for signs in ((-1,-1,-1),(-1,1,-1),(1,1,-1),(1,-1,-1),
                  (-1,-1,1),(-1,1,1),(1,1,1),(1,-1,1)):
        verts.append(tuple((center[i] + signs[i] * dims[i] / 2) * 10 for i in range(3)))
    polygons.extend(tuple(start+i for i in f) for f in faces)
    bands.extend([band] * 6)
scene = bpy.data.scenes.new('NW_Solar_Export')
mesh = bpy.data.meshes.new('NW_NomadSolar')
mesh.from_pydata(verts, [], polygons)
mesh.update()
uv = mesh.uv_layers.new(name='UVMap')
for polygon, band in zip(mesh.polygons, bands):
    for loop in polygon.loop_indices:
        uv.data[loop].uv = (band, .5)
obj = bpy.data.objects.new('NW_NomadSolar', mesh)
scene.collection.objects.link(obj)
output = Path(sys.argv[sys.argv.index('--') + 1]).resolve()
output.parent.mkdir(parents=True, exist_ok=True)
with bpy.context.temp_override(scene=scene, view_layer=scene.view_layers[0],
                              selected_objects=[obj], selected_editable_objects=[obj],
                              active_object=obj, object=obj):
    bpy.ops.export_scene.fbx(filepath=str(output), use_selection=True,
        object_types={'MESH'}, global_scale=.01, apply_unit_scale=False,
        apply_scale_options='FBX_SCALE_NONE', bake_space_transform=True,
        axis_forward='-Z', axis_up='Y', add_leaf_bones=False)
print(f'Exported {len(verts)} vertices, {len(polygons)} faces to {output}')
