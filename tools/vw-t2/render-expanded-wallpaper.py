"""Verify and render the full Blender street wallpaper. Never overwrites a source.
Background Blender DRESSED_CROWD.blend --python THIS -- FRESH_FINAL_DIRECTORY
"""
from pathlib import Path
import bpy,json,sys,hashlib
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
out=Path(sys.argv[sys.argv.index('--')+1]).resolve();assert not out.exists();out.mkdir()
s=bpy.context.scene;source=bpy.data.filepath;s.frame_set(51);s.view_layers[0].update()
roots=[o for o in s.objects if o.type=='EMPTY' and o.name.startswith('Zombie ')];assert len(roots)==124
copies=[o for o in roots if o.get('copy_of')];assert len(copies)==62
links=0
for copy in copies:
 original=s.objects[copy['copy_of']]
 assert sorted(o.data.name for o in original.children)==sorted(o.data.name for o in copy.children)
 for child in copy.children:assert any(child.data is x.data for x in original.children);links+=1
assert s.frame_current==51 and s.get('houses')==2 and s.get('street_lights')==2
assert not any(n.bl_idname=='CompositorNodeImage' for n in s.compositing_node_group.nodes)
assert not any(i.name.startswith('clouds-imagen') for i in bpy.data.images)
assert all(i.packed_file for i in bpy.data.images if i.source=='FILE')
front=s.camera.rotation_euler.to_quaternion().inverted()@Vector((0,-1,0));assert front.x<0 and front.y<0
points=[]
for o in s.objects:
 if o.type=='MESH' and o.name.startswith('T2_'):
  points += [world_to_camera_view(s,s.camera,o.matrix_world@Vector(p)) for p in o.bound_box]
van_frame=[[min(p[i] for p in points),max(p[i] for p in points)] for i in (0,1)]
assert all(0<v<1 for bounds in van_frame for v in bounds),van_frame
s.render.resolution_percentage=100;s.cycles.samples=160;s.cycles.use_denoising=True
s.render.filepath=str(out/'T2_Distant_Moon_iPhone17Pro_1206x2622.png')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'T2_Distant_Moon_Wallpaper.blend'))
report=dict(source=source,resolution=[s.render.resolution_x,s.render.resolution_y],samples=s.cycles.samples,zombies=len(roots),initial_set=62,exact_dressed_copies=62,shared_child_meshes=links,all_duplicate_geometry_materials_preserved=True,houses=s['houses'],streetlights=s['street_lights'],front_southwest=True,van_frame_bounds=van_frame,all_images_packed=True,generated_cloud_image_used=False,sky='Blender procedural distant clouds and geometric moon',renderer='Blender 5.1.2 Cycles CPU',game_testing=False)
(out/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
print('EXPANDED_FINAL_RENDER_START',out,flush=True);bpy.ops.render.render(write_still=True)
for name in ['T2_Distant_Moon_iPhone17Pro_1206x2622.png','T2_Distant_Moon_Wallpaper.blend']:
 p=out/name;report.setdefault('files',[]).append(dict(path=str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
(out/'verification.json').write_text(json.dumps(report,indent=2)+'\n');print('EXPANDED_FINAL_READY',out,flush=True)
