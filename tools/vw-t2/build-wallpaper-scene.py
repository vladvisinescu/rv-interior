"""Private Blender wallpaper scene; source van untouched, game inputs read-only.
Background Blender READY.blend --python THIS -- FRESH_SCENE_DIRECTORY INPUT_DIRECTORY
"""
from pathlib import Path
import bpy, math, random, json, sys, hashlib
from mathutils import Vector
out, inputs=map(lambda s:Path(s).resolve(),sys.argv[sys.argv.index('--')+1:]);assert not out.exists();out.mkdir()
media=Path('/Users/visinescu/Applications/PZ Testing/Game/PZ Testing.app/Contents/Java/media')
random.seed(2941);scene=bpy.context.scene;scene.frame_set(51);scene.view_layers[0].update()
for o in list(scene.objects):
    if o.type in {'CAMERA','LIGHT'} or o.name.startswith('Studio floor'):bpy.data.objects.remove(o,do_unlink=True)
scene.name='T2 | Quiet tense | Wallpaper';scene.render.engine='CYCLES';scene.cycles.device='CPU'
scene.cycles.samples=96;scene.cycles.use_denoising=True
scene.render.resolution_x=1206;scene.render.resolution_y=2622;scene.render.resolution_percentage=45
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.render.film_transparent=True
scene.view_settings.view_transform='AgX';scene.view_settings.exposure=1.1
world=bpy.data.worlds.new('Quiet blue night');world.use_nodes=True
bg=next(n for n in world.node_tree.nodes if n.type=='BACKGROUND');bg.inputs['Color'].default_value=(.075,.12,.22,1);bg.inputs['Strength'].default_value=.08;scene.world=world
used=[]
def mat(name,color,metal=0,rough=.8):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(*color,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough;return m
def texture(name,relative):
 m=mat(name,(.2,.2,.2));n=m.node_tree.nodes;l=m.node_tree.links;t=n.new('ShaderNodeTexImage');p=media/relative;t.image=bpy.data.images.load(str(p),check_existing=True);t.image.pack();used.append(str(p));b=next(n for n in n if n.type=='BSDF_PRINCIPLED');l.new(t.outputs['Color'],b.inputs['Base Color']);l.new(t.outputs['Alpha'],b.inputs['Alpha']);return m
def cube(name,loc,size,m,bevel=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if bevel:mod=o.modifiers.new('Rounded worn edges','BEVEL');mod.width=bevel;mod.segments=2;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return o
def pipe(name,pts,radius,m):
 c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=radius;c.bevel_resolution=3;s=c.splines.new('POLY');s.points.add(len(pts)-1)
 for p,co in zip(s.points,pts):p.co=(*co,1)
 o=bpy.data.objects.new(name,c);scene.collection.objects.link(o);c.materials.append(m);return o
asphalt=mat('Road | dark damp aggregate',(.025,.032,.04),0,.5)
n=asphalt.node_tree.nodes;l=asphalt.node_tree.links;b=next(n for n in n if n.type=='BSDF_PRINCIPLED')
coord=n.new('ShaderNodeTexCoord');noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=95;noise.inputs['Roughness'].default_value=.8;l.new(coord.outputs['Object'],noise.inputs['Vector'])
ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.012,.017,.024,1);ramp.color_ramp.elements[1].color=(.055,.062,.07,1);l.new(noise.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs[0],b.inputs['Base Color'])
bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.3;bump.inputs['Distance'].default_value=.018;l.new(noise.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs[0],b.inputs['Normal'])
# Actual game puddle height map reused as a subtle wet/dry roughness pattern.
t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(media/'textures/puddles_hm.png'));t.image.pack();used.append(str(media/'textures/puddles_hm.png'))
t.image.colorspace_settings.name='Non-Color';l.new(t.outputs['Color'],b.inputs['Roughness'])
# Fade the finite street into the cloudy black surround, without a cutout edge.
length=n.new('ShaderNodeVectorMath');length.operation='LENGTH';l.new(coord.outputs['Object'],length.inputs[0]);fade=n.new('ShaderNodeMapRange');fade.interpolation_type='SMOOTHERSTEP';fade.inputs['From Min'].default_value=5.0;fade.inputs['From Max'].default_value=9;fade.inputs['To Min'].default_value=1;fade.inputs['To Max'].default_value=0;l.new(length.outputs['Value'],fade.inputs['Value'])
transparent=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader');l.new(fade.outputs[0],mix.inputs[0]);l.new(transparent.outputs[0],mix.inputs[1]);l.new(b.outputs[0],mix.inputs[2]);output=next(n for n in n if n.type=='OUTPUT_MATERIAL');l.new(mix.outputs[0],output.inputs['Surface'])
road=cube('Street | shaded surface',(0,0,-.035),(22,22,.05),asphalt)
# Object coordinates are meters because geometry scale is applied.
curb=mat('Concrete | wet curb',(.105,.12,.13),0,.85);line=mat('Paint | worn road marks',(.25,.215,.12),0,.8);steel=mat('Lamp | old dark steel',(.055,.065,.068),.7,.48)
for y in range(-6,7):
 cube('Curb | stone',(3.7,y,.055),(.24,.97,.18),curb,.025)
 cube('Pavement | slab',(4.45,y,.015),(1.2,.98,.11),curb,.01)
for y in range(-5,6,3):cube('Road | faded center dash',(-2.3,y,.002),(.09,1.25,.005),line,.006)
crack=mat('Road | fine cracks',(.008,.009,.012))
for i in range(22):
 x=random.uniform(-3,3);y=random.uniform(-5,5)
 if abs(x)<1.05 and abs(y)<2.3:continue
 pts=[(x,y,.001)]
 for k in range(random.randint(2,5)):pts.append((pts[-1][0]+random.uniform(-.18,.18),pts[-1][1]+random.uniform(.1,.25),.001))
 pipe('Road | crack',pts,.004,crack)
# One real 3D streetlamp over the van. Other illumination is soft blue night fill.
pipe('Streetlamp | column',[(3.65,.7,0),(3.65,.7,5.35),(3.56,.7,5.65),(3.25,.7,5.9),(1.2,.7,5.9)],.065,steel)
cube('Streetlamp | foot',(3.65,.7,.08),(.35,.35,.16),steel,.03)
cube('Streetlamp | fixture',(1.13,.7,5.84),(.7,.31,.18),steel,.07)
em=mat('Streetlamp | warm luminous lens',(1,.63,.25));bs=next(n for n in em.node_tree.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Emission Color'].default_value=(1,.64,.28,1);bs.inputs['Emission Strength'].default_value=6
cube('Streetlamp | lens',(1.13,.7,5.742),(.52,.22,.015),em,.025)
def light(name,typ,loc,color,power,target,size=1):
 d=bpy.data.lights.new(name,typ);d.energy=power;d.color=color;o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
 if typ=='AREA':d.shape='DISK';d.size=size
 return o
spot=light('Streetlamp | pool','SPOT',(1.13,.7,5.7),(1,.66,.33),1700,(0,0,0));spot.data.spot_size=math.radians(100);spot.data.spot_blend=.7;spot.data.shadow_soft_size=.22
light('Night | soft reflected sky','AREA',(-3,-5,7),(.22,.35,.62),170,(0,0,0),10)
# Quiet, scattered actual game zombies, posed with the game's walk animation.
actors=json.loads((inputs/'pz-actors.json').read_text())['assets'];lookup={(r['file'],r['pose']):r for r in actors}
body=[texture('PZ | zombie skin '+str(i),f'textures/Body/M_ZedBody0{i}_level2.png') for i in (1,3,4)]
female=texture('PZ | female zombie skin','textures/Body/F_ZedBody03_level2.png')
jackets=[texture('PZ | coat '+n,'textures/Clothes/Jacket/'+n+'.png') for n in ('CoatArmy','Jacket_NavyBlue','Jacket_Leather_Black')]
pants=texture('PZ | faded jeans','textures/Trousers_DenimLightBlue.png');shoes=mat('PZ shoes | dull dark leather',(.022,.023,.025));hair=mat('PZ hair | dark',(.035,.025,.02))
placements=[(-1.8,-3.7),(.9,-3.55),(2.7,-2.9),(-3.9,-2.0),(-3.5,.6),(-2.5,2.9),(-.6,3.45),(1.5,3.2),(3.0,2.6),(2.6,-.5),(-4.6,3.9),(2.1,5.2),(-.9,-5.3),(-4.5,-4.5),(4.5,-3.2),(4.4,4.2)]
for index,(x,y) in enumerate(placements):
 pose=index%6;is_female=index%5==0;scale=random.uniform(1.77,1.94);rotation=math.atan2(-y,-x)+math.pi/2+random.uniform(-.2,.2)
 root=bpy.data.objects.new(f'Zombie {index+1:02} | PZ walk pose {pose}',None);scene.collection.objects.link(root);root.location=(x,y,.045);root.rotation_euler[2]=rotation
 paths=['Skinned/FemaleBody.x' if is_female else 'Skinned/MaleBody.x','Skinned/Clothes/M_Jacket.x','Skinned/Clothes/M_Trousers.x','Skinned/Clothes/M_ShoesFancy.x']
 if index%3:paths.append('Skinned/Hair/M_Hair_Short.x')
 for path in paths:
  r=lookup[(path,pose)];vs=[(a*scale,-c*scale,b*scale) for a,b,c in r['vertices']];me=bpy.data.meshes.new(path+' | posed');me.from_pydata(vs,[],r['faces']);me.update();uv=me.uv_layers.new(name='PZ UV')
  for p in me.polygons:
   p.use_smooth=True
   for li in p.loop_indices:uv.data[li].uv=r['uv'][me.loops[li].vertex_index]
  obj=bpy.data.objects.new(f'Zombie {index+1:02} | '+Path(path).stem,me);scene.collection.objects.link(obj);obj.parent=root
  material=(female if is_female else body[index%3]) if 'Body' in path else jackets[index%3] if 'Jacket' in path else pants if 'Trousers' in path else hair if 'Hair' in path else shoes
  me.materials.append(material)
# True orthographic isometric view: -Y/front projects lower left (southwest).
camdata=bpy.data.cameras.new('Wallpaper | isometric');camera=bpy.data.objects.new(camdata.name,camdata);scene.collection.objects.link(camera)
camera.location=(10,-10,10);camera.rotation_euler=(-camera.location).to_track_quat('-Z','Y').to_euler();camdata.type='ORTHO';camdata.ortho_scale=24.5;camdata.shift_y=.245;camdata.lens=45;scene.camera=camera
# Blender compositor: only the cloud plate is AI-generated; all foreground is rendered geometry.
g=bpy.data.node_groups.new('Wallpaper | Blender foreground over generated clouds','CompositorNodeTree');g.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor');scene.compositing_node_group=g
nodes,links=g.nodes,g.links;rl=nodes.new('CompositorNodeRLayers');rl.scene=scene
cloud=nodes.new('CompositorNodeImage');cloud.image=bpy.data.images.load(str(inputs/'clouds-imagen.png'));cloud.image.pack()
sc=nodes.new('CompositorNodeScale');sc.inputs['X'].default_value=int(scene.render.resolution_x*.45)/cloud.image.size[0];sc.inputs['Y'].default_value=int(scene.render.resolution_y*.45)/cloud.image.size[1];links.new(cloud.outputs['Image'],sc.inputs['Image'])
blur=nodes.new('CompositorNodeBlur');blur.inputs['Size'].default_value=(30,30);links.new(sc.outputs['Image'],blur.inputs['Image'])
exp=nodes.new('CompositorNodeExposure');exp.inputs['Exposure'].default_value=-1.3;links.new(blur.outputs['Image'],exp.inputs['Image'])
over=nodes.new('CompositorNodeAlphaOver');links.new(exp.outputs['Image'],over.inputs['Background']);links.new(rl.outputs['Image'],over.inputs['Foreground']);result=nodes.new('NodeGroupOutput');links.new(over.outputs['Image'],result.inputs[0])
scene['wallpaper_scope']='Private Blender scene; game models/textures referenced read-only. Cloud plate generated with imagegen; no generated foreground.'
scene['actor_uv_space']='Assimp converted: Blender bottom-left';scene['doors_closed_frame']=51;scene['zombie_count']=len(placements)
for img in bpy.data.images:
 if img.source=='FILE' and not img.packed_file:
  try:img.pack()
  except RuntimeError:pass
bpy.ops.wm.save_as_mainfile(filepath=str(out/'T2_Quiet_Tense_Wallpaper.blend'))
(out/'scene-manifest.json').write_text(json.dumps(dict(source_van='T2_Game_Source_READY.blend',clouds=str(inputs/'clouds-imagen.png'),game_assets_read_only=sorted(set(used)),game_character_meshes=[r['file'] for r in actors[::6]],animation='anims_X/Zombie/Zombie_Walk.x',zombies=len(placements),resolution=[1206,2622],camera='orthographic isometric, van front southwest',render='Blender Cycles CPU; generated clouds only'),indent=2)+'\n')
scene.render.filepath=str(out/'preview.png');bpy.ops.render.render(write_still=True)
print('WALLPAPER_PREVIEW_READY',out,flush=True)
