# Nomad bodywork prototype — 27 October 2026

Latest delivery: [combined eight-variant integration, Mac acceptance and Deck sync](motorhome-integrated-20261027.md). The dated prototype results and pending states below describe this earlier checkpoint.

Native part actions and cold persistence have passed for all eight Nomads.
The damage shader still needs visual acceptance. **The canonical Nomad payload
has not been promoted:** its installed predecessor remains `7f1816e`.
This continues [the door-fit checkpoint](motorhome-door-fit-20261027.md) and
COD-114/COD-116 under COD-123 and COD-97; it does not change approved styling.

## Sources and preservation

The editable masters remain the compact and larger `DoorFit_v1.blend` files
identified in the door-fit record. The candidate's 32 fixed/leaf FBX files and
eight self-contact masks are byte-identical to the independently committed
`09fdbba` Run45 certificates. `bodywork_contract.py` additionally compares every
closed-pose face, normal and both UV channels against `7f1816e`, allowing only
the six previously verified clearance adjustments. It remaps the physical
AC/roof contact sample into the fixed partition and checks the unchanged
optical/lamp/material RGB and mirrored contact alpha. No texture memory was added.

`tools/motorhome/stage-bodywork.py` stages the existing eight durable IDs and
24 family-specific clips, retaining physics, skins and native maintenance.
Each vehicle has 37 native parts, adding left/right fixed living-glass bundles.
The fixed cab wings use their own native states and do not move with the opaque
entry doors. Central rear glazing belongs to the rear leaf. The inherited rear
door guard requires removing its pane first; this was checked in the game.

The first Run48 attempt exposed inherited front-door uninstall dependencies on
fixed cab windows. Explicit empty `requireUninstalled` overrides now clear only
those inappropriate dependencies. Ordinary removal/refitting works while the
fixed glazing stays installed. Seven native parser corrupt controls include
this regression; the parser alone does not establish runtime behavior.

## Native lifecycle evidence

Owned disposable world: `RVInteriorRepair_NomadBodywork_20261027_Run48`, cloned
from the already disposable Run45 without modifying it. The verified candidate
is `.local/motorhome-bodywork-20261027/payload-v3` (shader stage `shaders-v4`).

| Check | Native result |
| --- | --- |
| All three doors and six window parts, all eight variants | 192 ordinary actions |
| Locked rejection without a key, normal key opening, closing | 96 ordinary actions |
| Window breakage through native window damage | 48 panes |
| Real new vanilla panes fitted through ordinary mechanics | 48 replacements |
| Mixed absent doors/panes and an open rear door saved | 9 actions |
| Exact cold vehicle snapshots | 8 passes |
| Same saved removed items normally refitted | 9 actions |

The cold snapshots checked item IDs/types/conditions, door states, keys, cargo
IDs/types/conditions and battery charge. Rooms were unassigned: this is **not**
interior-ownership acceptance. Fixture impact is not weapon/collision acceptance.
Mechanics/action/recipe cheats stayed disabled; unlimited fixture carry and
Mechanics 10 were explicit setup. No new crafting recipe or custom parts manual
was added to the Nomads.

The checked receipt is
`.local/motorhome-bodywork-20261027/runtime/native-lifecycle-v3.json`; its payload
manifest SHA-256 is `2560c104f0656d5f7991a6d0ba3b24f1c6ab27e5e1b363f877649df61d4e3cfc`.
It binds the exact staged helper/session hashes and retained raw warm/cold logs.
The checker rejects a substituted warm transcript and verifies original item
identity across cold refitting. Rejected attempt 1 and console experiments
(a truncated long command and a temporary alias error) remain qualified evidence,
not successful native test steps.

## Visual iteration and current ownership

The lifecycle candidate's circular scuffs and weak crack visibility were not
accepted. `payload-v4` / `shaders-v5` replaced circles with continuous irregular
wear and increased crack contrast. All five programs passed actual offscreen
OpenGL checks, but native crack visibility remained weak. Native inspection
confirmed condition values and the expected damage/uninstall matrix cells;
the engine did supply the state. Versions v5/v6 remained historical coverage
experiments. Source-bound inspection then exposed a real removal bug: the front
living panes begin at negative Z, crossing the old assumed cab boundary. The
current boundary lies in the actual gap (−9 compact / −10.62 large). The new
`check-glazing-source.py` verifies 72 anchors and all 16 negative-Z leading edges,
including the armored panes' different inboard positions and six-owner inventory.

`payload-v6` / `shaders-v8` uses one branching fracture centered on each original
pane. The stronger actual OpenGL harness first rejected v7 for sparse coverage;
v8 passes all five programs, individual removal including leading edges/fixed
outer rear panes, lighting/alpha/contact/rust/lamp checks and three corrupt
controls (including restoring the old Z<0 boundary). Native individual removal
then rejected this candidate: the near living pane
and half the windshield disappeared together while the farther living pane stayed.
The cause is now independently verified: **B42 `FileTask_LoadMesh` uses
`MAKE_LEFT_HANDED`, reversing source Z.** Raw Assimp's default coordinates are
insufficient evidence of the live vertex space. The native diagnostic colors
reproduced the reversed grouping. A matrix-upload suspicion was disproved; the
existing `GL_TRUE` upload and row/column selectors were already correct.

Current `payload-v8` / `shaders-v9` recovers source coordinates only for procedural
ownership/wear with `vec3(vertex.x, vertex.y, -vertex.z)`. Rendered geometry,
normals, bone poses and both UVs are unchanged. `check-native-glazing.py` uses the
seven actual B42 FBX flags and verifies 1,024 unique glass corners in 16 fixed/rear
meshes; omitting handedness fails. The strengthened OpenGL harness supplies
native-space probes through the real recovery expression, and rejects a fourth
corrupt control that omits the Z recovery. All five programs pass. In native v8, ordinary right-side bundle removal/refit
on compact Ivory and larger Ivory removes both living panes and the matching
fixed rear corner pane, while the cab and moving rear pane remain present.
The same original item IDs return to the parts. All eight retained their exact
cold baselines before the visual sweep, then received moderate/severe fixture
conditions and front/rear-side inspection. Living/rear fractures are readable;
**cab fracture contrast remains pending**, so this is not final visual acceptance.
The temporary color stage is diagnostic evidence only.

The final zero-heading request did not yield the intended changed view. Euler
X/Z getters can encode a reversed yaw; future parked-fixture helper source now
uses explicit `setAngles(0, degrees, 0)`. That correction is not yet native
rechecked. Heading logs describe requested views, not numeric pose acceptance.
The final v8 log contains no owned-helper failures. Earlier v6 diagnostic errors
(a missing temporary reflection function and a malformed refit command) are
retained under `runtime/attempt-5`; a later short refit consumed the same item.

Portable logs, manifest/hash receipts, importer flags, checks and cleanup are in
`docs/evidence/motorhome-bodywork-20261027/`. Progress screenshots are deliberately
excluded from Git. Full host validation passed 51 Lua files, 16 translations,
21 Lua specs and 27 Python specs; this does not close the native gates.

Tour ownership was explicitly handed over by “Research Cortado upgrades”. Live
Blender was preserved. **Run48 normally saved/quit and exact fresh Tour restoration
passed:** 568 common files, three version files, original options/latestSave,
helper removed and enabled lists unchanged. The disposable save and raw backups
remain. The Cortado chat now owns Tour exclusively for its Run50 regression;
coordinate a fresh handoff before another Nomad launch. No Deck was contacted.
No canonical Nomad asset was changed, so there was no preview sync.

## Next checkpoint

Finish cab damage readability and the parked-facing fixture correction before
promoting assemblies and updating the installed host manifest/contracts.
Then validate, sync with `--mac` only, and commit/push the scoped iteration.
Driver/entry interruptions, driving/suspension, night/light/battery cases,
measured frame cost, physical controller and independent MP remain separate gates.

The new original room plans are staged separately under
`tools/motorhome/interiors/`: 3×5 compact and 3×8 larger, with full sleeping
footprints, clear central aisles, red lamps and shag rugs. Stage
`.local/motorhome-interiors-20261027/stage-v4` contains two new 25-room pools,
54 native map files and exact registrations for these eight IDs. Binary/footprint
and repeat-boot/remap checks pass. No installed map or existing allocated room
was changed. Native walking, sleeping, storage, emitted red light, power, return,
independent ownership and cold persistence still need their own disposable trial.
