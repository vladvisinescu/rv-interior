# Cortado roof crown export repair — 2026-10-26

> Follow-up: [native normal import repair](cortado-native-normals-20261026.md)
> identifies the systemic flat shading cause and records the resumed Mac checks.

The user's plum Nightcap photo shows a bright roof with little definition at
its front curve. Offline inspection separates a real geometry reduction defect
from the shader/lighting investigation. This repair preserves the approved
roof design, equipment and all three color palettes.

## Measured geometry defect

A separate background Blender 5.1.2 process opened the pinned v003 Nightcap
master without saving it or controlling the live Blender scene. The authored
roof spans source Z 2.025–2.220 m. The exporter's general eight-degree limited
dissolve removes the shallow upper ring: the reduced roof reaches only 2.205 m
and its single flat top grows from about 8.204 to 9.737 square metres. The
remaining shoulder still exists; this finding alone does not explain every
lighting artifact in the photograph.

The crowned roof now uses a 0.5-degree dissolve tolerance. The existing
one-segment bevel reduction and smooth normals stay as before. This restores
the highest ring and the shoulder transitions without changing the source
master or redesigning the silhouette. Other objects retain their existing
reduction settings. An export assertion checks that the crown height survives.

All three body meshes were rebuilt from their separately pinned masters. Only
`Crowned roof and rounded shoulders` has changed object geometry. It grows
from 112 to 314 polygons, adding 388 triangles and 194 split vertices per body:

| Edition | Body triangles | Split vertices |
| --- | ---: | ---: |
| Nightcap | 72,275 | 40,174 |
| Sunbrew | 72,283 | 40,190 |
| Critical Brew | 73,819 | 43,262 |

Rebuilt color, optical, lamp and material atlas hashes match the installed
versions exactly. Only the three body FBXs were installed. Road-wheel FBXs,
shared UV slots, palettes, cab/privacy opacity, roof equipment, vehicle scripts,
mechanics, cargo, room allocation and furniture are unchanged by this repair.
The original baseline remains recoverable from commit d865e47; body snapshots
and measurement logs are under ignored `.local/cortado-shading-v4/`.

## Validation and limits

`tests/cortado_roof_spec.py` independently decodes the shipped binary FBXs,
selects the roof material at the body-roof height, checks the full 2.220 m
crown, distinct shoulder height levels, finite unit normals and upward versus
curved shoulder normals. This checks the installed geometry rather than
repeating the export implementation. All three previous meshes reach only
2.205 m and fail the new crown-height criterion.

Native appearance remains pending. A separately running Run32 shader comparison
was already active during this investigation and was left untouched. Restored
geometry is host evidence, not native acceptance of the roof appearance.
Lighting across day/night, vehicle headings and lamp state still requires an
isolated in-game review with the final mesh and shaders loaded together.

Full host validation passes: immutable upstream hashes, 50 payload Lua files,
15 translation tables, 20 Lua and 14 Python specifications. The roof-only
staged snapshot was validated independently of concurrently edited shaders.
Its `scripts/sync-previews.sh --all` run verified common/ and 42/ checksums in
both standard preview destinations. Mac default remains disabled; Deck default
was already enabled. No mod list or running Tour payload was changed, and no
game was launched. Shader changes being developed concurrently are excluded
from this geometry-only deployment.
