# Six-crate Step-Van revision — 2026-10-24

The Complete Repair home's C side is now a continuous row of six unstacked
native wooden crates at C1–C6, followed by the blue bed at C7–C8 and overhead
medicine cabinet. This replaces the former C3 three-crate stack, C4 steel floor
cabinet/overhead cupboard and C6 crate. Each crate has native capacity 60 and
zero stack render offset; no custom capacity is applied.

B1 is now the arrival tile and light-switch position. The whole B aisle stays
clear. The reserved generator remains at its previous absolute coordinates:
first entry changes from 26374,13825 to 26373,13825, with generator offset changing
from 0,9 to 1,9. Room/building identities, floor origins, the 25-slot grid and
vehicle assignments remain intact. The separate shared Chevy and SWAT pools,
Ford trailer and other A-side fixtures are unchanged.

## Supplies

All original starter-kit items remain, distributed into themed crates. The
source still uses bounded native first-loot events with durable per-role grants;
there is no refill loop or saved-world migration. New items use verified native
IDs, including full water bottles and two full 10 L water buckets in the kitchen
crate. Cleaning's two empty buckets remain empty and separate.

| Cell | Role | Outer item count | Expected native weight /60 |
| --- | --- | ---: | ---: |
| C1 | Tools, vehicle/mechanical/welding/garden gear, two propane tanks | 35 | 59.7 |
| C2 | 20 nail boxes, seven screw boxes, hammer, saw/blades, wood glue | 33 | 59.5 |
| C3 | 24 beginner skill books, 14 second volumes, 41 useful magazines | 79 | 58.5 |
| C4 | Dry/canned pantry, oils, seasonings, rice/flour/coffee/sugar | 72 | 58.4 |
| C5 | 20 bowls, four pots/four pans, utensils/preservation supplies and water | 55 | 59.8 |
| C6 | Original packed ALICE bag plus camping, first aid, food and emergency gear | 85 | 59.3 |

The 21-item backpack remains intact; its contents contribute full weight to the
crate. Each crate keeps headroom for ordinary native item returns. Total storage
is 695 across 16 compartments, including the fridge's two cold compartments.
The water dispenser's native fluid storage is additional.

## Checks

The independent authored-map decoder checks all 25 rooms, six separate crate
footprints, B1 light/landing and full B aisle, bed/medicine positions, intact
roofs/perimeters and generator tile. Profile regression independently checks the
unchanged absolute generator coordinate and persisted instance/cargo data. The
supply regression checks original item preservation, useful crate fill levels,
full water buckets/bottles, durable grants and rejection of retired stacked or
steel-cabinet targets. Complete host validation passes: 46 Lua files,
14 translation dictionaries, 14 Lua specs and 6 Python specs; upstream verified.

## Native acceptance

Mac single-player checks use disposable
`RVInteriorRepair_StepVanCrates_20261024_Run24`, cloned from the previous Run22
inspection world after a normal save. Run22 remains unchanged. Fresh authored
room 25 was simulated by resetting only its two cached chunk files and six
starter-role claims in the new disposable clone. Its six crates spawned all
new kits at the native weights listed above, with no missing items or overflow.
The room has 16 native compartments / 695 capacity.

The occupied room 11 test fixture detached all six old containers' inventories
before any object removal. Recursive before/after comparisons and native item
references verified preservation of all 178 existing outer items, including the
21-item packed backpack. It then distributed those items into the six flat
crates and added only positive deficits from the new starter-kit counts. This
fixture updates the disposable inspection world only; it is not a shipping
saved-world migration or refill mechanism.

Normal timed take/return actions passed for all 16 compartments, including each
near-full crate, both cold compartments, overhead medicine, wardrobe halves and
the packed backpack. Native B1-to-B8 walking passed. All item/fluid snapshots and
player cargo matched after the interactions. The radio passed native on/off
and restored its previous state, battery and 93200 channel.

Two fixture corrections were necessary: copied room 25 carried old starter
claims despite its fresh chunk reset; moving the existing switch removed it
from the native room's light-switch collection and required re-registration.
The first-process evidence retains both intermediate assertions and the later
passing checks. Neither fixture workaround ships in the mod.

A full process restart preserved all 16 recursive inventory/fluid snapshots,
normal container access, room ownership and radio battery/channel/on state.
Rest on the C7–C8 bed passed. Two actual native rear re-entries landed at B1
(26373.5,13945.5 in room 11); intervening exit checks preserved vehicle parts,
cargo, battery charge and interior assignment. The final native suite passed. [Native evidence](stepvan-crates-native-20261024.txt) and
[initial arrangement screenshot](stepvan-crates-in-place-20261024.png).

## Deployment

The standard isolated Mac preview passed checksum parity and remains disabled
in its default mod list. The separate Tour snapshot is used for native checks.
The initial Steam Deck SSH connection timed out. After the user confirmed
the Deck was online on 2026-10-25, `sync-previews.sh --deck` succeeded:
both exact Proton common/ and 42/ destinations passed checksum parity. The
Deck preview was already enabled; no configuration changed or game launched. Enabled-mod lists and the normal
game are untouched. Native checks
here cover Mac single-player; multiplayer, controller and Deck runtime checks
remain separate.

Temporary test Lua files were removed by restoring exact common/ and 42/
source snapshots to the Tour. Temporary sandbox options were restored. The
verified Run24 is reopened for inspection; the existing awake/display assertion
remains scheduled until 02:00 Madrid on 2026-10-25.

The clean source snapshot reopened Run24 successfully and was left paused,
with the console hidden. Original latest-save preference and options were
restored after loading. [Final clean screenshot](stepvan-crates-clean-20261024.png).
