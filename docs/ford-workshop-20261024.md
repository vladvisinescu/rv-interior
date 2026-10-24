# Ford workshop home — 2026-10-24

Development prototype for the enclosed `Base.FordTranscontinentalTrailer`.
The user chose the upstream semi living-quarters variant as the starting point,
requested a kitchen and workshop in the expanded 3×13 space, a fixed variant,
and no chairs. No seating is included.

## Layout

The 39 floor tiles retain a continuous right-side aisle. The bed, pottery bench
and popsicle freezer run across the other two columns. Every single-tile fixture
has a clear service square directly in front, beside the main aisle. Storage
stays against the left wall and above the counters rather than across the fronts
of the bed, fridge or kitchen.

| Row | Furniture in the left two columns |
| --- | --- |
| 0 | TV on a storage table; open entry/service floor |
| 1 | Transverse good bed, with a free aisle beside its end |
| 2–3 | Two full-height military armory cabinets; clear fronts |
| 4 | Fridge/freezer; clear front |
| 5 | Electric oven with overhead cupboard; clear front |
| 6 | Sink/storage counter with overhead cupboard; clear front |
| 7 | Microwave/preparation/storage counter with overhead cupboard; clear front |
| 8 | Three-high wall crate stack; clear front |
| 9 | Transverse pottery workbench, meeting the aisle |
| 10 | Tool cabinet with overhead cupboard; clear front |
| 11 | Three-high wall crate stack; clear front |
| 12 | Transverse popsicle freezer; open approach from row 11 and the side aisle |

The pottery workbench uses vanilla `crafted_01_70/71`, registered by
`Base.Pottery_Bench`. Two three-high crate stacks use native map sprites
`carpentry_01_16/17/18`, providing six separate 60-capacity containers. Four
native floating cupboards add storage above the fixtures without taking their
service floor. Total native capacity is 930 across 22 compartments, including
the stove and microwave compartments. The military cabinets contribute 50 each,
the six crates 360 together, and the overhead cupboards 200. No native container
capacities are modified. The sink uses native water behavior; unlimited water and roof collection are not part of this change.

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

## Isolated native acceptance

Build 42.21.0, isolated Mac single player, disposable world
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

![Revised workshop home](images/ford-workshop-20261024.png)

## Deployment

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
