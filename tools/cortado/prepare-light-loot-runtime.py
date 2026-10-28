"""One-shot Run70 normal-lighting, settled cold restart and read-only loot follow-up.

Usage: python3 THIS prepare|cleanup. Exact fresh backup/restore, no Deck/Blender.
"""
from pathlib import Path
import json,re,shutil,subprocess,sys
import review_contract as rc

base=rc.ROOT/'.local/cortado-light-loot-20261028';work=base/'runtime-run70'
data=Path('/Users/visinescu/Applications/PZ Testing/Sessions/RVInteriorRepairTour_20261021/UserData')
mod=data/'mods/RVInteriorRepair';world='RVInteriorRepair_CortadoLightLoot_20261028_Run70'
helper=mod/'common/media/lua/client/CortadoLightLootTrial.lua'
def inventory(path):return {str(p.relative_to(path)):rc.sha(p) for p in path.rglob('*') if p.is_file()}
def write(path,value):path.write_text(json.dumps(value,indent=2)+'\n')
rows=subprocess.check_output(['ps','ax','-o','command='],text=True).splitlines()
assert not any(any(app in row for app in ('PZ RV Tour.app/Contents/MacOS/', 'PZ Testing.app/Contents/MacOS/', 'PZ CamperRoom.app/Contents/MacOS/')) for row in rows),'Another isolated game is in use'
mode=sys.argv[1];assert mode in ('prepare','cleanup')
if mode=='prepare':
 assert not work.exists() and not helper.exists(),'Fresh attempt required'
 assert not list((mod/'common/media/lua/client').glob('*Trial.lua')),'Another trial remains'
 source=data/'Saves/Sandbox/RVInteriorRepair_CortadoAcceptance_20261028_Run69'
 target=source.parent/world;assert source.is_dir() and not target.exists()
 work.mkdir(parents=True);(work/'preferences').mkdir()
 for name in ('options.ini','latestSave.ini'):shutil.copy2(data/name,work/'preferences'/name)
 original=inventory(source);lists={str(p):rc.sha(p) for p in (data/'mods/default.txt',source/'mods.txt')}
 for name in ('common','42'):
  assert not (mod/name).is_symlink();shutil.copytree(mod/name,work/'payload-before'/name)
  shutil.rmtree(mod/name);shutil.copytree(rc.ROOT/name,mod/name)
 helper.write_text((rc.ROOT/'tools/cortado/light-loot-native-trial.lua').read_text())
 subprocess.run(['/opt/homebrew/bin/luac','-p',str(helper)],check=True)
 shutil.copytree(source,target);assert inventory(source)==original
 options=(data/'options.ini').read_text()
 for key,value in (('width','1280'),('height','800'),('fullScreen','false'),('borderless','false')):
  options,n=re.subn(r'(?m)^'+key+r'=.*$',key+'='+value,options);assert n==1
 (data/'options.ini').write_text(options);(data/'latestSave.ini').write_text(world+'\nSandbox\n')
 lists[str(target/'mods.txt')]=rc.sha(target/'mods.txt')
 write(work/'session.json',dict(world=world,source_save=str(source),source_inventory=original,lists=lists,
  preferences={p.name:rc.sha(p) for p in (work/'preferences').iterdir()},
  trial_inventory={name:inventory(mod/name) for name in ('common','42')},helper_sha256=rc.sha(helper)))
 print('Prepared canonical Run70 without launch')
else:
 assert not (work/'cleanup.json').exists(),'Never replay cleanup over later owner'
 record=json.loads((work/'session.json').read_text());assert record['world']==world
 console=data/'console.txt';started=console.stat().st_mtime>(work/'session.json').stat().st_mtime
 if started:
  text=console.read_text();assert world in text and 'GameThread exited.' in text,'Normal owned quit required'
 assert inventory(Path(record['source_save']))==record['source_inventory']
 for p,digest in record['lists'].items():assert rc.sha(p)==digest,'Mod list changed'
 for name,value in record['trial_inventory'].items():assert inventory(mod/name)==value,'Intervening payload edit'
 if started:shutil.copy2(console,work/'native-console.txt')
 shutil.copy2(helper,work/'helper-used.lua')
 for name in ('common','42'):
  assert not (mod/name).is_symlink();shutil.rmtree(mod/name);shutil.copytree(work/'payload-before'/name,mod/name)
  assert inventory(mod/name)==inventory(work/'payload-before'/name)
 for name,digest in record['preferences'].items():
  saved=work/'preferences'/name;assert rc.sha(saved)==digest;shutil.copy2(saved,data/name);assert rc.sha(data/name)==digest
 assert not helper.exists()
 write(work/'cleanup.json',dict(normal_quit=started,exact_payload_restored=True,exact_preferences_restored=True,
  source_save_unchanged=True,enabled_lists_unchanged=True,helper_removed=True,deck_access=False,blender_access=False))
 print('Run70 exact snapshot/preferences restored; helper removed')
