"""Original paint editions from the approved HD master, in background Blender.

Blender --background MASTER --python-exit-code 1 --python THIS -- KEY NEW_OUTPUT
No live scene, existing .blend, game profile or Nightcap asset is overwritten.
"""
from pathlib import Path
import hashlib
import json
import math
import sys
import bpy
from mathutils import Vector

KEY, DEST = sys.argv[sys.argv.index('--')+1:]
OUT=Path(DEST).resolve()
assert KEY in ('sunbrew','critical_brew') and not OUT.exists()
SOURCE=Path(bpy.data.filepath)
SOURCE_HASH='f5e08c50a2ac8ae2290b8bd2fe81714a5eb38ddc870fc79901d221863a5e7672'
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==SOURCE_HASH
OUT.mkdir(parents=True)
S=bpy.context.scene
root=bpy.data.objects['65 Cortado Nightcap']
TITLE='Sunbrew' if KEY=='sunbrew' else 'Critical Brew'
ASSET='Sunbrew' if KEY=='sunbrew' else 'CriticalBrew'
root.name='65 Cortado '+TITLE

def recolor(key,color,roughness=.57,metallic=.02):
    m=bpy.data.materials['Nightcap | '+key]
    bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=(*color,1)
    bs.inputs['Roughness'].default_value=roughness
    bs.inputs['Metallic'].default_value=metallic
    bs.inputs['Coat Weight'].default_value=.065
    bs.inputs['Coat Roughness'].default_value=.42
    m.diffuse_color=(*color,1)
    # Fine paint grain stays below silhouette scale, with a broad satin finish.
    for n in m.node_tree.nodes:
        if n.type=='BUMP':n.inputs['Strength'].default_value=.055
    return m

cream=(.69,.59,.43)
if KEY=='sunbrew':
    recolor('Faded plum paint',(.53,.235,.105))
    recolor('Charcoal plum window band',(.49,.215,.095))
    recolor('Lavender roof',(.72,.64,.49),.64)
    recolor('Dark plum armor',(.20,.185,.155),.64,.55)
    recolor('Lavender side ribbon',(.30,.105,.045))
else:
    recolor('Faded plum paint',(.035,.135,.145))
    recolor('Charcoal plum window band',(.030,.112,.125))
    recolor('Lavender roof',(.70,.62,.47),.64)
    recolor('Dark plum armor',(.070,.085,.085),.65,.50)
    recolor('Lavender side ribbon',(.36,.17,.105))
recolor('Aged ivory stripe',cream)
recolor('Bright worn metal',(.30,.32,.32),.43,.78)
recolor('Satin dark steel',(.065,.068,.075),.58,.65)

decor=bpy.data.collections.new(TITLE+' | Paint decorations')
S.collection.children.link(decor)
added=[]

def material(name,color):
    m=bpy.data.materials.new(TITLE+' | '+name);m.use_nodes=True
    bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=(*color,1)
    bs.inputs['Roughness'].default_value=.65
    m.diffuse_color=(*color,1)
    return m

ivory=bpy.data.materials['Nightcap | Aged ivory stripe']
ochre=material('Muted ochre paint stripe',(.38,.26,.105))
coral=material('Dusty coral paint stripe',(.32,.135,.080))
subtle=material('Weathered hobby paint',(.235,.28,.205))

def polygon(name,side,yz,mat,offset=.019):
    mesh=bpy.data.meshes.new(name)
    verts=[(side*(2.3368/2+offset),y,z) for y,z in yz]
    face=tuple(range(len(verts)))
    if side<0:face=tuple(reversed(face))
    mesh.from_pydata(verts,[],[face]);mesh.update();mesh.materials.append(mat)
    o=bpy.data.objects.new(name,mesh);decor.objects.link(o);o.parent=root
    o['authorship']='Original Cortado paint decoration';added.append(name)
    return o

def line(name,side,points,width,mat):
    # Flat paint strips rather than round wire: thin markings remain readable
    # without adding polished geometry highlights or crossing a window.
    for a,b in zip(points,points[1:]):
        d=Vector((b[0]-a[0],b[1]-a[1]));d.normalize()
        ny,nz=-d.y*width/2,d.x*width/2
        polygon(name,side,[(a[0]+ny,a[1]+nz),(a[0]-ny,a[1]-nz),
            (b[0]-ny,b[1]-nz),(b[0]+ny,b[1]+nz)],mat,.020)

def circle(name,side,cy,cz,r,mat,width=.0045):
    pts=[(cy+r*math.cos(i*math.tau/28),cz+r*math.sin(i*math.tau/28)) for i in range(29)]
    line(name,side,pts,width,mat)

for o in list(root.children_recursive):
    if o.name.startswith('Tapered side paint ribbon'):
        bpy.data.objects.remove(o,do_unlink=True)

for side in (-1,1):
    if KEY=='sunbrew':
        # Two calm, broad period sweeps below the living glazing; stop before
        # the cab door so no new paint bridges a moving panel seam.
        polygon('Sunbrew broad ivory sweep',side,[(-1.12,.90),(.35,.96),(2.46,1.27),(2.46,1.34),(.35,1.035),(-1.12,.975)],ivory)
        polygon('Sunbrew lower cream spear',side,[(-1.12,.835),(.40,.89),(2.44,1.16),(2.44,1.18),(.40,.935),(-1.12,.88)],ivory)
        line('Sunbrew terracotta keyline',side,[(-1.10,.80),(.40,.86),(2.44,1.12)],.012,coral)
    else:
        polygon('Critical Brew ivory period stripe',side,[(-1.12,.94),(.50,1.015),(1.12,1.12),(2.47,1.23),(2.47,1.29),(1.12,1.18),(.50,1.075),(-1.12,1.00)],ivory)
        polygon('Critical Brew coral period stripe',side,[(-1.12,.902),(.50,.977),(1.12,1.082),(2.47,1.192),(2.47,1.222),(1.12,1.112),(.50,1.007),(-1.12,.932)],coral)
        line('Critical Brew ochre edge',side,[(-1.12,.888),(.50,.963),(1.12,1.068),(2.47,1.178)],.013,ochre)
        line('Small geometric pinline',side,[(-.50,.83),(.25,.87),(.33,.90),(.53,.90),(.60,.875),(.97,.90)],.0045,subtle)
        # Hobby details stay in the rear-side plain panel; no motifs on the
        # cab, front face, armor or roof brow. Most paint remains plain.
        line('Small rear constellation',side,[(1.72,1.91),(1.87,1.82),(2.03,1.91),(2.16,1.77),(2.33,1.83)],.004,subtle)
        for y,z in [(1.72,1.91),(1.87,1.82),(2.03,1.91),(2.16,1.77),(2.33,1.83)]:
            circle('Constellation point',side,y,z,.012,subtle,.005)
        orbit=[(1.95+.29*math.cos(t),1.385+.105*math.sin(t)+.14*math.cos(t)) for t in [i*math.tau/56 for i in range(57)]]
        line('Quiet rear orbital pinline',side,orbit,.0045,ochre)
        for i in range(5):
            y=.98+i*.14;z=.99+(.025 if i%2 else 0)
            circle('Small hobby-club badge',side,y,z,.047,subtle,.004)
            if i==0:line('Radio club mark',side,[(y-.02,z-.02),(y,z+.025),(y+.02,z-.02)],.004,subtle)
            elif i==1:
                line('Globe club mark',side,[(y-.028,z),(y+.028,z)],.004,subtle)
                circle('Globe inner mark',side,y,z,.024,subtle,.003)
            elif i==2:line('Walking club mark',side,[(y-.025,z-.02),(y-.008,z+.022),(y+.008,z-.003),(y+.022,z+.023)],.004,subtle)
            elif i==3:line('Electronics club mark',side,[(y-.025,z-.012),(y-.008,z-.012),(y-.008,z+.012),(y+.025,z+.012)],.004,subtle)
            else:line('Orbital club mark',side,[(y-.03,z-.012),(y+.03,z+.012)],.004,subtle)

# Match the accepted privacy/cab treatment in both HD review files.
glass=bpy.data.materials['Nightcap | Clear neutral glazing']
privacy=material('Opaque smoked privacy glass',(.020,.029,.032))
bs=next(n for n in privacy.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
bs.inputs['Roughness'].default_value=.24;bs.inputs['Coat Weight'].default_value=.22
for o in root.children_recursive:
    if 'living window glass' in o.name or 'Rear door divided glass glass'==o.name:
        o.data=o.data.copy();o.data.materials.clear();o.data.materials.append(privacy)

# Studio rendering is independent of the game renderer and its aliasing.
S.render.resolution_x=1600;S.render.resolution_y=1200;S.render.resolution_percentage=100
S.cycles.samples=64;S.cycles.use_denoising=True
S.camera=bpy.data.objects['Front review']
S['variant']=KEY;S['source_master_sha256']=SOURCE_HASH
S['material_review']='Satin paint, restrained coat, roughened bright metal, opaque rear glass'
model=OUT/('Cortado_'+ASSET+'_HD.blend')
bpy.ops.wm.save_as_mainfile(filepath=str(model))
review=dict(variant=KEY,title='65 Cortado '+TITLE,model=model.name,
    model_sha256=hashlib.sha256(model.read_bytes()).hexdigest(),source_master_sha256=SOURCE_HASH,
    root=root.name,renderable_objects=len([o for o in root.children_recursive if o.type in ('MESH','CURVE','FONT')]),
    decoration_objects=len(added),geometry='Approved v003 chassis; only paint/decal geometry added',
    render_engine=S.render.engine,game_runtime_verified=False)
(OUT/'model-review.json').write_text(json.dumps(review,indent=2)+'\n')
review['renders']=[]
for view in ('Front review','Rear review'):
    S.camera=bpy.data.objects[view]
    S.render.filepath=str(OUT/(KEY+'-'+view.split()[0].lower()+'.png'))
    bpy.ops.render.render(write_still=True)
    path=Path(S.render.filepath)
    review['renders'].append(dict(file=path.name,width=S.render.resolution_x,
        height=S.render.resolution_y,sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
(OUT/'model-review.json').write_text(json.dumps(review,indent=2)+'\n')
print('CORTADO_VARIANT_COMPLETE',json.dumps(review),flush=True)
