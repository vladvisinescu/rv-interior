"""Bound the new vehicle assets and catch missing/mismatched native exports."""
import hashlib
import json
from pathlib import Path
import re
import struct
import zlib


def rgba8_png(blob):
    """Decode support atlases without Pillow, checking CRCs and PNG filters."""
    assert blob[:8] == b'\x89PNG\r\n\x1a\n'
    chunks, position = [], 8
    while position < len(blob):
        size = struct.unpack_from('>I',blob,position)[0]
        kind = blob[position+4:position+8]
        data = blob[position+8:position+8+size]
        crc = struct.unpack_from('>I',blob,position+8+size)[0]
        assert zlib.crc32(kind+data) & 0xffffffff == crc, 'Invalid PNG chunk'
        chunks.append((kind,data))
        position += size+12
    assert position == len(blob) and chunks[0][0] == b'IHDR' and chunks[-1][0] == b'IEND'
    width,height,depth,color,compression,filtering,interlace = struct.unpack('>IIBBBBB',chunks[0][1])
    assert 0 < width <= 512 and 0 < height <= 512
    assert (depth,color,compression,filtering,interlace) == (8,6,0,0,0)
    scanlines = zlib.decompress(b''.join(data for kind,data in chunks if kind == b'IDAT'))
    stride = width*4
    assert len(scanlines) == height*(stride+1)
    previous = bytearray(stride)
    rows = []
    for y in range(height):
        start = y*(stride+1)
        method = scanlines[start]
        assert method in range(5)
        row = bytearray(scanlines[start+1:start+1+stride])
        if method:
            for x in range(stride):
                left = row[x-4] if x >= 4 else 0
                up = previous[x]
                upper_left = previous[x-4] if x >= 4 else 0
                if method == 4:
                    estimate = left+up-upper_left
                    distances = (abs(estimate-left),abs(estimate-up),abs(estimate-upper_left))
                    predictor = (left,up,upper_left)[distances.index(min(distances))]
                else:
                    predictor = (0,left,up,(left+up)//2)[method]
                row[x] = (row[x]+predictor) & 255
        rows.append(bytes(row))
        previous = row
    return width,height,rows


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
    assert len(asset['materials']) <= 32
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
        assert 'lighting' not in asset, 'Road wheels must not inherit lamp atlas roles'
        assert all(-.42 < v < .42 for v in low+high), 'Wheel escaped metre-sized envelope'
        assert .72 < high[1]-low[1] < .76
        assert .72 < high[2]-low[2] < .76
        # An unrecentered export can fit the broad envelope but orbit the axle.
        assert abs(low[1]+high[1]) < .002 and abs(low[2]+high[2]) < .002
        assert abs(min(abs(low[0]),abs(high[0]))-.13) < .002
        assert abs(max(abs(low[0]),abs(high[0]))-.18) < .002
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
clearance = manifest['wheel_clearance']
assert len(clearance['variants']) == 4
for variant in clearance['variants']:
    assert variant['wheel_configurations'] >= 228
    assert variant['minimum_obstacle_clearance_m'] >= .02
    assert variant['straight_hub_recess_m'] >= .05
    assert variant['door_arch_gap_m'] >= .10
wheels = re.findall(r'\bwheel\s+\w+\s*\{([^{}]+)\}', script)
assert len(wheels) == 4
for wheel in wheels:
    x, y, z = map(float, re.search(r'\boffset\s*=\s*([^,]+)', wheel)[1].split())
    assert abs(abs(x)-clearance['wheel_center_x_m']) < 1e-6, 'Physics and approved mesh pivots differ'
# Native B42 clamps suspension support to 6000 per wheel at gravity 10.
# The four-wheel camper must carry parts/contents without grounding its shell:
# the failed native fixture carried 273 beyond the script's empty mass. Reserve
# at least another 500 of useful cargo headroom under that native support cap.
empty_mass = float(re.search(r'\bmass\s*=\s*([0-9.]+)', script)[1])
assert empty_mass + 273 + 500 < 4 * 6000 / 10, 'Loaded camper exceeds suspension support headroom'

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
width,height,neutral_rows = rgba8_png(neutral)
assert not any(value for row in neutral_rows for value in row[3::4]), \
    'Neutral rust texture must be completely transparent'

# Check the generated bytes and UV/material assignments, not merely helper
# constants. A shared left/right tile would couple two independent bulbs; a
# nonzero support pixel outside lens tiles would illuminate bodywork.
native_zones = {
    'headRight': (18,(.25,0,0)), 'headLeft': (19,(.75,0,0)),
    'tailRight': (20,(0,.75,0)), 'tailLeft': (21,(0,.25,0)),
    'brakeRight': (22,(.5,.25,0)), 'brakeLeft': (23,(.5,.75,0)),
}
vehicles = {
    'NW_CamperIvoryBase':'NWBlockCamperIvory',
    'NW_CamperForestBase':'NWBlockCamperForest',
    'NW_CamperIvoryArmored':'NWBlockCamperIvoryArmored',
    'NW_CamperForestArmored':'NWBlockCamperForestArmored',
}
vehicle_blocks = {}
for match in re.finditer(r'\bvehicle\s+(NWBlockCamper\w+)\s*\{',script):
    start = match.end()-1
    depth = 0
    for end in range(start,len(script)):
        depth += (script[end]=='{')-(script[end]=='}')
        if depth == 0:
            vehicle_blocks[match[1]] = script[start+1:end]
            break
assert set(vehicle_blocks) == set(vehicles.values())

for asset in assets:
    if 'Wheel' in asset['name']:
        continue
    name = asset['name']
    lighting = asset['lighting']
    decoded = {}
    body = vehicle_blocks[vehicles[name]]
    for kind,script_key in (('mask','textureMask'),('lights','textureLights')):
        filename = lighting[kind+'_texture']
        assert filename == name+('_Mask.png' if kind=='mask' else '_Lights.png')
        blob = (root/'common/media/textures/Vehicles'/filename).read_bytes()
        assert hashlib.sha256(blob).hexdigest() == lighting[kind+'_sha256']
        width,height,rows = rgba8_png(blob)
        assert (width,height) == (512,512)
        decoded[kind] = rows
        reference = re.search(r'\b'+script_key+r'\s*=\s*([^,\s]+)\s*,',body)
        assert reference and reference[1] == 'Vehicles/'+filename[:-4], \
            'Vehicle is using a missing or different lamp atlas'
    roles = lighting['roles']
    assert {entry['role'] for entry in roles} == set(native_zones)
    role_tiles,material_tiles = {},{}
    for entry in roles:
        role,tile = entry['role'],entry['tile']
        zone,rgb = native_zones[role]
        assert entry['zone']==zone and tuple(entry['mask_rgb'])==rgb
        assert role.endswith('Right' if entry['center_m'][0]>0 else 'Left'), \
            'Current body handedness must be explicit and consistent'
        alias = entry['base_material']+' ['+role+']'
        assert asset['materials'][tile] == alias
        assert asset['uv_metrics']['by_material'][alias]['mapped_faces'] > 0
        assert tile not in role_tiles or role_tiles[tile] == role
        role_tiles[tile] = role
        material_tiles.setdefault(entry['base_material'],set()).add(tile)
    for circuit in ('head','tail','brake'):
        left = {tile for tile,role in role_tiles.items() if role==circuit+'Left'}
        right = {tile for tile,role in role_tiles.items() if role==circuit+'Right'}
        assert left and right and left.isdisjoint(right)
    for y in range(512):
        logical_y = min(y,511-y)
        for column in range(8):
            tile = logical_y//64*8+column
            start = column*64*4
            mask = decoded['mask'][y][start:start+64*4]
            lit = decoded['lights'][y][start:start+64*4]
            if tile in role_tiles:
                rgb = native_zones[role_tiles[tile]][1]
                expected = bytes([round(value*255) for value in rgb]+[255])
                assert mask == expected*64, 'Lamp mask lost its exact native zone color'
                assert all(lit[index]>0 for index in range(3,len(lit),4))
            else:
                assert not any(mask) and not any(lit), \
                    'Non-lens body pixels must remain unaffected by light enable'
    _,_,diffuse = rgba8_png((root/'common/media/textures/Vehicles'/(name+'.png')).read_bytes())
    for material,tiles in material_tiles.items():
        # Native off-state diffuse colors must not change when a lens is split
        # into electrical roles. The original per-material detail stays equal.
        originals = []
        for tile in sorted(tiles):
            x,y = tile%8*64,tile//8*64
            originals.append(b''.join(row[x*4:(x+64)*4] for row in diffuse[y:y+64]))
        assert all(tile==originals[0] for tile in originals), \
            'Electrical role alias changed the original unlit '+material+' texture'
print('Compact camper: native mesh/UV bounds, support atlas bytes/hashes, independent lamp roles, unlit colors, script references and shader contracts pass')
