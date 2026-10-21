# Ford Transcontinental enclosed trailer entry — 2026-10-22

## Cause and change

The installed Ford Transcontinental 1.3 B42.20 pack defines the enclosed cargo
trailer as `Base.FordTranscontinentalTrailer`. RV Interior did not register that
identity, so the exterior radial omitted Enter RV Interior regardless of locks
or rear proximity. The focused host regression fails on the original payload
with `Ford enclosed trailer has no interior registration`.

The enclosed trailer now shares the existing `Base.Trailersemi` room pool and
its normal rear-entry contract. Installed native scripts provide `TrunkDoor`,
`TruckBed`, an enclosed cargo body and a 1000-capacity cargo container. The
trailer has no passenger definitions; it enters and returns through the rear
area. No vehicle scripts, parts, cargo capacity, input bindings or map assets
are changed. Existing canonical room identity and persisted rvInterior data
are retained. Truck cabs and fuel tanker variants are not registered.

References inspected read-only: Workshop item3649632887, Transcontinental v1.3
common vehicle_transcontinental_trailer.txt, template_transcontinental_trailer.txt
and template_transcontinental_trailer_doors.txt; its B42.20 mod.info identifies
FordTranscontinental and requires EricVehicleSpawnBalance. The user's Deck log
also loads FordTranscontinental and FordTranscontinentalVanillaTires.

## Host verification

`tests/transcontinental_spec.lua` exercises the real exterior radial and guarded
entry request. Locked, out-of-range and side-toolbox interaction deny entry;
unlocked native rear interaction adds the entry slice while preserving the
original radial call. A stale slice rechecks locks/proximity before sending a
request. Tankers/cabs remain unsupported and existing room7 data is preserved.

The server regression separately exercises new trailer allocation through the
normal command handler: it allocates once in the canonical semi pool and refuses
the unregistered tanker. Full validation passes with 39 Lua files, 14 translation
tables, seven Lua specs and one Python spec. These host results do not certify
native runtime or independent-client multiplayer.

## Native Mac acceptance

Isolated Mac B42.21.0 SP, disposable clone
`RVInteriorRepair_Transcontinental_20261022`, with damnlib, 85chevyStepVan,
87fordB700, KI5campers, RVInteriorRepair, EricVehicleSpawnBalance,
FordTranscontinental, FordTranscontinentalVanillaTires and a temporary fixture.
The three newly copied Ford/dependency references were verified byte-for-byte
against Workshop; existing copied third-party files were not edited/refreshed.

A fresh application launch loaded the shipping registration. The native enclosed
trailer reports zero passenger definitions and an actual usable TrunkDoor at
its rear. The full native radial had two ordinary entries when locked and three
when unlocked, including exactly one RV entry. A locked entry attempt allocated
no room. The unlocked request streamed furnished semi room3 at23521,13200,0.
Normal exit returned on foot beside the same trailer's rear at10650,10014,0;
installed part identities/types, cargo types/item IDs and room assignment were
unchanged. Re-entry reached the same room3. The bounded fixture removed its
OnTick callback after ALL_PASS. Selected log: `transcontinental-native-20261022.txt`;
full log and screenshot remain under ignored `.local/transcontinental-*`.

The test app was closed, the fixture retired and its enabled entry removed only
from the disposable clone. Backed-up options.ini and latestSave.ini were restored
byte-for-byte. The original tour world and default mod lists were untouched.
Startup still reports the Ford pack's obsolete require-path warnings and Eric
spawn tooltip formatting warnings; this repair does not alter those sources.
This is a parked, untowed entry/exit check, not towing/power, controller or
independent-client multiplayer certification. The existing network speed-check
blocker remains documented in `network-20261021.md`.

## Deployment and use

The Deck was reachable with no Project Zomboid client/server process running.
`scripts/sync-previews.sh` passed all host checks and checksum verification for
both complete common/ and 42/ payloads on Mac and Deck. The Mac preview remains
disabled and the Deck already-enabled status is unchanged. No Deck game was
launched and no gameplay save was edited; Deck in-game verification is pending.

Restart the game to load the new registration. Stand at the enclosed trailer's
rear doors, unlock its trunk and open the vehicle radial to enter. Existing
trailers can use the new registration; replacing the vehicle or resetting the
world is not required.
