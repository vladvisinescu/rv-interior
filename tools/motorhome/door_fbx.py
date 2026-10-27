"""Restore exact source corner attributes on a fresh staged rigid-door export.

The skeleton/take remains Blender's export. Geometry is a partition of the
frozen complete body, never inferred by nearest bounds or rebuilt materials.
"""
import math,struct
from contact_fbx import array,string


def rewrite_geometry(blob,positions,normals=None,uvs=None):
    wide=struct.unpack_from('<I',blob,23)[0]>=7500
    header,size=('<QQQB',25) if wide else ('<IIIB',13)
    def parse(pos):
        end,count,length,nlen=struct.unpack_from(header,blob,pos)
        if not end:return None,pos+size
        pos+=size;name=blob[pos:pos+nlen];pos+=nlen
        props=blob[pos:pos+length];pos+=length;children=[]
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
    def walk(nodes):
        for n in nodes:yield n;yield from walk(n['children'])
    geometry=[n for n in walk(tree) if n['name']==b'Geometry'];assert len(geometry)==1
    children=geometry[0]['children']
    old_positions=next(n for n in children if n['name']==b'Vertices')['props']
    corner_count=struct.unpack_from('<I',next(n for n in children if n['name']==b'PolygonVertexIndex')['props'],1)[0]
    assert len(positions)*3==struct.unpack_from('<I',old_positions,1)[0],'Preserve control-vertex count and all skin weights'
    assert all(len(p)==3 and all(math.isfinite(v) for v in p) for p in positions),'Finite 3D positions required'
    if normals is not None:
        assert len(normals)==corner_count and all(len(n)==3 and all(math.isfinite(v) for v in n) and abs(sum(v*v for v in n)-1)<.0001 for n in normals)
    if uvs is not None:
        assert len(uvs)==2 and all(len(layer)==corner_count and all(len(uv)==2 and all(math.isfinite(v) for v in uv) for uv in layer) for layer in uvs)
    next(n for n in children if n['name']==b'Vertices')['props']=array('d',[v for p in positions for v in p])
    if normals is not None:
        normal=next(n for n in children if n['name']==b'LayerElementNormal')
        fields={n['name']:n for n in normal['children']}
        fields[b'MappingInformationType']['props']=string(b'ByPolygonVertex')
        fields[b'ReferenceInformationType']['props']=string(b'Direct')
        fields[b'Normals']['props']=array('d',[v for p in normals for v in p])
        normal['children']=[n for n in normal['children'] if n['name']!=b'NormalsIndex']
    if uvs is not None:
        layers=[n for n in children if n['name']==b'LayerElementUV'];assert len(layers)==2
        for layer,values in zip(layers,uvs):
            fields={n['name']:n for n in layer['children']}
            fields[b'MappingInformationType']['props']=string(b'ByPolygonVertex')
            fields[b'ReferenceInformationType']['props']=string(b'IndexToDirect')
            fields[b'UV']['props']=array('d',[v for p in values for v in p])
            fields[b'UVIndex']['props']=array('i',list(range(len(values))))
    def encode(node,pos):
        offset=pos+size+len(node['name'])+len(node['props']);parts=[]
        for child in node['children']:
            part=encode(child,offset);parts.append(part);offset+=len(part)
        content=node['props']+b''.join(parts)+node['tail']
        return struct.pack(header,pos+size+len(node['name'])+len(content),node['count'],len(node['props']),len(node['name']))+node['name']+content
    result=[blob[:27]];pos=27
    for node in tree:
        part=encode(node,pos);result.append(part);pos+=len(part)
    return b''.join(result)+footer
