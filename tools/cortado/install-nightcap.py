"""Install a verified staged Cortado into source payload only; never a game."""
from pathlib import Path
import hashlib
import json
import shutil
import sys

ROOT=Path(__file__).resolve().parents[2]
stage=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(ROOT/'tools/cortado/doors'))
from driver_scripts import with_driver_door
m=json.loads((stage/'manifest.json').read_text())
assert m['vehicle']=='Base.Cortado65Nightcap' and len(m['assets'])==4
assert m['assets'][0].get('surface_bake'), 'Rebuild with the current contact-surface exporter'
assert m['driver_door']['clip']=='CortadoDriverClosing'
expected={f'models/{name}.fbx' for name in ('Cortado_Nightcap','Cortado_Nightcap_DriverDoor','Cortado_WheelDriver','Cortado_WheelPassenger')}
expected.update('textures/Cortado_Nightcap'+suffix+'.png' for suffix in ('','_Mask','_Lights','_Surface'))
assert {record['path'] for record in m['files']}==expected, 'Install only the exact driver-aware model/texture payload'
for record in m['files']:
    source=stage/record['path']
    assert hashlib.sha256(source.read_bytes()).hexdigest()==record['sha256']
    target=ROOT/'common/media'/('models_X/vehicles' if source.suffix=='.fbx' else 'textures/Vehicles')/source.name
    shutil.copy2(source,target)
    record['path']=str(target.relative_to(ROOT))

# Cortado shaders and vehicle script are independent canonical source files.
neutral=ROOT/'common/media/textures/Vehicles/Cortado_Neutral.png'
assert neutral.is_file()
script_path=ROOT/'common/media/scripts/vehicles/Cortado65Nightcap.txt'
script=(ROOT/'tools/cortado/vehicle-script.txt').read_text()
if 'part DoorFrontLeft' not in script:script=with_driver_door(script,'Nightcap')
script_path.write_text(script)
translations=ROOT/'common/media/lua/shared/Translate/EN/IG_UI.json'
text=json.loads(translations.read_text());text['IGUI_VehicleNameCortado65Nightcap']='65 Cortado Nightcap'
translations.write_text(json.dumps(text,indent=2)+'\n')
for p in [neutral,script_path,*[ROOT/'common/media/shaders'/(n+e) for n in ('CortadoBody','CortadoWheel') for e in ('.frag','_static.vert')],
          *[ROOT/'common/media/shaders'/('CortadoDriverDoor'+e) for e in ('.frag','.vert')]]:
    m['files'].append(dict(path=str(p.relative_to(ROOT)),sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
m['shader_revision']='2026-10-26 native rigid driver door; preserved contact/material response'
m['runtime_status']='Native scene review required after rebuilding assets'
(ROOT/'tools/cortado/native-assets.json').write_text(json.dumps(m,indent=2)+'\n')
print('Installed independent Cortado assets into source; no game files changed')
