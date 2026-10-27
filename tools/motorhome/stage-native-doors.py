"""Background-only partition/rig prototype; never installs or edits a master.

Blender --background FAMILY.blend --python THIS -- FRESH_OUTPUT
All three original hinge groups are staged for each paint/equipment variant.
Closed-pose contact data are retained for preservation research; moving-part
occlusion and actual native part/window bindings remain separate gates.
"""
from pathlib import Path
import hashlib,json,math,sys
import bpy
from mathutils import Vector

assert bpy.app.background,'Preserve the shared live scene'
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path.insert(0,str(HERE))
sys.path.insert(0,str(HERE.parent/'cortado'))
from model_geometry import model_matrix
from door_geometry import faces
from door_fbx import rewrite_geometry
from fbx_mesh import nodes,walk
from fbx_normals import normalize_native_normals

OUT=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert not OUT.exists(),'Use a fresh door stage'
(OUT/'models').mkdir(parents=True)
fit_stage=Path(sys.argv[sys.argv.index('--source-stage')+1]).resolve() if '--source-stage' in sys.argv else None
baseline=json.loads(((fit_stage/'manifest.json') if fit_stage else ROOT/'tools/motorhome/finished-native-assets.json').read_text())
if fit_stage:
    from door_fit_contract import check_stage
    checked=check_stage(fit_stage)
    source_certificate=fit_stage/('parent-fit-checks.json' if baseline.get('articulated_contact_revision') else 'fit-checks.json')
    certificate=json.loads(source_certificate.read_text());assert certificate['source_sha256']==checked['source_sha256']
    assert {a['name']:a['fbx_sha256'] for a in certificate['assets']}=={a['name']:a['fbx_sha256'] for a in checked['assets']}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
master=Path(bpy.data.filepath);master_sha=sha(master)
assert master_sha in {a['source_sha256'] for a in baseline['assets']}
source_commit='7f1816e'
groups={'left_cab':('Driver',-75),'right_cab':('Passenger',75),'rear':('Rear',-80)}
records=[]
for scene_name,suffix in (('01 Ivory Base','IvoryBase'),('02 Forest Base','ForestBase'),('03 Ivory Armored','IvoryArmored'),('04 Forest Armored','ForestArmored')):
    authored=bpy.data.scenes[scene_name];bpy.context.window.scene=authored;authored.frame_set(1)
    large=bool(authored.get('large_review'));prefix='NW_Finished'+('Motorhome' if large else 'Compact')+suffix
    asset=next(a for a in baseline['assets'] if a['name']==prefix)
    assert asset['source_sha256']==master_sha
    source=(fit_stage/'models' if fit_stage else ROOT/'common/media/models_X/vehicles')/(prefix+'.fbx');assert sha(source)==asset['fbx_sha256']
    ownership_path=fit_stage/asset['ownership_file'] if fit_stage else ROOT/asset['ownership_path'];assert sha(ownership_path)==asset['ownership_sha256']
    ownership=json.loads(ownership_path.read_text());source_faces,fields=faces(source.read_bytes())
    assert len(source_faces)==ownership['faces']
    provenance=[None]*len(source_faces);owner_names=[None]*len(source_faces)
    for owner in ownership['owners']:
        for i in range(*owner['faces']):
            assert provenance[i] is None
            provenance[i]=owner['door_group'];owner_names[i]=owner['name']
    assert set(provenance)=={'fixed',*groups}
    pivots={}
    for group,(side,angle) in groups.items():
        pivot=next(o for o in bpy.data.collections[scene_name].objects if o.type=='EMPTY' and o.get('door_group')==group)
        assert abs(pivot['open_angle_deg']-angle)<1e-6
        p=model_matrix(pivot).translation
        pivots[group]=dict(pivot_fbx=[p.x*10,(p.z-.4)*10,-p.y*10],open_degrees=angle,side=side)
    row=dict(name=prefix,source_sha256=sha(source),source_commit=source_commit,source_master_sha256=master_sha,
        source_ownership_sha256=sha(ownership_path),source_faces=len(source_faces),animation_family='Motorhome' if large else 'Compact',parts=[])
    for group in ('fixed',*groups):
        selected=[i for i,g in enumerate(provenance) if g==group]
        polygons=[source_faces[i] for i in selected];assert polygons
        name=prefix if group=='fixed' else prefix+'_'+groups[group][0]+'Door'
        clip='NWNomad'+row['animation_family']+groups[group][0]+'Closing' if group!='fixed' else name+'Static'
        scene=bpy.data.scenes.new(clip);bpy.context.window.scene=scene
        verts=[];lookup={};indices=[];normals=[];uvs=[[],[]]
        for poly in polygons:
            face=[]
            for c in poly:
                p=(c['p'][0],-c['p'][2],c['p'][1]);key=tuple(p)
                if key not in lookup:lookup[key]=len(verts);verts.append(p)
                face.append(lookup[key]);normals.append((c['n'][0],-c['n'][2],c['n'][1]))
                for layer in range(2):uvs[layer].append(c['uv'][layer])
            indices.append(face)
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],indices);mesh.update()
        for layer in range(2):
            uv=mesh.uv_layers.new(name='UVMap' if layer==0 else 'ContactSurface')
            for loop,value in zip(uv.data,uvs[layer]):loop.uv=value
        for face in mesh.polygons:face.use_smooth=True
        mesh.normals_split_custom_set(normals)
        obj=bpy.data.objects.new(name,mesh);scene.collection.objects.link(obj);selected_objects=[obj]
        if group!='fixed':
            arm=bpy.data.armatures.new('VehicleSkeleton');rig=bpy.data.objects.new('VehicleSkeleton',arm);scene.collection.objects.link(rig)
            scene.view_layers[0].objects.active=rig;rig.select_set(True)
            with bpy.context.temp_override(scene=scene,view_layer=scene.view_layers[0],active_object=rig,object=rig,selected_objects=[rig],selected_editable_objects=[rig]):
                bpy.ops.object.mode_set(mode='EDIT')
                root=arm.edit_bones.new('VehicleRoot');root.head=(0,0,0);root.tail=(0,0,1)
                hinge=arm.edit_bones.new('NWNomad'+groups[group][0]+'Hinge');p=pivots[group]['pivot_fbx']
                hinge.head=(p[0],-p[2],p[1]);hinge.tail=hinge.head+Vector((0,0,1));hinge.parent=root
                bpy.ops.object.mode_set(mode='OBJECT')
            bone='NWNomad'+groups[group][0]+'Hinge'
            weights=obj.vertex_groups.new(name=bone);weights.add(list(range(len(mesh.vertices))),1,'REPLACE')
            modifier=obj.modifiers.new('Original rigid hinge','ARMATURE');modifier.object=rig;obj.parent=rig
            pose=rig.pose.bones[bone];pose.rotation_mode='XYZ'
            for frame,angle in ((1,groups[group][1]),(31,0)):
                pose.rotation_euler=(0,math.radians(angle),0);pose.keyframe_insert(data_path='rotation_euler',frame=frame)
            rig.animation_data.action.name=clip;scene.frame_start=1;scene.frame_end=31;scene.render.fps=30;scene.frame_set(31)
            selected_objects.append(rig)
        output=OUT/'models'/(name+'.fbx')
        with bpy.context.temp_override(scene=scene,view_layer=scene.view_layers[0],active_object=obj,object=obj,selected_objects=selected_objects,selected_editable_objects=selected_objects):
            bpy.ops.export_scene.fbx(filepath=str(output),use_selection=True,object_types={'MESH','ARMATURE'} if group!='fixed' else {'MESH'},global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',bake_space_transform=True,axis_forward='-Z',axis_up='Y',add_leaf_bones=False,bake_anim=group!='fixed',bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_simplify_factor=0,bake_anim_step=1)
        normalize_native_normals(output)
        exported,ef=faces(output.read_bytes());assert len(exported)==len(polygons)
        exact_positions=[None]*(len(ef['Vertices'])//3);exact_normals=[];exact_uv=[[],[]]
        for actual,original in zip(exported,polygons):
            assert len(actual)==len(original)
            shifts=[s for s in range(len(actual)) if all(max(abs(a['p'][k]-original[(i+s)%len(actual)]['p'][k]) for k in range(3))<1e-5 for i,a in enumerate(actual))]
            assert shifts,'Source partition does not recover after FBX export'
            for i,a in enumerate(actual):
                c=original[(i+shifts[0])%len(actual)];vi=a['vi']
                assert exact_positions[vi] is None or exact_positions[vi]==c['p']
                exact_positions[vi]=c['p'];exact_normals.append(c['n'])
                for layer in range(2):exact_uv[layer].append(c['uv'][layer])
        assert all(p is not None for p in exact_positions)
        output.write_bytes(rewrite_geometry(output.read_bytes(),exact_positions,exact_normals,exact_uv))
        part=dict(name=name,group=group,sha256=sha(output),source_faces=selected,owners=[owner_names[i] for i in selected],faces=len(polygons))
        if group!='fixed':part.update(pivots[group],clip=clip,hinge_bone=bone)
        row['parts'].append(part)
        print('NOMAD_DOOR_STAGE',name,len(polygons),flush=True)
        for o in selected_objects:bpy.data.objects.remove(o,do_unlink=True)
        bpy.data.scenes.remove(scene)
    records.append(row)
manifest=dict(source_commit=source_commit,source_master_sha256=master_sha,
    scope='staged original ownership/rig prototype; no game/payload installation; cross-part contact and native bindings pending',assets=records)
if fit_stage:manifest.update(fit_source_stage=str(fit_stage),fit_revision=baseline['fit_revision'])
(OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
assert sha(master)==master_sha
