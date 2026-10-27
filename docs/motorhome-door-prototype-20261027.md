# Both Nomad families — native door research checkpoint

The installed, Mac-tested prototype remains [contact shading 7f1816e](motorhome-contact-20261027.md).
This development stage partitions all eight bodies into their fixed shell and
three original rigid leaves. It installs nothing and does not change the editable
masters, live Blender, textures, vehicle scripts or a game profile. COD-114 and
the broader COD-123 acceptance work remain In Progress.

## Protected assembly and actual importer

The [family handoff](motorhome-handoff.md) identifies both preserved shell/cab
masters. Background Blender reads their original hinge empties and groups at
frame 1, then stages the corresponding driver, passenger and rear leaf. It
derives each family's pivots instead of using the Cortado coordinates:

| Family | Driver pivot, native FBX units | Passenger pivot | Rear pivot |
| --- | --- | --- | --- |
| Compact | −11.17, 10.10, −10.77 | 11.17, 10.10, −10.77 | −3.33, 10.60, 27.42 |
| Larger | −11.17, 10.10, −12.7086 | 11.17, 10.10, −12.7086 | −3.33, 10.60, 32.3556 |

Original opening angles are −75° driver, +75° passenger and −80° rear, around
native vertical Y. Each staged rig has `VehicleSkeleton > VehicleRoot >
NWNomad…Hinge` and its own one-second closing clip. The source wraparound
windshield and cowl-mounted mirrors remain fixed; their ownership is not copied
from the Cortado driver door. Rear door glass/barricade furniture follows its
existing rear group. Preserving those groups does not establish correct native
installed/removed window behavior.

An independent checker reads complete pre-door bodies and semantic owners from
immutable Git commit `7f1816e`. All source faces are present exactly once, with
original winding, positions, exact corner normals, UV0 and UV2. Source hinge-pin
coordinates independently check the declared pivots. Six deliberate corruptions
per family reject wrong ownership, omitted surfaces, changed positions/normals
and either UV channel. Exact source arrays are restored into each fresh FBX
after mapping every output corner, avoiding Blender attribute quantization.

The actual bundled B42 importer accepts 32 meshes: eight static bodies and
24 skeletal leaves. All leaves have complete rigid weights, normals, both UVs,
the expected clip/angle and stationary pivot; closing recovers the bind mesh
within 0.000008 native FBX units. Wrong pivots, wrong hinge identity and static
meshes used as leaves are deliberately rejected in each family. Imported vertex
totals across each four-part assembly exactly equal the preceding complete body:
41,530 compact base, 55,065 compact armored, 45,185 larger base and 58,706 larger
armored. Extra part draws/animation cost is not measured.

## New source-fit findings

The surface-overlap screen samples every degree: 76 driver, 76 passenger and
81 rear poses per variant, 1,864 poses in total. All 24 original entry rays are
blocked by their closed leaf, clear through the fixed opaque assembly and clear
of their fully opened leaf. These sparse rays do not measure the whole moving
envelope or actor clearance.

Continuous sweeps additionally find contacts with the inner cab steps and rear
step/threshold during intermediate motion. Source dimensions explain why
endpoint entry rays did not catch them: the compact cab step spans native X
−11.0…−8.8 while the closed driver skin spans −11.025…−10.575, and their vertical
intervals overlap. Its rear step extends to longitudinal 27.5 while the rear skin
occupies 27.07…27.43. The rear threshold reaches vertical 2.075 versus the leaf's
2.0 lower edge. Corresponding longitudinal values scale in the larger family.
Armored rear sweeps also report the taller bumper. These are authored-geometry
findings, not evidence of a game collision or renderer fault.

Hinge-pin/strap, front trim and gasket/seal contacts are also retained in the
reports. Some occur at intended joints or very small mating seams; they have not
been silently excluded or declared harmless. Endpoint moving/fixed owner pairs
and every angle's fixed-owner counts are recorded for review.

Next fit work should isolate internal step/threshold intrusion and hinge-adjacent
returns while preserving exterior dimensions, existing hinge axes, furniture and
measured wheel/arch/roof clearances. Keep each changed owner and bounded deviation
explicit. Re-run complete closed-assembly preservation, sweep and native import
checks after correction.

Preserved contact data still describe the fused closed body. Before native
delivery, verify a per-part/self-contact bake that cannot leave a door's shadow
on the body after opening. Native part/window bindings, ordinary locks/keys,
Open/Close/entry/exit, missing parts, cab enclosure and save/full-process reload
also remain required. No game was launched for this stage; an embedded take is
not shipped animation or runtime acceptance.

## Reproduction and retained evidence

Stages: `.local/motorhome-doors-20261027/{compact,large}-v1/`. They retain all
32 FBXs and complete source-face/owner manifests. Checked-in
`docs/evidence/motorhome-doors-20261027/` retains source/staged hashes, independent
assembly receipts, complete sweeps and actual bundled-import logs. The small
hash summary omits repeated owner labels; full local stages and the immutable
baseline remain the reproducible source.

Run background Blender with the family master and `stage-native-doors.py --
FRESH_STAGE`; then `check-door-stage.py STAGE --negative-controls`, background
factory `measure-door-stage.py -- STAGE`, and `check-native-doors.py
REPORT_DIRECTORY COMPACT_STAGE LARGER_STAGE`. Generated Java classes stay ignored.
These commands never install a preview or alter mod lists.

Full repository validation passes upstream hashes, 50 parsed Lua files, 15
translation tables, 20 Lua and 23 Python host specs. New development tools also
pass their staged preservation/native/negative checks above. No payload changed,
so this research checkpoint requires no additional game deployment.
