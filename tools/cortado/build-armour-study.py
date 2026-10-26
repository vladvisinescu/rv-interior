import bpy, bmesh, math, json
from mathutils import Vector, Matrix
s=bpy.context.scene
root=s.objects['Nightcap preview | 65 Cortado Nightcap']
PREFIX='Armour v1 | '
def signature(o):
    row=[o.type,[list(r) for r in o.matrix_world],o.parent.name if o.parent else None]
    if o.type=='MESH':
        row += [[list(v.co) for v in o.data.vertices],[list(f.vertices) for f in o.data.polygons]]
    elif o.type=='CURVE':
        row += [[[list(p.co) for p in sp.points] for sp in o.data.splines]]
    digest=14695981039346656037
    for byte in json.dumps(row,sort_keys=True).encode():
        digest=((digest ^ byte)*1099511628211)&0xffffffffffffffff
    return str(digest)
if 'armour_baseline_signatures' not in s:
    s['armour_baseline_signatures']=json.dumps({o.name:signature(o) for o in root.children_recursive})
    s['armour_source_file']='Cortado_Pewter_REVIEW_20261026.blend'
    s['armour_status']='Blender design study; awaiting visual review; no game export'
def collection(name):
    c=bpy.data.collections.get(PREFIX+name)
    if c is None:
        c=bpy.data.collections.new(PREFIX+name);s.collection.children.link(c)
    return c
def material(name,color,metal=.4,rough=.6):
    m=bpy.data.materials.get(PREFIX+name)
    if m is None:
        m=bpy.data.materials.new(PREFIX+name);m.use_nodes=True
        bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        bs.inputs['Base Color'].default_value=(*color,1)
        bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough
        m.diffuse_color=(*color,1)
    return m
steel=material('Graphite armour',(.075,.085,.092),.55,.66)
edge=material('Wear steel',(.23,.25,.27),.75,.48)
dark=material('Recess and brackets',(.028,.034,.039),.55,.7)
boltmat=material('Zinc fasteners',(.34,.35,.34),.75,.48)
paint=material('Pewter armour edges',(.24,.255,.26),.35,.65)
def mesh(name,verts,faces,mat,col,parent=root,bevel=0):
    me=bpy.data.meshes.new(PREFIX+name);me.from_pydata(verts,[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    o=bpy.data.objects.new(PREFIX+name,me);col.objects.link(o)
    o.parent=parent;o.matrix_parent_inverse=parent.matrix_world.inverted()
    me.materials.append(mat)
    if bevel:
        mod=o.modifiers.new('Manufactured edge','BEVEL');mod.width=bevel;mod.segments=2
    o['assembly']=col.name;o['design_only']=True
    return o
def box(name,center,size,mat,col,parent=root,bevel=.004):
    cx,cy,cz=center;dx,dy,dz=[v/2 for v in size]
    v=[(cx+x*dx,cy+y*dy,cz+z*dz) for x,y,z in [(-1,-1,-1),(-1,-1,1),(-1,1,-1),(-1,1,1),(1,-1,-1),(1,-1,1),(1,1,-1),(1,1,1)]]
    return mesh(name,v,[(0,4,6,2),(1,3,7,5),(0,1,5,4),(2,6,7,3),(0,2,3,1),(4,5,7,6)],mat,col,parent,bevel)
def beam(name,a,b,width,depth,mat,col,parent=root):
    a=Vector(a);b=Vector(b);axis=(b-a).normalized()
    ref=Vector((0,0,1)) if abs(axis.z)<.9 else Vector((1,0,0))
    x=axis.cross(ref).normalized()*width/2;y=axis.cross(x).normalized()*depth/2
    vs=[tuple(p+sx*x+sy*y) for p in (a,b) for sx,sy in [(-1,-1),(-1,1),(1,1),(1,-1)]]
    return mesh(name,vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat,col,parent,.003)
def bolt(name,center,axis,radius,col,parent=root):
    axis=Vector(axis).normalized();ref=Vector((0,0,1)) if abs(axis.z)<.9 else Vector((1,0,0))
    u=axis.cross(ref).normalized();v=axis.cross(u).normalized();c=Vector(center)
    verts=[tuple(c+axis*d+(u*math.cos(i*math.tau/6)+v*math.sin(i*math.tau/6))*radius) for d in (-.003,.009) for i in range(6)]
    faces=[tuple(range(5,-1,-1)),tuple(range(6,12))]+[(i,(i+1)%6,(i+1)%6+6,i+6) for i in range(6)]
    return mesh(name,verts,faces,boltmat,col,parent,.001)
def hide_original(o):
    o.hide_render=True;o.hide_set(True);o['armour_study_replaced']=True
def blade_y(x,z):
    # Shallow V in plan; rolled, concave snowplough cross-section.
    profile=[(.265,-3.42),(.34,-3.39),(.43,-3.29),(.55,-3.245),(.66,-3.26),(.77,-3.325)]
    return profile
def build_plough():
    col=collection('01 Snowplough assembly')
    assert not col.objects, 'Plough already exists'
    profile=blade_y(0,0);xs=[-1.30,-.98,-.65,-.32,0,.32,.65,.98,1.30]
    verts=[]
    for layer in (0,.018):
        for x in xs:
            sweep=.23*abs(x)/1.3
            for z,y in profile:verts.append((x,y+sweep+layer,z))
    nx=len(xs);nz=len(profile);offset=nx*nz;faces=[]
    for i in range(nx-1):
        for j in range(nz-1):
            a=i*nz+j;b=a+nz
            faces += [(a,b,b+1,a+1),(a+offset,a+1+offset,b+1+offset,b+offset)]
    for i in range(nx-1):
        a=i*nz;b=a+nz
        faces += [(a,a+offset,b+offset,b),(a+nz-1,b+nz-1,b+nz-1+offset,a+nz-1+offset)]
    for i in (0,nx-1):
        for j in range(nz-1):
            a=i*nz+j;faces.append((a,a+1,a+1+offset,a+offset))
    mesh('Curved shallow V blade',verts,faces,steel,col,bevel=.004)
    for side in (-1,1):
        # Solid end cap, following the blade profile rather than a floating box.
        shape=[(y+.23,z) for z,y in profile]+[(-2.96,.70),(-3.04,.32)]
        vs=[(side*(1.30+d),y,z) for d in (0,.014) for y,z in shape];n=len(shape)
        fs=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        mesh(('Left' if side>0 else 'Right')+' blade end plate',vs,fs,paint,col,bevel=.004)
        beam('Replaceable wear edge '+str(side),(side*.025,-3.426,.29),(side*1.30,-3.196,.29),.065,.035,edge,col)
        beam('Rolled upper rail '+str(side),(0,-3.325,.768),(side*1.3,-3.095,.768),.045,.045,paint,col)
        for i,x in enumerate((.18,.44,.70,.96,1.20)):
            bolt('Wear edge fastener '+str(side)+' '+str(i),(side*x,-3.478+.23*x/1.3,.29),(0,-1,0),.016,col)
        x=side*.73
        beam('Chassis extension '+str(side),(x,-2.16,.30),(x,-3.11,.35),.09,.09,dark,col)
        beam('Upper diagonal brace '+str(side),(x,-2.34,.34),(x,-3.06,.65),.06,.065,paint,col)
        beam('Blade mount upright '+str(side),(x,-3.06,.34),(x,-3.03,.67),.09,.06,dark,col)
        box('Pinned mounting lug '+str(side),(x,-3.035,.48),(.16,.04,.18),steel,col)
        bolt('Mount pin '+str(side),(x,-3.004,.48),(0,1,0),.031,col)
    for i,x in enumerate((-.98,-.49,0,.49,.98)):
        ys=.23*abs(x)/1.3;n=len(profile)
        vs=[(x+dx,y+ys+offset,z) for dx in (-.0225,.0225) for offset in (.019,.10) for z,y in profile]
        perimeter=list(range(n))+list(range(2*n-1,n-1,-1))
        fs=[tuple(reversed(perimeter)),tuple(j+2*n for j in perimeter)]
        fs += [(perimeter[j],perimeter[(j+1)%(2*n)],perimeter[(j+1)%(2*n)]+2*n,perimeter[j]+2*n) for j in range(2*n)]
        mesh('Rear blade formed rib '+str(i),vs,fs,paint,col,bevel=.001)
    beam('Central spine',(0,-3.43,.31),(0,-3.335,.75),.045,.035,paint,col)
    # Blade is removable for winch service; existing winch and bumper are retained behind it.
    s['armour_plough_width_m']=2.628;s['armour_plough_top_m']=.790
    s['armour_plough_service']='Pull-pin blade removal exposes retained winch; recovery access needs later fit review'
def bounds(o):
    vs=[o.matrix_world@Vector(v) for v in o.bound_box]
    return [min(v[i] for v in vs) for i in range(3)],[max(v[i] for v in vs) for i in range(3)]
def build_guards():
    col=collection('02 Coarse guards and vents')
    assert not col.objects, 'Guards already exist'
    old=list(root.children_recursive)
    for o in old:
        if any(k in o.name for k in ('Shutter vertical wire','Shutter horizontal wire','Rear guard vertical mesh','Rear guard horizontal mesh','Radiator vertical mesh','Radiator horizontal mesh')):
            hide_original(o)
    for side in (-1,1):
        x=side*1.267
        # Broad louvres, three rows instead of a 3.4 mm wire lattice.
        for i,z in enumerate((1.665,1.80,1.935)):
            box('Living louvre '+str(side)+' '+str(i),(x,-.02,z),(.045,2.11,.040),steel,col)
        for i,y in enumerate((-.72,0,.72)):
            box('Living vertical rib '+str(side)+' '+str(i),(side*1.292,y,1.79),(.025,.035,.365),paint,col)
            for z in (1.64,1.96):bolt('Living guard fixing '+str(side)+' '+str(i)+' '+str(z),(side*1.31,y,z),(side,0,0),.012,col)
        # Folded plate on the lower half of the existing opening.
        box('Living lower armour '+str(side),(side*1.269,-.02,1.45),(.035,2.11,.30),steel,col)
        for y in (-1.00,-.5,0,.5,1.0):
            for z in (1.33,1.57):
                bolt('Living plate fixing '+str(side)+' '+str(y)+' '+str(z),(side*1.292,y-.02,z),(side,0,0),.010,col)
    for o in old:
        if 'Living shutter lower plate' in o.name:hide_original(o)
    rear=s.objects['Door concept | Rear pivot']
    for i,z in enumerate((1.68,1.81,1.95)):
        box('Rear window louvre '+str(i),(-.23,2.787,z),(.48,.04,.035),steel,col,rear)
    box('Rear window centre rib',(-.23,2.813,1.80),(.03,.025,.34),paint,col,rear)
    for i,x in enumerate((-.42,-.28,-.14,0,.14,.28,.42)):
        box('Radiator coarse vertical '+str(i),(x,-2.696,.68),(.028,.028,.34),dark,col)
    for z in (.52,.84):box('Radiator perimeter '+str(z),(0,-2.697,z),(.90,.03,.027),steel,col)
    # Thicken existing swept frames without changing their authored path or ownership.
    for o in old:
        if o.type=='CURVE' and any(k in o.name for k in ('Windscreen horizontal guard','Windscreen guard frame','Headlamp protective hoop','Headlamp guard crossbar','Living shutter outer frame','Rear door window guard')):
            n=o.copy();n.data=o.data.copy();n.name=PREFIX+o.name.split(' | ')[-1];col.objects.link(n)
            n.data.bevel_depth=max(o.data.bevel_depth, .014 if 'Windscreen' in o.name else .012)
            n.data.materials.clear();n.data.materials.append(steel)
            n.hide_render=False;n.hide_set(False);n['assembly']=col.name;n['design_only']=True
            hide_original(o)
    # Coarsen other repeating ventilation details without sealing functional openings.
    for token,count,axis in [('Passenger service louver',6,2),('HVAC front cooling louver',7,0),('Nightcap vent | angled louver',4,1)]:
        objs=[o for o in old if token in o.name]
        for o in objs:hide_original(o)
        lo=[min(bounds(o)[0][i] for o in objs) for i in range(3)]
        hi=[max(bounds(o)[1][i] for o in objs) for i in range(3)]
        for i in range(count):
            cen=[(lo[j]+hi[j])/2 for j in range(3)];size=[hi[j]-lo[j] for j in range(3)]
            cen[axis]=lo[axis]+(i+.5)*(hi[axis]-lo[axis])/count
            size[axis]=min(.04,(hi[axis]-lo[axis])/count*.48)
            size=[max(v,.014) for v in size]
            box('Coarse vent '+token+' '+str(i),cen,size,dark,col,objs[0].parent,bevel=.002)
def build_plates():
    col=collection('03 Folded body armour')
    assert not col.objects, 'Body armour already exists'
    old=list(root.children_recursive)
    for o in old:
        if any(k in o.name for k in ('Driver armor panel','Passenger armor panel')):
            lo,hi=bounds(o);side=1 if (lo[0]+hi[0])>0 else -1
            ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh()
            points=[o.matrix_world@v.co for v in me.vertices]
            inn=min(abs(v.x) for v in points);out=max(abs(v.x) for v in points)
            vs=[(side*(1.2254+(abs(v.x)-inn)/max(out-inn,.0001)*.018),v.y,v.z) for v in points]
            fs=[tuple(f.vertices) for f in me.polygons]
            mesh('Folded '+o.name.split(' | ')[-1],vs,fs,steel,col,o.parent,bevel=0)
            ev.to_mesh_clear();hide_original(o)
            beam('Panel upper return '+o.name.split(' | ')[-1],(side*1.235,lo[1]+.012,.885),(side*1.235,hi[1]-.012,.885),.055,.035,paint,col,o.parent)
            # Standoff mounting blocks sit behind, clear of the retained door seams.
            y=(lo[1]+hi[1])/2
            box('Panel bearing '+o.name.split(' | ')[-1],(side*1.208,y,.84),(.035,.07,.075),dark,col,o.parent,.003)
        elif 'Armor upper return' in o.name:hide_original(o)
        elif 'Armor countersunk bolt' in o.name:
            lo,hi=bounds(o);side=1 if (lo[0]+hi[0])>0 else -1
            bolt('Body plate fixing '+o.name.split(' | ')[-1],(side*1.252,(lo[1]+hi[1])/2,(lo[2]+hi[2])/2),(side,0,0),.012,col,o.parent)
            hide_original(o)
    # Rear door remains independent of the static side plates.
    rear=s.objects['Door concept | Rear pivot']
    for o in old:
        if o.name=='Nightcap preview | Rear door lower armor':
            hide_original(o)
            box('Rear door reinforced lower plate',(-.23,2.736,.64),(.69,.030,.36),steel,col,rear)
            for x in (-.53,.07):
                for z in (.49,.79):bolt('Rear door plate fixing '+str(x)+' '+str(z),(x,2.758,z),(0,1,0),.013,col,rear)
def run(phase):
    if phase in ('plough','all'):build_plough()
    if phase in ('guards','all'):build_guards()
    if phase in ('plates','all'):build_plates()
    s['armour_build_phase']=phase
    bpy.context.view_layer.update()
    print('ARMOUR_PHASE',phase,'new_objects',sum(o.name.startswith(PREFIX) for o in s.objects))
run(s.get('armour_requested_phase','all'))
