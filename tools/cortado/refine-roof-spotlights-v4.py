"""Five smaller roof lamps on two feet, preserving the approved plough."""
import bpy,bmesh,json
from mathutils import Vector
s=bpy.context.scene
assert s.get('armour_roof_lights_v3') and not s.get('armour_roof_lights_v4')
assert bpy.data.filepath.endswith('Cortado_Pewter_ROOF_LIGHTS_v3.blend')
source=bpy.data.filepath
root=s.objects['Nightcap preview | 65 Cortado Nightcap']
oldcol=bpy.data.collections['Cortado v3 | Truck roof spotlights']
old=list(oldcol.objects);oldnames={o.name for o in old}
assert len(old)==65
def signature(o):
    row=[o.type,[list(r) for r in o.matrix_world],o.parent.name if o.parent else None]
    if o.type=='MESH':row += [[list(v.co) for v in o.data.vertices],[list(f.vertices) for f in o.data.polygons]]
    elif o.type=='CURVE':row += [[[list(p.co) for p in sp.points] for sp in o.data.splines]]
    n=14695981039346656037
    for b in json.dumps(row,sort_keys=True).encode():n=((n^b)*1099511628211)&0xffffffffffffffff
    return str(n)
before={o.name:signature(o) for o in root.children_recursive if o.name not in oldnames}
col=bpy.data.collections.new('Cortado v4 | Five roof lamps two supports');s.collection.children.link(col)
P='Roof lamps v4 | '
old_x=(-.94,-.564,-.188,.188,.564,.94);new_x=(-.86,-.43,0,.43,.86)
scale=.85;anchor_z=2.362
lamp_prefixes=('Lamp saddle','Lamp yoke','Lamp housing','Reflector bowl','Silver retaining ring','Lamp lens','Lens guard','Forward spotlight')
def clone(o,name):
    n=o.copy()
    if o.data is not None:n.data=o.data.copy()
    n.name=P+name;col.objects.link(n);n['assembly']='Five roof lamps on two supports';n['design_only']=True
    return n
for o in old:
    base=o.name.removeprefix('Roof lamps v3 | ')
    if base.startswith(lamp_prefixes):
        i=int(base.split()[-2] if base.startswith('Lamp yoke') else base.split()[-1])
        if i==5:continue
        n=clone(o,base)
        a=Vector((old_x[i],-2.25,anchor_z));offset=Vector((new_x[i]-old_x[i],0,0))
        if n.type=='MESH':
            inv=n.matrix_world.inverted()
            for vert in n.data.vertices:
                world=o.matrix_world@vert.co
                vert.co=inv@(a+(world-a)*scale+offset)
            for m in n.modifiers:
                if m.type=='BEVEL':m.width*=scale
        elif n.type=='LIGHT':
            n.location=a+(o.matrix_world.translation-a)*scale+offset
            n.data.shadow_soft_size*=scale
    elif base.startswith(('Roof bearing pad','Bar standoff')):
        i=int(base.split()[-1])
        if i not in (0,3):continue
        clone(o,base.rsplit(' ',1)[0]+' '+str(0 if i==0 else 1))
    else:
        n=clone(o,base)
        if base=='Continuous mounting rail':
            for vert in n.data.vertices:vert.co.x*=2.06/2.16
# Only the replaced lamp assembly is removed in this derived file.
for o in old:
    assert len(o.users_collection)==1
    bpy.data.objects.remove(o,do_unlink=True)
bpy.data.collections.remove(oldcol)
# Relieve the two small forward cab plates above the retained bumper.
relieved=[]
for side in ('Driver','Passenger'):
    o=s.objects['Armour v1 | Folded '+side+' armor panel 1']
    bottom=min(v.co.z for v in o.data.vertices);top=max(v.co.z for v in o.data.vertices)
    for vert in o.data.vertices:vert.co.z=.49+(vert.co.z-bottom)*(top-.49)/(top-bottom)
    relieved.append(o.name)
for o in root.children_recursive:
    if not o.name.startswith('Armour v1 | Body plate fixing'):continue
    if o.parent is None or o.parent.name not in ('Door concept | Driver pivot','Door concept | Passenger pivot'):continue
    pts=[o.matrix_world@Vector(v) for v in o.bound_box]
    cy=(min(v.y for v in pts)+max(v.y for v in pts))/2
    cz=(min(v.z for v in pts)+max(v.z for v in pts))/2
    if -2.62<cy<-2.35 and cz<.5:
        for vert in o.data.vertices:vert.co.z+=.105
        relieved.append(o.name)
assert len(relieved)==8
bpy.context.view_layer.update()
changed=[name for name,fp in before.items() if signature(s.objects[name])!=fp]
assert set(changed)==set(relieved),changed
lamps=[o for o in col.objects if o.name.startswith(P+'Lamp housing')]
feet=[o for o in col.objects if o.name.startswith(P+'Roof bearing pad')]
posts=[o for o in col.objects if o.name.startswith(P+'Bar standoff')]
spots=[o for o in col.objects if o.type=='LIGHT']
assert len(lamps)==5 and len(feet)==2 and len(posts)==2 and len(spots)==5
health={}
for o in list(col.objects)+[s.objects[name] for name in relieved]:
    if o.type!='MESH':continue
    bm=bmesh.new();bm.from_mesh(o.data)
    h={'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'degenerate_faces':sum(f.calc_area()<1e-10 for f in bm.faces)}
    bm.free()
    if any(h.values()):health[o.name]=h
assert not health,health
s.name='Cortado | Five smaller roof lamps v4'
s['armour_roof_lights_v4']=True;s['armour_roof_lights_source_v4']=source
s['armour_status']='BLENDER v4: five smaller lamps, two supports; tall plough visually accepted'
s['armour_plough_user_feedback']='User loves the plough; preserve its design'
s['armour_review_pending']=True
report={'source':source,'visible_lamp_count':len(lamps),'roof_support_count':len(posts),
 'lamp_size_scale':scale,'rim_diameter_m':.244*scale,'bar_width_m':2.06,
 'lamp_centres_x_m':list(new_x),'support_centres_x_m':[-.9,.9],
 'prior_objects_preserved':len(before)-len(relieved),'changed_unrelated_geometry':[],
 'cab_plate_and_fastener_relief':sorted(relieved),'cab_plate_minimum_z_m':.49,
 'plough_geometry_unchanged':True,'ladder_correction_preserved':True,
 'mesh_health_issues':health,'native_light_bindings_implemented':False,'game_exported':False,'game_deployed':False}
if not bpy.app.background:
    bpy.ops.wm.save_as_mainfile(filepath='/Users/visinescu/Zomboid/mods/RVInteriorRepair/.local/cortado-armour-study-20261027/v4/Cortado_Pewter_FIVE_ROOF_LIGHTS_v4.blend')
print('ROOF_V4 '+json.dumps(report,sort_keys=True))
