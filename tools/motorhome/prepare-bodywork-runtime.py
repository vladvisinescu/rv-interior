"""Own one disposable Nomad Tour trial after an explicit cross-chat handoff.

prepare PAYLOAD: fresh backups, exact candidate copy, new disposable world.
cleanup: require normal quit, retain evidence, restore exact fresh snapshot.
No launcher, enabled-list mutation, standard sandbox or Deck access.
"""
from pathlib import Path
import hashlib,json,shutil,subprocess,sys
ROOT=Path(__file__).resolve().parents[2];BASE=ROOT/'.local/motorhome-bodywork-20261027';runtime=BASE/'runtime'
DATA=Path('/Users/visinescu/Applications/PZ Testing/Sessions/RVInteriorRepairTour_20261021/UserData')
MOD=DATA/'mods/RVInteriorRepair';WORLD='RVInteriorRepair_NomadBodywork_20261027_Run48'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def inventory(p):return {str(f.relative_to(p)):sha(f) for f in p.rglob('*') if f.is_file()}
def closed():
    processes=subprocess.check_output(['ps','ax','-o','command='],text=True).splitlines()
    assert not any('PZ RV Tour.app/Contents/MacOS/' in p for p in processes),'Tour is still in use'
def write(p,value):p.write_text(json.dumps(value,indent=2)+'\n')
closed();mode=sys.argv[1]
if mode=='prepare':
    assert not runtime.exists(),'Do not overwrite an owned attempt or its backups'
    payload=Path(sys.argv[2]).resolve();manifest=json.loads((payload/'manifest.json').read_text())
    assert (payload/'asset-checks.json').is_file() and (payload/'script-checks.json').is_file()
    assert manifest['expected_parts']==37
    for rel,digest in manifest['files'].items():assert sha(payload/rel)==digest,rel
    source=DATA/'Saves/Sandbox/RVInteriorRepair_NomadDoors_20261027_Run45';world=DATA/'Saves/Sandbox'/WORLD
    assert source.is_dir() and not world.exists()
    runtime.mkdir(parents=True);prefs=runtime/'preferences';prefs.mkdir()
    for name in ('options.ini','latestSave.ini'):shutil.copy2(DATA/name,prefs/name)
    lists={str(p):sha(p) for p in (DATA/'mods/default.txt',source/'mods.txt')}
    before=inventory(source)
    for name in ('common','42'):
        shutil.copytree(MOD/name,runtime/'payload-before'/name)
        shutil.copytree(ROOT/name,MOD/name,dirs_exist_ok=True)
    for rel,digest in manifest['files'].items():
        dest=MOD/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(payload/rel,dest);assert sha(dest)==digest
    helper=MOD/'common/media/lua/client/NWNomadBodyworkTrial.lua';assert not helper.exists()
    shutil.copy2(ROOT/'tools/motorhome/bodywork-native-trial.lua',helper)
    shutil.copytree(source,world);assert inventory(source)==before
    changes={'width':'1280','height':'800','fullScreen':'false','borderless':'false'}
    lines=(DATA/'options.ini').read_text().splitlines()
    (DATA/'options.ini').write_text('\n'.join(s.split('=',1)[0]+'='+changes[s.split('=',1)[0]] if s.split('=',1)[0] in changes else s for s in lines)+'\n')
    (DATA/'latestSave.ini').write_text(WORLD+'\nSandbox\n')
    record=dict(world=WORLD,source_world=str(source),payload=str(payload),helper=str(helper),
        preferences={p.name:sha(p) for p in prefs.iterdir()},mod_lists=lists,
        candidate_inventory={name:inventory(MOD/name) for name in ('common','42')},
        candidate_manifest_sha256=sha(payload/'manifest.json'),source_save_unchanged=True)
    write(runtime/'session.json',record)
    for p,h in lists.items():assert sha(Path(p))==h
    print('Prepared',WORLD,'without launching or changing enabled lists')
elif mode=='revise':
    record=json.loads((runtime/'session.json').read_text());assert record['world']==WORLD
    console=(DATA/'console.txt').read_text();assert WORLD in console and 'GameThread exited.' in console
    for name,files in record['candidate_inventory'].items():assert inventory(MOD/name)==files,'Intervening '+name+' changes'
    for p,h in record['mod_lists'].items():assert sha(Path(p))==h
    payload=Path(sys.argv[2]).resolve();manifest=json.loads((payload/'manifest.json').read_text())
    assert (payload/'asset-checks.json').is_file() and (payload/'script-checks.json').is_file()
    assert manifest['expected_parts']==37
    assert set(manifest['files'])==set(json.loads((Path(record['payload'])/'manifest.json').read_text())['files'])
    for rel,digest in manifest['files'].items():assert sha(payload/rel)==digest
    attempt=1
    while (runtime/('attempt-'+str(attempt))).exists():attempt+=1
    previous=runtime/('attempt-'+str(attempt));previous.mkdir()
    shutil.copy2(DATA/'console.txt',previous/'console.txt');shutil.copy2(runtime/'session.json',previous/'session.json')
    shutil.copy2(Path(record['helper']),previous/'helper-used.lua')
    for rel,digest in manifest['files'].items():
        dest=MOD/rel;shutil.copy2(payload/rel,dest);assert sha(dest)==digest
    shutil.copy2(ROOT/'tools/motorhome/bodywork-native-trial.lua',Path(record['helper']))
    record.update(payload=str(payload),candidate_manifest_sha256=sha(payload/'manifest.json'),
        candidate_inventory={name:inventory(MOD/name) for name in ('common','42')})
    write(runtime/'session.json',record)
    print('Revised only owned Nomad candidate/helper; prior console/session retained',previous)
elif mode=='cleanup':
    record=json.loads((runtime/'session.json').read_text());assert record['world']==WORLD
    console=(DATA/'console.txt').read_text();assert WORLD in console and 'GameThread exited.' in console,'Normal save/quit not confirmed'
    for name,files in record['candidate_inventory'].items():assert inventory(MOD/name)==files,'Intervening '+name+' changes; preserve before restoring'
    for p,h in record['mod_lists'].items():assert sha(Path(p))==h,'Enabled/source list changed'
    shutil.copy2(DATA/'console.txt',runtime/'console.txt');shutil.copy2(Path(record['helper']),runtime/'helper-used.lua')
    restored={}
    for name in ('common','42'):
        dest=MOD/name;assert dest.parent==MOD and not dest.is_symlink()
        expected=inventory(runtime/'payload-before'/name)
        shutil.rmtree(dest);shutil.copytree(runtime/'payload-before'/name,dest)
        assert inventory(dest)==expected;restored[name]=len(expected)
    for name,digest in record['preferences'].items():
        backup=runtime/'preferences'/name;assert sha(backup)==digest;shutil.copy2(backup,DATA/name);assert sha(DATA/name)==digest
    for p,h in record['mod_lists'].items():assert sha(Path(p))==h
    write(runtime/'cleanup.json',dict(normal_quit=True,restored=restored,exact_preferences=True,enabled_lists_unchanged=True,
        helper_removed=not Path(record['helper']).exists(),disposable_world_retained=True,normal_game_or_deck_access=False))
    print('Fresh exact Tour snapshot/preferences restored; world/evidence retained')
else:raise SystemExit('Use prepare PAYLOAD or cleanup')
