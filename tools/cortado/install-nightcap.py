"""Install a verified staged Cortado into source payload only; never a game."""
from pathlib import Path
import hashlib
import json
import shutil
import sys

ROOT=Path(__file__).resolve().parents[2]
stage=Path(sys.argv[1]).resolve()
m=json.loads((stage/'manifest.json').read_text())
assert m['vehicle']=='Base.Cortado65Nightcap' and len(m['assets'])==3
for record in m['files']:
    source=stage/record['path']
    assert hashlib.sha256(source.read_bytes()).hexdigest()==record['sha256']
    target=ROOT/'common/media'/('models_X/vehicles' if source.suffix=='.fbx' else 'textures/Vehicles')/source.name
    shutil.copy2(source,target)
    record['path']=str(target.relative_to(ROOT))

# Reuse our original renderer, under independent Cortado asset names.
for source,target in [('NW_MotorhomeBody','CortadoBody'),('NW_CamperWheel','CortadoWheel')]:
    for ext in ('.frag','_static.vert'):
        shutil.copy2(ROOT/'common/media/shaders'/(source+ext),ROOT/'common/media/shaders'/(target+ext))
neutral=ROOT/'common/media/textures/Vehicles/Cortado_Neutral.png'
shutil.copy2(ROOT/'common/media/textures/Vehicles/NW_CamperNeutral.png',neutral)

# Independent StepVan-derived mechanics: no Nomad vehicle/template dependency.
base=(ROOT/'common/media/scripts/vehicles/NW_BlockCamper.txt').read_text()
body=base.split('    template vehicle NWBlockCamper\n    {',1)[1].split('\n    vehicle NWBlockCamperIvory',1)[0]
body=body.rsplit('    }',1)[0]
for old,new in [('NW_CamperNeutral','Cortado_Neutral'),('NWCamperWheelRight','Cortado_WheelDriver'),
                ('NWCamperWheelLeft','Cortado_WheelPassenger'),('2.18 2.25 5.35','2.3368 2.25 5.45'),
                ('2.25 5.60','2.40 5.95'),('0.84','0.956'),('-0.84','-0.956'),
                ('1.66','1.5867'),('-1.70','-1.4613'),('0.365','0.368'),
                ('3.15','3.10'),('-2.83','-3.00'),('2.83','3.00'),
                ('1.50','1.60'),('-1.50','-1.60'),('1.55','1.65'),('-1.55','-1.65'),
                ('0.75','1.70'),('1.84','1.94')]:
    body=body.replace(old,new)
# Keep tire service areas compact: the global 0.75 replacement is only wanted
# for the cab access location, not the longitudinal tire-area extent.
body=body.replace('0.70 1.70','0.70 0.75')
lines=['module Base','{']
for asset in m['assets']:
    name=asset['name']
    lines += [f'    model {name}','    {',f'        mesh = vehicles/{name}|{name},',
              '        texture = Vehicles/Cortado_Nightcap,',
              '        shader = '+('CortadoBody' if name=='Cortado_Nightcap' else 'CortadoWheel')+',',
              '        static = TRUE,','        scale = 0.1,','    }']
lines += ['    vehicle Cortado65Nightcap','    {'+body,
          '        textureMask = Vehicles/Cortado_Nightcap_Mask,',
          '        textureLights = Vehicles/Cortado_Nightcap_Lights,',
          '        model { file = Cortado_Nightcap, scale = 1.0, offset = 0.0 0.0 0.0, }',
          '        skin { texture = Vehicles/Cortado_Nightcap, }','    }','}','']
(ROOT/'common/media/scripts/vehicles/Cortado65Nightcap.txt').write_text('\n'.join(lines))
translations=ROOT/'common/media/lua/shared/Translate/EN/IG_UI.json'
text=json.loads(translations.read_text());text['IGUI_VehicleNameCortado65Nightcap']='65 Cortado Nightcap'
translations.write_text(json.dumps(text,indent=2)+'\n')
for p in [neutral,*[ROOT/'common/media/shaders'/(n+e) for n in ('CortadoBody','CortadoWheel') for e in ('.frag','_static.vert')]]:
    m['files'].append(dict(path=str(p.relative_to(ROOT)),sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
(ROOT/'tools/cortado/native-assets.json').write_text(json.dumps(m,indent=2)+'\n')
print('Installed independent Cortado assets into source; no game files changed')
