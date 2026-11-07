"""Installed edition integrity, stable shared-wheel UVs and material separation."""
from pathlib import Path
import hashlib
import json
import runpy
import sys
from png_rgba import rgba8_png

ROOT=Path(__file__).resolve().parents[1]
CORTADO_MOD = ROOT / 'packages/Cortado'
sys.path.insert(0,str(ROOT/'tools/cortado'))
from finish_materials import MATERIAL_ZONES
from review_contract import budget, REVISION

baseline=json.loads((ROOT/'tools/cortado/native-assets.json').read_text())
baseline_slots={t['alias']:t['tile'] for t in baseline['materials']}
colors=[]
for key in ('Sunbrew','CriticalBrew'):
    m=json.loads((ROOT/'tools/cortado'/('assets-'+key.lower()+'.json')).read_text())
    assert m['vehicle']=='Base.Cortado65'+key and m['shader']=='CortadoSatinBody'
    assert m['shared_wheel_meshes']==['Cortado_WheelDriver','Cortado_WheelPassenger']
    assets={a['name']:a for a in m['assets']}
    assert {'Cortado_'+key}<=set(assets)<={'Cortado_'+key,'Cortado_'+key+'_DriverDoor'}
    source_body=assets['Cortado_'+key]
    assert 0<source_body['split_vertices']<65000 and source_body['triangles']<budget(m)
    door_path=CORTADO_MOD/'common/media/models_X/vehicles'/('Cortado_'+key+'_DriverDoor.fbx')
    if door_path.is_file():
        assembly=runpy.run_path(str(ROOT/'tools/cortado/doors/check-assembly.py'))
        assembly['check_installed'](key)
        assert str(door_path.relative_to(CORTADO_MOD)) in {f['path'] for f in m['files']}
        for path in (door_path,door_path.with_name('Cortado_'+key+'.fbx')):
            faces,_=assembly['geometry'](path)
            assert sum(len(face)-2 for face in faces)<budget(m),path
    else:
        assert set(assets)=={'Cortado_'+key}
    if m.get('revision')==REVISION:
        assert m['source_master_sha256']==baseline['source_master_sha256']
        assert m['geometry_source_shared_across_editions']==(not bool(m.get('appearance_revision')))
    else:
        assert m['source_sha256']!=baseline['source_sha256']
    for record in m['files']:
        data=(CORTADO_MOD/record['path']).read_bytes()
        assert hashlib.sha256(data).hexdigest()==record['sha256'],record['path']
    stem=CORTADO_MOD/'common/media/textures/Vehicles'/('Cortado_'+key)
    _,_,rgba=rgba8_png(stem.with_suffix('.png').read_bytes())
    _,_,mask=rgba8_png(Path(str(stem)+'_Mask.png').read_bytes())
    by_alias={t['alias']:t for t in m['materials']}
    # Existing wheel meshes sample these exact reserved tiles in both atlases.
    for alias in ('Nightcap | Aged ivory stripe','Nightcap | Bright worn metal','Nightcap | Rubber','Nightcap | Satin dark steel'):
        assert by_alias[alias]['tile']==baseline_slots[alias]
    for t in m['materials']:
        x=t['tile']%8*128+64;y=t['tile']//8*64+32
        p=rgba[y][x*4:x*4+4];q=mask[y][x*4:x*4+4]
        assert abs(q[3]/255-t['roughness'])<1/255
        assert all(abs(q[i]/255-t['mask_rgb'][i])<1/255 for i in range(3))
        if t['surface']=='privacy_glass':assert p[3]==255
        elif t['surface']=='glass':assert p[3]==255
        else:assert p[3]==255
    for kind in ('paint','metal','rubber','solar','cloth'):
        assert any(t['material_kind']==kind and tuple(t['mask_rgb'])==MATERIAL_ZONES[kind] for t in m['materials'])
    paint=by_alias['Nightcap | Faded plum paint'];x=paint['tile']%8*128+64;y=paint['tile']//8*64+32
    colors.append(rgba[y][x*4:x*4+3])
    script=(CORTADO_MOD/'common/media/scripts/vehicles'/('Cortado65'+key+'.txt')).read_text()
    assert 'vehicle Cortado65'+key in script and 'template! = StepVan,' in script
    assert 'Cortado65Nightcap' not in script and 'shader = CortadoSatinBody,' in script
    assert script.count('showPassenger = true')==2
    for wheel in ('Driver','Passenger'):
        assert 'mesh = vehicles/Cortado_Wheel'+wheel+'|Cortado_Wheel'+wheel in script
        assert 'file = Cortado_'+key+'_Wheel'+wheel+',' in script
    body=source_body['objects']
    if key=='Sunbrew':assert any(o['object'].startswith('Sunbrew broad ivory') for o in body)
    else:
        for name in ('Small hobby-club badge','Small rear constellation','Quiet rear orbital pinline'):
            assert any(o['object'].startswith(name) for o in body)
        assert not any(any(bad in o['object'].lower() for bad in ('rocket','giant planet','pixel robot','dice')) for o in body)
assert colors[0][0]>colors[0][1]>colors[0][2],colors[0]
assert colors[1][2]>colors[1][0] and colors[1][1]>colors[1][0],colors[1]
print('Cortado editions: actual palette texels, roughness/optical masks, shared-wheel tiles, independent IDs and native limits passed')
