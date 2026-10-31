import bpy,json
from pathlib import Path
s=bpy.context.scene
out=Path('/Users/visinescu/Documents/Codex/2026-10-25/clark-cortez-study/outputs/nightcap-hd-v001')
s.render.engine='CYCLES'
s.cycles.device='CPU'
s.cycles.samples=96
s.cycles.use_denoising=True
s.render.resolution_x=1920
s.render.resolution_y=1440
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
for camera,filename in [('Front review','nightcap-front-hd.png'),('Rear review','nightcap-rear-hd.png'),('Front close detail','nightcap-front-detail-hd.png')]:
 s.camera=bpy.data.objects[camera]
 s.render.filepath=str(out/filename)
 bpy.ops.render.render(write_still=True)
 print('COMPLETED '+filename,flush=True)
print('NIGHTCAP_HD_RENDERS_COMPLETE',flush=True)
