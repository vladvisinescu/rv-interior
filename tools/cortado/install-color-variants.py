"""Install reviewed staged paint editions into source, never a running game."""
from pathlib import Path
import hashlib
import json
import shutil
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/cortado/doors'))
from driver_scripts import with_driver_door
stages=[Path(p).resolve() for p in sys.argv[1:]]
assert len(stages)==2
names={'Base.Cortado65Sunbrew':('Sunbrew','Sunbrew'),
       'Base.Cortado65CriticalBrew':('CriticalBrew','Critical Brew')}
canonical=(ROOT/'tools/cortado/vehicle-script.txt').read_text()
seen=set();results=[]
for stage in stages:
    m=json.loads((stage/'manifest.json').read_text());vehicle=m['vehicle']
    assert vehicle in names and vehicle not in seen and len(m['assets'])==2
    assert m['assets'][0].get('surface_bake'), 'Rebuild with the current contact-surface exporter'
    seen.add(vehicle);key,title=names[vehicle]
    assert m['driver_door']['clip']=='CortadoDriverClosing'
    expected={f'models/Cortado_{key}{suffix}.fbx' for suffix in ('','_DriverDoor')}
    expected.update(f'textures/Cortado_{key}'+suffix+'.png' for suffix in ('','_Mask','_Lights','_Surface'))
    assert {record['path'] for record in m['files']}==expected, 'Install only the exact edition model/texture payload'
    for record in m['files']:
        source=stage/record['path']
        assert hashlib.sha256(source.read_bytes()).hexdigest()==record['sha256']
        target=ROOT/'common/media'/('models_X/vehicles' if source.suffix=='.fbx' else 'textures/Vehicles')/source.name
        shutil.copy2(source,target);record['path']=str(target.relative_to(ROOT))
    script=canonical.replace('Cortado65Nightcap','Cortado65'+key).replace('Cortado_Nightcap','Cortado_'+key)
    script=script.replace('shader = CortadoBody,','shader = CortadoSatinBody,').replace('shader = CortadoWheel,','shader = CortadoSatinWheel,')
    for wheel in ('Driver','Passenger'):
        old='Cortado_Wheel'+wheel;new='Cortado_'+key+'_Wheel'+wheel
        script=script.replace('model '+old,'model '+new).replace('file = '+old+',','file = '+new+',')
    if 'part DoorFrontLeft' not in script:script=with_driver_door(script,key)
    script_path=ROOT/'common/media/scripts/vehicles'/('Cortado65'+key+'.txt')
    script_path.write_text(script)
    for p in [script_path,*[ROOT/'common/media/shaders'/('CortadoSatin'+kind+ext) for kind in ('Body','Wheel') for ext in ('.frag','_static.vert')],
              *[ROOT/'common/media/shaders'/('CortadoDriverDoor'+ext) for ext in ('.frag','.vert')]]:
        m['files'].append(dict(path=str(p.relative_to(ROOT)),sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    m['shader_revision']='2026-10-26 native rigid driver door; preserved contact/material response'
    m['runtime_status']='Native scene review required after rebuilding assets'
    (ROOT/'tools/cortado'/('assets-'+key.lower()+'.json')).write_text(json.dumps(m,indent=2)+'\n')
    results.append((vehicle,title))
translations=ROOT/'common/media/lua/shared/Translate/EN/IG_UI.json'
text=json.loads(translations.read_text())
for vehicle,title in results:text['IGUI_VehicleName'+vehicle.split('.')[1]]='65 Cortado '+title
translations.write_text(json.dumps(text,indent=2)+'\n')
print('Installed Sunbrew and Critical Brew; Nightcap payload files unchanged; no game writes.')
