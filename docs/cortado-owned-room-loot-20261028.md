# Cortado occupied-room restart and native loot survey — 28 October 2026

Later [Run70](cortado-light-loot-20261028.md) resolves the black view with the
ordinary room switch and supplies a clean exact restart after native container
initialization. The qualifications below describe this earlier Run69 only.

Singleplayer acceptance in isolated PZ RV Tour, Build 42.21.0, disposable
`RVInteriorRepair_CortadoAcceptance_20261028_Run69`. Canonical payload at
`52fa9bd` for the room audit; the final boot adds only the two supply-hook
guards described below. No approved mesh, material or collision change.
KI5 remains the read-only reference for native manual/item/part conventions.

## Occupied room: qualified persistence result

A fresh equipped grey `Base.Cortado65Nightcap` used normal guarded rear-entry
and exit requests. The game allocated `Base.Trailercamperscamp` instance 1,
recorded its Cortado script and furniture version 1, and supplied loaded power.
The application was quit normally while occupied, then cold-launched into that
same save without resetting the fixture, repairing parts or injecting items.

The cold audit retained all 29 original room item IDs, types, conditions and
container locations, including the two diagnostic fridge items. All 40 exterior
part records (item ID/type/condition), both original cargo items, key 30332772,
room assignment and loaded 100% room reserve survived. The ordinary exit emitted
`exited`, returned to that marked Cortado, and its battery read
0.9997999668121338. Matching key remained carried; the exterior square was free.
After the application restart the transient preferred-seat table was absent, so
the existing return logic chose a vehicle seat. This was a normal return, not a
recovery teleport. A separate diagnostic exit/relocation started the loot survey.

The original strict whole-container assertions **did not pass**. Cold loading
added native freezer compartments; six food items appeared in the previously
unrepresented original trailer-fridge freezer. The replaced mini fridge acquired
an empty freezer. Vehicle first initialization also supplied a spare key in the
previously empty glovebox. Explicit bounded native reads and offline set
comparison established that every original item/part survived, with these
additions isolated. The helper's cold/return phase flags were then advanced
explicitly for the independent loot survey; its automatic PASS markers must not
be cited as a clean full-suite result. The frozen baseline was not rewritten.

The room view was black before and after restart although its square, furniture,
containers and power loaded. Rendering acceptance remains open; no root cause
was established. This is separate from the intermittent cab-panel disappearance
the user identified as a known game rendering issue. The latter had installed
100%-condition door/window records and rendered again after simulation resumed.

## Loot survey

Eight native candidate room footprints were read: one bookstore, five mechanic
rooms and two post rooms. No naturally generated manual was observed. The
first six completed before the supply-hook fix; two additional sites were
checked after its cold launch. All helper first-fill counters stayed at zero: the
engine had already generated the actual shelf/container stock during streaming.
The first-fill-only diagnostic therefore needed separate bounded read-only
container scans. This negative sample does not establish broken loot or justify
increasing the drop rate.

The earlier global supply error interrupted the next site before it was counted.
After the fix, a deliberate native event replay used a real
`ItemPickerJava$ItemPickerContainer` from the supported
`getItemContainer("mechanic", "metal_shelves", "MechanicShelfBooks", false)`
getter. Both stock callbacks returned without error; existing ledger references
were unchanged. This is a diagnostic event replay, not a natural magazine drop.
Console setup/unsupported-map-accessor errors are excluded from gameplay claims.
No manual was injected, loot table/weight/RNG changed, explored container reset,
or container rerolled. The live MechanicShelfBooks table contains the manual
once at weight 0.5. Existing generated stock is read separately from any
first-fill calls; an empty `LOOT_SURVEY` result from the first-fill-only helper
is not evidence that populated shelves were searched.

## Scope and remaining work

Deck driving feel was accepted by the user on 28 October. Multiplayer is
explicitly deferred. Deck manual/mechanics controller UI and the interior black
view remain separate acceptance work. The removable plough still uses the
existing chassis hull; the extra collider remains deliberately deferred.

The one-shot diagnostic and preparation script are historical test tooling,
never part of `common/` or `42/`. Its strict snapshot assumptions need revising
before reuse; do not hot-reload it or replay cleanup over another runtime owner.

## Supply-hook bug discovered during world loot generation

The survey reproduced `attempted index: getParent of non-table:
zombie.inventory.ItemPickerJava$ItemPickerContainer` in `rvInteriorFordSupplies`.
The bundled game's `ItemPickerJava.doRollItemInternal`, line 1405, emits
`OnFillContainer("Container", item:getType(), distribution.bags)` for a newly
rolled nested container: the third value is a loot definition, not a physical
`ItemContainer`. A neighbouring native branch at line 1416 emits the real nested
inventory instead. These two forms must not be confused.

Both Ford and Step-Van supply hooks now reject non-`ItemContainer` values using
native `instanceof` before indexing them. Existing physical-target, capacity,
SP/server authority and durable non-refill checks remain. Regression probes use
an object that throws on any field access, representing the inaccessible native
loot definition, and verify it cannot reach the durable stock ledger.

This small global callback fix was prompted by actual Cortado acceptance work;
it changes neither Cortado loot weights nor the approved vehicle design.

## Evidence and cleanup

[Machine-readable audit](evidence/cortado-owned-room-loot-20261028/acceptance.json)
and three filtered native marker logs retain the actual before/after identities,
qualifications and normal-quit results. Raw consoles and the frozen helper remain
under ignored `.local/cortado-acceptance-20261028/runtime-run69/`.

All three boots quit normally. Exact pretrial Tour `common/`, `42/`,
`options.ini` and `latestSave.ini` were restored; its temporary helper was removed.
The source Run41 save and three enabled-mod lists remained hash-identical.
The active Blender scene and normal-game saves were untouched.

The full post-fix validator passed 52 Lua files, 16 translation tables, 26 Lua
and 28 Python regression specs, plus upstream hashes. Routine payload sync and
the launcher-session notification are recorded in the final delivery evidence.

The standard isolated Mac checksum sync passed with preview disabled and no
configuration change. Deck SSH initially timed out. After the user confirmed it was awake, the
Deck-only retry checksum-verified both exact `common/` and `42/` payload folders;
its existing enabled preview state was unchanged. **The guard fix is now
delivered to the Deck**; no Deck game was launched. The user-named launcher
session was notified after normal quit, exact Tour cleanup and the completed Mac
sync; the later retry made no further Mac runtime writes.
