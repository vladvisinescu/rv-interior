# VW T2 — coding handoff

Prepared 28–29 October 2026. **Asset preparation is complete; game integration is next.**
This is a separate, exterior-only drivable vehicle intended for the CamperVanUI
project. It has no mapped/walkable interior and no dependency on RVInteriorRepair.
The user will start the coding chat there. No game was launched, no mod installed,
and no CamperVanUI source was changed for this delivery.

## Start here

All absolute paths below are on this Mac. Binary assets are local, ignored by Git;
tools, this handoff and compact evidence are committed in RVInteriorRepair.

- Asset directory: `/Users/visinescu/Zomboid/mods/RVInteriorRepair/.local/vw-t2-20261028/T2_Game_Assets_20261028_R2/`
- **Open/edit:** [T2_Game_Source_READY.blend](../.local/vw-t2-20261028/T2_Game_Assets_20261028_R2/T2_Game_Source_READY.blend).
- **Portable delivery:** [VW_T2_Game_Assets_20261028.zip](../.local/vw-t2-20261028/VW_T2_Game_Assets_20261028.zip).
- Checksums/inventory: [delivery.json](evidence/vw-t2-game-assets-20261028/delivery.json).
- Visual history and source provenance: [exterior handoff](vw-t2-development-handoff-20261028.md).
- Reproduction: [offline art tools](../tools/vw-t2/README.md).

The READY file contains only the prepared scene, 20 render parts and five rigs.
Textures are packed. It opens at **frame 51, closed/stowed**; frame 1 shows all
leaves and awning open because the saved active actions are Closing. Each rig has
separate Opening/Closing actions; play them independently in the eventual game.
The retained `T2_Game_Source.blend` beside READY is an audit file containing the
reference scene, not the integration entrypoint. Intermediate bake files are
excluded from the ZIP.

The immutable high-detail master is
`survival-review-v13/T2_Exterior_APPROVED_20261028.blend`, under the same
`.local/vw-t2-20261028/` root. A byte-identical copy is in the ZIP's `reference/`.
SHA-256: `8fb14c8af29d02ad91f640d76c02752d6062f877b1ba7619447af6bcd331b539`.
Do not overwrite it. Derive future edits from READY or a new working copy.

## Geometry and part ownership

The accepted design includes side-only blue plating, eight fitted window guards,
front and rear protective bars, a narrow rack with cargo grouped aft, the awning,
left-rear electrical boxes and routed conduits, medical box, water filler,
antenna, ratchets and rear work light. No plow or shovel. The original wheels
remain; the shortlisted R15 wheel and satellite dishes were never acquired or
added. Tank references informed the armor details; no tank meshes ship.

Preparation reduces **217,791 to 140,490 evaluated triangles** (35.5%), including
new thin dark inner door returns. There are 78,606 source vertices. This is a
measured asset reduction, not a frame-rate claim. The cab remains a simple
exterior model with source floor/wheel tubs and door backs, without furnished
camper space. Front quarter panels and fenders remain fixed when doors open.

| Part group | Blender names | Role |
| --- | --- | --- |
| Fixed | `T2_Body`, `T2_ExteriorEquipment`, `T2_RoofEquipment` | Body, fixed side/bumper hardware, combined roof |
| Wheels | `T2_WheelFrontLeft`, `T2_WheelFrontRight`, `T2_WheelRearLeft`, `T2_WheelRearRight` | Four centered, handed meshes |
| Moving leaves | `T2_DoorFrontLeft`, `T2_DoorFrontRight`, `T2_SlidingRight`, `T2_RearHatch` | Two cab doors, sliding door, upper rear hatch |
| Glass | `T2_GlassWindshield`, `T2_GlassFrontLeft`, `T2_GlassFrontRight`, `T2_GlassMiddleLeft`, `T2_GlassMiddleRight`, `T2_GlassRearLeft`, `T2_GlassRearRight`, `T2_GlassRearHatch` | Eight separate panes; moving panes use the matching leaf rig |
| Awning | `T2_Awning` | One skinned assembly, 62 bones, at most four normalized weights per vertex |

`models/` contains **36 FBX files**: 29 primary exports plus seven optional roof
alternatives. Opening/Closing files repeat the same mesh with different takes:
**never render both variants of a part simultaneously**. Static files have no
animation. `exports.json` records hashes, part names, authored actions and frames;
`native-corner-verification.json` records actual imported clip names and costs.

Optional `T2_RoofRack`, `T2_Generator`, `T2_Jerrycan`, `T2_LPG`, `T2_Stowage`,
`T2_Antenna`, `T2_WorkLight` partition the combined roof exactly. Use these seven
**or** `T2_RoofEquipment`. `accessories.json` lists source ownership. These allow
future equipment visibility/state binding without another Blender split.

## Motion and coordinates

The source is meters: **front −Y, left +X, up +Z**. Source axle datum is
Z=0.3335569202899933 m. Wheel centers, measured radii, part costs, pivots and
coordinate formulas are in `integration-reference.json` and `rigs.json`.
Wheelbase is approximately 2.374185 m; track 1.430426 m; wheel radii 0.337 m,
width 0.231625 m. Wheels are exported around their own centers, roll axis source X.

At 30 fps, the authored actions are:

| Blender action stems (append `Opening` / `Closing`) | Motion | Frames |
| --- | --- | --- |
| `T2DoorFrontLeft`, `T2DoorFrontRight` | 65° outward about source Z, pivots [±0.865, −1.75, 1.1] m | 1–31 each |
| `T2SlidingRight` | −0.095 m outward X, then +0.94 m aft Y | 1–31 each |
| `T2RearHatch` | Upper glazed hatch only, 80° about source X, pivot [0, 1.96, 1.74] m | 1–31 each |
| `T2Awning` | 1.70 m extension, 2.70 m width, cloth sag retained | 1–50 opening; 1–51 closing |

The lower engine cover and rear protective bars remain fixed. Window guards move
with their corresponding leaves; opening does not move fixed fenders or roof.
The awning's Blender constraints/drivers/shape keys are replaced in READY by
baked bone animation. Independent comparison sampled all 101 clip frames:
maximum cloth deviation 1.522 mm; rigid mechanism deviation below 0.001 mm.

Actual native imported names use the **FBX basename**, e.g.
`T2_DoorFrontLeft_Opening`, `T2_SlidingRight_Closing`, `T2_Awning_Opening`.
Moving glass has its own matching file/take, e.g.
`T2_GlassFrontLeft_Opening`. Bind matched glass and leaf clips together. Native
clip names differ from Blender action names. Do not guess; use the report.

The export temporarily transforms source coordinates at ten times scale. Raw
FBX XYZ = `(-10*x, 10*(z-axleZ), 10*y)`; actual bundled importer with
`MAKE_LEFT_HANDED` produces `(-10*x, 10*(z-axleZ), -10*y)`. Wheel-local export
uses axleZ=0. `scale=0.1` is a **model script starting hint**, not tested vehicle
placement. Verify actual wheel script handedness, chassis offset and physics in
the receiving project. Do not apply a second transform to already exported FBXs.

## Textures and native shader work

`textures/` has 4096² and 2048² versions of Albedo, Normal, Roughness, Metallic,
Opacity and SemanticID. Both resolutions share one UV layout. Albedo includes
alpha and **no baked illumination**, preserving natural game lighting. PBR
(physically based rendering) maps preserve the Blender material detail for
future editing; PZ does not automatically reproduce Blender's PBR graph.

Use the supplied Albedo as the starting vehicle skin. Choose 4k for detail or
2k for lower memory after actual native visual/performance comparison. One 4k
RGBA map occupies about 64 MiB uncompressed before mipmaps; optional PBR maps
do not all need to be loaded by the game. No native shader bindings are provided.

`SemanticID` is an **arbitrary documented authoring palette, not a vanilla PZ
vehicle `_Mask`**. `atlas.json.palette` distinguishes paint, armor, metal,
rubber, fabric, glass, wheels, left/right lamps, equipment and inner returns.
Convert these regions to the installed build's actual lamp/tint/window/rust/
damage mask conventions in the code project. `uv-ownership.json.gz` also records
every prepared triangle's standard UVs, source owner and original UV-region ID,
so exact equipment/window/paint selectors can be rasterized without Blender.
Treat SemanticID as nearest-sampled data; antialiasing/color conversion can alter
palette values. Alpha weathering, glass transparency, double-sided cloth and
native lighting remain visual acceptance tasks.

FBX V is intentionally **preflipped**. The actual B42 static/skinned loader uses
`1-v`, restoring the standard Blender/PNG UV. The ZIP's PNGs, READY and UV
ownership remain standard UV; do not flip their images again. Source corner
normals are written directly into FBX after export to avoid Blender custom-normal
quantization discarding the native normal layer. Keep that repair if re-exporting.

## Verification completed and limits

- Independent saved-source comparison: master hash unchanged; original surface
  coverage retained through cuts; closed door recovery below 0.000001 m;
  deliberately displaced 20 mm awning geometry correctly rejected.
- Actual isolated game's bundled B42 Assimp importer: all 36 files contain one
  complete mesh, finite unit normals and UV0; maximum native vertex count
  **50,928**, below 65,000. Animated weights normalized/max-four; non-empty motion,
  durations and closed bind recovery checked. **2,304 sampled source corners**
  match imported XYZ, normals and engine-converted UV; wrong-UV control rejected.
- Repository host validation: upstream hashes verified, 52 Lua files and 16
  translation tables parsed, 27 Lua and 28 Python host specs passed. New asset
  tools syntax checked separately. No shipping `common/` or `42/` changes.

These are file/source checks. Native rendered appearance, vehicle scripts,
driving, character-door alignment, lights/damage, collision, save/reload,
controller use, performance and multiplayer remain untested. No game process
was launched and no mod enabled or deployed for this package.

## Receiving coding chat

Work in the CamperVanUI project, following its current instructions and APIs.
Read its actual current vehicle/profile hooks; compatibility was never verified
and this handoff does not resume earlier parked work automatically. The user is
asking that new chat to implement the code part; that chat should establish its
own current authorized testing scope.

Start with one standalone drivable T2 definition: model/texture registration,
body/wheel placement, seats/entry areas, keys, engine/physics/cargo, lights and
separate glass/door state. Generate proper native masks, then bind matching
Opening/Closing clips and visibility. Preserve glass damage independently of
window bars. Bind optional equipment only if implementing its behavior.

For an extending awning, verify the actual vehicle-animation API and existing
CamperVanUI pattern; synchronize persistent state and animation endpoints,
require safe parked deployment, and validate authoritative mutations including
vehicle identity, proximity/occupancy, locks and movement as appropriate. Avoid
making decorative generator/LPG/water fittings silently functional. No physical
interior map or RVInteriorRepair dependency is needed. Native tests belong in a
separate approved sandbox; this delivery has no installed runtime payload.

Suggested first message for that chat:

> Read `/Users/visinescu/Zomboid/mods/RVInteriorRepair/docs/vw-t2-coding-handoff-20261028.md`
> and use its READY Blender/FBX package to implement the exterior-only drivable
> survival VW T2 in this CamperVanUI project. Preserve the accepted exterior,
> separate moving glass/doors and animated awning. Inspect this project's actual
> APIs and instructions before integration. Keep the accepted high-detail master
> unchanged; report native integration and game acceptance separately.

## Attribution and distribution

TheoClarke's Volkswagen T2 Campervan is CC BY 4.0; retain creator, original
[model link](https://sketchfab.com/3d-models/volkswagen-t2-campervan-96ec638bcdbd44a08be3197d9dece5d5),
[license](https://creativecommons.org/licenses/by/4.0/) and adaptation notice.
Poly Haven props/materials are CC0; `provenance/polyhaven-assets.json` in the
ZIP preserves acquisition URLs and exact hashes. The supplied electrical-box
archive has no creator/license text inside: keep it private until provenance is
resolved before publication. No new license is applied to third-party material,
and no publishing is authorized. `ATTRIBUTION.md` travels with the ZIP.

## Visual evidence

Actual Blender Cycles renders of the prepared asset, not in-game captures:

![Prepared exterior, closed](evidence/vw-t2-game-assets-20261028/prepared-closed.png)
![Prepared leaves and awning, open](evidence/vw-t2-game-assets-20261028/prepared-open.png)
