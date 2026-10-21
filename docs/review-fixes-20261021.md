# Review repairs — 2026-10-21

Follow-up to `review-20261021.md`. The four findings now have code repairs and
focused host coverage. Native results and deployment are recorded below; these
checks do not establish multiplayer certification.

## Transition identity and authority

Entry requests retain a per-character request token, the actual client vehicle
reference, canonical room pool and a 30-second admission window. Replies echo
plain-data vehicle ID, pool, room and token. A stale, duplicate, superseded,
wrong-player or replaced-vehicle reply cannot exit a seat or teleport a player.
A newly allocated MP room does not require its ModData to have replicated before
the reply; an already-known conflicting assignment is rejected.

Returning from an actual interior (including reconnects inside one) creates a
per-character, two-minute server capability for that canonical room. Finish-exit
must echo it, resolve a supported assigned vehicle, match its durable room and
find the player seated there or nearby on the same level. Consumption happens
once. Unknown/unassigned/unsupported vehicles and non-finite IDs are rejected.
No saved room ownership schema or coordinate pool changes.

Position messages explicitly name the local player. The server accepts the
actual driver or their attached tow source; a verified driver has a 30-second
lease for the same still-loaded, empty vehicle's final rolling updates. Native
object/ID identity and any replacement driver invalidate that path. Longer
unattended rolling behavior remains a separate native test case.

Battery/hood hooks independently check finite IDs, nearby on-foot interaction,
the native part area and applicable door lock. Attach/detach hooks validate
loaded nearby vehicles and native attachment compatibility, with missing
vehicles/squares rejected. These checks authorize this mod's work only; they do
not replace or alter vanilla's vehicle command handlers.

## Bounded work and return recovery

Only one hourly power pass can run at a time. It snapshots loaded vehicles,
advances before protected native work, skips failures, reports at most one
failure per pass, and removes its callback after the last record. One failure
cannot block the rest or accumulate overlapping hourly callbacks. Repeated
finish-entry requests also replace the player's earlier generator-loading job.

Return seating tries the remembered seat and then every other real installed,
unoccupied seat with a usable inside offset. It verifies actual native seating
and excludes KI5's `DAMNFakeSeat` passenger. Camper beds remain legitimate seats.

Without a seat, stationary land vehicles may use a native scripted exterior
position after the engine's exit-collision check and a loaded, free floor check.
Area-based positions use the same native area calculation as vanilla exits.
Rear-entry profiles retain their rear return point, with a loaded/free-floor
check. Boats, moving vehicles, blocked/unloaded exits, placement errors and
vehicle-loading timeouts recover to the original interior entry tile with a
player-facing explanation. Failed placement sends no success acknowledgement.
The new messages are included in all seven bundled locales. Return polling and
placement run on `OnTick`: the native character update can overwrite a teleport
issued during `OnPlayerUpdate`. The blocked-exit native trace reproduced this
and motivated the timing correction; host checks now assert placement is deferred
past character movement.

## Host validation

All five Lua and one Python specs pass. Added cases cover delayed/replayed and
superseded entry replies, vehicle-ID reuse, canonical-pool mismatch, two local
players, forged/expired/cross-player return capabilities, missing assignments,
finite IDs, driver/tow identity, independent vehicle hooks, missing offsets,
placeholder seats, blocked/unloaded exterior points, moving vehicles/boats, and
failure-isolated overlapping hourly scans. Host mocks are not the native game.

Upstream and converted-map inventories/hashes remain unchanged. No new runtime
dependency or saved-data migration is introduced. Client and server must run the
same repaired payload because the private transition messages now carry tokens.

## Native checks and deployment

Build 42.21.0, disposable world `RVInteriorRepair_ReviewFix_20261021_Run6`,
with damnlib, 85chevyStepVan, 83gmcGseriesVans, 87fordB700, KI5campers and this
repair only. Save Manager was absent from the temporary profile.

Eight native checks passed:

- Seated entry/room streaming, generator at about 6.5 litres, native light
  toggle, full part/container snapshot, Hammer cargo marker, stable room identity,
  vehicle reload and return to the original seat for standard Step-Van, GMC LWB,
  F700 box truck, Scamp 13 and Flying Cloud 22. Battery remained about 0.65.
- Scamp with every real passenger container item removed, including bed seats:
  safe native exterior placement after room unloading; parts, cargo and charge
  matched the deliberately modified baseline. The fake passenger was excluded.
- The same no-seat Scamp with native full-square blockers at the scripted exits:
  automatic recovery to its correct interior, with a loaded room/floor. The
  native trace originally reproduced the overwritten character-update teleport;
  moving return work to OnTick made this case pass.
- An additional standard Step-Van rear-door round trip passed, including locked
  rear denial before allocation, unlocked entry, correct exterior return, power,
  cargo and ownership. This extension ran through the same native harness after
  the first seven cases completed.

Selected native evidence is in `review-fixes-native-20261021.txt`; the full
ignored console's hash is recorded there. `FakeSeat` in the marker column names
KI5's hidden cargo container, not a selected passenger slot. The initial stress
fixtures needed corrections: camper beds count as real seats, and a floor-only
spawn check allowed vehicles too close to houses/fences. The final fixture
checks a larger outdoor pad, walls, fences, water and nearby vehicles. It uses
seated entry for the five normal cases, plus the separate rear-entry extension.
Native debug-spawn/streaming warnings still occur in the copied game/vehicle
packs (including a vehicle-unload warning); this is not a claim that the whole
pack is error-free.

The clean 38-Lua-file/14-translation-table payload passes validation and all five
Lua plus one Python host specs. The temporary runtime probe and placement trace
are removed, and both Mac payload directories have checksum parity. The game is
closed; options, latest-save selection and default mods were restored byte-for-
byte. The Mac preview is disabled again. No production save was opened or changed.

Deck is off and deployment remains explicitly deferred by the user. Co-op,
independent network clients, native movement/towing, concurrent occupied seats,
permissions and reconnect/save behavior still require the staged multiplayer
checks in `review-plan.md`; the authority/race cases here are host regressions.
No multiplayer server was launched during this repair run.
