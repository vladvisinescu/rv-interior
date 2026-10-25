"""Check rear fittings and spare-wheel mounting in a saved Blender 3D review.

Run Blender --background REVIEW.blend --python-exit-code 1 --python
tools/motorhome/verify-rear-review.py. Writes rear-fittings.json beside REVIEW.
This checks authored geometry only; no game behavior is exercised.
"""
import hashlib
import json
import math
from pathlib import Path
import re
import sys

import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from model_geometry import model_points


def stem(obj):
    return re.sub(r'\.\d+$', '', obj.name)


def bounds(obj):
    verts = model_points(obj)
    return [(min(p[i] for p in verts),max(p[i] for p in verts)) for i in range(3)]


def gap(a,b,axes=(0,1,2)):
    return math.sqrt(sum(max(0,a[i][0]-b[i][1],b[i][0]-a[i][1])**2 for i in axes))


report={'scope':'authored 3D geometry only',
        'review_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
        'variants':[]}
for name in ('01 Ivory Base','02 Forest Base','03 Ivory Armored','04 Forest Armored'):
    scene=bpy.data.scenes[name]
    assert scene.get('rear_fittings_review'), 'Use the rear fittings review'
    objects=[o for o in bpy.data.collections[name].objects if o.type=='MESH']
    def parts(label):
        return [bounds(o) for o in objects if stem(o)==label]
    def one(label):
        found=parts(label)
        assert len(found)==1,(name,label,'Expected one part')
        return found[0]
    ladder=[bounds(o) for o in objects if o.name.startswith(
        ('Rear ladder','Ladder rung','Ladder roof'))]
    windows=[bounds(o) for o in objects if o.name.startswith(('Rear window','Rear shutter'))]
    lamps=parts('Rear light')+parts('Rear lamp housing')
    assert len(lamps)==6 and len(ladder)==26
    window_gap=min(gap(a,b,(0,2)) for a in ladder for b in windows)
    lamp_gap=min(gap(a,b,(0,2)) for a in ladder for b in lamps)
    door=one('Rear door')
    assert window_gap>=.02, (name,'Ladder obscures a window',window_gap)
    assert lamp_gap>=.05, (name,'Ladder obscures a lamp',lamp_gap)
    assert min(gap(a,door,(0,2)) for a in ladder)>=.05, 'Ladder crosses door'
    uprights=parts('Rear ladder upright')
    rungs=parts('Ladder rung')
    plates=parts('Rear ladder mount plate')
    standoffs=parts('Rear ladder standoff')
    assert len(uprights)==2 and len(rungs)==8 and len(plates)==len(standoffs)==4
    assert all(sum(gap(r,u)<.001 for u in uprights)==2 for r in rungs), 'Floating ladder rung'
    cap=one('Rear body cap')
    for bracket in standoffs:
        assert min(gap(bracket,p) for p in plates)<.001 and min(gap(bracket,u) for u in uprights)<.001, 'Disconnected ladder bracket'
    rear_body=[cap]+[b for b in parts('Front/rear lower body') if b[1][1]<0]
    assert all(min(gap(p,b) for b in rear_body)<.001 for p in plates), 'Ladder mounting plate floats off body'
    roof=one('Dead flat roof')
    feet=parts('Ladder roof foot plate')
    assert len(feet)==2 and all(gap(f,roof)<.001 for f in feet), 'Roof return foot does not meet roof'
    panes=parts('Rear window shutter' if 'Armored' in name else 'Rear window')
    gaskets=parts('Rear window mounting gasket')
    assert len(panes)==len(gaskets)==3
    for pane in panes:
        owner=door if abs(sum(pane[0])/2)<.1 else cap
        assert pane[1][0]<owner[1][0]-.01, 'Rear glass/shutter hidden behind body'
        gasket=min(gaskets,key=lambda b:gap(pane,b))
        assert gap(pane,gasket)<.001 and gap(gasket,owner)<.001, 'Disconnected window mounting'
    assert gap(one('Rear door belt stripe'),door)<.001, 'Door stripe floats above panel'
    round_error=None
    if 'Armored' in name:
        tire=one('Roof spare tire')
        round_error=abs((tire[0][1]-tire[0][0])-(tire[1][1]-tire[1][0]))
        assert round_error<1e-5, 'Spare wheel was stretched with the body'
        hub=one('Spare wheel hub')
        plate=one('Spare retaining plate')
        washer=one('Spare retaining washer')
        nut=one('Spare hold-down nut')
        stud=one('Spare hold-down stud')
        cradle=one('Spare cradle')
        assert not parts('Spare strap'), 'Loose spare strap remains'
        for lower,upper in ((cradle,tire),(tire,hub),(hub,plate),(plate,washer),(washer,nut)):
            assert gap(lower,upper)<1e-5, 'Disconnected spare-wheel mounting'
        assert gap(stud,cradle)<1e-5 and gap(stud,nut)<1e-5, 'Spare hold-down is not anchored'
    report['variants'].append({'scene':name,'ladder_window_projection_gap_m':window_gap,
        'ladder_lamp_projection_gap_m':lamp_gap,'spare_roundness_error_m':round_error})

(Path(bpy.data.filepath).parent/'rear-fittings.json').write_text(json.dumps(report,indent=2)+'\n')
print('REAR_FITTINGS_PASS',json.dumps(report))
