"""Bind observed native frames to a strictly shader-only Nomad revalidation.

Usage: THIS FINAL_STAGE BASE_STAGE RUN_DIRECTORY OBSERVATIONS_JSON OUTPUT
Observations are explicit visual review, not inferred from successful Lua logs.
"""
from pathlib import Path
import hashlib,json,sys
final,base,run,observations,out=map(lambda p:Path(p).resolve(),sys.argv[1:])
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
fm=json.loads((final/'manifest.json').read_text());bm=json.loads((base/'manifest.json').read_text())
assert not fm.get('diagnostic_base_manifest_sha256')
assert fm['files'].keys()==bm['files'].keys()
changed={p for p,h in fm['files'].items() if bm['files'][p]!=h}
allowed={'common/media/shaders/'+n+'.frag' for n in ('NW_MotorhomeBody','NW_MotorhomeLargeBody','NW_MotorhomeDriverDoor','NW_MotorhomePassengerDoor','NW_MotorhomeRearDoor')}
assert changed==allowed,'Room/mesh/script/vertex changes require their own native revalidation'
for p,h in fm['files'].items():assert sha(final/p)==h
assert fm['shader_revision']['baseline_manifest_sha256']==sha(base/'manifest.json')
shader=Path(fm['shader_revision']['path'])
assert sha(shader/'manifest.json')==fm['shader_revision']['manifest_sha256']
gpu=shader/'offscreen-results.txt';checks=gpu.read_text()
assert checks.count('PASS motorhome:')==5 and checks.count('PASS negative control')==5
assert checks.count('cab material=')==4
session=run/'session.json';helper=run/'helper-used.lua';console=run/'console.txt';cleanup=run/'cleanup.json'
s=json.loads(session.read_text());c=json.loads(cleanup.read_text());text=console.read_text()
assert all(c[k] for k in ('normal_quit','exact_preferences','helper_removed','enabled_lists_unchanged','source_save_unchanged'))
assert s['world'] in text and 'GameThread exited.' in text and sha(helper)==s['helper_sha256']
assert next(r for r in s['stages'] if Path(r['path'])==final)['manifest_sha256']==sha(final/'manifest.json')
rows=[line.split('NWBODY\t',1)[1].split('\t') for line in text.splitlines() if 'NWBODY\t' in line]
assert not any(r[0]=='FAIL' for r in rows)
assert len([r for r in rows if r[0]=='INTEGRATED_READY'])==1
review=json.loads(observations.read_text());assert {r['fixture'] for r in review}==set(range(1,9)) and len(review)==8
evidence={str(p):sha(p) for p in (session,helper,console,cleanup,observations,gpu)}
for r in review:
    i=r['fixture'];family='Compact' if i<=4 else 'Motorhome';suffix=['Ivory','Forest','IvoryArmored','ForestArmored'][(i-1)%4]
    assert ['INTEGRATED_LOADED',str(i),'Base.NWNomad'+family+suffix,'37'] in rows
    assert ['VIEW',str(i),'Base.NWNomad'+family+suffix] in rows
    assert r['cab_cracks_readable'] and r['approved_body_identity_preserved']
    assert r['native_windshield_condition'] in (12,45)
    assert ('CABC\t'+str(i)+'\t'+str(r['native_windshield_condition'])) in text
    if i in (3,4,7,8):assert r['three_horizontal_bars_visible']
    frame=Path(r['image']);assert frame.is_file() and frame.read_bytes()[:8]==b'\x89PNG\r\n\x1a\n'
    evidence[str(frame)]=sha(frame)
assert len({r['image'] for r in review})==8
out.write_text(json.dumps(dict(world=s['world'],source_stages=s['stages'],baseline_manifest_sha256=sha(base/'manifest.json'),
    changed_files=sorted(changed),observations=review,evidence=evidence,
    scope='Fresh Mac SP visual revalidation of five fragment-only changes; Run61 room/door/glass mechanics evidence remains scoped to its original bytes'),indent=2)+'\n')
print('PASS eight explicitly observed native frames; only five fragments differ from Run61; exact cleanup and GPU regressions pass')
