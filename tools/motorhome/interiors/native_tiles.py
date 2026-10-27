"""Read actual B42 tile definitions/patches for bounded layout footprint checks."""
from pathlib import Path
import hashlib,struct
GAME=Path('/Users/visinescu/Applications/PZ Testing/Game/PZ Testing.app/Contents/Java/media')
def catalogue():
    props={};sources=[]
    for filename in ('newtiledefinitions.tiles','tiledefinitions_erosion.tiles','tiledefinitions_noiseworks.patch.tiles'):
        data=(GAME/filename).read_bytes();offset=4
        def integer():
            nonlocal offset
            value=struct.unpack_from('<i',data,offset)[0];offset+=4;return value
        def string():
            nonlocal offset
            end=data.index(b'\n',offset);value=data[offset:end].decode();offset=end+1;return value
        assert data[:4]==b'tdef' and integer()==1
        sheets=integer()
        for _ in range(sheets):
            sheet=string();texture=string();width=integer();height=integer();identity=integer();count=integer()
            for index in range(count):
                fields={}
                for _ in range(integer()):key=string();fields[key]=string()
                props.setdefault(sheet+'_'+str(index),{}).update(fields)
        assert offset==len(data),'Incomplete tile-definition parse'
        sources.append(dict(file=filename,sha256=hashlib.sha256(data).hexdigest(),sheets=sheets))
    return props,sources
