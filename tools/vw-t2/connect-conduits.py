"""Return all six exposed electrical conduit ends into the T2 side plating.

Background Blender LIVE_CHECKPOINT.blend --python THIS -- FRESH_OUTPUT
Four straight lower stems are shortened; original UVs and all boxes stay fixed.
"""
from pathlib import Path
import hashlib
import json
import math
import sys

import bpy
from mathutils import Vector

out=Path(sys.argv[sys.argv.index('--')+1]).resolve();assert not out.exists();out.mkdir(parents=True)
scene=bpy.context.scene;scene.frame_set(1);bpy.context.view_layer.update();input_file=bpy.data.filepath
collection=next(c for c in scene.collection.children if c.name.startswith('08 |'))
steel=bpy.data.materials['Blackened rack steel'];rubber=bpy.data.materials['Poly Haven CC0 | rubber_tiles']
specs=[('modular-tube-a01',-1,.025,0),('modular-tube-a02',1,.025,0),
       ('modular-tube-b05',1,.022,-.044),('modular-tube-b01',-1,.022,0),
       ('modular-tube-b02',-1,.022,0),('modular-tube-b03',-1,.022,0)]
trimmed={name for name,direction,r,shift in specs if direction<0}
def signature(o):
    return hashlib.sha256(repr((list(tuple(v.co) for v in o.data.vertices),list(tuple(p.vertices) for p in o.data.polygons),
        list(tuple(tuple(v.uv) for v in uv.data) for uv in o.data.uv_layers),list(tuple(n.vector) for n in o.data.corner_normals),
        list(tuple(row) for row in o.matrix_world))).encode()).hexdigest()
protected={o.name:signature(o) for o in scene.objects if o.type=='MESH' and o.name not in trimmed}
def plate_hit(y,z):
    hits=[]
    for o in scene.objects:
        if not o.get('side_only'):continue
        inv=o.matrix_world.inverted()
        ok,p,n,f=o.ray_cast(inv@Vector((3,y,z)),(inv.to_3x3()@Vector((-1,0,0))).normalized())
        if ok:
            p=o.matrix_world@p
            if p.x>0:hits.append((p,(inv.transposed().to_3x3()@n).normalized(),o.name,int(f)))
    assert hits,(y,z)
    return max(hits,key=lambda row:row[0].x)
def own(o,name,mat):
    o.name=name
    for c in list(o.users_collection):c.objects.unlink(o)
    collection.objects.link(o);o.data.materials.clear();o.data.materials.append(mat);return o
def collar(name,center,axis,radius,length,mat):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=radius,depth=length,location=center)
    o=own(bpy.context.object,name,mat);o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler()
    for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
    return o
rows=[]
for name,direction,bend_radius,y_shift in specs:
    stem=bpy.data.objects[name];mesh=stem.data;matrix=stem.matrix_world.copy();inverse=matrix.inverted()
    coords=[matrix@v.co for v in mesh.vertices]
    end_z=(min if direction<0 else max)(p.z for p in coords)
    ids=[i for i,p in enumerate(coords) if abs(p.z-end_z)<.00001]
    assert len(ids)==12,(name,len(ids))
    center=sum((coords[i] for i in ids),Vector())/len(ids)
    original_end=list(center);changed=[]
    if direction<0:
        new_z=.430+bend_radius
        for i in ids:
            p=coords[i].copy();p.z=new_z;mesh.vertices[i].co=inverse@p;coords[i]=p;changed.append(i)
        mesh.update();center.z=new_z
    ids.sort(key=lambda i:direction*math.atan2(coords[i].y-center.y,coords[i].x-center.x))
    radial=[coords[i]-center for i in ids]
    radius=sum(p.length for p in radial)/len(radial)
    entry_z=center.z+direction*bend_radius
    entry,normal,plate,face=plate_hit(center.y+y_shift,entry_z)
    assert center.x-bend_radius>entry.x+.008
    path=[center-Vector((0,0,direction*.002))]
    for j in range(19):
        t=j/18;angle=math.pi*.5*t;smooth=t*t*(3-2*t)
        path.append(center+Vector((-bend_radius*(1-math.cos(angle)),y_shift*smooth,direction*bend_radius*math.sin(angle))))
    path.append(Vector((entry.x-.012,entry.y,entry.z)))
    verts=[];faces=[];distance=[0.0]
    for a,b in zip(path,path[1:]):distance.append(distance[-1]+(b-a).length)
    for i,p in enumerate(path):
        a=path[max(0,i-1)];b=path[min(len(path)-1,i+1)];tangent=(b-a).normalized()
        u=(Vector((0,1,0))-tangent*tangent.y).normalized();v=tangent.cross(u)
        for r in radial:verts.append(p+r.y*u-direction*r.x*v)
    for i in range(len(path)-1):
        for j in range(12):faces.append((i*12+j,i*12+(j+1)%12,(i+1)*12+(j+1)%12,(i+1)*12+j))
    data=bpy.data.meshes.new('Connected conduit return');data.from_pydata(verts,[],faces);data.update()
    elbow=bpy.data.objects.new('Conduit return | '+name,data);collection.objects.link(elbow)
    data.materials.append(mesh.materials[0]);uv=data.uv_layers.new(name='Source pipe texture strip')
    source_uv=mesh.uv_layers[0].data
    # Continue each original angular sector through its own pipe atlas strip,
    # staying within that strip rather than sampling unrelated cabinet artwork.
    sectors=[]
    for j,a in enumerate(ids):
        b=ids[(j+1)%12]
        candidates=[p for p in mesh.polygons if a in p.vertices and b in p.vertices and any(v not in ids for v in p.vertices)]
        assert candidates,(name,a,b)
        p=candidates[0];lookup={mesh.loops[k].vertex_index:Vector(source_uv[k].uv) for k in p.loop_indices}
        far=next(v for v in p.vertices if v not in ids)
        match=min([a,b],key=lambda k:(Vector((coords[k].x,coords[k].y))-Vector((coords[far].x,coords[far].y))).length)
        sectors.append((lookup[a],lookup[b],lookup[far]-lookup[match]))
    for p in data.polygons:
        i,j=divmod(p.index,12);a,b,delta=sectors[j]
        t0=min(.95,distance[i]/.15);t1=min(.95,distance[i+1]/.15)
        mapped=[a+delta*t0,b+delta*t0,b+delta*t1,a+delta*t1]
        for k,value in zip(p.loop_indices,mapped):uv.data[k].uv=value
        p.use_smooth=True
    collar('Conduit return | joint sleeve '+name,center-Vector((0,0,direction*.006)),(0,0,1),radius+.0035,.018,steel)
    bpy.ops.mesh.primitive_torus_add(major_segments=24,minor_segments=10,major_radius=radius+.006,
                                  minor_radius=.0035,location=entry+normal*.005)
    seal=own(bpy.context.object,'Conduit return | body-entry seal '+name,rubber)
    seal.rotation_euler=normal.to_track_quat('Z','Y').to_euler()
    for p in seal.data.polygons:p.use_smooth=True
    elbow['source_stem']=name;elbow['ring_sides']=12;elbow['entry_point']=list(entry)
    elbow['source_cut_vertices']=changed
    rows.append(dict(stem=name,elbow=elbow.name,seal=seal.name,direction=direction,
                     original_end=original_end,cut_center=list(center),cut_vertices=changed,
                     radius=radius,bend_radius=bend_radius,path=[list(p) for p in path],
                     entry=list(entry),entry_normal=list(normal),plate=plate,plate_face=face,
                     texture='Original electrical-source pipe atlas sectors retained'))
for name,digest in protected.items():assert signature(bpy.data.objects[name])==digest,name
scene.name='T2 | Conduits returned into body | review v10'
scene['latest_direction']='Six open conduit ends bend inward into body-entry seals; boxes and existing non-terminal runs remain fixed.'
scene.camera=bpy.data.objects['Front | survival overall']
report=dict(scope='Visual Blender routing only; no functional wiring or native holes/electrical behavior',
            input=input_file,returns=rows,terminal_stems_shortened=sorted(trimmed),
            unchanged_prior_meshes=len(protected),all_boxes_fixed=True,original_t2_preserved=True)
(out/'conduit-manifest.json').write_text(json.dumps(report,indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'T2_Survival_Review.blend'))
for cam,filename in [('Front | survival overall','front.png'),('Electrical boxes | left side detail','conduit-detail.png')]:
    scene.camera=bpy.data.objects[cam];scene.render.filepath=str(out/filename);bpy.ops.render.render(write_still=True)
print('T2_CONDUIT_RETURNS',json.dumps(dict(connected=len(rows),shortened=sorted(trimmed),protected=len(protected))))
