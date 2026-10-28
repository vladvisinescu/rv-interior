# VW T2 — separate vehicle project, Blender review

Date: 28 October 2026. This is an **offline exterior proposal**, staged alongside
the earlier research. It is not an RVInteriorRepair vehicle or runtime dependency.
The user wants a drivable T2 intended for Camper Van UI, **no mapped interior**,
creative liberties with the survival look, and Blender review before any game work.
Offline FBX/atlas/animation preparation is now complete. No T2 runtime payload,
mod-list change, deployment or game test exists. See the
[current coding handoff](vw-t2-coding-handoff-20261028.md) for the READY source,
portable package, verification and receiving-project tasks.

## Current editable review

Local workspace: `.local/vw-t2-20261028/`.

- Untouched acquisition: `source/`, with `source-manifest.json` beside it.
- Preserved imported baseline: `source-review-v1/T2_Source_Review.blend`.
- Current editable exterior: `survival-review-v13/T2_Survival_Review.blend`.
- Accepted visual snapshot: `survival-review-v13/T2_Exterior_APPROVED_20261028.blend` (preserve; derive future working copies).
- Actual Cycles renders: `survival-review-v13/{camp-stowed,camp-extended}.png`.
- Source/cost verification: `survival-review-v13/source-checks.json`.
- Roof/awning inventory: `survival-review-v6/roof-awning-manifest.json`; inherited side/guard inventory remains in v5.
- Acquired CC0 props/maps: `assets-v1/`, with exact URLs and file hashes in its
  `manifest.json`. Inputs and packed Blender copies remain local, not shipped.

These are fresh revisions; v1–v12 remain historical. The previous clean Nomad
gallery was preserved before opening the T2 review. Check the actual active file
and unsaved state before further live Blender changes. Do not overwrite user edits
with a builder rerun. The original supplied ZIP remains unchanged in Downloads.

The earlier generated two-view image is concept art, not mesh evidence. Actual
review renders below come from the user's supplied FBX and added editable parts.

![Actual Blender Cycles accepted exterior, v13](evidence/vw-t2-blender-20261028/v13/camp-stowed.png)
![Actual Blender Cycles accepted exterior, awning extended, v13](evidence/vw-t2-blender-20261028/v13/camp-extended.png)

### Accepted exterior v13 — shovel removed

The user said: “Just remove the shovel…. Otherwise it’s just perfect 🤩”.
V13 removes all **17 shovel objects**, including its blade, shaft, grip, pads,
stand-offs, clamps, latches and screws. The existing blue side plating is exposed;
no replacement detail is added. All other 463 prior mesh records remain exact,
including the studio floor, source T2, water cap, cargo ratchets and awning rig.

The visual design is accepted with this correction. A byte-identical local
approval snapshot is preserved separately from the editable review; its SHA-256
is `8fb14c8af29d02ad91f640d76c02752d6062f877b1ba7619447af6bcd331b539`.
See [removal and approval record](evidence/vw-t2-blender-20261028/v13/removal-and-approval.json)
and [validation](evidence/vw-t2-blender-20261028/v13/validation.json). This records
visual approval only, not native integration or driving acceptance.

Current authoring cost is **217,791 triangles / 126,774 vertices across 462 vehicle
mesh objects**, excluding the studio, with 37 used packed images. Original T2
baseline and source-map checks pass. The saved file is at frame 1; live Blender
is left at frame 50 with the awning extended. The complete pre-removal live
checkpoint is `no-shovel-v13-input.blend`. Earlier revisions remain available.

The accepted design is preserved unchanged in that master. A separate derived
asset source now has optimized geometry, shared texture atlases, separated
wheels/glass/leaves and baked door/awning rigs. See the
[coding handoff](vw-t2-coding-handoff-20261028.md). The live file is now the
prepared `T2_Game_Source_READY.blend`, frame 51 closed. The v13 frame references
above describe the historical accepted authoring snapshot. Game integration,
launch/testing and CamperVanUI changes were not performed in this session.

### Camp-side finish v12 — shovel superseded by v13

A further user-authorized Blender pass adds a few practical details to the right
(camping/awning) flank, **negative X**, opposite the electrical boxes and medkit:

- An original compact shovel with cupped steel blade, worn cutting lip, timber
  shaft, rubber D grip and two lined retaining clamps. Two padded mounts and
  steel stand-offs seat on the actual rear-quarter plating at y=1.79 m, behind
  the rear wheel arch. This is decorative equipment, not an inventory tool.
- A closed blue water-fill fitting at y=0.85 m, z=1.075 m, with flange, seal,
  hinge, key slot and screws. It sits below the rear side window. No water tank,
  fluid system, new hole or native equipment part is implemented.
- Three detailed ratchets sit on two existing case clasp plates and one jerrycan
  belt. They add side cheeks, strap drums, folded levers and short loose webbing
  tails; the original cargo and restraints retain their shapes and placements.
- A small webbing pull loop, rail clip and two rubber end caps are parented to
  the existing moving outer awning rail. They follow its animation without new
  drivers or changes to the cloth/arms/control.

[Saved camp-side checks](evidence/vw-t2-blender-20261028/v12/camp-checks.json)
preserve all 432 prior mesh records exactly (including the studio floor), verify
body contacts and ratchet backing overlap, reject degenerate new faces, and check
clearance from window guards and the full 135-frame awning motion. The pull loop
travels 1.655 m laterally and 0.11 m down with the rail. Original T2 geometry,
UVs, corner normals, transforms and packed-image checks pass.

V12 evaluated vehicle authoring cost was **219,095 triangles / 127,460 vertices
across 479 mesh objects**, excluding the studio: this pass adds 3,748 triangles
and no texture images. Thirty-seven used images remain packed. This is an art
cost, not native importer/performance acceptance. See the [detail render](evidence/vw-t2-blender-20261028/v12/camp-detail.png)
and [v12 validation](evidence/vw-t2-blender-20261028/v12/validation.json).

The complete live input is preserved at `camp-v12-input.blend`. The saved new
file starts at frame 1; the live Blender review is left at **frame 50, extended**.
Frame 1 stows it. Earlier v11 front/rear protection, armor finish, electrical
returns and work lamp remain unchanged. No game export, launch or deployment.

### Exterior finish v11 retained

The user authorized another exterior refinement pass with creative survival
liberties. V11 retains the established layout and adds:

- Eighty-four steel backing washers seated on the evaluated armor surface,
  including its existing 8 mm thickness; exposed cut-steel material on the six
  plate rims only. Broad blue faces and handle/arch apertures remain unchanged.
- Fourteen small coarse-rust bleeds around selected fixings. These are conforming
  weathering decals with faded boundaries, using the already acquired CC0 rust
  color/roughness/scalar-height maps. They avoid handles, panel ends and openings.
- Two faded oxide-red bow shackles with cross pins and steel mounting lugs.
  The lugs overlap the existing front bumper mounts. Decorative recovery art
  does not establish a tow action or structural capacity.
- A compact rear rack work lamp with eight unlit optics, visor and two protective
  bars. A clipped cable follows the rear rail, reaches a small supported saddle,
  and enters a sealed gland on the source's verified solid-roof region. It adds
  no native lamp, power consumption or electrical behavior.

[Saved finish checks](evidence/vw-t2-blender-20261028/v11/exterior-checks.json)
preserve all 401 prior mesh records exactly (including the studio floor), check
new hardware contacts/non-degenerate faces, and verify window clearance plus
all 135 awning frames. The original T2 comparison and packed-image checks pass.
V11 evaluated vehicle authoring cost was **215,347 triangles / 125,490 vertices
across 431 mesh objects**, excluding the studio, with 37 used packed images.
The three extra images are the acquired coarse-rust inputs. Native budgets and
performance remain untested. See the [finish detail render](evidence/vw-t2-blender-20261028/v11/finish-detail.png)
and [v11 validation](evidence/vw-t2-blender-20261028/v11/validation.json).

Live input was preserved as `exterior-v11-input.blend`; the new review is a fresh
file and is open at frame 1. Tools refuse an existing output directory. During
a background-only pilot, Blender 5.1.2 crashed while querying an evaluated object
after material edits. The successful builder copies evaluated plate geometry
into world-space BVHs before mutations, so later contact rays use stable snapshots.
No live input, original archive or runtime payload was changed by the failed pilot.

### Conduit revision v10 retained

The [earlier v10 validation](evidence/vw-t2-blender-20261028/v10/validation.json)
records **six conduit returns into the side plating**, with joint sleeves and
rubber entry seals. Four lower source stems are shortened only at their bottom
12-vertex rings so their bends enter above the sill. The upper outside conduit
also shifts slightly along the body to avoid the armour seam. All new curves
reuse the original pipe texture atlas. These are visual entries, not functional
wiring, drilled native holes or a powered electrical system.

The saved-model comparison preserves 379 other prior meshes exactly (including
the studio floor), all prior topology/UVs/transforms, and all untouched normals.
Shortened cylinders have only floating-point normal recalculation (maximum
vector difference 0.000009). All six returns overlap their original joints by
2 mm and extend 12 mm behind the actual steel surface; seals follow the wall
normals. The original T2 body/wheels remain exact. V10 evaluated art cost was
**200,039 triangles / 117,652 vertices across 400 vehicle mesh objects**, excluding
the studio; 34 used images remain packed. This is an authoring source, not a
native runtime budget. V9 retains the exact original 16 electrical meshes for
comparison; v10 intentionally adapts the four lower terminal rings.

**Electrical placement retained:** use the two models shown in the user's screenshot
from `electrical-boxes.zip`, on the left side toward the back, before the medkit.
The small square junction box with two bent conduits sits ahead of the tall cabinet
with three lower conduits, both ahead of the existing medical box. The source
assemblies retain their proportions and original 2K PBR textures, uniformly scaled
0.72 for this review. Their backs stand off the actual steel side surface, with
small box mounts and conduit clips. Pipes stay above the lower body edge and ahead
of the rear wheel arch. T2 forward is −Y and its left flank is +X in this source.

**Rack support direction retained:** bring the rack supports symmetrically toward the
longitudinal centreline. All six roof contacts and upper support ends now use
**x=±0.50 m**, moved inward from ±0.66 m. The three longitudinal support stations
are retained; three new transverse bearers connect them to the existing rack
rails. Foot pads still follow actual roof position/normal. The 1.278 m rack width,
rear cargo layout, awning and body/protection design remain unchanged. Source,
placement, symmetry, support connection and 135-frame guard/awning-clearance
checks pass. The complete live input was checkpointed before any change.

### Electrical source selection and provenance

User archive: `/Users/visinescu/Downloads/electrical-boxes.zip`, SHA-256
`6ec008590b815a7b7289e9b11ccd85e84eea80399d53e5be42636429565e20f6`.
It contains a nested original bundle, `source/electrical boxes.zip`, with an FBX
and Base Color, Metallic, OpenGL Normal, Mixed AO and Roughness maps. The original
nested maps are used; four 2048-square PBR inputs are wired and packed. The source
ZIP stays unchanged; extracted files and inspection copies remain under ignored
`.local/vw-t2-20261028/electrical-boxes-source/`.

There are 34 source mesh objects. The selected screenshot assemblies are:

- Square junction: `modular-box-06`, `modular-tube-a01`, `modular-tube-a02`,
  `modular-tube-b04`, `modular-tube-b05`, `modular-tube-b06`.
- Tall cabinet: `modular-box-group-04.000` through `.006`, plus
  `modular-tube-b01`, `modular-tube-b02`, `modular-tube-b03`.

All other source models stay out of the T2. The selected meshes total 1,008
source triangles before new mounting/clamp geometry. Exact file hashes,
[source inventory](evidence/vw-t2-blender-20261028/v9/electrical-source-audit.json),
[screenshot selection](evidence/vw-t2-blender-20261028/v9/user-selection.png) and
[fit checks](evidence/vw-t2-blender-20261028/v9/electrical-checks.json) are retained.
The importer reproduces the original inspected inventory and map sizes exactly.
No creator/license text was included; this records private user-supplied art,
not a new licensing claim or publication authorization.

**Earlier all-window direction (retained):** bars over **all windows, including the windshield**,
and stronger front bumper bars. Eight source-shaped guards now cover four living
side panes, two cab-side panes, the curved bay windshield and rear glass. All
retain the established coarse horizontal-bar style; source-boundary checks and
eight deliberate shifted-frame controls pass. The front guard's seven primary
tubes increase from 46 to **68 mm diameter**, with 65 mm mount sections, two lower
diagonal braces, two chassis ties and two small triangular mounting gussets.
These are visual structural details, not native protection/strength certification.
Side-only steel plating remains unchanged; no front/rear armour plate is added.

A v7 clearance pilot flagged an awning support at a new cab guard. Downward rays
at the prior x=±0.73 could contact sloped glazing rather than solid roof. V8 moves
six rack-pad/foot anchors and three awning housing mounts to x=±0.66 / −0.66,
requires every contact face to belong to the actual solid-roof source region,
and aligns pads to its surface normal. Rack rails, cargo arrangement and awning
kinematics remain exact. All guards and supports now pass disjoint-bound checks
through 135 awning frames. V7 is historical, not delivery. Source/cargo/awning
checks pass on saved v8; no game testing or deployment occurred.

**Current roof/awning direction:** narrow the rack and group all roof items at
the back; the user identifies **Dash Roamer** as the working awning reference.
Review v6 narrows the rail width from 1.578 m to **1.278 m** (about 19%), retains
member thickness and body-contacting pads, and angles the feet inward to the
new rails. Generator, jerrycan, LPG, case, compact antenna, their trays and
restraints are all inside the narrower width and entirely in the roof's rear
half. The front portion stays clear. A full live checkpoint preserves the user's
unsaved input; unrelated body/protection/medical-box work remains exact.

The original retractable awning is now an **editable Blender mechanism**: fixed
cassette, moving outer rail, woven canopy with slight sag/hem, and two paired
folding support arms. Select `AWNING | CONTROL | Extension 0 to 1` to adjust it,
or scrub **frame 1 = stowed, frame 50 = extended, frame 135 = stowed again**.
The scene is now left open at frame 1 to show the new front protection; frame 50 still shows the extended awning.
Canvas reach is 1.70 m and span 2.70 m. All 135 frames pass pivot connection,
constant arm-length and canopy-to-rail checks, including an injected joint-error
control. This is not a game export: constraints, drivers and shape-key cloth
need a deliberate native animation adaptation/bake later.

**Earlier protection direction (retained):** remove the plow; cover the full area below the side
windows with steel; plating on sides only; retain the liked window-bar style but
match the panes' shape/position; add matching steel bar guards at the front as
well as the rear. Review v5 follows all four panes' actual rounded outlines and
inward lean, uses three horizontal bars per pane, preserves wheel arches and
handle apertures, and separates plates at door/body joins. The front/rear bars
are open guards; no solid front/rear armour is added. T2's engine is at the rear;
the front bars provide the requested matching front treatment. Source geometry remains unchanged; the roof arrangement is superseded by v6 above.

The unchanged runtime payload passed full repository validation at v4: upstream
hashes, 52 Lua files, 16 translation tables, 27 Lua and 28 Python host specs. This
v5 art-only update passes focused saved-model/source/protection checks and Python
syntax/whitespace checks. No payload sync or game testing followed either pass.

## Acquired source and actual inspection

[Volkswagen T2 Campervan by TheoClarke](https://sketchfab.com/3d-models/volkswagen-t2-campervan-96ec638bcdbd44a08be3197d9dece5d5),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Retain creator/source/license and identify modifications when distributing an adaptation.

User-provided archive: `/Users/visinescu/Downloads/volkswagen-t2-campervan.zip`.
SHA-256: `6384afc6f1a0a34da4bcb319efc940499317e10b183432212150bbbf7b8577b8`.
Five files: `source/VWvan.fbx` plus four PNG textures for diffuse, normal,
metallic and roughness. Each texture is **4096×4096**. No license text or rig is
included in that ZIP; the creator listing identifies the license.

The FBX imports as **one mesh, 34,839 vertices, 68,922 triangles, 34,692 polygons**,
with custom normals, `map1` and `lightmap` UV sets, and 26 topological islands.
The four wheels are disconnected islands; the main shell contains most bodywork,
doors and window surfaces. Independent animated doors are not supplied by this
import. Do not infer usable native door/glass removal or transparency from the
appearance. An existing second UV set is not proof of a valid contact-bake chart.

Imported world bounds, including mirrors, are about **1.97×4.28×1.93 m**.
Front faces negative Y; Z is up. This is a Blender coordinate observation, not
a native PZ axis/scale contract. Current review retains source wheels, source
geometry, UVs, corner normals, transforms and original texture content.

## Survival proposal and research carried forward

The visual goal is a compact, improvised survival camper with readable original
T2 curves and its blue/ivory identity. The following fittings are proposals for
feedback, not final accepted placement or protection/utility mechanics.

| Topic | Current Blender proposal and provenance |
| --- | --- |
| Armour | Full shaped blue steel below the side windows, in six sections with fasteners and seams. Derived from the source side surfaces, preserving curvature/arches and handle openings. Sides only; no front/rear plates. Door animation is still unimplemented. |
| Window bars | Eight guards cover all source panes, including cab sides, curved windshield and rear glass. Rounded outlines and three horizontal bars follow each actual pane. Clear of the awning through its full timeline; native moving doors/glass, driver visibility and protection remain pending. |
| Front/rear guards | Plow remains removed. Front guard has 68 mm main tubes, 65 mm mounting members, lower diagonal braces, chassis ties and triangular mounting gussets. Rear open guard retained. Native collision/strength and service opening remain unverified. |
| Roof rack | 1.278 m rail width and rear cargo retained. Six supports moved symmetrically to ±0.50 m with solid-roof pads; three transverse bearers connect their upper ends. Awning housing anchors remain separate. |
| Medical box and electrical details | Medical box retained. The two exact user-supplied electrical assemblies are fitted on its left side ahead of it, with original textures, stand-offs and conduit clips. These remain visual props. |
| Power/camping props | Actual CC0 [generator](https://polyhaven.com/a/portable_generator), [green jerrycan](https://polyhaven.com/a/metal_jerrycan_green) and [small LPG tank](https://polyhaven.com/a/small_lpg_tank), with 2K source textures. Roof props have separate trays/restraints. Decorative only in this review. |
| Cooler/stowage | An original rounded olive case with lid, clasps, reinforcement and straps. It is not the shortlisted Sketchfab cooler mesh. |
| Compact antenna | Original editable square-base/tubular proposal informed by the selected compact antenna. The EmrysRyan archive has not been acquired or extracted. |
| Awning | Original cassette, cloth/hem, moving rail and folding arms with one Extension control. Animated in Blender, frames 1–135. The selected woven material remains a visual textile; game animation and shelter/rain effects are not implemented. |
| Wheels | Original T2 wheels retained. PaperDiCE R15 remains the preferred alternative; actual archive, fit, handedness and cost need inspection before replacement. |
| Satellite dish | Still unselected; no dish added to the actual mesh review. Keep Parabol and Old Scifi alternatives available. |

Selected [Blue Metal Plate](https://polyhaven.com/a/blue_metal_plate),
[Rust Coarse 01](https://polyhaven.com/a/rust_coarse_01),
[Denim Fabric 06](https://polyhaven.com/a/denim_fabric_06) and
[Rubber Tiles](https://polyhaven.com/a/rubber_tiles) are acquired CC0 materials.
Use painted steel on the side plates, fabric on the rolled awning and rubber
on contact pads. Coarse rust now supplies the sparse v11 fixing stains; its earlier cutting
strip was removed with the plow. These Blender materials use original
color/roughness plus real scalar displacement as subtle bump; tangent-space RGB
normal maps are not treated as height. Projection and wear remain subject to review.

The [complete camping/armour shortlist](free-model-shortlist-20261027.md),
[hardware/material/dish research](survival-hardware-materials-20261027.md) and
[window/plow study](window-protection-plow-references-20261027.md) remain the
reference library. The stove, folded chair, lantern, alternative cooler, toolbox,
searchlight, radio details, leather/wood and Centurion/Osório accessories are
retained candidates, not silently fitted substitutes. Do not pile every candidate
onto the T2 or import fine detail that only reads in a close-up.

## Transfer the mod's verified lessons

Start with [Cortado's development handoff](cortado-development-handoff.md), the
[motorhome transfer findings](motorhome-cortado-transfer-20261026.md) and current
[motorhome handoff](motorhome-handoff.md). COD-97/123 and latest COD-123 comments
were consulted; their existing designs and native acceptance do not certify this T2.

1. Preserve the detailed editable source, exact corners/normals/UVs and semantic
   part ownership. Simplify a derived runtime copy after measuring each component.
   A global decimate pass can damage the rounded roof, arch lips and window trim.
2. Count evaluated triangles, complete repeated wheel/prop cost, imported split
   vertices and decoded texture memory separately. Respect the existing 65,000
   imported-vertex guard per mesh. A 34,839-vertex authoring mesh is not native
   importer evidence. Four unmodified R15 sources alone would add 55,520 triangles
   before subtracting old wheels; source wheels must be removed on a derived copy.
3. Verify FBX normals and axis/handedness through the actual bundled importer
   later. Cortado's normal repair and Nomad's supported encoding differ; blindly
   copying either family transform would be unsafe.
4. Blender's PBR material graph does not become PZ's shader. Preserve source maps,
   then plan runtime atlases/material roles, lamp/damage/glass masks and rust
   ownership deliberately. One 4K RGBA8 image is 64 MiB decoded before mipmaps;
   these four source maps alone are 256 MiB, not a proposed native texture budget.
5. Keep steel, paint, cloth/rubber, optics and lamps distinct. Preserve native
   light/mask/tint/fade state. Avoid unsupported reflection samplers on Mac's
   OpenGL21/reflections-off path and avoid baking view-dependent highlights as
   a substitute for valid normal/illumination handling.
6. Fit actual curved surfaces and supports; check door/steering/suspension sweeps,
   ground clearance and body contact. Recorded source-contact rays are discrete
   art checks, not structural or collision certification. Judge coarse bars and
   weave at normal zoom/1280×800 later to catch shimmer.
7. Keep static cab/enclosure needs separate from walkable interiors. This vehicle
   gets no room/map/teleport system; any visible cab backing needed by later open
   doors is exterior-model work. Preserve native seats/keys/parts and authoritative
   access rather than inventing parallel persistent door state.

## Future drivable vehicle and Camper Van UI contract

### Awning implementation reference

The user-confirmed reference is [Dash Roamer B42](https://steamcommunity.com/sharedfiles/filedetails/?id=3775809123).
Its creator describes an animated vehicle part, horizontal deployment, parked
use, durable deployment state and server-authoritative multiplayer synchronization.
This is creator documentation; its archive was not acquired and no game behavior
was tested in this chat. No dependency on Arcadia, Dash Roamer or its artwork is
introduced. The T2 mechanism is newly authored from simple articulated members.

Read-only inspection of installed KI5 Campers! `42.13` scripts independently
finds `DAMNTrailerAwning` with native `door` state, Open/Close/Opened/Closed
bindings to an `awning_opening` animation, and radial use of `playPartAnim` and
door open state. Exact source file hashes and observation limits are in the
[awning reference record](evidence/vw-t2-blender-20261028/v6/awning-reference-study.json).
These native contracts are learning references; their Lua, meshes and clips were
not copied. A later T2 implementation should author/bake its own compatible
animation, validate mounted/parked/access state at the server boundary, preserve
state across reload and reconnect, and verify interrupted animation and movement
handling. Physical collision, actual shade/shelter, rain protection and integration
with Camper Van UI facilities are separate unimplemented decisions.

### Separate base vehicle and optional profile

**Plan only; not implemented.** Package a separate base vehicle mod and a separate
optional Camper Van UI compatibility addon. The base T2 should drive without
RVInteriorRepair or Camper Van UI. Do not patch this repair's interior pools.

Driving work will need four separate native wheel bindings, script scale/axes,
model and collision extents, loaded mass/center of mass, suspension, steering,
engine/gearing/braking values, native doors/windows/lights, passenger positions,
mechanics access and a deliberate spawn policy. Use T2 measurements and actual
service layout, not inherited Step-Van offsets. Modest blade/roof masses still
need native checks when the user authorizes game work.

The local owning source currently exposes `CamperVanUIAPI.registerProfile` in
`/Users/visinescu/Zomboid/mods/CamperVanUI/common/media/lua/shared/CamperVanUI_API.lua`;
see that project's `docs/API.md`. Recheck its current contract before implementation.

- Registration runs at `OnGameBoot`, identically on clients/server, with a unique
  namespaced registration ID and exact full vehicle script name.
- The vehicle/addon must already supply a real cargo container, access area and
  native door, and at least one rear/camper passenger with inside/outside positions.
  Driver index zero stays untouched. A fixed camper seat is not an interior map.
- Current API requires all eight existing equipment mounts: bed, microwave,
  generator, two camper batteries, water, solar and rain. Mount availability is
  different from installed equipment; users do not receive free appliances.
- Mounts require `CamperVanUIParts.create/init`; generator also needs `update`.
  The microwave needs its real food container. Empty named script parts alone fail
  live profile validation. Supply static addon parts before registration rather
  than relying on the built-in profile patcher to create missing mounts afterward.
- Present provisional reservations total **115 cargo units** if every applicable
  van module is installed; water reserves zero space but retains item/fluid mass.
  T2 cargo capacity is not selected. Support does not mean all equipment fits at
  once, and changing Camper Van UI balance belongs to its owning project.
- Roof generators/boxes/awnings and future dishes are visual objects here. Any
  correspondence with installed equipment must be explicitly state-bound later;
  decorative fuel cans, blades and communication hardware add no automatic behavior.

API checks, cargo/weight accounting, door locks/access, rear occupancy, installation
and removal, native sleep, save/reload, movement restrictions and independent MP
all need their own eventual acceptance. This Blender delivery performs none of them.

## Reproduce and verify offline

See [tool instructions](../tools/vw-t2/README.md). Import into a fresh source review,
build into a fresh proposal directory, then run the independent comparison. The
checker loads the baseline into a temporary evaluated collection, compares original
positions/topology/two UV layers/corner normals/transforms exactly, checks packed
images, rejects a deliberate 1 mm body edit, and reports evaluated authoring cost.
It never saves either source or proposal. The source acquisition manifest retains
all original file hashes; CC0 acquisition checks published MD5 and stores SHA-256.

**Next:** preserve the accepted v13 exterior. A separate offline runtime-preparation
copy is proposed; await the user’s direction. Awning frames 1/50/135 remain available.
Selected R15/dish research stays optional; no extra decoration is required by the
accepted visual design.
Game export/testing remains deferred until the user asks.
