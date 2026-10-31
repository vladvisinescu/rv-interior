import bpy
from pathlib import Path
s=bpy.context.scene
out=Path('/Users/visinescu/Documents/Codex/2026-10-25/clark-cortez-study/outputs/nightcap-hd-v002-dark-roof')
s.render.engine='CYCLES'
s.cycles.device='CPU'
s.cycles.samples=64
s.cycles.use_denoising=True
s.render.resolution_x=1920
s.render.resolution_y=1440
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
for camera,filename in [('Front review','nightcap-dark-roof-front-hd.png'),('Roof close detail','nightcap-dark-roof-detail-hd.png')]:
 s.camera=bpy.data.objects[camera]
 s.render.filepath=str(out/filename)
 bpy.ops.render.render(write_still=True)
 print('COMPLETED '+filename,flush=True)
print('NIGHTCAP_CONTRAST_RENDERS_COMPLETE',flush=True)
