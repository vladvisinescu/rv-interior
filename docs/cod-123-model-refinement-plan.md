# COD-123 — Nomad model refinement plan

Planning checkpoint: 2026-10-25. [Jira COD-123](https://piurel.atlassian.net/browse/COD-123)
is the source of scope and acceptance. Repository baseline: `1074c22`.
This document prepares implementation; no refinement step is complete and all
eight rows of the ticket's progress matrix remain pending.

2026-10-26 resumed compact/larger work: [source/cost audit and Cortado transfer](motorhome-cortado-transfer-20261026.md)
records both still-matching editable masters, all eight source/native costs,
normal-import evidence, applicable rendering fixes and the remaining ownership,
baking and native acceptance work. The original broad detail matrix remains open;
the first shader correction does not complete the shell/wheel/cab detail passes.

2026-10-27: [shell/cab prototype and native profile](motorhome-refinement-20261027.md)
records the corresponding 32-component pilot across all eight motorhome variants,
preserved source geometry/poses/clearances, owner-to-face correspondence and
measured native vertex costs. This is a bounded part of the shell/cab rows;
wheel/equipment detail, contact baking, native leaves and the broad matrix remain open.

2026-10-27: [contact shading and Run44 evidence](motorhome-contact-20261027.md)
adds an independently verified UV2/contact pass across all eight compact/larger
variants. Existing mask alpha carries the bake while primary geometry/normals,
UV0, optical/lamp RGB and native rust remain protected. Largest native body is
58,706 vertices; no texture is added. Run44 covers ten daylight candidates/controls
and midnight lamp off/on on one base paint per size. Native moving leaves,
damage, performance and the broad detail matrix remain open.

2026-10-26: the user authorized a separate fit/attachment correction pass on the
approved Cortado Nightcap HD preview. [Correction record](cortado-audit-corrections-20261026.md)
tracks F01–F12, the preserved source, live Blender checks and the user's
2026-10-26 visual approval. This is a bounded Nightcap source iteration under COD-123; it does not
mark the eight-family matrix, native exports or native acceptance complete.

## Scope and protected baseline

Refine the compact and larger vehicle families, each in ivory/orange and forest,
base and armored: eight variants. Preserve approved silhouettes, dimensions,
paint palettes, equipment placement, apertures, hinge pivots and wheel/axle
positions. Reuse original shared improvements consistently. Include an audit of
original Nomad Step-Van accessories; establish actual sharing before changing them.

The accepted sources exist locally and their SHA-256 values were verified
against `tools/motorhome/finished-native-assets.json` during planning:

| Family | Preserved Blender source under `.local/` | SHA-256 |
| --- | --- | --- |
| Compact | `motorhome-compact-finish-review-20261025-v3/Nomad_Block_Camper_Finished_Review.blend` | `ecad29cb37357541ad595c033749cb5d07f09c9a12a01f009141f66ccffa0459` |
| Larger | `motorhome-large-finish-review-20261025-v4/Nomad_Large_Motorhome_Finished_Review.blend` | `d36df76b5e063abe8db473bfe2dca7520760b88b8899ebd2c481bb94e27bd323` |

Create fresh revision directories for all authoring work. Keep these sources,
their certificates and the existing native assets recoverable. Before switching
live Blender files, inspect and preserve unsaved work. Work can start in
background Blender without disturbing the current live review or game.

Existing certificates report the following authored geometry, not native physics:

| Constraint | Compact | Larger |
| --- | ---: | ---: |
| Wheel center X | ±0.84 m | ±0.84 m |
| Minimum sampled wheel/obstacle gap | 35 mm | 35 mm |
| Straight hub recess | 55 mm | 55 mm |
| Door/front-arch gap | 120 mm | 141.6 mm |
| Minimum primary roof cargo gap, armored | 20 mm | 20 mm |
| Spare/case body gap, armored | 38.36 mm | 38.36 mm |
| Spare/case hardware gap, armored | 32 mm | 35.65 mm |

Retain these measured clearances within numerical tolerance when adding detail.
The current wheel verifier allows a 20 mm minimum obstacle gap; that weaker
threshold alone would not protect the accepted 35 mm baseline. Add a
baseline-relative check for refinements. Preserve the continuous tandem opening,
the frame 1 closed/frame 40 open hinge poses, and five real-aperture probes.
Keep matching paint pairs geometrically identical for each equipment state.

## Current cost and pipeline findings

The installed manifest records the following body exports. Each row covers both
paintjobs; road-wheel meshes are excluded, while the larger cosmetic pair is
included. These are vertices and polygons, **not triangle totals**.

| Family/equipment | Vertices | Polygons | Atlas aliases |
| --- | ---: | ---: | ---: |
| Compact base | 8,480 | 7,046 | 24 |
| Compact armored | 12,477 | 10,352 | 34 |
| Larger base | 9,696 | 7,882 | 26 |
| Larger armored | 13,693 | 11,188 | 34 |

Each body uses three 1024×1024 RGBA textures: color, role mask and lit lenses.
The exporter uses padded 128×64 material tiles, vertically mirrored for native
UV handedness, with a 64-alias ceiling and at least 2.5 px inset. Alias count
is not a measured draw-call count. Current export guards of fewer than 60,000
vertices and 50,000 polygons are safety limits, not refinement targets.

`NW_MotorhomeBody` supports color/alpha, optical and lamp masks, native lamp
enable values and environment reflections. The current path has no dedicated
normal-map or roughness-map implementation. Preserve accepted cab/living glass
alpha (0.55/0.62), opaque material separation, reflection and six lamp roles.
Blender material nodes do not automatically become native material features.

`export-finished-native.py` excludes the four physics-wheel meshes and reuses
`NW_CamperWheelLeft/Right` through `NWBlockCamper`. Refining a Blender road wheel
therefore does not reach the current finished native export. Plan a separately
staged, versioned left/right wheel export and bind it to the finished vehicle
templates. Preserve the earlier `NWBlockCamper*` baseline assets and bindings.
Export the larger cosmetic pair from the same revised design with its existing
body transform; verify consistency with the separately drawn road wheels.

## Implementation sequence

Each iteration produces one captioned ordinary workflow image in COD-123 before
its step is marked complete. Shared changes can use one image naming all affected
variants. Use existing working views, UV views or in-game pictures; no staged
presentation renders are needed. Link the source revision, checks and affected
matrix cells with the image. Planning does not mark the source audit complete.

| Step | Work and deliverable | Exit evidence |
| --- | --- | --- |
| 1. Source and cost audit | Inspect both accepted files in close working views; inventory shared parts, evaluated mesh costs, texture bytes, material roles, pivots and clearances. Produce a per-family defect/checklist and immutable baseline report. Audit original Step-Van roof assets for actual reuse. | Ordinary audit image; exact source hashes; per-variant and per-component vertices, polygons and triangulated totals including all road wheels; local source/certificate correspondence. |
| 2. Shell and trim pilot | Refine one corresponding door/window/body corner on both sizes. Improve local bevels, panel thickness, reveals, seals and joins without changing functional reference surfaces. Keep authoring detail separate from the export mesh. Extend the successful treatment across all variants. | Close working view; approved silhouette and aperture/hinge comparisons; manifold/winding checks; measured runtime cost delta. Select budgets after this pilot and baseline measurements. |
| 3. Wheels and supports | Improve tire sidewalls/tread, rim profiles/vents, hubs/lugs, arches, steps and visible supports. Share design data across both families and paintjobs while retaining axle placements and the tandem opening. Add the staged wheel export path described above. | Wireframe or solid working view; evaluated steering/compression clearance and recess reports; wheel pivot/handedness checks; identical road/cosmetic design; earlier wheel assets preserved. |
| 4. Cab | Refine seat contours and upholstery, headrests/armrests, dashboard/gauges, controls/pedals, vents, handles, door cards, mirrors and wipers. Use geometric detail where it changes shape; keep fine grain in supported texture detail. | Cab working view; closed/open pose and aperture checks on both sizes; instrument readability at close and ordinary game scales; paint-pair identity. |
| 5. Equipment and armor | Improve solar/rack frames, case straps and buckles, tank/generator supports, dish mount, spare hold-down, ladder fittings and armor connections in place. Preserve supports and existing cargo/spare gaps. Audit original Step-Van accessory consistency without touching third-party meshes. | Roof/rear working view naming affected armored variants; measured contacts/clearances; hardware and spare roundness checks; base variants retain their approved equipment state. |
| 6. UV and materials | Improve texel allocation and UV continuity, paint/metal/rubber/fabric finish, glazing and mirror readability using the actual native channels. Reuse material roles; avoid one new tile per small fastener. | UV/material working view; texel density and padding report; decoded color/alpha/optical/lamp mask checks; palette and windshield readability comparisons. |
| 7. Review and native export | Review all eight master/export meshes close up and at ordinary gameplay scale. Resolve defects, certify the saved revisions, export each size and the shared wheels to fresh staging directories, then install the verified staged set in the repository. | Workflow review image; source-bound certificates; staged file hashes, triangles/vertices/texture costs and baseline deltas; all relevant geometry and host checks pass. |
| 8. Native appearance and cost | After Blender review, sync validated payload snapshots under project rules. Use only the isolated Mac installation and disposable fixtures for daytime/night appearance, reflections, glazing, lamps and rendering-cost comparison. | Ordinary in-game image; repeatable before/after measurements with camera, resolution, zoom, weather/time and vehicle counts recorded; native visual findings separate from physics acceptance. |

Do not choose a global subdivision level or an arbitrary polygon multiplier.
Keep geometry that improves silhouette, depth or visible joins; use supported
texture detail for fine grain. Record proposed runtime budgets by body, wheel
and equipment after the first measured pilot. If a component exceeds its budget,
simplify its export copy and compare appearance before accepting the cost.

## Verification and tool changes

Use the existing source pipeline in `tools/motorhome/`: `build-preview.py`,
`finish-model.py`, `model_geometry.py`, `camper_materials.py` and
`finished_native.py`. Add a focused refinement stage taking a preserved finished
source into a new directory, rather than rerunning the finisher on an already
finished source. Store reproducible construction and export changes in Git;
generated Blender revisions and reports stay under ignored `.local/`.

Extend the existing verifiers to compare protected reference geometry while
allowing intentional detail changes. `verify-detail-review.py` has historical
whole-mesh comparisons: update the comparison scope deliberately when wheel or
shell topology changes; do not delete protection or blindly require old topology.
Test evaluated modifier geometry for new clearances, not just original mesh
vertices. Add focused negative cases for a detail protruding into a wheel sweep,
a blocked aperture and a paint-pair mismatch. Reuse existing stuck-hinge and
roof-overlap regressions.

Run, as applicable to the changed source stage:

- `verify-wheel-review.py`, `verify-detail-review.py` with the correct recorded
  comparison baseline, `verify-rear-review.py`, `verify-finished-model.py` and
  `verify-finished-regressions.py` in background Blender, on separate review files.
- Refresh `model-wheel-clearance.json` and `finished-model-checks.json` only after
  saving the reviewed file; exports require both hashes to match that file.
- Extend export reports with evaluated triangulated totals and complete wheel
  costs. Check staged meshes after FBX round-trip so modifiers, transforms and
  triangulation cannot invalidate the source report unnoticed.
- Extend `tests/finished_motorhome_assets_spec.py` for the revised staged wheel
  bindings, complete budgets, source/file hashes, decoded native masks and UVs.
  Keep negative checks behavioral rather than matching implementation text.
- Run `./scripts/validate.sh` with the required Homebrew Lua/luac available.
  Keep upstream byte verification. For payload changes run
  `./scripts/sync-previews.sh`, record destination checksums and enabled status,
  and inspect remote changes before committing/pushing validated iterations.

Native performance baselines are still unmeasured. Use repeatable samples with
one vehicle and a fixed multi-vehicle fixture, recording frame-time distribution
and available rendering counters alongside the full asset costs. Report the
fixture, sampling duration and noise; do not turn geometry counts into an FPS
claim. Coordinate any required fresh native baseline capture with the existing
Tour preview, which the last native record leaves open for user inspection.
Read the isolated installation's AGENTS.md before controlling that session.

## Boundaries and completion

COD-113 owns driving/suspension/collision acceptance; COD-114 native door
animation; COD-115 broader glass/lamp acceptance; COD-116 damage/uninstall;
COD-117–119 mapped living interiors. This ticket preserves their attachment,
aperture and material contracts and hands off source revisions and findings.
The larger rear pair remains cosmetic; equipment and armor remain visual.

Completion requires all eight applicable matrix rows reviewed, consistent shared
parts, retained design/reference geometry, a captioned workflow image per
completed step, measured source/export/texture costs, passing relevant checks
and separately recorded native appearance results. A source or host pass alone
does not complete native acceptance. No new interior, physics feature, save
migration or public release is part of this plan.

First implementation iteration: copy both accepted sources into fresh refinement
directories, produce the close-up audit and complete cost report, and attach its
ordinary workflow image to COD-123. Then begin the shell/trim pilot.

### Cortado approved export follow-up — 2026-10-26

The user-approved Nightcap F01–F12 corrections now have staged exports for
Nightcap, Sunbrew and Critical Brew using one shared geometry source and each
edition's original paint. Independent assembly/UV/texture checks and the actual
bundled importer pass, including all nine staged door rigs. See
[cortado-approved-export-20261026.md](cortado-approved-export-20261026.md) for
costs and reproducibility. The HD triangle cost requires fresh native performance
acceptance; compatible body/driver files are staged, optional passenger/rear rigs
are unbound, and installation remains pending. This does not close the broader
eight-variant task or native door/gameplay acceptance.
