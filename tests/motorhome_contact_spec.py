"""Contact shade reaches real joints while preserving all protected native data."""
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools/motorhome'))
from contact_contract import check_asset,digest
from bodywork_contract import check_assembly

reference_path=ROOT/'tools/motorhome/contact-reference.json'
assert digest(reference_path.read_bytes())=='812bb9b267c4b22ae9119458b81894e10600670f74dd00df8736ba75499f4fff', 'Do not replace the immutable pre-contact reference'
reference=json.loads(reference_path.read_text());assert reference['commit']=='788c7bc'
manifest=json.loads((ROOT/'tools/motorhome/finished-native-assets.json').read_text())
assert len(manifest['assets'])==8
for asset in manifest['assets']:
    name=asset['name'];ref=reference['assets'][name]
    assert asset['surface']['source_fbx_sha256']==ref['fbx_sha256']
    assert asset['surface']['added_texture_memory_bytes']==0
    assert asset['surface']['distance_m']==.18 and asset['surface']['ambient_only']
    blob=(ROOT/'common/media/models_X/vehicles'/(name+'.fbx')).read_bytes()
    mask=(ROOT/'common/media/textures/Vehicles'/(name+'_Mask.png')).read_bytes()
    ownership=(ROOT/asset['ownership_path']).read_bytes()
    assert digest(ownership)==ref['ownership_sha256']
    result=(check_assembly(ROOT,asset,asset.get('windshield_guard')) if manifest.get('assembly')
            else check_asset(blob,mask,json.loads(ownership),asset,ref))
    for suffix,key in (('','color'),('_Lights','lights')):
        assert digest((ROOT/'common/media/textures/Vehicles'/(name+suffix+'.png')).read_bytes())==ref[key+'_sha256']
    assert asset['native_imported_vertices']<65000
    print(name+': protected arrays/RGB/optics, actual roof-joint contact and native budget pass')
