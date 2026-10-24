from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,collections,hashlib,re,textwrap,html,subprocess,datetime
ROOT=Path('/Users/visinescu/Zomboid/mods/RVInteriorRepair');OUT=ROOT/'docs/nomad-layout-catalog-20261024'
a=json.loads((OUT/'inventory-raw.json').read_text());props=json.loads((OUT/'asset-properties-all-temporary.json').read_text());pools=a['pools']
names={
'P01':['Military locker + bar seating','Plain bar seating','Military storage + reduced seating'],
'P02':['Custody seats + crate / locker','Custody seats + locker','Custody seats'],
'P03':['Dining bus','Plain bar seating','Bar seating + plush','Curtained utility bus'],
'P04':['Large medical bed + sink','Hospital bed + theatre seats','Patient chairs + bloodbag','Medical desk + bed + radio'],
'P05':['Patient chairs + scale','Medical bed + sink','Patient chairs + medical desk'],
'P06':['Large medical bed + sink','Hospital bed + drawers','Medical bed + counters'],
'P07':['Beds + bathroom + TV','Lounge + kitchenette + shower','Bed + office / radio'],
'P08':['Yacht home + lounge','Yacht home + office'],
'P09':['Blue bed + kitchenette','Twin simple beds + trailer kitchen','Bunks + kitchenette','Fancy bed + full washroom','Twin beds + kitchen + plush','Makeshift barrel / crate kitchen'],
'P10':['Mixed furniture + appliances','Empty','Litter + pallets','Crates + small bins','Cardboard storage','Living quarters','Building materials'],
'P11':['Mixed crates / baskets','Empty','Unlabelled industrial machinery','Litter + torn posters','Industrial cold storage'],
'P12':['Cardboard + litter','Empty','Unlabelled distillery equipment','Crate storage','Terminals + blood-bank props','Litter + rain barrel','Spiffo dining cargo'],
'P13':['Passenger seating, two decks','Littered passenger seating','Seating + unlabelled overlays','Extra passenger seating'],
'P14':['Littered bar seating + plush','Plain bar seating','Curtained utility + microwave'],
'P15':['Seating + unlabelled prop / litter','Seating + battered box','Plain bar seating','Littered bar seating'],
'P16':['Empty','Cardboard storage','Metal shelving','Military storage','Gold-themed props'],
'P17':['Double bed + full kitchen','Dinette + microwave kitchen','Trailer dinette + oven','Lounge + oven kitchen','Fancy bed + microwave kitchen'],
'P18':['Bench seats + crate / chest','Littered benches + lockers','Bench seats only','Lockers + benches + crate'],
'P19':['Benches + mixed lockers','Littered benches + chest','Security monitors + HAM desk','Benches + military locker'],
'P20':['Benches + military lockers','Littered benches + locker','Benches + crate / chest / lockers','Benches + metal lockers / counters'],
'P21':['Bed + oven / microwave / toilet','Bed + toaster / toilet','Bed + microwave / toilet'],
'P22':['Hospital bed + full kitchen / TV','Hospital bed + military storage'],
'P23':['Crafted bed + full kitchen / TV','Blue bed + full kitchen / TV','Simple bed + sink / cardboard'],
'P24':['Locker / military cargo','Bunks + sink / mini fridge','Mess hall + oven','Utility / clothes / crates'],
'P25':['Makeshift mattress + anvil / barrels','Empty','Litter + pallets','Dense crate storage','Barrel cargo'],
'P26':['Litter + rain barrel','Empty','Bed + oven / fridge / washer','Bedroom furniture cargo','Wardrobe / washer cargo','Lounge / oven cargo'],
'P27':['Empty','Litter + pallets','Crates + small bins','Mixed furniture + appliances','Building materials','Cardboard storage','Living quarters'],
'P28':['Empty','Roadwork cargo','Litter + rain barrels','Produce crates / baskets','Unlabelled distillery equipment','Office cubicles / desks'],
'P29':['Bed + trailer kitchenette','Hospital bed + microwave / water','Mattress + litter / antique TV','Simple bed + sink / antique TV','Hospital bed + water: displaced slot 20'],
'P30':['Simple sleeper + mini fridge','Crafted sleeper + litter','Hospital sleeper + mini fridge'],
'P31':['Empty','Cardboard storage','Litter + battered box','Oak double-bed room','Cold storage','Bed + toaster counters'],
'P32':['Empty','Two makeshift mattresses','Bed + trailer fridge / cupboards','Bench seats only','Litter + battered box','Security desk / monitors'],
'P33':['Litter + battered box','Empty','Cardboard storage','Oak double-bed room','Bed + toaster counters','Cold storage'],
'P34':['Two makeshift mattresses','Empty','Bench seats only','Bed + trailer fridge / cupboards','Litter + battered box','Security desk / monitors'],
'P35':['Medical bed + medicine / drawers','Medical stool + medicine / drawers','Hospital bed + medicine / drawers'],
'P36':['Litter + battered box','Empty','Two makeshift mattresses','Bench seats only','Bed + trailer fridge / cupboards','Security desk / monitors'],
'P37':['Empty','Cardboard storage','Blue-bed bedroom','Dining / TV cargo','Clothes-rack storage','Art / valuables cargo'],
'P38':['Custom Ford home'], 'P39':['Custom Complete Repair home']}
# Match a current retained theme back to its exact upstream content where possible.
for p in pools:
 for state,gs in p['states'].items():
  for i,g in enumerate(gs):
   oi=next((j for j,o in enumerate(p['states'].get('original',[]))if o['fingerprint']==g['fingerprint']),None)
   if state=='current'and p['id']=='P27':title=['Living quarters + empty extension','Mixed furniture + empty extension'][i]
   else:title=names[p['id']][oi if oi is not None else i]
   g['title']=title;g['theme']=f"{p['id']}.{'T'if oi is not None or state=='original' else 'C'}{(oi if oi is not None else i)+1:02}"
# Global deduplication; room identities stay in each pool, never merge actual ownership.
unique={}
for p in pools:
 for state,gs in p['states'].items():
  for g in gs:
   u=unique.setdefault(g['fingerprint'],{k:v for k,v in g.items()if k not in ('slot','slots','world_entry','theme')});u.setdefault('uses',[]).append({'pool':p['id'],'vehicle':p['vehicle'],'state':state,'theme':g['theme'],'slots':g['slots']})
layouts=sorted(unique.values(),key=lambda u:(len(u['cells']),u['uses'][0]['pool'],u['uses'][0]['theme']))
id_path=OUT/'layout-ids.json'
stable_ids=json.loads(id_path.read_text())if id_path.exists()else {}
next_id=max([int(v[1:])for v in stable_ids.values()]+[0])+1
for i,u in enumerate(layouts,1):
 if u['fingerprint']not in stable_ids:
  stable_ids[u['fingerprint']]=f'L{next_id:03}';next_id+=1
 u['id']=stable_ids[u['fingerprint']];u['area']=len(u['cells']);u['current']=any(r['state']=='current'for r in u['uses']);u['custom']=any(r['pool']in ('P38','P39')for r in u['uses'])
 ts=[t for c in u['furniture']for t in c['sprites']];ls=[props.get(t,{})for t in ts]
 u['features']={k:any(fn(t,p)for t,p in zip(ts,ls))for k,fn in {
  'bed':lambda t,p:bool(re.search(r'\bBeds?\b|\bMattress\b',' '.join(v for v in (p.get('GroupName'),p.get('CustomName'))if v))),
  'fridge_freezer':lambda t,p:t.startswith('appliances_refrigeration_')or p.get('container')=='fridge',
  'oven':lambda t,p:'Oven'in p.get('CustomName',''),
  'microwave':lambda t,p:'Microwave'in p.get('CustomName',''),
  'toaster':lambda t,p:'Toaster'in p.get('CustomName',''),
  'sink':lambda t,p:t.startswith('fixtures_sinks_'),
  'dispenser':lambda t,p:' '.join(v for v in (p.get('GroupName'),p.get('CustomName'))if v)=='Water Dispenser',
  'storage':lambda t,p:bool(p.get('container'))or 'Freezer'in p.get('CustomName',''),
  'litter':lambda t,p:t.startswith('trash_01_'),
  'cardboard':lambda t,p:p.get('container')in ('cardboardbox','smallbox'),
  'unnamed':lambda t,p:not p.get('CustomName')and not t.startswith(('fixtures_railings_','fixtures_escalators_','carpentry_01_17','carpentry_01_18'))
 }.items()}
 f=u['features'];flags=[]
 if not ts:flags.append('bare')
 if f['litter']:flags.append('litter')
 if f['cardboard']and sum(p.get('container')in('cardboardbox','smallbox')for p in ls)>=0.6*sum(bool(p.get('container'))for p in ls)and not any(f[k]for k in ('bed','oven','microwave','fridge_freezer')):flags.append('cardboard focused')
 if not any(f[k]for k in ('bed','fridge_freezer','oven','microwave','sink','dispenser'))and ts:flags.append('no home facilities')

 if tuple(u['entry'])not in {(c['x'],c['y'],c['z'])for c in u['cells']}:flags.insert(0,'ENTRY OUTSIDE FLOOR')
 u['flags']=flags
 for p in pools:
  for gs in p['states'].values():
   for g in gs:
    if g['fingerprint']==u['fingerprint']:g['layout_id']=u['id']

id_path.write_text(json.dumps(stable_ids,indent=2)+'\n')

def label(t):
 p=props.get(t,{});s=' '.join(v for v in (p.get('GroupName'),p.get('CustomName'))if v)
 if s:return s
 if t in ('carpentry_01_17','carpentry_01_18'):return 'Crate (upper stack layer)'
 if 'wall'in p:return 'Partition (native asset has no display name)'
 if p.get('Material')=='Mechanical':return 'Machinery (native asset has no display name)'
 if t.startswith('fixtures_escalators_'):return 'Stair section (native asset has no display name)'
 if t.startswith('fixtures_railings_'):return 'Railing (native asset has no display name)'
 if 'doorW'in p or 'doorN'in p:return 'Door (native asset has no display name)'
 return 'Unlabelled asset: '+t

def short(t):
 p=props.get(t,{});name=label(t);cn=p.get('CustomName','')
 if t.startswith('trash_01_'):return 'Litter'
 if t.startswith('trash_walls_'):return 'Poster'
 if re.search(r'\bBeds?\b|\bMattress\b',name):return 'Mattress'if'Mattress'in name else'Bunk'if'Bunk'in name else'Bed'
 if 'Freezer'in name:return 'Freezer'
 if 'Fridge'in name:return 'Fridge'
 if 'Microwave'in name:return 'Micro'
 if 'Toaster'in name:return 'Toaster'
 if 'Oven'in name:return 'Oven'
 if t.startswith('fixtures_sinks_'):return 'Sink'
 if 'Floating'in name:return 'Upper'
 if p.get('container')=='counter':return 'Counter'
 if p.get('container')in ('cardboardbox','smallbox'):return 'Box'
 if p.get('container')in ('crate','smallcrate','militarycrate'):return 'Crate'
 if p.get('container')in ('locker','militarylocker','metal_shelves'):return 'Locker'if'Locker'in name or'Chest'in name else'Shelves'
 if p.get('container')=='wardrobe':return 'Wardrobe'
 if p.get('container')in ('dresser','sidetable'):return 'Drawers'
 if p.get('container')=='shelves':return 'Shelf'
 if 'Cabinet'in name:return 'Cabinet'
 if 'Curtain'in name:return 'Curtain'
 if 'Desk'in name:return 'Desk'
 if 'Table'in name:return 'Table'
 if 'Chair'in name or'Seat'in name or'Couch'in name or'Bench'in name or'Ottoman'in name:return 'Seat'
 if 'Radio'in name:return 'Radio'
 if 'Television'in name:return 'TV'
 if 'Barrel'in name or'Drum'in name:return 'Barrel'
 if 'Pallet'in name:return 'Pallet'
 if 'Water Dispenser'in name:return 'Water'
 if p.get('container')=='medicine':return 'Medicine'
 if 'Toilet'in name:return 'Toilet'
 if 'Shower'in name:return 'Shower'
 if t.startswith('fixtures_escalators_'):return 'Stair'
 if t.startswith('fixtures_railings_'):return 'Rail'
 if 'wall'in p:return 'Partition'
 if p.get('Material')=='Mechanical':return 'Machine?'
 if 'Terminal'in name or'Monitors'in name:return 'Monitor'
 if p.get('container')=='clothingrack':return 'Clothes'
 if 'Painting'in name or'Notices'in name or'Sign'in name or'Map'in name:return 'Decor'
 if 'doorW'in p or'doorN'in p:return 'Door'
 return cn if cn and len(cn)<=12 else 'Prop?'
F=Path('/System/Library/Fonts/Supplemental')
def font(n,b=False):return ImageFont.truetype(str(F/('Arial Bold.ttf'if b else 'Arial.ttf')),n)
def lines(txt,face,width):
 out=[];line=''
 for word in txt.split():
  c=(line+' '+word).strip()
  if face.getlength(c)>width and line:out.append(line);line=word
  else:line=c
 if line:out.append(line)
 return out
COL={'Bed':'#9bc8e0','Bunk':'#9bc8e0','Mattress':'#c6c6df','Seat':'#b6c8e0','Crate':'#d4b486','Box':'#dac5a4','Litter':'#d7a4a0','Freezer':'#a5d6d7','Fridge':'#a5d6d7','Oven':'#e8ba86','Micro':'#e8ba86','Toaster':'#e8ba86','Sink':'#a6d5bc','Water':'#a6d5bc'}
def render(u):
 W=760;w,h=u['size'];levels=sorted(set(c['z']for c in u['cells']));cw=min(186,(W-120)//w);ch=116;titlelines=lines(u['title'],font(30,True),W-70)
 pools_now=sorted(set(r['pool']for r in u['uses']if r['state']=='current'));pools_old=sorted(set(r['pool']for r in u['uses']if r['state']=='original'))
 footer=['Now: '+(', '.join(pools_now)if pools_now else 'reference only'),'Original: '+(', '.join(pools_old)if pools_old else 'custom authored')]
 summary=[k.replace('_',' / ')for k in ('bed','fridge_freezer','oven','microwave','toaster','sink','dispenser','storage')if u['features'][k]]
 bottom=lines('Facilities: '+(', '.join(summary)if summary else 'none detected'),font(24),W-70)+lines('Review: '+(', '.join(u['flags'])if u['flags']else'compare equipment / access'),font(24),W-70)+[s for f in footer for s in lines(f,font(24),W-70)]
 if 'ENTRY OUTSIDE FLOOR'in u['flags']:bottom.extend(lines(f"Registered entry outside plan: x={u['entry'][0]}, y={u['entry'][1]}.",font(24),W-70))
 header=111+len(titlelines)*36;H=header+len(levels)*(h*ch+65)+len(bottom)*31+114
 im=Image.new('RGB',(W,H),'#f5f3ee');d=ImageDraw.Draw(im)
 d.text((35,25),f"{u['id']}  ·  {u['area']} floor tiles",font=font(31,True),fill='#223441')
 for j,line in enumerate(titlelines):d.text((35,72+j*36),line,font=font(30,True),fill='#223441')
 d.text((35,header-32),f"{w} × {h}"+(' × 2 decks'if len(levels)>1 else '')+'  |  E = entry; · = unfurnished',font=font(24),fill='#465866')
 top=header+18;gx=(W-w*cw)//2
 for level in levels:
  d.text((35,top),f'Deck {level}'if len(levels)>1 else 'North ↑   ·   columns A–'+chr(64+w),font=font(23,True),fill='#465866');top+=40
  by={(c['x'],c['y']):c for c in u['cells']if c['z']==level}
  for yy in range(h):
   for xx in range(w):
    if (xx,yy)not in by:continue
    c=by[xx,yy];ss=[short(t)for t in next((f['sprites']for f in u['furniture']if(f['x'],f['y'],f['z'])==(xx,yy,level)),[])]
    cnt=collections.Counter(ss);txt=[s+(f' ×{n}'if n>1 else '')for s,n in cnt.items()]
    if len(txt)>3:txt=txt[:2]+[f'+{len(txt)-2} objects']
    if not txt:txt=['·']
    isentry=(xx,yy,level)==tuple(u['entry']);color=COL.get(ss[0],'#e4e2dc')if ss else '#fafaf7'
    x,y=gx+xx*cw,top+yy*ch;d.rectangle((x,y,x+cw-2,y+ch-2),fill=color,outline='#b3b6b4',width=1)
    d.text((x+7,y+4),chr(65+xx)+str(yy+1)+(' E'if isentry else ''),font=font(18,True),fill='#9c3e14'if isentry else '#4a5660')
    labelsize=24 if max(map(len,txt))<14 else 20
    for j,line in enumerate(txt):
     face=font(labelsize,True);d.text((x+(cw-face.getlength(line))/2,y+29+j*24),line,font=face,fill='#223441')
  for c in by.values():
   x,y=gx+c['x']*cw,top+c['y']*ch
   for edge in c.get('internal_edges',[]):
    if edge[0]=='N':coords=(x,y,x+cw-2,y)
    else:coords=(x,y,x,y+ch-2)
    if 'opening'in edge:
     x1,y1,x2,y2=coords
     for part in (0,0.8):d.line((x1+(x2-x1)*part,y1+(y2-y1)*part,x1+(x2-x1)*(part+0.2),y1+(y2-y1)*(part+0.2)),fill='#334653',width=4)
    else:d.line(coords,fill='#334653',width=4)
  top+=h*ch+25
 for s in bottom:d.text((35,top),s,font=font(24),fill='#344b56');top+=31
 d.text((35,H-70),'Compiled-map diagram · inventory contents / pathfinding not certified',font=font(19),fill='#63717b')
 d.text((35,H-43),'RV Interior: Maxwelt & RobRendell · private Nomad Wheels catalogue',font=font(19),fill='#63717b')
 im.save(OUT/'images'/f"{u['id']}.png")
for u in layouts:render(u)
# exact labels and all cell objects stay inspectable beside the simplified diagram.
used={t for u in layouts for c in u['furniture']for t in c['sprites']}
for t in used:props[t]['catalog_label']=label(t)
(OUT/'asset-properties.json').write_text(json.dumps({t:props[t]for t in sorted(used)},indent=2)+'\n')
(OUT/'catalog.json').write_text(json.dumps({'pools':pools,'layouts':layouts,'area_definition':'Enclosed interior floor tiles including furniture footprints; not unobstructed walking area. Double-decker counts both floors; shared semi current includes runtime projection.'},indent=2)+'\n')
# Markdown index with exact registration links, every alias, slot distribution and images.
def srclink(r,vehicle=None):
 path=Path(r['source']);text=path.read_text().splitlines();line=next((i for i,s in enumerate(text,1)if '"'+(vehicle or r['vehicle'])+'"'in s),r['line'])
 return f"[{vehicle or r['vehicle']}]({path}:{line})"
md=['# Nomad Wheels / RV Interior layout catalogue — 2026-10-24','',
'Private compiled-map research. Original RV Interior 1.4.14: **Maxwelt and RobRendell**; see [upstream attribution](../../UPSTREAM.md). No gameplay layout, save, enabled-mod list, Git index or deployment was changed by this catalogue.','',
'**37 current pools / 172 exact script registrations; 143 globally unique interior templates, 140 occurring in current pools.** Two additional pools are vanilla-addon references with no current registration. A shared theme is drawn once, while every pool and physical slot remains listed. “Current” means available through the working registration if that exact vehicle exists; it does not claim every legacy vehicle mod is installed.','',
'**Floor size means enclosed floor tiles, including furniture footprints**, not free walking area. The double-decker has two 24-tile floors. The yacht has 32 tiles in a 4×9 bounding box. The shared semi currently has 18 compiled tiles plus a 21-tile empty runtime extension; original drawings show 18.','',
'Open [the searchable visual catalogue](catalog.html), or browse by floor size below. All image cards are single-column plans sized for phone viewing. Full cell sprites, native labels and flags appear in the catalogue, JSON and per-size documents.','',
'## Giving feedback','', 'Use the large **L-number** on an image, plus a cell such as **A2** when relevant. The **P-number** identifies a vehicle pool when a layout has several uses. Examples: “L033: remove from P33 / G10”; “L031: keep empty”; “L106: move A2 locker”. IDs are recorded in `layout-ids.json` and remain fixed across follow-up catalogue refreshes; new layouts receive new IDs. No layout changes are applied by this catalogue.', '', '## Browse by floor size','', '| Interior floor tiles | Unique drawings | Current drawings | Contact sheets |','| --- | ---: | ---: | --- |']
byarea=collections.defaultdict(list)
for u in layouts:byarea[u['area']].append(u)
for area,us in sorted(byarea.items()):md.append(f"| {area} | {len(us)} | {sum(u['current']for u in us)} | [{area}-tile diagrams](size-{area:02}.md) |")
md+=['','## Pool and vehicle index','','Theme counts are unique within each pool. Original slot lists and current slot lists are separate. Links on every script identity point to its exact literal registration; loop call lines are also recorded in the JSON. Multiple aliases do not create more room templates.','']
for p in pools:
 md+=[f"### {p['id']} — {p['vehicle']}",'']
 curr=p['states'].get('current',[]);orig=p['states'].get('original',[])
 md.append(f"Status: {'current'if curr else 'reference addon only'}; original themes {len(orig)}; current themes {len(curr)}.")
 for k in ('current','original','addon'):
  if k in p['registrations']:
   r=p['registrations'][k];md+=['',f"{k.title()} canonical: {srclink(r)}. First entry `{r['entry']}`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`."]
   aliases=p['aliases'].get(k,[])
   md+=['',f"{k.title()} shared identities: "+(', '.join(srclink(r)for r in aliases)if aliases else 'none')+'.']
 md+=['','| Theme / layout | Description | Original slots | Current slots |','| --- | --- | --- | --- |']
 allthemes={}
 for state,gs in p['states'].items():
  for g in gs:
   row=allthemes.setdefault(g['layout_id'],{'title':g['title'],'theme':g['theme']});row[state]=g['slots']
 for lid,row in allthemes.items():md.append(f"| {row['theme']} / [{lid}](catalog.html#{lid}) | {row['title']} | {', '.join(map(str,row.get('original',[])))or '—'} | {', '.join(map(str,row.get('current',[])))or '—'} |")
 md+=['']
(OUT/'index.md').write_text('\n'.join(md).rstrip()+'\n')
for area,us in sorted(byarea.items()):
 md=[f'# {area}-tile interiors','', '[Pool / vehicle index](index.md) · [Visual browser](catalog.html)','']
 for u in us:
  md += [f"## {u['id']} — {u['title']}",'',f"![{u['id']} floor-cell diagram](images/{u['id']}.png)",'']
  for r in u['uses']:md+=[f"- {r['state'].title()}: **{r['pool']} / {r['vehicle']}**, theme {r['theme']}; slots {', '.join(map(str,r['slots']))}."]
  md+=['','Exact non-structural cell contents (multi-tile furniture is listed per sprite, not counted as separate beds):','']
  for c in u['furniture']:
   cell=chr(65+c['x'])+str(c['y']+1)+(f" / deck {c['z']}"if c['z']else'')
   md.append('- '+cell+': '+'; '.join(label(t)+f' (`{t}`)'for t in c['sprites'])+'.')
  if not u['furniture']:md.append('No non-structural furniture or litter.')
  md+=['']
 (OUT/f'size-{area:02}.md').write_text('\n'.join(md).rstrip()+'\n')
# Self-contained local browser. No network or game access.
escape=html.escape
cards=[]
for u in layouts:
 uses=''.join('<li>'+escape(f"{r['state'].title()} · {r['pool']} · {r['vehicle']} · {r['theme']} · slots {','.join(map(str,r['slots']))}")+'</li>'for r in u['uses'])
 rows=''.join('<tr><td>'+escape(chr(65+c['x'])+str(c['y']+1)+f" / z{c['z']}")+'</td><td>'+'<br>'.join(escape(label(t))+' <code>'+escape(t)+'</code>'for t in c['sprites'])+'</td></tr>'for c in u['furniture'])
 source_links=[]
 for pid in sorted(set(r['pool']for r in u['uses'])):
  pool=next(p for p in pools if p['id']==pid)
  for state in ('current','original','addon'):
   if state in pool['registrations']:
    r=pool['registrations'][state];source_links.append(f'<a href="{escape(r["source"])}#L{r["line"]}">{pid} {state} source</a>')
 cards.append(f'<article id="{u["id"]}" data-area="{u["area"]}" data-current="{str(u["current"]).lower()}" data-text="{escape(json.dumps(u).lower())}"><h2>{u["id"]} · {escape(u["title"])}</h2><p>{u["area"]} interior floor tiles · '+escape(', '.join(u['flags'])or 'equipped / specialist')+f'</p><img loading="lazy" src="images/{u["id"]}.png" alt="{escape(u["title"])} floor diagram"><ul>{uses}</ul><details><summary>Exact native furniture / appliances / storage</summary><table>{rows}</table></details><p>'+ ' · '.join(source_links)+'</p></article>')
ht='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Nomad Wheels interior catalogue</title><style>
body{font:17px/1.5 system-ui;margin:0;background:#f5f3ee;color:#223441}header,main{max-width:950px;padding:20px;margin:auto}h1{font-size:29px}h2{font-size:24px}a{color:#075e83}label{display:block}select,input{font:inherit;padding:10px;max-width:100%;box-sizing:border-box}nav{display:flex;gap:15px;flex-wrap:wrap}article{padding:25px 0;border-top:1px solid #c5cbc9}img{display:block;max-width:100%;width:620px;height:auto;margin:auto}code{overflow-wrap:anywhere;font-size:14px}td{vertical-align:top;padding:8px;border-bottom:1px solid #ccd0ce}ul{padding-left:23px;overflow-wrap:anywhere}summary{padding:12px 0;cursor:pointer}article[hidden]{display:none}</style>
<header><h1>Nomad Wheels / RV Interior</h1><p>143 unique interior templates · 37 current pools · 172 exact vehicle registrations</p><p>Floor tiles include furniture footprints. Plans show original compiled contents and current curated/custom templates; native pathfinding and stock are separate checks.</p><p><a href="index.md">Every pool, alias, original/current slot and source link</a> · <a href="methodology.md">Verification / limits</a> · <a href="recommendations.md">Pruning shortlist</a></p>
<nav><label>Floor size<br><select id="area"><option value="">All sizes</option>AREAOPTIONS</select></label><label>Status<br><select id="status"><option value="">All current and reference</option><option value="true">Occurs in current pools</option><option value="false">Reference only</option></select></label><label>Layout, pool, vehicle or furniture<br><input id="query" type="search" placeholder="e.g. P33, litter, oven"></label></nav><p id="count" aria-live="polite"></p></header><main>CARDS</main><footer style="padding:25px;text-align:center">Original RV Interior 1.4.14: Maxwelt and RobRendell. Private research; preserve upstream attribution.</footer><script>
const articles=[...document.querySelectorAll('article')],area=document.getElementById('area'),status=document.getElementById('status'),query=document.getElementById('query');
function filter(){let n=0;for(const c of articles){c.hidden=!!((area.value&&c.dataset.area!==area.value)||(status.value&&c.dataset.current!==status.value)||(query.value&&!c.dataset.text.includes(query.value.toLowerCase())));if(!c.hidden)n++;}document.getElementById('count').textContent=n+' matching layouts';}
for(const el of [area,status,query])el.addEventListener('input',filter);filter();
</script></html>'''.replace('AREAOPTIONS',''.join(f'<option value="{x}">{x} tiles</option>'for x in byarea)).replace('CARDS','\n'.join(cards))
(OUT/'catalog.html').write_text(ht)
print('Rendered',len(layouts),'single-layout cards,',len(byarea),'floor-size documents and pool/vehicle index')
