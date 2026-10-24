"""Render the applied logical design library without changing gameplay files."""
from pathlib import Path
from copy import deepcopy
from io import BytesIO
import struct
from PIL import Image, ImageDraw, ImageFont
import ast,collections,hashlib,importlib.util,json,re
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent;OLD=ROOT/'docs/nomad-layout-catalog-20261024'
selection=json.loads((ROOT/'tools/interior-curation/selection.json').read_text());old=json.loads((OLD/'catalog.json').read_text());original={u['id']:u for u in old['layouts']};props=json.loads((OLD/'asset-properties.json').read_text());pools={p['id']:p for p in old['pools']}
# Binary native properties identify non-obviously named floors as floors.
media=Path('/Users/visinescu/Applications/PZ Testing/Game/PZ Testing.app/Contents/Java/media')
for path in [media/'newtiledefinitions.tiles',media/'tiledefinitions_noiseworks.patch.tiles',media/'tiledefinitions_overlays.tiles',ROOT/'common/media/rvinterior.tiles']:
 f=BytesIO(path.read_bytes());assert f.read(4)==b'tdef'
 def integer():return struct.unpack('<i',f.read(4))[0]
 def line():return f.readline().decode().rstrip('\r\n')
 assert integer()==1
 for _ in range(integer()):
  name,image=line(),line();w,h,tid,count=integer(),integer(),integer(),integer()
  for i in range(count):
   row={}
   for j in range(integer()):key,value=line(),line();row[key]=value
   props.setdefault(name+'_'+str(i),{}).update(row)

# Reuse only the standalone drawing functions, without running research extraction.
source=(OLD/'source/present.py').read_text();tree=ast.parse(source)
env={'OUT':OUT,'Path':Path,'Image':Image,'ImageDraw':ImageDraw,'ImageFont':ImageFont,'collections':collections,'re':re,'props':props,'F':Path('/System/Library/Fonts/Supplemental'),'COL':{'Bed':'#9bc8e0','Bunk':'#9bc8e0','Mattress':'#c6c6df','Seat':'#b6c8e0','Crate':'#d4b486','Box':'#dac5a4','Litter':'#d7a4a0','Freezer':'#a5d6d7','Fridge':'#a5d6d7','Oven':'#e8ba86','Micro':'#e8ba86','Toaster':'#e8ba86','Sink':'#a6d5bc','Water':'#a6d5bc'}}
for node in tree.body:
 if isinstance(node,ast.FunctionDef)and node.name in ['font','lines','label','short','render']:
  exec(compile(ast.Module(body=[node],type_ignores=[]),str(OLD/'source/present.py'),'exec'),env)
spec=importlib.util.spec_from_file_location('codec',ROOT/'scripts/curate-semi-interiors.py');codec=importlib.util.module_from_spec(spec);spec.loader.exec_module(codec)
def fixed_cells(name):
 layout=json.loads((ROOT/('tools/ford-interior/layout.json'if name=='L139'else'tools/stepvan-interior/layout.json')).read_text());cx,cy=layout['cell'];ox,oy=layout['origin'];w,h=layout['size']
 palette,_=codec.palette_header((ROOT/'common/media/maps/vehicle_interior'/f'{cx}_{cy}.lotheader').read_bytes(),True);found={}
 for ci,raw in codec.chunks((ROOT/'common/media/maps/vehicle_interior'/f'world_{cx}_{cy}.lotpack').read_bytes(),True):
  for i,room,ids in codec.records(raw):
   x,y,z=ci//32*8+i//8%8,ci%32*8+i%8,i//64
   if z==0 and ox<=x<ox+w and oy<=y<oy+h:found[x-ox,y-oy]={'x':x-ox,'y':y-oy,'z':0,'tiles':[palette[j]for j in ids],'internal_edges':[]}
 return layout,[found[x,y]for y in range(h)for x in range(w)]
def objects(c):
 return[t for t in c['tiles']if 'solidfloor' not in props.get(t,{}) and not t.startswith(('floors_','walls_','f_rvinterior','lighting_','overlay_'))]
def compact(cells):
 result=[]
 for c in cells:
  ts=objects(c);ss=[env['short'](t)for t in ts];cnt=collections.Counter(ss)
  kind=next(({'Bed':'bed','Bunk':'bed','Mattress':'bed','Fridge':'cold','Freezer':'cold','Oven':'cooking','Micro':'cooking','Toaster':'cooking','Water':'water','Sink':'water','Litter':'litter','Crate':'storage','Box':'storage','Locker':'storage','Wardrobe':'storage','Shelf':'storage','Upper':'storage'}.get(s)for s in ss if s in {'Bed','Bunk','Mattress','Fridge','Freezer','Oven','Micro','Toaster','Water','Sink','Litter','Crate','Box','Locker','Wardrobe','Shelf','Upper'}),'')
  result.append({'x':c['x'],'y':c['y'],'z':c['z'],'short':[s+(f' ×{n}'if n>1 else'')for s,n in cnt.items()],'kind':kind,'edges':c.get('internal_edges',[]),'objects':[{'sprite':t,'name':env['label'](t)}for t in ts]})
 return result
active={}
for p in selection['pools']:
 if p.get('fixed'):
  lid=p['retained'][0];u=deepcopy(original[lid]);layout,cells=fixed_cells(lid);u['cells']=cells;u['entry']=[*layout['entry'],0];u['furniture']=[{'x':c['x'],'y':c['y'],'z':0,'sprites':objects(c)}for c in cells if objects(c)];u['uses']=[{'pool':p['id'],'vehicle':p['vehicle'],'state':'current','theme':lid,'slots':list(range(1,26))}];active[lid]=u;continue
 for lid in dict.fromkeys(p['slots']):
  if not lid:continue
  if lid not in active:
   if lid in selection['empty_library']:
    e=selection['empty_library'][lid];base=next(g for g in pools[p['id']]['states']['current']if g['entry']==p['entry']);edges={(c['x'],c['y'],c['z']):c.get('internal_edges',[])for c in base['cells']};cells=deepcopy(p['templates'][lid])
    for c in cells:c['internal_edges']=edges.get((c['x'],c['y'],c['z']),[])
    u={'id':lid,'title':f"Fully empty {e['size'][0]}×{e['size'][1]}"+(' · two decks'if e['decks']==2 else' · yacht shape'if e['area']==32 else''),'area':e['area'],'size':e['size'],'entry':p['entry'],'cells':cells,'features':{k:False for k in original['L001']['features']},'flags':['bare'],'furniture':[{'x':c['x'],'y':c['y'],'z':c['z'],'sprites':objects(c)}for c in cells if objects(c)],'custom':False}
   else:u=deepcopy(original[lid])
   u['uses']=[];u['current']=True;u['views']={};active[lid]=u
  u=active[lid];restricted=p['restricted'].get(lid)
  u['uses'].append({'pool':p['id'],'vehicle':', '.join(restricted)if restricted else p['vehicle'],'state':'current','theme':lid,'slots':[i+1 for i,t in enumerate(p['slots'])if t==lid]})
  if lid in selection['empty_library']:u['views'][p['id']]={'entry':p['entry'],'cells':compact(p['templates'][lid])}
# 3x8 blank exists as a library option, not in either fixed home's random choices.
e=selection['empty_library']['L148'];layout,cells=fixed_cells('L106')
for c in cells:c['tiles']=[t for t in c['tiles']if t.startswith(('floors_','f_rvinterior'))or t in ['lighting_indoor_01_0','lighting_indoor_01_1','lighting_indoor_01_2','lighting_indoor_01_3']]
active['L148']={'id':'L148','title':'Fully empty 3×8 · library option','area':24,'size':[3,8],'entry':[*layout['entry'],0],'cells':cells,'features':{k:False for k in original['L001']['features']},'flags':['bare'],'furniture':[],'custom':False,'current':False,'library':True,'uses':[{'pool':'P39','vehicle':'Unassigned empty library design; Complete Repair remains fixed','state':'library only','theme':'L148','slots':[]}],'views':{}}
assert len(active)==104 and len([u for u in active.values()if u['current']])==103
assert not(set(active)&set(selection['retired']))
for u in active.values():env['render'](u)
body={'pools':[{'id':p['id'],'vehicle':p['vehicle']}for p in selection['pools']],'layouts':[]}
for u in sorted(active.values(),key=lambda u:(u['area'],u['id'])):
 row={k:u[k]for k in ['id','title','area','custom','current','flags','size','entry','uses']};row['library']=u.get('library',False);row['cells']=compact(u['cells']);row['views']=u.get('views',{});body['layouts'].append(row)
(OUT/'catalog.json').write_text(json.dumps(body,indent=2)+'\n')
html=(OLD/'source/inline-template.html').read_text()
html=html.replace("u.custom?'Custom authored home':u.current?'Occurs in current pools':'Original reference only'", "u.library?'Empty shell library option; fixed home stays fixed':u.custom?'Custom authored home':u.current?'Current curated design':'Historical reference'")
html=html.replace("    const levels=[...new Set(u.cells.map(c=>c.z))];", "    const view=u.views?.[state.pool],viewCells=view?.cells||u.cells,viewEntry=view?.entry||u.entry;\n    const levels=[...new Set(viewCells.map(c=>c.z))];")
html=html.replace('u.cells.filter(c=>c.z===z)','viewCells.filter(c=>c.z===z)').replace('x===u.entry[0]&&y===u.entry[1]&&z===u.entry[2]','x===viewEntry[0]&&y===viewEntry[1]&&z===viewEntry[2]').replace("const rows=u.cells.filter(c=>c.objects.length)","const rows=viewCells.filter(c=>c.objects.length)")
html=html.replace('CATALOG_DATA',json.dumps(body,separators=(',',':')).replace('</','<\\/'))
(OUT/'inline-view.html').write_text(html)
base=Path('/Users/visinescu/.codex/visualizations/2026/10/24/01a16fc8-15e3-7040-aec6-637b2c8d3088')
(base/'nomad-pruned-interiors.html').write_text(html)
print('Active catalogue:',len(active),'designs;',len(html.encode()),'inline bytes; L106 refreshed from compiled six-crate home; historical catalogue unchanged')
