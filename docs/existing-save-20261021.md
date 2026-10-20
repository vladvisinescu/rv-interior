# Existing-save failure, recovery and repair

The requested Deck trial exposed two gaps not exercised by the earlier new-world
Mac tests. Enabling RVInteriorRepair in mods.txt does not add vehicle_interior to
an existing world's saved map chain. The player reached the correct interior
coordinates, but the engine generated wilderness there. The entry wait accepted
any loaded square. A missing hidden generator also reached the upstream
IsoGenerator.new(nil, ...) constructor, which throws in B42.21; that exception
prevented the retry counter and cleanup from running (292 repeated exceptions).

## Recovery

The Deck game was closed. The entire requested save was restored from the
pre-test archive and all 2,781 files matched their original hashes. Mason Peyton
was alive at (7142.14306640625, 6133.4404296875, 0), replacing the failed session's
position (24660.775390625, 12361.5859375, 0). The failed save and logs were moved
outside Saves to Backups/RVInteriorRepair/20261020T212934Z-failed-deck-session.
Repair selection was removed from that save and the default mod list pending
this fix. The source archive checksum remains in deck-enable-20261020.json.

## Changes

- Both the authoritative entry boundary and client response reject a world whose
  selected map chain lacks the exact vehicle_interior folder. No room or battery
  mutation occurs on rejection; the player receives a setup explanation.
- Entry waits require the expected tile, floor and room. A bounded failed wait
  requests return automatically. Repeated responses and character death clean
  up the old wait; another local player's updates cannot consume its budget.
- Fresh generators use instanceItem("Base.Generator"), matching the installed
  native game's generator examples. Retry budget is consumed before native work;
  errors remove the callback. Power initialization errors cannot block exit.
- Recreating a missing hidden generator restores its recorded energy baseline.
  Testing caught the otherwise-empty new generator being mistaken for battery
  consumption; the final fix preserves pending battery changes and legacy units.
- scripts/prepare-existing-save.py is an offline development tool for world
  version 249 (verified B42.21). With the game closed, it creates and verifies a
  complete backup, prepends the interior map while preserving every other map
  and trailing metadata byte, atomically replaces map_ver.bin, then verifies
  that every other save file is unchanged. It does not enable mods or launch PZ.
  Already-prepared saves are unchanged; unknown formats and challenge-only map
  chains are refused. This is map selection setup, not a migration of upstream
  room ownership or inventory records.

Example for a disposable local world:

```sh
python3 scripts/prepare-existing-save.py --game-closed \
  --save '/absolute/path/to/Saves/Sandbox/DisposableWorld' \
  --backups '/absolute/path/to/Backups/RVInteriorRepair'
```

Do not apply it while the game is running. A save that already generated bad
interior-region chunks must first be restored from its pre-test backup; the tool
does not delete or replace saved chunks. Use an explicitly authorized save and
retain the full backup. Existing room records are not rewritten.

## Native verification, 2026-10-20/21

Isolated Mac B42.21.0 4a0e9546ec. New disposable world:
Sandbox/RVInteriorRepair_ExistingSave_20261020. Only damnlib, the KI5 standard
Step-Van, RadialReach and RVInteriorRepair were selected. No production save was
loaded. Zombie population was zero. Final checks ran at 1280x800.

Observed through native commands and the normal RV command/streaming paths:

1. Missing map selection rejected entry at the rear, preserving position and
   leaving rvInterior unassigned.
2. A real native TrunkDoor interaction entered room 14 and returned outside.
3. A saved world with only Muldraugh, KY selected was prepared offline. The tool
   verified a 668-file full backup and changed only map_ver.bin. On reload the
   active chain was vehicle_interior;Muldraugh, KY, with the player's saved
   position unchanged. A second van allocated previously unvisited room 8 and
   streamed native room geometry successfully.
4. A 65-percent battery powered its generator at about 6.5 litres. Removing the
   hidden generator and finishing entry recreated a different active generator
   with the stored 6.5-litre baseline. No nil-item constructor exception occurred.
5. Saving inside room 8 and restarting the entire game preserved the floor,
   room, generator fuel and activation. Exit found the correct van/room despite
   its session ID changing to 255. Battery charge remained 0.6499999761581421.
   Reload without a remembered entry seat uses upstream's available-seat fallback.

Selected observations are in native-existing-save-20261021.log. The other test
van (room 14) retains deliberately depleted pre-fix power state from the test
that exposed recreation accounting; it is not the final room-8 result. Manual
console setup mistakes and a duplicate exit probe are separate from payload
execution. Converted surroundings still report some missing legacy vegetation
sprites; interior floor/room geometry is present.

Four Lua host specs plus one Python spec pass, including the failure paths,
split-screen callback ownership, energy-preserving generator recreation and
backup/map-list preservation. Host checks do not certify MP or controller input.
The isolated game was closed and default.txt/options.ini restored byte-for-byte
afterward.

## Requested Deck deployment and cleanup, 2026-10-21

After the user quit the Deck game normally, the repaired payload was deployed
and checksum verified. The offline tool verified a new full 2,781-file backup
before preparing the restored save's map chain. Separate backed-up changes
enabled RVInteriorRepair globally and in Mason Peyton's save; neither original
RV Interior ID is enabled. The character remains alive at the original
7142.14306640625, 6133.4404296875, 0 position. See deck-repair-20261021.json for
backup paths and hashes. No Deck game was launched; gameplay verification is
pending the user's next session.

Cleanup removed an unused missing-map modal translation from all seven locales
and the obsolete empty test placeholder, and refreshed stale validation/status
documentation. No backup or build artifacts were found in the shipped payload.
An obsolete 436-MB temporary conversion staging folder and duplicate local raw
Mac phase logs were moved to recoverable macOS Trash under
RVInteriorRepair-cleanup-20261021. Full save recovery archives, the failed Deck
session evidence, immutable upstream sources and reproducible converter tools
were retained. Final Mac and Deck payload checksums match after cleanup.
