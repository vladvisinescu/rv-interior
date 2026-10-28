"""Fit the two user-selected electrical assemblies and move rack feet inward.

Background Blender LIVE_CHECKPOINT.blend --python THIS -- INSPECTION.blend FRESH_OUT
No game export. The supplied source mesh data/UVs/normals remain unchanged.
"""
from pathlib import Path
import hashlib
import json
import math
import sys

import bpy
from mathutils import Vector

inspection,out=map(lambda x:Path(x).resolve(),sys.argv[sys.argv.index('--')+1:])
assert not out.exists();out.mkdir(parents=True)
scene=bpy.context.scene;scene.frame_set(1);bpy.context.view_layer.update()
input_file=bpy.data.filepath
source=next(o for o in scene.objects if o.get('source_creator')=='TheoClarke')
steel=bpy.data.materials['Blackened rack steel'];rubber=bpy.data.materials['Poly Haven CC0 | rubber_tiles']
rack=next(c for c in scene.collection.children if c.name.startswith('03 |'))
electrical=bpy.data.collections.new('08 | selected electrical boxes | left side');scene.collection.children.link(electrical)
active=electrical
def signature(o,transform=True):
    return hashlib.sha256(repr((list(tuple(v.co) for v in o.data.vertices),list(tuple(p.vertices) for p in o.data.polygons),
        list(tuple(tuple(v.uv) for v in uv.data) for uv in o.data.uv_layers),list(tuple(n.vector) for n in o.data.corner_normals),
        list(tuple(r) for r in o.matrix_world) if transform else None)).encode()).hexdigest()
changed=[o.name for o in scene.objects if o.name.startswith(('Rack | rubber foot pad','Rack | contacting gutter foot'))]
protected={o.name:signature(o) for o in scene.objects if o.type=='MESH' and o.name not in changed}
def own(o,name,material):
    o.name=name
    for c in list(o.users_collection):c.objects.unlink(o)
    active.objects.link(o);o.data.materials.clear();o.data.materials.append(material);return o
def box(name,center,dims,mat):
    bpy.ops.mesh.primitive_cube_add(size=1,location=center);o=bpy.context.object;o.dimensions=dims
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);own(o,name,mat)
    b=o.modifiers.new('Rounded metal edge','BEVEL');b.width=.002;b.segments=2
    o.modifiers.new('Broad face normals','WEIGHTED_NORMAL');return o
def beam(name,a,b,width,mat):
    a,b=Vector(a),Vector(b);d=b-a;o=box(name,(a+b)/2,(width,width,d.length),mat)
    o.rotation_euler=d.to_track_quat('Z','Y').to_euler();return o
def bounds(objects):
    pts=[o.matrix_world@Vector(v) for o in objects if o.type=='MESH' for v in o.bound_box]
    return Vector([min(p[i] for p in pts) for i in range(3)]),Vector([max(p[i] for p in pts) for i in range(3)])
def plate_hit(y,z):
    hits=[]
    for o in scene.objects:
        if not o.get('side_only'):continue
        inv=o.matrix_world.inverted()
        ok,p,n,index=o.ray_cast(inv@Vector((3,y,z)),(inv.to_3x3()@Vector((-1,0,0))).normalized())
        if ok:
            p=o.matrix_world@p
            if p.x>0:hits.append(p)
    assert hits,(y,z)
    return max(hits,key=lambda p:p.x)

small=['modular-box-06','modular-tube-a01','modular-tube-a02','modular-tube-b04','modular-tube-b05','modular-tube-b06']
tall=[f'modular-box-group-04.{i:03d}' for i in range(7)]+['modular-tube-b01','modular-tube-b02','modular-tube-b03']
with bpy.data.libraries.load(str(inspection),link=False) as (available,loaded):
    assert all(n in available.objects for n in small+tall)
    loaded.objects=small+tall
imported={o.name:o for o in loaded.objects}
for o in imported.values():electrical.objects.link(o)
bpy.context.view_layer.update()
original={n:signature(o,False) for n,o in imported.items()}
rows=[]
for label,names,wanted_min_y in [('Square junction with bent conduits',small,.15),('Tall cabinet with three conduits',tall,.5992)]:
    objects=[imported[n] for n in names];lo,hi=bounds(objects)
    root=bpy.data.objects.new('Electrical | '+label,None);electrical.objects.link(root)
    for o in objects:
        matrix=o.matrix_world.copy();o.parent=root;o.matrix_world=matrix
        o['electrical_source_part']=o.name;o['source_geometry_signature']=original[o.name]
    scale=.72;root.scale=(scale,)*3
    # Both source assemblies face +X, the T2's left flank (front is -Y).
    top=1.205
    y_shift=wanted_min_y-lo.y*scale
    z_shift=top-hi.z*scale
    samples=[]
    for y in [wanted_min_y+.03,wanted_min_y+(hi.y-lo.y)*scale/2,wanted_min_y+(hi.y-lo.y)*scale-.03]:
        for z in [.46,.72,.98,1.16]:
            try:samples.append(plate_hit(y,z).x)
            except AssertionError:pass
    assert samples
    back_x=max(samples)+.016
    root.location=(back_x-lo.x*scale,y_shift,z_shift)
    bpy.context.view_layer.update();placed_lo,placed_hi=bounds(objects)
    root['assembly_role']=label;root['source_parts']=names
    rows.append(dict(name=label,root=root.name,source_parts=names,scale=scale,
                     bounds=[list(placed_lo),list(placed_hi)],source_geometry_preserved=True))
    body=imported['modular-box-06' if names==small else 'modular-box-group-04.000']
    blo,bhi=bounds([body])
    for y in [blo.y+.025,bhi.y-.025]:
        for z in [blo.z+.025,bhi.z-.025]:
            p=plate_hit(y,z);beam('Electrical | contacting box stand-off',p,(back_x+.003,y,z),.014,steel)
    pipe_names=['modular-tube-a01'] if names==small else ['modular-tube-b01','modular-tube-b02','modular-tube-b03']
    for name in pipe_names:
        pipe=imported[name];plo,phi=bounds([pipe]);center=(plo+phi)/2;radius=(phi.x-plo.x)/2
        for z in [plo.z+.09,min(phi.z-.06,plo.z+.27)]:
            bpy.ops.mesh.primitive_torus_add(major_segments=20,minor_segments=8,major_radius=radius+.002,
                                          minor_radius=.003,location=(center.x,center.y,z))
            own(bpy.context.object,'Electrical | conduit retaining clip',steel)
            p=plate_hit(center.y,z)
            beam('Electrical | contacting conduit clip mount',p,(center.x-radius,center.y,z),.012,steel)
for name,o in imported.items():assert signature(o,False)==original[name],name

# Move all six support assemblies symmetrically inward, not the rack or cargo.
# Three transverse bearers connect the moved upper ends to both long rails.
active=rack
for o in list(scene.objects):
    if o.name in changed:bpy.data.objects.remove(o,do_unlink=True)
inv=source.matrix_world.inverted();mounts=[]
for side in [-1,1]:
    for y in [-1.25,.10,1.40]:
        ok,p,n,index=source.ray_cast(inv@Vector((side*.50,y,3)),(inv.to_3x3()@Vector((0,0,-1))).normalized())
        assert ok
        p=source.matrix_world@p;n=(inv.transposed().to_3x3()@n).normalized()
        assert p.z>1.74 and n.z>.4,'Rack foot must land on solid roof above the glazing'
        pad=box('Rack | rubber foot pad',p+n*.006,(.11,.14,.012),rubber)
        pad.rotation_euler=n.to_track_quat('Z','Y').to_euler()
        top=Vector((side*.50,y,2.015))
        beam('Rack | contacting gutter foot',p+n*.012,top,.034,steel)
        mounts.append(dict(side=side,y=y,contact=list(p),normal=list(n),source_face=index,upper=list(top)))
for y in [-1.25,.10,1.40]:beam('Rack | support cross-bearer',(-.62,y,2.02),(.62,y,2.02),.035,steel)
for name,digest in protected.items():assert signature(bpy.data.objects[name])==digest,name
for material in {m for o in imported.values() for m in o.data.materials if m and m.use_nodes}:
    for node in material.node_tree.nodes:
        if node.type=='TEX_IMAGE' and node.image:
            img=node.image
            if not img.has_data:img.reload()
            assert len(img.pixels)>0;img.pack();assert img.packed_file
scene.name='T2 | Electrical boxes and inset rack supports | review v9'
scene['latest_direction']='Two screenshot-selected electrical assemblies on left side ahead of medkit; rack feet symmetrically inset to +/-0.50 m.'
scene.camera=bpy.data.objects['Front | survival overall']
camdata=bpy.data.cameras.new('Electrical boxes | left side detail');camdata.type='ORTHO';camdata.ortho_scale=2.35
camera=bpy.data.objects.new('Electrical boxes | left side detail',camdata)
next(c for c in scene.collection.children if c.name.startswith('90 |')).objects.link(camera)
camera.location=(5,-.65,1.8);camera.rotation_euler=(Vector((.87,.65,.90))-camera.location).to_track_quat('-Z','Y').to_euler()
report=dict(scope='Private Blender art only; no vehicle electrical functionality/export/game testing',
            input_checkpoint=input_file,electrical_source=str(inspection),assemblies=rows,
            electrical_source_meshes=len(imported),source_geometry_preserved=True,
            unchanged_prior_meshes=len(protected),rack_supports=mounts,rack_support_half_span_before=.66,
            rack_support_half_span_after=.50,new_cross_bearers=3,
            source_rights='User-provided archive; creator/license not included; no publication authorized')
(out/'electrical-manifest.json').write_text(json.dumps(report,indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'T2_Survival_Review.blend'))
for cam,filename in [('Front | survival overall','front.png'),('Electrical boxes | left side detail','electrical-detail.png')]:
    scene.camera=bpy.data.objects[cam];scene.render.filepath=str(out/filename);bpy.ops.render.render(write_still=True)
print('T2_ELECTRICAL',json.dumps(report))
