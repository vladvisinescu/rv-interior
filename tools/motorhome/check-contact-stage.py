"""Check a staged contact delivery against the immutable pre-contact baseline."""
import json
from pathlib import Path
import struct
import subprocess
import sys
import zlib

from contact_contract import check_asset,corners,digest,rgba8_png,ROOT
from contact_fbx import add_contact_uv

stage=Path(sys.argv[1]).resolve()
manifest=json.loads((stage/'manifest.json').read_text())
reference_path=Path(__file__).with_name('contact-reference.json')
reference=json.loads(reference_path.read_text());assert reference['commit']=='788c7bc'


def mask_bytes(rows):
    def chunk(kind,value):return struct.pack('>I',len(value))+kind+value+struct.pack('>I',zlib.crc32(kind+value)&0xffffffff)
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',1024,1024,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(b'\0'+r for r in rows)))+chunk(b'IEND',b'')


reports=[]
for asset in manifest['assets']:
    name=asset['name'];ref=reference['assets'][name]
    assert asset['surface']['source_fbx_sha256']==ref['fbx_sha256']
    assert asset['surface']['source_mask_sha256']==ref['mask_sha256']
    blob=(stage/'models'/(name+'.fbx')).read_bytes();mask=(stage/'textures'/(name+'_Mask.png')).read_bytes()
    assert digest(blob)==asset['fbx_sha256'] and digest(mask)==asset['texture_sha256']['mask']
    ownership=(stage/asset['ownership_file']).read_bytes()
    assert digest(ownership)==asset['ownership_sha256']==ref['ownership_sha256']
    owners=json.loads(ownership)
    for suffix,key in (('','color'),('_Lights','lights')):
        assert digest((stage/'textures'/(name+suffix+'.png')).read_bytes())==ref[key+'_sha256']
    result=check_asset(blob,mask,owners,asset,ref)
    negatives=[]
    if '--negative-controls' in sys.argv and not reports:
        baseline=subprocess.check_output(['git','show','788c7bc:common/media/models_X/vehicles/'+name+'.fbx'],cwd=ROOT)
        assert digest(baseline)==ref['fbx_sha256']
        _,_,rows=rgba8_png(mask)
        changed=[bytearray(r) for r in rows];changed[0][0]^=1
        flat=[bytearray(r) for r in rows]
        for row in flat:row[3::4]=bytes([255])*1024
        sys.path.insert(0,str(ROOT/'tools/cortado'))
        from fbx_normals import native_normal_bytes
        from fbx_mesh import nodes,walk
        normal=next(n for n in walk(nodes(blob)) if n[0]=='Normals')[1][0]
        rotated=list(normal);rotated[:3]=[normal[1],normal[2],normal[0]]
        controls=[('changed normal',native_normal_bytes(blob,rotated),mask),
                  ('missing contact UV',baseline,mask),('changed RGB role mask',blob,mask_bytes(changed)),
                  ('flat contact visibility',blob,mask_bytes(flat))]
        fields,layers,faces=corners(blob)
        coords=[tuple(layers[1]['UV'][i*2:i*2+2]) for i in layers[1]['UVIndex']]
        tiles={t['tile']:t for t in asset['materials']}
        for face in faces:
            ci=face[0]['corner'];ui=layers[0]['UVIndex'][ci];u,v=layers[0]['UV'][ui*2:ui*2+2]
            if tiles[int(u*8)+int(v*16)*8]['surface']=='glass':
                for c in face:coords[c['corner']]=(.1,.2)
                break
        controls.append(('glass chart',add_contact_uv(baseline,coords),mask))
        for fault,broken_blob,broken_mask in controls:
            try:check_asset(broken_blob,broken_mask,owners,asset,ref)
            except AssertionError:negatives.append(fault)
            else:raise AssertionError('Accepted corrupt '+fault)
    reports.append(dict(name=name,fbx_sha256=asset['fbx_sha256'],mask_sha256=asset['texture_sha256']['mask'],
                        ownership_sha256=asset['ownership_sha256'],negative_controls=negatives,**result))
report=dict(source_sha256=manifest['source_sha256'],reference_sha256=digest(reference_path.read_bytes()),
            scope='protected source arrays, mask RGB, optical exclusions and actual joint contact; native/runtime separate',assets=reports)
(stage/'surface-checks.json').write_text(json.dumps(report,indent=2)+'\n')
print('NOMAD_CONTACT_STAGE_PASS',json.dumps(report))
