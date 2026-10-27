"""Freeze separately removable parts without replacing approved design records.

Usage: python3 tools/cortado/capture-bodywork-reference.py PART_STAGE
Reads the pinned predecessor, complete source and bundled-import evidence.
Never installs or overwrites an existing reference. Gameplay evidence is separate.
"""
from collections import Counter
from pathlib import Path
import copy,importlib.util,json,sys
import review_contract as rc

stage=Path(sys.argv[1]).resolve()
target=rc.BODYWORK_REFERENCE
assert not target.exists(), 'Never overwrite a frozen preservation reference'
native=(stage/'native-verification.log').read_text()
assert 'PASS negative: incorrect native hinge rejected' in native
spec=importlib.util.spec_from_file_location('export_check',Path(__file__).with_name('check-review-export.py'))
checks=importlib.util.module_from_spec(spec);spec.loader.exec_module(checks)
old=rc.reference(bodywork=False);entries={}
for edition in rc.EDITIONS:
    previous=old['editions'][edition];prefix='Cortado_'+edition
    source=rc.ROOT/('.local/pewter-armour-delivery-20261027/stage' if edition=='Nightcap' else '.local/cortado-armour-family-20261027/stage' if not edition.endswith('Stock') else '.local/cortado-six-20261026/export')/edition
    fullpath=source/'reference'/(prefix+'_CompleteBody.fbx')
    full,_=rc.assembly()['geometry'](fullpath)
    names=json.loads((source/'reference/face-owners.json').read_text())
    partition=json.loads((source/'partitions.json').read_text())
    # Prove the complete source is the frozen approved assembly first.
    for name in (prefix,prefix+'_DriverDoor'):
        faces,_=rc.assembly()['geometry'](source/'models'/(name+'.fbx'))
        rc.check_mesh(faces,previous['models'][name])
        checks.corresponding(faces,[full[i] for i in partition['parts'][name]])
        assert rc.sha(source/'models'/(name+'.fbx'))==previous['files']['models/'+name+'.fbx']
    m=json.loads((stage/edition/'manifest.json').read_text())
    assert m['predecessor_files']==previous['files']
    assert Counter(i for r in m['models'].values() for i in r['source_faces'])==Counter(range(len(full)))
    models={};files={p:d for p,d in previous['files'].items() if p.startswith('textures/')}
    for name,r in m['models'].items():
        path=stage/edition/'models'/r['file'];assert rc.sha(path)==r['sha256']
        assert path.name in native, 'Mesh lacks bundled-import evidence'
        faces,_=rc.assembly()['geometry'](path)
        checks.corresponding(faces,[full[i] for i in r['source_faces']])
        owners=copy.deepcopy(r['owners'])
        assert [o['owner'] for o in owners for _ in range(o['count'])]==[names[i] for i in r['source_faces']]
        for owner in owners:owner['digest']=rc.assembly()['digest'](faces[owner['start']:owner['start']+owner['count']])
        models[name]={k:r[k] for k in ('digest','polygons','triangles','split_vertices')}
        models[name]['owners']=owners
        rc.check_mesh(faces,models[name])
        files['models/'+path.name]=rc.sha(path)
    entries[edition]=dict(source_sha256=previous['source_sha256'],predecessor_files=previous['files'],
        models=models,files=files,complete_source_sha256=rc.sha(fullpath),
        source_faces_sha256=rc.sha(stage/edition/'manifest.json'),closed_source_polygons=len(full))
result=dict(revision='removable-bodywork-v1-20261027',
    predecessors=dict(six=rc.REFERENCE_SHA,grey=rc.ARMOUR_REFERENCE_SHA,
        **{e:d for e,(_,d) in rc.COLOUR_ARMOUR_REFERENCES.items()}),
    native_game_acceptance='Separate Run47 evidence; this record protects actual exported corners and approved closed design',
    editions=entries)
with target.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
print(target,rc.sha(target))
