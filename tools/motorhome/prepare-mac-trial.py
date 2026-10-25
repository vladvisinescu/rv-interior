"""Prepare a new disposable clone in the existing isolated Mac Tour profile.

Does not launch a game or change enabled-mod lists. Never use on gameplay saves.
"""
from pathlib import Path
import json
import shutil

repo = Path(__file__).resolve().parents[2]
sandbox = Path('/Users/visinescu/Applications/PZ Testing')
data = sandbox/'Sessions/RVInteriorRepairTour_20261021/UserData'
assert (sandbox/'AGENTS.md').is_file()
assert (data/'mods/RVInteriorRepair/42/mod.info').is_file()
world = 'RVInteriorRepair_CompactCamper_20261025_Run26'
source = data/'Saves/Sandbox/RVInteriorRepair_ANomadExterior_20261025_Run25'
target = data/'Saves/Sandbox'/world
backup = repo/'.local/motorhome-native-20261025/preferences'
assert source.is_dir() and not target.exists(), 'Preserve existing trials; inspect before rerunning'
assert not backup.exists(), 'Preserve original preference backup'
backup.mkdir(parents=True)
for name in ('latestSave.ini','options.ini'):
    if (data/name).is_file():
        shutil.copy2(data/name,backup/name)
shutil.copytree(source,target)
for payload in ('common','42'):
    shutil.copytree(repo/payload,data/'mods/RVInteriorRepair'/payload,dirs_exist_ok=True)
helper = data/'mods/RVInteriorRepair/common/media/lua/client/NWCompactNativeSmoke.lua'
assert not helper.exists()
shutil.copy2(repo/'tools/motorhome/native-smoke.lua',helper)
(data/'latestSave.ini').write_text(world+'\nSandbox\n')
record = {'world':world,'save':str(target),'helper':str(helper),'preferences':str(backup),
          'source_save':str(source),'data':str(data),'mods_lists_changed':False}
(backup.parent/'session.json').write_text(json.dumps(record,indent=2)+'\n')
print('Prepared disposable Mac trial:',target)
