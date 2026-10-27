"""Prepare/clean a fresh Cortado pane regression after a shared runtime handoff.

Usage: python3 THIS prepare|cleanup [--attempt handedness|readability]
Must be run only after the other chat releases Tour. Exact fresh payload and
preferences are backed up/restored; no enabled lists, Deck or production saves.
"""
from pathlib import Path
import argparse,json,re,shutil,subprocess
import review_contract as rc

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('mode',choices=('prepare','cleanup'))
parser.add_argument('--attempt',choices=('handedness','readability'),default='handedness')
args=parser.parse_args()
ROOT=rc.ROOT;BASE=ROOT/'.local/cortado-bodywork-20261027'
WORK=BASE/('runtime-handedness' if args.attempt=='handedness' else 'runtime-readability')
SHADERS=BASE/('shaders-v7' if args.attempt=='handedness' else 'shaders-v8')
TOUR=Path('/Users/visinescu/Applications/PZ Testing/Sessions/RVInteriorRepairTour_20261021')
DATA=TOUR/'UserData';MOD=DATA/'mods/RVInteriorRepair'
WORLD=('RVInteriorRepair_CortadoGlazing_20261027_Run50' if args.attempt=='handedness'
       else 'RVInteriorRepair_CortadoReadability_20261027_Run56')
HELPER=MOD/'common/media/lua/client/CortadoGlazingTrial.lua'
def inventory(path):return {str(p.relative_to(path)):rc.sha(p) for p in path.rglob('*') if p.is_file()}
def write(path,value):path.write_text(json.dumps(value,indent=2)+'\n')
processes=subprocess.check_output(['ps','ax','-o','command='],text=True).splitlines()
assert not any('PZ RV Tour.app/Contents/MacOS/' in p for p in processes),'Shared Tour still in use'
mode=args.mode
if mode=='prepare':
    assert not WORK.exists() and not HELPER.exists(),'Fresh owned attempt required'
    assert not list((MOD/'common/media/lua/client').glob('*Trial.lua')),'Other trial helper remains; coordinate cleanup first'
    logs=(SHADERS/'offscreen-results.txt').read_text()
    assert logs.count('removal-isolation cases')==9
    assert 'PASS negative: omitted native handedness recovery rejected' in logs
    assert 'PASS negative: incorrect native matrix upload rejected' in logs
    files=json.loads((SHADERS/'manifest.json').read_text())['files'];assert len(files)==18
    for name,digest in files.items():assert rc.sha(SHADERS/name)==digest
    # A shader-only trial requires the complete accepted Cortado family already
    # present, without copying another chat's pending canonical payload into Tour.
    for path in (ROOT/'common').rglob('*'):
        if path.is_file() and 'Cortado' in path.name and path.parent.name!='shaders':
            assert rc.sha(MOD/path.relative_to(ROOT))==rc.sha(path),'Tour Cortado baseline differs: '+str(path)
    source=DATA/'Saves/Sandbox/RVInteriorRepair_CortadoDetails_20261026_Run41'
    target=source.parent/WORLD;assert source.is_dir() and not target.exists()
    WORK.mkdir();prefs=WORK/'preferences';prefs.mkdir()
    for name in ('options.ini','latestSave.ini'):shutil.copy2(DATA/name,prefs/name)
    source_before=inventory(source)
    lists={str(p):rc.sha(p) for p in (DATA/'mods/default.txt',source/'mods.txt')}
    for name in ('common','42'):shutil.copytree(MOD/name,WORK/'payload-before'/name)
    for name,digest in files.items():
        dest=MOD/'common/media/shaders'/name;shutil.copy2(SHADERS/name,dest);assert rc.sha(dest)==digest
    text=(ROOT/'tools/cortado/review-native-smoke.lua').read_text()
    text=text.replace('RVInteriorRepair_CortadoAudit_20261026_Run36',WORLD)
    text=text.replace("local editions={'Nightcap','Sunbrew','CriticalBrew'}","local editions={'Nightcap','Sunbrew','CriticalBrew','NightcapStock','SunbrewStock','CriticalBrewStock'}")
    text=text.replace('cortadoReviewFixture','cortadoGlazingFixture')
    pane_helper=(ROOT/'tools/cortado/glazing-native-trial.lua').read_text().replace(
        'RVInteriorRepair_CortadoGlazing_20261027_Run50',WORLD)
    if args.attempt=='readability':
        pane_helper+='\n'+(ROOT/'tools/cortado/readability-native-trial.lua').read_text()
    HELPER.write_text(text+'\n'+pane_helper)
    subprocess.run(['/opt/homebrew/bin/luac','-p',str(HELPER)],check=True)
    shutil.copytree(source,target);assert inventory(source)==source_before
    options=(DATA/'options.ini').read_text()
    for key,value in (('width','1280'),('height','800'),('fullScreen','false'),('borderless','false')):
        options,n=re.subn(r'(?m)^'+key+r'=.*$',key+'='+value,options);assert n==1
    (DATA/'options.ini').write_text(options);(DATA/'latestSave.ini').write_text(WORLD+'\nSandbox\n')
    lists[str(target/'mods.txt')]=rc.sha(target/'mods.txt')
    write(WORK/'session.json',dict(world=WORLD,helper=str(HELPER),helper_sha256=rc.sha(HELPER),
        source_save=str(source),source_inventory=source_before,mod_lists=lists,
        preferences={p.name:rc.sha(p) for p in prefs.iterdir()},
        candidate_inventory={name:inventory(MOD/name) for name in ('common','42')},shaders=files))
    print('Prepared',WORLD,'without launch; exact fresh payload/preferences saved; no enabled-list or Deck access')
else:
    assert not (WORK/'cleanup.json').exists(),'Already cleaned; never restore over a later owner'
    record=json.loads((WORK/'session.json').read_text());assert record['world']==WORLD
    console=(DATA/'console.txt').read_text()
    started=(DATA/'console.txt').stat().st_mtime>(WORK/'session.json').stat().st_mtime
    if started:assert WORLD in console and 'GameThread exited.' in console,'Normal owned quit required'
    assert inventory(Path(record['source_save']))==record['source_inventory'],'Source world changed'
    for p,digest in record['mod_lists'].items():assert rc.sha(p)==digest,'Enabled list changed'
    for name,files in record['candidate_inventory'].items():assert inventory(MOD/name)==files,'Intervening payload edit'
    if started:shutil.copy2(DATA/'console.txt',WORK/'native-console.txt')
    shutil.copy2(HELPER,WORK/'helper-used.lua')
    for name in ('common','42'):
        dest=MOD/name;assert dest.parent==MOD and not dest.is_symlink()
        shutil.rmtree(dest);shutil.copytree(WORK/'payload-before'/name,dest)
        assert inventory(dest)==inventory(WORK/'payload-before'/name)
    for name,digest in record['preferences'].items():
        saved=WORK/'preferences'/name;assert rc.sha(saved)==digest
        shutil.copy2(saved,DATA/name);assert rc.sha(DATA/name)==digest
    assert not HELPER.exists()
    write(WORK/'cleanup.json',dict(normal_quit=started,native_console_changed_after_prepare=started,
        exact_payload_restored=True,exact_preferences_restored=True,
        enabled_lists_unchanged=True,source_save_unchanged=True,helper_removed=True,deck_access=False))
    print('Owned glazing trial cleaned; exact fresh snapshot restored')
