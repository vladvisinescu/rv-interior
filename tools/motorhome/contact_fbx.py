"""Add one corner UV channel without re-exporting protected native FBX arrays.

Only a LayerElementUV and its Layer declaration are added. Existing property
bytes, animation/model connections and footer are retained; node offsets adjust.
The independent asset checker compares the decoded primary arrays afterwards.
"""
import copy
import struct
import zlib


def string(value):
    return b'S'+struct.pack('<I',len(value))+value


def array(kind, values):
    packed=zlib.compress(struct.pack('<'+str(len(values))+kind,*values))
    return kind.encode()+struct.pack('<III',len(values),1,len(packed))+packed


def add_contact_uv(blob, coordinates):
    assert blob.startswith(b'Kaydara FBX Binary  \x00\x1a\x00')
    wide=struct.unpack_from('<I',blob,23)[0]>=7500
    header,size=('<QQQB',25) if wide else ('<IIIB',13)

    def parse(pos):
        end,count,length,nlen=struct.unpack_from(header,blob,pos)
        if not end:return None,pos+size
        pos+=size
        name=blob[pos:pos+nlen];pos+=nlen
        properties=blob[pos:pos+length];pos+=length
        children=[]
        while pos<end-size:
            child,pos=parse(pos)
            if child is not None:children.append(child)
        return dict(name=name,count=count,properties=properties,children=children,tail=blob[pos:end]),end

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

    geometries=[n for n in walk(tree) if n['name']==b'Geometry']
    assert len(geometries)==1
    geometry=geometries[0]
    polygons=next(n for n in geometry['children'] if n['name']==b'PolygonVertexIndex')
    assert len(coordinates)==struct.unpack_from('<I',polygons['properties'],1)[0], 'One UV per original corner'
    layers=[n for n in geometry['children'] if n['name']==b'LayerElementUV']
    assert len(layers)==1, 'Derive contact once from the frozen primary-only export'
    assert layers[0]['properties']==b'I'+struct.pack('<i',0)
    assert all((u==v==-1) or (0<=u<=1 and 0<=v<=.5) for u,v in coordinates)
    uv=copy.deepcopy(layers[0]);uv['properties']=b'I'+struct.pack('<i',1)
    fields={n['name']:n for n in uv['children']}
    fields[b'Name']['properties']=string(b'NomadContact')
    fields[b'MappingInformationType']['properties']=string(b'ByPolygonVertex')
    fields[b'ReferenceInformationType']['properties']=string(b'IndexToDirect')
    fields[b'UV']['properties']=array('d',[x for pair in coordinates for x in pair])
    fields[b'UVIndex']['properties']=array('i',list(range(len(coordinates))))
    geometry['children'].append(uv)
    old_layer=next(n for n in geometry['children'] if n['name']==b'Layer')
    layer=copy.deepcopy(old_layer);layer['properties']=b'I'+struct.pack('<i',1)
    elements=[n for n in layer['children'] if n['name']==b'LayerElement']
    element=next(n for n in elements if any(c['name']==b'Type' and c['properties']==string(b'LayerElementUV') for c in n['children']))
    for child in element['children']:
        if child['name']==b'TypedIndex':child['properties']=b'I'+struct.pack('<i',1)
    layer['children']=[n for n in layer['children'] if n['name']!=b'LayerElement']+[element]
    geometry['children'].append(layer)

    def encode(node,pos):
        offset=pos+size+len(node['name'])+len(node['properties']);parts=[]
        for child in node['children']:
            encoded=encode(child,offset);parts.append(encoded);offset+=len(encoded)
        content=node['properties']+b''.join(parts)+node['tail']
        end=pos+size+len(node['name'])+len(content)
        return struct.pack(header,end,node['count'],len(node['properties']),len(node['name']))+node['name']+content

    output=[blob[:27]];pos=27
    for node in tree:
        encoded=encode(node,pos);output.append(encoded);pos+=len(encoded)
    return b''.join(output)+footer
