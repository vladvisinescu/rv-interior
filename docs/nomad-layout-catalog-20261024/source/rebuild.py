"""Development research generator. Writes only this catalogue directory."""
from pathlib import Path
import subprocess,sys,json
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parents[1];SOURCE=Path(__file__).parent
for label,folder in [('current','common'),('original','upstream/RV_Interior'),('addon','upstream/RV_Interior_Vanilla')]:
 files=sorted(ROOT.glob(folder+'/media/lua/server/*ServerDeal.lua'))
 result=subprocess.check_output(['/opt/homebrew/bin/lua',str(SOURCE/'registry.lua'),str(ROOT),*[str(p.relative_to(ROOT))for p in files]],text=True)
 rows=[json.loads(t)for t in result.splitlines()if t.startswith('{')]
 (OUT/f'registrations-{label}.json').write_text(json.dumps(rows,indent=2)+'\n')
for script in ['extract.py','tile_properties.py','build.py','fill_inline.py','verify.py']:
 subprocess.run([sys.executable,str(SOURCE/script)],check=True,stdout=None)
for name in ['_raw-temporary.json','inventory-raw.json','asset-properties-all-temporary.json']:(OUT/name).unlink()
print('Catalogue rebuilt; gameplay files, Git index, saves and deployments untouched.')
