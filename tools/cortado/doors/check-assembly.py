"""Independent closed Cortado body/driver-leaf preservation checks.

Development staging CLI; does not load Blender, launch PZ, or edit any payload.
The approved reference is captured only from an FBX that still satisfies the
existing surface-reference.json array hashes. Actual exported faces are then
checked without requiring that old FBX or a Git checkout at test time.
"""
from collections import Counter
from pathlib import Path
import argparse
import base64
import hashlib
import json
import math
import re
import struct
import zlib

ROOT = Path(__file__).resolve().parents[3]
MOD_ROOT = ROOT / 'packages/Cortado'
PARTITIONS = {26788, 26789, 27384, 27389, 27407, 27416}
PARTITION_PLANE = -12.317
MOVING = {
    'Driver separate cab door', 'Driver cab door glass', 'Driver cab door metal trim',
    'Driver cab door rubber seal', 'Driver cab window raised reveal', 'Driver door lock',
    'Driver handle backing', 'Driver pull handle', 'Driver mirror arm', 'Driver mirror casing',
    'Driver mirror surface', 'Driver hinge leaf.001', 'Driver hinge leaf.003',
    'Driver hinge bolt.001', 'Driver hinge bolt.003', 'Driver armor panel 1', 'Driver armor panel 2',
    'Armor upper return.007', 'Armor upper return.008',
    *('Armor countersunk bolt.' + str(i).zfill(3) for i in range(35, 45)),
}
SPANNING = {'Tapered side paint ribbon.002', 'Tapered side paint ribbon.003',
            'Wheel arch rolled protective lip.002'}
OLD_HARDWARE = {'Driver hinge barrel', 'Driver hinge barrel.001',
                'Driver hinge leaf', 'Driver hinge leaf.001', 'Driver hinge leaf.002', 'Driver hinge leaf.003',
                'Driver hinge bolt', 'Driver hinge bolt.001', 'Driver hinge bolt.002', 'Driver hinge bolt.003'}
RELIEF_ROLES = {'Cortado welded body shell', 'Floor and cab sill', 'Driver metal sill',
                'Driver sill groove', 'Driver sill groove.001', 'Driver sill groove.002',
                'Driver sill groove.003'}
# Imported FBX units: hard limits, not manifest-provided exemption bounds.
HINGE_BOX = ((-12.6, 1.0, -27.1), (-9.4, 9.0, -25.3))
# Exact measured front-jamb relief, with 0.01mm float/export tolerance.
JAMB_BOX = ((-11.3801, -.2101, -26.5901), (-10.2999, 16.6101, -24.9699))
SILL_BOX = ((-12.0501, -.1001, -23.4001), (-11.2499, .2501, -20.2999))
SILL_GROOVES = {'Driver sill groove', 'Driver sill groove.001', 'Driver sill groove.002', 'Driver sill groove.003'}
# Explicit user-approved deletion of modeled cab contents. Structural floor,
# door/sill, glass, seals and exterior fittings are deliberately absent here.
CAB_CONTENTS = {
    'Cab seat backrest', 'Cab seat backrest.001', 'Cab seat cushion', 'Cab seat cushion.001',
    'Cab seat pedestal', 'Cab seat pedestal.001', 'Dashboard', 'Steering column', 'Steering wheel rim',
    'Steering wheel spoke', 'Steering wheel spoke.001', 'Steering wheel spoke.002',
    *(name+suffix for name in ('Instrument chrome bezel', 'Instrument dark face', 'Instrument needle')
      for suffix in ('', '.001', '.002')),
    *('Upholstery piping'+('' if i == 0 else '.'+str(i).zfill(3)) for i in range(10)),
}
CAB_CONTENTS_BOX = ((-10.4501, .4999, -24.7671), (10.4501, 9.4939, -14.6241))


def cab_deletion(reference):
    """Immutable deleted polygons reconstruct only the old protected digest.

    They are never inserted into actual profile, aperture or animation checks.
    A forged deletion polygon cannot reproduce the original aggregate hash.
    """
    path = Path(__file__).with_name('cab-deletion-'+reference['edition'].lower()+'.json')
    if not path.exists():
        return []
    overlay = json.loads(path.read_text())
    require(overlay['version'] == 1 and overlay['baseline_commit'] == 'e352b9f' and
            overlay['edition'] == reference['edition'], 'Unknown cab-deletion baseline')
    ref_path = path.with_name('closed-reference-'+reference['edition'].lower()+'.json')
    require(overlay['preservation_reference_sha256'] == hashlib.sha256(ref_path.read_bytes()).hexdigest(),
            'Cab deletion lost the immutable door baseline')
    rows = json.loads(zlib.decompress(base64.b85decode(overlay['removed_polygons_zlib85'])))
    provenance = json.loads(zlib.decompress(base64.b85decode(reference['output_provenance_zlib85'])))
    expected = {source: owner for source, owner in
                zip(provenance['fixed_source_faces'], provenance['fixed']) if owner in CAB_CONTENTS}
    require(len(rows) == 522 and len({r['source'] for r in rows}) == 522 and
            {r['owner'] for r in rows} == CAB_CONTENTS, 'Cab deletion changed named faces')
    require({r['source']: r['owner'] for r in rows} == expected, 'Cab deletion changed immutable source identities')
    require(sum(len(r['poly']) for r in rows) == 2504, 'Cab deletion changed corner inventory')
    for row in rows:
        require(row['group'] == 'fixed' and inside(row['poly'], CAB_CONTENTS_BOX),
                'Cab deletion escaped its approved interior bounds')
    return rows


def cab_profile_changes(reference, deleted):
    """Only rays previously stopped by an explicitly deleted cab face differ."""
    path = Path(__file__).with_name('cab-deletion-'+reference['edition'].lower()+'.json')
    changes = json.loads(path.read_text()).get('closed_profile_changes', [])
    result, cached = {}, {}
    for change in changes:
        config_index, ray_index = change['config'], change['ray']
        config = reference['closed_outer_profile'][config_index]
        axis, u, v = config['axis'], config['u'], config['v']
        require(0 <= ray_index < u[2]*v[2], 'Invalid cab profile ray')
        key = (config_index, ray_index)
        require(key not in result, 'Repeated cab profile exemption')
        original = config['hits'][ray_index]
        require(original is not None and original == change['before'], 'Cab profile lost original hit')
        if axis not in cached:
            cached[axis] = axis_surfaces([r['poly'] for r in deleted], axis)
        surfaces, lo, hi = cached[axis]
        a, b = u[0]+(ray_index//v[2])*u[1], v[0]+(ray_index%v[2])*v[1]
        hit = first_hit(surfaces, a, b, x_min=lo, x_max=hi)
        require(hit is not None and abs(hit-original) < .001, 'Profile exemption does not hit approved cab contents')
        result[key] = change['after']
    return result


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def geometry(path, _raw_names=None):
    """Read only FBX Geometry nodes; animation bool arrays need no decoding.

    This independent reader skips unrelated nodes by their absolute end offset,
    including animation stacks. Bones/clips are checked by CheckNativeDoor.java
    against the actual bundled importer, rather than this host parser.
    """
    blob = Path(path).read_bytes()
    require(blob.startswith(b'Kaydara FBX Binary'), 'Expected binary FBX: ' + str(path))
    wide = struct.unpack_from('<I', blob, 23)[0] >= 7500
    header, size = ('<QQQB', 25) if wide else ('<IIIB', 13)
    selected = {'Geometry'} if _raw_names is None else set(_raw_names)

    def node(pos, keep=False):
        end, count, prop_length, name_length = struct.unpack_from(header, blob, pos)
        if not end:
            return None, pos + size
        pos += size
        name = blob[pos:pos + name_length].decode()
        pos += name_length
        descend = keep or name == 'Objects' or name in selected
        if not descend:
            return None, end
        props = []
        for _ in range(count):
            typ = chr(blob[pos]); pos += 1
            if typ in 'fdilb':
                n, encoding, length = struct.unpack_from('<III', blob, pos); pos += 12
                raw = blob[pos:pos + length]; pos += length
                if encoding:
                    require(encoding == 1, 'Unknown FBX array encoding')
                    raw = zlib.decompress(raw)
                fmt = {'f': 'f', 'd': 'd', 'i': 'i', 'l': 'q', 'b': 'B'}[typ]
                if typ == 'b' and len(raw) == n*4:
                    fmt = 'i'
                require(len(raw) == n * struct.calcsize(fmt), 'Unexpected geometry array size')
                props.append(struct.unpack('<' + str(n) + fmt, raw))
            elif typ in 'SR':
                n = struct.unpack_from('<I', blob, pos)[0]; pos += 4
                props.append(blob[pos:pos + n]); pos += n
            else:
                fmt = {'Y': 'h', 'C': '?', 'I': 'i', 'F': 'f', 'D': 'd', 'L': 'q'}[typ]
                props.append(struct.unpack_from('<' + fmt, blob, pos)[0]); pos += struct.calcsize(fmt)
        children = []
        while pos < end - size:
            child, pos = node(pos, keep or name in selected)
            if child:
                children.append(child)
        return (name, props, children), end

    found, pos = [], 27
    while pos < len(blob) - size:
        if not struct.unpack_from(header, blob, pos)[0]:
            break
        n, pos = node(pos)
        if n:
            if n[0] in selected:
                found.append(n)
            else:
                found.extend(child for child in n[2] if child[0] in selected)
    if _raw_names is not None:
        return found
    require(len(found) == 1, 'Expected exactly one Geometry in ' + str(path))
    g = found[0]
    fields = {name: props[0] for name, props, children in g[2]
              if name in ('Vertices', 'PolygonVertexIndex')}
    normals = next(c for n, p, c in g[2] if n == 'LayerElementNormal')
    nf = {n: p[0] for n, p, c in normals}
    mapping, reference = nf['MappingInformationType'], nf['ReferenceInformationType']
    uv = sorted((p[0], {n: q[0] for n, q, c in children})
                for name, p, children in g[2] if name == 'LayerElementUV')
    require(len(uv) == 2, 'Expected atlas and contact UV layers')
    faces, corners = [], []
    for ci, raw in enumerate(fields['PolygonVertexIndex']):
        vi = raw if raw >= 0 else -raw-1
        ni = ci if mapping == b'ByPolygonVertex' else vi
        require(mapping in (b'ByPolygonVertex', b'ByVertice'), 'Unsupported normal mapping')
        if reference == b'IndexToDirect':
            ni = nf['NormalsIndex'][ni]
        else:
            require(reference == b'Direct', 'Unsupported normal reference')
        value = {'p': list(fields['Vertices'][vi*3:vi*3+3]),
                 'n': list(nf['Normals'][ni*3:ni*3+3]), 'uv': []}
        for _, layer in uv:
            require(layer['MappingInformationType'] == b'ByPolygonVertex', 'Unexpected UV mapping')
            ui = layer['UVIndex'][ci] if layer['ReferenceInformationType'] == b'IndexToDirect' else ci
            value['uv'].append(list(layer['UV'][ui*2:ui*2+2]))
        require(all(math.isfinite(x) for x in value['p'] + value['n'] + sum(value['uv'], [])), 'Nonfinite corner')
        corners.append(value)
        if raw < 0:
            require(len(corners) >= 3, 'Degenerate polygon')
            faces.append(corners); corners = []
    require(not corners, 'Unterminated polygon')
    return faces, dict(fields, Normals=nf['Normals'], UV=uv[0][1]['UV'], UVIndex=uv[0][1]['UVIndex'],
                       NormalMapping=mapping, NormalReference=reference, NormalsIndex=nf.get('NormalsIndex'),
                       _geometry_node=g)


def geometry_nodes(path):
    return geometry(path)[1]['_geometry_node']


def canonical_face(poly):
    # No tolerance/hash refresh can hide changed approved normals or either UV.
    # Normalize signed zero only; exporter may rotate the starting corner, but
    # reversed winding remains a different surface.
    corners = [tuple(0. if x == 0 else x for x in c['p'] + c['n'] + sum(c['uv'], []))
               for c in poly]
    return min(tuple(corners[i:] + corners[:i]) for i in range(len(corners)))


def digest(polys):
    signatures = sorted(json.dumps(canonical_face(p), separators=(',', ':')) for p in polys)
    return hashlib.sha256(('\n'.join(signatures) + '\n').encode()).hexdigest()


def inside(poly, box):
    return all(all(box[0][i] <= c['p'][i] <= box[1][i] for i in range(3)) for c in poly)


def sub(a, b):
    return [x-y for x, y in zip(a, b)]


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def cross(a, b):
    return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]


def length(a):
    return math.sqrt(dot(a, a))


def area_vector(poly):
    v = [0., 0., 0.]
    for a, b in zip(poly, poly[1:] + poly[:1]):
        v = [x+y/2 for x, y in zip(v, cross(a['p'], b['p']))]
    return v


def corner_matches(a, b):
    return (length(sub(a['p'], b['p'])) < .00002 and
            length(sub(a['n'], b['n'])) < .00002 and
            all(length(sub(x, y)) < .000002 for x, y in zip(a['uv'], b['uv'])))


def edge_corner_matches(corner, original):
    for a, b in zip(original, original[1:] + original[:1]):
        edge = sub(b['p'], a['p']); den = dot(edge, edge)
        if not den:
            continue
        t = dot(sub(corner['p'], a['p']), edge)/den
        if not -.000001 <= t <= 1.000001:
            continue
        normal = [x+t*(y-x) for x, y in zip(a['n'], b['n'])]
        scale = length(normal)
        expected = {'p': [x+t*(y-x) for x, y in zip(a['p'], b['p'])],
                    'n': [x/scale for x in normal],
                    'uv': [[x+t*(y-x) for x, y in zip(u, v)] for u, v in zip(a['uv'], b['uv'])]}
        if corner_matches(corner, expected):
            return True
    return False


def native_corner_matches(corner, native):
    """New subdivision points must lie on the original native triangle field."""
    for a, b, c in native:
        ab, ac, ap = sub(b['p'], a['p']), sub(c['p'], a['p']), sub(corner['p'], a['p'])
        aa, bb, cc = dot(ab, ab), dot(ab, ac), dot(ac, ac)
        den = aa*cc-bb*bb
        if abs(den) < 1e-18:
            continue
        v, w = (dot(ap, ab)*cc-dot(ap, ac)*bb)/den, (dot(ap, ac)*aa-dot(ap, ab)*bb)/den
        u = 1-v-w
        if min(u, v, w) < -.00001:
            continue
        weights, points = (u, v, w), (a, b, c)
        normal = [sum(t*p['n'][j] for t, p in zip(weights, points)) for j in range(3)]
        scale = length(normal)
        expected = {'p': [sum(t*p['p'][j] for t, p in zip(weights, points)) for j in range(3)],
                    'n': [n/scale for n in normal],
                    'uv': [[sum(t*p['uv'][layer][j] for t, p in zip(weights, points)) for j in range(2)] for layer in range(2)]}
        if corner_matches(corner, expected):
            return True
    return False


def outside_area(polys, box):
    """Oriented area outside a box; split pieces may not erase remote surface.

    Used with exact original-corner and interpolated-edge checks. Plane cuts
    may add points to a distant original edge but cannot move it or its UVs.
    """
    result = [0., 0., 0.]

    def clip(points, axis, limit, below):
        out = []
        for a, b in zip(points, points[1:]+points[:1]):
            aa = a[axis] <= limit if below else a[axis] >= limit
            bb = b[axis] <= limit if below else b[axis] >= limit
            if aa:
                out.append(a)
            if aa != bb:
                t = (limit-a[axis])/(b[axis]-a[axis])
                out.append([x+t*(y-x) for x, y in zip(a, b)])
        return out

    for poly in polys:
        rest = [c['p'] for c in poly]
        for axis in range(3):
            for limit, below in ((box[0][axis], True), (box[1][axis], False)):
                if len(rest) < 3:
                    break
                outside = clip(rest, axis, limit, below)
                if len(outside) >= 3:
                    result = [a+b for a, b in zip(result, area_vector([{'p': p} for p in outside]))]
                rest = clip(rest, axis, limit, not below)
    return result


def check_partition(original, fixed, moving):
    require(len(fixed) == len(moving) == 1, 'A crossing face needs one fixed and one moving fragment')
    require(all(c['p'][2] >= PARTITION_PLANE-.00002 for c in fixed[0]), 'Fixed ribbon/lip crosses the door seam')
    require(all(c['p'][2] <= PARTITION_PLANE+.00002 for c in moving[0]), 'Moving ribbon/lip crosses the door seam')
    actual = fixed[0] + moving[0]
    for corner in original:
        require(any(corner_matches(corner, c) for c in actual), 'Partition lost an original corner or its UV/normal')
    for corner in actual:
        if any(corner_matches(corner, c) for c in original):
            continue
        require(abs(corner['p'][2] - PARTITION_PLANE) < .00002, 'New partition corner is off the seam')
        require(edge_corner_matches(corner, original), 'Partition corner does not preserve edge attributes')
    total = [x+y for x, y in zip(area_vector(fixed[0]), area_vector(moving[0]))]
    require(length(sub(total, area_vector(original))) < .0002, 'Partition fragments changed local surface coverage')


def hardware_role(name):
    return re.fullmatch(r'Driver offset hinge (?:body pad|moving side pad|moving tongue|moving knuckle|pin) [01]', name) or re.fullmatch(
        r'Driver offset hinge fixed (?:finger|knuckle) [01] (?:-1|1)', name)


def records(stage, reference=None):
    manifest = stage/'manifest.json'
    edition = json.loads(manifest.read_text()).get('edition', 'Nightcap') if manifest.exists() else reference['edition']
    require(edition in ('Nightcap', 'Sunbrew', 'CriticalBrew'), 'Unknown Cortado edition')
    owner_path = stage/'face-owners.json'
    owners = (json.loads(owner_path.read_text()) if owner_path.exists() else
              json.loads(zlib.decompress(base64.b85decode(reference['output_provenance_zlib85'])).decode()))
    model_dir = stage/'models' if (stage/'models').exists() else stage
    out = []
    for group, filename in (('fixed', 'Cortado_'+edition+'.fbx'), ('moving', 'Cortado_'+edition+'_DriverDoor.fbx')):
        faces, _ = geometry(model_dir/filename)
        ids = owners.get(group+'_source_faces')
        require(ids is not None, 'Missing original source-face provenance for '+group)
        labels = owners[group]
        if not owner_path.exists() and len(faces) != len(ids):
            # Installed meshes use the original reference order with only the
            # separately approved cab-face IDs removed. No refreshed map/hash.
            removed = {r['source'] for r in cab_deletion(reference)}
            pairs = [(owner, source) for owner, source in zip(labels, ids) if source not in removed]
            labels, ids = [p[0] for p in pairs], [p[1] for p in pairs]
        require(len(faces) == len(labels) == len(ids), 'Face provenance length mismatch')
        out.extend({'group': group, 'owner': owner, 'source': source, 'poly': poly}
                   for owner, source, poly in zip(labels, ids, faces))
    return out, owners


def source_group(poly, owner):
    if owner in MOVING:
        return 'moving'
    if owner in SPANNING and max(c['p'][2] for c in poly) <= PARTITION_PLANE:
        return 'moving'
    return 'fixed'


def ray_surfaces(polys, x_min=-16, x_max=-7.8):
    out = []
    for poly in polys:
        points = [c['p'] for c in poly]
        if max(p[0] for p in points) < x_min or min(p[0] for p in points) > x_max:
            continue
        n = area_vector(poly)
        if abs(n[0]) > 1e-10:
            out.append((min(p[1] for p in points), max(p[1] for p in points),
                        min(p[2] for p in points), max(p[2] for p in points), points, n))
    return out


def first_hit(surfaces, y, z, x_max=-7.8, x_min=-16):
    """Exterior-to-cab X ray using polygon winding, avoiding concave-ngon fans.

    Newell planes give the same answer for unchanged source polygons. This is a
    closed outer-surface regression screen, not a collision/player-body claim.
    """
    hits = []
    for y0, y1, z0, z1, points, n in surfaces:
        if not (y0-1e-8 <= y <= y1+1e-8 and z0-1e-8 <= z <= z1+1e-8):
            continue
        winding = False
        for a, b in zip(points, points[1:]+points[:1]):
            if (a[2] > z) != (b[2] > z):
                winding ^= y < (b[1]-a[1])*(z-a[2])/(b[2]-a[2])+a[1]
        if not winding:
            continue
        a = points[0]
        x = a[0]-(n[1]*(y-a[1])+n[2]*(z-a[2]))/n[0]
        if x_min <= x <= x_max:
            hits.append(x)
    return min(hits) if hits else None


def axis_surfaces(polys, axis):
    if axis == 0:
        return ray_surfaces(polys), -16, -7.8
    require(axis == 2, 'Unknown exterior profile axis')
    turned = [[{'p': [c['p'][2], c['p'][1], c['p'][0]]} for c in p] for p in polys]
    return ray_surfaces(turned, -40, -20), -40, -20


def profile(polys):
    # Broad side screen plus a 1cm/2.5cm front-jamb grid from BOTH X and Z.
    # A side ray alone cannot see a missing front-facing cowl surface.
    configs = ((0, (.137, .5, 34), (-26.863, .5, 29)),
               (0, (-.073, .25, 68), (-26.973, .1, 23)),
               (2, (-.073, .25, 68), (-12.473, .1, 35)))
    out, cached = [], {}
    for axis, u, v in configs:
        if axis not in cached:
            cached[axis] = axis_surfaces(polys, axis)
        surfaces, lo, hi = cached[axis]
        hits = [first_hit(surfaces, u[0]+i*u[1], v[0]+j*v[1], x_min=lo, x_max=hi)
                for i in range(u[2]) for j in range(v[2])]
        out.append({'axis': axis, 'u': u, 'v': v, 'hits': hits})
    return out


def capture(baseline_path, stage, native_triangles=None):
    baseline, arrays = geometry(baseline_path)
    manifest = json.loads((stage/'manifest.json').read_text())
    edition = manifest.get('edition', 'Nightcap')
    approved = json.loads((ROOT/'tools/cortado/surface-reference.json').read_text())['arrays'][edition]
    for field, expected in approved.items():
        values = arrays[field]
        actual = hashlib.sha256(struct.pack('<'+str(len(values))+('i' if field.endswith('Index') else 'd'), *values)).hexdigest()
        require(actual == expected, 'Baseline lost approved '+field+' fingerprint')
    owners = json.loads((stage/'face-owners.json').read_text())['source_owners']
    require(len(owners) == len(baseline) == manifest['source_faces'], 'Baseline provenance count mismatch')
    partitions = {i for i, p in enumerate(baseline) if owners[i] in SPANNING and
                  min(c['p'][2] for c in p) < PARTITION_PLANE < max(c['p'][2] for c in p)}
    require(len(partitions) == (6 if edition == 'Nightcap' else 4) and
            set(manifest['partitioned_source_faces']) == partitions, 'Unreviewed partition exceptions')
    if edition == 'Nightcap':
        require(partitions == PARTITIONS, 'Original Nightcap crossing faces changed')
    require(set(manifest['moving_objects']) == MOVING, 'Unreviewed moving object ownership')
    require(set(manifest['spanning_objects']) == SPANNING, 'Unreviewed crossing geometry')
    relief = set(manifest.get('relief_source_faces', []))
    transfers = set(manifest.get('transfer_source_faces', []))
    replaced = {i for i, owner in enumerate(owners) if owner in OLD_HARDWARE}
    excluded = partitions | relief | replaced
    require(native_triangles is not None, 'Capture needs actual bundled Assimp --native-triangles for affected NGONs')
    triangulation = json.loads(Path(native_triangles).read_text())
    require(triangulation['source_faces'] == len(baseline), 'Native triangulation source-face count changed')
    native = {}
    for i in relief:
        triangles = triangulation['triangles'].get(str(i), [])
        require(len(triangles) <= len(baseline[i])-2 and all(len(t) == 3 and all(0 <= j < len(baseline[i]) for j in t) for t in triangles),
                'Invalid native source triangulation')
        native[i] = [[baseline[i][j] for j in tri] for tri in triangles]
    for i in replaced:
        require(inside(baseline[i], HINGE_BOX), 'Old hinge replacement exceeds hinge bounds')
    for i in relief:
        require(owners[i] in RELIEF_ROLES, 'Unreviewed original relief role: '+owners[i])
        # Some original floor/body polygons extend beyond the cut. Their corner
        # data is retained below so an entire large face cannot be exempted.
        box = SILL_BOX if owners[i] == 'Driver metal sill' else JAMB_BOX
        require(all(max(c['p'][j] for c in baseline[i]) >= box[0][j] and
                    min(c['p'][j] for c in baseline[i]) <= box[1][j] for j in range(3)),
                'Relief source does not meet the cab bounds')
    for i in transfers:
        require(owners[i] in SILL_GROOVES | {'Driver metal sill', 'Cortado welded body shell'}, 'Unreviewed transferred role')
        if i not in relief:
            require(inside(baseline[i], SILL_BOX if owners[i] in SILL_GROOVES | {'Driver metal sill'} else JAMB_BOX),
                    'Whole transferred source face escaped the bounded door work')

    def target_group(i, poly):
        return 'moving' if i in transfers else source_group(poly, owners[i])

    groups = {}
    for group in ('fixed', 'moving'):
        values = [p for i, p in enumerate(baseline) if i not in excluded and target_group(i, p) == group]
        groups[group] = {'faces': len(values), 'corners': sum(map(len, values)), 'sha256': digest(values)}
    output_owners = json.loads((stage/'face-owners.json').read_text())
    packed = {k: v for k, v in output_owners.items() if k != 'source_owners'}
    return {
        'version': 2, 'edition': edition, 'original_surface_arrays': approved,
        'baseline_fbx_sha256': hashlib.sha256(Path(baseline_path).read_bytes()).hexdigest(),
        'source_faces': len(baseline), 'protected': groups,
        'output_provenance_zlib85': base64.b85encode(zlib.compress(json.dumps(packed, separators=(',', ':')).encode(), 9)).decode(),
        'pivot_fbx': manifest['pivot_fbx'], 'open_degrees': -70,
        'moving_source_faces': [i for i, p in enumerate(baseline) if target_group(i, p) == 'moving'],
        'transfer_source_faces': sorted(transfers),
        'replaced_source_faces': sorted(replaced),
        'partitions': {str(i): baseline[i] for i in sorted(partitions)},
        'relief': {str(i): {'owner': owners[i], 'poly': baseline[i],
                            'native_triangles': triangulation['triangles'].get(str(i), [])} for i in sorted(relief)},
        'closed_outer_profile': profile([p for i, poly in enumerate(baseline) if i not in replaced
                                         for p in (native[i] if i in native else [poly])]),
        'notes': ['Reference generated from pre-door arrays pinned by existing surface-reference.json.',
                  'Protected signatures include exact positions, winding, normals, UV0 and UV2.',
                  'Outer profile is an offline visual regression screen, not swept collision.'],
    }


def check_assembly(actual, reference):
    require(reference['version'] == 2, 'Unknown preservation reference')
    approved = json.loads((ROOT/'tools/cortado/surface-reference.json').read_text())['arrays'][reference['edition']]
    require(reference['original_surface_arrays'] == approved, 'Preservation reference lost original surface fingerprint')
    n = reference['source_faces']
    moving = set(reference['moving_source_faces'])
    transfers = set(reference.get('transfer_source_faces', []))
    replaced = set(reference['replaced_source_faces'])
    relief = {int(i): value for i, value in reference['relief'].items()}
    partitions = set(map(int, reference['partitions']))
    exceptions = partitions | replaced | set(relief)
    deleted = cab_deletion(reference)
    deleted_ids = {r['source'] for r in deleted}
    present = {r['source'] for r in actual}
    removed = deleted_ids-present
    require(not removed or removed == deleted_ids, 'Partial or unreviewed cab-contents deletion')
    if removed:
        require(not any(r['owner'] in CAB_CONTENTS for r in actual), 'A modeled cab-content duplicate remains')
        require(not removed & exceptions, 'Cab deletion overlaps bounded door engineering')
    require(len(partitions) == (6 if reference['edition'] == 'Nightcap' else 4), 'Reference changed partition exceptions')
    groups, seen, by_source = {'fixed': [], 'moving': []}, Counter(), {}
    outer = []
    for item in actual:
        source, poly, owner, group = item['source'], item['poly'], item['owner'], item['group']
        require(group in groups, 'Unknown assembly group')
        if source is None:
            if hardware_role(owner):
                require(inside(poly, HINGE_BOX), 'Added hinge geometry exceeds hinge bounds')
                expected = 'moving' if 'moving ' in owner else 'fixed'
                require(group == expected, 'Hinge knuckle/leaf has wrong ownership')
                require(all(c['uv'][1] == [-1., -1.] for c in poly), 'New small hinge hardware must retain unbaked sentinel')
            else:
                require(owner == 'Driver front jamb relief cap', 'Unreviewed added role: '+owner)
                require(group == 'fixed' and inside(poly, JAMB_BOX), 'Relief cap escaped the cab bounds')
                outer.append(poly)
            continue
        require(isinstance(source, int) and 0 <= source < n, 'Invalid source-face identity')
        require(source not in replaced, 'Old replaced hinge remains in assembly')
        by_source.setdefault(source, {'fixed': [], 'moving': []})[group].append(poly)
        seen[source] += 1
        outer.append(poly)
        if source in partitions:
            require(owner in SPANNING, 'Partition exemption used for unrelated geometry')
        elif source in relief:
            original_owner = relief[source]['owner']
            if group == 'moving':
                require(source in transfers, 'Unapproved original body fragment transferred to the leaf')
                expected = 'Driver transferred outer sill' if original_owner == 'Driver metal sill' else 'Driver transferred front cowl'
                require(owner == expected and inside(poly, SILL_BOX if original_owner == 'Driver metal sill' else JAMB_BOX),
                        'Transferred cowl/sill fragment escaped its bounded role')
            else:
                require(owner == original_owner, 'Relief exemption used for unrelated geometry')
        else:
            require(group == ('moving' if source in moving else 'fixed'), 'A fixed leaf/trim duplicate or unrelated moving body face remains')
            groups[group].append(poly)
    for i in set(range(n))-exceptions:
        require(seen[i] == (0 if i in removed else 1), 'Protected source face missing or duplicated: '+str(i))
    actual_counts = {group: len(polys) for group, polys in groups.items()}
    if removed:
        # Virtual original polygons affect only the unchanged legacy aggregate.
        # Actual surfaces below remain the exported fixed body + moving leaf.
        groups['fixed'].extend(r['poly'] for r in deleted)
    for group, polys in groups.items():
        expected = reference['protected'][group]
        require(len(polys) == expected['faces'] and sum(map(len, polys)) == expected['corners'], 'Protected '+group+' topology changed')
        require(digest(polys) == expected['sha256'], 'Approved '+group+' geometry/normal/UV0/UV2 changed')
    for i in partitions:
        require(i in by_source, 'Crossing face missing')
        check_partition(reference['partitions'][str(i)], **by_source[i])
    for i, value in relief.items():
        originals = value['poly']
        rows = by_source.get(i, {'fixed': [], 'moving': []})
        fragments = rows['fixed'] + rows['moving']
        box = SILL_BOX if value['owner'] == 'Driver metal sill' else JAMB_BOX
        native = [[originals[j] for j in tri] for tri in value['native_triangles']]
        rendered_corners = {j for tri in value['native_triangles']
                            if length(area_vector([originals[k] for k in tri])) >= .00001 for j in tri}
        for corner_index, corner in enumerate(originals):
            if corner_index not in rendered_corners:
                # Local source degeneracies below 0.1 mm² are dropped by native
                # tessellation or clipping; protected non-door corners stay exact.
                continue
            if not inside([corner], box):
                require(any(corner_matches(corner, c) for p in fragments for c in p), 'Relief changed an original corner outside the cab')
        for p in fragments:
            for corner in p:
                if not inside([corner], box):
                    require(any(corner_matches(corner, c) for c in originals) or edge_corner_matches(corner, originals)
                            or native_corner_matches(corner, native),
                            'Relief created geometry/attributes outside the cab, source '+str(i))
        # The sill is a single original polygon split between fixed inner step
        # and moving outer lip; its boundary-area union is preserved exactly.
        # Cowl NGONs instead retain the bundled importer's original triangles.
        original_surface = [originals] if value['owner'] == 'Driver metal sill' else native
        require(length(sub(outside_area(original_surface, box), outside_area(fragments, box))) < .0003,
                'Relief changed surface coverage outside the cab, source '+str(i))
    cached = {}
    profile_changes = cab_profile_changes(reference, deleted) if removed else {}
    for config_index, config in enumerate(reference['closed_outer_profile']):
        axis, u, v = config['axis'], config['u'], config['v']
        if axis not in cached:
            cached[axis] = axis_surfaces(outer, axis)
        surfaces, lo, hi = cached[axis]
        for i in range(u[2]):
            for j in range(v[2]):
                a, b = u[0]+i*u[1], v[0]+j*v[1]
                ray_index = i*v[2]+j
                expected = profile_changes.get((config_index, ray_index), config['hits'][ray_index])
                hit = first_hit(surfaces, a, b, x_min=lo, x_max=hi)
                require((hit is None) == (expected is None) and (hit is None or abs(hit-expected) < .001),
                        'Closed outer union changed at axis/coordinates='+str((axis, a, b)))
    fixed = ray_surfaces([r['poly'] for r in actual if r['group'] == 'fixed'])
    leaf = ray_surfaces([r['poly'] for r in actual if r['group'] == 'moving'])
    pivot, angle = reference['pivot_fbx'], math.radians(reference['open_degrees'])
    cosine, sine = math.cos(angle), math.sin(angle)
    opened = []
    for row in actual:
        if row['group'] != 'moving':
            continue
        poly = []
        for corner in row['poly']:
            x, y, z = sub(corner['p'], pivot)
            poly.append({'p': [pivot[0]+cosine*x+sine*z, pivot[1]+y, pivot[2]-sine*x+cosine*z]})
        opened.append(poly)
    open_leaf = ray_surfaces(opened)
    for y in (6.35, 9.35, 12.35):
        for z in (-18., -17., -16.):
            # Stop inside the jamb at X=-9, before the approved seat cushion at
            # X=-8. The cab interior/seat must not be mistaken for a ghost wall.
            require(first_hit(fixed, y, z, x_max=-9) is None, 'Fixed body still blocks the driver entry aperture')
            require(first_hit(leaf, y, z, x_max=-9) is not None, 'Closed leaf no longer covers the entry aperture')
            require(first_hit(open_leaf, y, z, x_max=-9) is None, 'Opened leaf still blocks the driver entry aperture')
    return {'protected_fixed': actual_counts['fixed'], 'protected_moving': actual_counts['moving'],
            'removed_cab_faces': len(removed),
            'partitions': len(partitions), 'relief_sources': len(relief), 'aperture_rays': 9}


def script_contract(path):
    text = re.sub(r'/\*.*?\*/|//[^\n]*', '', Path(path).read_text(), flags=re.S)

    def blocks(kind, name, source=text):
        out = []
        for match in re.finditer(r'\b'+re.escape(kind)+r'\s+'+re.escape(name)+r'\s*\{', source):
            start, pos, depth = match.end(), match.end(), 1
            while depth and pos < len(source):
                depth += (source[pos] == '{')-(source[pos] == '}'); pos += 1
            require(depth == 0, 'Unclosed native script block')
            out.append(source[start:pos-1])
        return out

    def only(kind, name, source=text):
        found = blocks(kind, name, source)
        require(len(found) == 1, 'Expected one native '+kind+' '+name)
        return found[0]

    def fields(source):
        return dict(re.findall(r'\b(\w+)\s*=\s*([^,{}]+),', source))

    def values(source):
        return {k: v.strip() for k, v in fields(source).items()}

    def truth(data, key, default):
        return data.get(key, str(default)).lower() == 'true'

    ids = re.findall(r'\bvehicle\s+Cortado65(Nightcap(?:Stock)?|Sunbrew(?:Stock)?|CriticalBrew(?:Stock)?)\s*\{', text)
    require(len(ids) == 1, 'Expected one exact durable Cortado vehicle ID')
    edition = ids[0]
    vehicle = only('vehicle', 'Cortado65'+edition)
    require(re.search(r'template!\s*=\s*StepVan\s*,', vehicle), 'Native StepVan parts/locks were replaced')
    name = 'Cortado_'+edition+'_DriverDoor'
    model = values(only('model', name))
    require(model.get('mesh') == 'vehicles/'+name+'|'+name, 'Door mesh lookup mismatch')
    require(model.get('texture') == 'Vehicles/Cortado_'+edition, 'Door paint atlas changed')
    require(model.get('shader') == 'CortadoDriverDoor' and not truth(model, 'static', True), 'Door must use native skeletal shader/model')
    body = values(only('model', 'Cortado_'+edition))
    require(float(model.get('scale', 1)) == float(body.get('scale', 1)), 'Door and original body scale disagree')
    door = only('part', 'DoorFrontLeft', vehicle)
    require(truth(values(door), 'setAllModelsVisible', False), 'Missing door must remove its native leaf')
    require(values(only('model', 'Default', door)).get('file') == name, 'Driver part lost its native model binding')
    for state, reverse, animate in (('Close', False, True), ('Open', True, True),
                                     ('Closed', True, False), ('Opened', False, False)):
        anim = values(only('anim', state, door))
        require(anim.get('anim') == 'CortadoDriverClosing' and truth(anim, 'reverse', False) == reverse
                and truth(anim, 'animate', True) == animate and not truth(anim, 'loop', False),
                'Incorrect native '+state+' endpoint/transition')
    for window in blocks('part', 'WindowFrontLeft', vehicle):
        require(not blocks('model', 'Default', window), 'Window Default suppresses native uninstall bit')
    for part in ('DoorFrontRight', 'DoorRear'):
        if 'Cortado bodywork bindings v1' not in Path(path).read_text():
            require(not blocks('part', part, vehicle), 'Unrelated original door binding changed')
        else:
            # Explicit native bodywork revision: each added leaf has its own
            # model, rigid clip and matching open/closed endpoints.
            side = 'Passenger' if part == 'DoorFrontRight' else 'Rear'
            leaf = only('part', part, vehicle)
            bound = 'Cortado_'+edition+'_'+side+'Door'
            require(values(only('model', 'Default', leaf)).get('file') == bound,
                    'Added leaf lost its native part binding')
            definition = values(only('model', bound))
            require(definition.get('mesh') == 'vehicles/'+bound+'|'+bound and
                    definition.get('shader') == 'Cortado'+side+'Door' and
                    not truth(definition, 'static', True), 'Added leaf model/rig mismatch')
            for state, reverse, animate in (('Close', False, True), ('Open', True, True),
                                           ('Closed', True, False), ('Opened', False, False)):
                anim = values(only('anim', state, leaf))
                require(anim.get('anim') == 'Cortado'+side+'Closing' and
                        truth(anim, 'reverse', False) == reverse and
                        truth(anim, 'animate', True) == animate and not truth(anim, 'loop', False),
                        'Incorrect added leaf endpoint/transition')
    require(values(vehicle).get('textureRust') == 'Vehicles/Cortado_'+edition+'_Surface', 'Native contact texture binding lost')
    return edition


def mutation_checks(actual, reference, script=None):
    partitions = set(map(int, reference['partitions']))
    exceptions = partitions | set(reference['replaced_source_faces']) | set(map(int, reference['relief']))
    protected = next(i for i, r in enumerate(actual) if r['source'] is not None and r['source'] not in exceptions)
    tested = []

    def reject(label, changed):
        try:
            check_assembly(changed, reference)
        except AssertionError:
            tested.append(label)
            return
        raise AssertionError('Regression check accepted mutation: '+label)

    for label, field in (('position', 'p'), ('normal', 'n'), ('paint UV', 'uv0'), ('contact UV', 'uv1')):
        changed = list(actual); row = dict(actual[protected]); changed[protected] = row
        row['poly'] = json.loads(json.dumps(row['poly']))
        target = row['poly'][0]['uv'][int(field[-1])] if field.startswith('uv') else row['poly'][0][field]
        target[0] += .01
        reject(label, changed)
    reject('missing original face', actual[:protected]+actual[protected+1:])
    leaf = next(r for r in actual if r['group'] == 'moving' and r['source'] not in exceptions and r['source'] is not None)
    reject('fixed ghost leaf', actual + [dict(leaf, group='fixed')])
    crossing = next(i for i, r in enumerate(actual) if r['source'] in partitions)
    reject('missing seam fragment', actual[:crossing]+actual[crossing+1:])
    deleted = cab_deletion(reference)
    if deleted and not any(r['owner'] in CAB_CONTENTS for r in actual):
        reject('partial cab restoration', actual+[deleted[0]])
        reject('cab copy without provenance', actual+[dict(deleted[0], source=None)])
    if script:
        require(script_contract(script), 'Native script contract')
    return tested


def check_installed(edition):
    """Stable host-test API; immutable provenance replaces no approved hashes."""
    manifest_path = ROOT/'tools/cortado'/('native-assets.json' if edition == 'Nightcap' else 'assets-'+edition.lower()+'.json')
    manifest = json.loads(manifest_path.read_text())
    if manifest.get('revision') in ('approved-audit-20261026', 'concealed-cab-20261026', 'clean-seam-cab-20261026', 'fitted-ladder-roof-20261026', 'fitted-ladder-roof-v2-20261026', 'six-cortado-20261026'):
        import sys
        sys.path.insert(0, str(ROOT/'tools/cortado'))
        import review_contract
        return review_contract.check(edition, manifest=manifest)
    reference = json.loads((ROOT/'tools/cortado/doors'/('closed-reference-'+edition.lower()+'.json')).read_text())
    actual, _ = records(MOD_ROOT/'common/media/models_X/vehicles', reference)
    result = check_assembly(actual, reference)
    result['native_script'] = script_contract(MOD_ROOT/'common/media/scripts/vehicles'/('Cortado65'+edition+'.txt'))
    result['skeletal'] = skeletal_contract(MOD_ROOT/'common/media/models_X/vehicles'/('Cortado_'+edition+'_DriverDoor.fbx'))
    return result


def skeletal_contract(path):
    """Check shipped rig/skin/take data without needing a Java runtime."""
    ns = geometry(path, {'Geometry', 'Model', 'Deformer', 'AnimationStack', 'AnimationCurveNode', 'AnimationCurve', 'Connections'})
    objects = {p[0]: (n, p, ch) for n, p, ch in ns if n != 'Connections'}
    connections = [p for n, props, children in ns if n == 'Connections' for name, p, ch in children if name == 'C']
    models = {p[1].split(b'\x00')[0].decode(): p[0] for n, p, ch in ns if n == 'Model'}
    require(set(models) == {'VehicleSkeleton', 'VehicleRoot', 'CortadoDriverHinge', Path(path).stem}, 'Unexpected skeletal model hierarchy')
    limbs = {p[0] for n, p, ch in ns if n == 'Model' and p[2] == b'LimbNode'}
    require(limbs == {models['VehicleRoot'], models['CortadoDriverHinge']}, 'Door must have exactly root and hinge bones')
    require([b'OO', models['VehicleRoot'], models['VehicleSkeleton']] in connections and
            [b'OO', models['CortadoDriverHinge'], models['VehicleRoot']] in connections, 'Native root/hinge parenting lost')
    geos = [(p[0], ch) for n, p, ch in ns if n == 'Geometry']
    require(len(geos) == 1, 'Door must have one skinned leaf geometry')
    gid, children = geos[0]
    count = len(next(p[0] for n, p, ch in children if n == 'Vertices'))//3
    skins = [p[0] for n, p, ch in ns if n == 'Deformer' and p[2] == b'Skin']
    require(len(skins) == 1 and [b'OO', skins[0], gid] in connections, 'Leaf geometry lost native skin binding')
    weighted = 0
    for n, p, children in ns:
        if n != 'Deformer' or p[2] != b'Cluster':
            continue
        fields = {n: p[0] for n, p, ch in children}
        indices, weights = fields.get('Indexes', ()), fields.get('Weights', ())
        if not indices:
            continue
        require([b'OO', p[0], skins[0]] in connections and [b'OO', models['CortadoDriverHinge'], p[0]] in connections,
                'Leaf weights reference another bone/skin')
        require(len(indices) == len(weights) == count and set(indices) == set(range(count)) and
                all(w == 1.0 for w in weights), 'Missing, repeated or flexible driver-door weights')
        weighted += 1
    require(weighted == 1, 'Exactly one rigid hinge cluster is required')
    takes = [p[1].split(b'\x00')[0] for n, p, ch in ns if n == 'AnimationStack']
    require(takes == [b'CortadoDriverClosing'], 'Native part clip lookup would fail')
    rotations = [p[1] for p in connections if len(p) == 4 and p[0] == b'OP' and
                 p[2] == models['CortadoDriverHinge'] and p[3] == b'Lcl Rotation']
    require(len(rotations) == 1, 'Hinge rotation channel missing')
    ycurves = [p[1] for p in connections if len(p) == 4 and p[0] == b'OP' and p[2] == rotations[0] and p[3] == b'd|Y']
    require(len(ycurves) == 1, 'Hinge Y rotation curve missing')
    for uid, (kind, props, children) in objects.items():
        if kind != 'AnimationCurve':
            continue
        fields = {n: p[0] for n, p, ch in children}
        times, values = fields['KeyTime'], fields['KeyValueFloat']
        require(len(times) == len(values) >= 2 and all(a < b for a, b in zip(times, times[1:])), 'Malformed native animation keys')
        require(abs((times[-1]-times[0])/46186158000-1) < .000001, 'Door clip duration changed')
        if uid == ycurves[0]:
            require(abs(values[0]+70) < .0001 and abs(values[-1]) < .0001 and
                    all(a <= b for a, b in zip(values, values[1:])), 'Door closing endpoints/sweep changed')
        else:
            require(max(values)-min(values) < .00001, 'Root/hinge pivot or scale moves during the door sweep')
    return {'control_vertices': count, 'rigid_clusters': weighted, 'clip': 'CortadoDriverClosing'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage', type=Path, required=True)
    parser.add_argument('--baseline', type=Path)
    parser.add_argument('--native-triangles', type=Path, help='Bundled Assimp triangle-corner map for reference capture')
    parser.add_argument('--reference', type=Path, default=ROOT/'tools/cortado/doors/closed-reference-nightcap.json')
    parser.add_argument('--capture-reference', type=Path,
                        help='Create a fresh immutable reference from --baseline; never overwrite one')
    parser.add_argument('--script', type=Path, help='Candidate native vehicle/model script to check separately')
    parser.add_argument('--self-test', action='store_true', help='Prove actual assembly mutations are rejected')
    args = parser.parse_args()
    if args.capture_reference:
        require(args.baseline is not None, 'Reference capture requires the pinned --baseline FBX')
        reference = capture(args.baseline, args.stage, args.native_triangles)
    else:
        reference = json.loads(args.reference.read_text())
    actual, owners = records(args.stage)
    result = check_assembly(actual, reference)
    if args.script:
        result['native_script'] = script_contract(args.script)
    if args.self_test:
        result['rejected_mutations'] = mutation_checks(actual, reference, args.script)
    if args.capture_reference:
        require(not args.capture_reference.exists(), 'Never overwrite an immutable preservation reference')
        with args.capture_reference.open('x') as out:
            json.dump(reference, out, indent=2); out.write('\n')
    print('PASS Cortado driver assembly:', json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
