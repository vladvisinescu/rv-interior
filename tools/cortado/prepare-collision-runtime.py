"""Own a fresh Mac-only static-collider research trial; exact cleanup required.

Usage: python3 THIS prepare|cleanup
No Deck, Blender, enabled-list or production-save access. Not a gameplay installer.
"""
from pathlib import Path
import json,re,shutil,subprocess,sys
import review_contract as rc

base=rc.ROOT/'.local/cortado-collision-20261028';work=base/'runtime-run65'
data=Path('/Users/visinescu/Applications/PZ Testing/Sessions/RVInteriorRepairTour_20261021/UserData')
mod=data/'mods/RVInteriorRepair';world='RVInteriorRepair_CortadoCollision_20261028_Run65'
helper=mod/'common/media/lua/client/CortadoCollisionTrial.lua'
def inventory(path):return {str(p.relative_to(path)):rc.sha(p) for p in path.rglob('*') if p.is_file()}
def write(path,value):path.write_text(json.dumps(value,indent=2)+'\n')
rows=subprocess.check_output(['ps','ax','-o','command='],text=True).splitlines()
assert not any('PZ RV Tour.app/Contents/MacOS/' in row for row in rows),'Tour is in use'
mode=sys.argv[1];assert mode in ('prepare','cleanup')
if mode=='prepare':
 assert not work.exists() and not helper.exists(),'A fresh attempt is required'
 assert not list((mod/'common/media/lua/client').glob('*Trial.lua')),'Another trial helper remains'
 source=data/'Saves/Sandbox/RVInteriorRepair_CortadoDetails_20261026_Run41'
 target=source.parent/world;assert source.is_dir() and not target.exists()
 work.mkdir();(work/'preferences').mkdir()
 for name in ('options.ini','latestSave.ini'):shutil.copy2(data/name,work/'preferences'/name)
 original=inventory(source);lists={str(p):rc.sha(p) for p in (data/'mods/default.txt',source/'mods.txt')}
 for name in ('common','42'):
  assert not (mod/name).is_symlink();shutil.copytree(mod/name,work/'payload-before'/name)
  shutil.rmtree(mod/name);shutil.copytree(rc.ROOT/name,mod/name)
 candidate=json.loads((base/'candidate/manifest.json').read_text())
 for name,digest in candidate.items():
  p=base/'candidate'/name;assert rc.sha(p)==digest
  shutil.copy2(p,mod/'common/media/scripts/vehicles'/name)
 text=(rc.ROOT/'tools/cortado/review-native-smoke.lua').read_text()
 text=text.replace('RVInteriorRepair_CortadoAudit_20261026_Run36',world).replace('cortadoReviewFixture','cortadoCollisionFixture')
 helper.write_text(text+'\n'+(rc.ROOT/'tools/cortado/collision-native-trial.lua').read_text())
 subprocess.run(['/opt/homebrew/bin/luac','-p',str(helper)],check=True)
 shutil.copytree(source,target);assert inventory(source)==original
 options=(data/'options.ini').read_text()
 for key,value in (('width','1280'),('height','800'),('fullScreen','false'),('borderless','false')):
  options,n=re.subn(r'(?m)^'+key+r'=.*$',key+'='+value,options);assert n==1
 (data/'options.ini').write_text(options);(data/'latestSave.ini').write_text(world+'\nSandbox\n')
 lists[str(target/'mods.txt')]=rc.sha(target/'mods.txt')
 write(work/'session.json',dict(world=world,source_save=str(source),source_inventory=original,lists=lists,
  preferences={p.name:rc.sha(p) for p in (work/'preferences').iterdir()},
  candidate_inventory={name:inventory(mod/name) for name in ('common','42')},helper_sha256=rc.sha(helper),candidate_scripts=candidate))
 print('Prepared',world,'without launch; fresh backup retained')
else:
 assert not (work/'cleanup.json').exists(),'Never replay cleanup over a later owner'
 record=json.loads((work/'session.json').read_text());assert record['world']==world
 console=data/'console.txt';started=console.stat().st_mtime>(work/'session.json').stat().st_mtime
 if started:
  text=console.read_text();assert world in text and 'GameThread exited.' in text,'Normal owned quit required'
 assert inventory(Path(record['source_save']))==record['source_inventory']
 for p,digest in record['lists'].items():assert rc.sha(p)==digest,'Mod list changed'
 for name,value in record['candidate_inventory'].items():assert inventory(mod/name)==value,'Intervening payload edit'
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
 print('Run65 cleaned; exact fresh payload/preferences restored, helper removed')
