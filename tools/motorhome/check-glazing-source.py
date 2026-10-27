"""Verify pane ownership/probe anchors against immutable approved geometry.

The living pane leading edge crosses Z=0. Native ownership must cover the
entire pane, rather than following an assumed model-centre cab boundary.
"""
import json,re,sys
from pathlib import Path
from bodywork_contract import committed
from door_geometry import faces

source=json.loads(committed('7f1816e','tools/motorhome/finished-native-assets.json'))
reports=[]
for asset in source['assets']:
    ownership=json.loads(committed('7f1816e',asset['ownership_path']))
    polygons,_=faces(committed('7f1816e','common/media/models_X/vehicles/'+asset['name']+'.fbx'))
    glass={m['tile'] for m in asset['materials'] if m['surface']=='glass'};panes={}
    for owner in ownership['owners']:
        points=[]
        for polygon in polygons[slice(*owner['faces'])]:
            u,v=polygon[0]['uv'][0]
            if int(u*8)+int(v*16)*8 in glass:points.extend(c['p'] for c in polygon)
        if not points:continue
        lo=[min(p[i] for p in points) for i in range(3)];hi=[max(p[i] for p in points) for i in range(3)]
        # Blender suffixes continue across color/armour objects. Normalize by
        # semantic owner order within each vehicle, not the literal suffix.
        base=re.sub(r'\.\d+$','',owner['name'])
        ordinal=sum(re.sub(r'\.\d+$','',key)==base for key in panes)
        key=base+('.%03d'%ordinal if ordinal else '')
        panes[key]=dict(min=lo,max=hi,group=owner['door_group'],source_owner=owner['name'])
    armored='Armored' in asset['name']
    assert len(panes)==(6 if armored else 8),(asset['name'],list(panes))
    scale=1.18 if asset['large'] else 1.0
    cab=panes['Single continuous wraparound windshield']
    assert cab['max'][2] < -9*scale
    leading=0
    for name,pane in panes.items():
        if not name.startswith(('Original living area window','Living glazing behind barricade')):continue
        assert pane['min'][2]>-9*scale and pane['max'][2]<26.5*scale
        if pane['min'][2]<0<pane['max'][2]:leading+=1
        assert pane['group']=='fixed'
    assert leading==2,'Both living front edges must be checked'
    # Independent source bounds for the CGL state probes and crack origins.
    living='Living glazing behind barricade' if armored else 'Original living area window'
    side_x=10.52 if armored else 10.87
    rear='Rear door glazing behind barricade' if armored else 'Rear window.001'
    rear_z=27.47 if armored else 27.58
    anchors=[('Single continuous wraparound windshield',(0,16,-26.95*scale)),
        ('Single continuous wraparound windshield',(-10.9,16,-19.3*scale)),
        ('Single continuous wraparound windshield',(10.9,16,-19.3*scale)),
        (living,(-side_x,16,-2.9*scale)),
        (living+'.002',(side_x,16,-2.9*scale)),
        (living,(-side_x,15.8,3*scale)),
        (living+'.001',(-side_x,15.8,18.1*scale)),
        (rear,(.5,15.9,rear_z*scale))]
    if not armored:anchors += [('Rear window',(-5.7,15.9,27.3*scale)),('Rear window.002',(5.7,15.9,27.3*scale))]
    for name,point in anchors:
        pane=panes[name]
        assert all(pane['min'][i]-.01<=point[i]<=pane['max'][i]+.01 for i in range(3)),(asset['name'],name,'Probe is outside its source glass bounds')
    assert panes[rear]['group']=='rear'
    if not armored:assert panes['Rear window']['group']==panes['Rear window.002']['group']=='fixed'
    reports.append(dict(name=asset['name'],pane_owners=panes,checked_anchors=len(anchors),negative_z_living_edges=leading))
result=dict(source_commit='7f1816e',scope='immutable source bounds; actual fragment matrix behavior is checked by OpenGL and native review',assets=reports)
if len(sys.argv)>1:Path(sys.argv[1]).write_text(json.dumps(result,indent=2)+'\n')
print('PASS',len(reports),'variants,',sum(r['checked_anchors'] for r in reports),'pane/probe anchors, 16 living leading edges crossing Z=0, and fixed/moving rear ownership')
