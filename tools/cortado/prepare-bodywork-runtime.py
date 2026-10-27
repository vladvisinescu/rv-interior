"""Prepare/clean one disposable Cortado bodywork trial in the isolated Mac Tour.

Usage: python3 tools/cortado/prepare-bodywork-runtime.py prepare|cleanup
No launch, Deck, enabled-list or production-save changes. Candidate assets stay
outside the installed repository payload until native acceptance.
"""
from pathlib import Path
import hashlib,json,re,shutil,subprocess,sys
import review_contract as rc
from bodywork_catalogue import PARTS

ROOT=rc.ROOT;BASE=ROOT/'.local/cortado-bodywork-20261027';WORK=BASE/'runtime'
TOUR=Path('/Users/visinescu/Applications/PZ Testing/Sessions/RVInteriorRepairTour_20261021')
DATA=TOUR/'UserData';MOD=DATA/'mods/RVInteriorRepair'
WORLD='RVInteriorRepair_CortadoBodywork_20261027_Run46'
HELPER=MOD/'common/media/lua/client/CortadoBodyworkTrial.lua'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def closed():
    rows=subprocess.check_output(['ps','-axo','comm=,args='],text=True).splitlines()
    assert not any(str(TOUR/'PZ RV Tour.app/Contents/MacOS/JavaAppLauncher') in p for p in rows), 'Shared Tour still running'
def snapshot():
    for part in ('common','42'):
        assert not (MOD/part).is_symlink()
        subprocess.run(['rsync','-a','--delete','--exclude=.DS_Store',str(ROOT/part)+'/',str(MOD/part)+'/'],check=True)
        assert not subprocess.check_output(['rsync','-acni','--delete','--exclude=.DS_Store',str(ROOT/part)+'/',str(MOD/part)+'/'])
def catalogue_lua():
    rows=[]
    for p in PARTS:
        inputs={}
        for key,item in (('metal','SheetMetal'),('small','SmallSheetMetal'),('screws','Screws'),('hinges','Hinge'),('fuel','BlowTorch'),('glass','GlassPanel'),('tape','DuctTape')):
            if p.get(key):inputs['Base.'+item]=p[key]
        values=','.join('['+json.dumps(k)+']='+str(v) for k,v in inputs.items())
        rows.append('{recipe='+json.dumps(p['recipe'])+',item='+json.dumps('Base.'+p['item'])+',inputs={'+values+'}}')
    return '{'+','.join(rows)+'}'

assert len(sys.argv) in (2,4) and sys.argv[1] in ('prepare','cleanup')
if len(sys.argv)==4:
    assert sys.argv[2]=='--attempt';attempt=int(sys.argv[3]);assert 1<=attempt<=20
    if attempt>1:WORK=BASE/('runtime-'+str(attempt));WORLD='RVInteriorRepair_CortadoBodywork_20261027_Run'+str(45+attempt)
closed()
if sys.argv[1]=='prepare':
    assert not WORK.exists() and not HELPER.exists()
    for name in ('NWNomadDoorTrial.lua','NWMotorhomeMaterialTrial.lua','CortadoGreyArmourSmoke.lua'):
        assert not (MOD/'common/media/lua/client'/name).exists(), 'Other fixture not cleaned: '+name
    part_stage=BASE/'parts-v3';payload=BASE/'payload-v9';shaders=BASE/'shaders-v6'
    assert 'PASS negative: incorrect native hinge rejected' in (part_stage/'native-verification.log').read_text()
    assert 'PASS installed B42 ScriptParser and Fixing.Load' in (BASE/'script-check-v8.log').read_text()
    shader_check=(BASE/'shader-check-v6.log').read_text()
    assert shader_check.count('removal-isolation cases')==9
    assert 'PASS negative: vehicle-long roof-stripe projection rejected' in shader_check
    assert (BASE/'native-coordinates.log').read_text().count('PASS native model-space glazing coordinates')==12
    source=DATA/'Saves/Sandbox/RVInteriorRepair_CortadoDetails_20261026_Run41';target=source.parent/WORLD
    assert source.is_dir() and not target.exists()
    WORK.mkdir();preferences=WORK/'preferences';preferences.mkdir()
    for name in ('options.ini','latestSave.ini'):shutil.copy2(DATA/name,preferences/name)
    lists={str(p):sha(p) for p in (DATA/'mods/default.txt',source/'mods.txt')}
    snapshot();shutil.copytree(source,target);lists[str(target/'mods.txt')]=sha(target/'mods.txt')
    copies=[]
    for edition in rc.EDITIONS:
        m=json.loads((part_stage/edition/'manifest.json').read_text())
        for model in m['models'].values():
            path=part_stage/edition/'models'/model['file'];assert sha(path)==model['sha256']
            copies.append((path,MOD/'common/media/models_X/vehicles'/path.name))
    for path in payload.rglob('*'):
        if path.is_file() and path.suffix in ('.txt','.json','.lua') and path.name!='catalogue.json':
            copies.append((path,MOD/'common/media'/path.relative_to(payload)))
    shader_manifest=json.loads((shaders/'manifest.json').read_text())
    for name,digest in shader_manifest['files'].items():
        path=shaders/name;assert sha(path)==digest;copies.append((path,MOD/'common/media/shaders'/name))
    copies += [(BASE/'manual-art/Item_CortadoBodyworkManual.png',MOD/'common/media/textures/Item_CortadoBodyworkManual.png'),
        (BASE/'manual-art/CortadoManual.png',MOD/'common/media/textures/WorldItems/CortadoManual.png'),
        (BASE/'manual-world-v2/CortadoManual.fbx',MOD/'common/media/models_X/WorldItems/CortadoManual.fbx')]
    for path,dest in copies:
        assert path.is_file();dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,dest);assert sha(path)==sha(dest)
    text=(ROOT/'tools/cortado/review-native-smoke.lua').read_text()
    text=text.replace('RVInteriorRepair_CortadoAudit_20261026_Run36',WORLD)
    text=text.replace("local editions={'Nightcap','Sunbrew','CriticalBrew'}","local editions={'Nightcap','Sunbrew','CriticalBrew','NightcapStock','SunbrewStock','CriticalBrewStock'}")
    text=text.replace('for index=(first or D.edition),3 do','for index=(first or D.edition),#editions do').replace('D.edition%3+1','D.edition%#editions+1')
    text=text.replace('cortadoReviewFixture','cortadoBodyworkFixture')
    light=(ROOT/'tools/cortado/armour-native-light-check.lua').read_text().replace('RVInteriorRepair_CortadoArmour_20261027_Grey01',WORLD).replace('cortadoArmourFixture','cortadoBodyworkFixture')
    # The original grey fixture used one vehicle. Family trials must not reuse
    # the previous vehicle's actual bulb objects when changing edition.
    light=light.replace(' originalFixture(index)\n',' originalFixture(index)\n D.armourOriginal=nil;D.armourCase=0\n',1)
    body=(ROOT/'tools/cortado/bodywork-native-trial.lua').read_text().replace('__CORTADO_CATALOGUE__',catalogue_lua()).replace('RVInteriorRepair_CortadoBodywork_20261027_Run46',WORLD)
    HELPER.write_text(text+'\n'+light+'\n'+body)
    assert '__CORTADO_CATALOGUE__' not in HELPER.read_text() and 'Run36' not in HELPER.read_text()
    subprocess.run(['/opt/homebrew/bin/luac','-p',str(HELPER)],check=True)
    options=(DATA/'options.ini').read_text()
    for key,value in (('width','1280'),('height','800'),('fullScreen','false'),('borderless','false')):
        options,n=re.subn(r'(?m)^'+key+r'=.*$',key+'='+value,options);assert n==1
    (DATA/'options.ini').write_text(options);(DATA/'latestSave.ini').write_text(WORLD+'\nSandbox\n')
    record=dict(world=WORLD,source_save=str(source),save=str(target),helper=str(HELPER),helper_sha256=sha(HELPER),
        preferences={p.name:sha(p) for p in preferences.iterdir()},mod_lists=lists,
        candidate_files={str(dest):sha(dest) for _,dest in copies},native_acceptance=False)
    (WORK/'session.json').write_text(json.dumps(record,indent=2)+'\n')
    print('Prepared',WORLD,len(copies),'candidate files; canonical payload and enabled lists unchanged; no launch')
else:
    assert not (WORK/'cleanup.json').exists(), 'Owned trial already cleaned; do not restore over a later session'
    record=json.loads((WORK/'session.json').read_text());assert record['world']==WORLD
    assert all(sha(p)==digest for p,digest in record['mod_lists'].items()), 'Enabled lists changed'
    if HELPER.exists():assert sha(HELPER)==record['helper_sha256'], 'Intervening helper edit'
    followup=record.get('followup_helper')
    if followup and Path(followup['path']).exists():assert sha(followup['path'])==followup['sha256'], 'Intervening followup helper edit'
    # Do not mislabel the previous chat's console as this trial's evidence when
    # a locked screen prevented launching the prepared session.
    started=(DATA/'console.txt').stat().st_mtime>(WORK/'session.json').stat().st_mtime
    if started:shutil.copy2(DATA/'console.txt',WORK/'native-console.txt')
    snapshot()
    for name,digest in record['preferences'].items():
        path=WORK/'preferences'/name;assert sha(path)==digest;shutil.copy2(path,DATA/name);assert sha(DATA/name)==digest
    assert not HELPER.exists()
    if followup:assert not Path(followup['path']).exists()
    short=record.get('short_reload_helper')
    if short and Path(short['path']).exists():
        assert short['path']=='/private/tmp/cortado-Run47.lua' and sha(short['path'])==short['sha256']
        Path(short['path']).unlink() # Exact generated copy is retained under WORK.
    (WORK/'cleanup.json').write_text(json.dumps(dict(game_closed=True,preferences_restored=True,enabled_lists_unchanged=True,
        temporary_helper_removed=True,payload_checksum_parity=True,native_console_changed_after_prepare=started,
        disposable_world_retained=WORLD),indent=2)+'\n')
    print('Cleaned owned bodywork trial; exact preferences/lists preserved and canonical payload parity verified')
