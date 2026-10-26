"""Independent native contact invariants; no Blender or game dependency."""
import hashlib
import json
import math
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tests'))
from fbx_mesh import nodes,walk
from png_rgba import rgba8_png


def digest(blob):return hashlib.sha256(blob).hexdigest()


def protected_signature(blob):
    tree=nodes(blob)
    for name,props,children in walk(tree):
        if name=='Geometry':
            children[:]=[n for n in children if not(n[0] in ('LayerElementUV','Layer') and n[1]==[1])]
    return digest(json.dumps(tree,separators=(',',':'),default=lambda b:dict(bytes=b.hex())).encode())


def rgb_signature(rows):
    rgb=bytearray()
    for row in rows:
        out=bytearray(len(row)//4*3)
        for i in range(3):out[i::3]=row[i::4]
        rgb.extend(out)
    return digest(rgb)


def corners(blob):
    g=next(n for n in walk(nodes(blob)) if n[0]=='Geometry')
    fields={n:p[0] for n,p,c in g[2] if n in ('Vertices','PolygonVertexIndex')}
    layers={p[0]:{n:q[0] for n,q,c in children} for n,p,children in g[2] if n=='LayerElementUV'}
    assert set(layers)=={0,1}, 'Primary and contact channels required'
    contact=layers[1]
    assert contact['MappingInformationType']==b'ByPolygonVertex' and contact['ReferenceInformationType']==b'IndexToDirect'
    assert len(contact['UVIndex'])==len(fields['PolygonVertexIndex'])
    assert len(contact['UV'])%2==0
    count=len(contact['UV'])//2
    assert all(0<=i<count for i in contact['UVIndex'])
    coords=list(zip(contact['UV'][::2],contact['UV'][1::2]))
    assert all(math.isfinite(u) and math.isfinite(v) and ((u==v==-1) or (0<=u<=1 and 0<=v<=.5)) for u,v in coords)
    chart=[coords[i] for i in contact['UVIndex']]
    assert sum(u>=0 for u,v in chart)>1000 and sum(u<0 for u,v in chart)>500
    faces=[];face=[]
    for ci,raw in enumerate(fields['PolygonVertexIndex']):
        vi=raw if raw>=0 else -raw-1
        face.append(dict(p=fields['Vertices'][vi*3:vi*3+3],uv=chart[ci],corner=ci))
        if raw<0:faces.append(face);face=[]
    assert not face
    return fields,layers,faces


def sample_roof(rows,faces,ownership):
    roof=next(o for o in ownership['owners'] if o['name'].startswith('Dead flat roof'))
    ac=next(o for o in ownership['owners'] if o['name'].startswith('Small rooftop AC'))
    roof_faces=faces[slice(*roof['faces'])]
    cap_y=max(c['p'][1] for f in roof_faces for c in f)
    ac_points=[c['p'] for f in faces[slice(*ac['faces'])] for c in f]
    lo=[min(p[i] for p in ac_points) for i in range(3)];hi=[max(p[i] for p in ac_points) for i in range(3)]
    assert .01<(lo[1]-cap_y)/10<.08, 'Actual AC/roof joint changed'
    targets=[((lo[0]+hi[0])/2,(lo[2]+hi[2])/2),(hi[0]+5.5,(lo[2]+hi[2])/2)]
    samples=[]
    for x,z in targets:
        hits=[]
        for face in roof_faces:
            if any(abs(c['p'][1]-cap_y)>.001 for c in face):continue
            a=face[0]
            for b,c in zip(face[1:-1],face[2:]):
                dx1,dz1=b['p'][0]-a['p'][0],b['p'][2]-a['p'][2]
                dx2,dz2=c['p'][0]-a['p'][0],c['p'][2]-a['p'][2]
                det=dx1*dz2-dx2*dz1
                if abs(det)<1e-8:continue
                s=((x-a['p'][0])*dz2-dx2*(z-a['p'][2]))/det
                t=(dx1*(z-a['p'][2])-(x-a['p'][0])*dz1)/det
                if s>=-1e-6 and t>=-1e-6 and s+t<=1+1e-6:
                    u,v=[a['uv'][i]+s*(b['uv'][i]-a['uv'][i])+t*(c['uv'][i]-a['uv'][i]) for i in range(2)]
                    assert 0<=u<1 and 0<=v<.5, 'Roof does not receive the real bake'
                    hits.append(rows[int(v*1024)][int(u*1024)*4+3])
        assert hits, 'Missing actual roof cap at the physical sample'
        samples.append(sum(hits)/len(hits))
    assert samples[1]>samples[0]+35, 'Contact does not reach the actual AC/roof recess'
    return dict(ac_recess_visibility=samples[0],adjacent_exposed_visibility=samples[1])


def check_asset(blob,mask,ownership,asset,reference):
    assert protected_signature(blob)==reference['protected_signature'], 'Protected primary geometry/normal/UV/model data changed'
    fields,layers,faces=corners(blob)
    width,height,rows=rgba8_png(mask)
    assert (width,height)==(1024,1024)
    assert rgb_signature(rows)==reference['mask_rgb_sha256'], 'Optical/lamp/material RGB changed'
    assert rows==list(reversed(rows)), 'V-flip-safe mirror lost'
    assert len(fields['PolygonVertexIndex'])<65000, 'Contact seams can exceed native vertex guard'
    tiles={t['tile']:t for t in asset['materials']}
    excluded=0
    for face in faces:
        ci=face[0]['corner'];ui=layers[0]['UVIndex'][ci]
        u,v=layers[0]['UV'][ui*2:ui*2+2];tile=tiles[int(u*8)+int(v*16)*8]
        if tile['surface'] in ('glass','mirror') or tile['lamp'] or any(n in tile['alias'].lower() for n in ('photovoltaic','solar cell grid')):
            assert all(c['uv']==(-1,-1) for c in face), 'Optics/lamp/thin solar face receives contact'
            excluded+=1
    assert excluded>50
    return dict(corners=len(fields['PolygonVertexIndex']),explicitly_excluded_optical_lamp_solar_faces=excluded,
                **sample_roof(rows,faces,ownership))
