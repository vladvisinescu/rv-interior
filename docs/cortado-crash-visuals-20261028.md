# Cortado stronger-impact follow-up — prepared, not run

Status: **offline preparation only**. Run67 has not been prepared in the Mac
sandbox or launched. The user reported that another session may take focus;
native keyboard/mouse driving is therefore held while resource ownership is
uncertain. Blender, Deck and the keep-awake helper are untouched.

The preceding [Run66](cortado-impact-20261028.md) observed genuine low-severity
native damage, but conditions stayed above the installed game's first visible
damage threshold (40–59). It does not establish crash-produced cracks or
shattering. Existing controlled damage/glass appearance evidence remains
separate. KI5's installed vehicles remain read-only implementation references;
this pass introduces no copied assets, recipes or new protection behavior.

## Prepared experiment

`tools/cortado/prepare-crash-runtime.py prepare|cleanup` reserves a fresh one-shot
world, `RVInteriorRepair_CortadoCrash_20261028_Run67`, only when invoked. It
refuses an active Tour process, existing attempt/world or leftover trial helper.
It backs up exact payload/preferences, clones the independent Run41 disposable
save, preserves source-save and enabled-list hashes, and restores its fresh
snapshot only after a normal owned quit (or without launch). It must not be
replayed over a later session's changes.

`tools/cortado/crash-native-trial.lua` searches loaded outside/free squares for
an 80–140 m approach, checks native blocked/window edges and nearby vehicles,
and creates only an owned grey Cortado plus a vanilla StepVan obstacle.
Factory preparation uses the canonical chassis, engine, fitted parts and mass.
It does not add the rejected plough hull. The plough remains removable;
[COD-185](https://piurel.atlassian.net/browse/COD-185) stays Backlog by user choice.

The helper attempts cardinal alignment using the installed vanilla angle
editor's repeated inactive-physics/set-angle technique. It then reactivates
physics, waits for settling and **requires the measured native forward vector**
to agree before declaring readiness. This is an unverified setup candidate,
not evidence that native alignment or the longer corridor works. Alignment
failure/exception/20-second wall deadline removes its callback; source saves
and scenery are never changed or cleared to make a corridor.

After ordinary native driver entry, manual driving is monitored at about 4 Hz
for at most 40 seconds/161 samples, with a corridor limit. Arming requires the
correct driver seat, parked speed and god mode off. The monitor also stops if
god mode is enabled later. It pauses 750 ms after observed condition loss and
records all part conditions and fitted item IDs. No force, damage, velocity or
driving-control injection occurs during the monitored segment.

Host guard coverage exercises context/player changes, god-mode changes,
timeouts, failed native reads including failure of the final snapshot, and the
condition-loss observation delay. Teardown removes callbacks even if a native
read fails, and never pauses another world/player. Host mocks do not establish
in-game behavior, input focus, contact, visual damage or cleanup.

## Next acceptance gate

Use the shared Tour only after its runtime and input focus are available.
Verify actual clearance and alignment, enter normally, then batch arming and
bounded native input to avoid UI round trips consuming the monitor window.
Record every attempted segment and actual conditions/screenshots. If conditions
remain above the visual thresholds, report that result without manufacturing
damage. Quit normally, restore the exact fresh snapshot and archive checksums.
No new game evidence, Deck/controller, multiplayer, protection-balance or
persistence acceptance is claimed by this preparation.

Validation: `./scripts/validate.sh` passed upstream hashes, 52 payload Lua
parses, 16 translation dictionaries, 25 Lua specs and 28 Python specs. The new
development helper parses with the configured `luac`; the preparer compiles as
Python. No payload changed, so no Mac/Deck payload synchronization is needed.
