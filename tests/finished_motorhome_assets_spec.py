"""Verify the installed finished exports, optical separation and native envelope."""
import hashlib
import json
from pathlib import Path
import struct
import sys
import zlib

from png_rgba import rgba8_png

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools/motorhome'))
from finished_native import GLASS_MASK, MIRROR_MASK, face_uvs, texel, wheel_role
from camper_materials import LIGHT_ZONES
manifest=json.loads((root/'tools/motorhome/finished-native-assets.json').read_text())
for record in manifest['rendering']['shader_files']:
    assert hashlib.sha256((root/record['path']).read_bytes()).hexdigest()==record['sha256']
assert len(manifest['assets'])==8
for asset in manifest['assets']:
    assert asset['physics_wheels']==4
    assert asset['cosmetic_rear_wheels']==(2 if asset['large'] else 0)
    assert 0<asset['vertices']<20000 and 0<asset['faces']<16000
    if asset.get('native_lod'):
        assert len(asset['native_lod'])==32
        assert 0<asset['native_imported_vertices']<65000
        ownership=(root/asset['ownership_path']).read_bytes()
        assert hashlib.sha256(ownership).hexdigest()==asset['ownership_sha256']
        ownership=json.loads(ownership)
        assert ownership['source_sha256']==asset['source_sha256']
        assert len({o['name'] for o in ownership['owners']})==len(ownership['owners'])
        for key in ('vertices','faces','corners'):
            cursor=0
            for owner in ownership['owners']:
                assert owner[key][0]==cursor and owner[key][1]>cursor
                cursor=owner[key][1]
            assert cursor==ownership[key]
        assert ownership['vertices']==asset['vertices'] and ownership['faces']==asset['faces']
        assert sum(o['triangles'] for o in ownership['owners'])==asset['triangles']
        assert {o['door_group'] for o in ownership['owners']}=={'fixed','left_cab','right_cab','rear'}
    assert asset['faces']+asset['skipped_zero_area_faces']==asset['evaluated_faces']
    assert asset['skipped_zero_area_faces']<=256
    assert asset['minimum_uv_inset_px']>=2.5-1e-4
    assert 0<asset['glass_faces']<asset['opaque_faces']
    assert len(asset['materials'])<=64
    assert {m['lamp'] for m in asset['materials'] if m['lamp']}==set(LIGHT_ZONES)
    assert all(not m['surface'] for m in asset['materials'] if m['lamp'])
    low,high=asset['min_m'],asset['max_m']
    assert -1.4<low[0]<high[0]<1.4 and -.8<low[2]<high[2]<3.3
    assert -4.1<low[1]<high[1]<3.6
    for record in asset['files']:
        blob=(root/record['path']).read_bytes()
        assert hashlib.sha256(blob).hexdigest()==record['sha256']
        if record['path'].endswith('.fbx'):
            assert blob.startswith(b'Kaydara FBX Binary  \x00\x1a\x00')
            continue
        width,height,rows=rgba8_png(blob)
        assert (width,height)==(1024,1024)
        is_mask=record['path'].endswith('_Mask.png')
        is_color=not is_mask and not record['path'].endswith('_Lights.png')
        if not (is_mask or is_color):continue
        for tile in asset['materials']:
            x=(tile['tile']%8)*128+64
            # PNG is top-down; both atlas halves carry identical samples.
            y=(tile['tile']//8)*64+32
            pixel=rows[y][x*4:x*4+4]
            if is_mask:
                expected=bytes(round(c*255) for c in tile['mask_rgb'])
                assert max(abs(a-b) for a,b in zip(pixel[:3],expected))<=1
            elif tile['surface']=='glass':
                assert 135<=pixel[3]<=165,'Glazing lost its alpha'
            else:
                assert pixel[3]==255,'Opaque body or lamp became transparent'
assert GLASS_MASK not in [x[1] for x in LIGHT_ZONES.values()]
assert MIRROR_MASK not in [x[1] for x in LIGHT_ZONES.values()]
assert wheel_role(-2.10,True)=='cosmetic' and wheel_role(-1.30,True)=='physics'
assert wheel_role(-1.70,False)=='physics'
# A long thin panel must keep a nonzero UV footprint inside the last atlas tile.
uv=face_uvs([(0,0,0),(0,6,0),(0,6,.01),(0,0,.01)],(1,0,0),63)
assert len(set(uv))==4
assert all(7*128+2.49<=u*1024<=8*128-2.49 and 7*64+2.49<=v*1024<=8*64-2.49 for u,v in uv)
print('Eight finished exports: hashes, native bounds, four contacts, glass/opaque/lamp masks and UV padding passed')
