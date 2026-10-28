"""Own a fresh disposable Mac Nomad room trial after the shared Tour handoff.

prepare ROOM_STAGE BODY_STAGE [RUN]: snapshot the current Tour, clone Run48, install
only this mod's two payload directories. cleanup: require normal quit and exact
owned inventories, retain evidence, restore the fresh snapshot/preferences.
Never launches a game, changes enabled lists, or accesses the Deck.
"""
from pathlib import Path
import hashlib,json,shutil,subprocess,sys

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
mode=sys.argv[1];assert mode in ('prepare','cleanup')
run=int(sys.argv[4]) if mode=='prepare' and len(sys.argv)>4 else int(sys.argv[2]) if mode=='cleanup' and len(sys.argv)>2 else 51
assert 51<=run<=200,'Named disposable Nomad runs only'
BASE=ROOT/'.local/motorhome-interiors-20261027';RUNTIME=BASE/('runtime' if run==51 else 'runtime-run'+str(run))
DATA=Path('/Users/visinescu/Applications/PZ Testing/Sessions/RVInteriorRepairTour_20261021/UserData')
MOD=DATA/'mods/RVInteriorRepair'
WORLD='RVInteriorRepair_NomadLiving_20261027_Run'+str(run)
SOURCE=DATA/'Saves/Sandbox/RVInteriorRepair_NomadBodywork_20261027_Run48'
HELPER=MOD/'common/media/lua/client/NWNomadLivingTrial.lua'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def inventory(p):return {str(f.relative_to(p)):sha(f) for f in p.rglob('*') if f.is_file()}
def write(p,value):p.write_text(json.dumps(value,indent=2)+'\n')
def closed():
    processes=subprocess.check_output(['ps','ax','-o','command='],text=True).splitlines()
    assert not any('PZ RV Tour.app/Contents/MacOS/' in p for p in processes),'Shared Tour is still in use'
def stage(p):
    p=Path(p).resolve();manifest=json.loads((p/'manifest.json').read_text())
    for rel,digest in manifest['files'].items():
        target=p/rel
        assert target.is_relative_to(p) and target.is_file() and sha(target)==digest,rel
        assert rel.startswith(('common/','42/')),'Out-of-payload candidate file'
    return p,manifest
def helper_code():
    config=[]
    for family in ('compact','large'):
        layout=json.loads((HERE/(family+'-layout.json')).read_text())
        rows=['{'+','.join((str(r['x']),str(r['y']),json.dumps(r['sprite'])))+'}' for r in layout['furniture']+layout['floor_overlays']]
        config.append(f'{family}={{length={layout["size"][1]},room={json.dumps(layout["room_name"])},objects={{'+','.join(rows)+'}}')
    code=(HERE/'native-trial.lua').read_text().replace('-- INSERT_LAYOUTS', 'local layouts={'+','.join(config)+'}')
    identity=(HERE/'item_identity.lua').read_text()
    code=code.replace('-- INSERT_ITEM_IDENTITY','local stableItemKind=(function()\n'+identity+'\nend)()')
    code=code.replace('RVInteriorRepair_NomadLiving_20261027_Run51',WORLD)
    if '--bodywork-inspection' in sys.argv:
        # Reuse the already accepted ordinary mechanics/action implementation,
        # without its historical fixture repair, cargo injection or cold proof.
        body=(HERE.parent/'bodywork-native-trial.lua').read_text().split('Events.OnKeyPressed.Add(function(key)')[0]
        body=body.replace('RVInteriorRepair_NomadBodywork_20261027_Run48',WORLD)
        code+='\n'+body+'\n'+(HERE/'integrated-inspection.lua').read_text()
    assert code.count('local layouts=')==1 and WORLD in code
    subprocess.run(['/opt/homebrew/bin/luac','-p','-'],input=code,text=True,check=True)
    return code

closed()
if mode=='prepare':
    assert not RUNTIME.exists(),'Preserve the existing trial and fresh backups'
    rooms,rm=stage(sys.argv[2]);body,bm=stage(sys.argv[3])
    assert (rooms/'map-checks.json').is_file() and len(rm['files'])==55
    for pool in rm['pools']:assert pool['layout_sha256']==sha(HERE/(pool['family']+'-layout.json')),'Stage/helper layouts differ'
    assert (body/'asset-checks.json').is_file() and (body/'script-checks.json').is_file() and bm['expected_parts']==37
    assert not set(rm['files'])&set(bm['files']),'Room/body stages overlap'
    assert SOURCE.is_dir() and not (DATA/'Saves/Sandbox'/WORLD).exists()
    assert not HELPER.exists()
    assert not list((MOD/'common/media/lua/client').glob('*Trial.lua')),'Another trial helper remains; coordinate cleanup'
    for rel in ('common/media/lua/shared/rvInteriorShared.lua','common/media/lua/shared/RVInterior_API.lua',
                'common/media/lua/server/rvInteriorServer.lua','common/media/lua/client/rvInteriorClient.lua'):
        assert sha(MOD/rel)==sha(ROOT/rel),'Fresh Tour core differs from the reviewed source: '+rel
    for rel in rm['files']:assert not (ROOT/rel).exists() and not (MOD/rel).exists(),'New rooms already installed: '+rel
    lists={str(p):sha(p) for p in (DATA/'mods/default.txt',SOURCE/'mods.txt')}
    before=inventory(SOURCE)
    code=helper_code()
    RUNTIME.mkdir(parents=True);prefs=RUNTIME/'preferences';prefs.mkdir()
    for name in ('options.ini','latestSave.ini'):shutil.copy2(DATA/name,prefs/name)
    for name in ('common','42'):
        assert not (MOD/name).is_symlink()
        shutil.copytree(MOD/name,RUNTIME/'payload-before'/name)
    for root,manifest in ((body,bm),(rooms,rm)):
        for rel,digest in manifest['files'].items():
            dest=MOD/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/rel,dest);assert sha(dest)==digest
    HELPER.write_text(code);shutil.copytree(SOURCE,DATA/'Saves/Sandbox'/WORLD)
    lists[str(DATA/'Saves/Sandbox'/WORLD/'mods.txt')]=sha(DATA/'Saves/Sandbox'/WORLD/'mods.txt')
    assert inventory(SOURCE)==before
    changes={'width':'1280','height':'800','fullScreen':'false','borderless':'false'}
    lines=(DATA/'options.ini').read_text().splitlines()
    (DATA/'options.ini').write_text('\n'.join(s.split('=',1)[0]+'='+changes[s.split('=',1)[0]] if s.split('=',1)[0] in changes else s for s in lines)+'\n')
    (DATA/'latestSave.ini').write_text(WORLD+'\nSandbox\n')
    record=dict(world=WORLD,source_world=str(SOURCE),source_inventory=before,helper=str(HELPER),helper_sha256=sha(HELPER),
        stages=[dict(path=str(p),manifest_sha256=sha(p/'manifest.json')) for p in (body,rooms)],
        preferences={p.name:sha(p) for p in prefs.iterdir()},mod_lists=lists,
        candidate_inventory={name:inventory(MOD/name) for name in ('common','42')})
    write(RUNTIME/'session.json',record)
    for p,digest in lists.items():assert sha(Path(p))==digest
    print('Prepared',WORLD,'with fresh backups; no launch or enabled-list changes')
elif mode=='cleanup':
    assert not (RUNTIME/'cleanup.json').exists(),'Already restored; do not overwrite a later session owner'
    record=json.loads((RUNTIME/'session.json').read_text());assert record['world']==WORLD
    console=(DATA/'console.txt').read_text();started=(DATA/'console.txt').stat().st_mtime>(RUNTIME/'session.json').stat().st_mtime
    if started:assert WORLD in console and 'GameThread exited.' in console,'Normal quit not confirmed'
    assert inventory(SOURCE)==record['source_inventory'],'Source disposable save changed'
    for name,files in record['candidate_inventory'].items():assert inventory(MOD/name)==files,'Intervening '+name+' changes; preserve them'
    for p,digest in record['mod_lists'].items():assert sha(Path(p))==digest,'Enabled/source list changed'
    if started:shutil.copy2(DATA/'console.txt',RUNTIME/'console.txt')
    shutil.copy2(HELPER,RUNTIME/'helper-used.lua')
    restored={}
    for name in ('common','42'):
        dest=MOD/name;assert dest.parent==MOD and not dest.is_symlink()
        expected=inventory(RUNTIME/'payload-before'/name)
        shutil.rmtree(dest);shutil.copytree(RUNTIME/'payload-before'/name,dest)
        assert inventory(dest)==expected;restored[name]=len(expected)
    for name,digest in record['preferences'].items():
        backup=RUNTIME/'preferences'/name;assert sha(backup)==digest;shutil.copy2(backup,DATA/name);assert sha(DATA/name)==digest
    write(RUNTIME/'cleanup.json',dict(normal_quit=started,restored=restored,exact_preferences=True,enabled_lists_unchanged=True,
        helper_removed=not HELPER.exists(),source_save_unchanged=True,disposable_world_retained=True,normal_game_or_deck_access=False))
    print('Fresh Tour snapshot/preferences restored exactly; evidence/world retained')
else:raise SystemExit('Use prepare ROOM_STAGE BODY_STAGE [RUN] or cleanup [RUN]')
