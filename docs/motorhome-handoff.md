# Motorhome handoff — 26 October 2026

Scope: compact + larger, ivory/forest, base/armored (eight). COD-97/COD-123 stay
In Progress. Preserve approved identities/palettes, detailed transparent cab,
wheel positions, equipment layout and the larger cosmetic rear pair.

Current iteration: source/cost audit and first native-lighting correction.
[Detailed evidence/decisions](motorhome-cortado-transfer-20261026.md).
Approved editable sources remain compact finish v3 (`ecad29cb…`) and larger
finish v4 (`d36df76b…`); byte-identical copies/full object inventories are in
`.local/motorhome-transfer-20261026/sources/`. No mesh/PNG/vehicle ID change.
The new body shader removes unavailable skybox sampling, preserves native
optical alpha/fade/lamp/rust contracts and uses a real orthographic view vector.

Checks: both source aperture/hinge/paint-pair/clearance verifiers pass; actual
bundled importer passes all ten bodies/wheels; offscreen candidate passes and
old shader fails the new sampler guard; full host suite passes 20 Lua/21 Python
specs. Normal re-encoding is unnecessary: native accepts the motorhomes' indexed
polygon-corner normals. The Cortado per-vertex failure is a different encoding.

Run42 native comparison and restoration/deployment status are recorded at the
end of the detailed record. Exact preparation/preferences/pre-trial payload
backups remain under `.local/motorhome-transfer-20261026/runtime/`.
Live Blender was initially saved/clean Pewter v2; the final read found the saved/
clean Cortado Armour and snowplough study v1. This task did not switch/save it;
preserve that later work. PZ MCP is not exposed; static discovery is not readiness.

Run42 is complete and normally saved/closed; exact pre-trial Tour payload and
preferences are restored, helpers/references removed, enabled lists unchanged.
Standard disabled Mac preview is checksum-synced after the full suite. Deck
preflight found the game running: no Deck files were copied. Close the game
normally before `./scripts/sync-previews.sh --deck`. Direct Jira screenshot
upload awaits explicit permission after automatic approval review rejection;
the native images/results already have repository evidence links.

Next source iteration: the COD-123 corresponding shell/trim pilot on fresh
compact/larger copies, protecting current aperture/pivot/silhouette geometry.
Keep the current 35 mm wheel gap as the baseline, not only the old 20 mm guard.
Before contact baking, add export owner/face correspondence and a unique UV2
chart with a bounded receiver policy; current atlas has primary UV only.
Budget native split vertices and bake memory. A wheel revision needs a separate
staged finished-wheel export/binding so legacy NWBlockCamper stays recoverable.
Native animated leaves need exact owner partitions and each model's own pivot/
angle, not Cortado's names/70° clip. Do not transplant Cortado's opaque glazing,
removed cab furniture, paint, accessory omissions or trim count.

Remaining: broader shell/wheel/cab/equipment detail matrix, AO/material roles,
native door/window damage/animation, full driving/suspension, new mapped rooms,
performance measurement, physical Deck/controller and independent-client MP.
Do not close COD-113–116/122 from this rendering iteration. No publishing.
