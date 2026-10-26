"""Native-compatible staged meshes from the approved review's actual door ownership.
The legacy-compatible body retains static passenger/rear leaves. Separate
passenger/rear rigs and a fixed-shell alternative are also exported, unbound.
"""
from pathlib import Path
import hashlib,json,math
import bpy
from mathutils import Vector
from fbx_normals import normalize_native_normals

DOORS={'Driver':(-70,'DoorFrontLeft'),'Passenger':(70,'DoorFrontRight'),'Rear':(-70,'DoorRear')}

def export_review_parts(full,components,out,edition,pivots):
    assert bpy.app.background and len(components)==len(full.data.polygons)
    out=Path(out);prefix='Cortado_'+edition;data=full.data
    data.calc_loop_triangles()
    polys=[]
    for face in data.polygons:
        polys.append([dict(p=tuple(data.vertices[data.loops[i].vertex_index].co),
            n=tuple(data.corner_normals[i].vector),
            uv=[tuple(layer.data[i].uv) for layer in data.uv_layers]) for i in face.loop_indices])
    assert len(data.uv_layers)==2
    full.name=prefix+' complete source';data.name=full.name
    records=[];partitions={}

    def mesh(name,indices,scene):
        verts=[];faces=[];ns=[];uvs=[[],[]];lookup={}
        for index in indices:
            poly=polys[index];face=[]
            for corner in poly:
                p=corner['p']
                if p not in lookup:lookup[p]=len(verts);verts.append(p)
                face.append(lookup[p]);ns.append(corner['n'])
                for j in range(2):uvs[j].append(corner['uv'][j])
            assert len(set(face))==len(face),(name,index)
            faces.append(face)
        me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
        for j in range(2):
            layer=me.uv_layers.new(name='UVMap' if j==0 else 'ContactSurface')
            for item,value in zip(layer.data,uvs[j]):item.uv=value
        for face in me.polygons:face.use_smooth=True
        me.normals_split_custom_set(ns)
        obj=bpy.data.objects.new(name,me);scene.collection.objects.link(obj)
        return obj

    def write(obj,scene,rig=None):
        me=obj.data;me.calc_loop_triangles()
        split={(loop.vertex_index,tuple(tuple(round(x,6) for x in layer.data[loop.index].uv) for layer in me.uv_layers),
                tuple(round(x,5) for x in me.corner_normals[loop.index].vector)) for loop in me.loops}
        assert len(split)<65000,(obj.name,'16-bit vertex ceiling',len(split))
        # The corrected HD assemblies exceed the installed legacy body's 75k
        # performance target. Allow up to 100k in staging only; installation
        # requires a fresh in-game performance check. The 65k vertex ceiling
        # above is the importer constraint and must never be relaxed.
        assert len(me.loop_triangles)<100000,(obj.name,'staged triangle budget',len(me.loop_triangles))
        selected=[obj] if rig is None else [obj,rig]
        path=out/(obj.name+'.fbx')
        with bpy.context.temp_override(scene=scene,view_layer=scene.view_layers[0],
                active_object=obj,object=obj,selected_objects=selected,selected_editable_objects=selected):
            bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,
                object_types={'MESH'} if rig is None else {'MESH','ARMATURE'},
                global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',
                bake_space_transform=True,axis_forward='-Z',axis_up='Y',add_leaf_bones=False,
                bake_anim=rig is not None,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,
                bake_anim_simplify_factor=0,bake_anim_step=1)
        normalize_native_normals(path)
        rec=dict(name=obj.name,vertices=len(me.vertices),polygons=len(me.polygons),
                 triangles=len(me.loop_triangles),split_vertices=len(split),
                 sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        records.append(rec);print('REVIEW_PART',json.dumps(rec),flush=True)

    scene=bpy.data.scenes.new('Review static export')
    fixed=[i for i,c in enumerate(components) if c=='Fixed']
    compatible=[i for i,c in enumerate(components) if c!='Driver']
    for name,indices in [(prefix,compatible),(prefix+'_FixedShell',fixed)]:
        obj=mesh(name,indices,scene);write(obj,scene)
        partitions[name]=indices

    for side,(angle,part) in DOORS.items():
        clip='Cortado'+side+'Closing';hinge_name='Cortado'+side+'Hinge'
        scene=bpy.data.scenes.new(clip)
        ids=[i for i,c in enumerate(components) if c==side]
        obj=mesh(prefix+'_'+side+'Door',ids,scene)
        ar=bpy.data.armatures.new('VehicleSkeleton')
        rig=bpy.data.objects.new('VehicleSkeleton',ar);scene.collection.objects.link(rig)
        bpy.context.window.scene=scene;scene.view_layers[0].objects.active=rig;rig.select_set(True)
        with bpy.context.temp_override(scene=scene,view_layer=scene.view_layers[0],
                active_object=rig,object=rig,selected_objects=[rig],selected_editable_objects=[rig]):
            bpy.ops.object.mode_set(mode='EDIT')
            base=ar.edit_bones.new('VehicleRoot');base.head=(0,0,0);base.tail=(0,0,1)
            pivot=pivots[side]
            hinge=ar.edit_bones.new(hinge_name);hinge.head=(-pivot[0]*10,-pivot[1]*10,(pivot[2]-.365)*10)
            hinge.tail=hinge.head+Vector((0,0,1));hinge.parent=base
            bpy.ops.object.mode_set(mode='OBJECT')
        group=obj.vertex_groups.new(name=hinge_name);group.add(list(range(len(obj.data.vertices))),1,'REPLACE')
        mod=obj.modifiers.new('Rigid '+side+' hinge','ARMATURE');mod.object=rig;obj.parent=rig
        pose=rig.pose.bones[hinge_name];pose.rotation_mode='XYZ'
        for frame,a in [(1,angle),(31,0)]:
            pose.rotation_euler=(0,math.radians(a),0);pose.keyframe_insert(data_path='rotation_euler',frame=frame)
        rig.animation_data.action.name=clip
        scene.frame_start=1;scene.frame_end=31;scene.render.fps=30;scene.frame_set(31)
        write(obj,scene,rig)
        partitions[obj.name]=ids
        records[-1].update(part=part,clip=clip,hinge=hinge_name,open_degrees=angle,
            pivot_source_m=pivot,pivot_fbx=[-pivot[0]*10,(pivot[2]-.365)*10,pivot[1]*10])
        bpy.data.objects.remove(obj,do_unlink=True);bpy.data.objects.remove(rig,do_unlink=True)
        bpy.data.armatures.remove(ar)
    (out.parent/'partitions.json').write_text(json.dumps(dict(components=components,parts=partitions)))
    return records

