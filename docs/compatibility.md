# B42 compatibility investigation

Target: the user's isolated Mac Build 42.21.0 snapshot. Initial status:
upstream imported; runtime compatibility unverified. No gameplay save migration
or production use is authorized by the setup.

## Findings from the subscribed 1.4.14 source

The main mod has 38 Lua files and 40 interior-map cells. Vehicle registrations
use fixed world entry coordinates and a 5-by-5 allocation grid with 60-tile
spacing. Room identity is stored under vehicle ModData.rvInterior and global
rvInteriorMod. Retain these contracts until migration tests exist.

Power synchronizes a hidden interior IsoGenerator with a native vehicle Battery
item, or the towing vehicle's battery. This differs intentionally from Camper
Van UI's independent camper batteries. Do not silently change this behavior.

The client wraps both native vehicle radial functions by calling the previous
implementation first. Both functions still exist in the installed B42 Lua.
The B42 game also still uses Vector3f.new and the three-argument IsoGenerator
constructor; their presence alone does not prove this mod's calls work.

### Map format is an early investigation gate

The imported 75_40.lotheader begins with `00 00 00 00`; the installed B42 vanilla
61_53.lotheader begins with `LOTH` and version 1. The installed vanilla map.info
states 8-by-8 chunks and 256-by-256 cells. This establishes a different on-disk
format, not by itself the absence of engine legacy support. The native test on 2026-10-20 confirms the loader rejects these maps with
`invalid chunk width 10x10`; conversion is required for this game snapshot. The downloaded
payload has no editable TMX/TBX/PZW map sources, only compiled map data and art.
Do not assume relabeling the folder or rescaling entry coordinates converts it.

### Entry/exit weaknesses to repair and test

- serverEnterInterior re-fetches the current nearby vehicle instead of using a
  validated transition identity; disappearance can cause a nil access.
- Commands select a local player via `onlineID % 4`, which needs replacement
  with an actual local-player lookup for split-screen and MP correctness.
- Return loading waits do not consume their retry budget while the square is
  nil, allowing an unbounded OnPlayerUpdate callback.
- Enter/exit boat compatibility accesses TickControl.main without first checking
  TickControl itself.
- The server entry handler checks safehouses but leaves important movement,
  occupancy, rear-door and proximity checks to the client. Audit all mutation
  commands and admin commands before claiming multiplayer safety.
- Generator creation, charge/fuel synchronization, B42 fluids, tile definitions,
  old vehicle scripts and loaded/unloaded behavior need native experiments.

## Milestones

1. Reproducible source baseline, metadata, provenance, local checks and preview
   deployment. No claims of a playable B42 port.
2. Verify map loading and custom tiles in a disposable world, with one explicitly
   supported vehicle available in the sandbox. Identify exact B42 loader/API
   failures. Add safe entry, exit, timeout/recovery and transition regressions.
3. Vehicle/room ownership across save/reload, parked/moved/towed vehicles,
   occupied/full seats, failed loading, missing vehicle and recovery.
4. Native power, batteries, sinks/roof water collection and interior inventory.
5. Controller/input compatibility, optional vanilla addon, then multiplayer
   authority, reconnects, safehouses and multiple independent vehicles.

## Validation record

Record host results separately from native runtime results. All in-game checks
are pending until a dated entry says otherwise. See docs/validation.md.

## First repair iteration — 2026-10-20

Host regression coverage now exercises online-ID routing for two local players,
unknown IDs, missing vehicles at entry, unloaded-square and missing-vehicle
return timeouts, duplicate return responses, optional boat callbacks and radial
eligibility calls. Repairs bound the return wait even while no square loads,
stop work immediately on timeout, tell the player about the failure, and replace
an earlier wait for the same local player. Radial eligibility now runs once per
menu opening rather than twice. Native behavior is still pending.

Inspection of the installed game archive also found legacy-related loader
identifiers (VERSION0, bgHasCell300 and hasCell300). Do not assume old compiled
maps need conversion solely from their header difference; verify actual loading.

## Second repair iteration — 2026-10-20

The server now rejects unauthenticated RVInteriorAdmin requests even when a
multiplayer server runs in debug mode; validates room-number bounds and target
vehicles; and applies native occupancy, rear-part access/lock and driver-motion
checks before allocating a room. Singleplayer debug administration remains
available. These are host regression results, not MP certification.

Repeated driver/seat events now share one vehicle movement watcher, which is
removed when a parked driver leaves or the vehicle is unloaded. Watchers ignore
updates for other local players. The original delayed updates for rolling
vehicles after the driver leaves are preserved.

See docs/native-20261020.md for the actual B42 map-format failure and the limits
of the native smoke run.

Sandbox translation tables in seven bundled locales were missing Lua table
separators. These have been repaired, and the host validator now parses all 14
translation tables alongside the Lua sources. Native translation display still
needs a follow-up check. Administrative replies now use actual local-player
matching too, rather than online-ID modulo arithmetic.

Research identified the game's built-in zombie.pot.POT converter and a public
example of invoking it: https://github.com/Unjammer/PZ_B41toB42-Converter . No
third-party executable or source from that project has been incorporated. The user approved the development-only helper on 2026-10-20. The original
compiled maps have now been converted with the game-native converter; see
docs/map-conversion.md. The mod itself remains Lua and native PZ assets.

Character-death cleanup now removes that character's pending return and driving
callbacks without disturbing another local player. Additional host cases cover
repeated room entry preserving one allocation and singleplayer debug tools
remaining available.

## Build 42 conversion and API repair — 2026-10-20

Converted all original map extents with the bundled engine converter, preserving
world coordinates. Coverage checks detected the converter's truncated far edges;
the launcher now extends its iteration bounds before conversion. Two corrected
runs produce identical output hashes. Nothing compiled ships with the mod.

The B42.21 translation loader uses JSON dictionaries, so the seven bundled
locales now have UI.json and Sandbox.json instead of legacy text files. Native
entry exposed the removed player:isNPC and battery:getUsedDelta APIs; the guard
is optional and battery reads use getCurrentUsesFloat. Entry/return now use the
native player:teleportTo function instead of removed setLx/setLy/setLz methods.
Host checks cover player selection/return and battery-preserving entry; dated
native results are recorded separately.


## Native transition and power follow-up — 2026-10-20

B42's native sendClientCommand delivers an empty table as nil. The strict command
boundary rejected finish-entry and start-exit, preventing generator startup and
return. Only those two payload-free commands now normalize nil to an empty table;
entry/admin requests still require their payload. A session-only native trace
confirmed this behavior, and host regressions cover both allowed and rejected cases.

The hidden native generator reports getMaxFuel() = 10 litres. The upstream
0..100 percentage scale caused setFuel(100) to clamp to ten, then recorded the
90-unit difference as consumption. Battery-to-generator accounting now uses ten
litres per full battery. Unversioned upstream fuelLevel/fuelUsage values convert
from percent to litres exactly once, marked powerVersion=2; batteryCharge and
batteryUsage remain unchanged. Host checks preserve pending changes on both sides,
check five-percent battery drain for half a litre, and reject double accounting.
This is a record migration, not certification of an imported B41 gameplay save.
The earlier unversioned B42 investigation world contains deliberately disposable
power state; validate fresh allocations with the final repair.


## KI5 Step-Van integration and requested Deck trial — 2026-10-20

Added exact identities for the installed '85 Chevrolet Step-Van, 26 Expanded
variants and SWAT. Existing Chevy/SWAT map pools, native parts and rear-only
entry rules are retained. Standard, Library and SWAT round trips passed in the
isolated Mac world; all 28 definitions load in native ScriptManager. Other
Expanded variants are template/registration checks, not individually played.
See installed-ki5-20261020.md for the full read-only KI5 inventory and remaining
integration candidates.

After the user explicitly requested enabling the repair in their latest Deck
save, the complete Sandbox/2026-10-05_21-22-57 save was archived and all 2,781
files verified against their source hashes. Only its mods.txt was then changed
to add RVInteriorRepair. The default mod list, map metadata, databases and other
save files are unchanged. The original RV Interior was not enabled. The game
was not launched; Deck/controller runtime behavior remains a user check.
Backup location and archive checksum are in deck-enable-20261020.json.

## Existing-save repair — 2026-10-21

The Deck trial revealed that mods.txt activation leaves an existing save's map
chain unchanged. The user's save was fully restored and the failed session
preserved separately. Entry now rejects missing map selection before allocation
or teleportation, and validates room/floor loading with bounded automatic return.
Fresh generators require a real B42 inventory item; native exceptions now stop
their tick callback and cannot block exit. Generator recreation preserves stored
energy instead of treating an empty new object as battery consumption.

The backup-first offline map setup changes only map_ver.bin and is idempotent.
Native Mac checks passed map setup/reload, previously unvisited Step-Van room
loading, generator creation/recreation, save/reload inside, correct-van return
and preserved 65-percent battery charge. Four Lua host specs and one Python spec
pass. See existing-save-20261021.md for evidence, recovery and remaining limits.

## Optional radial shortcuts — 2026-10-21

The client exposes enterInterior(player) and exitInterior(player), referencing
the same guarded requests used by the native RV menus. These are optional UI
entry points, with no dependency on another mod and no persistence changes.
Knox Deck/RadialReach can identify the actual enabled RV entry callback and
reuse it after fresh native menu validation. Its RV room-light shortcut uses
the current loaded room's switches and vanilla onToggleLight, preserving the
normal walk/toggle action. Larger muted hints use the game's controller glyph
style. Host request, eligibility, room-change and controller-layout checks pass;
native controller and switch reachability checks for this iteration remain
pending user gameplay verification.

## User Deck confirmation and further KI5 registrations — 2026-10-21

The user reports successful standard Step-Van gameplay, corrected cargo-box
rendering, Y entry/exit and X room lights. This is user-confirmed Deck coverage of
that vehicle, not a test of the other profiles.

Added exact registrations for two GMC vans, three enclosed F700 trucks and six
Campers! trailers. Host checks preserve canonical ownership/access contracts and
camper/tow battery priority. See ki5-expansion-20261021.md for room choices,
entry instructions and the separate native/deployment status.

## Native KI5 expansion — 2026-10-21

All 11 newly registered GMC/F700/Campers! profiles passed isolated Mac room,
power, light, ownership, parts/cargo and correct vehicle/seat return checks.
No further gameplay payload changes were required. The temporary runner was
removed and test preferences restored. The clean Mac preview matches source;
Deck synchronization timed out and remains pending. See ki5-expansion-20261021.md
for fixture controls, evidence and explicit native/controller/MP limits.


## Native Autotsar Bus B42 checks — 2026-10-21

The newly subscribed Autotsar Bus B42 1.4 and Tsar's Common Library B42 3.32
retain the existing School/Prison/Army script IDs; no payload patch was needed.
All three passed native Mac armour installation, roof-rack/toolbox transfers,
pre-entry unload controls, radial entry, furnished room/power/light checks,
correct bus/seat return, full-process save/reload, upgrade removal/reinstallation
and a second round trip. Parts/models/cargo and 65-percent batteries remained
stable. Mechanics-cheat setup does not certify normal crafting requirements or
costs. See autotsar-buses-20261021.md and its selected native evidence for fixture
corrections and precise limits. The temporary runner is removed, test settings
restored and clean Mac snapshot verified. Deck and native MP coverage remain
pending.

## Native split-screen checks — 2026-10-21

Two real local players with distinct online IDs passed shared and independent
bus rooms, a shared native fixture-container transfer, occupied-seat fallback,
single-charge battery accounting, crossed returns, full-process save/reload
and companion-death recovery. No gameplay patch was required. See
`coop-20261021.md` for native evidence, fixture details and controller limits.
This verifies the single-player local-command bridge; dedicated-server,
independent connections and Steam/WAN coverage remain separate.

## Independent native network checks — 2026-10-21

A loopback-only dedicated server and two separate Mac clients run successfully.
Administrator round-trip, native cold reconnect inside the assigned room and
concurrent shared-room entry are verified. The ordinary user is kicked by native
AntiCheatSpeed on return from the remote room; multiplayer readiness is blocked
until a supported server teleport integration is verified. Neither a direct
unexposed-native API attempt nor a three-second seating delay solved it, and
both experiments were reverted. See `network-20261021.md` and selected native
evidence. Native bench disassembly succeeded in the disposable administrator
room, leaving a plank and intact room/floor; no furniture repair was required.

## Semi-trailer size and north door overlays — 2026-10-22

The shared semi pool, including the Ford Transcontinental trailer, expands in
place from 3×6 to 3×13. Original room IDs, entry coordinates, allocation data,
containers and generator position are retained. All verified north-facing plain
decorative door overlays are removed from the original interior map region.
Host preservation checks and native floor/roof/exact-room-ID/cargo save/reload
checks pass; final movement and round-trip checks are pending because the Mac
locked during acceptance. Both previews are checksum-synchronized, with enabled
status unchanged. See `ford-room-layout-20261022.md` for scope and evidence.

## Missing extension wall correction — 2026-10-22

The first expansion used the texture-only IsoObject constructor, leaving its
walls unnamed and without map-tile properties. The corrected helper uses the
installed game's registered-tile constructor and rejects unnamed results.
Layout version 2 repairs already-expanded perimeters once without replaying
floor/roof work or changing cargo/ownership, and respects player replacement
boundaries. Host regression and installed native-code inspection pass; visual,
collision and movement checks are prepared but pending the Mac unlock. See
`ford-wall-repair-20261022.md`; the earlier floor/roof/cargo pass did not verify
walls.

## Centered entry and exterior ground mask — 2026-10-23

The Step-Van corner-spawn report exposed B42 teleportTo truncating the intended
half-tile coordinates. Entry and interior new-character respawn now center
current/previous positions after the native teleport, retaining allocation and
generator anchors. The original black exterior mask gains only RenderLayer=Floor
and diamondFloor, using the installed engine's floor pass instead of standing
object rendering. All other tile definitions, compiled maps and cargo remain
unchanged. Eight Lua and two Python host specs pass; no new in-game check is
claimed while the Mac is locked. Both previews are checksum-synced after Deck
game closure was confirmed; enabled status is unchanged. This also delivers the
pending semi-wall correction to the Deck. See `stepvan-entry-mask-20261023.md`.

## Native service-generator visibility — 2026-10-23

The user confirms the Transcontinental fix on Deck; the supplied photo shows
the expanded room's walls/floor and a visible service generator outside them.
The mod now uses native IsoObject.setDoRender(false) with render-cache
invalidation, following vanilla's object-hiding implementation. It applies only
to service generators at registered reserved coordinates, on SP creation/reuse,
square load and MP object delivery. No sprite, fuel, ownership or power state is
replaced and no recurring callback is added. Nine Lua and two Python host specs
pass. New visual/power/reload checks remain pending while the Mac is locked.
See `generator-visibility-20261023.md` for scope and deployment.

## Missing vanilla Chevalier registration — 2026-10-23

The reported Deck vehicle is the vanilla `Base.StepVan`; the previously
supported KI5 Chevrolet uses `Base.85chevyStepVan`. The repair now registers the
29 exact intact vanilla Step Van scripts using the original vanilla addon's
separate Chevalier room pool and existing unlocked rear-door access rules.
All 25 converted room floor/roof footprints match upstream. Eleven Lua and two
Python host specs pass, including the actual radial/API request path, locks and
independent room coordinates. Native Chevalier checks remain pending because
the Mac UI is locked. After user-requested sync and confirmed Deck game closure,
both Deck payloads were checksum-verified; enabled status is unchanged. See
`chevalier-stepvan-20261023.md` for diagnosis, scope and limits.

## Fixed Ford workshop home prototype — 2026-10-24

The enclosed Ford Transcontinental trailer now uses a dedicated 25-room pool
with identical living quarters, kitchen, pottery workbench, popsicle freezer and
stacked storage. Each room is 3×13 with a right-side aisle and no seating. Native
B42 map assets are authored from a checked-in layout; original converted cells
and upstream are unchanged. This is a fresh-world development prototype without
migration of previously allocated Ford rooms. See `ford-workshop-20261024.md`
for the layout, native acceptance evidence and deployment limits.

## Nomad Wheels naming and Ford supplies — 2026-10-24

The displayed mod name is now Nomad Wheels. Its technical selection ID, payload
path and original runtime namespaces remain unchanged; Maxwelt and RobRendell's
upstream attribution is retained.

The authored Ford home adds a wall medicine cabinet and one-time starter
inventories for tools, nails, combined magazines/beginner books, first aid,
clothes/repair supplies, cookware/water and optional Guns of Marz presets.
It reads no ZomBoy runtime data and adds no hard dependency on that project.
Native loot/load events mutate only the exact authored Ford targets on the
server/SP path. Persistent coordinate claims prevent repeated grants. Eight
empty black neighbor cells hide exterior terrain at the Ford map boundaries.
See ford-supplies-20261024.md for contents, the native transfer-rounding finding,
acceptance evidence and test/deployment scope.


## Approved survival homes and shared semi curation — 2026-10-24

The Ford adds a native military radio/table, dry pantry and stocked emergency
backpack, extinguisher, lights and batteries. Native transfers and full-process
save/reload preserve all 23 inventories and radio settings. The shared semi
pool retains all 25 identities while using only original living/mixed templates;
fresh native examples pass without changing the fixed Ford pool.

The approved Complete Repair Step-Van has an independent native 3×8 pool,
clear aisle, 18 storage compartments totaling 735, compact armory and survival
kits, with no TV or chairs. Exact vehicle rear entry/locks, power/light, all
normal transfers, loaded optional presets, full restart, bed Rest and repeat
round trip pass in disposable Mac Run20. Existing profile assignments are not
migrated under the user's unpublished-prototype exception. Other Step-Vans retain
their pools. See `stepvan-home-20261024.md`, `ford-survival-20261024.md` and
`semi-interiors-20261024.md` for evidence and fixture corrections. Mac/Deck
payload checksums pass; Deck/controller and independent-client MP remain separate.

### 2026-10-24 Step-Van follow-up

The Complete Repair home's approved revision swaps its bed/wardrobe sides,
places radio/table at A1 and the east-facing military locker at A2, removes the
popsicle freezer, and hangs the medicine cabinet over C7's bed tile. Storage is
675 across 16 native compartments; A4's steel floor cabinet now contains 15
cleaning items, including two empty buckets and native full cleaner/bleach
bottles. See [revision and native checks](stepvan-swap-20261024.md).

The separate original shared Chevy pool now omits cardboard-box and trashed
layouts, retaining empty, oak double-bed, cold-storage and bed/toaster themes.
Its 25 slot identities and room/square associations remain unchanged, with a
7/6/6/6 distribution; the 16 already-retained slots are tile-identical. Only nine
original ground footprints change. Complete Repair's fixed authored pool and
SWAT's separate pool remain independent. Reproducible curation is reapplied
by the converter and checked by the validator; an independent decoder compares
all target and unrelated tiles against immutable upstream plus native metadata
hashes. [Original catalogue and selection notes](stepvan-interior-options-20261024.md)
retain the six-layout image as historical context.

### 2026-10-24 Six-crate Step-Van revision

The Complete Repair C side now has six unstacked 60-capacity wooden crates at
C1–C6 before the C7–C8 bed, replacing the former stack and C4 steel pair. Each
crate has a themed near-full kit retaining all original supplies. Total native
storage is 695 in 16 compartments. The entry/light shifts one tile to clear B1;
its generator offset compensates so the reserved generator's absolute position
remains unchanged. The 25 room identities/floor origins and existing vehicle
assignment data remain intact. See [layout, stock and checks](stepvan-crates-20261024.md).
