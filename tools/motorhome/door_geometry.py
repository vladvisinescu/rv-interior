"""Read exact native corner attributes for independent assembly checks."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tests'))
from fbx_mesh import nodes,walk


def faces(blob):
    geometry=next(n for n in walk(nodes(blob)) if n[0]=='Geometry')
    fields={n:p[0] for n,p,c in geometry[2] if n in ('Vertices','PolygonVertexIndex')}
    layers=[]
    for n,p,c in geometry[2]:
        if n=='LayerElementUV':layers.append((p[0],{n:p[0] for n,p,c in c}))
    layers=[v for k,v in sorted(layers)]
    normal=next(c for n,p,c in geometry[2] if n=='LayerElementNormal')
    normal={n:p[0] for n,p,c in normal}
    assert normal['MappingInformationType']==b'ByPolygonVertex' and normal['ReferenceInformationType']==b'Direct'
    result=[];face=[]
    for ci,raw in enumerate(fields['PolygonVertexIndex']):
        vi=raw if raw>=0 else -raw-1
        face.append(dict(p=fields['Vertices'][vi*3:vi*3+3],n=normal['Normals'][ci*3:ci*3+3],
            uv=[layer['UV'][layer['UVIndex'][ci]*2:layer['UVIndex'][ci]*2+2] for layer in layers],vi=vi))
        if raw<0:result.append(face);face=[]
    assert not face and len(layers)==2
    return result,fields
