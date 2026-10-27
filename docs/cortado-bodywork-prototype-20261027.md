# Cortado damage and bodywork manual prototype — 27 October 2026

**Unreleased prototype.** The user authorized both deferred features and the
other equipped colours. Colour assets were committed separately as `a722598`.
The damage/manual candidate remains under ignored `.local/`; it has not replaced
`common/` or `42/`, reached the Deck, or passed native gameplay acceptance.

The first disposable Mac setup could not launch: the computer-use tool reported
that the Mac was locked and required the user to unlock it manually. No game
process started. Exact preferences, enabled lists and canonical Tour payload
were restored. Do not count the previous chat's console as this trial's evidence.
The Deck SSH retry also timed out before copying grey assets.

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
| Manual/recipe/vehicle/loot scripts | `payload-v6/` |
| Damage shaders | `shaders-v4/` |
| Original artwork and packed Blender book source | `manual-art/`, `manual-world-v2/` |
| First prepared then cleaned, unused world | `runtime/` (Run46) |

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
