"""Derived native driver-door export from a fresh complete Cortado body FBX.

Blender-background development build helper; no Java/runtime dependency ships.
Call after the canonical full-body bake, passing its in-memory face owners.
Never feed an already split body back into this function.
"""
from pathlib import Path
from types import SimpleNamespace
import hashlib,json,math,sys
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'tests'))
sys.path.insert(0,str(ROOT/'tools/cortado'))
from fbx_mesh import nodes,walk
from fbx_normals import normalize_native_normals
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cab_contents import omit_cab_contents


def export_driver(source_fbx, source_face_owners, output, edition='Nightcap',
                  source_master_sha256=None, offset_hinge=True, cowl_leaf=True):
    """Export static shell plus rigid driver leaf, preserving original attributes.

    source_face_owners must have one semantic object name per full-body polygon,
    in export order. Exact original vectors are restored after Blender storage.
    output is a new staging directory; the input FBX is read-only.
    """
    assert bpy.app.background
    assert edition in ('Nightcap','Sunbrew','CriticalBrew')
    source=Path(source_fbx).resolve();OUT=Path(output).resolve()
    assert not OUT.exists(),'Use a fresh output directory'
    OUT.mkdir(parents=True);(OUT/'models').mkdir()
    EDITION=edition;PREFIX='Cortado_'+EDITION;OFFSET=offset_hinge
    options=SimpleNamespace(cowl_leaf=cowl_leaf)
    PIVOT_SOURCE=(1.225,-2.6817,.87) if OFFSET else (1.045,-2.6817,.87)
    accepted_manifest={'source_sha256':source_master_sha256}
    tree = nodes(source.read_bytes())
    geometry = next(n for n in walk(tree) if n[0] == 'Geometry')
    fields = {n: p[0] for n, p, c in geometry[2] if n in ('Vertices', 'PolygonVertexIndex')}
    normal_layer = next(n for n in geometry[2] if n[0] == 'LayerElementNormal')
    normals = next(p[0] for n,p,c in normal_layer[2] if n == 'Normals')
    uv_layers = []
    for n,p,c in geometry[2]:
        if n == 'LayerElementUV':
            f = {name:props[0] for name,props,ch in c}
            uv_layers.append((p[0], f['UV'], f['UVIndex']))
    uv_layers.sort()
    assert len(uv_layers) == 2, 'Accepted contact shading uses two UV channels'
    points = [Vector(fields['Vertices'][i:i+3]) for i in range(0,len(fields['Vertices']),3)]
    polygons, corners = [], []
    for corner, raw in enumerate(fields['PolygonVertexIndex']):
        index = raw if raw >= 0 else -raw-1
        uv = [tuple(values[indices[corner]*2:indices[corner]*2+2]) for layer,values,indices in uv_layers]
        corners.append(dict(p=list(points[index]), n=list(normals[corner*3:corner*3+3]), uv=uv))
        if raw < 0: polygons.append(corners); corners=[]
    assert len(normals) == len(fields['PolygonVertexIndex'])*3

    provenance=list(source_face_owners)
    assert len(provenance)==len(polygons),'Complete body face provenance required'

    native_triangles=json.loads((ROOT/'tools/cortado/doors'/('native-triangles-'+EDITION.lower()+'.json')).read_text()) if OFFSET and options.cowl_leaf else None
    if native_triangles:
        assert native_triangles['source_faces']==len(polygons)
        assert native_triangles['source_master_sha256']==source_master_sha256
    moving_names={
        'Driver separate cab door','Driver cab door glass','Driver cab door metal trim',
        'Driver cab door rubber seal','Driver cab window raised reveal','Driver door lock',
        'Driver handle backing','Driver pull handle','Driver mirror arm','Driver mirror casing',
        'Driver mirror surface','Driver hinge leaf.001','Driver hinge leaf.003',
        'Driver hinge bolt.001','Driver hinge bolt.003','Driver armor panel 1','Driver armor panel 2',
        'Armor upper return.007','Armor upper return.008',
        *('Armor countersunk bolt'+('.'+str(i).zfill(3)) for i in range(35,45))}
    spanning={'Tapered side paint ribbon.002','Tapered side paint ribbon.003','Wheel arch rolled protective lip.002'}
    # Source rear leaf edge y=-1.2317m, represented by FBX longitudinal Z.
    cut=-12.317

    def interpolate(a,b,t):
        n=Vector(a['n']).lerp(Vector(b['n']),t)
        return dict(p=list(Vector(a['p']).lerp(Vector(b['p']),t)),n=list(n.normalized()),
                    uv=[tuple(Vector(x).lerp(Vector(y),t)) for x,y in zip(a['uv'],b['uv'])])
    def clip(poly,inside):
        result=[]
        for a,b in zip(poly,poly[1:]+poly[:1]):
            aa=inside(a['p'][2]);bb=inside(b['p'][2])
            if aa:result.append(a)
            if aa!=bb:result.append(interpolate(a,b,(cut-a['p'][2])/(b['p'][2]-a['p'][2])))
        return result
    fixed=[];moving=[];counts={};partition=[];fixed_owners=[];moving_owners=[];fixed_source_faces=[];moving_source_faces=[]
    replaced_hardware={name for name in provenance if name.startswith(('Driver hinge barrel','Driver hinge leaf','Driver hinge bolt'))} if OFFSET else set()
    relief_source_faces=[]
    # Front cowl is overlapped by the original wrapped leaf. Relieve only the hidden
    # front jamb; retain original face provenance and exact interpolated attributes.
    RELIEF_LO=(-11.38,-.21,-26.59);RELIEF_HI=(-10.374,16.61,-24.97)
    def valid(poly):
     if len(poly)<3:return False
     v=[Vector(c['p']) for c in poly];area=Vector((0,0,0))
     for a,b in zip(v,v[1:]+v[:1]):area+=a.cross(b)
     return area.length>1e-8 and len(set(tuple(c['p']) for c in poly))>=3
    def half_clip(poly,axis,bound,below):
     result=[]
     for a,b in zip(poly,poly[1:]+poly[:1]):
      aa=(a['p'][axis]<=bound) if below else (a['p'][axis]>=bound)
      bb=(b['p'][axis]<=bound) if below else (b['p'][axis]>=bound)
      if aa:result.append(a)
      if aa!=bb:result.append(interpolate(a,b,(bound-a['p'][axis])/(b['p'][axis]-a['p'][axis])))
     clean=[]
     for corner in result:
      if not clean or (Vector(corner['p'])-Vector(clean[-1]['p'])).length>1e-7:clean.append(corner)
     if len(clean)>1 and (Vector(clean[0]['p'])-Vector(clean[-1]['p'])).length<1e-7:clean.pop()
     return clean if valid(clean) else []
    def subtract_relief(poly):
        inside=poly;outside=[]
        for axis in range(3):
            for bound,below in ((RELIEF_LO[axis],True),(RELIEF_HI[axis],False)):
                part=half_clip(inside,axis,bound,below) if inside else []
                if valid(part):outside.append(part)
                inside=half_clip(inside,axis,bound,not below) if inside else []
        if len(inside)<3:return [poly],False,[]
        if len(poly)>3:
            outside=[];patches=[]
            native_face=native_triangles['faces'].get(str(index)) if native_triangles else None
            assert native_face,'Review native triangulation for changed source face '+str(index)
            assert hashlib.sha256(json.dumps([c['p'] for c in poly],separators=(',',':')).encode()).hexdigest()==native_face['positions_sha256'],'Native triangulation corner order changed'
            for tri in native_face['triangles']:
                triangle=[poly[i] for i in tri]
                if not valid(triangle):continue
                fragments,changed,patch=subtract_relief(triangle)
                outside.extend(fragments);patches.extend(patch)
            return outside,True,patches
        return outside,True,[inside]
    for index,(poly,owner) in enumerate(zip(polygons,provenance)):
        counts.setdefault(owner,dict(fixed=0,moving=0,partitioned=0))
        if owner in replaced_hardware:continue
        if owner in moving_names:
            moving.append(poly);moving_owners.append(owner);moving_source_faces.append(index);counts[owner]['moving']+=1
        elif OFFSET and options.cowl_leaf and owner.startswith('Driver sill groove'):
            moving.append(poly);moving_owners.append(owner);moving_source_faces.append(index);counts[owner]['moving']+=1
        elif OFFSET and options.cowl_leaf and owner=='Driver metal sill':
            body=half_clip(poly,0,-11.36,False);doorpart=half_clip(poly,0,-11.36,True)
            if len(body)>=3:fixed.append(body);fixed_owners.append(owner);fixed_source_faces.append(index)
            if len(doorpart)>=3:moving.append(doorpart);moving_owners.append('Driver transferred outer sill');moving_source_faces.append(index)
            if len(body)>=3 and len(doorpart)>=3:relief_source_faces.append(index)
        elif owner in spanning:
            door=clip(poly,lambda z:z<=cut)
            body=clip(poly,lambda z:z>=cut)
            if len(door)>=3:moving.append(door);moving_owners.append(owner);moving_source_faces.append(index);counts[owner]['moving']+=1
            if len(body)>=3:fixed.append(body);fixed_owners.append(owner);fixed_source_faces.append(index);counts[owner]['fixed']+=1
            if len(door)>=3 and len(body)>=3:partition.append(index);counts[owner]['partitioned']+=1
        else:
            fragments,changed,patch=subtract_relief(poly) if OFFSET and owner=='Cortado welded body shell' else ([poly],False,[])
            if changed:
                relief_source_faces.append(index)
                # Retain the original bounded front-return skin on the rigid leaf.
                # It is an original closed assembly surface, not a new outer shape.
                if options.cowl_leaf:

                    for fragment in patch:
                        moving.append(fragment);moving_owners.append('Driver transferred front cowl');moving_source_faces.append(index)
            for fragment in fragments:
                fixed.append(fragment);fixed_owners.append(owner);fixed_source_faces.append(index);counts[owner]['fixed']+=1

    # Original offset-hinge hardware only; the accepted leaf and body skin stay
    # locked in their original closed positions. Fixed upper/lower fingers flank
    # the center moving tongue, with coaxial three-knuckle barrels and a pin.
    new_hardware=[]
    def hardware_corner(p,n,tile):
        return dict(p=[-p[0]*10,(p[2]-.365)*10,p[1]*10],n=[-n[0],n[2],n[1]],
            uv=[((tile%8*128+64)/1024,(tile//8*64+32)/1024),(-1,-1)])
    def add_hardware(name,polys,dynamic):
        (moving if dynamic else fixed).extend(polys)
        (moving_owners if dynamic else fixed_owners).extend([name]*len(polys))
        (moving_source_faces if dynamic else fixed_source_faces).extend([None]*len(polys))
        new_hardware.append(dict(name=name,moving=dynamic,faces=len(polys)))
    def box(name,lo,hi,dynamic,tile=29):
        x0,y0,z0=lo;x1,y1,z1=hi
        p=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
        faces=[((3,2,1,0),(0,0,-1)),((4,5,6,7),(0,0,1)),((0,1,5,4),(0,-1,0)),((1,2,6,5),(1,0,0)),((2,3,7,6),(0,1,0)),((3,0,4,7),(-1,0,0))]
        add_hardware(name,[[hardware_corner(p[i],n,tile) for i in ids] for ids,n in faces],dynamic)
    def beam(name,start,end,width,z,height,dynamic):
        dx=end[0]-start[0];dy=end[1]-start[1];length=math.hypot(dx,dy)
        nx=-dy/length*width/2;ny=dx/length*width/2
        xy=[(start[0]+nx,start[1]+ny),(end[0]+nx,end[1]+ny),(end[0]-nx,end[1]-ny),(start[0]-nx,start[1]-ny)]
        points=[(x,y,zz) for zz in (z-height/2,z+height/2) for x,y in xy]
        faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        polys=[]
        for ids in faces:
            a,b,c=[Vector(points[i]) for i in ids[:3]];n=(b-a).cross(c-a).normalized()
            polys.append([hardware_corner(points[i],n,29) for i in ids])
        add_hardware(name,polys,dynamic)
    def cylinder(name,x,y,z,r,h,dynamic,tile=29):
        N=16;polys=[]
        for i in range(N):
            a=2*math.pi*i/N;b=2*math.pi*(i+1)/N
            polys.append([hardware_corner((x+r*math.cos(t),y+r*math.sin(t),zz),(math.cos(t),math.sin(t),0),tile) for t,zz in ((a,z-h/2),(b,z-h/2),(b,z+h/2),(a,z+h/2))])
        for zz,sign in ((z-h/2,-1),(z+h/2,1)):
            ids=range(N-1,-1,-1) if sign<0 else range(N)
            polys.append([hardware_corner((x+r*math.cos(2*math.pi*i/N),y+r*math.sin(2*math.pi*i/N),zz),(0,0,sign),tile) for i in ids])
        add_hardware(name,polys,dynamic)
    if OFFSET:
        px,py,pz=PIVOT_SOURCE
        for i,z in enumerate((.57,1.17)):
            box('Driver offset hinge body pad '+str(i),(.9765,-2.680,z-.057),(1.0415,-2.660,z+.057),False)
            for sign in (-1,1):
                box('Driver offset hinge fixed finger '+str(i)+' '+str(sign),(1.009,py-.010,z+sign*.047-.007),(px,py+.010,z+sign*.047+.007),False)
                cylinder('Driver offset hinge fixed knuckle '+str(i)+' '+str(sign),px,py,z+sign*.0425,.017,.025,False)
            box('Driver offset hinge moving side pad '+str(i),(1.163,-2.624,z-.057),(1.185,-2.550,z+.057),True)
            beam('Driver offset hinge moving tongue '+str(i),(1.176,-2.587),(px,py),.018,z,.024,True)
            cylinder('Driver offset hinge moving knuckle '+str(i),px,py,z,.017,.05,True)
            cylinder('Driver offset hinge pin '+str(i),px,py,z,.007,.122,False,5)

    # Work in the same pre-FBX Z-up coordinate basis as the accepted exporter.
    def data_vector(p):return (p[0],-p[2],p[1])
    # With active-action-only FBX export, Blender names the take after its scene.
    scene=bpy.data.scenes.new('CortadoDriverClosing')

    def mesh_object(name,polys):
        verts=[];faces=[];uvs=[[],[]];ns=[];lookup={}
        for poly in polys:
            face=[]
            for corner in poly:
                p=data_vector(corner['p']);key=tuple(p)
                if key not in lookup:lookup[key]=len(verts);verts.append(p)
                face.append(lookup[key]);ns.append(data_vector(corner['n']))
                for layer in range(2):uvs[layer].append(corner['uv'][layer])
            faces.append(face)
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
        for i in range(2):
            uv=mesh.uv_layers.new(name='UVMap' if i==0 else 'ContactSurface')
            for corner,value in zip(uv.data,uvs[i]):corner.uv=value
        for face in mesh.polygons:face.use_smooth=True
        assert len(mesh.loops)==len(ns),(name,len(mesh.loops),len(ns))
        bad=[i for i,face in enumerate(mesh.polygons) if len(set(face.vertices))!=len(face.vertices)]
        assert not bad,(name,[(i,polys[i],fixed_owners[i] if name==PREFIX else None) for i in bad[:2]])
        mesh.normals_split_custom_set(ns)
        obj=bpy.data.objects.new(name,mesh);scene.collection.objects.link(obj)
        return obj
    # Obtain only new cut-wall caps from the exact Boolean of the original shell.
    # Original surfaces use the explicit clipping above so their attributes remain
    # exact rather than inheriting Blender's custom-normal compression.
    new_relief=[]
    if OFFSET:
        shell=mesh_object('Private shell relief source',[poly for poly,owner in zip(polygons,provenance) if owner=='Cortado welded body shell'])
        lo=RELIEF_LO;hi=RELIEF_HI
        x0,y0,z0=lo;x1,y1,z1=hi
        verts=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
        fs=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        cutter_mesh=bpy.data.meshes.new('Private relief cutter');cutter_mesh.from_pydata([data_vector(v) for v in verts],[],fs);cutter_mesh.update()
        cutter=bpy.data.objects.new('Private relief cutter',cutter_mesh);scene.collection.objects.link(cutter)
        # data_vector is an axis rotation with determinant+1, keeping winding.
        modifier=shell.modifiers.new('Local original front jamb caps','BOOLEAN');modifier.operation='DIFFERENCE';modifier.solver='EXACT';modifier.object=cutter;modifier.use_self=True
        bpy.context.window.scene=scene;bpy.context.view_layer.update()
        evaluated=shell.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=evaluated.to_mesh()
        for face in mesh.polygons:
            pp=[Vector((mesh.vertices[i].co.x,mesh.vertices[i].co.z,-mesh.vertices[i].co.y)) for i in face.vertices]
            if not any(all(abs(p[axis]-bound)<.00002 for p in pp) for axis in range(3) for bound in (lo[axis],hi[axis])):continue
            n=(pp[1]-pp[0]).cross(pp[2]-pp[0]).normalized()
            if n.length<.5:continue
            cap=[dict(p=list(p),n=list(n),uv=[((29%8*128+64)/1024,(29//8*64+32)/1024),(-1,-1)]) for p in pp]
            for triangle in tessellate_polygon([pp]):
                fragment=[cap[i] for i in triangle]
                if not valid(fragment):continue
                fixed.append(fragment);fixed_owners.append('Driver front jamb relief cap');fixed_source_faces.append(None);new_relief.append(len(fixed)-1)
        evaluated.to_mesh_clear()
        assert new_relief,'A relieved closed body requires original jamb caps'
        bpy.data.objects.remove(shell,do_unlink=True);bpy.data.objects.remove(cutter,do_unlink=True)
    # Omit decorative cab contents only after complete bake/provenance/split.
    # Original full-source IDs and native triangulation maps remain unchanged.
    fixed,fixed_owners,fixed_source_faces,kept_indices,cab_omission=omit_cab_contents(
        fixed,fixed_owners,fixed_source_faces)
    remap={old:new for new,old in enumerate(kept_indices)}
    new_relief=[remap[i] for i in new_relief]
    for owner in cab_omission['omitted_cab_owners']:
        counts[owner]['omitted']=counts[owner]['fixed'];counts[owner]['fixed']=0
    body=mesh_object(PREFIX,fixed)
    door=mesh_object(PREFIX+'_DriverDoor',moving)
    assert body.name==body.data.name==PREFIX,'Release full-bake mesh/node names before driver export'
    assert door.name==door.data.name==PREFIX+'_DriverDoor'
    # One original rig, one fixed root and one rigid driver hinge.
    armature=bpy.data.armatures.new('VehicleSkeleton')
    rig=bpy.data.objects.new('VehicleSkeleton',armature);scene.collection.objects.link(rig)
    bpy.context.window.scene=scene
    scene.view_layers[0].objects.active=rig
    rig.select_set(True)
    with bpy.context.temp_override(scene=scene,view_layer=scene.view_layers[0],active_object=rig,object=rig,selected_objects=[rig],selected_editable_objects=[rig]):
        bpy.ops.object.mode_set(mode='EDIT')
        root=armature.edit_bones.new('VehicleRoot');root.head=(0,0,0);root.tail=(0,0,1)
        hinge=armature.edit_bones.new('CortadoDriverHinge');hinge.head=(-PIVOT_SOURCE[0]*10,-PIVOT_SOURCE[1]*10,(PIVOT_SOURCE[2]-.365)*10);hinge.tail=hinge.head+Vector((0,0,1));hinge.parent=root
        bpy.ops.object.mode_set(mode='OBJECT')
    group=door.vertex_groups.new(name='CortadoDriverHinge');group.add(list(range(len(door.data.vertices))),1,'REPLACE')
    modifier=door.modifiers.new('Rigid driver hinge','ARMATURE');modifier.object=rig
    door.parent=rig
    pose=rig.pose.bones['CortadoDriverHinge'];pose.rotation_mode='XYZ'
    for frame,angle in ((1,-70),(31,0)):
        pose.rotation_euler=(0,math.radians(angle),0);pose.keyframe_insert(data_path='rotation_euler',frame=frame)
    rig.animation_data.action.name='CortadoDriverClosing'
    scene.frame_start=1;scene.frame_end=31;scene.render.fps=30;scene.frame_set(31)

    def export(path,selected,animated):
        with bpy.context.temp_override(scene=scene,view_layer=scene.view_layers[0],active_object=selected[0],object=selected[0],selected_objects=selected,selected_editable_objects=selected):
            bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH','ARMATURE'} if animated else {'MESH'},global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',bake_space_transform=True,axis_forward='-Z',axis_up='Y',add_leaf_bones=False,bake_anim=animated,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_simplify_factor=0,bake_anim_step=1)
        normalize_native_normals(path)
        exported=next(n for n in walk(nodes(path.read_bytes())) if n[0]=='Geometry')
        ef={n:p[0] for n,p,c in exported[2] if n in ('Vertices','PolygonVertexIndex')}
        expected=fixed if not animated else moving
        exact=[];face=[];face_index=0
        for raw in ef['PolygonVertexIndex']:
            vi=raw if raw>=0 else -raw-1;face.append(ef['Vertices'][vi*3:vi*3+3])
            if raw<0:
                original=expected[face_index];assert len(face)==len(original)
                shifts=[shift for shift in range(len(face)) if all(max(abs(face[i][axis]-original[(i+shift)%len(face)]['p'][axis]) for axis in range(3))<.00001 for i in range(len(face)))]
                assert shifts,('Post-export corner mapping',face_index)
                for i in range(len(face)):exact.extend(original[(i+shifts[0])%len(face)]['n'])
                face=[];face_index+=1
        assert face_index==len(expected)
        normalize_native_normals(path,exact)
    export(OUT/'models'/(PREFIX+'.fbx'),[body],False)
    export(OUT/'models'/(PREFIX+'_DriverDoor.fbx'),[door,rig],True)
    transfer_source_faces=sorted({face for owner,face in zip(moving_owners,moving_source_faces) if face is not None and (owner.startswith('Driver transferred ') or owner.startswith('Driver sill groove'))})
    def geometry_record(obj,polys):
        data=obj.data;data.calc_loop_triangles()
        split={(tuple(c['p']),tuple(c['n']),tuple(c['uv'][0]),tuple(c['uv'][1])) for poly in polys for c in poly}
        assert len(split)<65000,(obj.name,'native split vertex limit',len(split))
        coordinates=[data_vector(c['p']) for poly in polys for c in poly]
        return dict(name=obj.name,vertices=len(data.vertices),faces=len(data.polygons),
            triangles=len(data.loop_triangles),split_vertices=len(split),discarded_degenerate=0,
            min_m=[min(p[i] for p in coordinates)/10 for i in range(3)],
            max_m=[max(p[i] for p in coordinates)/10 for i in range(3)])
    geometry_records=dict(fixed=geometry_record(body,fixed),moving=geometry_record(door,moving))
    report=dict(geometry=geometry_records,edition=EDITION,source_fbx=str(source),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),source_master_sha256=accepted_manifest['source_sha256'],source_faces=len(polygons),fixed_faces=len(fixed),moving_faces=len(moving),pivot_source_m=list(PIVOT_SOURCE),pivot_fbx=[-PIVOT_SOURCE[0]*10,(PIVOT_SOURCE[2]-.365)*10,PIVOT_SOURCE[1]*10],replaced_hardware=sorted(replaced_hardware),new_hardware=new_hardware,axis_fbx=[0,1,0],open_degrees=-70,clip='CortadoDriverClosing',seconds=1,rig='VehicleSkeleton',root_bone='VehicleRoot',hinge_bone='CortadoDriverHinge',moving_objects=sorted(moving_names),spanning_objects=sorted(spanning),partitioned_source_faces=partition,relief_source_faces=relief_source_faces,transfer_source_faces=transfer_source_faces,new_relief_faces=new_relief,relief_box_fbx=[RELIEF_LO,RELIEF_HI] if OFFSET else None,objects=counts,uv_channels=2,surface_atlas='unchanged; closed-pose contact AO follows rigid leaf',notes=['Original front-return cowl and outer sill lip transfer preserves the closed exterior; fixed inner step remains.','Original closed-pose contact AO follows the rigid leaf; no texture rebake.','One-degree staged geometry and independent native import/assembly checks are separate from native player, lock, window and reload acceptance.'])
    report.update(cab_omission)
    report['notes'].append('Decorative exterior cab seats, dashboard, instruments and steering omitted; structural cab geometry and walkable rooms unchanged.')
    (OUT/'face-owners.json').write_text(json.dumps(dict(fixed=fixed_owners,moving=moving_owners,fixed_source_faces=fixed_source_faces,moving_source_faces=moving_source_faces,source_owners=provenance)))
    (OUT/'manifest.json').write_text(json.dumps(report,indent=2)+'\n')
    print('CORTADO_DRIVER_STAGED',OUT,len(fixed),len(moving),'partitioned',len(partition),flush=True)

    return report
