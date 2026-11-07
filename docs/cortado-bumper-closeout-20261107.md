# Cortado bumper closeout

The three equipped Cortados now use their original reinforced front bumpers.
The blade, extension rails and mounting hardware are removed from Pewter,
Sunbrew and Critical Brew. The stock models, four-wheel chassis, door rigs,
lamp banks, armour, maps and vehicle IDs are preserved.

## Native parts and older saves

The existing `CortadoFrontAssembly` slot now accepts the same craftable front
bumper across all six variants. The workshop manual teaches ten recipes
and its cover shows the bumper. The old `Base.CortadoPlough` item and its fixing
definition remain registered for previously fitted or stored inventory. The
legacy item keeps its identity and can be removed through the slot's ordinary
uninstall path. The bumper mesh represents the occupied front slot until the
old item is removed. The legacy item is retained solely for save compatibility.

[COD-185](https://piurel.atlassian.net/browse/COD-185) is retired. Its two
candidate boxes were never part of the canonical payload. The collision
study and the pre-closeout plough masters are in `Vehicle-Studies-25-27.zip`.

## Authoring and verification

Three editable masters and their source/output hashes are under
`.local/cortado-bumper-closeout-20261107/blender-final/`. They were derived
from the pinned colour sources by removing only the 33 objects belonging to
the snowplough assembly. The Pewter Workbench render in that directory shows
the retained bumper, grille and recovery hardware.

To replay the closeout, first restore the pre-closeout masters from the
archive. Rebuild into a new directory:

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --threads 2 \
  --python-exit-code 1 --python tools/cortado/closeout-blender.py -- FRESH_DIRECTORY
```

The [native staging tool](../tools/cortado/stage-bumper-closeout.py) takes the
original `parts-v3` stage and a fresh output directory. It extracts only the
bumper and flange bolts from each accepted native front mesh. All 560 retained
triangles per trim preserve their positions, corner normals and both UV layers.
Each removed plough assembly accounts for 1,612 triangles. The new overlay
pins the three results while retaining the historical bodywork reference.

The isolated B42 importer accepted all 45 bodywork meshes. Its script parser
and repair loader accepted all six vehicle IDs, ten linked recipes, seven
repair definitions and zero additional physics shapes. Corruption controls
rejected the old factory binding, an added collision box and the deletion of
the legacy item. Full validation passed 28 Lua and 31 Python host specs.

Both `common/` and `42/` matched by checksum on the isolated Mac and Deck
previews. Enabled lists were preserved. Gameplay and legacy save reload were
outside this verification pass.
