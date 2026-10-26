# Nomad shell and cab refinement prototype

Compact and larger motorhomes, both paints and equipment states: eight variants.
This bounded COD-123 iteration adds small manufactured shell/window/door returns
and smoother existing cab contours. It retains silhouettes, raw editable meshes,
paint/material slots, furnished transparent cabs, hinge pivots and equipment.
Wheels, chassis and roof equipment are unchanged. The broader detail matrix stays
open, including contact baking, native moving doors, damage and performance.

## Editable sources and native profile

Fresh revisions, derived from the preserved finished masters:

| Family | Local source under `.local/motorhome-refinement-20261026/` | SHA-256 |
| --- | --- | --- |
| Compact | `compact-v4/Nomad_compact_ShellCab_v1.blend` | `cdbeface4f29ed4059a8b3c5540692312ee789c257f828fc0fae96242a3327b2` |
| Larger | `large-v4/Nomad_large_ShellCab_v1.blend` | `2ddb1326ef867f9471deb15db852c9e6bca5c88cbc4badb989a9714425fe5de6` |

`refine-finished.py` changes 32 named components per variant. New returns are
1.5–2 mm wide, with three authoring segments; existing cab contours keep their
widths and use four or six segments. Planar weighted corner normals preserve
panel flats. The full-detail masters add 13,200 evaluated authoring triangles
per vehicle. An experimental coplanar dissolve saved no triangles and was
removed before the final reproducible revision.

The first full-detail export exceeded the engine's 65,000 imported vertex guard
on armored geometry. It was rejected, without installation. The gameplay profile
uses two segments for the small returns and three for existing cab contours,
only in the transient export scene. No master is overwritten. All eight final
exports are staged under `{compact,large}-export-v3`.

| Family/equipment, either paint | Body triangles | Complete vehicle triangles, four road wheels | Native body vertices |
| --- | ---: | ---: | ---: |
| Compact base | 21,308 | 25,260 | 40,834 |
| Compact armored | 28,220 | 32,172 | 54,358 |
| Larger base | 23,284 | 27,236 | 44,474 |
| Larger armored | 30,196 | 34,148 | 57,998 |

The larger body includes its cosmetic rear pair; physics still has four contacts.
The native profile adds 6,048 triangles per vehicle relative to the prior body.
These counts pass the import guard but do not establish performance acceptance.
All color, glass-alpha, role-mask and lamp PNGs remain byte-identical: no added
texture memory. No contact UV/channel has been introduced yet.

## Verification

Independent source comparisons retain every raw vertex/polygon/material slot,
object inventory and frame 1/40 pose. Unmodified evaluated components are identical;
the changed components remain inside their previous evaluated bounds. Both paint
pairs match. Actual evaluated aperture probes pass. Deliberately expanded returns,
changed hinge animation and mismatched paint-pair geometry are each rejected.
Wheel/arch, roof-cargo and spare/case checks retain their measured baselines.

The exporter now retains semantic object and inherited door ownership as complete
vertex/face/corner spans. `check-refinement-export.py` reads binary FBX independently
and compares every retained corner against freshly evaluated source geometry,
winding, normals and primary UVs. It verifies owner coverage and exact unchanged
atlas bytes. Five corruption controls reject changed position, normal, UV,
winding and an owner coverage gap in each family.

This check exposed custom-normal quantization after merging in Blender. Fresh
exports now restore the exact evaluated vectors in the FBX's baked axes using
the existing native normal encoder. Final corner-normal error is zero; position
error is below 0.000001 FBX units and UV error below 0.00000003. The actual bundled
B42 importer accepts all eight bodies and both unchanged canonical wheel meshes.
This changes only fresh exports, not historical assets to imitate an unrelated
encoding failure.

See [compact checks](evidence/motorhome-refinement-20261027/compact/export-checks.json),
[larger checks](evidence/motorhome-refinement-20261027/large/export-checks.json),
[native importer results](evidence/motorhome-refinement-20261027/native-import.txt),
and each family's source/clearance certificates in that evidence directory.

## Mac trial and delivery

Disposable isolated Mac Run43 uses a new clone of Run29 and fresh exact payload/
preference backups under `.local/motorhome-refinement-20261026/runtime/`.
Eight checked staged FBXs replaced only this mod's test snapshot; all enabled
lists and prior saves were retained. The development helper is exact-world guarded.
All eight candidates spawned with 35 parts and were inspected at settled noon.
Compact Ivory and larger Ivory were inspected at settled midnight, headlamps
off/on. Twelve settled scene records and three evidence-corruption controls pass;
see [native results](evidence/motorhome-refinement-20261027/native-results.json).
These are visual spot checks, not performance, driving/door/damage, all-variant
night, physical controller or independent-client MP acceptance. Existing solar
speckle and scenery/pole occlusion remain; no vegetation was removed. The console
retains baseline sandbox map/tile and third-party skeleton warnings; it has no
trial helper error/timeout. No new mapped interior was introduced.
The committed console copy trims trailing whitespace; the original raw log is
retained under the runtime backup directory.

Ordinary native workflow views, at 1280×800 logical resolution (Retina captures):

![Compact armored pair](evidence/motorhome-refinement-20261027/compact-armored-day.png)
![Larger armored pair](evidence/motorhome-refinement-20261027/large-armored-day.png)

The evidence folder also contains both base pairs and each size's night lamp
off/on images. These document the prototype in the actual game, without claiming
a pixel-matched comparison with the preceding model revision.

Normal save/quit and `GameThread exited` are confirmed. This mod's exact fresh
pretrial common/42 snapshots (493/3 files) and options/latestSave were restored,
the helper removed, and enabled lists verified unchanged. Run43 remains disposable
and recoverable. See [cleanup](evidence/motorhome-refinement-20261027/cleanup.json).
Full host validation passes 20 Lua/21 Python specs, 50 parsed Lua files, 15
translation tables and immutable upstream hashes. `sync-previews.sh --mac`
repeated validation and verified common/42 checksums in the standard isolated Mac
preview, still disabled; Tour restoration is a separate exact pretrial snapshot.

The user requested a final Deck sync of the preceding rendering prototype,
which succeeded. All further testing and deployment are Mac-only by the user's
latest instruction. No Deck runtime or new geometry delivery is inferred.
