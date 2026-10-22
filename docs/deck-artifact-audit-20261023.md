# Steam Deck artifact and log audit — 2026-10-23

Requested inspection across RV Interior Repair and other installed mods. This
was a read-only SSH audit of the established Steam/Proton Zomboid directory,
its mods/, Logs/, Lua/ and newest saved screenshot, plus filenames under the
52 installed Workshop item directories. No game was launched. No Deck files,
mod selections, Workshop sources or saves were changed or deleted.

## Files and deployed payloads

Nine local mod folders were scanned: RVInteriorRepair, RadialReach (Knox Deck),
SaveManager, ZomBoy, ZomBoyStasis, ZomBoyVector9, CamperVanUI, DeckHotbarTouch
and the game's examplemod. No Java classes/jars/sources, test fixtures/probes,
temporary build folders, editor backup candidates, OS metadata artifacts or
case-insensitive path collisions were found in those payloads. Known temporary
RV fixture names were also absent from the deployed local Lua contents.
This is an artifact inspection, not a full code audit of those other projects.

Seven default.txt backup copies sit beside the mod folders. They are recovery
artifacts outside the active payloads and were retained. Workshop Tsar's Common
Library contains EventsTester.lua.bak and ConsoleCommand.lua.bak; those original
Workshop files were retained. Four DEF89 template_DEF89_console.txt matches
are actual vehicle-script filenames, not console-log debris. No cleanup was
necessary within RVInteriorRepair.

A fresh `rsync -acni --delete --exclude=.DS_Store` comparison of both exact
RVInteriorRepair/common/ and 42/ directories returned no differences against
gameplay commit 891dc32. The default list enables RVInteriorRepair and does not
enable original RV Interior, CamperVanUI, DeckHotbarTouch or either ZomBoy
experimental extension. The installed folders alone do not establish which
mods an individual saved game uses.

## Recent logs

Inspected console.txt, eight newest DebugLog files, that_damn_client.log and
console_ata2tuning.txt. The last completed session started 22 October at 23:54
and ended 23 October at 00:06:40 with normal save/exit markers. It predates the
latest RV payload sync and cannot verify the new entry/mask or semi-wall fixes.

No exception attributed to RVInteriorRepair, RadialReach or SaveManager appears
in that completed session. Its log includes in-game focus changes for Knox Deck
and ZomBoy and no gameplay-phase exception after startup. This is sampled log
evidence, not certification of every feature or visual state.

The preceding failed startup, at 23:51, reports a failed ZomBoy_RoadReadyView
require and a fatal missing media/lua/client/zomboy_roadready.lua error. Both
RoadReady files are present now, their current require targets match, and the
later completed session has neither missing-file error. The historic crash is
real; its cause beyond the missing-file report is not established by this audit.
No ZomBoy patch was made here.

Other remaining startup issues include:

- Missing vehicle templates: B700SideStorage, B700Mudflaps, DAMN80manKat1,
  KI5CRStabilizerB16, DAMNSpareTireRoof and BUSHTires.
- Ford Transcontinental imports of old Vehicles/ISUI/ISCarMechanicsOverlay and
  Vehicles/ISVehicleMenu paths.
- Three EricVehicleSpawnBalance tooltip formatting failures (UnknownFormatConversionException).
- Missing weapon/model skeleton bones, font-page errors, native recipe/icon
  warnings and Autotsar tuning tool-identifier warnings.
- A duplicate mainland room at 10707,9484 and four invalid saved room metaIDs in
  cell 25,33. These locations are outside the remote RV interior region. The
  warnings recur in earlier sampled sessions; no save-metadata repair was attempted.

These findings do not establish visible breakage or justify editing Workshop
sources. They remain separate follow-up candidates.

The newest saved screenshot (22 October, 22:34:49) shows exposed exterior ground
at a semi room edge, consistent with the shared black-mask problem addressed
by 891dc32. It predates that correction and cannot verify it. Other mods'
rendering cannot be certified from this single saved view.

Raw copied logs and audit inventory remain ignored under .local/ rather than
being committed with potentially private session details. The original Deck
evidence remains intact.

## Work-session recap, 22–23 October

- Added the Ford enclosed trailer registration while retaining the canonical
  semi allocation and rear-door access rules (17a653f). Native parked Mac
  entry/return passed before the lock prevented later acceptance.
- Expanded the shared semi pool from 3x6 to 3x13 and removed north decorative
  door overlays, preserving room IDs, ownership and cargo (bc20a2c). Native
  floor/roof/room-ID and cargo reload checks passed; final movement is pending.
- Corrected extension-wall construction to use registered native tiles,
  including one-time recovery of version-one layouts (cab5738). Visual/collision
  acceptance is pending while the Mac is locked.
- Centered interior arrivals after B42's integer teleport and corrected the
  shared exterior mask's floor rendering classification (891dc32). Eight Lua
  and two Python host specs pass. New in-game appearance checks are pending.
- Checksum-synchronized Mac and Deck common/ and 42/ after Deck game closure,
  including the previously pending wall repair. No enabled lists or saves changed.
- Completed this cross-mod artifact/log audit without modifying other projects.

The work session crosses midnight; the recap deliberately includes 22 October
work rather than implying every listed commit was made on 23 October.
