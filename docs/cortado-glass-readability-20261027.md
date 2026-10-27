# Cortado glass readability and collision audit — 27 October 2026

Continuation of [Run50](cortado-glazing-handedness-20261027.md), tracked in
[COD-116](https://piurel.atlassian.net/browse/COD-116). The bodywork/manual,
all three equipped/stock pairs and the Run50 correction were already delivered
to the awake Deck before this pass. The user requested continued Cortado work
using KI5 as the reference and explicitly asked to retain the other chat's
Blender scene. This pass made no Blender calls or scene changes.

## Readable cracks

The original radial crack field multiplied angular distance by radius without
dividing by its angular frequency. Its nominal 7.5 mm edge became approximately
1.5 mm wide on the main rays. At gameplay zoom, much of that detail fell between
pixels. The corrected original artwork approximates perpendicular distance,
uses 5 mm main/3 mm branch half-widths, and applies fragment derivative coverage
at their edges. Healthy glass, native condition selectors, removal, coordinates,
light response and all vehicle geometry remain unchanged.

Only the `cortadoCracks` function changes in nine fragment programs; every
vertex program remains byte-identical. The builder's common source and six asset
manifests match the promoted candidate. There are no new runtime callbacks,
damage flags, copied KI5 assets or DAMN dependency.

![Moderate side-window cracks](evidence/cortado-glass-readability-20261027/stock-living-left-50.png)

## Checks and native scope

The existing actual-import/GPU harness passes all nine programs, 125,184
corner/cell removal checks, native matrix isolation, progressive body wear and
lighting/contact/fade controls. It still rejects omitted Z recovery, incorrect
native matrix transpose and the old vehicle-long roof projection.

A new offscreen raster check executes the actual candidate/predecessor crack
functions over a 2.102 × 0.682 m living pane at projected widths 32/48/64/96/128
pixels, two damage levels and eight subpixel phases. Integrated crack coverage
increases 4.8–11.7 times; candidate coverage variation stays below 17% across
the phases. These are raster coverage measurements, not a moving Deck test or
a native FPS/performance claim.

Fresh disposable Mac SP world:
`RVInteriorRepair_CortadoReadability_20261027_Run56`. The prepared snapshot
contains exactly the candidate shader bytes. Thirty-six unique immediate native
pane-state cases pass: grey equipped/stock, all six windows independently at
50/20/0, with the other five at 100. The loops assert actual conditions,
destruction and item presence; they do not represent 36 separately observed
rendered frames. Six observed native views separately verify moderate equipped
windshield/guarded living damage, moderate stock living damage, severe damage on
the opposite stock side, both stock living panes removed, and cracked cab glass
following the ordinary opened door. Other colours share these checked programs;
their appearance/action evidence remains Run47's recorded scope.

Removing both stock living panes exposes clear structural apertures. No filler
blocks the sampled living-window openings: independently removing one pane can
leave the opposite intact dark pane visible behind it. Armour guards still
obscure portions of the equipped window. This explains the earlier ambiguous
dark view without deleting body structure or changing the approved privacy glass.

The action-pad reuse and loaded-slot guards rejected two fixture-selection
attempts. Recovery used the existing factory-only replacement path, which checks
owned fixture markers and refuses crafted fitted items/cargo. Source-world and
crafted vehicles were preserved. No debugger setting was disabled. An initial
menu-only app launch was normally quit before preparation; no world was entered.
The accepted session then normally saved/quit, restored its exact fresh payload,
options/latestSave and enabled lists, removed its helper and verified the source
Run41 save unchanged. No production save or normal game was touched.

[Evidence and hashes](evidence/cortado-glass-readability-20261027/README.md) distinguish
native assertions, selected visual observations, raster results and cleanup.

## Physical collision findings

KI5's [Step-Van](https://steamcommunity.com/sharedfiles/filedetails/?id=3614034284)
is the read-only benchmark. Its installed 42.13 script declares six static
physics boxes and disables chassis collision. Its damage texture states and
separate protection logic do not establish real-time mesh deformation.

All six resolved Cortado native scripts report zero scripted physics shapes and
chassis collision enabled. Their chassis is 2.3368 × 2.25 × 5.45 m, centred at
offset (0,1,0). B42's actual source-Z reversal places the approved front assembly's
forward extent at 3.45745 m; the chassis ends at 2.725 m. Approximately 0.73245 m
of the plough assembly therefore extends beyond that native box. This is a
geometry/native-script comparison, not an observed obstacle collision experiment.

The installed `VehicleScript.LoadPhysicsShape` structure has box/sphere/mesh
dimensions and transforms, but no part slot binding. `toBullet` serializes
script-wide shapes; the inspected `BaseVehicle.updateBulletStats` path updates
wheel/braking/friction parameters rather than a detachable blade hull. This is
bounded API evidence, not a proof that no other supported solution exists.
Blindly extending a shared static box would retain that shape with the plough
removed. No physics or protection change is promoted in this iteration.

[COD-185](https://piurel.atlassian.net/browse/COD-185) now tracks the concrete
Cortado collider/approach/removal investigation, separately from COD-113's eight
Nomad driving checks. Keep permanent chassis contact, removable equipment,
armour protection and visible damage as distinct acceptance claims. Real-time
dented meshes are not a verified KI5 feature or a delivered Cortado feature.

## Reproduction and delivery

```sh
python3 tools/cortado/stage-damage-shaders.py FRESH_SHADER_STAGE
python3 tools/cortado/check-damage-shaders.py FRESH_SHADER_STAGE ACTUAL_NATIVE_POINTS_TSV
python3 tools/cortado/check-crack-readability.py FRESH_SHADER_STAGE PREDECESSOR_SHADER_STAGE
```

The native-point fixture comes from `check-native-glazing.py` with the exact
current mesh hashes. Both OpenGL checks require an offscreen Mac context.
`prepare-glazing-runtime.py --attempt readability` owns the one-shot Run56
snapshot; cleanup refuses replay over a later owner. `accept-readability-runtime.py`
archives the observed scope after cleanup. `install-crack-readability.py` is a
one-shot predecessor-gated promotion that permits only the crack function and
matching manifest hashes; rerunning after installation intentionally fails.

Full host validation and preview checksum receipts are recorded separately.
The final run passes upstream hashes, 51 Lua files, 16 translation tables and
all 48 host specs. Both complete standard Mac/Deck payloads are checksum-synced;
Mac preview remains disabled, Deck preview remains enabled, and neither list
was changed. PZ was verified closed on Deck before transfer and was not launched.
No game launch or enabled-list change is part of deployment. New actual-crash,
plough protection, multiplayer, occupied-room/manual-loot-discovery and physical
Deck/controller acceptance are not claimed here.
