from pathlib import Path
import re, json
from collections import defaultdict
# Run from the repository root. Read only script declarations, never copy vehicle assets.
home=Path.home()
pz=home/'Applications/PZ Testing'
decl=defaultdict(set)
groups=json.loads(Path('standalone/vehicles.json').read_text())
scripts={s for v in groups for s in v['scripts']}
for path,src in [(pz/'Game/PZ Testing.app/Contents/Java/media/scripts','Game'),(pz/'UserData/mods','Testing'),(home/'Library/Application Support/Steam/steamapps/workshop/content/108600','Workshop')]:
 for p in (path.rglob('*.txt') if src=='Game' else path.glob('**/media/scripts/**/*.txt')):
  if p.is_symlink() or p.stat().st_size>5000000:continue
  t=p.read_text(errors='replace')
  if not re.search(r'(?im)^\s*vehicle\s+',t):continue
  t=re.sub(r'/\*.*?\*/|//[^\n]*','',t,flags=re.S)
  mod=None
  for a,b in re.findall(r'(?im)^\s*(module|vehicle)\s+([\w.\-]+)\s*\{',t):
   if a.lower()=='module': mod=b
   elif mod and mod+'.'+b in scripts:
    source=src
    if src!='Game':
     parts=p.relative_to(path).parts
     location=parts[parts.index('media')-1]
     # A common or versioned folder is packaging evidence, not proof it loads on 42.23.
     versioned=location=='common' or re.fullmatch(r'42(?:[.]\d+)*',location)
     source+='/'+parts[0]+('/unversioned' if not versioned else '')
    decl[mod+'.'+b].add(source)
print(len(decl),'of',len(scripts),'registered IDs found in local script declarations')
import sys
if len(sys.argv)>1:
 Path(sys.argv[1]).write_text(json.dumps({s:sorted(decl[s]) for s in sorted(scripts)},indent=2)+'\n')
