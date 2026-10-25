"""Reject deliberate defects in memory; run only in background Blender.

Blender --background FINISHED.blend --python-exit-code 1 --python
tools/motorhome/verify-finished-regressions.py. No test edits are saved.
"""
import runpy
from pathlib import Path
import sys

import bpy

assert bpy.app.background, 'Run negative cases in background Blender to preserve live user edits'
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from model_geometry import ModelBuilder

review=bpy.data.filepath
for scenario,expected in [('aperture','Body blocks aperture'),
                          ('hinge','Door hinge does not reach open pose'),
                          ('cargo','Roof cargo overlap')]:
    bpy.ops.wm.open_mainfile(filepath=review)
    name='01 Ivory Base' if scenario!='cargo' else '04 Forest Armored'
    col=bpy.data.collections[name];scene=bpy.data.scenes[name]
    bpy.context.window.scene=scene;scene.frame_set(1)
    factor=1.18 if scene.get('large_review') else 1
    if scenario=='aperture':
        root=next(o for o in col.objects if o.type=='EMPTY' and o.parent is None)
        paint=next(o for o in col.objects if o.name.startswith('Body side shell')).data.materials[0]
        ModelBuilder(col,root,factor).box('Regression windshield blocker',(0,2.65,2.0),
            (1.8,.03,.7),paint,role='body_shell')
    elif scenario=='hinge':
        pivot=next(o for o in col.objects if o.type=='EMPTY' and o.get('door_group')=='right_cab')
        pivot.animation_data_clear();pivot.rotation_euler.z=0
    else:
        # Keep the paint pair identical so cargo clearance is the rejecting check.
        for cargo_name in ('03 Ivory Armored','04 Forest Armored'):
            for obj in bpy.data.collections[cargo_name].objects:
                if obj.type=='MESH' and obj.name.startswith(('Roof spare','Spare ')):
                    for v in obj.data.vertices:v.co.x-=.235;v.co.y-=.14*factor
    try:
        runpy.run_path(str(HERE/'verify-finished-model.py'),run_name='__main__')
    except AssertionError as exc:
        assert expected in str(exc),(scenario,str(exc))
        print('FINISHED_NEGATIVE_REGRESSION_PASS',scenario)
    else:
        raise AssertionError('Invalid model was accepted: '+scenario)
