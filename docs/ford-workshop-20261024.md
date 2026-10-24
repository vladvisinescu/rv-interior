# Ford workshop home — 2026-10-24

Development prototype for the enclosed `Base.FordTranscontinentalTrailer`.
The user chose the upstream semi living-quarters variant as the starting point,
requested a kitchen and workshop in the expanded 3×13 space, a fixed variant,
and no chairs. No seating is included.

## Layout

The 39 floor tiles use C1–C3 at the entry, then the clear B2–B13 passage.
The north-facing blue bed stays at A12–A13, with the TV/table at A11 and the
east-facing lengthwise popsicle freezer at A3–A4 with the medicine cabinet
above A3. The fridge occupies A8; its former wall cupboard moves to A5,
with a matching steel floor cabinet below it.
The two military cabinets face south across A1–B1. The kitchen uses steel
floor cabinets and matching floating cupboards. A10 has the native water dispenser; the west-facing oak wardrobe occupies C12–C13.
B9 is clear and four single wooden crates occupy C4–C7. No seating or workbench
is included.

Cell labels use columns A–C and rows 1–13, matching the user's planning image.

| Cells | Furniture |
| --- | --- |
| A1–B1 | Two military armory cabinets, both facing south |
| C1 | Entry and reachable north-wall light switch |
| A3–A4 | Lengthwise popsicle freezer, facing east; medicine cabinet above A3 |
| B4 | Five loose propane tanks, clear of the freezer and passable on foot |
| C4–C7 | Four single wooden crates, 60 capacity each |
| A5 | Steel floor cabinet and relocated wall cupboard containing cookware, 20 bowls and six filled water bottles |
| A6 | Electric oven and steel overhead cupboard |
| A7 | Sink/steel storage counter and steel overhead cupboard |
| A8 | Fridge/freezer; no wall cupboard intersects its tall artwork |
| A9 | Tools below, nails in the middle, books and magazines together on top |
| B9 | Empty floor; all three old crates removed |
| A10 | Native water dispenser, facing east |
| B2–B13 | Clear service/bedside passage |
| A11 | TV on storage table, facing south |
| A12–A13 | Good bed, rotated 180° to face north |
| C12–C13 | Two-tile oak wardrobe, facing west |

The seven wooden crates retain their native capacities of 60 each. Three steel
floating cupboards remain above the kitchen; the microwave and its lower
counter are removed. All wardrobe-container sprites in the
installed vanilla tile definitions have capacity 25 per tile; the matching
west-facing oak pair `furniture_storage_02_21/20` provides 50 total. Native
storage capacity is now 975 across 23 compartments, including the medicine cabinet. The dispenser's native
15-litre fluid capacity is separate from inventory capacity; starting fill is
the engine's normal random amount. No capacities or water rules are overridden.
See [the supplies record](ford-supplies-20261024.md) for the combined reading
crate, medicine, wardrobe, kitchen, optional Marz armory and loose propane.
The sink retains native water behavior; unlimited water and roof collection
are not included.

The A9 stack is accessible from the cleared B9 floor. The C4–C7 crates face
the clear B passage; no furniture occupies that passage. Native military crates
hold only 50 in this build, so the user chose wooden crates with their native 60
capacity instead. No custom capacity override is introduced.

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
overhead storage, clear fixture fronts, the entry and B-column passages, and absence of seating/workbench.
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

The requested armory stock was subsequently implemented; see the supplies
record. The dispenser is included and the pottery bench is retired. Further
additions remain suggestions only until selected.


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


## Front armory, steel kitchen and C4–C7 storage revision

The current authored layout moves the two south-facing military lockers to
A1–B1 and the east-facing popsicle pair to A3–A4, directly adjoining the fridge
at A5. All three empty B9 crates are removed. C4–C7 receives four single native
wooden crates; the user chose their 60 capacity over the military crate's native
50. B2–B13 stays clear, connected to the C1 entry through C2–C3. Five loose
propane tanks now occupy B4 so none sit beneath the A4 freezer half.

The lower kitchen counters use east-facing steel `fixtures_counters_01_35`,
with three matching floating steel cupboards `_31`. The microwave uses the
native chrome east-facing `appliances_cooking_01_29` asset; its native surface
offset is 1, matching the counters' height of 35 and its own offset surface 34.
No capacities, transfer rules, or appliance behaviors are overridden. Storage
is 980 across 24 native compartments. Starter-stock targets follow the moved
armories and steel preparation counter; contents and once-only rules are unchanged.

The binary decoder verifies these placements and clear passages across all 25
rooms. Host validation passes (45 Lua files, 14 translation tables, 13 Lua and
three Python specs), with reproducible native map assets and intact upstream
hashes. Native acceptance uses disposable Mac Build 42.21.0 world
`RVInteriorRepair_FordSteelLayout_20261024_Run16`, with this new clone's Ford
chunks reset so the native loader reads the authored map directly. The previous
test worlds and gameplay saves are untouched. No shipping furniture-replacement
callback or migration is added.

Native acceptance passed for all 14 changed compartments using the normal loot
interface and timed withdrawal/deposit actions. After a full process restart,
all 14 retain their exact item types/counts and remain accessible. Both entry
and the B-column passage are walkable; B9 is empty. The native microwave is
powered, faces east and has render offset 1. All six loaded armory presets and
the kitchen supplies remain intact, and the bed's normal Rest action succeeds
after reload. Storage totals 980 across 24 compartments, including seven wooden
crates and five steel cabinets. Selected native evidence is in
[the Run16 log](ford-steel-layout-native-20261024.txt).

Final host validation and checksum deployment to the Mac preview and known Deck
Proton destination pass. Enabled-mod lists are unchanged; no Deck game was
launched. The temporary helper is removed, the clean tour payload matches source,
and both backed-up test preference files are restored byte-for-byte. The Mac
game is left open and paused inside Run16. These are SP checks; multiplayer and
Deck runtime were not rerun for this layout revision.

![Final steel kitchen and freezer beside fridge](images/ford-steel-layout-final-20261024.png)


## Fridge relocation and medicine cupboard — 2026-10-24

The medicine cupboard moves from A10 to the wall above A3's popsicle freezer
half. Remove the A8 microwave and lower steel counter and move the two-compartment
fridge from A5 into A8. The retained wall cupboard moves to A5 to avoid overlap
with the fridge's tall artwork, with a newly requested matching steel floor
cabinet below it. The kitchen starter kit now targets the A5 upper cupboard;
the medicine kit targets A3. Native capacities remain unchanged, totaling 975
across 23 compartments. Suggested additions remain unapplied.

The binary map spec checks these placements across all 25 rooms. The supply spec
checks the new physical targets, once-only grants, and refusal to stock the old
counter or old medicine position. Native acceptance is recorded below.


The isolated Mac stocked fixture Run17 transferred all 32 original kitchen items
into the retained upper cupboard, using 23 of its native 50 capacity, while
preserving all trailer inventory. Run18 clones that fixture, relocates the
cupboard to A5 and adds the empty 50-capacity floor cabinet below it. These are
temporary fixture edits to native objects, not a shipping migration. The first
Run18 walking attempt started while the character was resting; after getting
up and saving, the clean acceptance run passes both passage routes and all five
changed compartments' normal timed withdrawal/deposit actions.

After a full process restart, all five retain their exact item type/count
snapshots and normal loot access. All trailer stock is preserved, both fridge
compartments remain powered, the six loaded armory presets remain intact, and
normal bed Rest succeeds. The final visual check confirms A5's floor/wall pair
aligns and the tall fridge has no intersecting cupboard at A8. Selected evidence:
[Run17/Run18 native log](ford-fridge-cabinets-native-20261024.txt).

Host validation passes: 45 Lua files, 14 translations, 13 Lua specs and three
Python specs, reproducible map assets and intact upstream hashes. Mac and Deck
payloads are checksum synchronized without changing enabled lists or launching
a Deck game. Temporary helpers are removed and backed-up tour preferences
restored; the Mac game remains open paused in Run18. Native multiplayer and Deck
runtime were not rerun.

![Final fridge and medicine layout](images/ford-fridge-cabinets-final-20261024.png)

![Steel cabinet pair and clear fridge artwork](images/ford-fridge-cabinets-detail-20261024.png)

## Survival additions follow-up

C11 now holds a military HAM radio on a small table beside the wardrobe. A5 floor
steel storage is stocked as a dry pantry; C4 holds the emergency backpack, fire
extinguisher, flashlights and batteries. See `ford-survival-20261024.md` for native
transfer and full-process save/reload evidence, supply counts and limitations.
