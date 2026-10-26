"""Bounded Blender fit checks for the revised armour; restores all door poses."""
import bpy,json,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=bpy.context.scene;root=s.objects['Nightcap preview | 65 Cortado Nightcap']
pivots={side:s.objects['Door concept | '+side+' pivot'] for side in ('Driver','Passenger','Rear')}
moving={o for p in pivots.values() for o in p.children_recursive}
def visible(o):return o.type in {'MESH','CURVE','FONT'} and not o.hide_get() and not o.hide_render
def new(o):return o.name.startswith(('Armour v1 | ','Roof lamps v4 | ','Ladder top fix | '))
fixed=[o for o in root.children_recursive if o not in moving and visible(o)]
dg=bpy.context.evaluated_depsgraph_get()
def aggregate(objects):
    vertices=[];faces=[];owners=[]
    for o in objects:
        e=o.evaluated_get(dg);me=e.to_mesh()
        if me:
            offset=len(vertices);vertices += [e.matrix_world@v.co for v in me.vertices]
            faces += [tuple(offset+i for i in f.vertices) for f in me.polygons]
            owners += [o.name]*len(me.polygons);e.to_mesh_clear()
    return (BVHTree.FromPolygons(vertices,faces),owners) if faces else (None,[])
all_fixed=aggregate(fixed);new_fixed=aggregate([o for o in fixed if new(o)])
angles=tuple(sorted(set(range(71))|{.25,.5,.75,1.5,2.5}))
poses={side:p.rotation_euler.copy() for side,p in pivots.items()}
results={}
try:
    for side,pivot in pivots.items():
        hits={};samples=0
        leaves=[o for o in pivot.children_recursive if visible(o)]
        for angle in angles:
            pivot.rotation_euler.z=poses[side].z+math.radians(angle*(1 if side=='Passenger' else -1))
            bpy.context.view_layer.update();dg.update();samples+=1
            for candidates,target in [(leaves,new_fixed),([o for o in leaves if new(o)],all_fixed)]:
                mt,mo=aggregate(candidates);ft,fo=target
                if mt is None or ft is None:continue
                for a,b in mt.overlap(ft):
                    pair=mo[a]+' <> '+fo[b]
                    item=hits.setdefault(pair,{'first_angle':angle,'last_angle':angle,'triangle_pairs':0})
                    item['last_angle']=angle;item['triangle_pairs']+=1
        results[side]={'sampled_poses':samples,'moving_objects':len(leaves),'contacts':hits}
finally:
    for side,pivot in pivots.items():pivot.rotation_euler=poses[side]
    bpy.context.view_layer.update()
assert not any(row['contacts'] for row in results.values()),results
# Verify actual roof contact points for the two retained support pads.
roof=s.objects['Nightcap preview | Crowned roof and rounded shoulders']
rt=aggregate([roof])[0];gaps=[]
pads=[o for o in root.children_recursive if o.name.startswith('Roof lamps v4 | Roof bearing pad')]
for o in pads:
    for v in list(o.data.vertices)[:4]:
        p=o.matrix_world@v.co;hit=rt.ray_cast(p+Vector((0,0,.1)),Vector((0,0,-1)),.5)[0]
        assert hit is not None;gap=p.z-hit.z;gaps.append(gap)
        assert 0<=gap<.0011,gap
# Recreate the observed low-panel fault in memory; the overlap check must catch it.
control=s.objects['Armour v1 | Folded Driver armor panel 1']
saved=[vert.co.copy() for vert in control.data.vertices]
top=max(v.z for v in saved)
try:
    for vert in control.data.vertices:vert.co.z=.385+(vert.co.z-.49)*(top-.385)/(top-.49)
    pivots['Driver'].rotation_euler.z=poses['Driver'].z-math.radians(70)
    bpy.context.view_layer.update();dg.update()
    mt=aggregate([control])[0];ft=aggregate([s.objects['Nightcap preview | Reinforced front bumper']])[0]
    rejected_pairs=len(mt.overlap(ft));assert rejected_pairs>0,'Original toe collision was missed'
finally:
    for vert,co in zip(control.data.vertices,saved):vert.co=co
    pivots['Driver'].rotation_euler=poses['Driver'];bpy.context.view_layer.update()
report={'scope':'Blender new-armour interactions only; 76 sampled poses per door; not native actor/physics acceptance',
 'door_sweeps':results,'roof_pad_samples':len(gaps),'roof_pad_max_gap_m':max(gaps),
 'poses_restored':True,'original_toe_collision_negative_control_pairs':rejected_pairs,'fixed_objects':len(fixed),'fixed_new_objects':len([o for o in fixed if new(o)])}
print('ARMOUR_FIT '+json.dumps(report,sort_keys=True))
