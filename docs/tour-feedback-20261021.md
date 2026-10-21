# User tour feedback — 2026-10-21

The user drove the protected character in the disposable isolated Mac tour,
not a production save. These are user-reported checks, separate from automated
native fixtures and host specs.

## Confirmed by the user

- Flying Cloud camper storage, bed interactions and TV worked.
- Leaving its walkable interior returned to a native camper seat. Normal vehicle
  exit worked; the apparently stuck character was seated behind the exterior.
- The spawned KI5 military B700 interior and storage worked.
- Stored items/furniture changes survived the requested drive/re-entry and
  save/reload test; exit returned to the vehicle's new location.
- The user also attached a nearby camper to the bus, drove while towing it,
  entered and left both interiors, and reported success.

## Inventory popup

The tour DebugLog records one inventory-render exception at 20:44:32 Madrid:
`ISInventoryPage.prerender`, line 678, calling
`ItemContainer.isOccupiedVehicleSeat`. The seat's `VehiclePart.getVehicle()`
returned null. This stack concerns inventory rendering and contains no storage
mutation; it does not independently establish the integrity of every item.
A retained selection while an RV teleport unloads its vehicle is the working
explanation. In a disposable clone, the pre-fix transition left the selected
seat reference alive while its old `VehiclePart.getVehicle()` became null.
That demonstrates the stale-reference condition; it is not a second observation
of the original render exception.

The repair retargets only the transitioning local player's loot panel to the
native virtual Ground container before teleporting. It clears the old selection,
previous container and forced transfer selection, without clearing any cargo.

Native B42 verification in a separate disposable clone passed:

- Start with an explicitly selected seat and an active forced selection.
- Observe the panel retarget to Ground while still at the exterior coordinates,
  before entering the existing B700 room 25.
- Select an interior container, then observe Ground selected while still at the
  room coordinates, before returning to the bus.
- After streaming settles, compare all bus cargo item types and IDs, the room
  assignment and attached Scamp16: all unchanged. No exception in this final run.
- Remove the temporary callback and UI observer; restore the tour preferences
  and original selected save. The original tour world is not used for the probe.

The fixture initially checked entry synchronously, but the server reply is
asynchronous even in SP. Its corrected observer checks before the actual teleport.
It also waits for the native towing link to restore after exterior streaming.
The earlier immediate checks are not counted as passes. Raw test logs remain in
ignored `.local/loot-*-console.txt`.

The focused host regression separately checks cleanup before return teleport,
cargo preservation and isolation from the other local player's panel. Full
validation passed. This does not certify independent-client multiplayer.

## Deferred cosmetic checks

- Flying Cloud: seated character protrudes slightly through the exterior.
- B700 room: windows draw in front of the blue privacy divider; improvised
  window curtains appear between the wall and glass. Check tile/object layering
  and curtain orientation, including privacy/interaction behavior.
- Spawned military B700 exterior: rear doorway appears to have no door. Inspect
  actual installed part and open/closed state before attributing this to rendering.
  A later native test view did show a closed rear door, so an open-door state is
  a possibility; the cosmetic report remains pending a controlled open/close
  comparison. Copied KI5 files remain read-only references.

Independent-client multiplayer return remains blocked by the speed-check issue
recorded in `network-20261021.md`. The above single-player results do not certify
multiplayer.

Cosmetic follow-up implementation and native results are now recorded in
`cosmetic-repairs-20261021.md`: west-window depth and exposed FakeSeat storage
are corrected; Cloud return geometry and B700 rear-door presence were compared
without changing their models.

## Deployment

The canonical fix was copied into the isolated tour payload for the native run.
`scripts/sync-previews.sh --mac` then passed validation and checksum comparison
for the main Mac sandbox. Its default preview remains disabled; no enabled-mod
list was changed. The temporary tour probe was removed, and both backed-up tour
preferences were restored byte-for-byte. Deck deployment remains deferred at the
user's earlier request; no Deck session was started.

### Deck update completed later on 2026-10-21

The user made the Deck available and requested a full update. SSH confirmed no
Project Zomboid process was running. `scripts/sync-previews.sh --deck` passed all
host validation and checksum comparison for both complete `common/` and `42/`
payloads from gameplay commit `f45606b`. The existing default list already had
RVInteriorRepair enabled; no enabled list or save was changed. The game was not
launched, so this is deployment verification, not a new Deck runtime result.
