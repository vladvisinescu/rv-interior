"""Append the approved grey armour to an unchanged approved colour source.

Run background Blender on a pinned six-variant source, then -- FRESH_DIR EDITION.
No source, live scene, installed asset or stock variant is overwritten.
"""
from pathlib import Path
import hashlib,json,re,sys
import bpy
from mathutils import Matrix

ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'tools/cortado'))
from six_variants import semantic,MASTER_SHA
out,edition=sys.argv[sys.argv.index('--')+1:];out=Path(out).resolve()
assert bpy.app.background and edition in ('Sunbrew','CriticalBrew') and not out.exists()
pins=json.loads((ROOT/'tools/cortado/six-source-manifest.json').read_text())
source=Path(bpy.data.filepath);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(source)==pins['editions'][edition]['source_sha256']
grey=json.loads((ROOT/'tools/cortado/pewter-armour-delivery-source.json').read_text())
assert sha(ROOT/grey['source_path'])==grey['source_sha256']
s=bpy.data.scenes['Nightcap - compact rack vehicle preview'];bpy.context.window.scene=s;s.frame_set(1)
root=s.objects['Nightcap preview | 65 Cortado Nightcap']
assert s['cortado_edition']==edition and s['cortado_master_sha256']==MASTER_SHA
def signature(o):
    values=[o.type,[list(r) for r in o.matrix_world],o.parent.name if o.parent else None]
    if o.type=='MESH':values.extend([[list(v.co) for v in o.data.vertices],[list(p.vertices) for p in o.data.polygons]])
    elif o.type=='CURVE':values.append([[[list(p.co) for p in sp.points] for sp in o.data.splines]])
    return hashlib.sha256(json.dumps(values).encode()).hexdigest()
before={o.name:signature(o) for o in root.children_recursive}
materials={m.name:m for m in bpy.data.materials}
hidden=set(json.loads((ROOT/'docs/evidence/cortado-pewter-armour-20261027/source-hidden-owners.json').read_text()))
replaced=[]
for o in root.children_recursive:
    if semantic(o.name) in hidden:
        o.hide_set(True);o.hide_render=True;replaced.append(semantic(o.name))
assembly=json.loads((ROOT/'docs/evidence/cortado-roof-lights-v4-20261027/assembly-manifest.json').read_text())['owners']
ladder={'Ladder top fix | '+str(i)+' '+p for i in range(2) for p in ('roof return','fitted roof foot')}
lights={'Roof lamps v4 | Forward spotlight '+str(i) for i in range(5)}
names=set(assembly)|ladder|lights
with bpy.data.libraries.load(str(ROOT/grey['source_path']),link=False) as (src,dst):
    assert names<=set(src.objects);dst.objects=sorted(names)
collection=bpy.data.collections.new(edition+' | Approved armour v4');s.collection.children.link(collection)
copied=[]
for o in dst.objects:
    name=o.name;world=o.matrix_world.copy()
    parent_name=assembly[name]['parent'] if name in assembly else root.name
    assert parent_name in s.objects and (parent_name==root.name or parent_name in before),(name,parent_name)
    collection.objects.link(o);o.parent=s.objects[parent_name];o.matrix_parent_inverse=Matrix.Identity(4);o.matrix_world=world
    if o.type in ('MESH','CURVE','FONT'):
        for i,m in enumerate(o.data.materials):
            if m:
                base=re.sub(r'\.\d{3}$','',m.name)
                if base in materials:o.data.materials[i]=materials[base]
    o.hide_set(False);o.hide_render=False;copied.append(name)
bpy.context.view_layer.update()
assert all(signature(s.objects[n])==v for n,v in before.items()), 'Original colour geometry/parents changed'
assert len(copied)==297 and len(replaced)==413
assert all(s.objects[n].parent.name==v['parent'] for n,v in assembly.items())
s.name='Cortado | '+edition+' approved armour v4'
s['armour_roof_lights_v4']=True;s['cortado_appearance_revision']='armour-family-v4-20261027'
s['cortado_armour_source_sha256']=grey['source_sha256']
out.mkdir(parents=True);path=out/('Cortado_'+edition+'_ARMOUR_v4.blend')
bpy.ops.wm.save_as_mainfile(filepath=str(path))
report=dict(edition=edition,appearance_revision='armour-family-v4-20261027',source_path=str(path.relative_to(ROOT)),source_sha256=sha(path),
    source_scene=s.name,base_colour_sha256=pins['editions'][edition]['source_sha256'],approved_armour_sha256=grey['source_sha256'],
    original_objects_preserved=len(before),hidden_owners=sorted(replaced),added_owners=sorted(set(assembly)|ladder),
    lamp_banks=grey['lamp_banks'],blender_spotlights=5)
(out/'source.json').write_text(json.dumps(report,indent=2)+'\n');print('COLOUR_ARMOUR_PREPARED',edition,sha(path))
