"""Derive one equipped or stock source from the approved pewter Blender study.

Run background Blender on the pinned master, then -- FRESH_DIR EDITION.
"""
from pathlib import Path
import hashlib,json,sys
import bpy
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'tools/cortado'))
from six_variants import MASTER_SHA,EDITIONS,REVISION,color_key,stock_equipment,semantic
from review_edition_art import apply_edition
from roof_equipment import apply_housings
out,edition=sys.argv[sys.argv.index('--')+1:];out=Path(out).resolve()
assert bpy.app.background and edition in EDITIONS
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==MASTER_SHA
out.mkdir(parents=True,exist_ok=False)
s=bpy.context.scene;s.name='Nightcap - compact rack vehicle preview';s.frame_set(1)
r=s.objects['Nightcap preview | 65 Cortado Nightcap']
key=color_key(edition)
if key!='Nightcap':
    for o in list(r.children_recursive):
        if o.name.startswith('Pewter paint | '):bpy.data.objects.remove(o,do_unlink=True)
    apply_edition(s,r,key);apply_housings(s,key)
    # The exporter canonicalizes duplicated material names. Match the source
    # viewport to those same edition colors on accessory spare wheels too.
    for m in bpy.data.materials:
        if 'Nightcap | ' in m.name:
            canonical=bpy.data.materials.get(m.name[m.name.index('Nightcap | '):])
            if canonical and canonical!=m:
                a=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
                b=next(n for n in canonical.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
                a.inputs['Base Color'].default_value=b.inputs['Base Color'].default_value
                m.diffuse_color=canonical.diffuse_color

def signature(o):
    data=[o.type,[list(row) for row in o.matrix_world],o.parent.name if o.parent else None]
    if o.type=='MESH':data += [[list(v.co) for v in o.data.vertices],[list(p.vertices) for p in o.data.polygons]]
    elif o.type=='CURVE':data += [[[list(p.co) for p in sp.points] for sp in o.data.splines]]
    return hashlib.sha256(json.dumps(data).encode()).hexdigest()
original={o.name:signature(o) for o in r.children_recursive};removed=[]
if edition.endswith('Stock'):
    selection=[]
    for o in r.children_recursive:
        ancestors=[];p=o.parent
        while p and p!=r:ancestors.append(p.name);p=p.parent
        if stock_equipment(o.name,ancestors):selection.append((len(ancestors),o))
    for _,o in sorted(selection,key=lambda pair:-pair[0]):
        removed.append(o.name);bpy.data.objects.remove(o,do_unlink=True)
    assert len(removed)>600
    assert not any(stock_equipment(o.name) for o in r.children_recursive)
remaining={o.name:signature(o) for o in r.children_recursive if o.name in original}
assert all(v==original[n] for n,v in remaining.items()),'Unrelated body geometry changed'
assert set(original)-set(remaining)==set(removed)
assert not any('fairlead roller' in o.name for o in r.children_recursive)
for n in ('Cortado welded body shell','Crowned roof and rounded shoulders','Driver separate cab door',
    'Passenger separate cab door','Rear entry door','Driver cab door glass','Passenger cab door glass'):
    assert any(semantic(o.name)==n for o in r.children_recursive),n
s['cortado_revision']=REVISION;s['cortado_edition']=edition;s['cortado_master_sha256']=MASTER_SHA
s['review_status']='Approved colors and requested equipped/stock export; game acceptance recorded separately'
path=out/('Cortado_'+edition+'_READY.blend');bpy.ops.wm.save_as_mainfile(filepath=str(path))
report=dict(edition=edition,master_sha256=MASTER_SHA,source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
    source_name=path.name,source_path=str(path),removed_stock_owners=removed,unchanged_source_objects=len(remaining),
    retained_owners=sorted(semantic(o.name) for o in r.children_recursive if o.type in ('MESH','CURVE','FONT')))
(out/'source.json').write_text(json.dumps(report,indent=2)+'\n')
print('PREPARED',edition,'removed',len(removed),'retained',len(remaining),report['source_sha256'])
