"""Append opaque fixed guard faces without round-tripping original FBX data.

All original control points, polygon order and corner attributes stay intact.
Only static meshes are supported; rigged leaves are deliberately refused.
"""
import struct
from contact_fbx import array
from door_geometry import faces, nodes, walk

def append_guard(blob,guard):
    decoded=nodes(blob)
    assert not any(n=='Deformer' for n,p,c in walk(decoded)), 'Never append unweighted faces to a rigged leaf'
    old,fields=faces(blob);vertices=list(fields['Vertices']);indices=list(fields['PolygonVertexIndex'])
    normals=[v for f in old for c in f for v in c['n']]
    uvs=[[v for f in old for c in f for v in c['uv'][layer]] for layer in range(2)]
    for face in guard:
        for i,c in enumerate(face):
            vi=len(vertices)//3;vertices.extend(c['p']);indices.append(-vi-1 if i==len(face)-1 else vi)
            normals.extend(c['n'])
            for layer in range(2):uvs[layer].extend(c['uv'][layer])
    assert len(indices)<65000,'Guard exceeds native per-mesh vertex guard'
    wide=struct.unpack_from('<I',blob,23)[0]>=7500;header,size=('<QQQB',25) if wide else ('<IIIB',13)
    def parse(pos):
        end,count,length,nlen=struct.unpack_from(header,blob,pos)
        if not end:return None,pos+size
        pos+=size;name=blob[pos:pos+nlen];pos+=nlen;props=blob[pos:pos+length];pos+=length;children=[]
        while pos<end-size:
            child,pos=parse(pos)
            if child:children.append(child)
        return dict(name=name,count=count,props=props,children=children,tail=blob[pos:end]),end
    tree=[];pos=27
    while True:
        node,end=parse(pos)
        if node is None:break
        tree.append(node);pos=end
    footer=blob[pos:]
    def visit(ns):
        for n in ns:yield n;yield from visit(n['children'])
    geometry=next(n for n in visit(tree) if n['name']==b'Geometry')
    for n in geometry['children']:
        if n['name']==b'Vertices':n['props']=array('d',vertices)
        elif n['name']==b'PolygonVertexIndex':n['props']=array('i',indices)
        elif n['name']==b'LayerElementNormal':next(c for c in n['children'] if c['name']==b'Normals')['props']=array('d',normals)
        elif n['name']==b'LayerElementUV':
            layer=struct.unpack_from('<i',n['props'],1)[0]
            for c in n['children']:
                if c['name']==b'UV':c['props']=array('d',uvs[layer])
                elif c['name']==b'UVIndex':c['props']=array('i',range(len(indices)))
    # Edge arrays are authoring aids, unused by triangle import. Leaving a partial
    # edge table would misdescribe the augmented mesh, so omit it explicitly.
    geometry['children']=[n for n in geometry['children'] if n['name']!=b'Edges']
    def encode(n,pos):
        offset=pos+size+len(n['name'])+len(n['props']);parts=[]
        for child in n['children']:
            part=encode(child,offset);parts.append(part);offset+=len(part)
        content=n['props']+b''.join(parts)+n['tail']
        return struct.pack(header,pos+size+len(n['name'])+len(content),n['count'],len(n['props']),len(n['name']))+n['name']+content
    result=[blob[:27]];pos=27
    for n in tree:
        part=encode(n,pos);result.append(part);pos+=len(part)
    return b''.join(result)+footer
