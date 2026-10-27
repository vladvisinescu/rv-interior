# Cortado damage and bodywork manual prototype — 27 October 2026

**Historical staging record, superseded by the
[native bodywork delivery](cortado-bodywork-delivery-20261027.md).** The later
record establishes actual gameplay acceptance, corrected `payload-v8` book scale,
source promotion, validation and Mac-only sync. The older unpromoted statements
below describe the prototype at their recorded stage, not the current payload.

**Unreleased prototype.** The user authorized both deferred features and the
other equipped colours. Colour assets were committed separately as `a722598`.
The damage/manual candidate remains under ignored `.local/`; it has not replaced
`common/` or `42/`, reached the Deck, or passed native gameplay acceptance.

The first disposable Mac setup could not launch: the computer-use tool reported
that the Mac was locked and required the user to unlock it manually. No game
process started. Exact preferences, enabled lists and canonical Tour payload
were restored. Do not count the previous chat's console as this trial's evidence.
The Deck SSH retry also timed out before copying grey assets.

The user subsequently deferred the Deck explicitly because it is sleeping.
Do not retry, wake it or deploy while that instruction applies. Native Mac work
resumed in `RVInteriorRepair_CortadoBodywork_20261027_Run47`; the temporary
keep-awake assertion expires at 14:00 Europe/Madrid on 27 October, without
changing authentication preferences.

Run47 has established native registration of all eleven recipes and all thirteen
equipped bodywork slots. The original manual taught eleven previously unknown
recipes through a normal 1800-duration `ISReadABook` action. A complete native
front-door craft retained its 900-duration action; the other ten crafts shortened
only fixture action duration. All eleven produced full-condition real items
and consumed exact recipe inputs, including torch/tape uses. Native rejection
controls cover unknown knowledge, missing skills, tool, material and fuel.
Crafting and fitting cheats stayed disabled. Existing Basic/Intermediate
Mechanics requirements remain enforced and were learned from their vanilla
magazines for the fitting trial.

The first helper attempt produced a door but is excluded from clean consumption
acceptance: `getCurrentUsesFloat()` is normalized by `getMaxUses()`, and the B42
handcraft constructor tries to convert a nil manual-input table. The corrected
fixture measures actual uses, passes an empty table to that constructor, then
leaves native automatic selection enabled. It does not force crafting or grant
Cortado recipes. A guarded helper reload avoids registering duplicate events.
Plough removal visibly removes the model, and normal installation consumes the
actual crafted item. The grey equipped vehicle subsequently passed all 25
fitting steps across thirteen bodywork slots. Its three leaves passed ordinary
open/close actions; the moving glazed rear leaf and clear aperture were inspected
from the rear without replacing the fitted vehicle.

A real B42 repair-loader failure was found and fixed before promotion. Repair
definitions require `=` fields and qualified `Base.*` item types. Old colon
fields leave a null required-item list and can break the global repair lookup.
The native `Fixing.Load` check now rejects colon fields and unqualified repair
target/fuel names. A normal repair restored the same crafted front-door item
from 45 to 100 condition, consuming one sheet and four torch uses.

Cold restart preserved all thirteen recorded part IDs/types/conditions, fourteen
cargo items, the key, battery charge and eleven actually learned recipes. The
deliberately removed plough and destroyed driver window stayed absent. They
were then restored through normal fitting with real fabricated items. Recorded
room ownership was unassigned; this is not an occupied-interior persistence
claim.

Native appearance review rejected the first repeated scratch pattern. Shader
v6 uses short irregular marks, bounded scuffs and correct X/Z roof projection;
a deliberate full-length-roof-stripe regression is rejected offscreen. A
temporary cyan/magenta intact-versus-destroyed control confirmed the cab pane
does disappear: the dark interior behind it had looked like retained glass.
Diagnostic colours were restored before further testing. Regular bumper,
remaining colour, manual-world and full delivery acceptance remain in progress;
the candidate is still unpromoted.

## Implemented candidate

- Original moderate/severe wear and window-crack shader code, driven by native
  B42 condition and uninstall matrices. Closed model coordinates keep a moving
  door attached to its own damage selector. Glass, mirror, lamps, contact bake,
  scene lighting and native vehicle fading remain separate.
  Dedicated door/service-panel programs use their own native part's condition
  across the whole model, including upper trim.
- Native window lifecycle for windshield, rear glazing, cab windows and two new
  living-area window parts. Use the engine's persisted `created` flag and
  ordinary create/install/uninstall callbacks; do not add a parallel migration,
  session-ID ownership or recurring item-respawn loop.
- Native animated passenger/rear leaves in addition to the driver leaf. Real
  front assembly, rear bumper, service-panel and equipped fixed-armour models
  are derived from the approved complete assembly. Door-mounted armour remains
  part of its respective door. Stock defaults retain their bare geometry.
- One original family manual and eleven native fabrication recipes/items:
  front door, rear door, service panels, split windshield, rear door glazing,
  cab window, living window, stock front bumper, snowplough, rear bumper and
  fixed armour/guard kit. Every output has a compatible native slot. Existing
  heavy vanilla items remain accepted, including `RearCarDoorDouble2`.
- Seven native metal repair definitions. Broken glazing is replaced. Existing
  part maintenance knowledge is inherited; the manual adds fabrication knowledge.
  Future procedural loot only uses vanilla magazine/mechanic shelves.
- Original cover/icon/atlas and a 24-vertex native world model, authored in
  Blender. No KI5/DAMN art, geometry or implementation is copied or required.

![Original manual cover; flat artwork preview, not a game screenshot](evidence/cortado-bodywork-prototype-20261027/manual-cover.png)

KI5's installed Step-Van was the read-only reference for magazine learning,
fabricated inventory items, native part bindings and repair/loot patterns.
Current vanilla B42 files supply native tool tags and callbacks.

## Evidence and limits

[Offline evidence](evidence/cortado-bodywork-prototype-20261027/) records:

- Actual OpenGL execution of all nine staged damage programs, six window
  selectors, 36 removal-isolation cases, wrong-cell negative, progressive body
  wear and existing lighting/contact/opacity/native lamp regressions.
- All 42 glass owners across six approved FBXs fall entirely within their
  selector regions. Bundled Assimp independently confirms their actual vertex
  coordinate space in twelve native body/driver files.
- All 45 separated vehicle meshes, including eighteen rigid door rigs, import
  with the actual bundled Assimp. Static corners preserve the approved complete
  source exactly; comparison with existing derived native parts retains exporter
  tolerances of 0.00002 position, 0.0002 normal and 0.000001 UV units. Owner/source
  indices account for every closed-assembly face without duplication.
- Native parser checks six durable IDs, all eleven learned/usable outputs,
  accepted old heavy rear parts, model references and repair declarations. Six
  corruption controls reject orphan output, unlearnable/free recipe, unknown
  model, rejected saved rear part and changed vehicle identity.
- Host part-derivation regression checks real roof/glass corners, both UVs,
  normals and name, plus moved-corner, invalid/duplicate face and skinned-source
  rejection. Full upstream/host validation passed: 50 Lua files, 15 translation
  dictionaries, 20 Lua specs and 26 Python specs.

These checks do not establish native crafting, input/tool consumption, model
visibility, usable broken-glass apertures, repair behavior, default reading and
crafting durations, world-cover orientation, saved missing-part persistence,
cargo/key/room preservation, actor clearances, driving or performance. Wear
currently follows native collision sectors; custom cosmetic part-condition
response still needs native validation. No new protective armour/plough collider,
mesh deformation, Deck/controller or multiplayer result is claimed.

## Sources and resume

Working stages on this Mac:

| Stage | Directory below `.local/cortado-bodywork-20261027/` |
| --- | --- |
| Checked part meshes and provenance | `parts-v3/` |
| Manual/recipe/vehicle/loot scripts, native repair syntax corrected | `payload-v7/` |
| Damage shaders, native visual iteration and roof projection | `shaders-v6/` |
| Original artwork and packed Blender book source | `manual-art/`, `manual-world-v2/` |
| First prepared then cleaned, unused world | `runtime/` (Run46) |
| Live native acceptance and cold restart | `runtime-2/` (Run47) |

Builders and independent checks live in `tools/cortado/`, including
`bodywork_catalogue.py`, `part_fbx.py`, `stage-bodywork-parts.py`,
`stage-bodywork-scripts.py`, `stage-damage-shaders.py`, the native Java checks,
`check-damage-shaders.py` and `check-bodywork-script-controls.py`. Their output
directories must be fresh. The family handoff and sandbox `AGENTS.md` still apply.

After the user unlocks the Mac, confirm the shared Tour is free, then prepare a
fresh owned attempt without overwriting the first backup:

```sh
python3 tools/cortado/prepare-bodywork-runtime.py prepare --attempt 2
```

This selects `RVInteriorRepair_CortadoBodywork_20261027_Run47` and backs up current
preferences separately. Launch only `PZ RV Tour.app` through the native UI. The
controller exposes `CortadoReview.bodywork` inspection, native reading/crafting,
window/body damage, three native door actions and native mechanic item cycles.
The helper shortens durations only when explicitly requested; never force craft
or bypass native requirements to produce acceptance evidence. Its fixture-only
bookkeeping parks crafted outputs in the owned cargo container, preventing heavy
parts from being dropped when the player exceeds inventory capacity.

Inspect actual missing-tool/skill/material cases and exact input/torch-charge
consumption, read/re-read learning, fit every fabricated item, inspect glass and
empty native parts visually, test all equipped light cases and all six bare/
equipped appearances, then save/exit/cold-load. The fixture's expected-missing
markers only assert persistence; they do not restore absent parts. Keep cargo,
keys and room ownership snapshots across reload. Cleanup requires the matching
`cleanup --attempt 2`, and restores exact preferences/lists and canonical payload.

Only after native acceptance should fresh preservation contracts be captured,
installed source/tests updated, validation completed, and previews/Deck synced.
Do not promote the staged scripts merely because the native parser accepted them.

Tracking: [damage/glass COD-116](https://piurel.atlassian.net/browse/COD-116),
[manual COD-175](https://piurel.atlassian.net/browse/COD-175),
[armour/colours COD-174](https://piurel.atlassian.net/browse/COD-174).
