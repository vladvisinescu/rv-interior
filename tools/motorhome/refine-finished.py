"""Derive a bounded shell/cab refinement from a pinned finished master.

Background Blender SOURCE.blend --python-exit-code 1 --python THIS -- FRESH_DIR
Retains editable geometry, all existing parts/transforms/materials and pivots.
Only named local edge profiles change; no subdivision or wheel/roof redesign.
"""
import hashlib
import json
from pathlib import Path
import re
import sys

import bpy

assert bpy.app.background, 'Preserve the live review'
HERE=Path(__file__).resolve().parent
NAMES=('01 Ivory Base','02 Forest Base','03 Ivory Armored','04 Forest Armored')
SOURCE=Path(bpy.data.filepath)
DIGEST=hashlib.sha256(SOURCE.read_bytes()).hexdigest()
PINNED={'ecad29cb37357541ad595c033749cb5d07f09c9a12a01f009141f66ccffa0459':'compact',
        'd36df76b5e063abe8db473bfe2dca7520760b88b8899ebd2c481bb94e27bd323':'large'}
assert DIGEST in PINNED, 'Use the frozen accepted finished source'
OUT=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert not OUT.exists(), 'Use a fresh revision directory'
OUT.mkdir(parents=True)

# Sharp manufactured plate edges get a small real return; profiles are local
# metres, not a body-scale bevel. Exclude large flat stripe/decal plates and all
# wheel/chassis/roof equipment so no protected bearing/clearance changes.
PLATES={'Body side shell':.002,'Front cab shell':.002,'Rear body cap':.002,
        'Living window depth gasket':.0015,'Rear door mounting gasket':.0015,
        'Rear door':.002,'Rear door inner card':.0015,
        'Cab glass end reveal':.0015,'Windshield lower reveal':.0015,
        'Windshield upper reveal':.0015}
CONTOURS={'Cab door seam':4,'Cab door inner card':4,'Cab door inner armrest':4,
          'Cab door inner pocket':4,'Seat cushion':6,'Seat back':6,
          'Seat headrest':6,'Dashboard':4,'Glovebox face':4,'Instrument binnacle':4}
records=[]
for name in NAMES:
    scene=bpy.data.scenes[name];bpy.context.window.scene=scene;scene.frame_set(1)
    assert scene.get('cab_finish_review')
    revised=[]
    for obj in sorted(bpy.data.collections[name].objects,key=lambda o:o.name):
        if obj.type!='MESH':continue
        stem=re.sub(r'\.\d+$','',obj.name)
        if stem not in PLATES and stem not in CONTOURS:continue
        assert obj.get('wheel_axle_y') is None
        if stem in PLATES:
            assert not any(m.type=='BEVEL' for m in obj.modifiers), obj.name
            bevel=obj.modifiers.new('Refinement manufactured return','BEVEL')
            bevel.width=PLATES[stem];bevel.segments=3;bevel.limit_method='ANGLE'
            bevel.angle_limit=.5235987756
            bevel.use_clamp_overlap=True
            kind='new bounded return';width=bevel.width
        else:
            bevels=[m for m in obj.modifiers if m.type=='BEVEL']
            assert len(bevels)==1,(obj.name,'Expected existing contour')
            bevel=bevels[0];width=bevel.width
            assert bevel.segments==2,(obj.name,'Source profile changed')
            bevel.segments=CONTOURS[stem]
            kind='same-width smoother contour'
        # Keep panel flats planar while shading the curved return continuously.
        for poly in obj.data.polygons:poly.use_smooth=True
        bevel.harden_normals=True
        normal=obj.modifiers.new('Refinement planar weighted normals','WEIGHTED_NORMAL')
        normal.keep_sharp=True;normal.weight=50
        obj['refinement_profile']='shell-cab-v1'
        revised.append(dict(owner=obj.name,kind=kind,width_m=width,segments=bevel.segments))
    assert len(revised)==32,(name,len(revised))
    scene['motorhome_refinement']='shell-cab-v1-20261026'
    records.append(dict(scene=name,changes=revised))
target=OUT/('Nomad_'+PINNED[DIGEST]+'_ShellCab_v1.blend')
bpy.ops.wm.save_as_mainfile(filepath=str(target))
(OUT/'refinement.json').write_text(json.dumps(dict(source=str(SOURCE),source_sha256=DIGEST,
    review=target.name,review_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
    scope='shell/window/door returns and cab contours only; wheels/roof/parts/pivots/palettes retained',
    variants=records),indent=2)+'\n')
print('REFINEMENT_SAVED',target)
