# Motorhome handoff — 27 October 2026

Scope: compact + larger Nomads, ivory/forest, base/armored (eight). COD-97 and
COD-123 remain In Progress. User now requests exclusive focus on these two
families, substantial reviewable chunks, and Mac-only testing/deployment.

Latest prototype: [shell/cab refinement and evidence](motorhome-refinement-20261027.md).
All eight installed body FBXs use the measured native profile: two-segment
1.5–2 mm returns and three-segment existing cab contours, with exact evaluated
corner normals. Preserve the higher-detail editable masters separately:

* Compact: `.local/motorhome-refinement-20261026/compact-v4/Nomad_compact_ShellCab_v1.blend`,
  SHA `cdbeface4f29ed4059a8b3c5540692312ee789c257f828fc0fae96242a3327b2`.
* Larger: `.local/motorhome-refinement-20261026/large-v4/Nomad_large_ShellCab_v1.blend`,
  SHA `2ddb1326ef867f9471deb15db852c9e6bca5c88cbc4badb989a9714425fe5de6`.

The frozen original finished masters remain intact: compact finish v3
(`ecad29cb…`) and larger finish v4 (`d36df76b…`). Final stages are
`.local/motorhome-refinement-20261026/{compact,large}-export-v3/`.
The full-detail export failed the native vertex guard; do not install that pilot.
Use the explicit `--refinement-native-lod` and both export/native certificates.
Installed manifest: `tools/motorhome/finished-native-assets.json`; complete
semantic owner spans: `tools/motorhome/owners/`. Palette/glass/mask/lamp PNGs,
vehicle IDs/scripts, physical wheels and furnished cab identity remain unchanged.
The earlier [Run42 lighting correction](motorhome-cortado-transfer-20261026.md)
continues unchanged. Preserve native rust and transparent glazing contracts.

Checks: source raw geometry, parents/roles/pivots, frame 1/40 poses, untouched
evaluated geometry/normals, evaluated apertures, paint pairs and baseline-relative
bounds pass. Three deliberate source defects are rejected per size. Independent
binary-FBX comparison passes every retained position, winding, exact normal,
primary UV and owner span, with five corrupt controls per size. Actual B42 import
passes all eight bodies plus two wheels; largest body is 57,998 imported vertices.
Complete vehicle native geometry is 25,260–34,148 triangles including four road
wheels. Texture bytes/memory are unchanged; frame cost has not been measured.

Disposable Mac Run43: all eight spawned with 35 parts and were inspected at
settled noon. Compact Ivory and larger Ivory were checked at settled midnight
with headlamps off/on: 12 settled scene records. Ordinary screenshots/results
are in `docs/evidence/motorhome-refinement-20261027/`. These are bounded visual
checks, not driving/door/damage, all-variant night, performance, controller or MP
acceptance. Existing solar speckle, native vegetation/pole occlusion and baseline
sandbox map/tile warnings remain. No scenery was removed to improve the images.

Normal save/quit and process closure are confirmed. Fresh exact pretrial Tour
common/42 payload and options/latestSave were restored, helper removed, lists
unchanged; Run43 and raw backups remain under
`.local/motorhome-refinement-20261026/runtime/`. Standard disabled Mac preview
checksum deployment passed, with enabled lists unchanged. Live Blender is shared with another
chat; this Nomad chunk used background processes and did not switch its scene.
PZ MCP is not exposed here; static capability discovery is not live readiness.

The final requested Deck sync of the preceding rendering prototype succeeded;
its existing enabled state was preserved. User explicitly directs no further
Deck access. Jira native images 10056/10057 and caption 10670 belong to Run42;
new Run43 evidence has its own dated record. No publishing is authorized.

Next: selective owner-preserving UV2/contact shading with a rust/damage coexistence
plan. Budget new chart seams against the remaining native vertex headroom before
baking; current exports still have only primary UV. Keep the current 35 mm wheel
gap, 55 mm recess, door/arch, cargo and spare clearances as baselines. Wheel
refinement needs a separate finished-wheel stage/binding to preserve legacy
NWBlockCamper. Native animated leaves need each family's owner partitions,
pivots and opening angles, followed by normal actions and restart checks.
Broader shell/wheel/cab/equipment detail, mapped interiors, driving/suspension,
performance and independent-client MP remain open. Do not close COD-113–116/122.
