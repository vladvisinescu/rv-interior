# Deck loading investigation, 2026-10-21

The user reported slower boot, save loading and interior transitions, possibly
improving on subsequent use. Logs were read over SSH without changing a running
game. Cold-cache effects are plausible but unmeasured; do not attribute every
delay to this mod or claim an overall speedup from the following samples.

## Observed Deck timings

| Recorded stage | Earlier session, Oct 20 23:19 | Latest session, Oct 21 00:25 |
| --- | ---: | ---: |
| Networking initialization to `Game booting` | 46.547 s | 45.651 s |
| Native reported game/save loading | 35 s | 36 s |
| Meta-grid directory scan | 0.410 s | 0.445 s |
| Meta-grid loading | 10.488 s | 10.881 s |

The earlier log is retained in the failed-session recovery archive. Its initial
boot did not load RVInteriorRepair globally; its later save load did load the
repair, but lacked the interior map selection and subsequently failed. The new
session loads the repair globally and selects the converted interior map.
These are different sessions, not a controlled enabled/disabled benchmark.
They establish reference timings only. The latest log interval from loading
the RV texture pack to the next pack is about 6 ms; this excludes map loading
and cannot establish the mod's total cost.

Most initial boot time spans whole-game scripts, clothing, Lua, and models.
This mod adds about 56 MiB of map data, but does not eagerly load all rooms from
Lua at startup. Map streaming and engine metadata loading require separate
measurements before changing assets. Preserve all existing room coordinates,
ownership and contents; removing rooms or moving their map is not a safe
optimization for an existing save.

## Bounded return-search improvement

After the return square streams in, the client previously searched just one
loaded vehicle per player update. Busy areas could add seconds even when the
correct van was already loaded. It now checks at most eight candidates per
update, preserves canonical vehicle/room matching and refreshes its snapshot
after each pass. It keeps the existing timeout and per-player cleanup.
It does not retain a live native iterator between updates.

A host regression starts with 160 unrelated vehicles, then streams the target
in immediately after the first snapshot. Return completes in 41 own-player
updates, versus 321 under the previous algorithm. Every update is bounded to
eight candidates, another local player's updates do no work, and completion
acknowledges once. The regression was also run against the previous client and
correctly rejected its excessive delay. The complete validator passes.

This reduces the search component of exiting. It does not accelerate terrain
streaming, game startup or save loading. Native Mac and Deck timing measurements
for this iteration remain pending; host update counts are not measured FPS or
seconds. After the user quit the Deck game and process closure was verified,
the isolated Mac and Deck runtime copies were synchronized and checksum
verified. The Deck remains globally enabled; mod lists and saves were unchanged.
