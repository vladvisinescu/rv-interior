# Armored Nomad windshield bars

Latest delivery: [combined eight-variant integration, Mac acceptance and Deck sync](motorhome-integrated-20261027.md). The dated prototype results and pending states below describe this earlier checkpoint.

User-requested Blender review on 27 October: steel bars over the windshields of
the compact/larger Ivory/Forest armored variants in the eight-vehicle gallery.

Saved and left open in Blender:
`.local/motorhome-windshield-bars-20261027/review-v3/Nomad_All_Eight_Windshield_Bars.blend`.
The overview still contains all eight vehicles. Additional cameras are
`Windshield bars | Compact close` and `Windshield bars | Larger close`.
The earlier gallery and both DoorFit masters are preserved; the live gallery
was clean before opening this separate revision.

Each of the four armored variants adds a fixed-cab guard following the original
continuous front/side windshield contour: five front posts, three side posts
per side, two corner posts, two continuous bent rails and eight frame mounts
with stand-offs/bolts. Front bars are 28 mm wide with 332 mm clear gaps; the
guard stands 105 mm from the glass contour. A new weathered-steel material
preserves all existing paint, glass, materials, source geometry and door poses.
The four base variants receive no changes. Raw added geometry is 724 triangles
per armored variant in the retained vertical-only review-v2, before authoring
bevel evaluation.

The user's follow-up adds three intermediate horizontal bars per armored guard,
wrapping continuously around the same cab contour. They are 24 mm high and
35 mm deep, with approximately 201 mm clear vertical gaps. Their contour offset
is 115 mm, slightly ahead of the uprights for a welded lap joint without coplanar
surface overlap. Latest review-v3 adds 228 raw triangles per armored variant,
for 952 total guard triangles. The earlier revision is retained.

Background Blender checks confirm all original 6,527 objects retain their raw
geometry/topology, material slots, parent links and local poses. Evaluated guard
geometry has no overlap with the windshield or wipers. The smallest sampled
wiper-vertex distance is 35.49 mm (a sampled distance, not an exact global
minimum). Both cab doors on all four armored models clear the guard across
608 one-degree poses: minimum longitudinal separation is 324.94 mm. The
inspection operated on a separate background file and saved no pose changes.
The builder and full/close rendered views were checked; the new file is open
with four guard assemblies, the original overview camera and no unsaved changes
at handoff. Progress images and binary files remain ignored/local.

The portable [manifest](evidence/motorhome-windshield-bars-20261027/manifest.json)
and [clearance measurements](evidence/motorhome-windshield-bars-20261027/clearance.json)
record the bounded Blender result. Raw inspection code/logs are retained under
`.local/motorhome-windshield-bars-20261027/`. Full host validation passes:
51 Lua files, 16 translation tables, 21 Lua and 27 Python specs. No new unit
tests or runtime payload changes were introduced for this visual review.

This is a new visual candidate, not the native-accepted DoorFit source. Native
LOD/export, authored mask/UV/normal integration, part/removal ownership and
protection behavior require separate implementation and native verification.
No game, Deck deployment or publishing was performed for this change.

Review-v3 repeats the evaluated glass/wiper checks and all 608 door poses, with
no intersections. Its [manifest and measurements](evidence/motorhome-windshield-bars-20261027/horizontal-v3/manifest.json)
and full host validation are retained separately under `horizontal-v3/`.
The live scene confirms twelve new horizontal bars across four armored variants,
all eight vehicles present, and a saved clean file. Game/desktop focus has been
released; native testing will follow a settled design in a separate pass.

Rebuild against the preserved gallery in a fresh folder:

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background \
  .local/motorhome-gallery-20261027/review-v2/Nomad_All_Eight_Variants.blend \
  --python-exit-code 1 --python tools/motorhome/add-windshield-bars.py -- \
  .local/motorhome-windshield-bars-fresh --horizontal-bars 3
```
