"""Cortado export identity, native limits, handed wheels and shader contracts."""
from pathlib import Path
import hashlib
import json
import runpy
import struct
import zlib
import sys

root=Path(__file__).resolve().parents[1]
CORTADO_MOD = root / 'packages/Cortado'
metadata = dict(line.split('=', 1) for line in (CORTADO_MOD / '42/mod.info').read_text().splitlines())
assert metadata['id'] == 'Cortado' and 'require' not in metadata
assert not (CORTADO_MOD / 'common/media/maps').exists()
assert not list((root / 'common/media/scripts').rglob('Cortado*.txt'))
assert not list((root / 'common/media/models_X/vehicles').glob('Cortado*.fbx'))
manual_assets = (
    'common/media/models_X/WorldItems/CortadoManual.fbx',
    'common/media/textures/Item_CortadoBodyworkManual.png',
    'common/media/textures/WorldItems/CortadoManual.png',
)
for asset in manual_assets:
    assert (CORTADO_MOD / asset).stat().st_size > 0, asset
    assert not (root / asset).exists(), f'Cortado manual asset in Nomad Wheels: {asset}'
assert {path.name for path in (CORTADO_MOD / 'common/media/lua').rglob('*.lua')} == {'CortadoBodyworkManualLoot.lua'}
sys.path.insert(0,str(root/'tools/cortado'))
from review_contract import budget
m=json.loads((root/'tools/cortado/native-assets.json').read_text())
triangle_limit=budget(m)
assert m['vehicle']=='Base.Cortado65Nightcap' and m['physics_wheels']==4
assets={a['name']:a for a in m['assets']}
original_assets={'Cortado_Nightcap','Cortado_WheelDriver','Cortado_WheelPassenger'}
door_path=CORTADO_MOD/'common/media/models_X/vehicles/Cortado_Nightcap_DriverDoor.fbx'
split=door_path.is_file()
# The original source-object inventory stays available after the derived split.
# The installed assembly is verified against immutable pre-door corner data,
# rather than replacing that inventory or blessing a new whole-body hash.
assert original_assets<=set(assets)<=original_assets|{'Cortado_Nightcap_DriverDoor'}
assert split or set(assets)==original_assets
if split:
    assembly=runpy.run_path(str(root/'tools/cortado/doors/check-assembly.py'))
    assembly['check_installed']('Nightcap')
    assert str(door_path.relative_to(CORTADO_MOD)) in {f['path'] for f in m['files']}
    for path in (CORTADO_MOD/'common/media/models_X/vehicles/Cortado_Nightcap.fbx',door_path):
        faces,_=assembly['geometry'](path)
        assert sum(len(face)-2 for face in faces)<triangle_limit,path
body=assets['Cortado_Nightcap']
assert 0<body['split_vertices']<65000 and body['triangles']<triangle_limit
assert not any(o['object'].startswith(('Front driver ','Front passenger ','Rear driver ','Rear passenger ')) for o in body['objects'])
assert any(o['object'].startswith('Rear spare ') for o in body['objects'])
for name in ('Cortado_WheelDriver','Cortado_WheelPassenger'):
    a=assets[name]
    assert a['split_vertices']<6000 and a['triangles']<7000
    assert -.39<a['min_m'][1]<-.33 and .33<a['max_m'][1]<.39
    assert -.39<a['min_m'][2]<-.33 and .33<a['max_m'][2]<.39
# The outer side of the native driver wheel points towards negative X.
assert assets['Cortado_WheelDriver']['min_m'][0]<-.12
assert assets['Cortado_WheelPassenger']['max_m'][0]>.12
for f in m['files']:
    b=(CORTADO_MOD/f['path']).read_bytes()
    assert hashlib.sha256(b).hexdigest()==f['sha256'],f['path']
    if f['path'].endswith('.fbx'):assert b.startswith(b'Kaydara FBX Binary  \x00\x1a\x00')
    elif f['path'].endswith('.png'):
        assert b[:8]==b'\x89PNG\r\n\x1a\n'
        offset=8
        while offset<len(b):
            size=struct.unpack_from('>I',b,offset)[0]
            chunk=b[offset+4:offset+8+size]
            assert zlib.crc32(chunk)&0xffffffff==struct.unpack_from('>I',b,offset+8+size)[0]
            offset+=size+12
        assert offset==len(b)
tiles=m['materials']
assert len(tiles)<=64 and {t['lamp'] for t in tiles if t['lamp']}=={'headLeft','headRight','tailLeft','tailRight','brakeLeft','brakeRight'}
assert any(t['surface']=='glass' for t in tiles) and any(t['surface']=='mirror' for t in tiles)
script=(CORTADO_MOD/'common/media/scripts/vehicles/Cortado65Nightcap.txt').read_text()
assert script.count('vehicle Cortado65Nightcap')==1
assert 'template! = StepVan,' in script and 'NWBlockCamper' not in script
for offset in ('0.956 0.0 1.5867','-0.956 0.0 1.5867','0.956 0.0 -1.4613','-0.956 0.0 -1.4613'):
    assert 'offset = '+offset+',' in script
for asset in assets:assert 'vehicles/'+asset+'|'+asset in script
assert 'Cortado65Nightcap' not in '\n'.join(p.read_text() for p in (CORTADO_MOD/'common/media/lua').rglob('*VehicleZoneDistribution*.lua'))
print('Cortado asset identities, four wheel contacts, optical/lamp roles and native limits passed')

# Decode the actual installed texels: privacy panes must not expose the rear.
from png_rgba import rgba8_png
_,_,rows=rgba8_png((CORTADO_MOD/'common/media/textures/Vehicles/Cortado_Nightcap.png').read_bytes())
for t in tiles:
    x=t['tile']%8*128+64;y=t['tile']//8*64+32
    pixel=rows[y][x*4:x*4+4]
    if t['surface']=='privacy_glass':assert pixel[3]==255
    if t['surface']=='glass':assert pixel[3]==255
assert sum(t['surface']=='privacy_glass' for t in tiles)==1
assert 'silver bus' in ' '.join(m['omitted_micro_details'])
assert (root/'tools/cortado/vehicle-script.txt').read_text()==script
assert script.count('showPassenger = true')==2
