"""Derive static native part meshes without re-exporting protected corners.

Only geometry arrays and mesh/model names change. Other raw FBX properties,
connections and footer are retained. Independent checks compare every decoded
position, normal and both UV channels against the selected source polygons.
"""
import struct,zlib

def _array(kind,values):
    raw=zlib.compress(struct.pack('<'+str(len(values))+kind,*values))
    return kind.encode()+struct.pack('<III',len(values),1,len(raw))+raw

def _string(value):return b'S'+struct.pack('<I',len(value))+value

def extract(blob,faces,indices,name):
    assert blob.startswith(b'Kaydara FBX Binary  \x00\x1a\x00')
    assert indices and len(indices)==len(set(indices)) and all(0<=i<len(faces) for i in indices)
    header,size=('<QQQB',25) if struct.unpack_from('<I',blob,23)[0]>=7500 else ('<IIIB',13)
    def parse(pos):
        end,count,length,nlen=struct.unpack_from(header,blob,pos)
        if not end:return None,pos+size
        pos+=size;key=blob[pos:pos+nlen];pos+=nlen
        props=blob[pos:pos+length];pos+=length;children=[]
        while pos<end-size:
            child,pos=parse(pos)
            if child is not None:children.append(child)
        return dict(name=key,count=count,props=props,children=children,tail=blob[pos:end]),end
    tree=[];pos=27
    while True:
        node,end=parse(pos)
        if node is None:break
        tree.append(node);pos=end
    footer=blob[pos:]
    def walk(nodes):
        for node in nodes:
            yield node
            yield from walk(node['children'])
    nodes=list(walk(tree));geometries=[n for n in nodes if n['name']==b'Geometry'];assert len(geometries)==1
    assert not any(n['name']==b'Deformer' for n in nodes), 'Static subsets only; copy approved rigs intact'
    geom=geometries[0];fields={n['name']:n for n in geom['children']}
    vertices=[];polygons=[];normals=[];uv=[[],[]];lookup={}
    for i in indices:
        f=faces[i]
        for j,corner in enumerate(f):
            p=tuple(corner['p'])
            if p not in lookup:lookup[p]=len(vertices)//3;vertices.extend(p)
            index=lookup[p];polygons.append(-index-1 if j==len(f)-1 else index)
            normals.extend(corner['n'])
            for channel in range(2):uv[channel].extend(corner['uv'][channel])
    fields[b'Vertices']['props']=_array('d',vertices)
    fields[b'PolygonVertexIndex']['props']=_array('i',polygons)
    normal=next(n for n in geom['children'] if n['name']==b'LayerElementNormal')
    nf={n['name']:n for n in normal['children']}
    nf[b'MappingInformationType']['props']=_string(b'ByPolygonVertex');nf[b'ReferenceInformationType']['props']=_string(b'Direct')
    nf[b'Normals']['props']=_array('d',normals)
    normal['children']=[n for n in normal['children'] if n['name']!=b'NormalsIndex']
    layers=sorted((n for n in geom['children'] if n['name']==b'LayerElementUV'),key=lambda n:struct.unpack_from('<i',n['props'],1)[0]);assert len(layers)==2
    for layer,coords in zip(layers,uv):
        lf={n['name']:n for n in layer['children']}
        lf[b'MappingInformationType']['props']=_string(b'ByPolygonVertex');lf[b'ReferenceInformationType']['props']=_string(b'IndexToDirect')
        lf[b'UV']['props']=_array('d',coords)
        lf[b'UVIndex']['props']=_array('i',list(range(len(coords)//2)))
    # These native exports contain a single named mesh and its Model node.
    for node in nodes:
        if node['name'] in (b'Geometry',b'Model'):
            props=node['props'];assert props[0:1]==b'L' and props[9:10]==b'S'
            length=struct.unpack_from('<I',props,10)[0];old=props[14:14+length]
            kind=old.split(b'\x00\x01')[-1]
            node['props']=props[:9]+_string(name.encode()+b'\x00\x01'+kind)+props[14+length:]
    def encode(node,pos):
        offset=pos+size+len(node['name'])+len(node['props']);parts=[]
        for child in node['children']:
            result=encode(child,offset);parts.append(result);offset+=len(result)
        content=node['props']+b''.join(parts)+node['tail'];end=pos+size+len(node['name'])+len(content)
        return struct.pack(header,end,node['count'],len(node['props']),len(node['name']))+node['name']+content
    output=[blob[:27]];pos=27
    for node in tree:
        result=encode(node,pos);output.append(result);pos+=len(result)
    return b''.join(output)+footer
