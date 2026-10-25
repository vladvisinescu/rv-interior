"""Compare actual review meshes and bound new detail clearance in Blender.

Blender --background REVIEW.blend --python-exit-code 1 --python
tools/motorhome/verify-detail-review.py -- BASELINE.blend [--refitted-wheels]
Writes detail-clearance.json beside REVIEW. This is not native certification.
"""
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import re
import sys

import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from model_geometry import model_points

baseline = Path(sys.argv[sys.argv.index('--') + 1]).resolve()
review = Path(bpy.data.filepath).resolve()
assert baseline != review, 'Compare against the preserved earlier review'
refitted = '--refitted-wheels' in sys.argv
names = ('01 Ivory Base', '02 Forest Base', '03 Ivory Armored', '04 Forest Armored')
current = {name: bpy.data.collections[name] for name in names}
with bpy.data.libraries.load(str(baseline), link=False) as (source, loaded):
    assert all(name in source.collections for name in names)
    loaded.collections = list(names)
previous = dict(zip(names, loaded.collections))


def stem(name):
    return re.sub(r'\.\d+$', '', name)


def signature(obj):
    return (stem(obj.name), tuple(tuple(p) for p in points(obj)),
            tuple(tuple(p.vertices) for p in obj.data.polygons),
            tuple((m.type, m.width, m.segments) for m in obj.modifiers if m.type == 'BEVEL'))


def points(obj):
    # Keep the vehicle root's comparison-grid placement out of local checks,
    # but include transforms applied to individual parts in Blender.
    return model_points(obj)


def protected(obj, replace_tandem=False):
    if replace_tandem and obj.name.startswith('Angular wheel arch') and max(p.y for p in points(obj)) < 0:
        return False
    return obj.get('wheel_axle_y') is not None or obj.name.startswith(
        ('Underbody chassis', 'Wheel well backing', 'Angular wheel arch'))


def wheel_shapes(objects):
    centers = {}
    for obj in objects:
        if stem(obj.name) == 'Tire':
            b = bounds(points(obj))
            x = (b[0][0]+b[0][1])/2
            centers[(1 if x > 0 else -1, obj['wheel_axle_y'])] = x
    shapes = Counter()
    for obj in objects:
        axle = obj.get('wheel_axle_y')
        if axle is not None:
            verts = points(obj)
            side = 1 if verts[0].x > 0 else -1
            center = centers[(side, axle)]
            shapes[(stem(obj.name), side, axle,
                    tuple((round(p.x-center, 6),round(p.y, 6),round(p.z, 6)) for p in verts),
                    tuple(tuple(p.vertices) for p in obj.data.polygons))] += 1
    return shapes


def bounds(points):
    return [(min(p[i] for p in points), max(p[i] for p in points)) for i in range(3)]


def gap(a, b):
    return math.sqrt(sum(max(0, a[i][0]-b[i][1], b[i][0]-a[i][1])**2 for i in range(3)))


report = {'scope': 'authored mesh AABB checks only; native steering/suspension unverified',
          'refitted_wheels': refitted,
          'baseline_sha256': hashlib.sha256(baseline.read_bytes()).hexdigest(),
          'review_sha256': hashlib.sha256(review.read_bytes()).hexdigest(),
          'steering_rad': [-.9, .9], 'compression_m': [0, .06, .12], 'variants': []}
for name in names:
    scene = bpy.data.scenes[name]
    assert scene.get('detail_review'), 'Use a detail review file'
    large = bool(scene.get('large_review'))
    factor = 1.18 if large else 1
    tandem = large and bool(scene.get('continuous_tandem_arch'))
    objects = [o for o in current[name].objects if o.type == 'MESH']
    old = [o for o in previous[name].objects if o.type == 'MESH']
    if refitted:
        assert large and scene.get('wheel_review'), 'Refit comparison is for the larger wheel review'
        assert wheel_shapes(objects) == wheel_shapes(old), 'Refit changed wheel shapes or axle positions'
        protected_new = Counter(signature(o) for o in objects if o.name.startswith('Continuous tandem wheel arch'))
        assert protected_new == Counter(signature(o) for o in old if o.name.startswith('Continuous tandem wheel arch')), (
            name, 'Corrected tandem opening changed')
    else:
        protected_new = Counter(signature(o) for o in objects if protected(o, tandem))
        assert protected_new == Counter(signature(o) for o in old if protected(o, tandem)), (
            name, 'Wheel/chassis/arch geometry changed')
    if tandem:
        if any(o.name.startswith('Continuous tandem wheel arch') for o in old):
            assert Counter(signature(o) for o in objects if o.name.startswith('Continuous tandem wheel arch')) == Counter(
                signature(o) for o in old if o.name.startswith('Continuous tandem wheel arch')), 'Established tandem opening changed'
        arches = [o for o in objects if o.name.startswith('Continuous tandem wheel arch')]
        assert len(arches) == 10, 'Expected five connected tandem trim segments per side'
        assert not any(o.name.startswith('Angular wheel arch') and
                       max(p.y for p in points(o)) < 0 for o in objects), 'Overlapping rear arches remain'
        # Only the high shared rail may cross between the rear wheel centers.
        middle = -1.70*factor
        crossing = [bounds(points(o)) for o in arches
                    if min(p.y for p in points(o)) < middle < max(p.y for p in points(o))]
        assert len(crossing) == 2 and all(b[2][0] > .98 for b in crossing), 'Central arch legs remain'
    assert not any(o.name.startswith('Curtain behind glass') for o in objects)
    retained = Counter(signature(o) for o in old)
    changed = []
    for obj in objects:
        key = signature(obj)
        if retained[key]:
            retained[key] -= 1
        else:
            changed.append(obj)
    assert changed or (scene.get('secured_canvas_review') and 'Armored' not in name), 'No detail revision found'
    obstacles = [(o.name, bounds(points(o))) for o in changed if o.get('wheel_axle_y') is None]
    groups = {}
    for obj in objects:
        axle = obj.get('wheel_axle_y')
        if axle is not None:
            vertices = points(obj)
            side = 1 if vertices[0].x > 0 else -1
            groups.setdefault((side, axle*factor), []).extend(tuple(p) for p in vertices)
    assert len(groups) == (6 if large else 4)
    closest, nearest, samples = float('inf'), None, 0
    for (side, axle), vertices in groups.items():
        x_center = side*scene['wheel_center_x_m']
        for angle in ([i*.05 for i in range(-18, 19)] if axle > 0 else [0]):
            cosine, sine = math.cos(angle), math.sin(angle)
            for compression in report['compression_m']:
                swept = bounds([(x_center+(x-x_center)*cosine-(y-axle)*sine,
                                 axle+(x-x_center)*sine+(y-axle)*cosine, z+compression)
                                for x, y, z in vertices])
                for obj_name, obstacle in obstacles:
                    distance = gap(swept, obstacle)
                    assert distance >= .02-1e-6, (name, obj_name, 'New detail within 20mm of wheel envelope', distance)
                    if distance < closest:
                        closest, nearest = distance, obj_name
                samples += 1
    doors = [o for o in objects if stem(o.name) == 'Cab door seam']
    assert len(doors) == 2
    door_gap = min(1.19*factor-max(p.y for p in points(o)) for o in doors)
    assert door_gap >= .10
    # Keep panels behind the door. The larger revision also relocates its
    # rearward panels onto the solid body ahead of the tandem arch.
    panels = [o for o in objects if stem(o.name) in ('Lower service hatch', 'Fitted lower armor')]
    rear_arch_end = (-.83 if large else -1.23)*factor
    for obj in panels:
        b = bounds(points(obj))
        assert b[1][1] < .415*factor, (name, obj.name, 'Panel crosses door')
        if large:
            assert b[1][0] > rear_arch_end, (name, obj.name, 'Panel crosses tandem arch')
    support_prefixes = ('Rack load', 'Rack crossmember', 'Rack left load', 'Rack right load',
                        'Utility case support', 'Solar rack', 'Solar support')
    supports = [o for o in objects if o.name.startswith(support_prefixes)]
    hvac = [o for o in objects if o.name.startswith(('Small rooftop AC', 'AC mounting', 'AC louvre', 'Low roof vent'))]
    hvac_gap = min((gap(bounds(points(a)), bounds(points(b)))
                    for a in supports for b in hvac), default=None)
    if 'Armored' in name:
        assert supports and hvac_gap >= .06, (name, 'Roof support encroaches on AC/vent', hvac_gap)
    canvas_gap, handle_gap = None, None
    if scene.get('secured_canvas_review') and 'Armored' in name:
        feet = [o for o in objects if stem(o.name) == 'Rack foot']
        upper_rails = [bounds(points(o)) for o in objects if o.name.startswith('Rack rail')
                       and bounds(points(o))[2][0] > 3]
        assert len(feet) == 10 and len(upper_rails) == 4
        for foot in feet:
            b = bounds(points(foot))
            assert b[2][0] < 2.72 and b[2][1] >= 3.03-1e-6, 'Rack upright does not reach both roof and upper rail'
            assert min(gap(b,rail) for rail in upper_rails) < .001, 'Disconnected upper rack rail'
        rolls = [o for o in objects if stem(o.name) == 'Rolled canvas']
        cases = [o for o in objects if stem(o.name) == 'Secured roof case'
                 and abs(sum(bounds(points(o))[0])/2+.59) < 1e-5]
        pads = [o for o in objects if stem(o.name) == 'Canvas saddle pad']
        bands = [o for o in objects if stem(o.name) == 'Canvas securing band']
        assert len(rolls) == len(cases) == 1 and len(pads) == len(bands) == 2
        roll, case = bounds(points(rolls[0])), bounds(points(cases[0]))
        canvas_gap = roll[2][0]-case[2][1]
        assert .005 <= canvas_gap <= .015, 'Canvas does not rest on its mounting pads'
        assert all(case[i][0] < roll[i][0] < roll[i][1] < case[i][1] for i in (0,1)), 'Canvas overhangs case'
        for pad in pads:
            b = bounds(points(pad))
            assert abs(b[2][0]-case[2][1]) < .001 and abs(b[2][1]-roll[2][0]) < .001, 'Disconnected canvas support'
        for band in bands:
            upper = [p for p in points(band) if p.z >= 3.325-1e-5]
            radii = [math.hypot(p.y/factor+1.13,p.z-3.325) for p in upper]
            assert min(radii) >= .132 and max(radii) <= .134, 'Band floats above or cuts into canvas'
        handles = [bounds(points(o)) for o in objects if stem(o.name) == 'Case handle']
        buckles = [bounds(points(o)) for o in objects if stem(o.name) == 'Case strap buckle']
        assert len(handles) == 4 and len(buckles) == 8
        handle_gap = min(gap(a,b) for a in handles for b in buckles)
        assert handle_gap >= .01, 'Case handle overlaps a strap buckle'
    report['variants'].append({'scene': name, 'protected_meshes': sum(protected_new.values()),
        'preserved_wheel_part_meshes': sum(wheel_shapes(objects).values()) if refitted else None,
        'canvas_case_gap_m': canvas_gap, 'minimum_case_handle_buckle_gap_m': handle_gap,
        'continuous_tandem_arch': tandem,
        'new_or_reworked_meshes': len(changed), 'wheel_configurations': samples,
        'minimum_changed_part_wheel_clearance_m': closest if obstacles else None, 'nearest_changed_part': nearest,
        'door_arch_gap_m': door_gap, 'minimum_support_hvac_gap_m': hvac_gap})

(review.parent/'detail-clearance.json').write_text(json.dumps(report, indent=2)+'\n')
print('DETAIL_REVIEW_PASS', json.dumps(report))
