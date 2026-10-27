# Nomad door fit and native prototype — 27 October 2026

COD-123 / COD-114 continuation of the [original leaf staging](motorhome-door-prototype-20261027.md).
Both families now have a tested **temporary native door prototype**: eight fixed
bodies, 24 animated leaves, independent part contact shading, native Open/Close
bindings, driver entry/exit and a full-process save/reload check. This checkpoint
does **not** replace the installed closed-body payload from `7f1816e`. Keep the
prototype separate while window, removal and damage behavior are investigated.
COD-97/123/114 and the broader acceptance tickets remain open.

## Editable source and bounded changes

Latest editable sources, generated in background Blender with the live shared
scene untouched:

* `.local/motorhome-door-fit-20261027/compact-v1/Nomad_compact_DoorFit_v1.blend`,
  SHA-256 `7f82e64dd79d924d1cdc659e592ebbebf1d731eea75c4ba4f064c251f1caffca`.
* `.local/motorhome-door-fit-20261027/large-v1/Nomad_large_DoorFit_v1.blend`,
  SHA-256 `741e257ed087353b593299147d83889c2ec35808b120be89da489bd7784ab347`.

Their immutable parents remain the compact/larger ShellCab masters recorded in
the [handoff](motorhome-handoff.md). Each variant changes six owners only:
both cab steps narrow at the outer edge from 1.10 to 1.045 m, rear step back
extent moves from −2.75 to −2.68 times the family length factor, both cab
thresholds lower 14 mm, and the base rear threshold lowers 16 mm. Armored variants
instead lift the rear skin's bottom bevel 35 mm to clear their taller bumper.
That final edit makes a small lower seam clearance; it preserves the bumper,
hinges, roof loadout, paint, windows, wheels and overall approved silhouette.

Full-body native derivation starts from the immutable `7f1816e` binary assets.
The independent contract allows only those vertex coordinates and compares the
complete remaining decoded FBX tree, including normals, topology and both UVs.
Source checks retain object/parent/role/material identity, frame 1/40 transforms,
unchanged evaluated surfaces and the source/native fit. Maximum measured corner
position error is `1.90735e-6` FBX units. Roof, step-inset and normal corruption
controls fail as intended for both families.

Every-degree sweep of the 24 leaves covers **1,864 poses**. The targeted step,
threshold and rear-bumper intersections are now zero, with all 24 closed/open
entry rays clear. Fixed hinge pins, front trim and rear frame/seal mating contacts
remain explicitly reported; this is not a claim that every triangle contact is
absent. The original 75° cab / 80° rear angles and pivots remain.

## Contact, export and shader proof

Accepted full-body surface stages are
`.local/motorhome-door-fit-20261027/compact-self-contact-v1/` and
`large-self-contact-v3/`. Each rigid ownership group bakes only against itself,
using the existing UV2 charts and mirrored mask alpha: 18 cm, 32 CPU samples,
2 px margin. Color/lights PNGs and mask RGB remain exact. No sampler, texture
memory or contact seam is added.

Moving the leaves 40 m away changes no compact control pixels. The larger
control changes ten pixels by one 8-bit level; its accepted tolerance is 1/255.
The initial exact-equality larger pilot was rejected and retained as an
experiment. Deliberately enabling cross-part baking changes 8,589 compact / 7,646
larger control pixels by more than two levels, so the control detects the stale
closed-door shading this bake is intended to remove.

Final partition/rig stages: `.local/motorhome-door-fit-20261027/{compact,large}-rig-v2/`.
All source corners, normals, UV0 and UV2 appear exactly once across each fixed
body and three leaves. Six assembly corruption controls per family fail.
Actual bundled B42 Assimp import accepts all 32 assets and 24 rigid clips;
wrong pivot, wrong hinge and static-leaf controls fail for each family.
Compact/larger clips have distinct family names because their pivots differ.
No global animation-cache behavior is inferred from names alone.

The staged `NW_MotorhomeDoor` shader retains native rust, transparent glazing,
lamp roles and contact alpha. Its tracked source is under
`tools/motorhome/prototype-shaders/`, outside the installed payload. Mac offscreen
checks cover bone position/normal transforms and the existing body optical,
light, fade, rust and contact contracts. The pre-contact negative shader fails;
the unchanged installed body shader also passes the extended harness.

## Actual isolated Mac Run45

World: `RVInteriorRepair_NomadDoors_20261027_Run45`, in the authorized Tour sandbox.
The helper invokes ordinary native vehicle actions, retaining the existing
35-part scripts, inherited locks and sounds. No Java bridge or shipped helper is
introduced. Live PZ MCP tools were unavailable; static discovery is not readiness.

* Warm: all eight variants spawn with 35 parts; all three doors open and close
  normally on each (48 steps). Compact/larger Ivory driver entry, exit and close
  add six steps; leaving both driver doors open for save adds two: **56 passed**.
* After normal save/quit and complete application restart, all eight fixtures
  reload with 35 parts. Both saved-open drivers retain their state, close normally,
  reject opening while locked, then reopen after unlocking: **six passed steps**.
* Ordinary native screenshots show the compact/larger Forest side openings and
  base/armored rear leaves. Four rear inspection controls use the same assets,
  outside the eight-fixture assertion matrix. Vegetation and a pole obscure part
  of those views; no scenery was removed. Open rear apertures expose the empty
  exterior shell; this does not implement the walkable interior map.

[Compact side opening](evidence/motorhome-door-fit-20261027/compact-forest-open.png) ·
[Larger side opening](evidence/motorhome-door-fit-20261027/large-forest-open.png) ·
[Compact armored rear](evidence/motorhome-door-fit-20261027/compact-armored-rear-open.png) ·
[Larger armored rear](evidence/motorhome-door-fit-20261027/large-armored-rear-open.png).

The [evidence directory](evidence/motorhome-door-fit-20261027/) includes source,
assembly, import, surface and sweep receipts; compact rig summaries pointing to
the hashed full local manifests; exact candidate and helper hashes;
warm/cold logs and parsers; screenshots; validation and cleanup results. Committed
console logs normalize trailing whitespace only. A log comparison confirms the
13 pre-existing skeleton warnings match Run44 exactly; other sandbox map/tile,
font, recipe and third-party warnings remain. No error line identifies a Nomad
model/shader. This is a scoped log review, not a warning-free game claim.
The report rejects omitted
PASS events and explicit assertion failures. Source/host checks do not substitute
for native runtime observations.

Normal shutdown was confirmed twice. Fresh pretrial payload (514 common / three
42 files) and exact options/latestSave bytes were restored; temporary door assets,
shaders and helper were removed, enabled lists unchanged. Run45 and raw backups
remain under `.local/motorhome-door-fit-20261027/runtime/`. No normal game/saves or
Deck were accessed. No new standard preview deployment was needed for this
source/prototype-only checkpoint; its installed payload is still `7f1816e`.

## Next bounded work

Verify native window visibility/damage and all three part removals, inherited
lock/key behavior beyond the two driver controls, interruption/occupancy and
part-state persistence. Then promote the independently checked assembly through
an assembly-aware installed manifest and host checks, validate and checksum-sync
Mac only. Keep controller, driving/suspension, frame cost, mapped interior and
independent-client MP acceptance separate. Do not close COD-113–116/122 from this
bounded result or install a fused closed-door contact bake on moving leaves.
