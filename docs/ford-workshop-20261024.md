# Ford workshop home — 2026-10-24

Development prototype for the enclosed `Base.FordTranscontinentalTrailer`.
The user chose the upstream semi living-quarters variant as the starting point,
requested a kitchen and workshop in the expanded 3×13 space, a fixed variant,
and no chairs. No seating is included.

## Layout

The 39 floor tiles retain a continuous right-side aisle (column C). The latest
requested revision puts the north-facing bed at A12–A13, the TV/table at A11,
and the east-facing lengthwise popsicle freezer at A1–A2. The old A11 tool
cabinet and overhead cupboard are removed. Both military cabinets retain their
south-facing positions across A3–B3. The kitchen is unchanged.

Cell labels use columns A–C and rows 1–13, matching the user's planning image.

| Cells | Furniture |
| --- | --- |
| A1–A2 | Lengthwise popsicle freezer, facing east |
| C1 | Entry and reachable north-wall light switch |
| A3–B3 | Two military armory cabinets, both facing south |
| A4–B4 | Clear cabinet service floor |
| A5 | Fridge/freezer; clear front at B5 |
| A6 | Electric oven and overhead cupboard |
| A7 | Sink/storage counter and overhead cupboard |
| A8 | Microwave/preparation/storage counter and overhead cupboard |
| A9 | Existing three-high wall crate stack |
| B9 | Three-high crate stack moved from A12 |
| A10–B10 | Transverse pottery workbench |
| A11 | TV on storage table, facing south |
| A12–A13 | Good bed, rotated 180° to face north |

The pottery workbench uses vanilla `crafted_01_70/71`, registered by
`Base.Pottery_Bench`. The six crates retain their native capacities of 60 each.
Three floating cupboards remain above the kitchen. Native total capacity is
860 across 20 compartments after removing the 20-capacity tool cabinet and
50-capacity overhead cupboard from A11. The military cabinets contribute 50
each; both popsicle freezer halves retain capacity 30. No native capacities
are modified. The sink uses native water behavior; unlimited water and roof
collection are not part of this change.

The adjacent A9/B9 stacks have no tile overlap, but leave A9 without a free
cardinal neighbor. Native checks confirm all three A9 crates remain reachable
diagonally from B8, appear in the normal loot panel, and support item transfers.
B8 must remain clear for this arrangement.

## Native map and fixed selection

`tools/ford-interior/layout.json` is the furniture source.
`scripts/build-ford-interior.py` builds one native B42.21 LOTH/LOTP cell at
100,54 with 25 independent room/building definitions. All 25 have the same
furnishing. The first entry is 25606,13825,0, with the existing 60-tile grid.
The service-generator offset remains 0,14,0, outside the room.

The Ford now has its own canonical room pool. Other semis keep their existing
pool and furniture. Original converted map files and upstream remain unchanged;
the authored cell has a separate checksum manifest, and reconversion rebuilds
it from its source. No runtime furniture callbacks, furniture respawning, or
Java runtime components are added.

This is a fresh-world development choice. Existing Ford room numbers would now
resolve into the new pool; migration of previously allocated Ford rooms has not
been implemented or certified. Existing save files were not rewritten.

## Host verification

The standard validator passes: 43 Lua files, 14 translation dictionaries,
11 Lua specs and three Python specs. It checks upstream and converted-map
checksums, reproducible Ford assets, Lua syntax/translations and the focused
host suite. The binary map
spec independently decodes all 25 rooms, checks their separate buildings,
floor/roof coverage, boundaries, paired bed/bench/freezer tiles, crate stacks,
overhead storage, clear fixture fronts, the side aisle and absence of seating.
Server specs check guarded Ford allocation, repeated entry and distinct
allocation for another trailer. These checks do not certify native
multiplayer.

## Earlier layout: isolated native acceptance

Before the voice-requested bedroom/armory revision: Build 42.21.0, isolated Mac
single player, disposable world
`RVInteriorRepair_FordWorkshop_20261024_Run4`. The temporary Lua runner used
native timed walking and inventory transfer actions; it is excluded from Git
and removed from the test snapshot. Selected output is retained in
`ford-workshop-native-20261024.txt`.

- All 25 native room definitions have distinct IDs and 39-tile areas. The loaded
  room has enclosed floors, a roof, the matching bed and pottery-bench halves,
  two military cabinets, six independent crates, four overhead cupboards,
  fridge/freezer, two popsicle freezer halves, sink, oven and microwave.
- The full right-side aisle is walkable. All 22 compartments pass native walking,
  deposit, withdrawal and replacement. Crate object indices distinguish the
  three levels: the engine normalizes their sprite names after loading, so a
  sprite-only probe would incorrectly recheck one crate.
- Both pottery halves resolve to the native `Pottery_Bench` entity. The fridge
  and all three freezer compartments report power and temperature 0.2. The sink
  reports native water availability. No unlimited-water override is installed.
- A parked tractor battery fixture supplies 65% charge through the native tow
  relationship; the existing service generator reports 6.5 fuel, active and
  hidden. This controls power for the furnishing test; it does not certify
  moving tow physics. Fresh debug-spawned physical hitch joints detached during
  setup, so that broader vehicle test is not claimed.
- A full process quit/restart preserves the same allocated room and one marked
  test item in every compartment. All 22 remain reachable. Normal guarded
  exit and re-entry preserve trailer ownership and the exterior bandage cargo.
- The native room switch successfully activates the lights. Native bed context
  actions are present; Rest works at the aisle end of the bed, and getting up
  returns to the open aisle. Actual sleep duration, crafting recipes,
  multiplayer, controller navigation and Deck
  rendering have not been certified by this run.

![Earlier transverse-bed layout](images/ford-workshop-20261024.png)

## Earlier layout: deployment

A further full-process reload with the temporary runner removed keeps the lit
room and furniture. The native pottery context menu opens the crafting window;
its workstation requirement is green. No debug force-craft action was used.
See `images/ford-pottery-controls-20261024.png`.

`./scripts/sync-previews.sh --mac` passes all host checks and checksum-verifies
both payloads in the main isolated Mac sandbox. The separate Ford tour snapshot
also matches the clean `common/` and `42/` payloads, with the temporary probe
absent. The test app is closed. Backed-up `options.ini` and `latestSave.ini` were
restored byte-for-byte. Existing enabled-mod lists, third-party mod copies,
production saves and upstream files were not changed. The default Mac preview
remains disabled. This major prototype was not deployed to Deck.


## Voice revision: lengthwise bed and armory divider

The previous voice-layout native run used fresh disposable world
`RVInteriorRepair_FordWorkshop_20261024_Run5`. Installed vanilla definitions
confirm the paired south-facing bed tiles (`furniture_bedding_01_1/0`),
south-facing military lockers (`location_military_generic_01_22`), south-facing
TV/table sprites and north-wall light-switch sprite. The binary regression spec
checked those coordinates in all 25 rooms, the clear B2 bedroom service square,
clear A4/B4 armory fronts, the unblocked C aisle and unchanged workshop/storage.

Native checks verify the requested cell coordinates, 39 enclosed floor/roof
tiles, 22 native compartments and unchanged 930 total capacity. Both moved
military cabinets and the TV table pass timed walking and deposit/withdraw/replace
checks. A full process restart preserves the room and their three marked test
items. Normal exit/re-entry preserves the room allocation and exterior cargo.
The rotated bed passes native Rest pathfinding; getting up returns to the clear
bedroom floor. Room lighting remains active after reload; cold storage remains
powered. Selected output is in `ford-bedroom-armory-native-20261024.txt`.

The temporary test runner is removed, both tour payloads match the clean source,
and the backed-up test preferences are restored byte-for-byte after closing the
test app. `./scripts/sync-previews.sh --mac` passes validation and verifies the
main isolated Mac preview too. Deck and multiplayer remain untested for this
revision; no Deck deployment or enabled-mod changes were made.

![Lengthwise bed and south-facing armory divider](images/ford-bedroom-armory-20261024.png)


## Bed/freezer swap and storage revision

Fresh disposable world `RVInteriorRepair_FordWorkshop_20261024_Run6`, native
Build 42.21.0 single player. The installed vanilla definitions provide matching
north-facing bed halves `furniture_bedding_01_69/68` and east-facing popsicle
freezer halves `appliances_refrigeration_01_21/20`; the requested rotations use
those native variants. The binary spec independently checks the new positions
in all 25 rooms, A11 furniture removal and the clear side aisle.

Native results, retained in `ford-bedroom-freezer-native-20261024.txt`:

- All requested positions load correctly; all 25 room definitions are separate.
  The occupied room retains 39 enclosed floor/roof tiles, six crates, two armory
  cabinets, matching bed/bench halves and 20 compartments with capacity 860.
- The entire C aisle is walkable. Both moved freezer halves, all six crates and
  the moved TV table pass native timed deposit/withdraw/replace checks.
- A full process restart preserves the same room and one marked test item in
  each of those nine compartments. All nine appear in the standard loot panel
  after walking into range and pass native `canReachTo`; A9 uses B8 diagonally.
- The north-facing bed at A12–A13 passes native Rest. Getting up returns to
  clear floor beside the bed. Cold storage remains powered at temperature 0.2,
  the light switch remains usable, and normal exit/re-entry preserves ownership
  and exterior cargo. The same parked tow-power fixture supplies 65% battery
  charge; this does not certify moving tow physics.

The temporary runner was removed and tour payload checksum parity verified.
Temporary preferences were restored byte-for-byte before reopening the clean
preview; Run6 is now open and paused with the clean payload.
The main isolated Mac preview also passes `sync-previews.sh --mac`;
its default enabled-mod list is unchanged. No Deck deployment was made.
Multiplayer, actual sleep duration, TV viewing and new crafting recipes were
not tested by this furniture revision.

![Updated bed/freezer layout](images/ford-bedroom-freezer-20261024.png)

![Reversed bed native access](images/ford-reversed-bed-access-20261024.png)


## Ideas parked for later

Requested on 2026-10-24; these are not part of the current furniture moves:

- Stock the military cabinets with weapons, ammunition and protective vests.
- Add one water dispenser.
- Reconsider keeping the pottery bench; explore more useful replacements before changing it.
