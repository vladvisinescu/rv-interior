"""Finalize a staged wallpaper without editing source/model inputs.
Background Blender SCENE.blend --python THIS -- FRESH_OUTPUT
"""
from pathlib import Path
import bpy,sys,json,hashlib
out=Path(sys.argv[sys.argv.index('--')+1]).resolve();assert not out.exists();out.mkdir()
s=bpy.context.scene;g=s.compositing_node_group
# Migrate the initial .x top-left UV pilot; fresh builds already retain Assimp's
# converted bottom-left chart. Vehicle UVs must never be changed by this repair.
if s.get('actor_uv_space')!='Assimp converted: Blender bottom-left':
 for obj in s.objects:
  if obj.type=='MESH' and obj.name.startswith('Zombie '):
   for uv in obj.data.uv_layers[0].data:uv.uv.y=1-uv.uv.y
 s['actor_uv_space']='Assimp converted: Blender bottom-left'

rl=next(n for n in g.nodes if n.bl_idname=='CompositorNodeRLayers');exp=next(n for n in g.nodes if n.bl_idname=='CompositorNodeExposure');over=next(n for n in g.nodes if n.bl_idname=='CompositorNodeAlphaOver')
for socket in over.inputs:
 for link in list(socket.links):g.links.remove(link)
g.links.new(exp.outputs['Image'],over.inputs['Background']);g.links.new(rl.outputs['Image'],over.inputs['Foreground'])
s.render.use_compositing=True
s.render.resolution_percentage=45
scale=next(n for n in g.nodes if n.bl_idname=='CompositorNodeScale');image=next(n for n in g.nodes if n.bl_idname=='CompositorNodeImage').image
scale.inputs['X'].default_value=int(s.render.resolution_x*.45)/image.size[0];scale.inputs['Y'].default_value=int(s.render.resolution_y*.45)/image.size[1]
s.render.filepath=str(out/'preview.png');bpy.ops.render.render(write_still=True)
# Save with final full-resolution setup, then render the wallpaper.
s.render.resolution_percentage=100
scale.inputs['X'].default_value=s.render.resolution_x/image.size[0];scale.inputs['Y'].default_value=s.render.resolution_y/image.size[1]
s.cycles.samples=192;s.render.filepath=str(out/'T2_Quiet_Tense_iPhone17Pro_1206x2622.png')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'T2_Quiet_Tense_Wallpaper.blend'))
print('FINAL_WALLPAPER_RENDER_START',out,flush=True)
bpy.ops.render.render(write_still=True)
print('FINAL_WALLPAPER_READY',s.render.filepath,flush=True)
