# Built-in interior storage — 2026-10-21

Native single-player checks passed for 25 storage compartments across five
vehicle interiors in the isolated Mac Build 42.21.0 game, using gameplay payload
`b4006d8`. No gameplay repair was needed.

World: `RVInteriorRepair_Containers_20261021_Run2`, created from an existing
disposable RV test fixture under the isolated installation. Enabled mods:
`damnlib`, `85chevyStepVan`, `87fordB700`, `KI5campers`, `RVInteriorRepair`.
Save Manager and the original RV Interior were absent from this profile.

## Sample and results

Vehicles were chosen to cover four furnished camper pools and a cargo-truck
layout. Containers were sampled randomly within each room, with preference for
different storage types; all available containers were used when fewer than six
existed. This is a varied sample, not a statistical survey of every map instance.

| Native vehicle script | Compartments tested | Count |
| --- | --- | ---: |
| `Base.Trailer87Scamp16` | Two cupboards, two shelves, microwave | 5 |
| `Base.Trailer61Bambi16` | Cupboard, bedside cabinet, fridge, freezer, oven, microwave | 6 |
| `Base.Trailer61Astrodome` | Two cupboards, fridge, freezer, oven, microwave | 6 |
| `Base.Trailer54FlyingCloud22` | Two cupboards, fridge, freezer, oven, microwave | 6 |
| `Base.87fordF700box` | Two small cardboard boxes | 2 |

All 25 passed each of these native checks:

1. Walk to the actual mapped object using vanilla container pathing. Confirm
   proximity and that the compartment appears in the native loot panel; select
   it through that panel's normal container handler.
2. Create one marked Pencil and Bandage in the test character's inventory, then
   put both into the compartment through vanilla `onMoveItemsTo` and the native
   timed-action queue. Instant timed actions were explicitly disabled and logged
   as false; container capacity/access rules were not changed.
3. Retrieve both using vanilla grouped `onGrabItems`, confirm they left the
   compartment and arrived in the player's inventory, then put them back.
4. Exit to the original vehicle, unloading the distant room; enter again and
   confirm both marker items remain in every selected compartment, with no
   duplicate markers in the player's inventory. Room assignment remains stable.
5. Quit the application normally, saving the world, and launch a new game
   process. Resolve the marked exterior vehicles, use their guarded RV entry,
   locate the same compartments by square/sprite/container index/type, and
   verify all 50 markers are still present. Retrieve and replace both markers
   again in every compartment. Original non-marker item types/counts match the
   baseline throughout.

The final native record is `RVCONTAINER ALL_PASS 5 25`. Selected evidence and
the two complete-console SHA-256 hashes are in
`container-checks-native-20261021.txt`. Full consoles, the temporary runner,
machine-readable summary and the Flying Cloud cupboard screenshot are retained
under ignored `.local/`.

## Fixture corrections and scope

An initial runner issued separate pickup calls that could each queue a walk:
vanilla's second walk clears earlier queued actions, leaving one marker behind.
A grouped native pickup retrieved it. The complete repeated run uses the
game's grouped pickup handler instead. Its third exterior spawn site also had
no sufficiently clear outdoor pad; the remaining fixtures were relocated to the
previously verified outdoor test area before their vehicles were created. These
are diagnostic-fixture corrections, not changes to storage or entry rules.

This verifies normal storage access and persistence for the stated sample. It
does not verify cooking, long-term refrigeration, capacity limits, controller
gestures, multiplayer transactions or every decorative object. Setup uses a
protected debug character and spawned exterior vehicles; the actual transfer,
pathing, inventory UI, chunk streaming and disk persistence are native.

The temporary runner was removed from both source and the Mac preview. The
clean payload passes all five Lua and one Python host specs, syntax/translation
checks, and immutable upstream/converted-map hashes; both Mac payload directories
have checksum parity. The application is closed, and options, latest-save
selection and default mods were restored byte-for-byte. The Mac repair preview
is disabled again. Production saves and Workshop references were untouched.
Deck deployment remains deferred while the Deck is off; this run made no Deck
changes.
