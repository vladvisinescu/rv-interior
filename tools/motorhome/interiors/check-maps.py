"""Check staged new maps independently, including corrupt footprint controls."""
from pathlib import Path
import copy,json,sys
from map_contract import read_header,read_pack,verify
stage=Path(sys.argv[1]).resolve();maps=stage/'common/media/maps/vehicle_interior';results=[]
for family,cell in [('compact',(107,54)),('large',(111,54))]:
    name='_'.join(map(str,cell));palette,rooms=read_header((maps/(name+'.lotheader')).read_bytes())
    grid=read_pack((maps/('world_'+name+'.lotpack')).read_bytes(),palette);report=verify(rooms,grid,family);controls=[]
    x,y,w,h=rooms[0][1]
    for fault in ('blocked aisle','missing roof','half sleeping object','lamp without surface'):
        altered=grid.copy()
        if fault=='blocked aisle':altered[x+1,y+1,0]+=('carpentry_01_16',)
        elif fault=='missing roof':del altered[x+1,y+1,1]
        elif fault=='half sleeping object':
            at=(x,y+4,0) if family=='compact' else (x+2,y+7,0);altered[at]=tuple(s for s in altered[at] if not ('carpentry_02_' in s or 'furniture_bedding_' in s))
        else:altered[x,y,0]=tuple(s for s in altered[x,y,0] if s!='carpentry_01_16')
        try:verify(rooms,altered,family)
        except (AssertionError,KeyError):controls.append(fault)
        else:raise AssertionError('Accepted '+fault)
    for cx in range(cell[0]-1,cell[0]+2):
        for cy in range(cell[1]-1,cell[1]+2):
            if (cx,cy)==cell:continue
            pal,rr=read_header((maps/(str(cx)+'_'+str(cy)+'.lotheader')).read_bytes());assert not rr and pal==['f_rvinterior1_0']
    report['negative_controls']=controls;results.append(report)
(stage/'map-checks.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results,indent=2))
