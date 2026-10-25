"""Blender geometry regression on the separate --wheel-review .blend.

Blender --background REVIEW.blend --python tools/motorhome/verify-wheel-review.py
Checks actual authored mesh bounds through a conservative steering/compression
envelope, not native physics. Writes wheel-clearance.json beside the review.
"""
import hashlib
import json
import math
from pathlib import Path

import bpy

report = {'scope': 'authored mesh AABB clearance; native suspension unverified',
          'blend_sha256': hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
          'wheel_center_x_m': .84, 'steering_rad': [-.9, .9],
          'compression_m': [0, .06, .12], 'variants': []}
prefixes = ('Underbody chassis', 'Wheel well backing', 'Lower body panel',
            'Angular wheel arch', 'Front/rear lower body', 'Period bumper')


def bounds(points):
    return [(min(p[i] for p in points), max(p[i] for p in points)) for i in range(3)]


def separation(a, b):
    # Disjoint AABBs prove disjoint meshes. Overlapping boxes conservatively
    # fail even if the enclosed surfaces might happen to miss each other.
    gaps = [max(0, a[i][0]-b[i][1], b[i][0]-a[i][1]) for i in range(3)]
    return math.sqrt(sum(gap*gap for gap in gaps))


for scene_name in ('01 Ivory Base', '02 Forest Base', '03 Ivory Armored', '04 Forest Armored'):
    scene = bpy.data.scenes[scene_name]
    assert scene.get('wheel_review'), 'Use the separate recessed-wheel review'
    objects = [o for o in bpy.data.collections[scene_name].objects if o.type == 'MESH']
    obstacles = [(o.name, bounds([v.co for v in o.data.vertices]))
                 for o in objects if o.name.startswith(prefixes)]
    assert len(obstacles) >= 20, 'Missing chassis/arch obstacles'
    groups = {}
    for obj in objects:
        axle = obj.get('wheel_axle_y')
        if axle is not None:
            side = 1 if obj.data.vertices[0].co.x > 0 else -1
            groups.setdefault((side, axle), []).extend(tuple(v.co) for v in obj.data.vertices)
    assert len(groups) == 4, 'Expected the compact four-wheel review'
    closest = float('inf')
    samples = 0
    for (side, axle), vertices in groups.items():
        center = side*scene['wheel_center_x_m']
        straight = bounds(vertices)
        outer = max(abs(straight[0][0]), abs(straight[0][1]))
        assert 1.075-outer >= .05-1e-6, 'Straight rim/tire protrudes from body'
        for angle in ([i*.05 for i in range(-18, 19)] if axle > 0 else [0]):
            cosine, sine = math.cos(angle), math.sin(angle)
            for compression in report['compression_m']:
                moved = [(center+(x-center)*cosine-(y-axle)*sine,
                          axle+(x-center)*sine+(y-axle)*cosine, z+compression)
                         for x, y, z in vertices]
                wheel_bounds = bounds(moved)
                for name, obstacle in obstacles:
                    gap = separation(wheel_bounds, obstacle)
                    assert gap >= .02-1e-6, (scene_name, side, axle, angle,
                        compression, 'wheel clearance below 20mm', name, gap)
                    closest = min(closest, gap)
                samples += 1
    doors = [o for o in objects if o.name.startswith('Cab door seam') and 'trim' not in o.name]
    assert len(doors) == 2
    door_gap = min(1.19-max(v.co.y for v in door.data.vertices) for door in doors)
    assert door_gap >= .10, 'Door encroaches on front arch'
    report['variants'].append({'scene': scene_name, 'wheel_configurations': samples,
        'minimum_obstacle_clearance_m': closest, 'door_arch_gap_m': door_gap,
        'straight_hub_recess_m': 1.075-outer})

target = Path(bpy.data.filepath).parent/'wheel-clearance.json'
target.write_text(json.dumps(report, indent=2)+'\n')
print('WHEEL_REVIEW_PASS', json.dumps(report))
