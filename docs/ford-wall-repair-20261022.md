# Missing semi-trailer extension walls — 2026-10-22

The user's Deck screenshot shows the seven added floor rows without their
perimeter walls. The first room-size iteration verified floor, roof, room ID
and cargo persistence, but did not verify the actual wall sprites or collision.
Its host stub incorrectly treated the two IsoObject construction paths alike.

## Cause and correction

The installed B42.21.0 `IsoObject(IsoGridSquare, String)` constructor creates a
new IsoSprite and calls `LoadFramesNoDirPageSimple`. It does not resolve the
registered map tile, assign its name or inherit its wall/collision properties.
The previous `addMissing` helper used that constructor for walls and grime.

The correction uses `IsoObject.new(square, sprite, nil, false)`. The installed
four-argument constructor selects `IsoSpriteManager.instance.namedMap` when the
last argument is false. Vanilla `media/lua/client/Tests/MapObjectTests.lua`
uses that same constructor in its `newObject` helper. Inspection of both
constructors and `IsoSprite.LoadFramesNoDirPageSimple` in the isolated game
archive confirms the distinction; this is primary-source API verification,
not an in-game pass. A name check now rejects a missing registered tile before
it is added, so an invisible unnamed object cannot silently mark a repair done.

The per-square layout version is now 2. Existing version-one squares receive
only the missing perimeter wall/overlay correction, once. Their floors, roofs,
containers, dropped items and room allocation are not rebuilt or moved.
Player-built replacement walls, windows or door boundaries take precedence.
Unknown old unnamed objects are retained because they cannot safely be
identified for deletion. Later version-two loads respect player demolition.
Future layout versions are not downgraded.

## Checks

`./scripts/validate.sh` passes all eight Lua specs and the Python save-setup
spec, including upstream/map checksums, 40 working Lua parses and 14 translation
dictionaries. Expanded room regressions check named wall objects with collision
properties on all seven added west/east edges and three south edges; one-time
version-one recovery; unchanged custom floors/cargo/unknown objects; replacement
player boundaries; repeated loads; future-version preservation; and server-only
mutations. Injecting the old two-argument constructor into the corrected helper
fails at the new registered-name check before adding an invisible object.

The guarded `RVWallFixture` and disposable
`RVInteriorRepair_FordWalls_20261022` save clone are prepared in the isolated
Tour profile. The fixture will check all 17 perimeter collision edges plus the
corner cap, original native room identity and cargo fingerprint, roof/floor,
blocked perimeter versus open internal movement, a walk across the added space,
and dropped-item/save-reload persistence. It hides the console for visual
inspection after successful geometry checks. It has not run: the Mac remains
locked and the user cannot unlock it yet. No in-game wall or movement pass is
claimed. Muting the Mac is likewise pending access to its sound control.

The fixture is not part of common/ or 42/ and is enabled only in its disposable
clone. Preparing it did not change active preferences, default mod lists,
production saves, the running app or third-party reference copies.

## Deployment status

The corrected common/ and 42/ payloads are checksum-verified in the isolated
Mac preview and the Tour snapshot. The Mac preview remains disabled and no
active preferences or enabled-mod lists were changed.

The read-only Deck process check found ProjectZomboid64.exe still running.
Automatic approval review rejected the combined sync before execution because
the game must be closed before replacing/deleting its mod files. The safe
Mac-only sync completed instead; the Deck still has the previous payload.
The user was asked to save/quit the Deck game and notify this chat. Recheck the
process state before completing `./scripts/sync-previews.sh --deck`.

Follow-up 2026-10-23: the user closed the Deck game and a fresh read-only process
check confirmed no client/server process. The complete payload synchronization
for `stepvan-entry-mask-20261023.md` checksum-verified both Deck directories and
includes this wall repair. No enabled lists or saves changed. Native visual and
movement acceptance of the extension walls is still pending.
