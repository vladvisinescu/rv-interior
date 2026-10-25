"""Bound the new vehicle assets and catch missing/mismatched native exports."""
import hashlib
import json
from pathlib import Path
import re
import struct
import zlib

root = Path(__file__).resolve().parents[1]
manifest = json.loads((root/'tools/motorhome/native-assets.json').read_text())
assets = manifest['assets']
assert len(assets) == 6
names = set()
for asset in assets:
    name = asset['name']
    assert name not in names
    names.add(name)
    fbx = (root/'common/media/models_X/vehicles'/(name+'.fbx')).read_bytes()
    png = (root/'common/media/textures/Vehicles'/(name+'.png')).read_bytes()
    assert fbx.startswith(b'Kaydara FBX Binary  \x00\x1a\x00')
    assert hashlib.sha256(fbx).hexdigest() == asset['fbx_sha256']
    assert hashlib.sha256(png).hexdigest() == asset['texture_sha256']
    assert png[:8] == b'\x89PNG\r\n\x1a\n'
    assert struct.unpack('>II',png[16:24]) == (512,512)
    assert png[24:26] == bytes((8,6)), 'Native atlas must be RGBA8'
    assert 0 < asset['vertices'] < 20000 and 0 < asset['faces'] < 15000
    uv = asset['uv_metrics']
    assert uv['mapped_faces'] == asset['faces'] and uv['constant_faces'] == 0
    assert uv['min_inset_px'] >= 2.5-1e-4, 'Texture sampling can bleed between materials'
    assert sum(m['mapped_faces'] for m in uv['by_material'].values()) == asset['faces']
    assert all(m['constant_faces'] == 0 and m['min_inset_px'] >= 2.5-1e-4
               for m in uv['by_material'].values())
    geometry = asset['geometry_metrics']
    removed = geometry['skipped_zero_area_faces']
    assert removed <= 96 and removed/geometry['evaluated_faces'] <= .04
    assert asset['faces'] + removed == geometry['evaluated_faces']
    low, high = asset['min_m'], asset['max_m']
    assert all(a < b for a,b in zip(low,high))
    if 'Wheel' in name:
        assert all(-.42 < v < .42 for v in low+high), 'Wheel escaped metre-sized envelope'
        assert .72 < high[1]-low[1] < .76
        assert .72 < high[2]-low[2] < .76
    else:
        assert len(asset['windshield_outward_normals']) == 9
        assert min(asset['windshield_outward_normals']) > .25, 'Windshield culled from outside'
        assert len(asset['doors']) == 2
        for door in asset['doors']:
            assert door['max_y'] + .10 < 1.66-.47, 'Door overlaps front wheel arch clearance'
        assert -1.5 < low[0] < -1 and 1 < high[0] < 1.5
        assert -3.1 < low[1] < -2 and 2 < high[1] < 3.1
        assert 0 <= low[2] < .2 and 2.2 < high[2] < 3.5
translations = json.loads((root/'common/media/lua/shared/Translate/EN/IG_UI.json').read_text())
for suffix in ('Ivory','Forest','IvoryArmored','ForestArmored'):
    assert translations['IGUI_VehicleNameNWBlockCamper'+suffix].startswith('Nomad Compact - ')


def uncomment(source):
    return re.sub(r'/\*.*?\*/|//[^\n]*', '', source, flags=re.S)


def output_dependencies(source, output):
    """Track assignment dependencies in main; this is not a GLSL compiler.

    Checking an output dependency catches a declared-but-unused vehicle marker,
    which the GL compiler removes and B42 then misclassifies as a part shader.
    Names and lighting expressions may change without weakening this contract.
    """
    main = re.search(r'\bvoid\s+main\s*\([^)]*\)\s*\{(.*)\}', source, re.S)
    assert main, 'Shader needs a main entry point'
    dependencies = {}
    for statement in main[1].split(';'):
        assignment = re.search(r'\b(\w+)\s*([+*/-]?=)\s*(.*)$', statement, re.S)
        if not assignment:
            continue
        target, operation, expression = assignment.groups()
        inputs = set()
        for identifier in re.findall(r'\b[A-Za-z_]\w*\b', expression):
            inputs.update(dependencies.get(identifier, {identifier}))
        if operation != '=':
            inputs.update(dependencies.get(target, {target}))
        dependencies[target] = inputs
    return dependencies.get(output, set())


script = uncomment((root/'common/media/scripts/vehicles/NW_BlockCamper.txt').read_text())
body_models = re.findall(r'\bmodel\s+(NWCamper\w+(?:Base|Armored))\s*\{([^{}]*)\}', script)
assert len(body_models) == 4
for name, body in body_models:
    assert re.search(r'\bshader\s*=\s*NW_CamperBody\s*,', body), name
    assert re.search(r'\bstatic\s*=\s*TRUE\s*,', body), name
fragment = uncomment((root/'common/media/shaders/NW_CamperBody.frag').read_text())
vertex = uncomment((root/'common/media/shaders/NW_CamperBody_static.vert').read_text())
assert re.search(r'^\s*#version\s+330\b', vertex)
assert re.search(r'^\s*#version\s+120\b', fragment)
# B42 ShaderUnit.processShaderSyntax converts these complete declaration lines
# to attributes and calls glBindAttribLocation on the Mac's OpenGL 2.1 path.
# Its native regex permits alphanumeric names, not underscores. Legacy gl_Vertex
# inputs compile but do not read the renderer's generic vertex buffers.
attributes = {}
for line in vertex.splitlines():
    declaration = re.fullmatch(
        r'layout\s*\(\s*location\s*=\s*([0-9]+)\s*\)\s*in\s*([A-Za-z0-9]+)\s*([A-Za-z0-9]+)\s*;\s*',
        line.strip())
    if declaration:
        index,kind,name = declaration.groups()
        attributes[int(index)] = (kind,name)
assert set(attributes) == {0,1,2}, 'Native body buffers require bound position, normal and UV0'
assert [attributes[i][0] for i in range(3)] == ['vec4','vec4','vec2']
assert re.search(r'\buniform\s+sampler2D\s+TextureRust\s*;', fragment)
assert re.search(r'\btexture(?:2D)?\s*\(\s*TextureRust\s*,', fragment)
used = output_dependencies(fragment, 'gl_FragColor')
assert {'TextureRust', 'Texture0', 'TexturePainColor'} <= used, \
    'Vehicle texture marker, atlas and native alpha must reach fragment output'
assert attributes[2][1] in output_dependencies(vertex, 'camperUV'), \
    'Primary native UV0 must reach fragment input'
position_inputs = output_dependencies(vertex, 'gl_Position')
assert {attributes[0][1], 'ModelViewProjection', 'transform'} <= position_inputs, \
    'Native generic vertices require the renderer-supplied projection and transform'

# The neutral texture is a shader support asset, not one of the six mesh/atlas
# pairs in the export manifest. Resolve the actual script reference and decode
# it here so a missing, corrupt or opaque replacement cannot pass unnoticed.
rust_texture = re.search(r'\btextureRust\s*=\s*([^,\s]+)\s*,', script)
assert rust_texture and rust_texture[1].startswith('Vehicles/NW_Camper')
neutral = (root/'common/media/textures'/(rust_texture[1]+'.png')).read_bytes()
assert neutral[:8] == b'\x89PNG\r\n\x1a\n'
chunks, position = [], 8
while position < len(neutral):
    size = struct.unpack_from('>I', neutral, position)[0]
    kind = neutral[position+4:position+8]
    data = neutral[position+8:position+8+size]
    crc = struct.unpack_from('>I', neutral, position+8+size)[0]
    assert zlib.crc32(kind+data) & 0xffffffff == crc, 'Invalid neutral PNG chunk'
    chunks.append((kind,data))
    position += size+12
assert position == len(neutral) and chunks[0][0] == b'IHDR' and chunks[-1][0] == b'IEND'
width,height,depth,color,compression,filtering,interlace = struct.unpack('>IIBBBBB', chunks[0][1])
assert 0 < width <= 512 and 0 < height <= 512
assert (depth,color,compression,filtering,interlace) == (8,6,0,0,0)
scanlines = zlib.decompress(b''.join(data for kind,data in chunks if kind == b'IDAT'))
stride = width*4
assert len(scanlines) == height*(stride+1)
previous = bytearray(stride)
for y in range(height):
    start = y*(stride+1)
    method = scanlines[start]
    assert method in range(5)
    row = bytearray(scanlines[start+1:start+1+stride])
    for x in range(stride):
        left = row[x-4] if x >= 4 else 0
        up = previous[x]
        upper_left = previous[x-4] if x >= 4 else 0
        estimate = left+up-upper_left
        distances = (abs(estimate-left),abs(estimate-up),abs(estimate-upper_left))
        paeth = (left,up,upper_left)[distances.index(min(distances))]
        predictor = (0,left,up,(left+up)//2,paeth)[method]
        row[x] = (row[x]+predictor) & 255
    assert not any(row[3::4]), 'Neutral rust texture must be completely transparent'
    previous = row
print('Compact camper: native mesh/atlas bounds and hashes, names, vehicle shader output/UV contracts and transparent support texture pass')
