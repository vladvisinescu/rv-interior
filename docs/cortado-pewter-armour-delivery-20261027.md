# Grey Cortado armour delivery

The user selected grey/Pewter equipped first: the approved tall plough, folded
armour, coarse guards and five smaller roof lamps on two supports. Damage/glass
([COD-116](https://piurel.atlassian.net/browse/COD-116)) and the bodywork manual
([COD-175](https://piurel.atlassian.net/browse/COD-175)) are later deliveries.
Native fitting is tracked in [COD-174](https://piurel.atlassian.net/browse/COD-174).
KI5's Step-Van remains the reference for readable protective equipment and
native conventions; Cortado's assets and implementation are original.

## Acceptance at this checkpoint

Export/import/host checks pass. After the motorhome chat exited and cleaned
Run44, the separate Cortado world passed the six native light cases and all
14 driver-door/lock/window/item/entry sequence steps. Ordinary F-key input
switches all five lenses and the native ground beam on/off from the driver
seat. A short forward move/brake also passed; this is not a driving, collision
or performance matrix. A full save/exit/relaunch reuses the same owned fixture,
retains its open door, loads a partial battery charge of 0.98356998 and passes
lights on/off again. No repair/replacement fixture is created during that reload.

The game then exited normally. Cleanup restored exact options/latestSave
backups, preserved enabled lists, removed the helper and verified canonical
Tour payload parity. The six grey files are checksum-synced to the standard
Mac preview, which remains disabled. **Deck sync remains pending:** the first
preflight found PZ running; a later read-only retry timed out. The Deck may be
off, asleep or disconnected. No Deck payload file was changed.

The pinned source is the [v4 Blender design](cortado-armour-handoff.md).
`export-approved-review.py -- STAGE/Nightcap Nightcap --pewter-armour` runs in
a separate background process without changing the live scene or source file.
Source/certificate pins are in `tools/cortado/pewter-armour-delivery-source.json`.

Exactly 382 old exported owners are replaced. All 711 retained owners preserve
positions, normals and primary UVs; comparison normalizes cyclic FBX corner
order. The secondary contact chart is freshly baked. The complete new owner
set is the 288 reviewed armour/light fittings plus four carried ladder-top
fittings. All fixed/leaf assignments match source ownership. The original
bumper/winch remain behind the blade; pull-pin service is a Blender design,
not an implemented removable game part.

The actual B42 importer accepts 62,421 vertices in the main body and 4,191 in
the animated driver leaf. Their triangle counts are 89,586 and 5,414, excluding
repeated road wheels. The 65,000 vertex and 100,000 per-model triangle guards
were retained. All three staged door rigs pass native hinge checks; only the
existing driver binding ships. Passenger/rear binding remains separate work.
Earlier game timings do not measure this build.

## Roof lamps and preserved mechanics

The five 207.4 mm lamps share two native headlight banks: two right, three left
(including the centre lamp). Existing bulb items, headlight switch, battery and
native world beams are retained. This does not add five independent bulb items
or five independent world beams. Each lens has a native lamp mask and warm
emission texture. Offscreen OpenGL checks verify both banks, cross-bank
rejection and disabled emission. Native midnight views and active-part checks
pass both on, switch off, either bulb removed, empty battery and restored.
The fixture states use native part updates. Separate seated-engine views show
ordinary F-key on/off input with the native ground beam. Unoccupied, stopped
engine lens views alone did not demonstrate that ground beam.

Road-wheel geometry and every texel of its sampled tiles (0, 5, 27, 29) are
unchanged. Unused atlas slots 7/18 and the tail receive the new materials. The
old six-source manifest and reference remain byte-identical. A new immutable
grey reference overlays only Nightcap; all other five references/payloads,
including Pewter Stock, retain exact predecessor bytes.

This pass fits visual armour and native lights. Protective part mechanics,
plough-specific physics shapes, damage artwork and broken glass are not
claimed. Vehicle scripts, chassis contacts, seats, cargo/battery mechanics,
ownership namespaces and persisted IDs are unchanged.

The running fixture resolves to `useChassisPhysicsCollision=true` and zero
extra physics shapes. This observed result supersedes the earlier inference
from reading `StepVanCollision` alone. Do not infer the final resolved Cortado
hull from a referenced template's source; recheck the actual native script
before a future plough-specific collision/protection pass.

## Reusable checks and delivery

`check-pewter-armour.py STAGE` checks derived meshes, exact owner replacement,
retained geometry/UV0, lamp masks and wheel samples against the frozen previous
export. Corrupt bodywork and wrong lamp banks must fail.
`check-review-native.py STAGE Nightcap` uses the bundled importer and pinned
compiler, without launching a game. `capture-pewter-armour-reference.py`
refuses to overwrite a reference. `install-pewter-armour.py STAGE [--check]`
promotes only two FBXs, four textures and the grey equipped manifest.

`prepare-pewter-armour-runtime.py prepare|cleanup` requires normal Tour exit
and the other chat's helper cleanup. It clones disposable Run41 to
`RVInteriorRepair_CortadoArmour_20261027_Grey01`, backs up current preferences
and preserves enabled lists. Its guarded F1 fixture cycles both on, switch off,
left bulb removed, right bulb removed, battery empty, restored. Native part
updates control active states. Cleanup restores exact backed-up preferences,
removes the helper and verifies canonical snapshot parity, retaining the world.

`scripts/sync-previews.sh --mac-pewter|--deck-pewter` validates the repository,
hash-checks a fixed six-file allowlist and verifies destination checksums.
It performs no deletion and cannot select another vehicle's files. This keeps
the motorhome chat's subsequent Mac-only prototype out of the grey Deck update.
Existing full-sync modes remain unchanged. No mode launches the Deck game or
changes enabled lists.

Final host validation passes upstream integrity, 50 Lua files, 15 translation
tables, 20 Lua and 24 Python specs. The sync regression executes the real shell
script with isolated fake transports: only six expected files reach rsync,
there is no deletion, and corrupt sources/failed Deck preflight stop transfer.

Remaining acceptance is the actual grey Deck copy and user play-through.
Controller/MP, broad driving/performance/collision, passenger/rear animation,
protective armour mechanics and other equipped colours are not certified here.

Evidence: [export checks](evidence/cortado-pewter-armour-20261027/export-verification.json),
[native import](evidence/cortado-pewter-armour-20261027/native-import.txt),
[shader checks](evidence/cortado-pewter-armour-20261027/shader-checks.txt),
[host log](evidence/cortado-pewter-armour-20261027/host-validation.txt) and
[target light API](evidence/cortado-pewter-armour-20261027/native-light-api.txt),
[native action/power results](evidence/cortado-pewter-armour-20261027/native-results.json),
[cold reload](evidence/cortado-pewter-armour-20261027/native-cold-results.json),
[cleanup](evidence/cortado-pewter-armour-20261027/cleanup.json) and
[Mac deployment](evidence/cortado-pewter-armour-20261027/mac-deployment.txt).

![Grey native daytime view](evidence/cortado-pewter-armour-20261027/native-day.png)

[Normal driver lights on/ground beam](evidence/cortado-pewter-armour-20261027/native-driver-lights-on.png),
[normal key off](evidence/cortado-pewter-armour-20261027/native-driver-lights-off.png),
[driver open](evidence/cortado-pewter-armour-20261027/native-driver-open.png) and
[cold-loaded lamps](evidence/cortado-pewter-armour-20261027/native-cold-reload-lights.png)
are unaltered native screenshots at a 1280×800 client size (2× backing pixels).
The fixture has ordinary scenery/vegetation occlusion and debug HUD elements.
