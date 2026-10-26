"""Edition roof and housing palettes; Blender-only application is explicitly opted in."""
HOUSING_COLOR = {
    'Nightcap': (.44, .34, .40),
    'Sunbrew': tuple(v*.78 for v in (.72, .64, .49)),
    'CriticalBrew': tuple(v*.78 for v in (.70, .62, .47)),
}
VENT_MATERIAL = 'Nightcap preview | charcoal roof vent'
AC_OBJECT = 'Vehicle roof | Loadout study | Vintage A/C shroud'


def apply_housings(scene, edition, lighten_roof=False):
    import bpy
    if edition == 'Nightcap' and lighten_roof:
        # Medium dusty plum leaves room for native lighting to describe the
        # existing rounded crown; the narrow front brow keeps its dark accent.
        for name in ('Nightcap preview | deepest plum roof', 'Nightcap | Lavender roof'):
            roof = bpy.data.materials[name]
            bs = next(n for n in roof.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
            bs.inputs['Base Color'].default_value = (.20, .10, .17, 1)
            roof.diffuse_color = (.20, .10, .17, 1)
    material = bpy.data.materials[VENT_MATERIAL]
    color = (*HOUSING_COLOR[edition], 1)
    bs = next(n for n in material.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value = color
    material.diffuse_color = color
    # Reuse an existing dedicated paint tile; other roof equipment keeps its
    # own material and all reserved atlas slots remain stable.
    shroud = scene.objects[AC_OBJECT]
    assert len(shroud.data.materials) == 1
    shroud.data.materials[0] = material
