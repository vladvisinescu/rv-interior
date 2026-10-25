# Compact camper native exterior preview — 2026-10-25

The user approved the four compact Blender variants for an isolated Mac game
prototype after reviewing them. The larger three-axle vehicle remains a separate
Blender review. Both sizes have revised door placement behind the front wheel
arches. See [model source and review files](../tools/motorhome/README.md).

## Native trial

The four compact scripts are `Base.NWBlockCamperIvory`,
`Base.NWBlockCamperForest`, `Base.NWBlockCamperIvoryArmored` and
`Base.NWBlockCamperForestArmored`. They use original exterior meshes and texture
atlases, separate road-wheel meshes and a native StepVan-based mechanical
template. No natural spawn distribution or mapped RV interior is registered.

Testing uses the isolated Mac Tour installation and disposable world
`RVInteriorRepair_CompactCamper_20261025_Run26`. The development-only driver is
[native-smoke.lua](../tools/motorhome/native-smoke.lua); it is not part of the
shipping payload. Its world guard, bounded wait and tagged fixtures keep its
spawning and entry checks confined to this trial. The normal game, production
saves and Deck are outside this test.

## Rendering corrections

An initial body shader used the road-wheel vertex layout and produced incorrect
atlas sampling. Switching to the body UV layout exposed a second native renderer
requirement: the custom body shader must retain an **active `TextureRust`
uniform**. Read-only inspection of the installed game's `Model.DrawVehicle` and
`Shader.isVehicleShader` established that this binding selects the vehicle
shader path, including the body transform and vehicle alpha. A declared but
unused uniform can be optimized away and does not satisfy that check.

The native log confirmed `OpenGL version: 2.1 Metal - 90.5`. Read-only comparison
with the installed StepVan's `damn_vehicle_shader` and inspection of the native
preprocessor established that GLSL 330 vertex layout declarations are translated
into GLSL 120 attributes with explicit bindings. The current original body and
wheel vertex shaders therefore retain layout locations 0/1/2 and explicit
`ModelViewProjection`/`transform` uniforms. Their fragment shaders use GLSL 120
varyings, `texture2D` and `gl_FragColor`. The earlier `fragmentColor` output name
was unsupported by the compatibility conversion, which recognizes `colour`;
the context alone was not the cause of that failure. No KI5 shader code was
copied into the payload.

The original `NW_CamperBody` shader keeps a rust texture sample active, uses
`Texture0` for its own color atlas and `TexturePainColor.a` for vehicle alpha.
The active binding remains necessary for native vehicle classification alongside
the compatible shader contract. Both body paint colors and both armor styles
are now visually confirmed in the native game.

That visual inspection also found inward-facing windshield face winding, now
corrected in the v3 compact export and larger Blender review. The left/right
wheel mesh assignments have been swapped because native `BaseVehicle` negates
the script X coordinate. A clean restart confirmed the wraparound windshield
and outward steel rims in the live game view. The current review files are
`.local/motorhome-review-20261025-v3/Nomad_Block_Camper_Review.blend` and
`.local/motorhome-large-review-20261025-v3/Nomad_Large_Motorhome_Review.blend`.

## Evidence and remaining checks

- **Passed:** all four scripts spawned in the native game. The smoke check found
  four wheels, two seats, one skin, a battery item, a rear door and cargo in each
  vehicle.
- **Passed:** direct native driver-seat `enter`/`exit` calls and the corresponding
  player-vehicle assertions for all four. These bypass normal walking, door
  selection and entry actions, so they do not verify ordinary entry clearance.
- **Passed, limited reload check:**
  `.local/motorhome-native-20261025/third-console.txt` records `RELOAD_FOUND`,
  the four `VEHICLE_PASS` results and four `DRIVER_ENTER_EXIT_PASS` results after
  reopening the disposable world. The persisted fixtures retained the script,
  seat, wheel, battery, door and cargo properties checked by the smoke driver.
  This does not establish general save/reload correctness or visual acceptance.
- **Passed, visual check:** both body paint colors and the base/armored exterior
  styles are rendered in the native game. The corrected windshield and steel
  rims are visible after a clean restart.
- **Pending:** full inspection from every angle, ordinary door entry/exit,
  driving and collision clearance. No multiplayer or Deck result is claimed.

After the earlier renderer-only trial, temporary helpers were removed, canonical
payload checksums matched and original launch preferences were restored. Testing
has since resumed with explicit user authorization: temporary smoke/diagnostic
helpers are currently present in the isolated trial, and final cleanup and
preference restoration for this resumed run remain pending. The earlier cleanup
does not describe the current live test state.

## Prototype limits

Armor, barricades, solar panels, generator, dish and roof cargo are exterior
visuals. They provide no new armor, electrical production or equipment behavior.
Damage masks and animated door panels are not implemented. The smaller interior
with mattress, weapon cabinet, red emitted lamp light and shag carpet remains a
design task; no new walkable room or teleport mapping is supplied by these
vehicles. Existing mapped interiors and persisted ownership are unchanged.

The generated Blender files, local test preferences and runtime logs remain in
ignored `.local/`. Host validation and direct-seat smoke checks are narrower than
a completed in-game vehicle acceptance test.

## Subsequent material, lighting and driving work

The user then reported that the engine runs but the camper does not move. The
earlier direct-seat checks did not test driving. Initial source inspection alone
did not establish the cause; the subsequent native mass A/B result below did.
Input, pause, entry-animation, transmission and physical movement were examined
using the manual
[read-only driving probe](../tools/motorhome/native-driving-check.lua).

The user temporarily requested code/graphics work while another session used the
game, then explicitly authorized resuming isolated game testing. That later
instruction supersedes the temporary restriction. This remains a Mac-only trial.

The new material pass replaces constant per-face texel sampling with inset,
spatial UVs, enabling original paint fade, brushed metal, rubber/fabric grain
and a soft smoked-glass reflection. All six assets were regenerated in background
Blender. Export assertions verify zero constant-UV faces and at least 2.5 pixels
of material-tile inset. Exactly 78 zero-area bevel faces per base body and 80 per
armored body were omitted; wheels and all nonzero-area surfaces are retained.
The material shaders add subtle face contrast and soften the existing light
bands while preserving native night lighting, tint and alpha. The `1518d97`
material pass was visually confirmed in the isolated native game on 2026-10-25:
paint grain, smoky glass, outward steel rims and AC face contrast were visible.

The subsequent original lamp pass splits only authored lenses into electrical
role tiles. Each of the four body exports now has its own 512×512 RGBA mask and
lit-lens atlas, mirrored for the native V convention. Host tests passed actual
PNG dimensions, CRCs, hashes and script references; exact native zone colors;
independent left/right tile assignments; zero support pixels outside lens tiles;
and preserved diffuse colors across role aliases. Headlights and front roof
markers follow head circuits, rear roof markers and lower amber rear lenses
follow tails, and upper red rear lenses combine low tail and full brake light.
There is no new turn-signal behavior. Both warm headlight lenses have since been
visually confirmed with native `getHeadlightsOn()` true and a live battery.
Complete native on/off, one-bulb handedness, brake and battery/night checks remain
pending.

Read-only native inspection found that hiding `UIDebugConsole` with
`setVisible(false)` after `ProcessCommand` can retain the command line's
`doingTextEntry`/Core entry focus. Targeted `commandLine:unfocus()` was confirmed
to release that entry without globally unfocusing another UI. This verified
test-helper correction did not itself resolve the separate chassis-grounding
cause. The extended read-only probe includes engine-power diagnostics; 3700
matches the inherited vanilla StepVan engine force. Subsequent native movement
evidence is recorded below; complete four-variant driving acceptance is pending.

## Larger vehicle wheel feasibility

The larger Brave/Travco/GMC-inspired review has three visible axles, but installed
B42.21 primary code has four-wheel integration bounds. `BaseVehicle` allocates
`WheelInfo[4]` and a 24-float wheel-parameter array; its per-wheel update writes
six values per script wheel. A fifth script wheel would exceed that array.
`WorldSimulation` also uses four-element steering, rotation, skid and suspension
arrays. `VehicleScript` accepts a variable wheel list and passes its count to
native Bullet bindings, which alone does not establish working six-wheel
support. These Java-side bounds prevent a six-physics-wheel claim regardless of
the underlying native library's possible capabilities.

The supported larger exterior prototype direction is four native physics wheels
plus a static cosmetic extra rear pair. The additional pair has no independent
contact, suspension or rotation in that approach. A separate cosmetic animation
would need its own investigation; attaching offset wheel geometry to an existing
spinning axle risks orbital movement. The larger native export remains pending.

## Native movement diagnosis — subsequent A/B result

The subsequent isolated test established a mass/suspension grounding cause for
the stationary camper, superseding the earlier pending driving-capture status.
With base mass 2300, parts, fuel and cargo added 273 for a native total of 2573.
The native suspension force cap is 6000 per wheel; four wheels at game gravity
10 provide an ideal total mass limit of approximately 2400. The loaded fixture
exceeded that support capacity.

On a clear street, the loaded chassis origin settled at native Y 0.125 with all
four suspension lengths at 0.1. Tire pressure was valid at 30/30 and friction was
1.3. Holding forward produced engine force 2312 with braking force 0 and native
static state false, yet no motion. This separated the grounding failure from
the previously corrected console-focus issue.

A reversible runtime A/B changed the base mass to 1160, producing total mass
1433 for the same fixture load. Suspension recovered to approximately 0.137,
and the forward-input capture recorded more than 11 tiles of movement over four
seconds with displayed speed around 7 km/h. This is a native movement result
for the tested fixture, not acceptance of every variant or load condition.

The source payload now sets base mass 1160. The forest fixture subsequently
demonstrated forward and reverse movement, with observed speed around 27 km/h.
Final native acceptance of the corrected payload across all four variants is
still pending; the runtime A/B and forest result do not establish that pass.

The attempted `steeringClampMax` property is unsupported by the actual B42
parser; no corresponding field exists. `getSteeringClamp()` hardcodes 0.9 at
standstill. The inert property was removed from source, so no 0.55 steering change
was applied. Steering behavior remains pending. Final deployment, remaining lamp
checks and current helper cleanup also remain pending.

## Corrections and pre-existing reload issue for the next chat

Our wheel stance needs to become narrower and more recessed, not wider. Current
centers ±1.06 and tire width 0.26 put the outer tires approximately 0.1 beyond the
body; the KI5 StepVan reference centers ±0.7778 leave approximately 0.16 of recess.
Review our track and arches together, preserve door clearance and show revised
original geometry before acceptance.

The final reload also reproduced a pre-existing Nomad StepVan initialization
failure in `prepareNomad`: `VehicleScript.Load` fails at native line 760. At
`common/media/lua/shared/rvInteriorNomadExterior.lua:31`, the generated vehicle
script contains a `/* ... */` comment with commas. Move this explanation outside
the Lua long string and add a focused regression check in the next code-only
block. It is not a new compact-camper script failure and is not being repaired
in this stop/handover block. Read the README's fresh-chat focus restriction
before resuming any native test.

## Completed handoff block

The final clean restart loaded base mass **1160** for all four compact scripts.
The guarded disposable-world check corrected only the four tagged preview
fixtures' saved initial masses to match those scripts and recomputed native
part/cargo totals: forest 1433, ivory 1440, forest armored 1437 and ivory armored
1445. This is test-fixture maintenance, not a shipping saved-world migration.
`NWFINAL FOUR_CONFIGS_PASS` and a subsequent ordinary forward-key drive are
recorded in `.local/motorhome-driving-20261025/console-final-reload.txt`. The
forest body and wheels rendered again after simulation resumed. The previous
A/B log records ordinary reverse reaching about 27 km/h and subsequent braking.

Both warm headlight lenses visibly illuminate in the native renderer when the
native headlight flag and live battery are true. Brake/tail intensity, one-bulb
handedness, battery removal and night appearance remain unverified. Steering
geometry remains open; no unsupported maximum-steering property is shipped.

Host validation passed 18 Lua and 10 Python specs, including targeted console
focus release, bounded diagnostic lifecycles, suspension weight headroom,
original light-mask bytes and unlit palette preservation. Final Mac-only sync
verified the normal isolated preview's common/42 checksums while preserving its
disabled default status. The separate Tour common/42 snapshot also matches
canonical source. All three temporary helpers and their console button were
removed, original options.ini/latestSave.ini backups restored byte-for-byte,
and the test game saved and closed to release focus. Production and Deck were
untouched. The fresh-chat plan is in tools/motorhome/README.md; further game use
must wait for the user's next focus authorization.

## Code-only Nomad initialization correction

The follow-on chat moved the roof-rack explanation outside the generated string
in `rvInteriorNomadExterior.lua`. Read-only installed bytecode inspection confirms
that direct `VehicleScript.Load` invokes `ScriptParser.parse` without the normal
file loader's comment stripping, then indexes the second `=` split element at
line 760. Commas inside the embedded comment therefore created invalid values.

The existing Nomad host spec now checks the actual generated top-level values at
the Load boundary for every paint variant. It failed on the original comment's
first comma-delimited fragment and passes with the corrected payload. All 18 Lua
and 10 Python host specs pass; upstream hashes remain intact. Mac-only preview
sync verified common/42 checksums and retained the disabled default mod status.
The sync log is `.local/nomad-init-fix-sync-20261025.log`.

No game was launched, focused or controlled. The Tour snapshot, session
preferences, enabled lists, saves and Deck were untouched. Native Nomad boot
confirmation remains pending fresh game access, alongside the compact vehicle
acceptance checks above.

## Resumed focus, ordinary controls and approved wheel revision

The user granted full Blender/game focus to this chat, then approved the shown
recessed-wheel version for native export. Work remains isolated Mac-only.
The unsaved larger live Blender scene was preserved as
`.local/motorhome-focus-20261025/Large_Review_Unsaved_Snapshot.blend`; its original
file was not overwritten. The accepted compact review is
`.local/motorhome-wheel-review-20261025-v4-clearance/Nomad_Block_Camper_Review.blend`.

The new source/export uses wheel centers ±0.84 m, matching native script offsets
and recentered wheel meshes. The chassis middle narrows to 1.34 m and its front
to 0.84 m; separate well backings clear the wheels. A first mesh check caught
only 3.8 mm of arch-shoulder clearance under the proposed full-steer/compression
envelope. Raising the shoulders 4 cm produces at least 35 mm conservative AABB
clearance across 912 configurations, retaining 55 mm straight hub recess and
105 mm longitudinal door/arch separation. The exact-review certificate is
recorded in `tools/motorhome/native-assets.json`. Native travel and steering
clearance are still separate checks; the geometric compression samples are
not measured engine suspension limits.

All six original FBX assets were regenerated. Texture atlas bytes are unchanged.
Host regressions now reject off-axis wheel pivots and mismatches between native
track and the checked mesh dimensions. The full 18 Lua / 10 Python suite passes;
upstream hashes remain intact. Base mass, mechanical parts and native rim-side
assignments are retained.

### Run27 native results before the new wheel export

This fresh disposable clone is
`RVInteriorRepair_CompactCamper_20261025_Run27`, sourced from Run26. Evidence is
`.local/motorhome-focus-20261025/console-run27.txt` and `drive-summary.json`.
These results use the previous wheel stance and must not be presented as native
acceptance of the newly exported revision.

- All three Nomad Step-Van scripts initialized with 51 parts, including
  `NWNomadSolar`. This confirms the direct-Load comment fix in native B42.21.
- All four compact variants completed ordinary native walking/door entry and
  keyboard `E` exit. Input driving captures show both movement directions and
  braking to zero, with console text focus released throughout.
- Ivory: 60 samples, approximately −26.9 to +17.3 km/h. Forest: 60 samples,
  −26.9 to +4.4. Ivory armored: 60 samples, −9.2 to +4.8. Forest armored:
  139 samples across two captures, −25.4 to +22.2. These are sampled short routes,
  not maximum-speed, load-capacity or collision-clearance certifications.
- The original forest armored test fixture straddled a fence and failed its
  approach. Only that tagged disposable fixture was replaced on pavement; normal
  door entry then passed. Its first reverse input largely started the idle
  engine; a second running-engine capture established reverse movement. A brief
  ordinary steering input also changed its course. No saved-world migration or
  production fixture change was made.
- On the forest armored fixture at night, removing `HeadlightLeft` darkened the
  front-view right lens; restoring it and removing `HeadlightRight` darkened the
  front-view left lens. This confirms the intended front-lens handedness on the
  tested asset. Native battery removal reported live=false, headlights=true,
  emission=false, with both lenses dark. Restoring the original battery and
  switching headlights off kept both dark. Original bulb and battery objects
  were restored; no functional solar/armor behavior is implied.
- Rear tail/brake visual comparison remains pending. Direct debug setup hit
  console errors; a subsequent probe showed both stop-light bindings are
  functions, correcting the initial guess that the setter was unexposed. No
  successful rear-lamp result is claimed from that attempt.
- The user gave positive informal gameplay feedback after trying the current
  open build, then was given a short manual rear-lamp check. That feedback is
  distinct from the instrumented captures and does not certify the new export.

The user subsequently completed the requested manual rear-light check, reported
that it all looked okay, and supplied a rear-view image identifying the
ivory/orange armored variant (`Base.NWBlockCamperIvoryArmored`). Record this as
user-reported acceptance of the requested tail/brake comparison on that variant
in the pre-wheel-revision build. The single still identifies the tested vehicle;
it does not independently demonstrate the change between brake states. No repeat
manual check is required for that recorded result.

The first-run helpers and Tour preference backups are listed in
`.local/motorhome-focus-20261025/session.json`. At this record's writing, the
Tour game remains open for the user's manual check; final preference restoration,
helper cleanup and revised-wheel native restart are still pending. The live Tour
payload has not been replaced during manual gameplay. Deck and production remain
untouched. The approved payload is available separately in the disabled main Mac
preview after checksum sync; enabled-mod lists are unchanged.

## Run28 — approved wheel export and final cleanup

The user authorized autonomous tests while away for about an hour, asked this
chat to take priority over another focus-taking session, and then set model
refinement ahead of further mechanics after this test pass. A coordination
message was sent to the other active chat; no acknowledgment is assumed.
A one-hour `caffeinate -di` assertion and a user-activity assertion bounded to
the same deadline keep the display/system awake without changing lock or
authentication preferences. Both expire automatically.

Fresh disposable `RVInteriorRepair_CompactCamper_20261025_Run28` clones the
normally saved Run27. Its Tour common/42 snapshot matched `cf596ab` before
launch. All four persisted tagged campers loaded with the revised wheel assets,
35 native parts, four wheels, two passenger slots, battery, rear door and cargo.
The startup direct-seat smoke check passed again; the following controls are
separate ordinary native walking/door-entry and keyboard `E` exit checks.

| Variant | Ordinary entry/exit | Drive samples | Observed km/h range | Final km/h |
| --- | --- | ---: | ---: | ---: |
| Ivory | pass / pass | 139 | −12.4 to +10.3 | 0 |
| Forest | pass / pass | 59 | −27.1 to +14.5 | 0 |
| Ivory armored | pass / pass | 59 | −26.7 to +21.8 | 0 |
| Forest armored | pass / pass | 59 | −9.0 to +16.8 | 0 |

Every drive capture observed forward, backward and brake inputs, a seated local
driver, and released console text focus. Recessed wheels and the revised arches
rendered on all four. These are short test routes, not speed, load or obstacle
collision certifications. The ivory test route briefly reached a fence while
reversing; that contact is not wheel-clearance evidence.

Read-only native wheel-field samples on ivory base and forest armored reached
both −0.89999998 and +0.89999998 radians on the front wheels during ordinary
keyboard steering; the vehicles changed course. Sampling on the other two did
not complete: an extra console-only event logger hit debug-console event lookup
errors. The first logger also hit an expected missing-current-vehicle error
when the player exited before expiry. Those diagnostic attempts do not establish
a shipping fault or native acceptance for the unmeasured variants. The bounded
traces were removed/expired, and normal application shutdown removes all session
callbacks. Full native steering/suspension collision clearance remains open.

Drive samples report native suspension lengths approximately 0.107–0.170 m.
These are observed lengths on short routes, not compression relative to an
established rest pose or maximum travel; they do not certify the authored
0/0.06/0.12 m compression envelope.

The user's ivory armored headlight feedback was explicitly in daylight. The
previous forest armored night/bulb/battery checks remain the separate night
evidence; no additional night result is inferred from the user's still.

Evidence stays under `.local/motorhome-focus-20261025/`:
`console-run27-final.txt`, `console-run28-final.txt`, `drive-summary-run28.json`,
`session-run28.json` and `cleanup-run28.json`. Run28 saved and closed normally.
Both temporary helpers were removed, and original `options.ini`/`latestSave.ini`
were restored byte-for-byte against the original recorded SHA-256 values. Exact
Tour payload file sets and hashes match canonical common/42 (422 and 3 files).
The main Mac preview was already checksum-synced to this payload and remains
disabled. Enabled-mod lists, production saves, Workshop references and Deck were
not changed by this test pass. Next work is visual model refinement in a separate
Blender review; further mechanics are deferred.
