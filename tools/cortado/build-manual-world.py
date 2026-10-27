"""Author the original Cortado manual world mesh in background Blender.

Run Blender --background --python THIS -- ART_DIRECTORY FRESH_MODEL_DIRECTORY.
Creates a dedicated .blend source and a small native magazine FBX; no game writes.
"""
from pathlib import Path
import json,sys
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fbx_normals import normalize_native_normals

art,out=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index('--')+1:]);assert not out.exists() and bpy.app.background
out.mkdir(parents=True);scene=bpy.data.scenes.new('Cortado workshop manual');bpy.context.window.scene=scene
# Native vehicle-compatible Y-up export. The book is authored Z-up in metres.
v=[(x,y,z) for x,y,z in [(-.105,-.145,0),(.105,-.145,0),(.105,.145,0),(-.105,.145,0),(-.105,-.145,.014),(.105,-.145,.014),(.105,.145,.014),(-.105,.145,.014)]]
faces=[(4,5,6,7),(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
mesh=bpy.data.meshes.new('CortadoManual');mesh.from_pydata(v,[],faces);mesh.update()
uv=mesh.uv_layers.new(name='UVMap')
coords=[[(0,.25),(.5,.25),(.5,1),(0,1)],[(.5,.25),(1,.25),(1,1),(.5,1)]]
for poly in mesh.polygons:
    values=coords[poly.index] if poly.index<2 else [(.02,.04),(.98,.04),(.98,.20),(.02,.20)]
    for loop,value in zip(poly.loop_indices,values):uv.data[loop].uv=value
obj=bpy.data.objects.new('CortadoManual',mesh);scene.collection.objects.link(obj)
material=bpy.data.materials.new('Original Cortado manual cover');material.use_nodes=True
nodes=material.node_tree.nodes;texture=nodes.new('ShaderNodeTexImage');texture.image=bpy.data.images.load(str(art/'CortadoManual.png'));texture.image.pack()
bs=nodes.get('Principled BSDF');material.node_tree.links.new(texture.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.82
mesh.materials.append(material);scene['cortado_manual_original_art']=True
scene.view_layers[0].objects.active=obj;obj.select_set(True)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'CortadoManual.blend'))
with bpy.context.temp_override(scene=scene,view_layer=scene.view_layers[0],active_object=obj,object=obj,selected_objects=[obj],selected_editable_objects=[obj]):
    bpy.ops.export_scene.fbx(filepath=str(out/'CortadoManual.fbx'),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',bake_space_transform=True,axis_forward='-Z',axis_up='Y',add_leaf_bones=False)
normalize_native_normals(out/'CortadoManual.fbx')
(out/'manifest.json').write_text(json.dumps(dict(original_vertices=len(v),polygons=6,triangles=12,dimensions_m=[.21,.29,.014],native_game_verified=False),indent=2)+'\n')
print('Original native manual authored:',out)
