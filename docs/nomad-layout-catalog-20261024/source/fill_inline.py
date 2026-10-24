from pathlib import Path
import runpy,json,collections
m=runpy.run_path(str(Path(__file__).with_name('present.py')));p=Path('/Users/visinescu/Zomboid/mods/RVInteriorRepair/docs/nomad-layout-catalog-20261024');a=json.loads((p/'catalog.json').read_text());data={'pools':[{'id':x['id'],'vehicle':x['vehicle']}for x in a['pools']],'layouts':[]}
for u in a['layouts']:
 row={k:u[k]for k in ('id','title','area','custom','current','flags','size','entry','uses')};row['cells']=[]
 for c in u['cells']:
  sprites=next((f['sprites']for f in u['furniture']if(f['x'],f['y'],f['z'])==(c['x'],c['y'],c['z'])),[])
  labels=[m['short'](t)for t in sprites];cnt=collections.Counter(labels);short=[s+(f' ×{n}'if n>1 else '')for s,n in cnt.items()]
  kind=next(({'Bed':'bed','Bunk':'bed','Mattress':'bed','Fridge':'cold','Freezer':'cold','Oven':'cooking','Micro':'cooking','Toaster':'cooking','Water':'water','Sink':'water','Litter':'litter','Crate':'storage','Box':'storage','Locker':'storage','Wardrobe':'storage','Shelf':'storage','Upper':'storage'}.get(s)for s in labels if s in {'Bed','Bunk','Mattress','Fridge','Freezer','Oven','Micro','Toaster','Water','Sink','Litter','Crate','Box','Locker','Wardrobe','Shelf','Upper'}),'')
  row['cells'].append({'x':c['x'],'y':c['y'],'z':c['z'],'short':short,'kind':kind,'edges':c.get('internal_edges',[]),'objects':[{'sprite':t,'name':m['label'](t)}for t in sprites]})
 data['layouts'].append(row)
s=(p/'source/inline-template.html').read_text().replace('CATALOG_DATA',json.dumps(data,separators=(',',':')).replace('</','<\\/'))
(p/'inline-view.html').write_text(s)
print('Inline catalogue bytes',len(s.encode()))
