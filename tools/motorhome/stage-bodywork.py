"""Assemble checked Nomad rigs, self masks and native window/door bindings.

Usage: python3 THIS SHADERS FRESH_PAYLOAD. No canonical/Tour edits.
All previous vehicle IDs, physics, item types and mechanics are retained. The
only added native parts are left/right fixed living glazing (37 vs 35 parts).
"""
from pathlib import Path
import hashlib,json,re,shutil,subprocess,sys
from door_fit_contract import ROOT,check_stage
BASE=ROOT/'.local/motorhome-door-fit-20261027';shaders=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve()
assert not out.exists();out.mkdir(parents=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
source_script=ROOT/'common/media/scripts/vehicles/NW_FinishedMotorhomes.txt'
assert source_script.read_bytes()==subprocess.check_output(['git','show','7f1816e:common/media/scripts/vehicles/NW_FinishedMotorhomes.txt'],cwd=ROOT)
text=source_script.read_text();definitions=[];bindings={};assets=[]
def copy(source,relative):
    dest=out/'common/media'/relative;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,dest)
def work(kind):
    return ('            table '+kind+'\n            {\n'
        '                items { 1 { tags = base:screwdriver, count = 1, keep = true, equip = primary, } }\n'
        '                time = 300,\n                skills = Mechanics:3,\n                recipes = Basic Mechanics,\n'
        '                test = Vehicles.'+('Install' if kind=='install' else 'Uninstall')+'Test.Default,\n'
        '                complete = Vehicles.'+('InstallComplete.Window' if kind=='install' else 'UninstallComplete.Default')+',\n            }\n')
for family,contact in [('compact','compact-self-contact-v1'),('large','large-self-contact-v3')]:
    full=BASE/contact;check_stage(full);fm=json.loads((full/'manifest.json').read_text());rig=BASE/(family+'-rig-v2')
    rm=json.loads((rig/'manifest.json').read_text());assert len(rm['assets'])==4
    for row in rm['assets']:
        parts=[]
        a=next(a for a in fm['assets'] if a['name']==row['name'])
        for p in row['parts']:
            path=rig/'models'/(p['name']+'.fbx');assert sha(path)==p['sha256']
            copy(path,Path('models_X/vehicles')/path.name)
            if p['group']=='fixed':continue
            side=p['side'];shader='NW_Motorhome'+side+'Door'
            definitions.append('    model '+p['name']+'\n    {\n        mesh = vehicles/'+p['name']+'|'+p['name']+',\n'
                '        texture = Vehicles/'+row['name']+',\n        shader = '+shader+',\n        static = false,\n        scale = 0.1,\n    }\n')
            part={'Driver':'DoorFrontLeft','Passenger':'DoorFrontRight','Rear':'DoorRear'}[side]
            parts.append('        part '+part+'\n        {\n            setAllModelsVisible = true,\n'
                + ('            table uninstall { requireUninstalled = , }\n' if side != 'Rear' else '')
                +
                '            model Default { file = '+p['name']+', offset = 0.0 0.0 0.0, rotate = 0.0 0.0 0.0, }\n'
                '            anim Close { anim = '+p['clip']+', rate = 2.5, }\n'
                '            anim Open { anim = '+p['clip']+', reverse = true, rate = 2.0, }\n'
                '            anim Closed { anim = '+p['clip']+', reverse = true, animate = false, }\n'
                '            anim Opened { anim = '+p['clip']+', animate = false, }\n        }\n')
        # The rear glazing belongs to its moving leaf; fixed outer rear panes
        # belong to the side glazing bundles. Keep native created/missing state.
        for side in ('Left','Right'):
            parts.append('        part WindowFront'+side+'\n        {\n            parent = Windshield,\n            window { openable = false, }\n            table install { requireInstalled = Windshield, }\n        }\n')
        parts.append('        part WindshieldRear\n        {\n            parent = DoorRear,\n            table install { requireInstalled = DoorRear, }\n        }\n')
        for side,x in [('Left',1.5),('Right',-1.5)]:
            slot='WindowRear'+side;area='NomadLiving'+side
            parts.append('        part '+slot+'\n        {\n            specificItem = false,\n            itemType = Base.RearWindow2,\n'
                '            area = '+area+',\n            mechanicArea = '+side+',\n            category = bodywork,\n'
                '            mechanicRequireKey = true,\n            durability = 2,\n            window { openable = false, }\n'+work('install')+work('uninstall')+
                '            lua { create = Vehicles.Create.Window, init = Vehicles.Init.Window, }\n        }\n'
                '        area '+area+' { xywh = '+str(x)+' 0.0 0.70 1.20, }\n')
        bindings[a['vehicle'].removeprefix('Base.')]=''.join(parts)
        if a['large']:
            pattern=r'(    model '+row['name'].removeprefix('NW_')+r'\s*\{.*?shader = )NW_MotorhomeBody'
            text,n=re.subn(pattern,r'\1NW_MotorhomeLargeBody',text,count=1,flags=re.S);assert n==1
        mask=full/'textures'/(row['name']+'_Mask.png');assert sha(mask)==a['texture_sha256']['mask'];copy(mask,Path('textures/Vehicles')/mask.name)
        assets.append(dict(name=row['name'],vehicle=a['vehicle'],parts=[{k:v for k,v in p.items() if k not in ('owners','source_faces')} for p in row['parts']],source_master_sha256=rm['source_master_sha256'],mask_sha256=sha(mask)))
text=text.replace('Closed visual doors; four physics contacts.','Native animated doors and fixed glazing bundles; four physics contacts.')
text=text.replace('module Base\n{\n','module Base\n{\n'+''.join(definitions),1)
for vehicle,extra in bindings.items():
    pattern=r'(    vehicle '+vehicle+r'\s*\{\s*template! = NWFinished(?:Compact|Motorhome),)'
    text,n=re.subn(pattern,lambda m:m[1]+'\n'+extra,text,count=1);assert n==1
path=out/'common/media/scripts/vehicles/NW_FinishedMotorhomes.txt';path.parent.mkdir(parents=True,exist_ok=True);path.write_text(text)
sm=json.loads((shaders/'manifest.json').read_text())
for filename,digest in sm['files'].items():
    assert sha(shaders/filename)==digest;copy(shaders/filename,Path('shaders')/filename)
manifest=dict(source_commit='09fdbba',installed_predecessor='7f1816e',added_parts=['WindowRearLeft','WindowRearRight'],
    expected_parts=37,glazing_policy='continuous wraparound geometry with Windshield/front-side native zones; fixed side living/rear bundles; WindshieldRear on rear leaf; opaque entry doors',
    assets=assets,files={str(p.relative_to(out)):sha(p) for p in out.rglob('*') if p.is_file()},native_acceptance='pending')
(out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('STAGED',len(assets),'variants',len(manifest['files']),'files; no installed/sandbox payload changed')
