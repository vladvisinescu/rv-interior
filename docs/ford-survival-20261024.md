# Ford survival additions — 2026-10-24

The Ford remains fixed to its custom 3×13 interior. A single-cell dark table
(`furniture_tables_high_01_16`) and west-facing military HAM radio
(`appliances_com_01_11`) occupy C11, beside the C12–C13 wardrobe. B2–B13 stays
clear. The radio tile's native `CustomItem=Base.HamRadio2` initializes its native
IsoRadio device data; there is no shipping initialization callback or new mod
dependency. Its tabletop surface offset is −4 on the table's height of 30.

## Supplies

The previously empty A5 steel floor cabinet is the dry pantry. Its 44 native
items weigh 46.8/50, leaving space to withdraw and return them:

- Four each: pasta, macaroni, canned bolognese, tinned beans, tuna and corned beef.
- Three each: dried kidney beans, black beans and lentils.
- One each: olive oil, vegetable oil, salt, pepper and can opener.
- Six bouillon cubes.

The C4 wooden crate is the emergency kit, initially containing 16 items:

- One military ALICE backpack with 23 items inside its native 28-capacity bag.
- One fire extinguisher, two handheld flashlights and 12 spare batteries.

The backpack contains two filled water bottles, two corned-beef cans, two tuna
cans, a can opener, six bandages, disinfectant, painkillers, a flashlight, four
batteries, a lighter, matches and a crowbar. Nested water bottles are filled with
water using the same native fluid API as the kitchen kit. Both the bag and its
outer crate remain within their native capacities. No capacities are overridden.

These use the existing server/SP first-loot and durable once-only claims. Exact
native object coordinates/sprites distinguish pantry, kitchen and emergency
roles. Player cargo and already-looted containers are not replaced or topped up.
The packing loop is bounded and checks the backpack's native capacity before
adding each item. Missing definitions/overflow use the existing diagnostic log.

The HAM radio retains vanilla battery behavior; its new-map battery may be
empty, and spare batteries are supplied. It does not use the trailer generator.
Transmission uses the interior's remote map coordinates, so exterior-relative
multiplayer communication range is not claimed by this furniture addition.

## Verification

Host specs cover complete nested kits, native pantry weights, capacity bounds,
independent physical targets and durable non-refill. The independent map decoder
checks radio/table placement and clear B-column passage across all 25 rooms.
Native Mac Build 42.21 acceptance passed in disposable Run19: normal pantry and
emergency-crate transfers, the fully packed backpack's normal take/return,
filled nested water bottles, and clear bedside passage. The bag contents weigh
9.6/28. A spare battery was installed through ISDeviceBatteryAction and the
native radio switched on/off through ISRadioAction. The fresh authored Ford
room 2 independently initialized the same IsoRadio and −4 surface offset.

After a full process exit/restart, all 23 container inventories (including nested
bag contents) matched their recorded counts; the radio retained its channel and
battery charge. Total capacity remains 975. The test consumed one of C4's 12
loose batteries for the radio, so the inspection world has 11 loose batteries
there, four inside the backpack, and one installed. Earlier stocks were preserved.
Selected evidence is in `ford-survival-native-20261024.txt`.

The first shared-room test incorrectly counted sofa sections as bedding; its
assertion was narrowed to actual bedding sprites and the corrected checks passed.
The abandoned first runner later hit its bounded timeout while waiting for its
original callback. It was stopped; the independent full restart check passed.
These were fixture issues, not shipping changes. Dedicated-server, Deck runtime
and exterior-relative radio transmission are not certified by these SP checks.

![Finished Ford](images/ford-survival-final-20261024.png)

## Preview deployment

`./scripts/sync-previews.sh` passed with 46 Lua files, 14 translation tables,
14 Lua specs and five Python specs. Both common/42 payloads match checksums in
the isolated Mac preview and exact Deck Proton destination. Mac default remains
disabled and Deck default remains enabled; neither list changed, and deployment
launched no game. Deck/controller runtime and independent-client MP are separate
from the isolated Mac SP results.
