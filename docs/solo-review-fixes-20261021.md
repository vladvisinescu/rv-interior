# Solo review follow-up — 2026-10-21

Scope: exit safety and ancient single-player ownership. Independent-network MP
and the isolated Java prototype remain separate. Deck deployment is deferred
while the user is playing.

## Migration plan before implementation

Old single-player records can contain only an allocation count and the active
player's return position. The count alone cannot safely identify every occupied
slot. Do not infer that those slots are consecutive, erase existing data, or
assign guessed vehicle coordinates.

Persist that original count as a plain numeric lower bound in the canonical room
pool. Count only actual room records when deciding whether ownership is fully
known. Until enough assigned old vehicles have been visited to materialize those
records, refuse new allocations in that pool with a specific explanation. Existing
assigned vehicles remain enterable and refresh their own coordinates normally.
Repeated migration must preserve existing records, energy, assignments and any
saved lower bound. Apply the guard to previously partial migrations as well.
Explicit admin reset may release a known room and reduce the lower bound once;
clear only that vehicle's registered legacy assignment aliases so reset cannot
silently resurrect its old claim. Ordinary current-format saves without legacy
migration are unaffected. If old vehicles were destroyed before ownership was
recorded, this conservative guard may require manual investigation; never guess
those rooms empty or clear the guard automatically.

During an incomplete migration, a reset without a legacy assignment alias does
not lower the unknown-owner bound: an older buggy version might have allocated
that newer claim. This protection cannot reconstruct cargo or ownership already
overwritten before this repair; ambiguous historical saves require investigation.

Host regressions must cover migration while outside and inside, arbitrary legacy
slot numbers, repeated migration, current-format records, return coordinates,
energy, capacity exhaustion and explicit reset. Native runtime acceptance remains
separate from host results.

## Reported door visual

The Deck photo showed the interior double door obscuring part of the player.
The earlier full-resolution texture-pack fix established box clipping and wall/
door-surround alignment only. At the start of this investigation, character
occlusion had no verified fix. The acceptance requirement was to reproduce it
in a disposable Mac room before changing tile/depth data, without rewriting the
user's existing room or door state based only on the photo.

## Implemented solo fixes and checks

Generator lookup and the complete exit power synchronization now share one
protected boundary. Failed native reads or writes retain the room's recorded
return coordinates and allow the authorized exit. Host cases inject failures in
`getFuel`, `setFuel`, `setActivated` and `setSurroundingElectricity`; return replies
still carry the original coordinates. A later successful synchronization accounts
for the pending usage once.

Host migration cases cover arbitrary old slots 7/12/25, outside/inside migration,
partial migrations, existing energy and coordinates, repeated migration, explicit
reset and alias removal, reset of a newer claim during incomplete migration,
replaying old migration after the last reset, and a fully discovered 25-room pool.
The new explanation reaches only the intended local player without teleporting
or creating a callback. All five Lua suites and the Python save-preparation suite
pass, with immutable upstream and converted-map hashes verified.

Native solo acceptance used the disposable clone
`Sandbox/RVInteriorRepair_SoloReview_20261021` in the isolated Mac Tour profile,
with damnlib, 85chevyStepVan and the repair. A temporary, world-scoped helper
injected one generator-read failure, restored its global wrappers before throwing,
and called the real exit path. The player returned to the original exterior
coordinates/vehicle seat, with a loaded floor, then re-entered the same room 8.
The caught Kahlua fault deliberately produced the single error popup reported by
the user. Native write-failure variants and old-save migration were host-tested
only; they were not separately reproduced in the game.

The helper was removed before the clean door-rendering run. Console investigation
also produced debugger-only errors (including an unregistered depth-assignment
mod and overlong console commands), distinct from shipping mod execution. The
cloned old test world retains unrelated vanilla map/vegetation warnings.

Deck deployment is deferred while the user is playing. The native MP bridge and
independent-client tests are not changed or certified by this solo iteration.
The isolated Mac preview and private Tour snapshots match the final payload by
checksum. Mac default enablement is unchanged (disabled), and temporary Tour
preferences were restored byte-for-byte after the app closed. Door acceptance
details are in `double-door-rendering-20261021.md`.
