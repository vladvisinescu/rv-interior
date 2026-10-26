# Approved Cortado export — isolated Mac game check

The user requested in-game checks of the approved Nightcap, Sunbrew and Critical
Brew exports on 2026-10-26. The test uses Build 42.21.0 in the isolated Tour
under `/Users/visinescu/Applications/PZ Testing/`, with new disposable world
`RVInteriorRepair_CortadoAudit_20261026_Run36` cloned from disposable Run31.
At that initial Run36 stage, canonical `common/` and `42/`, the normal game,
production saves and the Deck were unchanged. No enabled-mod list was edited.

The exact candidate files are the three-edition package recorded in
[cortado-approved-export-20261026.md](cortado-approved-export-20261026.md).
Before testing, checksum parity confirmed that the Tour mod snapshot matched
canonical source. Only the two compatible body/driver FBXs and four textures
per edition were overridden in that snapshot. All 18 candidate hashes were
checked after each helper change. Old installed assets were retained under
three test-only reference IDs, with their matching original textures and the
same scripts, shaders and handed wheels.

## Native interactions and persistence

All three editions pass normal Open/Close, normal driver-seat entry and exit,
locked-opening rejection, unlocked recovery, window open/close state, and
removal/restoration of the native driver-door item. These use vanilla timed
actions for opening/closing and entry/exit. Window/item probes change native
part state directly and are recorded separately from actor actions.

The first sequence completed Nightcap and Sunbrew, then rejected an occupied
Critical Brew slot before creation. The proximity guard correctly stopped an
overlapping fixture. A bounded search over five candidate X positions found a
clear slot while preserving the outside/free footprint and ten-tile vehicle
clearance. Critical Brew then completed the action sequence. No asset change
was required for the fixture problem.

Nightcap's final open state was saved through normal Quit to Desktop and a full
process restart. The same marked fixture rendered with its driver leaf still
open. Normal Close succeeded after reload. Fixtures are matched by their
review-owned marker, script and location; the test does not depend on durable
session vehicle IDs.

`tools/cortado/review-native-smoke.lua` is a development-only controller guarded
by the exact disposable world and singleplayer mode. It is never shipped in
`common/` or `42/`. Generated helper configurations, saves, complete console
captures, preferences and evidence remain under ignored
`.local/cortado-review-game-20261026/`.

## Render timing method

The reference/candidate comparison uses the same world, camera, physical slots,
noon setting, game speed and 1280x800 resolution. Zoom 2 shows the three-vehicle
fixture; the outer vehicle is partly clipped/occluded in the working view. Each run has ten seconds of warm-up and twenty seconds of
OnRenderTick wall-interval samples. There are three paired repetitions with
alternating order for one vehicle, then three vehicles. The one-vehicle case is
Nightcap; the three-vehicle case contains all three editions. Review-owned
fixtures are replaced between runs. Existing unrelated world objects remain
constant. The helper rejects interrupted render intervals over one second.

The 60 FPS cap and VSync-off setting are retained. These are callback intervals,
not GPU timings, frame-present measurements or independent rendering counters.
A capped result can establish this small fixture's behavior but cannot quantify
uncapped GPU headroom or certify large fleets, Deck performance or multiplayer.

All twelve timing runs completed with zero duplicate callbacks. The standard
actor debug-state overlay remained present for both reference and candidate
samples. The working screenshot was captured during a reference warm-up.

| Vehicles | Reference median run mean | Candidate median run mean | Run p95, both sets | Paired mean change |
| --- | ---: | ---: | ---: | ---: |
| One | 16.6669 ms | 16.6678 ms | 18 ms in all runs | −0.167% to +0.093% |
| Three | 16.6808 ms | 16.6825 ms | 18 ms in all runs | −0.088% to +1.179% |

The final three-vehicle candidate repetition contains a 245 ms maximum hitch;
its paired mean is 1.179% slower. The other distributions remain close to the
60 FPS cap. The Mac was found locked when attempting the rear-view inspection
immediately after capture. There is no synchronized OS lock timestamp, so the
hitch cannot be attributed confidently to the assets or the desktop transition.
These results remain a limited capped observation, with uninterrupted unlocked
benchmark provenance unproven. They do not establish uncapped performance.

## Visual review and closure

The native views show each edition retaining its paint, opaque cab glass and
corrected compact roof equipment. Nightcap's driver leaf, mirror and trim move
with the native door, and the open leaf remains visible after cold reload.
An opposite-heading Nightcap fixture exposes the rear spare/carrier, rear entry,
ladder and passenger side. Critical Brew was also viewed from that heading.
Ordinary working views retain the debug overlay and vegetation/nearby-object
occlusion; the final Critical Brew rear capture additionally has an inventory
overlay. These are bounded appearance observations, not inspection of every
surface or new passenger/rear animation acceptance.

Evidence: [all-edition native actions](evidence/cortado-approved-game-20261026/native-actions.txt),
[cold reload and timing](evidence/cortado-approved-game-20261026/native-cold-reload-and-timing.txt),
[computed timing results](evidence/cortado-approved-game-20261026/native-results.json),
[reloaded Nightcap](evidence/cortado-approved-game-20261026/nightcap-cold-reloaded-open.png),
[Critical Brew](evidence/cortado-approved-game-20261026/criticalbrew-native-actions.png),
[Sunbrew](evidence/cortado-approved-game-20261026/sunbrew-final-native.png) and
[Nightcap rear/passenger view](evidence/cortado-approved-game-20261026/nightcap-rear-native.png).
`report-native-review.py --negative-controls` rejects incomplete timing,
a missing paired sample and a lost saved-open state. The report preserves the
hitch and desktop-state uncertainty. Full project validation passes 20 Lua and
18 Python host specifications; both development scripts pass syntax checks.

The Tour quit normally after inspection. Exact `common/` and `42/` checksum
parity is restored; the temporary controller and reference assets are absent.
Display preferences and latestSave match their original backups byte-for-byte,
with no intervening preference changes and unchanged enabled-mod lists. See
[cleanup record](evidence/cortado-approved-game-20261026/cleanup.json).
The disposable Run36 save is retained as test evidence. No Deck access, game
launch or deployment occurred outside the isolated Mac sandbox.

The compatible three-edition export now has native driver-action and cold-reload
evidence. At that checkpoint canonical payload promotion remained separate, as do native
passenger/rear binding, broader damage/physics/interior checks and an uninterrupted
uncapped performance comparison. COD-123 remains In Progress for its wider scope.

The local PZ MCP skill was discovered during this work, but no live bridge tools
were connected to this chat. Testing used the existing native controller and
Computer Use. [MCP workflow feedback](pz-dev-mcp-cortado-feedback-20261026.md)
records the capabilities that would reduce manual fixture/capture/lifecycle work.

## Subsequent canonical integration and user review

The exact staged candidate was promoted into canonical source and passed full
host validation. Fresh disposable Run37 completed all forty native action steps
for the three editions. The user then identified grass/foliage visible through
the open cab and requested concealed front hinges. That blocked visual
acceptance despite the action pass. Run37 was normally closed, its helper
removed, payload parity restored and both preferences restored byte-for-byte;
no enabled list or Deck state changed.

The subsequent [cab revision](cortado-concealed-cab-20261026.md) adds the missing
inner enclosure and recessed front hinge pockets, and re-exports all three
editions. Fresh disposable Run38 is the canonical native verification and
requested Nightcap demo. Run36 timings describe the earlier candidate only.

## Final clean-seam build — Run39

The user rejected Run38's open-looking hinge covers. The final build removes
all visible front hinge hardware/covers and restores the original door skins
and returns around the hidden inboard pivot. All three canonical variants were
exported and imported independently, fully host-validated, and synchronized to
the isolated Mac with checksums. The Deck remains untouched.

Fresh `RVInteriorRepair_CortadoCleanSeam_20261026_Run39` completed all forty
native steps: normal driver Open/Close, entry/exit, locked rejection and unlocked
recovery, plus native window/item state probes for all three editions. Nightcap's
open state survived normal Quit to Desktop and a full process restart. Normal
Close and Open then succeeded after reload. The second Close also cleared the
native F6 actor-debug overlay before the final capture.

The closed native view has a continuous painted front corner/seam with no
projecting covers. The open view shows the opaque inner cab backing/floor over
the same grass fixture. Foreground plants still occlude parts of the exterior
in these ordinary game views; this is bounded visual inspection, not exhaustive
rendering or performance certification. Earlier Run36 timing results do not
measure this final revision. Passenger/rear binding, wider runtime checks and
COD-123's broader vehicle scope remain open.

At the user's request Nightcap was left in PZ RV Tour, paused with its driver
door open and a native key added to the test character. The controller detached
its key handler; its temporary Lua file was removed and exact canonical
`common/` and `42/` parity verified, including directory metadata. Default,
source-world and Run39 mod lists are unchanged. No further game input was sent
after the handoff. The active demo is deliberately left running; display
preferences and latestSave backups remain under
`.local/cortado-clean-seam-game-20261026/preferences/` for restoration after a
normal user exit using that directory's `cleanup.py`. This is an explicit live
demo handoff, not a claim that post-exit preference cleanup already happened.

Evidence: [forty native steps](evidence/cortado-clean-seam-20261026/native-actions.txt),
[cold reload and handoff](evidence/cortado-clean-seam-20261026/cold-reload-and-handoff.txt),
[native result/scope](evidence/cortado-clean-seam-20261026/native-results.json),
[closed native seam](evidence/cortado-clean-seam-20261026/nightcap-cold-closed.png),
[open demo](evidence/cortado-clean-seam-20261026/nightcap-demo-open.png),
[host/Mac sync](evidence/cortado-clean-seam-20261026/host-and-mac-sync.txt) and
[source/export/import preservation](cortado-concealed-cab-20261026.md).

## Fitted ladder and lighter roofs — Run40/Run41

The user confirmed the Mac reload was available. Run39 exited normally; the
user's later display/preferences were retained rather than blindly restoring
its obsolete pre-demo baseline. Run40 verifies the fitted ladder, all three
housing palettes and focused native Nightcap open/close. A vanilla Step Van at
the same owned fixture tile also shows foliage over opaque vehicle surfaces;
vegetation remains a native rendering limitation, not a claimed mesh repair.
The user's further roof feedback produced a medium dusty-plum Nightcap roof;
fresh Run41 cold-loads that final color-only follow-up with readable crown and
shoulder shading. Geometry/support textures and both cream-edition palettes
match the first detail pass.

The exact coverage, comparison limitations, checksums, exports and clean demo
handoff are in [the detail-pass record](cortado-details-20261026.md). Nightcap is
paused and available in disposable Run41 with a real key; temporary controls and
helper are removed, latest-save selection restored, and both Tour payload roots
match source. No Deck launch/deployment or new native MP/controller result is
claimed. Earlier forty-step acceptance remains specific to its dated build.

## Subsequent six-variant delivery

The approved Pewter repaint and three new stock bodies are tracked in
[the six-variant record](cortado-six-variants-20261026.md). Existing native
Run39–41 results remain specific to those builds. The new delivery records
fresh export/import/host checks and requested Mac/Deck checksum synchronization
separately; it does not claim a new six-vehicle gameplay or Deck runtime pass.
