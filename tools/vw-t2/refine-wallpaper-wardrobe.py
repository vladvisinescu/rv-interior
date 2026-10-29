"""Dress the original 62 zombies, then duplicate that exact set to 124.
Background Blender EXPANDED.blend --python THIS -- FRESH_OUTPUT ACTOR_JSON
Private local artwork. Read-only game/mod assets, packed into the derived scene.
"""
from pathlib import Path
from collections import Counter
import bpy,json,random,math,sys,hashlib
from mathutils import Vector
out,actorfile=map(lambda s:Path(s).resolve(),sys.argv[sys.argv.index('--')+1:]);assert not out.exists();out.mkdir()
s=bpy.context.scene;random.seed(3129);s.frame_set(51)
van=[o for o in s.objects if o.type=='MESH' and o.name.startswith('T2_')]
def fingerprint():return hashlib.sha256(repr([(o.name,[tuple(v.co) for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],[m.name for m in o.data.materials]) for o in sorted(van,key=lambda o:o.name)]).encode()).hexdigest()
original_fingerprint=fingerprint();source_path=bpy.data.filepath
media=Path('/Users/visinescu/Applications/PZ Testing/Game/PZ Testing.app/Contents/Java/media');mods=Path('/Users/visinescu/Applications/PZ Testing/UserData/mods')
vfe=mods/'Workshop_3783094058_Vanilla Outfits Expanded/42/media';az=mods/'Workshop_2335368829_Authentic Z - Current/42/media';used=[]
raw=json.loads(actorfile.read_text())['assets'];lookup={}
for row in raw:
 key=(row['file'],row['clip'],row['pose'])
 if key not in lookup or len(row['vertices'])>len(lookup[key]['vertices']):lookup[key]=row

def image(path,data=False):
 i=bpy.data.images.load(str(path),check_existing=True)
 if data:i.colorspace_settings.name='Non-Color'
 i.pack();used.append(str(path));return i
blood=image(media/'textures/BloodTextures/BloodOverlay.png',True)
def nodes(m):return m.node_tree.nodes,m.node_tree.links,next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def stain(n,l,socket,amount):
 t=n.new('ShaderNodeTexImage');t.image=blood;sep=n.new('ShaderNodeSeparateColor');l.new(t.outputs['Color'],sep.inputs[0]);mul=n.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=amount*2.8;l.new(sep.outputs['Red'],mul.inputs[0]);mix=n.new('ShaderNodeMixRGB');mix.blend_type='MIX';mix.use_clamp=True;l.new(mul.outputs[0],mix.inputs[0]);l.new(socket,mix.inputs[1]);mix.inputs[2].default_value=(.15,.009,.006,1);return mix.outputs[0]
def textile(name,path,tint,seed):
 m=bpy.data.materials.new(name);m.use_nodes=True;n,l,b=nodes(m);t=n.new('ShaderNodeTexImage');t.image=image(path)
 col=n.new('ShaderNodeMixRGB');col.blend_type='MULTIPLY';col.inputs[0].default_value=1;l.new(t.outputs['Color'],col.inputs[1]);col.inputs[2].default_value=(*tint,1);l.new(stain(n,l,col.outputs[0],.8 if seed%5 else .25),b.inputs['Base Color']);b.inputs['Roughness'].default_value=.9
 coord=n.new('ShaderNodeTexCoord');stretch=n.new('ShaderNodeVectorMath');stretch.operation='MULTIPLY';stretch.inputs[1].default_value=(1.5,1,4);l.new(coord.outputs['Object'],stretch.inputs[0]);noise=n.new('ShaderNodeTexNoise');noise.noise_dimensions='4D';noise.inputs['Scale'].default_value=9;noise.inputs['W'].default_value=seed*.73;l.new(stretch.outputs[0],noise.inputs['Vector']);cut=n.new('ShaderNodeMath');cut.operation='LESS_THAN';cut.inputs[1].default_value=.72;l.new(noise.outputs['Fac'],cut.inputs[0]);mul=n.new('ShaderNodeMath');mul.operation='MULTIPLY';l.new(t.outputs['Alpha'],mul.inputs[0]);l.new(cut.outputs[0],mul.inputs[1]);l.new(mul.outputs[0],b.inputs['Alpha']);return m
shirts=[az/'textures/Clothes/Shirt_Tshirt_Textures'/n for n in ['Shirt_FormalShortSleeveBlue.png','Shirt_FormalShortSleeveRed.png','Shirt_FormalShortSleeveBlack.png']]
denim=[vfe/'textures/Clothes/Trousers'/n for n in ['Trousers_Denim_Ripped.png','Trousers_DenimLight_Ripped.png','Trousers_DenimDark_Ripped.png']]
def painted_skin(base,idx,with_shirt):
 m=base.copy();m.name=f'Wardrobe {idx:02} | VFE ripped denim'+(' + Authentic Z shirt' if with_shirt else '');n,l,b=nodes(m);color=b.inputs['Base Color'].links[0].from_socket
 for path in ([denim[idx%3]]+([shirts[(idx//6)%3]] if with_shirt else [])):
  t=n.new('ShaderNodeTexImage');t.image=image(path);mix=n.new('ShaderNodeMixRGB');l.new(t.outputs['Alpha'],mix.inputs[0]);l.new(color,mix.inputs[1]);l.new(t.outputs['Color'],mix.inputs[2]);color=mix.outputs[0]
 l.new(stain(n,l,color,.75 if idx%5 else .2),b.inputs['Base Color']);b.inputs['Roughness'].default_value=.9;return m
styles=[('Authentic Z shirt + VFE ripped jeans',None),('Hoodie','Bob_HoodieDown'),('Knit jumper','Bob_Jumper'),('Long coat','Bob_JacketLong'),('Suit jacket','Bob_SuitJacket'),('Civilian / military jacket','Bob_Jacket')]
tex={'Bob_HoodieDown':'Clothes/Hoodie/HoodieDOWN_White.png','Bob_Jumper':'Clothes/Jumper/Jumper_Roundneck.png','Bob_JacketLong':'Clothes/LongCoat/LongCoat_Brown.png','Bob_SuitJacket':'Clothes/SuitJacket/SuitJacketWhite.png','Bob_Jacket':'Clothes/Jacket/Jacket_White.png'}
palette=[(.36,.44,.40),(.22,.27,.37),(.48,.43,.34),(.32,.23,.20),(.54,.54,.50),(.22,.26,.23)]
roots=sorted([o for o in s.objects if o.type=='EMPTY' and o.name.startswith('Zombie ')],key=lambda o:int(o.name.split()[1]));assert len(roots)==62
records=[]
for idx,root in enumerate(roots):
 oldbody=next(o for o in root.children if o.type=='MESH' and 'Body' in o.name);base_skin=oldbody.data.materials[0];isfemale='FemaleBody' in oldbody.name
 clip=root.name.split(' | ')[1];phase=int(root.name.rsplit(' ',1)[1]);basepath='Skinned/FemaleBody.x' if isfemale else 'Skinned/MaleBody.x';r=lookup[(basepath,clip,phase)];vs=r['vertices'];offset=[(min(v[0] for v in vs)+max(v[0] for v in vs))/2,min(v[1] for v in vs),(min(v[2] for v in vs)+max(v[2] for v in vs))/2]
 # Recover the scale used by the existing posed body, rather than guessing from stature.
 scale=(max(v.co.z for v in oldbody.data.vertices)-min(v.co.z for v in oldbody.data.vertices))/(max(v[1] for v in vs)-min(v[1] for v in vs))
 for child in list(root.children):bpy.data.objects.remove(child,do_unlink=True)
 style,top=styles[idx%6];tint=palette[(idx//6)%6];bodymat=painted_skin(base_skin,idx,idx%6==0) if idx%6 in (0,1,2) else base_skin
 pieces=[(basepath,bodymat),('Skinned/Clothes/M_ShoesFancy.x',bpy.data.materials['PZ shoes | dull dark leather'])]
 if top:
  topmat=textile(f'Wardrobe {idx:02} | {style}',media/'textures'/tex[top],tint,idx);pieces.append(('Skinned/Clothes/'+top+'.x',topmat))
 if idx%6 in (3,4,5):
  path='Skinned/Clothes/Bob_SuitTrousers.x' if idx%6 in (3,4) else 'Skinned/Clothes/Bob_Trousers.x';texturepath='Clothes/SuitTrousers/SuitTrousersMesh_White.png' if idx%6 in (3,4) else 'Clothes/Trousers_Mesh/Trousers_CamoGreen.png';pm=textile(f'Wardrobe {idx:02} | trousers',media/'textures'/texturepath,tint,idx+80);pieces.append((path,pm))
 if idx%3:pieces.append(('Skinned/Hair/M_Hair_Short.x',bpy.data.materials['PZ hair | dark']))
 for path,material in pieces:
  r=lookup[(path,clip,phase)];me=bpy.data.meshes.new(f'Wardrobe {idx:02} | '+Path(path).stem);me.from_pydata([((a-offset[0])*scale,-(c-offset[2])*scale,(b-offset[1])*scale) for a,b,c in r['vertices']],[],r['faces']);me.update();uv=me.uv_layers.new(name='PZ UV')
  for poly in me.polygons:
   poly.use_smooth=True
   for li in poly.loop_indices:uv.data[li].uv=r['uv'][me.loops[li].vertex_index]
  obj=bpy.data.objects.new(f'Zombie {idx+1:02} | '+Path(path).stem,me);s.collection.objects.link(obj);obj.parent=root;me.materials.append(material)
 root['outfit_style']=style;root['outfit_number']=idx+1;records.append(dict(zombie=idx+1,style=style,clip=clip,phase=phase,bloody=idx%5!=0))
# Copy the completed set exactly. Paired meshes/materials are shared, not reassigned.
occupied=[Vector((r.location.x,r.location.y)) for r in roots];copies=[];links=0
for idx,root in enumerate(roots):
 for attempt in range(10000):
  x=random.uniform(-2.9,3.4);y=random.uniform(-8.5,29)
  if abs(x)<1.4 and -2.9<y<3.0:continue
  p=Vector((x,y))
  if any((p-q).length<.68 for q in occupied):continue
  break
 else:raise RuntimeError('No collision-free crowd position')
 occupied.append(p);copy=root.copy();copy.name=f'Zombie {idx+63:03} | copy of {idx+1:02}';s.collection.objects.link(copy);copy.location=(x,y,.025);copy.rotation_euler[2]=math.atan2(-y,-x)+math.pi/2+random.uniform(-.5,.5);copy['copy_of']=root.name
 for child in list(root.children):
  duplicate=child.copy();duplicate.data=child.data;duplicate.parent=copy;duplicate.name=f'Zombie {idx+63:03} | '+child.name.split(' | ',1)[1];s.collection.objects.link(duplicate)
  assert duplicate.data is child.data;assert list(duplicate.data.materials)==list(child.data.materials);links+=1
 copies.append(dict(zombie=idx+63,copy_of=idx+1,position=[x,y],same_geometry_materials_pose=True))
assert len(copies)==len(roots)==62;assert fingerprint()==original_fingerprint
s['zombie_count']=124;s['initial_outfit_count']=62;s['wardrobe_rule']='Dress initial 62, then duplicate each exactly; change only copy positions/rotations'
s.cycles.samples=72;s.render.resolution_percentage=45
bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
for i in bpy.data.images:
 if i.source=='FILE' and not i.packed_file:i.pack()
(out/'wardrobe-manifest.json').write_text(json.dumps(dict(source=source_path,protected_van_fingerprint=original_fingerprint,van_unchanged=fingerprint()==original_fingerprint,initial_zombies=62,total_zombies=124,linked_child_copies=links,all_copies_preserve_outfits_and_poses=True,styles=dict(Counter(r['style'] for r in records)),initial_set=records,copies=copies,mod_sources=['Vanilla Outfits Expanded','Authentic Z'],read_only_texture_sources=sorted(set(used)),game_testing=False),indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'T2_Distant_Moon_Crowd.blend'));s.render.filepath=str(out/'preview.png');bpy.ops.render.render(write_still=True);print('DRESSED_DOUBLE_CROWD_READY',out,flush=True)
