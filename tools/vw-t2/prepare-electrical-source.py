"""Import the supplied electrical FBX and pack its original PBR textures.

Background Blender --factory-startup --python THIS -- EXTRACTED_SOURCE FRESH_OUT
EXTRACTED_SOURCE contains electrical boxes.fbx and its original PNG maps.
"""
from pathlib import Path
import json
import sys

import bpy

source,out=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index('--')+1:]);assert not out.exists();out.mkdir(parents=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.fbx(filepath=str(source/'electrical boxes.fbx'),use_custom_normals=True)
rows=[]
for o in bpy.context.scene.objects:
    if o.type!='MESH':continue
    m=o.data;m.calc_loop_triangles();pts=[o.matrix_world@v.co for v in m.vertices]
    rows.append(dict(name=o.name,vertices=len(m.vertices),triangles=len(m.loop_triangles),
        lo=[min(p[i] for p in pts) for i in range(3)],hi=[max(p[i] for p in pts) for i in range(3)],
        uvs=[u.name for u in m.uv_layers],materials=[m.name if m else None for m in m.materials]))
material=bpy.data.materials.new('Electrical boxes | original PBR');material.use_nodes=True
nodes,links=material.node_tree.nodes,material.node_tree.links
bsdf=next(n for n in nodes if n.type=='BSDF_PRINCIPLED');images=[]
for suffix,socket in [('Base_Color','Base Color'),('Metallic','Metallic'),('Roughness','Roughness'),('Normal_OpenGL',None)]:
    image=bpy.data.images.load(str(source/('electrical boxes_'+suffix+'.png')),check_existing=True)
    image.colorspace_settings.name='sRGB' if socket=='Base Color' else 'Non-Color'
    tex=nodes.new('ShaderNodeTexImage');tex.image=image
    if socket:links.new(tex.outputs['Color'],bsdf.inputs[socket])
    else:
        normal=nodes.new('ShaderNodeNormalMap');links.new(tex.outputs['Color'],normal.inputs['Color']);links.new(normal.outputs['Normal'],bsdf.inputs['Normal'])
    image.pack();images.append(dict(name=image.name,size=list(image.size)))
for o in bpy.context.scene.objects:
    if o.type=='MESH':
        o.data.materials.clear();o.data.materials.append(material)
        for face in o.data.polygons:face.material_index=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Electrical_Original_Inspection.blend'))
(out/'audit.json').write_text(json.dumps(dict(objects=rows,images=images),indent=2)+'\n')
print('ELECTRICAL_SOURCE_IMPORT',len(rows),'objects; four original maps packed')
