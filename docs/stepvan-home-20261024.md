# Complete Repair Step-Van survival home — 2026-10-24

Later same-day revision: [rearranged furnishings and cleaning supplies](stepvan-swap-20261024.md). The layout and 735/18 totals below describe the first accepted baseline.

The user approved the [3×8 mockup](stepvan-survival-proposal-20261024.md) and
requested implementation. The exact variant
`Base.85chevyStepVanTheCompleteRepair` now has its own 25 identically furnished
3×8 native rooms. It has no TV or chairs. Every other registered KI5 Step-Van
retains its original Chevy/SWAT pool, coordinates, rear-entry and vehicle rules.

## Authored map and identity

`tools/stepvan-interior/layout.json` is the source; the dedicated builder reuses
the existing native encoder without changing the Ford builder or layout. Cell
103,54 has first-room floor origin 26372,13825; C1 entry is 26374,13825. Eight
empty black neighbor cells cover its edges. The builder checks that none of
these cells overlap the converted originals or authored Ford cells.

Each of the 25 room/building definitions is independent. The 60-tile grid and
25-slot allocation contract remain unchanged. The service generator is nine
tiles south of C1, outside the room and its perimeter. Existing generator
visibility handling indexes this new pool too. No Java component, furniture
respawn callback, new cargo rule or external user-project dependency ships.

This is an approved development profile change. Old Complete Repair assignments
from the shared Chevy pool are not migrated, and no existing gameplay save is
rewritten. New clearly named disposable worlds are required for native checks.

## Layout and inventories

The furniture follows the approved cell plan. B1–B8 remains clear, connected to
C1. Native art on the C side faces west toward the aisle: steel floor/wall
cabinets `fixtures_counters_01_39/28`, military locker
`location_military_generic_01_31`, military radio `appliances_com_01_11`.
The one-cell radio table is `furniture_tables_high_01_16` (surface 30); the radio's
native surface offset is expected to be −4. A5's tall fridge has no overhead
cupboard. The good blue bed and west-facing wardrobe occupy opposite two-cell
footprints at rows 7–8.

`rvInteriorStepVanSupplies.lua` uses native first-loot events on the server/SP
path. It accepts only exact room, physical coordinate, sprite, container type
and crate-stack render offsets. Separate persistent coordinate/role claims
prevent replacement or repeated events from refilling a kit; player contents
and already-looted containers are not overwritten. Every stocked container and
the nested bag retain a .01 native weight reserve for normal item returns.

| Target | Native starter kit |
| --- | --- |
| C2 locker | Optional internal Marz armoryB presets: loaded CAR15, M24, M1903, magazines and bounded ammunition |
| C3 bottom crate | 20 hand/mechanics/welding tool and repair items |
| C3 middle crate | 20 nail boxes, hammer, saw and two hacksaw blades |
| C3 top crate | 65 beginner skill books and useful magazines, 44.5 weight |
| C4 floor cabinet | 35 dry-food/canned-food/oil/seasoning/opener items, 32.6 weight |
| C4 wall cupboard | Eight bowls, two pots, two pans, saucepan, four full water bottles and two matches |
| Wall above A1 | 52 first-aid supplies |
| C7 wardrobe half | Two boots, two sneakers, five T-shirts, three hoodies and a poncho |
| C8 wardrobe half | Five jeans, one SWAT vest and loose clothing-repair supplies |
| C6 crate | Stocked military ALICE backpack, extinguisher, two flashlights and twelve spare batteries |

The backpack contains 21 native items: two full water bottles, two canned beans,
can opener, six bandages, disinfectant, painkillers, flashlight, four batteries,
matches, hunting knife and rope. There are no custom capacities. Expected native
storage is 735 across 18 compartments, including four wooden crates and five
steel cabinets. The water dispenser's fluid capacity is separate.

The radio is a native battery-powered device. Spare batteries are supplied;
a freshly authored radio may start without a battery. No shipping script forces
it on, changes frequencies or simulates radio reception outside native behavior.

## Host checks and native acceptance boundary

The independent asset spec decodes all 25 rooms, floors, roofs, separate native
buildings, entry/aisle, paired assets, safe generator position and eight-cell
mask. The profile regression verifies that only the selected exact script moves
to the new pool and checks existing ownership data is read without rewriting it.
The generator regression includes all 25 new reserved positions.

The supply regression uses installed item weights, full one-litre water and
nested bag contents, checks independent durable grants and native capacity
bounds, and rejects wrong rooms, wrong targets, clients and already-looted
containers. The complete host validator passes with 46 Lua files, 14 translation
dictionaries, 14 Lua specs and five Python specs. Upstream remains verifiable.

Native Mac Build 42.21 acceptance passed in disposable
`RVInteriorRepair_StepVanHome_20261024_Run20`, using the actual installed
Complete Repair vehicle and allocated instance 11. Its unchanged Expanded pack
was copied from the existing testing installation: all 98 source files matched
hashes. Only this new disposable world's list selected it; default and existing
world lists were unchanged.

The native loader verified all 25 distinct 24-tile room definitions, all 24 floor
and roof tiles in the occupied room, the clear C1 entry and full B aisle. All 18
compartments total 735 capacity. Their normal take/return actions passed,
including both C4 cabinets, all three C3 stacked crates, both wardrobe halves and
the packed backpack. The three optional loaded Marz presets were present. Every
starter role matched its complete item count, with no missing item or overflow.
Four cold compartments were powered; the light switch toggled normally. The
radio initialized as IsoRadio at offset −4 and accepted a spare battery through
the ordinary timed action, then switched on and off.

A full process restart preserved the assigned room, all 18 recursive inventory
counts, full water bottles, radio frequency 93200 and battery charge. Every
compartment remained accessible, and the bed's normal Rest action passed. Normal
entry used a 65-percent real vehicle battery and a 6.5-litre service generator.
The subsequent settled rear-door round trip preserved ownership, all installed
part types and exterior cargo, with vehicle battery charge 0.6498. Re-entry
returned to instance 11. No production save or source third-party mod changed.
Selected native output is in `stepvan-home-native-20261024.txt`.

Two fixture expectations were corrected without a shipping change. A restart
inside clears the session-only rear-entry preference, so the existing return
path safely selected installed passenger seat 1 in the correct van. The next
fresh rear entry/exit returned outside normally. The initial exterior snapshot
also preceded a native glove-box key grant: the only delta was one Base.CarKey,
with getKeySpawned() true. That exact delta was independently compared before
recording the settled baseline; another complete rear round trip matched it
exactly. The engine would not index a brand-new probe filename mid-session, so
its follow-up used the existing temporary indexed filename.

Temporary native probes are removed from the inspection payload; their active
callbacks were stopped. The backed-up options/latest-save preferences are
restored after loading the final clean session.
Controller operation, Deck gameplay and independent-client MP remain separate
checks; this SP layout pass does not resolve the previously documented native
network anti-cheat limitation.

## Preview deployment

`./scripts/sync-previews.sh` passed with 46 Lua files, 14 translation tables,
14 Lua specs and five Python specs. Both common/42 payloads match checksums in
the isolated Mac preview and exact Deck Proton destination. Mac default remains
disabled and Deck default remains enabled; neither list changed, and deployment
launched no game. Deck/controller runtime and independent-client MP are separate
from the isolated Mac SP results.

![In-game Step-Van](images/stepvan-home-first-20261024.png)

![Emergency storage](images/stepvan-home-emergency-20261024.png)

The final full restart loaded the same saved interior with the probe functions
absent (`RVSTEP_CLEAN_PASS`). The game remains open and paused for inspection.
Tour common/42 matches source checksums; backed-up preferences were restored
byte-for-byte after loading.

![Clean inspection session](images/stepvan-home-final-20261024.png)
