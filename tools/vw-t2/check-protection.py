"""Independent checks of the saved side-only steel and source-fitted guards.

Background Blender REVIEW.blend --python THIS -- MANIFEST OUTPUT
No writes to the Blender file. Tests geometry, not game collision or mechanics.
"""
from pathlib import Path
import json
import sys

import bpy
from mathutils import Matrix,Vector

manifest,output=map(Path,sys.argv[sys.argv.index('--')+1:])
assert not output.exists()
data=json.loads(manifest.read_text())
source=next(o for o in bpy.context.scene.objects if o.get('source_creator')=='TheoClarke')
objects=list(bpy.context.scene.objects)
assert not any(o.name.startswith('Plow |') for o in objects)
plates=[o for o in objects if o.get('side_only')]
assert len(plates)==6
for plate in plates:
    pts=[plate.matrix_world@v.co for v in plate.data.vertices]
    side=1 if sum(p.x for p in pts)>0 else -1
    assert all(p.x*side>.70 and p.z<=1.274001 for p in pts)
    assert len(plate['source_uv_regions'])==2
errors=[]
for window in data['windows']:
    frame=bpy.data.objects[window['frame']]
    ids=list(frame['source_boundary_vertices']);sides=frame['ring_sides']
    assert len(frame.data.vertices)==len(ids)*sides
    def error():
        maximum=0
        for i,index in enumerate(ids):
            ring=[frame.matrix_world@frame.data.vertices[i*sides+j].co for j in range(sides)]
            center=sum(ring,Vector())/sides
            target=source.matrix_world@source.data.vertices[index].co+Vector(frame['source_offset'])
            maximum=max(maximum,(center-target).length)
        return maximum
    measured=error();assert measured<.000005,measured
    saved=frame.matrix_world.copy()
    frame.matrix_world=Matrix.Translation((0,0,.04))@saved
    assert error()>.039,'Misaligned-frame control must fail'
    frame.matrix_world=saved
    errors.append(dict(frame=frame.name,boundary_points=len(ids),max_centerline_error_m=measured))
    bars=[o for o in objects if o.name.startswith('Window '+str(window['uv_region'])+' | coarse horizontal bar')]
    assert len(bars)==3
for label in ['Front bumper guard','Rear engine guard']:
    assert len([o for o in objects if o.name.startswith(label+' | curved crossbar')])==3
    assert len([o for o in objects if o.name.startswith(label+' | upright')])==4
result=dict(scope='Saved Blender art geometry only; no native collision/physics/game tests',
            plow_removed=True,side_only_plate_sections=6,below_glass=True,
            source_fitted_frames=errors,misaligned_frame_controls_rejected=4,
            front_bar_guard=True,rear_bar_guard=True,no_front_rear_plating=True)
output.write_text(json.dumps(result,indent=2)+'\n')
print('T2_PROTECTION_CHECK_PASS',json.dumps(result))
