# Combined Nomad delivery — 27 October 2026

User authorization: integrate the latest interiors, bodywork and windshield bars,
test the combined build on the isolated Mac and sync all eight to the Deck when
ready. Scope remains compact/larger × Ivory/Forest × base/armored. No publishing.

## Current checkpoint

Combined candidate: `.local/motorhome-integrated-20261027/payload-v3`, paired
with the already checked `.local/motorhome-interiors-20261027/stage-v5` rooms.
Run58 is exercising their combined native workflows. Canonical promotion and
Deck deployment have not yet happened at this checkpoint.

Tour is exclusively owned by this chat following the Cortado chat's explicit
Run56 cleanup/release. Fresh Run58 payload/preferences/list/source-world receipts
are under `.local/motorhome-interiors-20261027/runtime-run58/`. Never restore a
prior trial's backup over this one. The live Blender gallery is unchanged and
clean; all authoring/export work used a separate background process.

## Source and integration

`stage-integrated.py` verifies the Run45/48 bodywork candidate and Run55 room
stage, then combines the original 32 fixed/leaf meshes with additive guards
derived from the pinned review-v3 gallery. `export-windshield-guards.py` evaluates
the existing small edge bevels without changing/saving that gallery. The four
base variants receive no guard geometry. Existing door pivots, clips, native
part IDs, physics, material atlases and room ownership contracts are preserved.

Each guard adds 5,176 evaluated triangles (952 before bevel evaluation), including
three intermediate horizontal bars. Guard faces use the existing graphite-steel
and zinc atlas tiles. Their secondary contact UV is explicitly `(-1,-1)`, so
they cannot sample unrelated baked shadows; no texture memory is added. Guards
belong to the fixed body and remain when glass or a cab leaf is removed. They
add no new protection, collision, crafting or removable-guard mechanic.

`append_guard_fbx.py` appends only new control points/corners to static fixed
meshes. Original ordered positions, winding, corner normals and both UV channels
are checked independently against immutable `7f1816e`, allowing only the prior
bounded DoorFit changes; all 24 rigged leaf files remain byte-identical to their
Run45 certificate. Guard corner signatures are separately pinned in
`tools/motorhome/windshield-guard-reference.json`. The old contact reference is
unchanged. Whole-source counts and per-part native costs are distinct fields.

All 34 actual bundled imports pass, including wheels; the largest fixed armored
mesh imports 61,848 vertices, below the 65,000 per-mesh guard. All 16 native glass
meshes/1,024 unique corners retain the actual B42 handedness contract, including
the omitted-handedness negative control. All 168 guard owners additionally pass
1,008 extrema-point comparisons through the same actual B42 importer flags,
including a separate omitted-handedness rejection. The native script parser and seven
corrupt controls pass. Five actual OpenGL shader programs and four corrupt
controls pass. A first sandboxed framebuffer attempt could not create an OpenGL
pixel format; the separate permitted macOS-context run passed. These are offline
checks, separate from the combined runtime evidence.

## Promotion workflow

`install-integrated.py` requires the exact combined warm/cold room receipt,
fresh successful cleanup, native import hashes, parser check and independent
source-conservation checks before writing this repository. It copies only the
two checked candidates, updates the assembly-aware installed manifest and adds
the two original 25-room pools/54 map files to the complete map inventory.
`build-maps.py --check` independently reproduces installed maps and registration,
checks native footprints/roof/aisles and rejects pool remaps. Existing converted
maps, other pool coordinates and persisted allocation data remain unchanged.

Deployment uses `scripts/sync-previews.sh`, with exact common/42 checksum parity,
unchanged enabled lists and no Deck game launch. Record actual deployment and
commit evidence here after success. Cab-fracture visual acceptance, actual Sleep,
driving/night/performance, physical controller and independent MP are distinct
from successful storage/Rest/return and host checks.
