# Motorhome exterior prototypes, 2026-10-25

Current work: [combined eight-variant room/bodywork/guard integration](../../docs/motorhome-integrated-20261027.md).
`export-windshield-guards.py` and `stage-integrated.py` conserve the immutable
body/leaf source while appending fixed armored guards. `install-integrated.py`
requires actual combined warm/cold room and native door/glass receipts, fresh
cleanup and native import/source checks. Combined Run61 warm/cold and native
mechanics pass; Run64 adds all-eight visual acceptance of a strictly five-fragment
contrast correction, with no mesh/map/script changes. The canonical combined
build is promoted; deployment status is in the dated record. The [handoff](../../docs/motorhome-handoff.md) owns
current session state; historical prototype statements below are dated scopes.

Current user review: [all eight latest editable Nomads in one Blender scene](../../docs/motorhome-gallery-20261027.md).
`stage-all-variants.py` builds the separate gallery from pinned compact/larger
DoorFit masters, with named collections, labels and an overview camera. The
saved gallery is left open for the user; coordinate before replacing it.

Latest visual revision: [steel windshield guards on the four armored variants](../../docs/motorhome-windshield-bars-20261027.md).
`add-windshield-bars.py` derives a fresh gallery from that preserved source,
keeps all eight models and adds coarse fixed-cab steel guards. This Blender-only
candidate is now open for review; native integration remains separate.

Latest prototype: [door fit/self-contact and native Run45](../../docs/motorhome-door-fit-20261027.md).
The installed closed-body payload remains the earlier Run44 checkpoint. Current
editable sources/stages and pending native gates are in the [handoff](../../docs/motorhome-handoff.md).


Current continuation: [2026-10-26 compact/larger audit and Cortado technical transfer](../../docs/motorhome-cortado-transfer-20261026.md).
It distinguishes supported motorhome normal encoding from Cortado's failed
encoding and records the first shader correction, protected source/cost audit,
tool availability and fresh native-check scope. Historical stages below are
retained; their pending/completed statements describe their dated checkpoints.

Current high-detail follow-up: [COD-123 implementation plan](../../docs/cod-123-model-refinement-plan.md).
It covers all eight finished variants, protected reference geometry, shared-wheel
export work, measurement and per-step Jira progress images. Refinement is planned;
the finished reviews and native preview below remain the accepted baseline.

The user requested both paint variants on the isolated Mac, then included armored
versions too, and instructed: “let me give you feedback in blender before putting
in game”. After reviewing the four compact variants, the user approved continuing
with “looks good go on”, then requested the larger vehicle's variants and the
side quest too. The compact exterior is now an isolated Mac prototype. The bodies,
wraparound windshields and steel rims now render in the native Mac trial; this
remains an exterior prototype, not a completed game-ready vehicle.

This side project started with the 1965 Clark Cortez, then moved toward an original,
much blockier Hymer Mobil 520-inspired body with a continuous wraparound cab
windshield. It remains distinct from the larger Brave/Travco/GMC concept with
tandem rear wheels. This compact model has two axles and four road wheels.

## Current Blender reviews

`build-preview.py` hand-builds original geometry and procedural materials in
background Blender. It does not import another author's vehicle mesh or texture.
The separate review file is generated at:

`.local/motorhome-wheel-review-20261025-v4-clearance/Nomad_Block_Camper_Review.blend`

This compact wheel/chassis/arch revision was shown in live Blender and explicitly
approved for native export on 2026-10-25. It uses ±0.84 m wheel centers, front
chassis relief, wheel-well backings and 4 cm higher arch shoulders. The v3 files
remain historical. The native export and physics offsets now match this review;
native acceptance of that revised geometry is pending. See the latest block in
the [native notes](../../docs/compact-camper-native-preview-2026-10-25.md).

The separate larger, three-axle review is generated at:

`.local/motorhome-large-review-20261025-v3/Nomad_Large_Motorhome_Review.blend`

Both reviews contain four paint/equipment combinations. Following the user's
wheel/door-overlap feedback, the entry doors were moved behind the front wheel
arches on both sizes. The larger version remains a Blender review; its native
game export has not been implemented. The v3 reviews also correct inward-facing
windshield face winding; the compact native export includes that correction.
Read-only inspection of installed B42.21 code found fixed four-wheel physics
storage. A larger game prototype can therefore use four physics wheels and a
static cosmetic extra rear pair; six working physics wheels are not supported
by this implementation. The three-axle Blender appearance remains available.

Its scenes are:

- `00 Four Variant Comparison`
- `01 Ivory Base`
- `02 Forest Base`
- `03 Ivory Armored`
- `04 Forest Armored`

Each individual scene has front, rear and top cameras. Both base versions retain
ordinary living-area windows, a mostly empty roof, a small AC unit and a vent.
The equipped versions add opaque metal window barricades, lower armor, a front
guard, solar panels, small conventional dish, compact generator, spare wheel,
secured cases and camping gear. Earlier suggestions to remove rear windows were
superseded by the user's request for barricaded windows.

The generated file was opened in the connected Blender only after confirming
that the previously open ZomBoy file had no unsaved changes; that unrelated file
was not modified or saved. The review model and its generated renders stay in
ignored `.local/`; the builder provides reproducible development source.

## Rebuild

From the repository root:

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup \
  --python-exit-code 1 --python tools/motorhome/build-preview.py -- \
  .local/motorhome-wheel-review-20261025-v4-clearance --wheel-review
```

Use a new output directory to preserve edits. For the larger previous-stance
review, use `--large --detail-review`. The separate larger recessed-wheel review
adds `--wheel-review`; see the latest 3D-only follow-up below.

Before exporting the accepted compact review, run the actual-mesh regression:

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background REVIEW.blend \
  --python-exit-code 1 --python tools/motorhome/verify-wheel-review.py
/Applications/Blender.app/Contents/MacOS/Blender --background REVIEW.blend \
  --python-exit-code 1 --python tools/motorhome/export-native.py -- \
  /Users/visinescu/Zomboid/mods/RVInteriorRepair --accepted-wheel-review
```

Replace `REVIEW.blend` with the accepted file's path. The regression writes a
certificate tied to that file's SHA-256; export rejects a changed/unchecked
review. It checks 228 actual-mesh configurations per variant through ±0.9 rad
steering and 0/0.06/0.12 m authored compression. The 35 mm minimum clearance is
an authored geometric envelope, not a measured native suspension travel limit.

This replaces the generated review file and renders. Do not run it over user
edits without preserving them first. The initial model build and both renders
completed successfully with Blender 5.1.2. Builder syntax and the full repository
validator passed; immutable upstream hashes were verified.

## Isolated Mac prototype status

See the [dated native preview notes](../../docs/compact-camper-native-preview-2026-10-25.md)
for the renderer binding correction, test evidence and remaining runtime checks.

`export-native.py` exports the compact bodies, separate road wheels and original
material texture atlases. The four compact vehicle scripts are available for
the isolated Mac exterior test. All four have passed native spawning and direct
driver-seat entry/exit checks in a disposable test world. Both paint colors and
both armor styles are now visible in the native game. The Mac context is OpenGL
2.1 Metal, and the game's preprocessing translates GLSL 330 vertex layouts into
GLSL 120 attributes with explicit bindings. The original body and wheel shaders
retain vertex layout locations 0/1/2 and explicit `ModelViewProjection`/`transform`
uniforms, paired with GLSL 120 fragment varyings and `gl_FragColor`. An active
`TextureRust` binding selects the native vehicle shader path. Installed StepVan
shader behavior was a read-only compatibility reference; no KI5 code was copied.
The corrected windshield winding and swapped left/right wheel mesh assignments
(native `BaseVehicle` negates script X) were confirmed in the live view after a
clean restart. A recorded reload found all four
persisted fixtures and repeated the script/property and direct-seat checks.
Those limited checks do not establish complete visual acceptance, driving,
collision or general save/reload correctness. The exterior
armor, solar panels, generator and other roof equipment are visual details; they
do not add armor or power bonuses. Native damage visuals and animated door panels
are not implemented.

The smaller mattress/weapon-cabinet/red-lamp/shag interior remains a design task;
no mapped interior has been registered for these new vehicles. These prototypes
do not change existing mapped interiors, room ownership, cargo or battery state.
The current native trial is Mac-only, using the isolated testing installation;
the normal game, production saves and Deck are outside this trial.

## Current graphics and driving checks

After the native review, the user reported that the engine runs but the vehicle
does not move. The temporary request to work only on code and graphics while
another session used the game was later superseded by explicit authorization to
resume isolated game testing. Subsequent native A/B testing identified excessive
loaded mass grounding the chassis; reducing base mass restored movement on the
tested forest fixture. Full variant acceptance and steering work remain pending.

The revised exporter uses spatial face UVs and deterministic original paint,
metal, rubber, fabric and smoked-glass detail from `camper_materials.py`. Its
manifest records actual assigned UV coverage and tile borders. Bounded zero-area
bevel remnants are omitted; every retained face has nonconstant UVs. The fragment
shaders add modest face contrast and smoother light bands while retaining native
night lighting, tint and alpha. The `1518d97` material pass was visually confirmed
in the isolated native game on 2026-10-25: paint grain, smoky glass, outward rims
and AC face contrast were visible.

The subsequent original lamp pass adds per-body mask and lit-lens atlases for
independent left/right head, tail and brake roles. All four body exports passed
host checks for support image bytes, dimensions, hashes, distinct role tiles,
preserved unlit colors and script references. Both warm headlight lenses were
confirmed with native headlights on and a live battery. Complete native on/off,
one-bulb and brake checks remain pending; indicators have no new turn-signal behavior.

For the current isolated game test, `native-driving-check.lua` exposes the manual,
read-only `NWCompactDriveProbe.snapshot()` and `.start(10)` diagnostic. The monitor
is world/vehicle guarded, samples at most four times per second, and stops within
20 seconds, even while paused through the native render event. It reports throttle,
transmission, engine, driver and movement-blocking state without changing them.
Engine-power diagnostics report 3700, matching the inherited vanilla StepVan
engine force. The forest fixture has since demonstrated forward/reverse movement;
the broader driving acceptance pass is still pending.
The separate test-only `NWCompactReadyToDrive(index)` preparation helper repairs
the selected fixture, supplies its key, resumes play, hides the console and uses
the normal walking/door entry action. Preparation is not a successful drive test.
Native inspection found that `UIDebugConsole.ProcessCommand` can leave text-entry
focus active when the console is only hidden with `setVisible(false)`. Targeted
`commandLine:unfocus()` was confirmed to release that entry; the separate chassis
grounding cause was established by native mass A/B testing. Temporary helpers are present in the resumed
isolated trial and still require cleanup after testing.

## Fresh-chat handoff

This is the current stopping point and supersedes the intermediate driving and
lamp-check status above. Start the next chat by reading repository `AGENTS.md`,
`UPSTREAM.md`, `docs/compatibility.md`, the
[dated native evidence](../../docs/compact-camper-native-preview-2026-10-25.md)
and the current Git status/log. Check the final cleanup, deployment and pushed
commit recorded at the end of this block before resuming work.

The user granted this follow-on chat full Blender/game focus on 2026-10-25,
superseding the previous focus restriction for this chat. Check the latest
native-notes block and current user instructions before another handover.

Current evidence: all four compact variants have native assets; the larger four
variants are Blender reviews only. The compact source now uses base mass 1160;
final native acceptance of the payload across all four is pending. The attempted
`steeringClampMax` setting was unsupported by the actual B42 parser and has been
removed. `getSteeringClamp()` hardcodes 0.9 at standstill; no 0.55 steering change
was applied. Steering remains pending. A forest fixture has demonstrated forward and
reverse movement, with observed speed around 27 km/h. Both original warm
headlight lenses were visually confirmed with native `getHeadlightsOn()` true
and a live battery. These results do not establish every variant, electrical
case or load condition. No Deck, multiplayer or functional armor result is
claimed.

Continue in this order:

1. The **pre-existing Nomad StepVan initialization error** is fixed in `35c3ba7`.
   The comma-bearing explanation now sits outside the generated vehicle-script
   string. The focused host regression first reproduced the malformed top-level
   value and passes with the fix; all 28 host specs pass. Mac-only preview sync
   verified checksums and preserved disabled status. Native boot confirmation
   still needs fresh game focus; the Tour snapshot was not changed by this fix.
2. Once fresh game focus is granted, verify ordinary walking/door entry and exit,
   forward/reverse driving, steering and collision clearance on **all four**
   compact variants. Keep the successful forest movement result distinct from
   this broader acceptance pass. Use only the isolated installation and disposable
   test world; maintain bounded diagnostics and restore temporary preferences.
3. Finish native light checks: on/off, one bulb at a time to verify left/right
   handedness, brake versus tail intensity, battery dependence and night
   appearance. Front indicators currently have no new turn-signal behavior.
4. Follow the [code-only graphics review](../../docs/motorhome-graphics-plan-2026-10-25.md).
   Narrow and recess our wheel track and adjust the arches against the KI5
   StepVan reference. The approved compact revision now uses centers ±0.84 with
   tire width 0.26; its straight hub recess is 0.055. The previous ±1.06 stance
   protruded beyond the body. KI5's reference centers are ±0.7778. Blender review,
   authored clearance checks and export are complete; native acceptance of the
   new track remains pending. Preserve outward rim orientation and door access.
5. Improve original native glass environment reflection and material masks, then
   damage visuals and separated door parts/animations. Preserve native alpha,
   lighting, texture-mask roles and the tested mechanical behavior. Current
   opaque smoky glass detail is an atlas reflection, not environment reflection.
6. Build the larger Brave-dominant Travco/GMC exterior from its separate Blender
   review. Keep three visible axles, **four native physics wheels plus a static
   cosmetic rear pair**. Fixed B42.21 array bounds preclude a six-physics-wheel
   claim; the extra pair has no independent contact, suspension or rotation yet.
7. Return to the compact Cortez-origin side quest's smaller walkable interior:
   mattress, small weapon cabinet, one red lamp with red emitted light and shag
   carpet. Verify native footprints and access before registering an interior.
   The larger concept still targets the custom Step-Van's 3×8 room; neither new
   exterior has a new mapped interior supplied by this work.

The user explicitly requested learning what we can from KI5. Review the active
`42.13` vehicle scripts and DAMN `common` implementation as read-only references,
then implement suitable patterns with our own geometry, textures and shaders.
No KI5 vehicle assets have been copied into these campers. Reference root:

`/Users/visinescu/Applications/PZ Testing/Sessions/RVInteriorRepairTour_20261021/UserData/mods`

- `Workshop_3614034284_85chevyStepVan/42.13/media/scripts/vehicles/85chevyStepVan.txt`
  — body/model scale, mechanical dimensions, masks and lights.
- `Workshop_3614034284_85chevyStepVan/42.13/media/scripts/vehicles/template_STP85_tires.txt`
  — wheel parts and visual attachment structure.
- `Workshop_3614034284_85chevyStepVan/42.13/media/scripts/vehicles/template_STP85_doors.txt`
  and `template_STP85_windows.txt` in the same directory — separate animated door
  models, window parts and interaction structure.
- `Workshop_3171167894_damnlib/common/media/shaders/damn_vehicle_shader.frag`
  and `damn_vehicle_shader_static.vert` in the same directory — active native
  shader setup to compare with the installed game's primary shader/API contract.

Do not edit these references, pull copied assets into the payload or introduce a
new dependency through this comparison. The shipping camper assets remain our
original implementation; roof equipment and armor remain cosmetic.

Final state of this handoff block: all four compact source scripts loaded mass
1160 after a clean native restart; the forest camper drove again after reload.
The four tagged disposable preview fixtures were updated to the new base mass
(native totals 1433–1445); this is not a production migration. Both warm headlight
lenses work in the native view. Wider acceptance and electrical checks above
remain pending. The game was saved and closed, all three temporary helpers were
removed, Tour common/42 checksums match source, original Tour launch preferences
were restored, and the main isolated Mac preview was synchronized without
changing enabled-mod lists. No Deck deployment occurred. Evidence and exact
limits are in the dated native document linked above. Commit identity is
available from `git log -1` after this iteration is pushed.

## Latest follow-up — approved wheels tested, model refinement next

This supersedes the earlier intermediate handoff/checklist status. The approved
±0.84 m compact wheel revision was exported in `cf596ab`, then cleanly booted in
disposable Run28. All four variants passed ordinary walking/door entry, keyboard
exit, forward/reverse movement and braking to zero. Ivory base and forest armored
also produced native front-wheel samples at both ±0.9 rad steering limits.
Full native steering/suspension collision clearance remains open; the extra
logger did not complete on the other two variants. See the precise evidence and
limits in the [native notes](../../docs/compact-camper-native-preview-2026-10-25.md).

Run28 was saved and closed normally. Both temporary helpers were removed,
original Tour launch preferences restored byte-for-byte, and Tour common/42 file
sets/hashes verified against source. The disabled main Mac preview already has
the approved export; no enabled-list or Deck change was made. The user confirmed
the ivory armored manual rear-light comparison and daylight headlights; separate
forest armored night/electrical evidence is recorded in the native notes.

The user now prioritizes refining the models before more mechanics work. Keep
visual changes in a fresh Blender review, preserve the accepted wheel/chassis
fit, and show the review before another native export. Roof equipment supports,
protruding curtain slabs, closed-door detail/stripe continuity and mirror faces
are the first bounded visual pass. Larger-vehicle export and mapped interiors
remain separate future work.

### Compact detail review

Build a separate visual review with the tested wheel fit retained:

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup \
  --python-exit-code 1 --python tools/motorhome/build-preview.py -- \
  .local/motorhome-detail-review-20261025-v2 --wheel-review --detail-review
```

For the compact model, `--detail-review` requires `--wheel-review`; the larger
concept uses `--large --detail-review`. Without the detail flag, previous build
geometry is retained. Use a new output directory for another iteration so earlier
reviews and user edits remain recoverable.

This review removes the exterior curtain slabs, supports the existing roof gear,
adds closed-door gaskets/hinges/thresholds and belt-stripe continuity, and adds
rear-facing mirror panes. The forward lower hatch/armor panel stops before the
side door instead of overlapping its lower half; its fasteners follow the shorter
panel. These are visual geometry changes, with existing material roles reused.
Glass remains opaque, doors remain closed geometry, and roof equipment remains
cosmetic. This review has not been approved or exported to the native payload.

The v2 review was inspected in front/rear renders and opened in live Blender.
Its actual-mesh comparison against accepted v4 preserves all 254 protected
wheel/chassis/well/arch meshes per variant exactly. The existing 912-configuration
wheel test retains 35 mm minimum clearance, 55 mm straight hub recess and 105 mm
door/arch separation. Additional new/reworked detail meshes clear that authored
wheel envelope by at least 199 mm, and roof supports clear AC/vent meshes by at
least 78.6 mm. Reports `wheel-clearance.json` and `detail-clearance.json` sit beside
the review. These are Blender geometry checks, with the native export still at
the previously tested version. All 18 Lua and 10 Python host specs pass; immutable
upstream hashes remain intact. No additional payload deployment was needed.

### Larger detail review — subsequent 2026-10-25 follow-up

The separate larger review now carries the roof supports, curtain removal,
closed-door trim/stripe continuity and mirror panes into all four variants.
Its rearward service hatch/armor is repositioned onto the solid body ahead of
the tandem arch; the forward panel stops before the door. Earlier compact and
larger files remain preserved. This visual pass is awaiting user review:

`.local/motorhome-large-detail-review-20261025-v1/Nomad_Large_Motorhome_Review.blend`

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup \
  --python-exit-code 1 --python tools/motorhome/build-preview.py -- \
  NEW_OUTPUT_DIRECTORY --large --detail-review
/Applications/Blender.app/Contents/MacOS/Blender --background REVIEW.blend \
  --python-exit-code 1 --python tools/motorhome/verify-detail-review.py -- \
  .local/motorhome-large-review-20261025-v3/Nomad_Large_Motorhome_Review.blend
```

The reusable verifier compares actual meshes, including individual object
transforms, against the preserved baseline. It writes `detail-clearance.json`
beside the review. All 373 wheel/chassis/arch meshes per larger variant match
the earlier file exactly. Across 936 authored wheel configurations, changed
details retain at least 243 mm wheel-envelope clearance, the door/arch gap is
123.9 mm, and added roof supports clear AC/vent meshes by at least 91.6 mm.
These checks cover new details, not clearance of every existing larger part.
The larger model retains its earlier ±1.06 m wheel stance and chassis; adapting
the compact recessed-wheel fit remains a separate geometry review. Three visible
axles still imply only four native physics wheels plus a cosmetic rear pair
in a future native prototype.

The same verifier passes the existing compact detail review against accepted
v4, retaining its 254 protected meshes per variant and 199 mm changed-part
clearance. An in-memory negative check confirms a displaced wheel is rejected;
it saved no review changes. All 18 Lua and 10 Python host specs pass, tool Python
syntax passes, and upstream remains intact. The fresh larger file was inspected
in live Blender and rendered from civilian front and armored front/rear cameras.
No new native export, deployment, enabled-list change or game session occurred.
Both detail reviews still need visual feedback before export; opaque glazing,
closed doors and cosmetic equipment retain their previously documented limits.

### Tandem arch correction after user feedback

The user identified crossing rear arch trims in the larger v1 review. The fresh
`.local/motorhome-large-detail-review-20261025-v3/Nomad_Large_Motorhome_Review.blend`
replaces the two overlapping rear outlines with one continuous opening on each
side, removing the central legs. Its shoulders are 40 mm higher to preserve the
authored compression envelope. All four variants receive this correction;
compact geometry is unchanged. V2 was an intermediate clearance attempt.

Against larger detail v1, all 353 wheel/chassis/front-arch meshes per variant
remain identical. The ten replacement trim meshes per variant clear 936 sampled
wheel configurations by at least 45.6 mm. The verifier now explicitly rejects
remaining separate rear arches and central legs; an in-memory negative check
confirms this rejection without saving its temporary mesh. These remain authored
geometry checks, not native suspension certification. All 28 host specs pass,
Python syntax passes and upstream hashes remain intact.

The previously unsaved live Blender state was preserved before switching files;
comparison confirmed identical authored geometry/transforms on all four models.
Snapshots remain beside v1 and v3. The corrected closeup is
`tandem-arch-detail.png` beside v3, and the new file is open in live Blender.
Visual feedback is still required before native export. No payload or deployment
change occurred.

### Latest 3D-only refinement — larger wheel fit and roof cargo

The user requested continued refinement, explicitly limited to the 3D models.
The current reviews are:

- Larger: `.local/motorhome-large-fit-review-20261025-v3/Nomad_Large_Motorhome_Review.blend`
- Compact: `.local/motorhome-compact-detail-review-20261025-v5/Nomad_Block_Camper_Review.blend`

The larger review now recesses its wheel centers to ±0.84 m, with a narrower
central chassis, front relief and a single backing for each tandem opening.
It preserves the corrected continuous rear arch and all 342 wheel-part meshes
per variant after recentering; tire shape, radius, width and axle positions are
unchanged. The front arch shoulders rise 40 mm with the revised fit. This is
authored 3D geometry only; no vehicle scripts or physics settings were changed.

Both equipped sizes now carry the rolled canvas on two pads atop the olive case,
with conforming webbing over the roll. Case straps continue down the sides to
buckles; the small case's handle/buckle widths leave 14.85 mm clearance. Existing
rack posts now reach the upper perimeter rail, removing its unsupported gap.
All compact wheel/chassis/arch geometry remains identical to detail v2, and its
civilian variants are unchanged.

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup \
  --python-exit-code 1 --python tools/motorhome/build-preview.py -- \
  NEW_LARGE_DIRECTORY --large --wheel-review --detail-review
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup \
  --python-exit-code 1 --python tools/motorhome/build-preview.py -- \
  NEW_COMPACT_DIRECTORY --wheel-review --detail-review
```

Run `verify-wheel-review.py` in each saved file. Larger 3D evidence is deliberately
named `large-wheel-clearance.json`, distinct from the compact export certificate.
For `verify-detail-review.py`, compare the larger file to larger detail v3 with
`-- BASELINE.blend --refitted-wheels`; compare the compact file to compact detail
v2 without the refit flag. Reports verify 936 larger and 912 compact authored
wheel configurations, with 35 mm minimum obstacle clearance and 55 mm straight
hub recess. They also check rack connections, canvas support/contact and hardware
spacing. In-memory negative checks rejected a distorted tire, floating canvas
and a shortened rack post without saving those test edits.

All 18 Lua and 10 Python host specs pass, tool syntax passes and upstream hashes
remain intact. Front/rear and roof close-up renders were inspected; the larger
review is open in Blender. Earlier files remain preserved. These new reviews
await visual feedback. No game assets, mechanics, export or deployment changed.

### Rear fittings and spare-wheel refinement

The user accepted the preceding wheel-fit/roof-cargo views and requested more
3D refinement. The 3D-only scope remains in force. New separate reviews:

- `.local/motorhome-large-rear-review-20261025-v1/Nomad_Large_Motorhome_Review.blend`
- `.local/motorhome-compact-rear-review-20261025-v1/Nomad_Block_Camper_Review.blend`

Both sizes now place a narrower ladder in the rear corner, with four standoffs,
body mounting plates and roof-return grab rails/feet. Symmetric flank windows
and lamp housings move clear of it, preserving all three rear windows and the
center door. A rear body cap and mounting gaskets connect the panels; the deeper
door face now supports its stripe/handle, and its window moves with that face.
The existing road wheels, chassis and corrected tandem opening remain unchanged.

The roof spare gains a retaining plate, washer, hex nut and anchored central
stud in place of the loose-looking bar. Its hub meets the tire. These parts
move as a rigid group in the larger build, preserving the spare's circular
footprint rather than stretching it with the body. All are visual details only.

Rebuild with the preceding model commands into fresh directories. Run
`verify-wheel-review.py` and `verify-detail-review.py` against the accepted larger
fit v3 or compact detail v5 baseline, without `--refitted-wheels`. Then run
`verify-rear-review.py` in each review. The latter checks rear projection gaps,
mounting contacts, exposed glazing/door stripe and spare-wheel mounting/roundness,
and writes `rear-fittings.json`. All eight variants pass: ladder/window clearance
is 22 mm and ladder/lamp clearance is 117 mm. Road-wheel checks retain 35 mm
minimum authored clearance and 55 mm straight hub recess. In-memory negative
checks reject an overlapping ladder, buried glazing and an elongated spare.

All 28 host specs and tool syntax checks pass; immutable upstream remains intact.
Rear three-quarter, direct elevation and roof-detail renders were inspected, and
the larger review is open in Blender. Earlier accepted files are preserved.
This latest rear pass awaits visual feedback; there was no game change or export.

### Exterior and cab finishing — both paintjobs

The user requested finishing the vehicle in forest and the lighter ivory/orange
paintjob, following the proposed cab/glazing, real door openings and spare-wheel
detail work. The existing **3D-only** scope remains in force. Final review files:

- `.local/motorhome-large-finish-review-20261025-v4/Nomad_Large_Motorhome_Finished_Review.blend`
- `.local/motorhome-compact-finish-review-20261025-v3/Nomad_Block_Camper_Finished_Review.blend`

Each has the same four paint/equipment scenes. Matched paint pairs have identical
geometry. The solid upper box is replaced by a hollow, lined shell with actual
door/window apertures, recessed frames and glazing seals. Blender optical glass
reveals the original cab: two upholstered seats, headrests/armrests/buckles,
dashboard, three gauges, steering wheel/column, vents, radio/glovebox, pedals and
gear lever. Floors, inner wheel housings and entry steps are modeled. The living
volume is lined and empty; new living furniture and mapped interiors remain
separate work.

Side doors and the rear door have independent hinge parents, inner cards,
handles and trim. **Frame 1 is closed; frame 40 is open.** The file contains named
`Cab interior` and `Roof cargo` cameras. These are Blender model poses/materials;
no game door animation, shader integration or vehicle mechanics were added.

The user identified the original roof spare intersecting a green case. This
finishing pass relocates the spare and dish with a wider pedestal foot, giving
about **38.4 mm** clearance to case bodies in both sizes. Conservative individual
part checks also retain 35.7 mm to surrounding case trim/hardware on the larger
model and 32 mm on the compact model.
The spare now has a shaped tire, 64 staggered tread blocks, a steel rim with six
real vent slots, lugs and the retained central hold-down. The 20 mm minimum gap
among primary roof equipment is a separate result. Road wheels/chassis remain
identical to the rear-review baselines, including the corrected tandem opening.

Reproduce from a rear-review baseline, without overwriting it:

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background BASELINE.blend \
  --python-exit-code 1 --python tools/motorhome/finish-model.py -- NEW_DIRECTORY
```

Use larger rear v1 or compact rear v1 above as `BASELINE.blend`. If rebuilding
from source, generate that stage first with `build-preview.py`, using the
previous `--wheel-review --detail-review` flags and `--large` for the larger size.
The finisher rejects an existing output directory or already-finished input.
`source.json` records baseline path/hash and pose frames beside the result.

Run `verify-wheel-review.py`, `verify-detail-review.py -- BASELINE.blend`,
`verify-rear-review.py` and `verify-finished-model.py` on a saved finished file.
The new geometry helpers handle nested door transforms relative to the vehicle
root, excluding comparison-grid placement. Checks cover manifold shell/door
plates, five real-aperture ray probes per variant, all three open/closed door
poses, cab fixtures, paint-pair geometry identity and roof cargo separation.
`verify-finished-regressions.py` runs background-only, reloading between deliberate
blocked-windshield, stuck-hinge and old spare/case-overlap defects; no test edits
are saved. All positive and negative checks pass on both model sizes. Existing
wheel checks retain 35 mm minimum authored clearance and 55 mm straight recess.

Finished model evidence uses `model-wheel-clearance.json`, deliberately separate
from the compact native export certificate. Transparent Blender glass and these
new meshes still require a separately reviewed native export/integration path.
All 28 host specs, Python syntax and immutable upstream hashes pass. Closed/open
views of both paintjobs, the cab and a top-down roof-clearance view were rendered
and inspected. The cab inspection PNG uses temporary studio fill for readability;
that light is absent from the saved model and game. Earlier reviews remain
preserved. No native payload, enabled-list, game, save or Deck change occurred.

## Finished models in the native Mac preview

2026-10-27 contact pass: [mask-alpha/UV2 design and acceptance](../../docs/motorhome-contact-20261027.md).
Derive only from the checked shell/cab stage using background factory Blender:
`--python bake-contact-native.py -- SOURCE_STAGE FRESH_STAGE`.
Run `check-contact-stage.py STAGE --negative-controls`, both native import
checkers, and `check-shaders.py --shader-dir STAGED_SHADERS --contact` before
installing a complete pair of stages. The independent pre-contact reference is
pinned to commit 788c7bc; do not replace it to make a candidate pass. UV2 samples
contact from existing mask alpha, leaving mask RGB, color/lights and rust intact.
This channel is now reserved for contact; it cannot also encode primary-UV
roughness. Debug grayscale previews are authoring evidence, not shipped textures.

2026-10-27 shell/cab prototype: [revision, source pins and measured native profile](../../docs/motorhome-refinement-20261027.md).
`refine-finished.py` derives fresh masters from the pinned originals;
`verify-refinement.py -- BASELINE.blend --negative-controls` checks evaluated
clearances and protected geometry. Refined sources require an explicit
`--refinement-native-lod` after the existing export arguments. Keep the full
authoring master; its unrestricted export exceeds the native vertex guard.
Before installation run `check-refinement-export.py -- STAGE --negative-controls`
in background Blender on each corresponding master, then
`python3 tools/motorhome/check-native-import.py REPORT_DIR COMPACT_STAGE/models LARGER_STAGE/models`.
The installer requires both reports and carries complete owner spans into
`tools/motorhome/owners/`. The binary reader checks positions, winding, exact
corner normals, primary UVs, semantic ownership and unchanged texture bytes.
Contact UV/baking and native animated doors remain separate. Current user
instructions restrict subsequent tests and deployments to Mac; do not sync Deck.

The user's subsequent request to see the finished models in game authorizes the
separate closed-door export described in
[the native preview record](../../docs/finished-motorhomes-native-2026-10-25.md).
Use `export-finished-native.py` for these hollow, nested finished reviews. The
earlier compact exporter and its certificate remain specific to its earlier
wheel-review geometry.

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background FINISHED.blend \
  --python-exit-code 1 --python tools/motorhome/export-finished-native.py -- \
  NEW_DIRECTORY --accepted-finished-review
python3 tools/motorhome/install-finished-native.py COMPACT_STAGE LARGER_STAGE
./scripts/validate.sh
```

The export requires matching finished-model and model-wheel SHA-256 certificates,
flattens closed hinge transforms, and leaves the Blender review untouched. The
installer checks both complete staged sets before copying native assets into
this repository. Export each size into a fresh directory. Installed file hashes,
geometry/UV budgets and decoded optical/lamp masks have host regressions.

All eight new `NWNomadCompact*` / `NWNomadMotorhome*` IDs are manual previews;
prior `NWBlockCamper*` IDs and assets remain unchanged. Glass opacity was revised
after the first native review and the user accepted the corrected windshields.
Closed visual doors, four physics wheels plus the larger cosmetic rear pair,
visual-only equipment, and absent new mapped interiors remain explicit limits.

## Staged native door research

`stage-native-doors.py` reads an unchanged family master in background Blender
and partitions all four variants by original fixed/left/right/rear ownership.
`check-door-stage.py STAGE --negative-controls` independently checks exact closed
recovery against commit `7f1816e`; `measure-door-stage.py` measures every degree
in background factory Blender. `check-native-doors.py REPORT_DIRECTORY
COMPACT_STAGE LARGER_STAGE` checks real bundled imports, rigid weights, clips,
original pivots and negative controls. No tool installs a payload.

The [dated prototype and fit findings](../../docs/motorhome-door-prototype-20261027.md)
record current gates. Source step/threshold contacts, moving-part contact baking
and native part/window/runtime acceptance remain pending. Do not treat a valid
staged take as installed native animation.
