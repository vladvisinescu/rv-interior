# Ford workshop home — 2026-10-24

Development prototype for the enclosed `Base.FordTranscontinentalTrailer`.
The user chose the upstream semi living-quarters variant as the starting point,
requested a kitchen and workshop in the expanded 3×13 space, a fixed variant,
and no chairs. No seating is included.

## Layout

The 39 floor tiles use the right-side aisle at C1–C11, then the clear passage
at B11–B13 between the bed and wardrobe. The north-facing bed remains at
A12–A13, TV/table at A11, and east-facing popsicle freezer at A1–A2.
The pottery bench is retired: a native water dispenser occupies A10 and B10
is clear. The two-tile oak wardrobe occupies C12–C13, facing west toward the
bedside passage. Both military cabinets retain their south-facing positions
across A3–B3; the kitchen is unchanged. No seating or workbench is included.

Cell labels use columns A–C and rows 1–13, matching the user's planning image.

| Cells | Furniture |
| --- | --- |
| A1–A2 | Lengthwise popsicle freezer, facing east |
| C1 | Entry and reachable north-wall light switch |
| A3–B3 | Two military armory cabinets, both facing south |
| A4–B4 | Five loose propane tanks; C4 side aisle remains clear |
| A5 | Fridge/freezer; clear front at B5 |
| A6 | Electric oven and overhead cupboard |
| A7 | Sink/storage counter and overhead cupboard |
| A8 | Microwave/preparation counter with cookware, 20 bowls and six filled water bottles |
| A9 | Tools below, nails in the middle, books and magazines together on top |
| B9 | Three-high crate stack moved from A12 |
| A10 | Native water dispenser and wall medicine cabinet, facing east |
| B10–B13 | Clear service/bedside passage |
| A11 | TV on storage table, facing south |
| A12–A13 | Good bed, rotated 180° to face north |
| C12–C13 | Two-tile oak wardrobe, facing west |

The six crates retain their native capacities of 60 each. Three floating
cupboards remain above the kitchen. All wardrobe-container sprites in the
installed vanilla tile definitions have capacity 25 per tile; the matching
west-facing oak pair `furniture_storage_02_21/20` provides 50 total. Native
storage capacity is now 920 across 23 compartments, including the medicine cabinet. The dispenser's native
15-litre fluid capacity is separate from inventory capacity; starting fill is
the engine's normal random amount. No capacities or water rules are overridden.
See [the supplies record](ford-supplies-20261024.md) for the combined reading
crate, medicine, wardrobe, kitchen, optional Marz armory and loose propane.
The sink retains native water behavior; unlimited water and roof collection
are not included.

The adjacent A9/B9 stacks have no tile overlap. Retiring the bench opens B10
and improves access from that side. B8 and B10 remain clear for crate access.

## Native map and fixed selection

`tools/ford-interior/layout.json` is the furniture source.
`scripts/build-ford-interior.py` builds one native B42.21 LOTH/LOTP cell at
100,54 with 25 independent room/building definitions, plus eight empty black
neighbor cells covering its boundaries. All 25 have the same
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

The standard validator passes: 45 Lua files, 14 translation dictionaries,
13 Lua specs and three Python specs. It checks upstream and converted-map
checksums, reproducible Ford assets, Lua syntax/translations and the focused
host suite. The binary map
spec independently decodes all 25 rooms, checks their separate buildings,
floor/roof coverage, boundaries, paired bed/wardrobe/freezer tiles, crate stacks,
overhead storage, clear fixture fronts, the side and bedside passages, and absence of seating/workbench.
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


## Wardrobe and water dispenser revision

Fresh disposable world `RVInteriorRepair_FordWorkshop_20261024_Run7`, isolated
Build 42.21.0 Mac single player. Native tile definitions confirm the west-facing
oak wardrobe pair and east-facing dispenser. Every installed vanilla wardrobe
container has capacity 25 per tile; this pair provides 50 in the requested two
cells. The dispenser is the native `WaterDispenser` entity with a 15-litre bottle
and normal finite, randomized starting water. No pottery bench remains.

Native results are retained in `ford-wardrobe-water-native-20261024.txt`:

- All 25 rooms remain separate, roofed 39-tile interiors. The loaded room has
  22 inventory compartments with total capacity 910, plus the water bottle.
- Timed walking reaches C11 and B13 through the clear bedside passage. Both
  wardrobe halves, all six crates and the TV table pass native walking, loot
  panel discovery, reachability and deposit/withdraw/replace checks.
- Native bottle removal/reinstallation preserves its water. After a full
  process restart, a normal drink with god mode off and thirst enabled consumes
  about one litre and relieves thirst. Initial god-mode drinking only consumed
  a trace, so that alone was not treated as sufficient evidence.
- All nine marked test items and the dispenser water survive process restart.
  Normal exit/re-entry preserves room ownership and exterior cargo. The bed
  passes native Rest with the wardrobe opposite it, and getting up returns to
  the clear bedside floor. Cold storage remains powered and the light works.

The standard validator and `sync-previews.sh --mac` pass. The temporary runner
is removed, clean tour payload checksums match source, and backed-up test
preferences were restored before reopening Run7. The clean testing game is left
open and paused inside the trailer for inspection. No Deck deployment or
default enabled-mod changes were made. These SP furniture checks do not certify
multiplayer, sleep duration, TV viewing or moving tow physics.

![Water dispenser and oak wardrobe](images/ford-wardrobe-water-20261024.png)


## Ideas parked for later

Requested on 2026-10-24; these are not part of the current furniture moves:

- Stock the military cabinets with weapons, ammunition and protective vests.

The dispenser is now included and the pottery bench is retired, following the
subsequent user request. Further additions remain suggestions only until selected.


## Blue bed replacement — 2026-10-24

Replace the fancy north-facing bed with the native blue bed at the same A12–A13
coordinates: `furniture_bedding_01_77` at A12 (`SpriteGridPos=0,0`) and `_76`
at A13 (`0,1`). Both native definitions retain `Facing=N`, `BedType=goodBed`
and the bed flag. The footprint stays one cell wide and two cells long.
The existing binary decoder spec checks these halves in all 25 authored rooms.
No shipping Lua furniture replacement or save migration is added.

The isolated Mac Build 42.21.0 disposable world
`RVInteriorRepair_FordBlueBed_20261024_Run14` clones the stocked Run13 fixture.
A temporary development helper replaces only its two existing bed objects to
preview the map's chosen sprites. After correcting the helper's object
constructor, both halves pass native bed-property and sprite-grid checks,
and the normal Rest action walks to the bed and sits successfully. Getting up
also succeeds. The helper removes its callbacks and is removed from the clean
tour payload afterward. This is a visual/Rest check of the replacement sprites;
the complete inventory/save/reload acceptance above remains the previous revision.

Host validation passes (45 Lua files, 14 translations, 13 Lua specs and three
Python specs), with upstream hashes intact. Mac and Deck payloads are checksum
synchronized without changing enabled-mod lists or launching a Deck game.
Temporary Mac test preferences are restored. The Mac game stays open paused.
Multiplayer was not rerun for this asset-only change.

![Blue bed at A12–A13](images/ford-blue-bed-20261024.png)
