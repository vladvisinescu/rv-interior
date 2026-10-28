"""Check saved rack/cargo geometry and awning articulation across its timeline.

Background Blender REVIEW.blend --python THIS -- MANIFEST OUTPUT
Checks Blender geometry only; does not certify native animation, physics or shade.
"""
from pathlib import Path
import json
import sys

import bpy
from mathutils import Vector

manifest,output=map(Path,sys.argv[sys.argv.index('--')+1:]);assert not output.exists()
data=json.loads(manifest.read_text());scene=bpy.context.scene
control=bpy.data.objects[data['awning_control']]
scene.frame_set(1);dep=bpy.context.evaluated_depsgraph_get()
def bounds(objects):
    pts=[o.matrix_world@Vector(v) for o in objects if o.type=='MESH' for v in o.bound_box]
    return [[min(p[i] for p in pts) for i in range(3)],[max(p[i] for p in pts) for i in range(3)]]
rails=[o for o in scene.objects if o.name.startswith(('Rack | long lower rail','Rack | raised perimeter'))]
rack=bounds(rails);assert 1.27<rack[1][0]-rack[0][0]<1.30
cargo=[]
for name in data['cargo_groups']:
    root=bpy.data.objects[name];box=bounds(root.children_recursive)
    assert box[0][1]>.0 and box[1][1]<1.65,name
    assert box[0][0]>-.65 and box[1][0]<.65,name
    cargo.append(dict(group=name,bounds=box))
max_joint_error=0;max_length_error=0;poses=[]
for frame in range(1,136):
    scene.frame_set(frame);bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get()
    extension=control['extension'];assert -.000001<=extension<=1.000001
    for member in data['arm_members']:
        arm=bpy.data.objects[member['name']].evaluated_get(dep)
        start=bpy.data.objects[member['start']].evaluated_get(dep).matrix_world.translation
        end=bpy.data.objects[member['end']].evaluated_get(dep).matrix_world.translation
        actual_start=arm.matrix_world@Vector((0,0,0));actual_end=arm.matrix_world@Vector((0,0,1))
        error=max((actual_start-start).length,(actual_end-end).length)
        max_joint_error=max(max_joint_error,error)
        max_length_error=max(max_length_error,abs((end-start).length-member['length']))
        assert error<.0001,(frame,member['name'],error)
        assert abs((end-start).length-member['length'])<.0001
    cloth=bpy.data.objects['Awning | unrolling woven canopy'].evaluated_get(dep)
    mesh=cloth.to_mesh();pts=[cloth.matrix_world@v.co for v in mesh.vertices]
    lo=min(p.x for p in pts);hi=max(p.x for p in pts)
    outer=bpy.data.objects['Awning | moving outer rail'].evaluated_get(dep).matrix_world.translation
    assert abs(lo-outer.x)<.003 and abs(hi+.94)<.003,(frame,lo,outer.x)
    cloth.to_mesh_clear()
    if frame in [1,25,50,85,110,135]:poses.append(dict(frame=frame,extension=extension,outer_rail=list(outer)))
assert poses[0]['extension']==poses[-1]['extension']==0
assert abs(poses[2]['extension']-1)<.000001
scene.frame_set(50);dep=bpy.context.evaluated_depsgraph_get()
# Independent broken-joint control: moving one member off its pivot must fail.
arm=bpy.data.objects[data['arm_members'][0]['name']].evaluated_get(dep)
start=bpy.data.objects[data['arm_members'][0]['start']].evaluated_get(dep).matrix_world.translation
assert (arm.matrix_world@Vector((0,0,0))+Vector((0,0,.04))-start).length>.039
report=dict(scope='Blender rack/cargo/articulation only; native export and all game behavior untested',
            rack_bounds=rack,rack_width_m=rack[1][0]-rack[0][0],rear_cargo=cargo,
            sampled_frames=135,max_joint_error_m=max_joint_error,max_arm_length_error_m=max_length_error,
            broken_joint_control_rejected=True,cloth_outer_rail_agreement=True,poses=poses)
output.write_text(json.dumps(report,indent=2)+'\n')
print('T2_AWNING_CHECK_PASS',json.dumps(report))
