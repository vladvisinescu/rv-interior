"""Stage only the named disposable Mac Tour door trial; no game launch/Deck.

Fresh exact payload/preferences backups are mandatory. The candidate remains
outside the installed repository payload pending native acceptance.
"""
from pathlib import Path
import hashlib,json,re,shutil,subprocess,sys
from door_fit_contract import check_stage,ROOT

base=ROOT/'.local/motorhome-door-fit-20261027';runtime=base/'runtime'
assert not runtime.exists(),'Preserve the existing trial and backups'
processes=subprocess.check_output(['ps','ax','-o','command='],text=True).splitlines()
assert not any('PZ RV Tour.app/Contents/MacOS/' in p for p in processes),'Another Tour session is running'
assert Path('/Users/visinescu/Applications/PZ Testing/AGENTS.md').is_file()
data=Path('/Users/visinescu/Applications/PZ Testing/Sessions/RVInteriorRepairTour_20261021/UserData');mod=data/'mods/RVInteriorRepair'
world='RVInteriorRepair_NomadDoors_20261027_Run45';source=data/'Saves/Sandbox/RVInteriorRepair_FinishedMotorhomes_20261025_Run29';target=data/'Saves/Sandbox'/world
assert source.is_dir() and not target.exists()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
plans=[]
for family,self_stage in (('compact','compact-self-contact-v1'),('large','large-self-contact-v3')):
    full=base/self_stage;check_stage(full);fm=json.loads((full/'manifest.json').read_text())
    rig=base/(family+'-rig-v2');rm=json.loads((rig/'manifest.json').read_text())
    assert (rig/'assembly-checks.json').is_file() and (rig/'native-door-checks.json').is_file()
    accepted={r['name']:r['sha256'] for r in json.loads((rig/'native-door-checks.json').read_text())};assert len(accepted)==12
    for row in rm['assets']:
        a=next(a for a in fm['assets'] if a['name']==row['name'])
        assert row['source_sha256']==a['fbx_sha256'] and row['animation_family'] in ('Compact','Motorhome')
        for p in row['parts']:
            assert sha(rig/'models'/(p['name']+'.fbx'))==p['sha256']
            if p['group']!='fixed':assert accepted[p['name']]==p['sha256'] and row['animation_family'] in p['clip']
    plans.append((full,fm,rig,rm))
runtime.mkdir();preferences=runtime/'preferences';preferences.mkdir()
for name in ('options.ini','latestSave.ini'):shutil.copy2(data/name,preferences/name)
lists={str(p):sha(p) for p in (data/'mods/default.txt',source/'mods.txt')}
for payload in ('common','42'):
    shutil.copytree(mod/payload,runtime/'payload-before'/payload)
    shutil.copytree(ROOT/payload,mod/payload,dirs_exist_ok=True)
shutil.copytree(source,target)
files=[];models=[];parts_by_vehicle={}
for full,fm,rig,rm in plans:
    for row in rm['assets']:
        body=row['name'];parts=[]
        for p in row['parts']:
            path=rig/'models'/(p['name']+'.fbx');dest=mod/'common/media/models_X/vehicles'/path.name;shutil.copy2(path,dest);files.append(dest)
            if p['group']=='fixed':continue
            models.extend([f'    model {p["name"]}', '    {', f'        mesh = vehicles/{p["name"]}|{p["name"]},',f'        texture = Vehicles/{body},',
                '        shader = NW_MotorhomeDoor,','        static = false,','        scale = 0.1,','    }'])
            part_id={'left_cab':'DoorFrontLeft','right_cab':'DoorFrontRight','rear':'DoorRear'}[p['group']]
            parts.extend([f'        part {part_id}','        {','            setAllModelsVisible = true,','            model Default','            {',
                f'                file = {p["name"]},','                offset = 0.0 0.0 0.0,','                rotate = 0.0 0.0 0.0,','            }',
                f'            anim Close {{ anim = {p["clip"]}, rate = 2.5, }}',f'            anim Open {{ anim = {p["clip"]}, reverse = true, rate = 2.0, }}',
                f'            anim Closed {{ anim = {p["clip"]}, reverse = true, animate = false, }}',f'            anim Opened {{ anim = {p["clip"]}, animate = false, }}','        }'])
        a=next(a for a in fm['assets'] if a['name']==body);path=full/'textures'/(body+'_Mask.png');dest=mod/'common/media/textures/Vehicles'/path.name;shutil.copy2(path,dest);files.append(dest)
        parts_by_vehicle[a['vehicle'].removeprefix('Base.')]=('\n'.join(parts),'Motorhome' if a['large'] else 'Compact')
script=mod/'common/media/scripts/vehicles/NW_FinishedMotorhomes.txt';text=script.read_text();text=text.replace('module Base\n{\n','module Base\n{\n'+'\n'.join(models)+'\n',1)
for vehicle,(parts,family) in parts_by_vehicle.items():
    pattern=r'(    vehicle '+vehicle+r'\s*\{\s*template! = NWFinished'+family+r',)'
    text,n=re.subn(pattern,lambda m:m[1]+'\n'+parts,text,count=1);assert n==1,vehicle
script.write_text(text);files.append(script)
for name in ('NW_MotorhomeDoor.vert','NW_MotorhomeDoor.frag'):
    dest=mod/'common/media/shaders'/name;shutil.copy2(ROOT/'tools/motorhome/prototype-shaders'/name,dest);files.append(dest)
helper=mod/'common/media/lua/client/NWNomadDoorTrial.lua';assert not helper.exists();shutil.copy2(ROOT/'tools/motorhome/door-native-trial.lua',helper);files.append(helper)
changes={'width':'1280','height':'800','fullScreen':'false','borderless':'false'}
lines=(data/'options.ini').read_text().splitlines();lines=[s.split('=',1)[0]+'='+changes[s.split('=',1)[0]] if s.split('=',1)[0] in changes else s for s in lines]
(data/'options.ini').write_text('\n'.join(lines)+'\n');(data/'latestSave.ini').write_text(world+'\nSandbox\n')
record=dict(world=world,data=str(data),save=str(target),source_save=str(source),helper=str(helper),mod_lists=lists,
    staged_files=[dict(path=str(p.relative_to(data)),sha256=sha(p)) for p in files],preference_hashes={p.name:sha(p) for p in preferences.iterdir()},
    scope='isolated Mac door prototype; exact fresh restoration; no normal game/Deck/list changes')
(runtime/'session.json').write_text(json.dumps(record,indent=2)+'\n')
assert all(sha(Path(p))==h for p,h in lists.items())
print('Prepared',world,len(files),'candidate files; no game launched or enabled lists changed')
