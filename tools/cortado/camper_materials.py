"""Original compact-camper atlas details and planar UVs, without Blender imports.

These pure helpers are shared by the native exporter and host regression checks.
Colors and returned RGBA values use the exporter's existing sRGB convention.
"""
import hashlib
import math

GLASS_MASK = (.125, .5, .875)
MIRROR_MASK = (.875, .5, .125)


# Native B42 vehicle mask zones 18..23. Values are data, not display colors.
LIGHT_ZONES = {
    'headRight': (18, (.25, 0.0, 0.0)),
    'headLeft': (19, (.75, 0.0, 0.0)),
    'tailRight': (20, (0.0, .75, 0.0)),
    'tailLeft': (21, (0.0, .25, 0.0)),
    'brakeRight': (22, (.5, .25, 0.0)),
    'brakeLeft': (23, (.5, .75, 0.0)),
}


def light_role_for_object(object_name, center):
    """Map only authored lamp lenses to native roles; indicators stay unassigned.

    Coordinates are original Blender metres before wheel-height removal. The
    provisional body handedness is +X native right, pending the one-bulb check.
    Rear red lenses combine low tail illumination and full brake illumination in
    the shader; no turn-signal behavior is introduced.
    """
    x, y, z = center
    if abs(x) < 1e-6:
        return None
    side = 'Right' if x > 0 else 'Left'
    if object_name.startswith('Round sealed beam'):
        return 'head'+side
    if object_name.startswith('Roof marker'):
        return ('head' if y > 0 else 'tail')+side
    if object_name.startswith('Rear light'):
        return ('brake' if z > 1.4 else 'tail')+side
    return None


def lit_lens_texel(material_name, role, u, v):
    """Original warm sealed beam, amber marker and red rear emission palette."""
    assert role in LIGHT_ZONES
    amber = 'amber' in material_name.lower()
    if amber:
        color, alpha = (1.0, .43, .075), .68
    elif role.startswith('head'):
        color, alpha = (1.0, .87, .64), 1.0
    else:
        color, alpha = (1.0, .055, .025), 1.0
    # Restrained lens fluting adds original surface detail without a bloom halo.
    fluting = .96+.04*math.cos(u*math.tau*13)**2
    return [c*fluting for c in color]+[alpha]


def noise2(x, y, seed):
    """Small deterministic value noise; all atlas detail is original."""
    ix, iy = math.floor(x), math.floor(y)
    fx, fy = x-ix, y-iy
    fx, fy = fx*fx*(3-2*fx), fy*fy*(3-2*fy)

    def sample(a, b):
        return (math.sin(a*127.1+b*311.7+seed*17.13)*43758.5453) % 1

    low = sample(ix, iy)*(1-fx)+sample(ix+1, iy)*fx
    high = sample(ix, iy+1)*(1-fx)+sample(ix+1, iy+1)*fx
    return low*(1-fy)+high*fy


def atlas_texel(material_name, color, aged, u, v):
    """Restrained paint fade, material grain and baked smoked-glass reflection."""
    seed = int.from_bytes(hashlib.sha256(material_name.encode()).digest()[:2], 'little')
    broad = noise2(u*3.5, v*3.5, seed)-.5
    grain = noise2(u*45, v*45, seed+1)-.5
    fine = noise2(u*110, v*110, seed+2)-.5
    name = material_name.lower()
    shade = 1+broad*(.075 if aged else .035)+grain*.022+fine*.012
    blend, reflection = 0.0, (0.0, 0.0, 0.0)
    if 'glass' in name or 'glazing' in name:
        # Opaque smoky cab glass keeps a readable silhouette in the native game.
        # A broad, soft diagonal highlight suggests sky rather than a clear view.
        band = math.exp(-((u+.32*v-.64)/.16)**2)
        shade = .78+.26*v+grain*.014
        blend = .035+.15*band
        reflection = (.53, .64, .65)
    elif 'tire' in name or 'rubber' in name:
        groove = max(0.0, math.cos((u*17+v*.7)*math.tau))**14
        shade = .96+broad*.07+grain*.055-groove*.07
    elif any(word in name for word in ('steel', 'aluminium', 'fasteners', 'armor')):
        brushing = noise2(u*5, v*115, seed+3)-.5
        shade += brushing*.065
        # Sparse, dull hairline scuffs rather than conspicuous damage.
        scuff = max(0.0, noise2(u*11, v*90, seed+4)-.8)*.12
        shade -= scuff
    elif 'canvas' in name or 'curtain' in name or 'strap' in name:
        weave = math.sin(u*math.tau*29)*math.sin(v*math.tau*29)
        shade += weave*.025
    elif 'paint' in name or 'stripe' in name or 'ivory roof' in name:
        # Low contrast weathering preserves the selected ivory/orange and dark
        # faded forest-green palettes. No rust patches or chipped paint added.
        grime = max(0.0, noise2(u*7, v*5, seed+5)-.58)
        shade -= grime*(.16 if aged else .07)
        shade += .018*(v-.5)
    result = [max(0.0, min(1.0, c*shade*(1-blend)+r*blend))
              for c, r in zip(color, reflection)]
    return result+[1.0]


def face_tile_uvs(coords, normal, tile, glass=False):
    """Planar face UVs inside an inset tile, keeping a bounded physical scale.

    Polygon corners get distinct UVs instead of sampling one constant texel.
    Axis-aligned panels keep their world vertical direction; large panels reduce
    the nominal 24 px/m uniformly to fit without crossing a material boundary.
    """
    dominant = max(range(3), key=lambda axis: abs(normal[axis]))
    axes = (1, 2) if dominant == 0 else ((0, 2) if dominant == 1 else (0, 1))
    projected = [(p[axes[0]], p[axes[1]]) for p in coords]
    lo = [min(p[a] for p in projected) for a in range(2)]
    hi = [max(p[a] for p in projected) for a in range(2)]
    spans = [hi[a]-lo[a] for a in range(2)]
    # 2.5px of inset survives bilinear filtering; texture mipmaps may soften
    # detail at distance, but the UVs never select a neighboring material tile.
    usable = 59.0
    scale = min(24.0, usable/max(max(spans), 1e-8))
    middle = [(hi[a]+lo[a])*.5 for a in range(2)]
    uv = []
    for p in projected:
        local = [32+(p[a]-middle[a])*scale for a in range(2)]
        if glass and axes[1] == 2 and spans[1] > 1e-8:
            # Use the whole restrained glass gradient even on short cab panes.
            local[1] = 2.5+(p[1]-lo[1])/spans[1]*usable
        uv.append(((tile % 8*64+local[0])/512,
                   (tile // 8*64+local[1])/512))
    return uv
