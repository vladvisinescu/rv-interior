from pathlib import Path
from io import BytesIO
import struct,json
root=Path('/Users/visinescu/Zomboid/mods/RVInteriorRepair'); media=Path('/Users/visinescu/Applications/PZ Testing/Game/PZ Testing.app/Contents/Java/media');props={}
def parse(path):
 s=BytesIO(path.read_bytes())
 def integer():return struct.unpack('<i',s.read(4))[0]
 def line():return s.readline().decode('utf-8').rstrip('\r\n')
 magic=s.read(4);assert magic==b'tdef',(path,magic)
 v,n=integer(),integer();print(path.name,v,n)
 for j in range(n):
  name,img=line(),line();w,h,id,count=integer(),integer(),integer(),integer(); assert 0<count<100000,(name,count)
  for i in range(count):
   d={}
   for p in range(integer()):
    key=line();value=line();d[key]=value
   props.setdefault(name+'_'+str(i),{}).update(d)
 assert s.tell()==len(s.getbuffer()),(path,s.tell(),len(s.getbuffer()))
for name in ['newtiledefinitions.tiles','tiledefinitions_noiseworks.patch.tiles','tiledefinitions_overlays.tiles']:parse(media/name)
parse(root/'common/media/rvinterior.tiles')
(root/'docs/nomad-layout-catalog-20261024/asset-properties-all-temporary.json').write_text(json.dumps(props,indent=2)+'\n')
for t in ['rvinterior3_0','rvinterior3_2','rvinterior3_3','carpentry_01_48','stashes_01_18','industry_02_51','location_shop_mall_01_19']:print(t,props.get(t))
