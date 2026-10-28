# Cortado native crash cracks and smashed glass — 28 October 2026

Status: **Run68 native Mac pass complete**; broader COD-116 acceptance remains
In Progress. Run67 is an excluded setup pilot. No gameplay payload changed.
KI5 remains the read-only implementation reference; no KI5 assets were copied.

## User acceptance update — 28 October

- [x] Physical Steam Deck driving feel: the user reports having tested these
  vehicles on Deck and that they feel good to drive so far. Recorded as passed
  user driving acceptance, separate from the instrumented Mac evidence below.
- [ ] Multiplayer testing: explicitly **deferred by the user for another time**;
  it is not a remaining gate for this Cortado pass.

This feedback accepts driving feel; it does not add a claim of an exhaustive
controller-menu, performance, or multiplayer test suite. The historical Run68
scope qualifications below describe that Mac run, not a pending Deck drive test.

## Actual impact result

Build 42.21.0, disposable singleplayer world
`RVInteriorRepair_CortadoCrash_20261028_Run68`, canonical baseline `0e61012`.
Grey equipped `Base.Cortado65Nightcap`, native factory item IDs retained.
The helper verified an 80 m loaded outside/free road corridor, native blocked/
window edges and nearby vehicles, then measured settled forward X/Z `(1,0)`.
Subject origin `(10630,9943)`, owned vanilla StepVan target `(10710,9943)`.
Resolved physics: zero additional shapes, existing chassis collision enabled.
Factory preparation repaired only the newly created test fixtures. All 40 part
conditions were 100; factory key and ordinary native driver entry were used.

Three impacts used normal W/S/Space input, with god mode off and console text
entry unfocused. No force, velocity, condition, repair, vehicle-control or script
physics changes occurred during any monitored segment. A bounded diagnostic
sampled at about 4 Hz and paused 750 ms after native condition loss.

| State | Windshield | Engine cover | Both front headlights | Left door/window |
| --- | ---: | ---: | ---: | ---: |
| Factory | 100 | 100 | 100 | 100 |
| First impact | 81 | 84 | 84 | 100 |
| Second impact | 64 | 70 | 69 | 100 |
| Third impact | **43** | 51 | 48 | 77 |

The four recorded segments are impact one (42 samples, sampled maximum
59.669 km/h), reverse/brake reposition (157 samples, 27.085 km/h, timeout with
no condition loss), impact two (38 samples, 62.850 km/h), then reverse/brake/
forward impact three (86 samples, 61.110 km/h). Maxima are sampled speeds,
not precise instantaneous contact speeds. Every sample has god mode false and
text entry false. All 40 before/after snapshots and fitted item IDs are in
[segments.json](evidence/cortado-crash-visuals-20261028/segments.json).

Every segment's AFTER snapshot equals the next segment's BEFORE snapshot,
including condition, item ID and destroyed state. This independently verifies
that parking, re-entry and the setup alignment between impacts did not reset
or add part damage. No fitted item was replaced during the crash sequence.

The third impact crossed the installed first-damage matrix threshold (40–59),
producing visible windshield cracks in the actual game:

![Native Mac game: cracks produced by impacts](evidence/cortado-crash-visuals-20261028/run68-cracks-native.jpg)

After impact two turned the car, it was parked and backed away normally.
Two setup attempts failed to change its settled forward vector. The successful
unoccupied setup disabled physics temporarily, alternated debug angles 89/90°
to force a fresh update, reactivated physics and measured X/Z `(0.9999986,0)`.
The existing angle setter can skip a requested cached angle even after physical
yaw changes. Only the owned test car was aligned, clear of the target; the
subsequent native snapshots verify unchanged damage/items. This controlled
fixture setup does not establish ordinary steering or road-handling acceptance.
A long console command was rejected before execution; short commands succeeded.

## Ordinary native glass-break action

After the crash sequence, the normal mechanics callback queued exit, walking
to the engine area and opening the mechanics UI. The UI showed windshield 43%.
Right-clicking that actual row exposed **Smash Window**; selecting it performed
the installed `ISVehiclePartMenu.onSmashWindow` / `ISSmashWindow` action.
No diagnostic called `window:hit`, `addDamageFront` or `setCondition` to produce
this result. The ordinary action also scratched the unarmed disposable player.

Readback after the action: windshield condition **0**, fitted item **missing**,
window **destroyed=true**. All other 39 part snapshots exactly match the final
crash snapshot. The native UI and resulting clear aperture are archived:
[menu](evidence/cortado-crash-visuals-20261028/run68-smash-menu.jpg),
[result UI](evidence/cortado-crash-visuals-20261028/run68-smash-result-ui.jpg).

![Native Mac game: windshield destroyed by Smash Window, guard bars retained](evidence/cortado-crash-visuals-20261028/run68-broken-native.jpg)

These are separate results: **crashes produced cracks; the normal Smash Window
action destroyed the glass**. This pass does not claim a crash alone reduced
this windshield to zero, cold persistence, all-six-variant physical acceptance,
real-time mesh dents, armour protection/balance, towing/occupied-room behavior,
multiplayer, physical Deck/controller or performance acceptance. Run50/56 remain
separate controlled visual evidence for the broader glass matrix.

## Known plough collision limitation

The actual first-impact image shows the red van passing through the visible
blade until the original chassis fronts contact. The user independently
reported the same clipping with a close-up. This is direct evidence of the
existing limitation, not successful plough collision:

![Native Mac game: visible plough overlaps the target](evidence/cortado-crash-visuals-20261028/run68-contact-1.jpg)

The plough remains removable and its extra collider remains intentionally
Backlog in [COD-185](https://piurel.atlassian.net/browse/COD-185), following the
user's selected direction. No rejected static hull, permanent-blade behavior
or Java extension was promoted. The [Run65 study](cortado-collision-20261028.md)
explains why static script boxes do not follow removable part state.

## Excluded Run67 and corrected diagnostic

The first candidate search found no clear loaded lane and created no car.
The loaded road was bounded near existing copied vehicles. A one-line owned
helper revision allowed western origins, and only the disposable player was
moved to load that road. The original helper and both hashes were retained.

Run67 then mixed live Lua reload, F4 console attempts and setup recovery.
Repeated startup callbacks/player relocation, a failed target creation and
entry recovery made it unsuitable for acceptance. No monitored impact segment
from Run67 is accepted. Do not infer an isolated root cause for those callbacks
from this run. Its [excerpt](evidence/cortado-crash-visuals-20261028/excluded-run67.txt)
and full ignored console are retained; the game quit normally and its exact
fresh snapshot was restored before starting Run68.

Run68 used a fresh source-save clone, the measured western road origin, native
grave-key console, no live Lua reload and idempotent startup/alignment guards.
A finished callback is inert even if it was already queued when removed. Host
coverage checks duplicate startup delivery and a late removed setup callback,
plus context/player changes, god-mode changes, timeout, native read/final-
snapshot failure and the condition-loss observation delay. Another world/player
is never paused by teardown. These host checks are distinct from native evidence.

## Evidence, cleanup and handoff

The [native excerpt](evidence/cortado-crash-visuals-20261028/native-excerpt.txt),
[structured segments](evidence/cortado-crash-visuals-20261028/segments.json),
[hash proof](evidence/cortado-crash-visuals-20261028/proof.json) and exact cleanup
receipts for [Run67](evidence/cortado-crash-visuals-20261028/cleanup-run67.json) /
[Run68](evidence/cortado-crash-visuals-20261028/cleanup-run68.json) are committed.
Full consoles, exact helper revisions and fresh session inventories remain
ignored under `.local/cortado-crash-visuals-20261028/runtime-run67` and `runtime-run68`.
The current one-shot preparer/helper belong to completed Run68; never replay
cleanup or reuse an attempt identity over a later resource owner.

Both runs quit normally. Their exact pretrial common/42 payloads and
options/latestSave preferences were restored; source Run41 and enabled lists
were unchanged and the owned helper was removed. Blender/gallery, Deck and the
existing keep-awake helper were untouched. No payload changed, so no Mac/Deck
sync was needed. After verified cleanup, the user-requested notification told
**Isolated PZ launchers and focus-independent…** to resume. No further native
UI/game operations occur in this pass after that handoff.

Validation: `./scripts/validate.sh` passed upstream hashes, 52 payload Lua
parses, 16 translation dictionaries, 25 Lua specs and 28 Python specs. The
helper parses with the configured `luac`; the preparer compiles as Python.
All evidence hashes, 40-part snapshots, stable crash item IDs, inter-segment
continuity and the single post-smash part change were independently checked.
