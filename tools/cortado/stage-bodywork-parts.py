"""Stage complete native bodywork parts from existing checked corner data.

Usage: python3 tools/cortado/stage-bodywork-parts.py FRESH_DIRECTORY
No installed asset/script/source changes; all six closed assemblies preserved.
"""
from pathlib import Path
from collections import Counter
import importlib.util,json,shutil,sys
import review_contract as rc
from part_fbx import extract
spec=importlib.util.spec_from_file_location('export_check',Path(__file__).with_name('check-review-export.py'))
checks=importlib.util.module_from_spec(spec);spec.loader.exec_module(checks)

out=Path(sys.argv[1]).resolve();assert not out.exists();out.mkdir(parents=True)
assembly=json.loads((rc.ROOT/'docs/evidence/cortado-roof-lights-v4-20261027/assembly-manifest.json').read_text())['owners']
def fixed_part(owner,equipped):
    if owner.startswith(('Reinforced front bumper','Bumper flange bolt')):return 'FrontAssembly'
    if owner.startswith('Split rear bumper'):return 'RearBumper'
    if owner.startswith('Service hatch lid'):return 'ServicePanels'
    if equipped and owner in assembly:
        group=assembly[owner]['assembly']
        if group.endswith('01 Snowplough assembly'):return 'FrontAssembly'
        if group.endswith('03 Folded body armour'):return 'BodyArmour'
        if group.endswith('02 Coarse guards and vents') and 'Coarse vent' not in owner:return 'BodyArmour'
    return 'Body'

reports=[]
for edition in rc.EDITIONS:
    equipped=not edition.endswith('Stock');prefix='Cortado_'+edition
    source=rc.ROOT/('.local/pewter-armour-delivery-20261027/stage' if edition=='Nightcap' else '.local/cortado-armour-family-20261027/stage' if equipped else '.local/cortado-six-20261026/export')/edition
    partition=json.loads((source/'partitions.json').read_text());owners=json.loads((source/'reference/face-owners.json').read_text())
    fullpath=source/'reference'/(prefix+'_CompleteBody.fbx');full,_=rc.assembly()['geometry'](fullpath)
    assert len(full)==len(owners)==len(partition['components'])
    previous=rc.reference()['editions'][edition]
    # Reject stale/tampered complete sources against CURRENT immutable native
    # contracts, rather than merely trusting a local manifest or Blender file.
    for name in (prefix,prefix+'_DriverDoor'):
        ids=partition['parts'][name];faces=[full[i] for i in ids]
        installed=rc.ROOT/'common/media/models_X/vehicles'/(name+'.fbx')
        current,_=rc.assembly()['geometry'](installed);rc.check_mesh(current,previous['models'][name])
        checks.corresponding(current,faces)
        assert rc.sha(source/'models'/(name+'.fbx'))==rc.sha(installed), 'Stale predecessor rig/body'
        named=[o['owner'] for o in previous['models'][name]['owners'] for _ in range(o['count'])]
        assert [owners[i] for i in ids]==named, 'Owner provenance changed'
    target=out/edition;(target/'models').mkdir(parents=True)
    groups={}
    for i,(owner,component) in enumerate(zip(owners,partition['components'])):
        part=component+'Door' if component!='Fixed' else fixed_part(owner,equipped)
        groups.setdefault(part,[]).append(i)
    assert set(groups)=={'Body','DriverDoor','PassengerDoor','RearDoor','FrontAssembly','RearBumper','ServicePanels'}|({'BodyArmour'} if equipped else set()), (edition,set(groups))
    assert Counter(i for ids in groups.values() for i in ids)==Counter(range(len(full))), 'Dropped/duplicate part face'
    records={}
    for part,ids in groups.items():
        name=prefix+('' if part=='Body' else '_'+part);path=target/'models'/(name+'.fbx')
        if part.endswith('Door'):
            assert ids==partition['parts'][name];shutil.copy2(source/'models'/path.name,path)
        else:path.write_bytes(extract(fullpath.read_bytes(),full,ids,name))
        derived,_=rc.assembly()['geometry'](path);expected=[full[i] for i in ids]
        if part.endswith('Door'):checks.corresponding(derived,expected)
        else:assert rc.assembly()['digest'](derived)==rc.assembly()['digest'](expected), 'Derived static part changed protected corners'
        split={tuple(c['p']+c['n']+sum(c['uv'],[])) for f in derived for c in f}
        assert len(split)<65000 and sum(len(f)-2 for f in derived)<100000
        ranges=[]
        for index,i in enumerate(ids):
            if not ranges or ranges[-1]['owner']!=owners[i]:ranges.append(dict(owner=owners[i],start=index,count=0))
            ranges[-1]['count']+=1
        records[name]=dict(file=path.name,sha256=rc.sha(path),digest=rc.assembly()['digest'](derived),
            polygons=len(derived),triangles=sum(len(f)-2 for f in derived),split_vertices=len(split),owners=ranges,source_faces=ids)
    record=dict(edition=edition,predecessor_files=previous['files'],models=records,
        original_closed_corners_preserved=True,native_game_verified=False)
    (target/'manifest.json').write_text(json.dumps(record,indent=2)+'\n');reports.append(dict(edition=edition,parts=len(records),faces=len(full)))
(out/'summary.json').write_text(json.dumps(reports,indent=2)+'\n')
print('STAGED',json.dumps(reports))
