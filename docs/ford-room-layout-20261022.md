# Ford / semi-trailer room expansion — 2026-10-22

The Ford Transcontinental enclosed trailer was registered to the upstream
`Base.Trailersemi` allocation pool, whose room is only 3×6 tiles. Expand that
same pool to 3×13 (18 to 39 walkable floor tiles). All 25 slots retain their
original entry coordinates, canonical vehicle name, allocation number and
native room identity. This also enlarges the other vehicles sharing that pool;
changing the Ford's canonical pool would abandon existing room contents and
risk assigning another owner's room.

`rvInteriorRoomRepairs.lua` adjusts the original room rectangles during
`OnLoadMapZones`, before chunk loading. It reindexes the affected metadata
chunks and recalculates the building bounds without recalculating ownership
IDs or persisting native objects. The engine assigns exact native 64-bit room
IDs while loading both fresh and saved chunks. No room ID is passed through a
Lua number. Compiled maps and immutable upstream files remain unchanged.

Authoritative `LoadGridsquare` work is limited to the known semi footprints.
It removes the old south boundary, adds seven rows of matching floor/roof and
side walls, and closes the new south end. The original north wall, switch,
entry and hidden generator at offset 14 remain. Containers, contents, dropped
items and player-built objects are retained. A plain per-square version marker
prevents subsequent loads from rebuilding a wall or floor that the player
removed after the upgrade. Existing custom flooring is preserved. Existing
safehouse records and permissions are not rewritten.

The north-facing decorative door overlays `f_rvinterior2_43` through `_55`
are removed throughout the original interior-map region. Inspection of the
bundled texture atlas confirms those orientations; west-facing panels `_40`
through `_42` remain. Only plain non-container IsoObjects are removed; actual
interactive doors, thumpable player construction, lights and storage survive.
This replaces the earlier limited depth workaround for north panels. Native
walls still provide the room boundary.

Host validation: 40 Lua sources, 14 translation dictionaries, eight Lua specs
and one Python spec. The focused regression covers all 25 metadata slots,
repeat loads, ownership retention, exact-ID handling, unchanged cargo and
interactive doors, preserved custom floors and later player demolition,
footprint bounds and server-only geometry mutations.

Native results and deployment are recorded below after the acceptance run.
Independent-client multiplayer, active safehouse expansion and Deck rendering
remain separate runtime checks; this change does not resolve the previously
recorded native multiplayer return anti-cheat blocker.

## Native Mac acceptance and remaining check

Build 42.21.0, isolated Tour installation, disposable
`RVInteriorRepair_FordLayout_20261022` cloned from the earlier Ford acceptance
world. The enabled vehicle/reference mods are the same as
`transcontinental-20261022.md`; an additional disposable `RVLayoutFixture`
contains only the acceptance code. Production saves and Workshop sources are
untouched.

The actual shipping repair passed all 39 floor/room checks, every native room
ID matched the original exact string `14355614654267411`, all 21 added floor
tiles used the expected wood sprite, the roof covered the extension, and all
three Ford north-panel objects were absent. A complete application restart
passed the same checks with an identical 93-entry container/item fingerprint.
The original canonical semi allocation remained instance 3. Selected evidence
is in `ford-room-layout-native-20261022.txt`.

Two automatic walks from the furnished old section timed out. That clone has
containers across the old rows, so a focused walk beginning inside the new
space was prepared without moving any furniture. The Mac locked at the next
Click to Start screen, preventing that last test. Movement through the extension,
a dropped item in the extension across reload, and a new round trip with this
layout are **pending**, not recorded as passes. The test-only app is left waiting
in the disposable world; the user was asked to unlock the Mac. Original Tour
preferences were restored byte-for-byte on disk. The guarded fixture remains
only in the disposable profile for continuation; no fixture ships in either
preview.

## Deployment

`./scripts/validate.sh` passes; `./scripts/sync-previews.sh` checksum-verifies
both common/ and 42/ on the isolated Mac preview and the known Deck Proton
path. A read-only process check confirmed the Deck game was closed. Mac preview
remains disabled and Deck enabled status is unchanged. Deployment did not launch
the Deck game or modify enabled-mod lists. Deck appearance/controller checks
remain user runtime coverage.

## Follow-up: missing extension walls

The user's next Deck screenshot exposed missing walls in the first expansion.
The version-two correction and the distinction between host/primary-source
verification and pending native wall checks are recorded in
`ford-wall-repair-20261022.md`. The earlier geometry pass did not validate wall
rendering or collision.
