# Native generator visibility — 2026-10-23

The user confirmed the Transcontinental improvement on Deck and supplied a
photo showing the repaired extension walls/floor and the service generator
visible outside the room. They requested hiding these generators only if a
clean native implementation was available. This confirms user-observed room
appearance, not a new automated collision, movement or multiplayer pass.

## Native implementation

Build 42.21.0 exposes IsoObject.setDoRender(boolean) and getDoRender(). The
installed IsoObject.render method returns immediately when the flag is false.
IsoGenerator inherits that renderer. Vanilla ISMoveableCursor uses exactly
setDoRender(false) followed by invalidateRenderChunkLevel(FBORenderChunk.DIRTY_REDRAW)
to hide world objects and clear cached imagery. The repair uses the same calls,
once when a service generator is visible. No sprite is replaced, shared sprite
properties changed, alpha repeatedly forced, native power object removed or
Java extension installed.

The server/SP generator lookup invokes the presentation helper on creation and
reuse. Dedicated servers skip presentation work. A client lifecycle module
indexes the exact reserved generator coordinates from canonical interior
registrations at OnLoadMapZones. LoadGridsquare handles saved objects as their
squares stream in. OnObjectAdded handles new MP generators arriving after the
square loaded; the installed AddItemToMapPacket.processClient explicitly fires
that event after adding the received object to the world.

The lookup contains at most one entry per registered canonical room slot;
shared vehicle names do not duplicate it. Normal squares are rejected by a
coordinate lookup before their objects are inspected. Only IsoGenerator objects
at those reserved coordinates are hidden. Ordinary generators elsewhere,
including inside RV rooms, remain visible. An additional generator placed on
the mod's reserved service tile is already subject to upstream duplicate cleanup
and is treated as a service generator too.

The draw flag is presentation state rather than a save migration or network
command. It is reapplied on load/client object delivery. Current and future
generators keep their native sprite, location, fuel, condition, connection,
activation, range and update behavior. Sound, interactions, ownership and battery
synchronization are unchanged. No per-frame/per-player callback or loaded-world
scan is added.

## Checks and limits

`./scripts/validate.sh` passes: upstream and converted-map hashes, 41 Lua sources,
14 translation dictionaries, nine Lua and two Python specs. The focused visual
spec drives lifecycle events across all 25 semi and 25 Step-Van slots, including
cold reconstructed objects, late MP delivery, repeated events, non-generator
objects, adjacent tiles/heights, mainland generators, missing squares, lookup
reset and dedicated-server exclusion. It asserts unchanged fuel/connection/
activation/condition/sprite/ModData and absence of recurring callbacks. The
server spec separately verifies solo entry/re-entry hiding with 6.5 litres and
65-percent battery accounting retained, alongside existing power regressions.

These are host checks plus installed native-code verification. The Mac remains
locked; no new in-game visibility, reload, power or independent-client MP pass
is claimed. Deck verification should check that the external service generator
disappears after a restart while the room remains powered, battery use and exit
work, and an ordinary mainland generator remains visible.

After the user saved and quit the Deck game, a read-only process check confirmed
no Project Zomboid client/server process. Both `scripts/sync-previews.sh --mac`
and `--deck` passed validation and checksum comparison for common/ and 42/.
The Mac preview remains disabled and the Deck's already-enabled status is
unchanged. No enabled lists, gameplay saves or Workshop files were edited and
no game was launched. Restarting the Deck game loads this correction.
