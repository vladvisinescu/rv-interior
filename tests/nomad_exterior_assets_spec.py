"""Guard the native asset envelope against the previous oversized-roof failure."""
from pathlib import Path
import hashlib, json, struct

root = Path(__file__).resolve().parents[1]
source = root/'tools/nomad-exterior/roof-geometry.json'
manifest = json.loads((source.parent/'roof-manifest.json').read_text())
assert hashlib.sha256(source.read_bytes()).hexdigest() == manifest['source_sha256']
for record in manifest['assets']:
    payload = (root/record['file']).read_bytes()
    assert payload.startswith(b'Kaydara FBX Binary  \x00\x1a\x00'), 'Not a native binary FBX'
    assert hashlib.sha256(payload).hexdigest() == record['sha256'], 'Roof export needs rebuilding'
data = json.loads(source.read_text())
for kind in ('gear', 'rack'):
    points, faces = data[kind]['verts'], data[kind]['faces']
    assert len(points)<4000 and len(faces)<3000, 'Roof geometry exceeded its measured budget'
    assert all(-1.2<x<1.2 and -3.2<y<1.2 and 0<z<3.0 for x,y,z in points), 'Roof escaped native vehicle envelope'
    assert all(0<=index<len(points) for face in faces for index in face), 'Invalid roof index'
    assert all(len(set(face))>=3 for face in faces), 'Degenerate roof face'
assert min(p[2] for p in data['gear']['verts'])>2, 'Accessory geometry below roof'
assert len(data['gear']['colors'])==len(data['gear']['faces'])
assert all(0<=index<len(data['materials_linear'])<=16 for index in data['gear']['colors'])
assert len(data['rack']['uvs'])==len(data['rack']['faces'])
for path, size in [('NW_ANomad_Shell.png',(1024,1024)), ('NW_ANomad_Shell_2.png',(1024,1024)),
                   ('NW_ANomad_Shell_3.png',(1024,1024)), ('NW_NomadSolar.png',(256,16))]:
    png=(root/'common/media/textures/Vehicles'/path).read_bytes()
    assert png[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',png[16:24])==size
    assert png[24:26]==bytes((8,6)), 'Expected native RGBA8 texture'
skin_hashes=set()
translations=json.loads((root/'common/media/lua/shared/Translate/EN/IG_UI.json').read_text())
for i, manifest_name in enumerate(['livery-manifest.json','livery-2-manifest.json','livery-3-manifest.json'],1):
    paint=json.loads((source.parent/manifest_name).read_text())
    texture=root/'common/media/textures'/(paint['texture']+'.png')
    actual=hashlib.sha256(texture.read_bytes()).hexdigest()
    assert actual==paint['output_sha256'], 'Numbered paint file was overwritten by another option'
    skin_hashes.add(actual)
    script='ANomadStepVan'+(str(i) if i>1 else '')
    assert paint['script']=='Base.'+script
    assert translations['IGUI_VehicleName'+script]=='A Nomad Step-Van '+str(i)
assert len(skin_hashes)==3, 'Numbered variants have identical paint instead of separate options'
print('Nomad native asset bounds, topology, budgets, texture formats and export hashes passed')
