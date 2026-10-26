"""Blender-only grey paint proposal and removal of the front roller frame.

Background Blender: frozen fitted-ladder v2 master --python this.py -- FRESH_DIR EDITION
EDITION is Pewter, Sunbrew or CriticalBrew. Does not export or install game assets.
"""
from pathlib import Path
import hashlib,json,math,sys
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/cortado'))
from review_edition_art import apply_edition
from roof_equipment import apply_housings
args=sys.argv[sys.argv.index('--')+1:];out=Path(args[0]).resolve();edition=args[1]
assert bpy.app.background and edition in ('Pewter','Sunbrew','CriticalBrew')
source=Path(bpy.data.filepath)
assert hashlib.sha256(source.read_bytes()).hexdigest()=='446f40c922af69c175e533aa027c6eaceb644ca64616a4419f62545a73f59d74'
out.mkdir(exist_ok=False)
scene=bpy.data.scenes['Nightcap - compact rack vehicle preview'];bpy.context.window.scene=scene;scene.frame_set(1)
root=scene.objects['Nightcap preview | 65 Cortado Nightcap']
if edition!='Pewter':
    apply_edition(scene,root,edition)
    apply_housings(scene,edition)

def signature(o):
    # Exact source geometry + transforms + parent identity, independent of color.
    rows=[o.type,[list(row) for row in o.matrix_world],o.parent.name if o.parent else None]
    if o.type=='MESH':rows += [[list(v.co) for v in o.data.vertices],[list(p.vertices) for p in o.data.polygons]]
    elif o.type=='CURVE':rows += [[[list(p.co) for p in s.points] for s in o.data.splines]]
    elif o.type=='FONT':rows += [o.data.body]
    return hashlib.sha256(json.dumps(rows,sort_keys=True).encode()).hexdigest()
original={o.name:signature(o) for o in root.children_recursive}
removed=[];added=[];palette={}

def color(m,rgb):
    bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=(*rgb,1);m.diffuse_color=(*rgb,1)
    palette[m.name]=list(rgb)

def paint(name,value):
    m=bpy.data.materials.new('Pewter study | '+name);m.use_nodes=True
    color(m,(value,)*3)
    bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Roughness'].default_value=.62;bs.inputs['Metallic'].default_value=.05
    bs.inputs['Coat Weight'].default_value=.065;bs.inputs['Coat Roughness'].default_value=.42
    return m

if edition=='Pewter':
    values={'Nightcap | Faded plum paint':.34,'Nightcap | Charcoal plum window band':.28,
        'Nightcap | Dark plum armor':.18,'Nightcap | Lavender roof':.50,
        'Nightcap preview | deepest plum roof':.50,'Nightcap preview | near black plum brow':.24,
        'Nightcap | Lavender side ribbon':.34,'Nightcap | Aged ivory stripe':.34,
        'Spare study | Nightcap | Aged ivory stripe':.38,'Nightcap preview | charcoal roof vent':.38}
    for name,value in values.items():color(bpy.data.materials[name],(value,)*3)
    for o in list(root.children_recursive):
        if 'Tapered side paint ribbon' in o.name:
            removed.append(o.name);bpy.data.objects.remove(o,do_unlink=True)
    graphite=paint('Graphite quarter panel',.16)
    silver=paint('Brushed grey flash',.63)
    mid=paint('Pewter inset flash',.38)
    keyline=paint('Slate lower keyline',.24)
    collection=bpy.data.collections.new('Pewter study | Original angular paintwork');scene.collection.children.link(collection)
    def polygon(name,side,yz,mat,parent=None):
        # On top of the side skin, below the living window or aft of its frame.
        mesh=bpy.data.meshes.new(name)
        layer=1.1896 if 'diagonal flash' in name else 1.1884
        verts=[(side*layer,y,z) for y,z in yz]
        face=list(range(len(verts)))
        if side<0:face.reverse()
        mesh.from_pydata(verts,[],[face]);mesh.update();mesh.materials.append(mat)
        obj=bpy.data.objects.new('Pewter paint | '+('Driver ' if side>0 else 'Passenger ')+name,mesh)
        collection.objects.link(obj);obj.parent=parent or root
        obj.matrix_parent_inverse=obj.parent.matrix_world.inverted()
        obj['authorship']='Original Cortado grey concept paint';added.append(obj.name)
    for side,door in ((1,'Driver'),(-1,'Passenger')):
        polygon('rear graphite sail',side,[(1.10,.96),(2.48,.96),(2.48,1.96),(1.82,1.96)],graphite)
        polygon('wide diagonal flash',side,[(1.21,.99),(1.39,.99),(2.07,1.93),(1.89,1.93)],silver)
        polygon('narrow diagonal flash',side,[(1.49,.99),(1.57,.99),(2.25,1.93),(2.17,1.93)],mid)
        polygon('straight shoulder flash',side,[(-1.12,.98),(.95,.98),(1.045,1.115),(-1.12,1.115)],silver)
        polygon('lower keyline',side,[(-1.12,.925),(2.48,.925),(2.48,.945),(-1.12,.945)],keyline)
        pivot=scene.objects['Door concept | '+door+' pivot']
        polygon('cab cut shoulder flash',side,[(-2.29,1.04),(-1.28,1.04),(-1.28,1.17),(-2.15,1.17)],silver,pivot)
        polygon('cab lower keyline',side,[(-2.29,.985),(-1.28,.985),(-1.28,1.01),(-2.27,1.01)],keyline,pivot)

# The screenshot's rectangular frame consists of four front fairlead rollers.
frame=[o for o in root.children_recursive if o.name.startswith(('Nightcap preview | Horizontal fairlead roller','Nightcap preview | Vertical fairlead roller'))]
assert len(frame)==4
for o in frame:removed.append(o.name);bpy.data.objects.remove(o,do_unlink=True)
remaining={o.name:signature(o) for o in root.children_recursive if o.name in original}
assert all(original[n]==v for n,v in remaining.items()),'Unrelated source geometry changed'
assert set(original)-set(remaining)==set(removed)
assert edition=='Pewter' or len(removed)==4 and not added
if edition=='Pewter':
    assert len(added)==14
    assert all(len(set(rgb))==1 and .05<rgb[0]<.8 for rgb in palette.values())
scene.name='Cortado | '+edition+' - Blender proposal'
scene['review_status']='BLENDER ONLY; no game export/deployment; grey paint pending user review'
scene['proposal_edition']=edition
scene['plate_frame_removed']=True
# Hide cabin prototypes already omitted from the game-compatible master review.
sys.path.insert(0,str(ROOT/'tools/cortado/doors'));from cab_contents import CAB_CONTENT_OWNERS
for side in ('Driver','Passenger','Rear'):scene.objects['Door concept | '+side+' pivot'].animation_data_clear()
for obj in scene.objects:
    if obj.type in ('MESH','CURVE','FONT'):
        semantic=obj.name.removeprefix('Nightcap preview | ')
        obj.hide_render=obj not in root.children_recursive or semantic in CAB_CONTENT_OWNERS
        if semantic in CAB_CONTENT_OWNERS:obj.hide_set(True)
cam=bpy.data.cameras.new('Paint study review camera');camera=bpy.data.objects.new('Paint study review camera',cam);scene.collection.objects.link(camera);scene.camera=camera
cam.type='ORTHO';cam.ortho_scale=7.8
try:scene.render.engine='BLENDER_WORKBENCH'
except TypeError:raise
scene.render.resolution_x=1450;scene.render.resolution_y=1000;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
sh=scene.display.shading;sh.light='STUDIO';sh.color_type='MATERIAL';sh.show_shadows=True;sh.show_cavity=True
sh.background_type='WORLD';scene.world.color=(.055,.055,.055)
views={'front':((6,-7,4.9),(0,-.1,1.3)), 'rear':((5.5,7,4.6),(0,.3,1.35)), 'side':((8,0,2.5),(0,0,1.25))}
for label,(eye,aim) in views.items():
    camera.location=eye;camera.rotation_euler=(Vector(aim)-camera.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(out/(edition+'-'+label+'.png'));bpy.ops.render.render(write_still=True)
camera.location=views['front'][0];camera.rotation_euler=(Vector(views['front'][1])-camera.location).to_track_quat('-Z','Y').to_euler()
# Frame the live viewport for an ordinary three-quarter material inspection.
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.shading.type='SOLID';area.spaces.active.shading.color_type='MATERIAL'
            region=area.spaces.active.region_3d;region.view_perspective='ORTHO';region.view_location=Vector((0,0,1.25))
            region.view_rotation=camera.rotation_euler.to_quaternion();region.view_distance=8.6
scene.frame_set(1)
path=out/('Cortado_'+edition+'_BLENDER_STUDY_20261026.blend')
bpy.ops.wm.save_as_mainfile(filepath=str(path))
report=dict(edition=edition,source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),blend=str(path),
    blend_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),palette_linear_rgb=palette,
    removed_objects=removed,added_paint_objects=added,unchanged_source_objects=len(remaining),
    front_frame_rollers_removed=4,game_exported=False,game_deployed=False)
(out/'study-report.json').write_text(json.dumps(report,indent=2)+'\n')
print('STUDY',edition,'unchanged geometry',len(remaining),'removed',len(removed),'paint faces',len(added))
