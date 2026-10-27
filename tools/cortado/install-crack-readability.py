"""Promote only the native-tested crack function, after exact Run56 cleanup.

Usage: python3 THIS [--check]
No runtime, Blender, preview, Deck or enabled-list access.
"""
import argparse,json,re,shutil
import review_contract as rc

p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');args=p.parse_args()
base=rc.ROOT/'.local/cortado-bodywork-20261027';stage=base/'shaders-v8';work=base/'runtime-readability'
proof=json.loads((work/'acceptance.json').read_text());cleanup=json.loads((work/'cleanup.json').read_text())
assert proof['world']=='RVInteriorRepair_CortadoReadability_20261027_Run56'
assert proof['unique_native_pane_state_cases']==36 and cleanup['normal_quit'] and cleanup['helper_removed']
assert rc.sha(work/'native-console.txt')==proof['native_console_sha256']
assert len(proof['visual_review'])==6
for view in proof['visual_review']:assert view['observed'] and rc.sha(work/view['image'])==view['sha256']
files=json.loads((stage/'manifest.json').read_text())['files'];assert files==proof['shaders'] and len(files)==18
raster=json.loads((stage/'raster/checks.json').read_text())
assert raster['candidate_manifest_sha256']==rc.sha(stage/'manifest.json') and len(raster['checks'])==10
assert raster['previous_manifest_sha256']==rc.sha(base/'shaders-v7/manifest.json')
previous=json.loads((base/'shaders-v7/manifest.json').read_text())['files']
assert all(c['coverage_gain']>2 and c['translation_range']<.30 for c in raster['checks'])
gpu=(stage/'offscreen-results.txt').read_text()
assert gpu.count('removal-isolation cases')==9
for marker in ('vehicle-long roof-stripe projection','omitted native handedness recovery','incorrect native matrix upload'):
    assert 'PASS negative: '+marker+' rejected' in gpu
pattern=r'float cortadoCracks\(.*?(?=\nfloat cortadoHash)'
copies={};changes={}
for name,digest in files.items():
    source=stage/name;target=rc.ROOT/'common/media/shaders'/name
    assert rc.sha(source)==digest
    old,new=target.read_text(),source.read_text()
    if name.endswith('.vert'):
        assert old==new,'Vertex/coordinate changes are outside this promotion';continue
    assert re.sub(pattern,'CRACK_FUNCTION',old,flags=re.S)==re.sub(pattern,'CRACK_FUNCTION',new,flags=re.S)
    assert len(re.findall(pattern,new,re.S))==1 and old!=new
    relative=str(target.relative_to(rc.ROOT))
    assert rc.sha(target)==previous[name],'Intervening shader change'
    copies[target]=source;changes[relative]=dict(before=rc.sha(target),candidate=digest)
assert len(copies)==9
manifests=[]
for edition in rc.EDITIONS:
    path=rc.ROOT/'tools/cortado'/('native-assets.json' if edition=='Nightcap' else 'assets-'+edition.lower()+'.json')
    data=json.loads(path.read_text())
    for row in data['files']:
        target=rc.ROOT/row['path'];assert rc.sha(target)==row['sha256'],'Intervening manifested change'
        if target in copies:row['sha256']=rc.sha(copies[target])
    data['glass_damage_revision']='readable-antialiased-cracks-20261027'
    manifests.append((path,data))
if not args.check:
    for target,source in copies.items():shutil.copy2(source,target)
    for path,data in manifests:path.write_text(json.dumps(data,indent=2)+'\n')
    (work/'promotion.json').write_text(json.dumps(dict(changes=changes,manifests=[str(p.relative_to(rc.ROOT)) for p,d in manifests]),indent=2)+'\n')
print(('Checked' if args.check else 'Installed'),'nine fragment crack functions; six manifests; geometry/physics/scripts/textures preserved')
