# Missing Chevalier Step Van option — 2026-10-23

The user could not find an RV interior action on a Chevalier Step Van on Deck.
Read-only inspection confirmed the repair is enabled and loading. The latest
save, `Sandbox/2026-10-23_23-18-45`, contains both `Base.StepVan` (vanilla
Chevalier) and `Base.85chevyStepVan` (KI5 Chevrolet). Only the latter was
registered by the repair. The vanilla addon's registration remained in the
read-only upstream reference, so the vanilla vehicle failed the supported
vehicle check before a radial action could be offered.

## Repair

The working payload now registers `Base.StepVan` at its original upstream
vanilla-addon entry anchor `{24300, 13200, 0}` and generator offset `{0, 13, 0}`.
Twenty-eight additional intact B42.21 Step Van identities share that canonical
pool. Their exact names were compared with the isolated installed game's
`media/scripts/generated/vehicles/` definitions. Smashed variants, guessed future
names and unrelated vanilla-addon vehicles are excluded. This is a narrow
Chevalier integration, not packaging the complete vanilla addon.

The original pool has 25 two-by-three-tile rooms. Read-only compiled-map
inspection verifies every floor/roof footprint matches the upstream map after
conversion. The native scripts use `DoorRear`, which the existing guarded
client and server paths already accept. Entry remains from outside at the
unlocked rear door. Existing KI5 room IDs, persisted allocations, vehicle
parts, cargo and batteries are unchanged. No save migration or additional
enabled mod is required for an already-prepared world with `vehicle_interior`.

## Validation and runtime limits

`./scripts/validate.sh` passes: upstream and converted-map hashes, 43 Lua
sources, 14 translation dictionaries, 11 Lua specs and two Python specs.
The new focused spec exercises the real native-menu wrapper and API request
path with the reported `Base.StepVan` identity, retains the previous menu
callback, rejects locked/front-door requests, checks an alternate livery,
checks all 25 independent canonical room coordinates and generator anchors,
and confirms menu browsing does not allocate ownership.

These are host checks and installed-definition/map inspection. An attempted
isolated Mac UI check was blocked because computer use reports the Mac locked;
no native Chevalier round trip, power/reload or controller result is claimed.
The Deck game was running during diagnosis, so deployment initially waited for
its closure. No gameplay save, enabled list or Workshop payload was changed.

`scripts/sync-previews.sh --mac` passed validation and checksum comparison for
both payloads. The Mac preview remains disabled. After the user requested sync,
a read-only process check confirmed no Project Zomboid process on Deck.
`scripts/sync-previews.sh --deck` then passed validation and checksum comparison
for both payloads, deploying fix `932fa57`. The Deck's already-enabled status
remains unchanged; no game was launched. After a fresh launch, check the unlocked
rear-door radial action, entry/exit, room lighting, battery charge and save/reload.
