"""Capture the independently checked 788c7bc baseline, never a mutable candidate."""
import json
from pathlib import Path
import subprocess

from contact_contract import digest,protected_signature,rgb_signature,rgba8_png,ROOT

TARGET=Path(__file__).with_name('contact-reference.json')
assert not TARGET.exists(), 'The protected reference is immutable'
COMMIT='788c7bc'
def read(path):return subprocess.check_output(['git','show',COMMIT+':'+str(path)],cwd=ROOT)
manifest=json.loads(read('tools/motorhome/finished-native-assets.json'))
records={}
for asset in manifest['assets']:
    name=asset['name'];model=read('common/media/models_X/vehicles/'+name+'.fbx')
    assert digest(model)==asset['fbx_sha256']
    mask=read('common/media/textures/Vehicles/'+name+'_Mask.png')
    w,h,rows=rgba8_png(mask)
    # Unallocated atlas cells have alpha zero; every material tile was neutral.
    for tile in asset['materials']:
        x=tile['tile']%8*128;y=tile['tile']//8*64
        assert all(v==255 for r in rows[y:y+64] for v in r[x*4+3:(x+128)*4:4]), 'Material alpha was already in use'
    records[name]=dict(fbx_sha256=digest(model),protected_signature=protected_signature(model),
        mask_rgb_sha256=rgb_signature(rows),mask_sha256=digest(mask),
        color_sha256=asset['texture_sha256']['texture'],lights_sha256=asset['texture_sha256']['lights'],ownership_sha256=asset['ownership_sha256'])
TARGET.write_text(json.dumps(dict(commit=COMMIT,scope='protected pre-contact arrays, RGB masks, colors, lights and ownership',assets=records),indent=2)+'\n')
print('Captured immutable contact baseline for',len(records),'checked Nomads')
