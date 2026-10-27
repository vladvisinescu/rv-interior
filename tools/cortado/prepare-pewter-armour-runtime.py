"""Prepare/clean an owned disposable Mac fixture after the shared game exits.

Usage: python3 tools/cortado/prepare-pewter-armour-runtime.py prepare|cleanup
Never launches or stops a game. Never changes enabled-mod lists.
"""
from pathlib import Path
import hashlib
import json
import re
import shutil
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[2]
TOUR=Path('/Users/visinescu/Applications/PZ Testing/Sessions/RVInteriorRepairTour_20261021')
DATA=TOUR/'UserData';MOD=DATA/'mods/RVInteriorRepair'
WORK=ROOT/'.local/pewter-armour-delivery-20261027/runtime'
WORLD='RVInteriorRepair_CortadoArmour_20261027_Grey01'
HELPER=MOD/'common/media/lua/client/CortadoGreyArmourSmoke.lua'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def closed():
    processes=subprocess.check_output(['ps','-axo','comm=,args='],text=True).splitlines()
    assert not any(str(TOUR/'PZ RV Tour.app/Contents/MacOS/JavaAppLauncher') in p for p in processes), 'Shared Tour still running'


def snapshot():
    for part in ('common','42'):
        assert not (MOD/part).is_symlink()
        subprocess.run(['rsync','-a','--delete','--exclude=.DS_Store',str(ROOT/part)+'/',str(MOD/part)+'/'],check=True)
        assert not subprocess.check_output(['rsync','-acni','--delete','--exclude=.DS_Store',str(ROOT/part)+'/',str(MOD/part)+'/'])


def main():
    assert len(sys.argv)==2 and sys.argv[1] in ('prepare','cleanup')
    closed()
    if sys.argv[1]=='prepare':
        assert not WORK.exists() and not HELPER.exists()
        assert not (MOD/'common/media/lua/client/NWMotorhomeMaterialTrial.lua').exists(), 'Other chat has not cleaned its fixture'
        WORK.mkdir();preferences=WORK/'preferences';preferences.mkdir()
        source=DATA/'Saves/Sandbox/RVInteriorRepair_CortadoDetails_20261026_Run41'
        target=source.parent/WORLD;assert source.is_dir() and not target.exists()
        for name in ('options.ini','latestSave.ini'):shutil.copy2(DATA/name,preferences/name)
        shutil.copytree(source,target);snapshot()
        text=(ROOT/'tools/cortado/review-native-smoke.lua').read_text()
        text=text.replace("RVInteriorRepair_CortadoAudit_20261026_Run36",WORLD)
        text=text.replace("local editions={'Nightcap','Sunbrew','CriticalBrew'}","local editions={'Nightcap'}")
        text=text.replace('for index=(first or D.edition),3 do','for index=(first or D.edition),#editions do')
        text=text.replace('D.edition%3+1','D.edition%#editions+1')
        text=text.replace('cortadoReviewFixture','cortadoArmourFixture')
        text+='\n'+(ROOT/'tools/cortado/armour-native-light-check.lua').read_text()
        assert WORLD in text and 'Run36' not in text
        HELPER.write_text(text)
        options=(DATA/'options.ini').read_text()
        for key,value in (('width','1280'),('height','800'),('fullScreen','false'),('borderless','false')):
            options=re.sub(r'(?m)^'+key+r'=.*$',key+'='+value,options)
        (DATA/'options.ini').write_text(options)
        (DATA/'latestSave.ini').write_text(WORLD+'\nSandbox\n')
        record=dict(world=WORLD,source_save=str(source),save=str(target),helper=str(HELPER),helper_sha256=sha(HELPER),
            preferences={p.name:sha(p) for p in preferences.iterdir()},
            mod_lists={str(p):sha(p) for p in (DATA/'mods/default.txt',source/'mods.txt',target/'mods.txt')})
        (WORK/'session.json').write_text(json.dumps(record,indent=2)+'\n')
        print('Prepared',WORLD,'with a guarded native door/light controller; enabled lists unchanged')
    else:
        record=json.loads((WORK/'session.json').read_text());assert record['world']==WORLD
        assert all(sha(Path(p))==digest for p,digest in record['mod_lists'].items())
        if HELPER.exists():assert sha(HELPER)==record['helper_sha256']
        shutil.copy2(DATA/'console.txt',WORK/'native-console.txt')
        snapshot()
        for name,digest in record['preferences'].items():
            source=WORK/'preferences'/name;assert sha(source)==digest
            shutil.copy2(source,DATA/name);assert sha(DATA/name)==digest
        assert not HELPER.exists()
        (WORK/'cleanup.json').write_text(json.dumps(dict(game_closed=True,preferences_restored=True,enabled_lists_unchanged=True,
            temporary_helper_removed=True,payload_checksum_parity=True,disposable_world_retained=WORLD),indent=2)+'\n')
        print('Cleaned owned fixture: preferences/lists preserved, canonical payload parity verified; disposable world retained')


if __name__=='__main__':main()
