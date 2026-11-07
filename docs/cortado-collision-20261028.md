# Cortado removable-plough collision study — 28 October 2026

Retired on 7 November with the removal of the visible blade from all three
equipped models. See the [Cortado bumper closeout](cortado-bumper-closeout-20261107.md)
for the current payload. The study below records the historical candidate.

## Outcome

The static compound candidate is **not promoted**. B42 loads the extra boxes,
but removing the plough item leaves both shapes in the resolved vehicle script.
This does not meet COD-185's detachable-equipment acceptance. The playable
payload remains unchanged. This completes the bounded Run65 investigation,
not the whole collision feature or the remaining Cortado acceptance work.

KI5's installed Step-Van is the read-only reference: it uses six static boxes
and disables chassis collision. That pattern is useful for a fixed vehicle
body, but does not establish a removable part's physical shape. No KI5 assets,
code, protection behaviour or dependency were copied into this prototype.

## Candidate and native observations

Three equipped scripts were staged under ignored `.local/`, retaining the
original chassis and all mechanics/parts/IDs. Two original rotated box proxies
approximate the forward blade region. They are research geometry, not an
accepted contact envelope. Each has extents `(1.38, 0.80, 0.18)` metres,
offsets `(±0.65, 0.36, 3.27)` and corresponding Y rotations `±15°`.

`CheckCollisionStudy.java` uses the installed game's actual `ScriptParser` and
`VehicleScript.LoadPhysicsShape` for all three equipped editions. It checks
dimensions/transforms and compares the parsed non-physics tree with canonical
scripts. All three passed. This is a parser/loader check, not a Bullet contact
simulation. Java and generated classes are development-only; none ship.

Run65 loaded only the grey equipped edition in a disposable Mac world:

| State | Plough item | Scripted boxes | Condition |
| --- | --- | --- | --- |
| Fitted | Present | 2 | 100 |
| Controlled removal | Absent | 2 | 100 |
| Same item restored | Present | 2 | 100 |

The helper removed the actual factory item's reference directly, retained it
in memory, and asserted the same item ID on restoration. This was **not** an
ordinary timed mechanic action. Native screenshots corroborate the plough's
visible disappearance/restoration. They do not show invisible collision shapes.
No driving, obstacle contact, multiplayer or Deck physics result is claimed.

![Native Mac game, plough fitted](evidence/cortado-collision-20261028/fitted-native.png)

![Native Mac game, controlled removal](evidence/cortado-collision-20261028/removed-native.png)

## Engine boundary and rejected reload approach

The complete declared `zombie.core.physics.Bullet` method inventory in the
installed 42.21.0 jar has no per-vehicle hull enable/replace method. Script
physics declarations have dimensions/transforms but no vehicle-part binding.
`toBullet()` defines shapes by shared script name; tyre removal is a separate
supported method and does not imply an equipment-hull switch.

`BaseVehicle.setScriptName()` only assigns the name field. `setScript()` also
resolves metadata/parts; neither is evidence of a safe live Bullet-body change.
`scriptReloaded(boolean)` breaks constraints, removes the Bullet vehicle and
clears every fitted part item before rebuilding physics. Vanilla debug reload
then repairs the vehicle. That is unacceptable for normal plough fitting:
towing and the identity/condition of player-owned parts must survive.

These findings are bounded to the inspected installed build. They are not a
proof that no supported solution can exist. Do not use shared-script mutation,
`scriptReloaded()` plus repair, a permanent invisible extended hull, or an
unverified script-name alias as a production workaround. The next implementation
needs a supported per-instance shape lifecycle with towing/parts/save/MP
preservation, or an explicit design decision changing the removable-part scope.
The user subsequently chose: **keep the plough removable and defer the extra
collider** (28 October). COD-185 is therefore Backlog, rather than an active
delivery blocker. Keep the shipped chassis unchanged. The study remains useful
negative evidence for a future supported implementation.

## Ownership, cleanup and reproduction

Run65 owned a fresh payload/preferences backup and an independent copy of
`RVInteriorRepair_CortadoDetails_20261026_Run41`. The game quit normally.
Cleanup verified exact payload and options/latest-save restoration, unchanged
source save and enabled lists, and removal of the temporary helper. No Deck or
Blender access occurred. The user's existing Blender gallery remains open.

Evidence is in [proof.json](evidence/cortado-collision-20261028/proof.json),
[native excerpt](evidence/cortado-collision-20261028/native-excerpt.txt),
[parser output](evidence/cortado-collision-20261028/native-parser.txt) and
[cleanup record](evidence/cortado-collision-20261028/cleanup.json).
The proof records exact script/helper, native console, game-jar and image hashes.
The full console and disassembly stay ignored under
`.local/cortado-collision-20261028/`; no third-party game bytecode is committed.

`stage-collision-study.py FRESH_DIRECTORY` reproduces the three candidate
scripts without installing them. Compile/run `CheckCollisionStudy.java` against
the isolated installed game with output classes under ignored `.local/`.
The one-shot `prepare-collision-runtime.py prepare|cleanup` is Run65's audit
record, **not a reusable installer**: it refuses to overwrite an existing attempt
or replay cleanup over a later owner. Any new trial needs a fresh world/work
identity and a fresh resource-ownership check first.

Host validation and native evidence must be reported separately. This tools/docs
checkpoint requires no payload sync and makes no new installed-gameplay claim.

Validation: `./scripts/validate.sh` passed upstream hashes, 52 payload Lua
parses, 16 translation tables, 23 Lua specs and 28 Python specs. The trial Lua
and both Python tools parse; fresh staging reproduced all candidate bytes and
the committed evidence hashes were checked. No new host test was added for
the rejected prototype. The actual B42 parser and bounded native trial above
are its focused checks.
