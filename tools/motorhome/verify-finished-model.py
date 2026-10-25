"""Independent topology, aperture, cab, cargo and door-pose checks in Blender."""
import hashlib
import json
import math
from pathlib import Path
import re
import sys
from collections import Counter

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from model_geometry import model_points


def stem(o):return re.sub(r'\.\d+$','',o.name)
def bounds(objects):
    verts=[p for o in objects for p in model_points(o)]
    return [(min(p[i] for p in verts),max(p[i] for p in verts)) for i in range(3)]
def gap(a,b):return math.sqrt(sum(max(0,a[i][0]-b[i][1],b[i][0]-a[i][1])**2 for i in range(3)))
def ray_hits(objects,origin,direction,length):
    for obj in objects:
        tree=BVHTree.FromPolygons(model_points(obj),[tuple(p.vertices) for p in obj.data.polygons])
        hit=tree.ray_cast(Vector(origin),Vector(direction),length)
        if hit[0] is not None:return obj.name
    return None


path=Path(bpy.data.filepath)
report={'scope':'3D model only; Blender door poses, no game integration',
        'blend_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'variants':[]}
styles={}
for name in ('01 Ivory Base','02 Forest Base','03 Ivory Armored','04 Forest Armored'):
    scene=bpy.data.scenes[name];bpy.context.window.scene=scene;scene.frame_set(1)
    assert scene.get('cab_finish_review')
    factor=1.18 if scene.get('large_review') else 1
    objects=[o for o in bpy.data.collections[name].objects if o.type=='MESH']
    body=[o for o in objects if o.get('model_role') in ('body_shell','body_stripe')]
    assert len(body)>=10 and not any(stem(o)=='Flat upper body' for o in objects)
    for obj in objects:
        if obj.get('model_role') in ('body_shell','door_skin','spare_tire','spare_rim'):
            bm=bmesh.new();bm.from_mesh(obj.data)
            assert all(e.is_manifold for e in bm.edges),(name,obj.name,'Nonmanifold plate')
            assert bm.calc_volume(signed=True)>0,(name,obj.name,'Inward shell normals')
            bm.free()
    probes=[((2,.75*factor,1.4),(-1,0,0),4,'side door'),
            ((2,-.3*factor,1.98),(-1,0,0),4,'living window'),
            ((0,4*factor,2.0),(0,-1,0),1.6*factor,'windshield'),
            ((0,-4*factor,1.4),(0,1,0),2*factor,'rear door')]
    for origin,direction,length,label in probes:
        hit=ray_hits(body,origin,direction,length)
        assert hit is None,(name,label,'Body blocks aperture',hit)
    rear_window_paint=body+[o for o in objects if o.get('door_group')=='rear'
                            and o.get('model_role') in ('door_skin','door_inner')]
    hit=ray_hits(rear_window_paint,(0,-4*factor,1.98),(0,1,0),2*factor)
    assert hit is None,(name,'Rear door window is painted shut',hit)
    assert len([o for o in objects if stem(o)=='Seat cushion'])==2
    assert len([o for o in objects if stem(o)=='Steering wheel rim'])==1
    assert len([o for o in objects if stem(o)=='Dashboard'])==1
    assert len([o for o in objects if stem(o)=='Gauge face'])==3
    windshield=next(o for o in objects if stem(o)=='Single continuous wraparound windshield')
    bs=next(n for n in windshield.data.materials[0].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    assert bs.inputs['Transmission Weight'].default_value>.95
    pivots=[o for o in bpy.data.collections[name].objects if o.type=='EMPTY' and o.get('door_group')]
    assert {o['door_group'] for o in pivots}=={'left_cab','right_cab','rear'}
    assert all(abs(p.rotation_euler.z)<1e-6 for p in pivots)
    closed={g:bounds([o for o in objects if o.get('door_group')==g and o.get('model_role')=='door_skin'])
            for g in ('left_cab','right_cab','rear')}
    scene.frame_set(40)
    assert all(abs(p.rotation_euler.z-math.radians(p['open_angle_deg']))<1e-6 for p in pivots), 'Door hinge does not reach open pose'
    for group in closed:
        posed=bounds([o for o in objects if o.get('door_group')==group and o.get('model_role')=='door_skin'])
        if group=='rear':assert posed[1][0]<closed[group][1][0]-.5,'Rear door did not open outward'
        elif group=='right_cab':assert posed[0][1]>closed[group][0][1]+.4,'Right door did not open outward'
        else:assert posed[0][0]<closed[group][0][0]-.4,'Left door did not open outward'
    all_solid=[o for o in objects if o.get('model_role') not in ('glazing','interior_curtain')]
    for origin,direction,length,label in (probes[0],probes[3]):
        # Only test from just outside the entrance to the interior centerline.
        test_origin=(1.3,.75*factor,1.4) if label=='side door' else (0,-3.2*factor,1.4)
        test_length=1.3 if label=='side door' else 1.2*factor
        hit=ray_hits(all_solid,test_origin,direction,test_length)
        assert hit is None,(name,label,'Open doorway remains blocked',hit)
    scene.frame_set(1)
    geometry=Counter((stem(o),tuple(tuple(round(v,6) for v in p) for p in model_points(o)),
                      tuple(tuple(p.vertices) for p in o.data.polygons)) for o in objects)
    style='Armored' if 'Armored' in name else 'Base'
    if style in styles:assert geometry==styles[style], 'Paint variants have different geometry'
    else:styles[style]=geometry
    cargo_gap,spare_case_gap,hardware_gap=None,None,None
    if 'Armored' in name:
        groups={
            'spare':[o for o in objects if o.name.startswith(('Roof spare','Spare '))],
            'dish':[o for o in objects if o.name.startswith(('Dish ','Small conventional satellite dish'))],
            'generator':[o for o in objects if stem(o)=='Compact enclosed generator'],
            'AC':[o for o in objects if stem(o)=='Small rooftop AC'],
            'vent':[o for o in objects if stem(o)=='Low roof vent'],
            'solar':[o for o in objects if stem(o)=='Solar frame'],
        }
        for i,o in enumerate(o for o in objects if stem(o)=='Secured roof case'):groups['case '+str(i)]=[o]
        assert len(groups)==10 and all(groups.values())
        boxes={key:bounds(parts) for key,parts in groups.items()}
        pairs=[(a,c,gap(boxes[a],boxes[c])) for i,a in enumerate(boxes) for c in list(boxes)[i+1:]]
        cargo_gap=min(distance for a,c,distance in pairs)
        assert cargo_gap>=.015-1e-6,(name,'Roof cargo overlap',sorted(pairs,key=lambda p:p[2])[:3])
        spare_case_gap=min(gap(boxes['spare'],box) for key,box in boxes.items() if key.startswith('case '))
        assert spare_case_gap>=.035,(name,'Spare too close to case',spare_case_gap)
        case_parts=[o for o in objects if o.name.startswith(('Secured roof case','Case ', 'Canvas ', 'Rolled canvas'))]
        hardware_gap=min(gap(bounds([a]),bounds([c])) for a in groups['spare'] for c in case_parts)
        assert hardware_gap>=.03,(name,'Spare too close to case trim/hardware',hardware_gap)
        assert len([o for o in objects if stem(o)=='Spare tread block'])==64
    report['variants'].append({'scene':name,'real_aperture_probes':5,'door_poses_verified':3,
        'minimum_primary_roof_cargo_gap_m':cargo_gap,'minimum_spare_case_gap_m':spare_case_gap,
        'minimum_spare_case_hardware_gap_m':hardware_gap})

bpy.context.window.scene=bpy.data.scenes['01 Ivory Base']
(path.parent/'finished-model-checks.json').write_text(json.dumps(report,indent=2)+'\n')
print('FINISHED_MODEL_PASS',json.dumps(report))
