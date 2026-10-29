"""Expand the private wallpaper into a complete night street photograph.
Background Blender PREVIOUS_WALLPAPER.blend --python THIS -- FRESH_OUTPUT ACTOR_JSON
No writes to the game, approved van, or earlier wallpaper. All sky is procedural.
"""
from pathlib import Path
from collections import Counter
import bpy,math,random,json,sys,hashlib
from mathutils import Vector
out,actorfile=map(lambda s:Path(s).resolve(),sys.argv[sys.argv.index('--')+1:]);assert not out.exists();out.mkdir()
s=bpy.context.scene;s.frame_set(51);s.view_layers[0].update();random.seed(3029)
source_path=bpy.data.filepath
van=[o for o in s.objects if o.type=='MESH' and o.name.startswith('T2_')]
def fingerprint():
 return hashlib.sha256(repr([(o.name,[tuple(v.co) for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],tuple(tuple(r) for r in o.matrix_world),[m.name for m in o.data.materials]) for o in sorted(van,key=lambda o:o.name)]).encode()).hexdigest()
source_fingerprint=fingerprint();assert len(van)==20
# Keep only the protected van/rack assemblies and the first streetlight.
for o in list(s.objects):
 if o.name.startswith(('Zombie ','Street |','Curb |','Pavement |','Road |')):bpy.data.objects.remove(o,do_unlink=True)
s.name='T2 | Distant moon | Full street';s.render.film_transparent=False
s.cycles.samples=64;s.cycles.use_denoising=True;s.cycles.volume_bounces=2;s.cycles.max_bounces=8
s.render.resolution_percentage=45;s.view_settings.exposure=1.15
media=Path('/Users/visinescu/Applications/PZ Testing/Game/PZ Testing.app/Contents/Java/media');used=[]
def mat(name,color,metal=0,rough=.8):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(*color,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough;return m
def cube(name,loc,size,m,bev=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if bev:
  a=o.modifiers.new('Worn edge','BEVEL');a.width=bev;a.segments=2;o.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL')
 return o
def pipe(name,pts,r,m):
 c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=2;p=c.splines.new('POLY');p.points.add(len(pts)-1)
 for item,co in zip(p.points,pts):item.co=(*co,1)
 o=bpy.data.objects.new(name,c);s.collection.objects.link(o);c.materials.append(m);return o
def texture(name,relative):
 m=mat(name,(.2,.2,.2));n=m.node_tree.nodes;l=m.node_tree.links;t=n.new('ShaderNodeTexImage');p=media/relative;t.image=bpy.data.images.load(str(p),check_existing=True);t.image.pack();used.append(str(p));b=next(n for n in n if n.type=='BSDF_PRINCIPLED');l.new(t.outputs['Color'],b.inputs['Base Color']);l.new(t.outputs['Alpha'],b.inputs['Alpha']);return m
# Continuous road/pavement replace the original fading diorama island.
roadmat=bpy.data.materials['Road | dark damp aggregate'].copy();roadmat.name='Road | continuous damp asphalt'
n=roadmat.node_tree.nodes;l=roadmat.node_tree.links;b=next(n for n in n if n.type=='BSDF_PRINCIPLED');output=next(n for n in n if n.type=='OUTPUT_MATERIAL');l.new(b.outputs[0],output.inputs['Surface'])
cube('Street | full continuous road',(0,30,-.045),(2000,3000,.06),roadmat)
curb=bpy.data.materials['Concrete | wet curb'];stripe=bpy.data.materials['Paint | worn road marks'];steel=bpy.data.materials['Lamp | old dark steel']
for x in (-3.75,3.75):
 cube('Pavement | continuous sidewalk',(x+(.62 if x>0 else -.62),25,.02),(1.25,130,.12),curb,.025)
 for y in range(-15,51):cube('Curb | jointed stones',(x,y,.07),(.21,.975,.18),curb,.018)
for y in range(-18,70,3):cube('Road | faded center dashes',(-2.25,y,.001),(.085,1.25,.004),stripe,.005)
# Gentle fine surface cracking around the hero, rather than high-contrast clutter.
crack=mat('Road | narrow weathering cracks',(.009,.011,.014))
for k in range(30):
 x=random.uniform(-3.4,3.4);y=random.uniform(-8,20)
 if abs(x)<1.1 and abs(y)<2.4:continue
 pts=[(x,y,.002)]
 for j in range(random.randint(2,5)):pts.append((pts[-1][0]+random.uniform(-.2,.2),pts[-1][1]+random.uniform(.1,.32),.002))
 pipe('Road | hairline crack',pts,.003,crack)
# Two modest houses with actual siding, gabled roofs, porches, fence and hedges.
trim=mat('House | aged pale trim',(.36,.37,.33));glass=mat('House | unlit blue window glass',(.018,.036,.053),.2,.2)
roofmat=mat('House | dark asphalt shingles',(.035,.042,.049),0,.95);gutter=mat('House | old gutter',(.09,.11,.12),.45,.6)
fence=mat('Fence | weathered painted wood',(.27,.30,.27),0,.94);earth=mat('Yard | damp soil and grass',(.026,.043,.025),0,.98)
foliage=mat('Hedges | deep wet green',(.025,.065,.031),0,.9)
# Fine procedural leaf/siding roughness reads under the wider pools of streetlight.
for m,scale,dist in [(foliage,24,.12),(roofmat,85,.015),(fence,12,.025)]:
 n=m.node_tree.nodes;l=m.node_tree.links;b=next(n for n in n if n.type=='BSDF_PRINCIPLED');t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=scale;bb=n.new('ShaderNodeBump');bb.inputs['Strength'].default_value=.4;bb.inputs['Distance'].default_value=dist;l.new(t.outputs['Fac'],bb.inputs['Height']);l.new(bb.outputs[0],b.inputs['Normal'])
houses=[]
def house(cx,cy,tone,index):
 prefix=f'House {index} | ';wall=mat(prefix+'painted siding',tone);side=-1 if cx>0 else 1;front=cx+side*2.35
 cube(prefix+'foundation',(cx,cy,.14),(4.9,6.6,.28),curb,.04)
 cube(prefix+'wall volume',(cx,cy,1.8),(4.7,6.4,3.2),wall,.02)
 # Roof ridge runs along the street; both pitched slopes are proper geometry.
 for sign in (-1,1):
  # ridge (cx, z4.8), eave (cx +/-2.7, z3.4)
  verts=[(cx,cy-3.55,4.85),(cx,cy+3.55,4.85),(cx+sign*2.7,cy+3.55,3.35),(cx+sign*2.7,cy-3.55,3.35)]
  me=bpy.data.meshes.new(prefix+'roof pitch');me.from_pydata(verts,[],[(0,1,2,3)]);me.update();o=bpy.data.objects.new(prefix+'roof pitch',me);s.collection.objects.link(o);me.materials.append(roofmat);a=o.modifiers.new('Roof thickness','SOLIDIFY');a.thickness=.10
 for yy in (cy-3.201,cy+3.201):
  me=bpy.data.meshes.new(prefix+'gable');me.from_pydata([(cx-2.35,yy,3.4),(cx+2.35,yy,3.4),(cx,yy,4.7)],[],[(0,1,2)]);me.update();o=bpy.data.objects.new(prefix+'gable',me);s.collection.objects.link(o);me.materials.append(wall)
 # Clapboard courses on each facade; darker edge lines catch grazing light.
 for z in [i*.17+.28 for i in range(19)]:
  cube(prefix+'siding course',(front+side*.012,cy,z),(.035,6.39,.023),trim)
 for yy in (cy-1.85,cy+1.85):
  cube(prefix+'window surround',(front+side*.04,yy,1.85),(.1,1.22,1.40),trim,.025)
  cube(prefix+'window glass',(front+side*.105,yy,1.85),(.025,1.05,1.23),glass,.01)
  cube(prefix+'window vertical mullion',(front+side*.13,yy,1.85),(.025,.045,1.25),trim)
  cube(prefix+'window horizontal mullion',(front+side*.13,yy,1.85),(.025,1.07,.045),trim)
 door=mat(prefix+'closed muted door',(.10,.13,.12));cube(prefix+'door surround',(front+side*.05,cy,1.30),(.11,1.02,2.2),trim,.02);cube(prefix+'closed door',(front+side*.115,cy,1.28),(.05,.87,2.05),door,.01)
 cube(prefix+'porch step',(front+side*.5,cy,.14),(1.0,1.75,.28),curb,.035)
 cube(prefix+'porch awning',(front+side*.50,cy,2.65),(1.10,1.80,.10),roofmat,.025)
 for yy in (cy-.79,cy+.79):cube(prefix+'porch post',(front+side*.9,yy,1.36),(.08,.08,2.42),trim,.01)
 pipe(prefix+'gutter',[(front,cy-3.45,3.35),(front,cy+3.45,3.35)],.065,gutter)
 pipe(prefix+'downpipe',[(front,cy+3.0,3.32),(front+side*.12,cy+3,.1)],.04,gutter)
 cube(prefix+'chimney',(cx-.6,cy+1.4,4.72),(.55,.60,1.25),curb,.025)
 cube(prefix+'yard',(cx,cy,-.005),(7.2,9.6,.08),earth)
 fx=front+side*.85
 # Fence faces street, interrupted by the little gate/path to the porch.
 for yy in [cy-4.2+i*.26 for i in range(33)]:
  if abs(yy-cy)<.65:continue
  cube(prefix+'fence picket',(fx,yy,.72),(.075,.12,1.32+random.uniform(-.06,.05)),fence,.012)
 for yy in (cy-2.45,cy+2.45):
  for zz in (.45,1.02):cube(prefix+'fence rail',(fx-.04*side,yy,zz),(.065,3.5,.075),fence)
 for yy in (cy-4.25,cy-.65,cy+.65,cy+4.25):cube(prefix+'fence post',(fx,yy,.80),(.14,.14,1.55),fence,.02)
 for yy in [cy-3.9+i*.48 for i in range(17)]:
  if abs(yy-cy)<.9:continue
  bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=(fx-side*.45,yy,.75));o=bpy.context.object;o.name=prefix+'hedge shrub';o.scale=(.58,.47,.72+random.uniform(-.08,.08));o.data.materials.append(foliage)
 for yy in (cy-2.5,cy+2.5):cube(prefix+'hedge core',(fx-side*.45,yy,.65),(.7,3.25,.80),foliage,.22)
 houses.append(dict(name=prefix.strip(),center=[cx,cy],front_x=front,fence_x=fx))
house(-6.4,7.2,(.18,.22,.24),1);house(-6.4,16.8,(.28,.265,.215),2)
# Main pool now reaches more of the road and houses; opposite lamp farther down.
first=s.objects['Streetlamp | pool'];first.data.energy=2600;first.data.spot_size=math.radians(118);first.data.spot_blend=.7;first.data.shadow_soft_size=.28
em=bpy.data.materials['Streetlamp | warm luminous lens']
pipe('Streetlamp 2 | column',[(-3.65,10,0),(-3.65,10,5.35),(-3.5,10,5.7),(-3.1,10,5.9),(-1.3,10,5.9)],.065,steel)
cube('Streetlamp 2 | fixture',(-1.23,10,5.84),(.7,.31,.18),steel,.065);cube('Streetlamp 2 | lens',(-1.23,10,5.74),(.52,.22,.015),em,.02);cube('Streetlamp 2 | foot',(-3.65,10,.08),(.34,.34,.16),steel,.025)
def light(name,kind,loc,power,color,target,size=1):
 d=bpy.data.lights.new(name,kind);d.energy=power;d.color=color;o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
 if kind=='AREA':d.shape='DISK';d.size=size
 return o
second=light('Streetlamp 2 | wider pool','SPOT',(-1.23,10,5.69),2450,(1,.72,.43),(0,10,0));second.data.spot_size=math.radians(118);second.data.spot_blend=.7;second.data.shadow_soft_size=.3
s.objects['Night | soft reflected sky'].data.energy=320
# Strongly varied clothes with actual game blood overlay and ragged alpha tears.
blood_image=bpy.data.images.load(str(media/'textures/BloodTextures/BloodOverlay.png'),check_existing=True);blood_image.colorspace_settings.name='Non-Color';blood_image.pack();used.append(str(media/'textures/BloodTextures/BloodOverlay.png'))
def distress(base,label,seed,amount):
 m=base.copy();m.name=label;n=m.node_tree.nodes;l=m.node_tree.links;b=next(n for n in n if n.type=='BSDF_PRINCIPLED');old=b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].links else None
 blood=n.new('ShaderNodeTexImage');blood.image=blood_image
 separate=n.new('ShaderNodeSeparateColor');l.new(blood.outputs['Color'],separate.inputs[0]);mul=n.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=amount*3;l.new(separate.outputs['Red'],mul.inputs[0])
 mx=n.new('ShaderNodeMixRGB');mx.blend_type='MIX';mx.use_clamp=True;l.new(mul.outputs[0],mx.inputs[0]);mx.inputs[2].default_value=(.12,.008,.006,1)
 if old:l.new(old,mx.inputs[1])
 l.new(mx.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.88
 tc=n.new('ShaderNodeTexCoord');stretch=n.new('ShaderNodeVectorMath');stretch.operation='MULTIPLY';stretch.inputs[1].default_value=(2,1,5);l.new(tc.outputs['Object'],stretch.inputs[0]);noise=n.new('ShaderNodeTexNoise');noise.noise_dimensions='4D';noise.inputs['Scale'].default_value=8.5;noise.inputs['Detail'].default_value=3;noise.inputs['W'].default_value=seed*.83;l.new(stretch.outputs[0],noise.inputs['Vector'])
 cut=n.new('ShaderNodeMath');cut.operation='LESS_THAN';cut.inputs[1].default_value=.635 if amount>.5 else .71;l.new(noise.outputs['Fac'],cut.inputs[0]);alpha=b.inputs['Alpha'].links[0].from_socket if b.inputs['Alpha'].links else None
 if alpha:
  a=n.new('ShaderNodeMath');a.operation='MULTIPLY';l.new(alpha,a.inputs[0]);l.new(cut.outputs[0],a.inputs[1]);l.new(a.outputs[0],b.inputs['Alpha'])
 else:l.new(cut.outputs[0],b.inputs['Alpha'])
 return m
coats=[texture('PZ coat | '+name,'textures/Clothes/Jacket/'+name+'.png') for name in ['CoatArmy','Jacket_Denim','Jacket_White','Jacket_CamoOliveDrab','Jacket_Sheriff','Jacket_NavyBlue']]
pantbase=[texture('PZ trousers | '+name,'textures/'+name+'.png') for name in ['Trousers_DenimLightBlue','Trousers_CamoGreen','Trousers_CamoSand']]
coatm=[distress(coats[i%6],f'Zed | torn bloodied coat {i}',i,.85 if i%5 else .28) for i in range(12)]
pantm=[distress(pantbase[i%3],f'Zed | torn bloodied trousers {i}',i+17,.7 if i%5 else .2) for i in range(9)]
body=[bpy.data.materials['PZ | zombie skin '+str(i)] for i in (1,3,4)];female=bpy.data.materials['PZ | female zombie skin'];shoes=bpy.data.materials['PZ shoes | dull dark leather'];hair=bpy.data.materials['PZ hair | dark']
actors=json.loads(actorfile.read_text())['assets'];lookup={(r['file'],r['clip'],r['pose']):r for r in actors}
# Six reaching poses stay next to objects; two crawlers and two kneeling figures.
placements=[(1.35,-.8,'Zombie_DoorClaw'),(-1.35,.25,'Zombie_DoorBang'),(1.35,1.45,'Zombie_DoorBang'),(-1.4,-1.3,'Zombie_DoorClaw'),(.3,2.7,'Zombie_DoorClaw'),(-.7,-2.8,'Zombie_Idle_Lunge'),(-2.7,-3.7,'Zombie_Crawl'),(2.1,2.8,'Zombie_Crawl'),(-3.1,4.4,'Zombie_OnKnees_ToIdle'),(2.8,6.9,'Zombie_OnKnees_ToIdle')]
# Poisson-like spacing keeps a dense crowd readable and off the parked van.
for attempt in range(10000):
 if len(placements)>=62:break
 x=random.uniform(-3.45,3.45);y=random.uniform(-6.8,22)
 if abs(x)<1.3 and -2.6<y<2.8:continue
 if any((x-a)**2+(y-b)**2<.7**2 for a,b,c in placements):continue
 clips=['Zombie_Walk','Zombie_Walk2','Zombie_Walk5','Zombie_Idle','Zombie_Idle_Lunge'];clip=clips[len(placements)%len(clips)];placements.append((x,y,clip))
poses=[]
for index,(x,y,clip) in enumerate(placements):
 pose=(index*5+2)%6;fem=index%5==0;scale=random.uniform(1.77,1.95);basepath='Skinned/FemaleBody.x' if fem else 'Skinned/MaleBody.x';r=lookup[(basepath,clip,pose)];vs=r['vertices'];offset=[(min(v[0] for v in vs)+max(v[0] for v in vs))/2,min(v[1] for v in vs),(min(v[2] for v in vs)+max(v[2] for v in vs))/2]
 root=bpy.data.objects.new(f'Zombie {index+1:02} | {clip} | phase {pose}',None);s.collection.objects.link(root);root.location=(x,y,.025)
 target=(0,0) if y<8 else (random.uniform(-2,2),y-random.uniform(1,4));root.rotation_euler[2]=math.atan2(target[1]-y,target[0]-x)+math.pi/2+random.uniform(-.3,.3)
 paths=[basepath,'Skinned/Clothes/M_Jacket.x','Skinned/Clothes/M_Trousers.x','Skinned/Clothes/M_ShoesFancy.x']
 if index%3:paths.append('Skinned/Hair/M_Hair_Short.x')
 for path in paths:
  r=lookup[(path,clip,pose)];vertices=[((a-offset[0])*scale,-(c-offset[2])*scale,(b-offset[1])*scale) for a,b,c in r['vertices']];me=bpy.data.meshes.new(f'Zed posed | {Path(path).stem}');me.from_pydata(vertices,[],r['faces']);me.update();uv=me.uv_layers.new(name='PZ UV')
  for poly in me.polygons:
   poly.use_smooth=True
   for li in poly.loop_indices:uv.data[li].uv=r['uv'][me.loops[li].vertex_index]
  o=bpy.data.objects.new(f'Zombie {index+1:02} | '+Path(path).stem,me);s.collection.objects.link(o);o.parent=root
  material=(female if fem else body[index%3]) if 'Body' in path else coatm[index%12] if 'Jacket' in path else pantm[index%9] if 'Trousers' in path else hair if 'Hair' in path else shoes;me.materials.append(material)
 poses.append(dict(index=index+1,clip=clip,phase=pose,position=[x,y],bloody=index%5!=0))
# Full photographic view, modestly tighter on the van, no divided-cloud layout.
cam=s.camera;cam.location=(12,-16,10);target=Vector((-3,6,3.4));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='PERSP';cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=36;cam.data.lens=36;cam.data.shift_y=0
cam.data.clip_end=500;cam.data.dof.use_dof=False
world=bpy.data.worlds.new('Night | distant cloud atmosphere');world.use_nodes=True;n=world.node_tree.nodes;l=world.node_tree.links;n.clear();output=n.new('ShaderNodeOutputWorld');bg=n.new('ShaderNodeBackground');bg.inputs['Strength'].default_value=.6;tc=n.new('ShaderNodeTexCoord');stretch=n.new('ShaderNodeVectorMath');stretch.operation='MULTIPLY';stretch.inputs[1].default_value=(2.3,2.3,1.1);l.new(tc.outputs['Normal'],stretch.inputs[0]);noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1.7;noise.inputs['Detail'].default_value=4;l.new(stretch.outputs[0],noise.inputs['Vector']);ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.48;ramp.color_ramp.elements[0].color=(.008,.014,.024,1);ramp.color_ramp.elements[1].position=.8;ramp.color_ramp.elements[1].color=(.022,.030,.045,1);l.new(noise.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs[0],bg.inputs['Color']);l.new(bg.outputs[0],output.inputs['Surface']);s.world=world
# A small distant moon placed along a camera ray near the upper-right sky.
q=cam.rotation_euler.to_quaternion();moon_position=cam.location+q@Vector((26,75,-200))
bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=1.2,location=moon_position);moon=bpy.context.object;moon.name='Moon | distant softly textured disc';m=mat('Moon | subdued craters',(.4,.42,.42));n=m.node_tree.nodes;l=m.node_tree.links;b=next(n for n in n if n.type=='BSDF_PRINCIPLED');noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=6;noise.inputs['Detail'].default_value=4;r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.18,.20,.21,1);r.color_ramp.elements[1].color=(.60,.63,.64,1);l.new(noise.outputs['Fac'],r.inputs[0]);l.new(r.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1.4;moon.data.materials.append(m)
# Thin real volumetric mist strengthens gently down the street and near ground.
fog=bpy.data.materials.new('Mist | depth and height falloff');fog.use_nodes=True;n=fog.node_tree.nodes;l=fog.node_tree.links;n.clear();output=n.new('ShaderNodeOutputMaterial');volume=n.new('ShaderNodeVolumeScatter');volume.inputs['Color'].default_value=(.55,.63,.72,1);volume.inputs['Anisotropy'].default_value=.18
geo=n.new('ShaderNodeNewGeometry');sep=n.new('ShaderNodeSeparateXYZ');l.new(geo.outputs['Position'],sep.inputs[0]);depth=n.new('ShaderNodeMapRange');depth.inputs['From Min'].default_value=-4;depth.inputs['From Max'].default_value=28;depth.inputs['To Min'].default_value=.003;depth.inputs['To Max'].default_value=.023;l.new(sep.outputs['Y'],depth.inputs['Value']);height=n.new('ShaderNodeMapRange');height.inputs['From Min'].default_value=0;height.inputs['From Max'].default_value=12;height.inputs['To Min'].default_value=1;height.inputs['To Max'].default_value=.18;l.new(sep.outputs['Z'],height.inputs['Value']);mult=n.new('ShaderNodeMath');mult.operation='MULTIPLY';l.new(depth.outputs[0],mult.inputs[0]);l.new(height.outputs[0],mult.inputs[1]);l.new(mult.outputs[0],volume.inputs['Density']);l.new(volume.outputs[0],output.inputs['Volume']);cube('Mist | complete street atmosphere',(0,55,3),(200,400,12),fog)
# Remove the generated-cloud composite completely; output only Blender render.
g=bpy.data.node_groups.new('Wallpaper | complete Blender photograph','CompositorNodeTree');g.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor');s.compositing_node_group=g;n=g.nodes;l=g.links;rl=n.new('CompositorNodeRLayers');rl.scene=s;output=n.new('NodeGroupOutput');l.new(rl.outputs['Image'],output.inputs[0])
assert fingerprint()==source_fingerprint
s['wallpaper_scope']='Complete Blender scene, no generated cloud plate; original van preserved'
s['zombie_count']=len(placements);s['actor_uv_space']='Assimp converted: Blender bottom-left';s['houses']=2;s['street_lights']=2
# Purge obsolete cloud/background nodes, plus unreferenced pilot meshes/materials.
bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
for image in bpy.data.images:
 if image.source=='FILE' and not image.packed_file:image.pack()
report=dict(source_wallpaper=source_path,source_van_fingerprint=source_fingerprint,final_van_fingerprint=fingerprint(),houses=houses,zombie_count=len(placements),bloody_zombies=sum(p['bloody'] for p in poses),poses=poses,pose_counts=dict(Counter(p['clip'] for p in poses)),game_inputs_read_only=sorted(set(used)),actor_file=str(actorfile),camera='Photographic perspective, front southwest, slight zoom in on van',sky='Blender procedural distant clouds and moon geometry; no imagegen',streetlights=2,game_testing=False)
(out/'scene-manifest.json').write_text(json.dumps(report,indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'T2_Distant_Moon_Expanded.blend'));s.render.filepath=str(out/'preview.png');bpy.ops.render.render(write_still=True);print('EXPANDED_PREVIEW_READY',out,flush=True)
