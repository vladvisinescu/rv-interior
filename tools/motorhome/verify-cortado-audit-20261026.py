"""Geometry and motion verification for the Cortado 2026-10-26 audit correction.
Run in the active corrected working file. Prints a JSON evidence record and
raises on a failed interface, malformed new solid, cargo penetration or
unexpected sampled door contact. It never saves or exports the file.
"""
import bpy,json,math,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=bpy.context.scene;s.frame_set(1);dg=bpy.context.evaluated_depsgraph_get()
def geom(n):
 e=s.objects[n].evaluated_get(dg);me=e.to_mesh();vs=[e.matrix_world@p.co for p in me.vertices];fs=[tuple(p.vertices) for p in me.polygons];b=BVHTree.FromPolygons(vs,fs);e.to_mesh_clear();return vs,b
def contacts(a,b):return len(geom(a)[1].overlap(geom(b)[1]))
def mins(a,b):
 av,ab=geom(a);bv,bb=geom(b);return min([bb.find_nearest(p)[3] for p in av]+[ab.find_nearest(p)[3] for p in bv])*1000
out={}
out['guard_joints']=[contacts('Nightcap preview | Windscreen horizontal guard'+('' if i==0 else '.'+str(i).zfill(3)),'Nightcap preview | Windscreen guard frame'+('' if i<2 else '.001')) for i in range(4)]
out['guard_anchor_seating']={}
for idx in range(4):
 n='Nightcap preview | Windscreen frame anchor'+('' if idx==0 else '.'+str(idx).zfill(3));side='Passenger' if idx<2 else 'Driver';target='Audit fix | '+side+(' upper guard roof bracket' if idx%2 else ' lower guard body plate');out['guard_anchor_seating'][n]=contacts(n,target)
out['wiper_glass_nearest_mm']={}
for half,suf in [('-1',''),('1','.001')]:
 n='Nightcap preview | Wiper rubber blade'+suf;vs,b=geom(n);g=geom('Nightcap preview | Split windshield '+half+' glass')[1];ds=[g.find_nearest(p)[3]*1000 for p in vs];out['wiper_glass_nearest_mm'][n]={'min':min(ds),'max':max(ds),'surface_contact_pairs':len(b.overlap(g))}
out['tiedown_top_gaps_mm']={}
for kind,suf,x,y in [('case','',.25,1.1),('case','.001',.25,1.38),('can','',.57,2.12),('can','.001',.83,2.12)]:
 n='Vehicle roof | Tiedown study | '+('gray case wrap' if kind=='case' else 'can wrap')+suf;vs,b=geom(n);origin=Vector((x,y,3.5));zs=[]
 for i in range(6):
  hit=b.ray_cast(origin,Vector((0,0,-1)),2)
  if hit[0] is None:break
  zs.append(hit[0].z);origin=hit[0]+Vector((0,0,-.000001))
 cargo='Vehicle roof | Loadout study | '+('Right rear case molded body' if kind=='case' else 'Utility can body'+suf);q=geom(cargo)[1].ray_cast(Vector((x,y,3.5)),Vector((0,0,-1)),2)
 out['tiedown_top_gaps_mm'][n]=(min(zs)-q[0].z)*1000
out['unintended_webbing_contacts']={}
for kind,suf,cargos in [('case','',['Right rear case molded body','Right rear case lid']),('case','.001',['Right rear case molded body','Right rear case lid']),('can','',['Utility can body','Can cap','Can carry handle']),('can','.001',['Utility can body.001','Can cap.001','Can carry handle.001'])]:
 n='Vehicle roof | Tiedown study | '+('gray case wrap' if kind=='case' else 'can wrap')+suf;out['unintended_webbing_contacts'][n]={c:contacts(n,'Vehicle roof | Loadout study | '+c) for c in cargos}
out['rear_saddles']={}
for i in [1,2]:
 n='Audit fix | Rear spare saddle rubber '+str(i);out['rear_saddles'][n]={'carcass_gap_mm':mins(n,'Nightcap preview | Rear spare Rear driver tire carcass'),'tread_gap_mm':mins(n,'Nightcap preview | Rear spare Rear driver staggered tire tread'),'carcass_intersections':contacts(n,'Nightcap preview | Rear spare Rear driver tire carcass'),'tread_intersections':contacts(n,'Nightcap preview | Rear spare Rear driver staggered tire tread')}
out['rear_lamp_clearance']={}
for i in [1,2]:
 for suffix in ['body pad','cradle riser']:
  n='Audit fix | Rear spare '+('carrier body pad' if suffix=='body pad' else suffix)+' '+str(i);out['rear_lamp_clearance'][n]=sum(contacts(n,'Nightcap preview | Rear lamp '+part+('' if k==0 else '.'+str(k).zfill(3))) for k in range(4) for part in ['bright bezel','lens'])
out['new_closed_mesh_health']={}
for o in s.objects:
 if o.name.startswith('Audit fix |') and o.type=='MESH':
  bm=bmesh.new();bm.from_mesh(o.data);bad=sum(not e.is_manifold for e in bm.edges);loose=sum(not v.link_edges for v in bm.verts);bm.free()
  if bad or loose:out['new_closed_mesh_health'][o.name]={'nonmanifold_edges':bad,'loose_vertices':loose}
out['scene_objects']=len(s.objects);out['base_mesh_vertices']=sum(len(o.data.vertices) for o in s.objects if o.type=='MESH');out['base_mesh_polygons']=sum(len(o.data.polygons) for o in s.objects if o.type=='MESH')

out['support_interfaces']={}
def required_contact(a,b):
 n=contacts(a,b);out['support_interfaces'][a+' <> '+b]=n;assert n>0,(a,b,'missing bearing contact')
for i in range(1,7):
 for j in range(3,7):required_contact('Audit fix | Rack longitudinal bearer '+str(i),'Vehicle roof | Rack study | Roof rack crossmember.'+str(j).zfill(3))
for i in [1,2]:
 for j in [1,2]:
  required_contact('Vehicle roof | Loadout study | Rear solar panel aluminum frame','Audit fix | Solar support foot '+str(i)+'-'+str(j))
  required_contact('Vehicle roof | Loadout study | Right rear case molded body','Audit fix | Case bearing pad '+str(i)+'-'+str(j))
  required_contact('Vehicle roof | Aux power study | mounting shoe','Audit fix | Aux shoe bearing pad '+str(i)+'-'+str(j))
for suffix in ['', '.001']:required_contact('Vehicle roof | Loadout study | Utility can body'+suffix,'Audit fix | Twin can carrier tray')
for i in [2,3]:required_contact('Vehicle roof | Loadout study | Rear generator mounting tray','Audit fix | Rack longitudinal bearer '+str(i))
for side in ['Driver','Passenger']:
 required_contact('Nightcap preview | '+side+' mirror arm','Audit fix | '+side+' mirror mounting boss')
 required_contact('Nightcap preview | '+side+' separate cab door','Audit fix | '+side+' mirror mounting boss')
 for i in [1,2]:
  required_contact('Nightcap preview | '+side+' separate cab door','Audit fix | '+side+' hinge '+str(i)+' formed mounting plinth')
  required_contact('Door concept | '+side+' hinge '+str(i)+' door gasket','Audit fix | '+side+' hinge '+str(i)+' formed mounting plinth')
for i in [1,2,3]:
 required_contact('Nightcap preview | Rear entry door','Audit fix | Rear hinge '+str(i)+' door mounting pad')
 required_contact('Nightcap preview | Cortado welded body shell','Audit fix | Rear hinge '+str(i)+' body mounting pad')
for i in range(4):
 required_contact('Nightcap preview | Upper side clearance lamp'+('' if i==0 else '.'+str(i).zfill(3)),'Audit fix | Clearance lamp '+str(i+1)+' roof base')
 required_contact('Nightcap preview | Crowned roof and rounded shoulders','Audit fix | Clearance lamp '+str(i+1)+' roof base')
required_contact('Vehicle roof | Solar study | sheathed output loom','Audit fix | Output loom sealed gland neck')
required_contact('Nightcap preview | Crowned roof and rounded shoulders','Audit fix | Output loom roof gland base')
required_contact('Vehicle roof | Antenna study | weatherproof lead','Audit fix | Antenna array cable gland')
required_contact('Vehicle roof | Antenna study | angular phased array housing','Audit fix | Antenna array cable gland')
out['protected_spare_wraps']={}
for suffix in ['', '.001']:
 n='Vehicle roof | Spare study | tiedown webbing'+suffix;result={c:contacts(n,'Vehicle roof | Spare study | '+c) for c in ['tire carcass','staggered tire tread','pierced steel rim']};out['protected_spare_wraps'][n]=result;assert not any(result.values())
assert all(out['guard_joints']) and all(out['guard_anchor_seating'].values())
assert all(0<=v['min']<.5 and v['max']<12.5 and v['surface_contact_pairs']>0 for v in out['wiper_glass_nearest_mm'].values())
assert all(1.5<=v<=2.5 for v in out['tiedown_top_gaps_mm'].values())
assert not any(v for checks in out['unintended_webbing_contacts'].values() for v in checks.values())
assert all(0<v['tread_gap_mm']<1 and v['tread_intersections']==0 and v['carcass_intersections']==0 for v in out['rear_saddles'].values())
assert not any(out['rear_lamp_clearance'].values())
assert not out['new_closed_mesh_health']
out['modified_mesh_health']={}
for name in ['Nightcap preview | Floor and cab sill','Door concept | Driver front return','Door concept | Passenger front return','Nightcap preview | Driver separate cab door','Nightcap preview | Passenger separate cab door']:
 bm=bmesh.new();bm.from_mesh(s.objects[name].data);health={'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'degenerate_faces':sum(f.calc_area()<1e-12 for f in bm.faces)};bm.free();out['modified_mesh_health'][name]=health;assert not any(health.values()),(name,health)
# Every moving component against every fixed geometry object; accepted interfaces are explicit.
def sweep_geom(o):
 e=o.evaluated_get(dg);me=e.to_mesh()
 if not me or not len(me.polygons):
  if me:e.to_mesh_clear()
  return None
 vs=[e.matrix_world@p.co for p in me.vertices];fs=[tuple(p.vertices) for p in me.polygons];bounds=([min(p[i] for p in vs) for i in range(3)],[max(p[i] for p in vs) for i in range(3)]);b=BVHTree.FromPolygons(vs,fs);e.to_mesh_clear();return bounds,b
pivots={side:s.objects['Door concept | '+side+' pivot'] for side in ['Driver','Passenger','Rear']}
allmoving={o for p in pivots.values() for o in p.children_recursive}
fixed=[o for o in s.objects if o.type in {'MESH','CURVE','FONT'} and o not in allmoving and not o.hide_get() and 'Studio ground' not in o.name]
cache={o.name:sweep_geom(o) for o in fixed};angles=sorted(set(range(71))|{.25,.5,.75,1.5,2.5});out['door_sweep']={}
try:
 for side,pivot in pivots.items():
  moving=[o for o in pivot.children_recursive if o.type in {'MESH','CURVE','FONT'}];unexpected=[];accepted=0
  for angle in angles:
   pivot.rotation_euler.z=math.radians(angle*(1 if side=='Passenger' else -1));bpy.context.view_layer.update();dg.update()
   for o in moving:
    a=sweep_geom(o)
    if a is None:continue
    for name,b in cache.items():
     if b is None or not all(a[0][0][i]<=b[0][1][i] and b[0][0][i]<=a[0][1][i] for i in range(3)):continue
     n=len(a[1].overlap(b[1]))
     if not n:continue
     hinge=any(o.name.startswith('Door concept | '+side+' hinge '+str(i)+' ') and name.startswith('Door concept | '+side+' hinge '+str(i)+' ') for i in [1,2,3])
     gasket=(angle==0 and name=='Door concept | '+side+' inner perimeter seal' and o.name in ['Nightcap preview | '+side+' separate cab door','Door concept | '+side+' metal sill - moving'])
     if hinge or gasket:accepted+=1
     else:unexpected.append({'angle':angle,'moving':o.name,'fixed':name,'face_pairs':n})
  out['door_sweep'][side]={'moving_objects':len(moving),'fixed_objects':len(fixed),'angle_samples':len(angles),'unexpected_contacts':unexpected,'accepted_interface_samples':accepted}
  s.frame_set(2);s.frame_set(1);bpy.context.view_layer.update();dg.update()
finally:s.frame_set(2);s.frame_set(1);bpy.context.view_layer.update()
assert all(not result['unexpected_contacts'] for result in out['door_sweep'].values()),out['door_sweep']
out['status']='PASS — Blender source checks only; user visual review and native integration remain separate'
print(json.dumps(out))

