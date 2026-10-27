"""Measure staged original door sweeps/apertures without changing a source.

Background factory Blender --python THIS -- STAGE
Overlap pairs are evidence for review, not automatically excused as hinge/seal
contact. Native actor, physics, lighting and gameplay acceptance remain separate.
"""
from pathlib import Path
from collections import Counter
import hashlib,json,math,sys
import bpy
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree

assert bpy.app.background
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];sys.path.insert(0,str(HERE))
from door_geometry import faces

stage=Path(sys.argv[sys.argv.index('--')+1]).resolve()
manifest=json.loads((stage/'manifest.json').read_text())
assets=json.loads((ROOT/'tools/motorhome/finished-native-assets.json').read_text())['assets']


def bvh(polygons):
    vv=[];ff=[]
    for poly in polygons:
        ff.append(list(range(len(vv),len(vv)+len(poly))));vv.extend(poly)
    return BVHTree.FromPolygons(vv,ff,all_triangles=False,epsilon=1e-6)


reports=[]
for asset in manifest['assets']:
    native=next(a for a in assets if a['name']==asset['name']);materials={m['tile']:m for m in native['materials']}
    data={};names={}
    for part in asset['parts']:
        blob=(stage/'models'/(part['name']+'.fbx')).read_bytes();assert hashlib.sha256(blob).hexdigest()==part['sha256']
        polys,_=faces(blob);data[part['group']]=polys;names[part['group']]=part['owners']
    for part in asset['parts'][1:]:
        group=part['group'];pivot=Vector(part['pivot_fbx']);moving=[[Vector(c['p']) for c in f] for f in data[group]]
        fixed=[];fixed_names=[];opaque=[]
        for other in asset['parts']:
            if other['group']==group:continue
            for f,owner in zip(data[other['group']],names[other['group']]):
                points=[Vector(c['p']) for c in f];fixed.append(points);fixed_names.append(owner)
                u,v=f[0]['uv'][0];mat=materials[int(u*8)+int(v*16)*8]
                if mat['surface']!='glass' and 'curtain' not in owner.lower():opaque.append(points)
        fixed_tree=bvh(fixed);opaque_tree=bvh(opaque);observations=[];later=Counter();endpoint_pairs={}
        def posed(angle):
            rotation=Matrix.Rotation(math.radians(angle),3,'Y')
            return [[pivot+rotation@(v-pivot) for v in poly] for poly in moving]
        endpoint=int(abs(part['open_degrees']));sign=1 if part['open_degrees']>0 else -1
        for angle in range(endpoint+1):
            overlap=bvh(posed(sign*angle)).overlap(fixed_tree)
            owners=Counter(fixed_names[j] for i,j in overlap)
            if owners:observations.append(dict(degrees=sign*angle,fixed_owner_pairs=dict(owners)))
            if angle>=15:later.update(owners)
            if angle==endpoint:endpoint_pairs=dict(Counter(names[group][i]+' -> '+fixed_names[j] for i,j in overlap))
        factor=1.18 if 'Motorhome' in asset['name'] else 1
        origin=Vector((-13 if group=='left_cab' else 13,10,-7.5*factor)) if group!='rear' else Vector((0,10,32*factor))
        direction=Vector((1 if group=='left_cab' else -1,0,0)) if group!='rear' else Vector((0,0,-1))
        length=13 if group!='rear' else 12*factor
        closed=bvh(moving).ray_cast(origin,direction,length)[0] is not None
        fixed_hit=opaque_tree.ray_cast(origin,direction,length)[0]
        open_hit=bvh(posed(part['open_degrees'])).ray_cast(origin,direction,length)[0]
        result=dict(name=part['name'],source_group=group,pivot_fbx=part['pivot_fbx'],open_degrees=part['open_degrees'],
            sampled_angles=endpoint+1,closed_leaf_blocks_entry=closed,
            fixed_opaque_corridor_clear=fixed_hit is None,open_leaf_corridor_clear=open_hit is None,
            overlap_observations=observations,overlap_pairs_from_15_degrees=dict(later),
            endpoint_moving_fixed_pairs=endpoint_pairs,
            scope='surface-overlap screen and one source entry ray; contacts require review; no runtime or actor clearance acceptance')
        reports.append(result)
        print('NOMAD_DOOR_MEASURE',part['name'],'entry',closed,fixed_hit is None,open_hit is None,'later contacts',dict(later),flush=True)
(stage/'sweep-checks.json').write_text(json.dumps(dict(assets=reports,ready_for_installation=False),indent=2)+'\n')
