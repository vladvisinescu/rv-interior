# Approved Cortado review export — three editions

On 2026-10-26 the user approved the audit corrections and requested exports for
all three Cortado variants. These staged exports cover Nightcap, Sunbrew and
Critical Brew. They share the corrected geometry from the frozen approved
Blender revision, with each edition's existing palette and original paint art.
[COD-123](https://piurel.atlassian.net/browse/COD-123) remains In Progress under
[COD-97](https://piurel.atlassian.net/browse/COD-97).

The approved source is
`.local/cortado-audit-fixes-20261026/Cortado_Nightcap_APPROVED_CORRECTIONS_20261026.blend`,
SHA-256 `5eb88ee3d0e5480172595b5123e5fbe68fe4741e98a01d7c9e4f3a275c4cb460`.
The exporter requires that hash and opens it in a separate background process.
The live Blender scene, approved master and legacy variant masters are unchanged.
The legacy exporter remains pinned to its older source; use the new entry point
for this revision to avoid exporting the old geometry again.

## Files and native contracts

Verified outputs are in `.local/cortado-approved-export-20261026/`, with one
`Nightcap/`, `Sunbrew/` and `CriticalBrew/` directory. Each contains:

- `models/Cortado_<Edition>.fbx`: body with static passenger/rear doors and a
  driver aperture; `Cortado_<Edition>_DriverDoor.fbx`: separately weighted driver
  assembly with the existing native hierarchy and `CortadoDriverClosing` take.
- The unchanged shared driver/passenger road-wheel FBXs, four atlas textures
  (color, mask, lights, contact surface), hashes and a manifest.
- Optional `_FixedShell`, `_PassengerDoor` and `_RearDoor` FBXs. These partition
  the corrected assemblies for subsequent native door integration. Do not load
  the optional leaves beside the compatible body: that would duplicate them.
  Passenger/rear window removal flags and native actions remain unbound.
- `reference/` contains the complete pre-partition bake and face provenance for
  independent checks. This diagnostic whole mesh exceeds the native vertex
  ceiling; it is not an installable model.

The existing opaque smoked exterior glazing and removal of 31 decorative cab
owners are preserved. Native generator artwork uses the packed original image
and source UVs. New material names retain separate atlas zones; shared road-wheel
files and reserved UV slots remain compatible. Vehicle scripts, physics wheels,
interior maps, room allocations, damage rules and saved data are unchanged.

## Native LOD and cost

The approved HD scene exceeds the native vertex limit. The game export retains
72 evenly spaced blocks from each accessory spare's 216 tread blocks, omits
subpixel bevels on fittings smaller than 120 mm, and reduces lettering curves.
Both spare carcasses, rims, carriers and all corrected support assemblies remain.
Four zero-length smoothed corner normals at cab returns use their valid face
normal in the export. The authoring source is unchanged.

| Edition | Body imported vertices | Body triangles | Driver triangles | Body + driver + four road wheels |
| --- | ---: | ---: | ---: | ---: |
| Nightcap | 60,354 | 87,420 | 6,192 | 121,324 triangles |
| Sunbrew | 60,362 | 87,424 | 6,188 | 121,324 triangles |
| Critical Brew | 63,434 | 88,960 | 6,188 | 122,860 triangles |

Every individual installable model stays below 65,000 native imported vertices.
The body exceeds the legacy 75k triangle target. This accepted revision has a 100k
per-model ceiling; this does not relax the importer limit or establish runtime
performance. The subsequent single/multi-vehicle comparison and its limits are
recorded below. Extra optional meshes are alternatives,
not additional costs to include simultaneously in the compatible assembly.

## Reproduce and verify

For each edition, choose a fresh output directory and run:

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background \
  .local/cortado-audit-fixes-20261026/Cortado_Nightcap_APPROVED_CORRECTIONS_20261026.blend \
  --python-exit-code 1 --python tools/cortado/export-approved-review.py -- \
  .local/cortado-approved-export-20261026/Nightcap Nightcap
```

Repeat with `Sunbrew Sunbrew` and `CriticalBrew CriticalBrew`. Output directories
must not already exist. Then run:

```sh
python3 tools/cortado/check-review-export.py .local/cortado-approved-export-20261026 --negative-controls
python3 tools/cortado/check-review-native.py .local/cortado-approved-export-20261026
./scripts/validate.sh
```

Read the isolated Mac installation's AGENTS.md before the native checker. It
uses the isolated bundled Java/Jassimp library, with the existing SHA-pinned ECJ
compiler and ignored generated classes. It neither starts nor modifies the game.

All checks pass. The independent binary-FBX reader verifies all 15 derived
assemblies against their full-bake polygons, positions, normals and both UV
channels; disjoint door partitions and complete closed coverage; matching shared
geometry across editions; retained roof crown, distinct paint and generator
artwork; mirrored textures, file hashes and unchanged road wheels. Negative
controls reject a duplicate body polygon, displaced vertex and missing UV layer.

The actual bundled native importer accepts all 21 model files, including all nine
rigged door files. It checks unit normals, usable UVs, 16-bit vertex limits,
rigid weights, named hierarchy, one-second clips, pivot stability, signed 70-degree
outward sweeps and closed-pose recovery. A deliberately wrong pivot is rejected.
Full validation passes upstream verification, 50 Lua files, 15 translations,
20 Lua and 18 Python host specs.

## State at export completion

The export request is complete for all three editions. No `common/` or `42/`
payload was changed, no preview was synchronized, no game was launched and no
Deck deployment was attempted. The staged compatible set retains the driver
contract but needs fresh native appearance, interaction and performance checks.
Passenger/rear native behavior requires separate binding and validation under
COD-114; broader COD-123 variants and native acceptance remain open.


## Subsequent isolated game check

The user's requested native follow-up is recorded in
[cortado-approved-game-check-20261026.md](cortado-approved-game-check-20261026.md).
All three driver-action sets and Nightcap's normal cold reload pass. Capped
one/three-vehicle timings remain close, with an isolated hitch and desktop-state
uncertainty retained. The sandbox was normally closed and fully restored.
The subsequent canonical promotion uses the exact same eighteen compatible
payload files. Its separate pinned preservation contract, installation command
and Mac integration result are recorded in the game-check document. Remaining
passenger/rear native bindings stay separate.

## Current canonical revision

The user's subsequent Mac review identified open-cab ground visibility and then
rejected the projecting hinge covers. The final canonical revision removes
visible front hinges/covers, retains the hidden animation pivot and adds an
opaque cab enclosure in all three editions. See
[cab revision and export](cortado-concealed-cab-20261026.md) for the current
source/archive hashes, preserved prior references and Mac demo record. The
original approved archive above remains available as its historical checkpoint.
