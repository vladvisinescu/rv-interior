import bpy
from pathlib import Path
s=bpy.context.scene
out=Path('/Users/visinescu/Documents/Codex/2026-10-25/clark-cortez-study/outputs/nightcap-hd-v003-wide-cab-windows')
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=48;s.cycles.use_denoising=True
s.render.resolution_x=1600;s.render.resolution_y=1200;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
for camera,name in [('Front review','nightcap-wide-windows-front.png'),('Wide cab window detail','nightcap-cab-corner-detail.png')]:
 s.camera=bpy.data.objects[camera];s.render.filepath=str(out/name)
 bpy.ops.render.render(write_still=True)
 print('COMPLETED '+name,flush=True)
print('WINDOW_REVIEW_COMPLETE',flush=True)
