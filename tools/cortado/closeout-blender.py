"""Save bumper-only Cortado masters and a front review from pinned sources."""
from hashlib import sha256
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector


root = Path(__file__).resolve().parents[2]
out = Path(sys.argv[sys.argv.index('--') + 1]).resolve()
out.mkdir(parents=True)
tools = root / 'tools/cortado'
pins = json.loads((tools / 'armour-family-sources.json').read_text())['editions']
pins['Nightcap'] = json.loads((tools / 'pewter-armour-delivery-source.json').read_text())
assembly = json.loads((root / 'docs/evidence/cortado-roof-lights-v4-20261027/assembly-manifest.json').read_text())['owners']
expected = {name for name, info in assembly.items() if info['assembly'].endswith('01 Snowplough assembly')}

report = {}
for edition in ('Nightcap', 'Sunbrew', 'CriticalBrew'):
    pin = pins[edition]
    source = root / pin['source_path']
    assert sha256(source.read_bytes()).hexdigest() == pin['source_sha256']
    bpy.ops.wm.open_mainfile(filepath=str(source))
    scene = bpy.data.scenes[pin['source_scene']]
    bpy.context.window.scene = scene
    original = set(scene.objects.keys())
    matches = [obj for obj in scene.objects if obj.get('assembly', '').endswith('01 Snowplough assembly')]
    assert {obj.name for obj in matches} == expected, sorted(obj.name for obj in matches)
    for obj in matches:
        bpy.data.objects.remove(obj, do_unlink=True)
    assert set(scene.objects.keys()) == original - expected
    assert any(obj.name.endswith('Reinforced front bumper') for obj in scene.objects)
    assert sum(obj.name.startswith('Roof lamps v4 | Lamp lens ') for obj in scene.objects) == 5
    scene['armour_status'] = 'Equipped Cortado closeout with reinforced front bumper'
    for key in list(scene.keys()):
        if 'plough' in key.lower():
            del scene[key]
    scene.name = 'Cortado | ' + edition + ' bumper closeout'
    target = out / f'Cortado_{edition}_BUMPER_CLOSEOUT.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(target))
    assert sha256(source.read_bytes()).hexdigest() == pin['source_sha256']
    report[edition] = dict(source=pin['source_path'], source_sha256=pin['source_sha256'],
                           file=target.name, sha256=sha256(target.read_bytes()).hexdigest(),
                           removed_objects=sorted(expected), preserved_objects=len(original - expected))
    (out / 'manifest.json').write_text(json.dumps(report, indent=2) + '\n')

    if edition == 'Nightcap':
        camera_data = bpy.data.cameras.new('Closeout review camera')
        camera = bpy.data.objects.new('Closeout review camera', camera_data)
        scene.collection.objects.link(camera)
        focus = Vector((0, -0.2, 1.2))
        camera.location = focus + Vector((-7.0, -10.0, 3.6))
        camera.rotation_euler = (focus - camera.location).to_track_quat('-Z', 'Y').to_euler()
        camera_data.type = 'ORTHO'
        camera_data.ortho_scale = 7.1
        scene.camera = camera
        scene.render.engine = 'BLENDER_WORKBENCH'
        scene.display.shading.color_type = 'MATERIAL'
        scene.display.shading.show_cavity = True
        scene.render.resolution_x = 1100
        scene.render.resolution_y = 760
        scene.render.resolution_percentage = 100
        scene.render.image_settings.file_format = 'PNG'
        scene.render.filepath = str(out / 'pewter-front.png')
        bpy.ops.render.render(write_still=True)
