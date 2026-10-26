# Compact/larger motorhomes: Cortado technical transfer

Work resumes under [COD-97](https://piurel.atlassian.net/browse/COD-97) and
[COD-123](https://piurel.atlassian.net/browse/COD-123), from `4da7e8a`.
Read their latest six-Cortado delivery comments, COD-108–112's bounded history,
and COD-113–116/122's acceptance boundaries. Eight motorhome variants remain
the target: two sizes × two existing paints × base/armored. Cortado's six trims,
new paint, opaque cab, removed cab furniture and removed bumper fittings are
vehicle-specific user choices; they are not motorhome redesign instructions.

## Editable sources and installed baseline

The latest accepted editable sources still match the finished asset manifest:

| Family | Source under `.local/` | SHA-256 |
| --- | --- | --- |
| Compact | `motorhome-compact-finish-review-20261025-v3/Nomad_Block_Camper_Finished_Review.blend` | `ecad29cb37357541ad595c033749cb5d07f09c9a12a01f009141f66ccffa0459` |
| Larger | `motorhome-large-finish-review-20261025-v4/Nomad_Large_Motorhome_Finished_Review.blend` | `d36df76b5e063abe8db473bfe2dca7520760b88b8899ebd2c481bb94e27bd323` |

Byte-identical authoring copies, certificates and full per-object evaluated-cost
inventories are in `.local/motorhome-transfer-20261026/sources/{compact,large}`.
`tools/motorhome/audit-source.py` reads them without saving. The checked-in
[audit summary](evidence/motorhome-transfer-20261026/baseline-audit.json) records
all eight rows, largest components, owner groups, pivots, protected clearances,
actual installed triangles, texture byte costs and hashes. The detailed inventory
stays local. The original masters/certificates are untouched.

| Family/style (both paints) | Evaluated authoring triangles, all wheels | Installed body triangles | Complete installed triangles, four road wheels | Imported body vertices |
| --- | ---: | ---: | ---: | ---: |
| Compact base | 19,388 | 15,260 | 19,212 | 29,352 |
| Compact armored | 26,300 | 22,172 | 26,124 | 42,876 |
| Larger base | 21,364 | 17,236 | 21,188 | 33,000 |
| Larger armored | 28,276 | 24,148 | 28,100 | 46,524 |

The larger body's cosmetic rear pair is included in the body column. Each
separately drawn road wheel is 988 triangles / 1,824 imported split vertices.
Source-vs-export totals differ partly because the exporter drops zero-area faces;
the audit does not label authoring vertices as native split vertices. Body color,
mask and lamp atlases total 96 MiB decoded RGBA8 across eight variants, excluding
wheel textures, mipmaps and driver allocations. Alias counts are not draw calls.
This iteration adds no geometry, texture sample or texture-memory cost.

Rerun source checks retain 35 mm sampled authored wheel clearance, 55 mm recess,
120/141.6 mm door/arch gaps, 20 mm primary roof-equipment gap, 38.36 mm spare/case
body gap and 32/35.65 mm spare/hardware gap (compact/larger). Five aperture probes
and all three Blender door poses pass per variant, as does paint-pair geometry
identity. These are the existing verifiers' documented samples, not continuous
collision/steering or native suspension certification.

The original Step-Van accessories have a separate pipeline in
`tools/nomad-exterior/`: serialized `roof-geometry.json`, original solar loadout
and a privately derived KI5 rack. The motorhome builder does not import those
sources or reference their native meshes. Similar racks/cases are not evidence
of shared editable objects. No Step-Van or third-party asset changes in this pass.

## Transfer decisions and outstanding defects

| Topic | Current evidence and action |
| --- | --- |
| Native normals | All eight bodies and two road wheels pass the actual isolated B42 importer with varied finite unit normals. Their **ByPolygonVertex/IndexToDirect** encoding works. Cortado's failed **ByVertice/IndexToDirect** case does not justify re-encoding these bytes. Added independent host checks and forty missing/collapsed/mapping/index corruption controls; retain the bundled-import gate for future exports. |
| Shader bindings | Confirmed applicable defect: `NW_MotorhomeBody` sampled skybox units that native `Model.DrawVehicle` skips on OpenGL21/reflections-off. Custom names receive no vanilla `_noreflect` substitution. Read-only installed code and the Cortado record establish this; the old shader fails the new offscreen guard. |
| Materials | First candidate removes that dependency and the projected-position eye approximation. It uses scene ambient, actual five local lights and the orthographic view direction, keeping diffuse solids and subdued optical highlights. Y-up ambient exposure is authored shaping, not directional sunlight. Native rust binding/strength, six lamp masks, original tint, cab/living alpha .55/.62 and vehicle fading remain. No full-scene reflection/PBR claim. |
| Contact baking | Motorhomes currently have primary UVs only, per-face atlas projection and no independent contact chart/receiver policy. Cortado's secondary-UV bake cannot be plugged in as a shader-only change. A future pilot must preserve exact primary UV/corner/owner correspondence and native rust semantics, exclude thin optical layers, budget seam vertices and decoded texture memory, and validate actual roof-case contact against an exposed receiver. Matching paint pairs can share a geometry-specific bake. |
| Cab enclosure | Existing model has a full raised cab floor, lined shell, wheel housings and furnished transparent cab; source apertures/poses pass. Preserve that design. Cortado's cab-content removal/opaque glass are not transferred. Broader ground/inner-liner visibility and foliage must be checked natively before claiming complete enclosure; vegetation overdraw was also observed on vanilla and must not be "fixed" by editing the world. |
| Doors | Three source groups are inventoried through their parent chains; 940 triangles per front leaf, 560/596 per rear leaf (base/armored), with signed ±75° cab and −80° rear poses. Native export still flattens them closed. Do not copy Cortado's 70° pivot or identify ownership by mesh-name substring. COD-114 needs disjoint exact owner partitions, sweep/contact screens, closed recovery, installed/removed glass/door state and ordinary native actions/save reload. |
| Export/delivery | Keep source-bound certificates, independent FBX round-trip/corner checks and native import gates. Eight current body/wheel FBXs and all PNGs are byte-identical in this iteration. New shader digests and pending acceptance are recorded independently in the delivery manifest; rebuilding cannot inherit an old visual pass. IDs, parts, seats, wheel binding, physics and room state are stable. |

Relevant Cortado records: [normals](cortado-native-normals-20261026.md),
[shader constraints](cortado-exterior-shaders-20261026.md),
[contact/material baking](cortado-realism-20261026.md),
[enclosure/clean seams](cortado-concealed-cab-20261026.md),
[door ownership/state](cortado-driver-door-20261026.md),
[approved exports](cortado-approved-export-20261026.md),
[native checks](cortado-approved-game-check-20261026.md) and
[six-trim delivery](cortado-six-variants-20261026.md). Superseding entries matter:
the old skybox/PBR experiments, exposed hinge covers and stale deployment/pending
states are history, not current prescriptions or acceptance of these motorhomes.

## Tools and first checks

Live Blender MCP reports Blender 5.1.2/addon 1.8/protocol 15, scene inspection,
Python execution and screenshots available; libraries/generators are off.
Before any changes it showed the saved, clean Pewter v2 review. No live Blender
file is switched or edited by this task; all source reads/checks use separate
background processes. A later read-only check found the saved/clean
`cortado-armour-study-20261026/v1/Cortado_Pewter_ARMOUR_STUDY_v1.blend` open.
That independently changed live scene was also left intact; do not restore an
earlier live file over subsequent work.

No PZ MCP tool is exposed in this chat. The installed skill's resolved checkout
prints its static catalog using `.venv/bin/python -m pz_dev_mcp.capabilities`:
eight bounded read-only APIs, explicit world/epoch/handle prerequisites, no
fixture creation/reload/screenshot/live-assertion automation. Connection readiness
and current-world identity are not observed. No profile/server ownership or
active bridge installation is changed to obtain access.

Commands:

```sh
python3 tools/motorhome/check-native-import.py .local/motorhome-transfer-20261026/native-verified
python3 tools/motorhome/check-shaders.py --baseline-negative-control
./scripts/validate.sh
```

The actual native importer passes all ten meshes. Offscreen macOS OpenGL passes
compile/link, inactive skybox samplers, hemisphere contrast, directed/transformed
lights, orthographic optical highlights, optical darkness, both accepted glazing
alphas and native fade, preserved rust and all six independent lamp roles. The
previous shader fails the unavailable-sampler guard. Full host validation passes
50 Lua sources, 15 dictionaries, 20 Lua and 21 Python specs with upstream intact.
These checks alone are not an in-game visual result.

Ordinary audit references below reuse the accepted armored source renders;
they show the design being protected, not native shader improvement or a new
authoring refinement:

![Compact source audit baseline](evidence/motorhome-transfer-20261026/compact-baseline.png)
![Larger source audit baseline](evidence/motorhome-transfer-20261026/large-baseline.png)

## Native comparison and handoff

Disposable Run42 is cloned only from the prior disposable Run29. The isolated
Tour was confirmed stopped before preparation. Its exact pre-trial mod payload,
options/latestSave and enabled-list hashes are backed up locally. Candidate eight
vehicles and two separate old-shader controls use the unchanged native assets;
world-scoped development files never ship. Native observations and cleanup are
recorded below after they occur. Run29's accepted daytime glazing and old Run28
driving remain historical evidence, not acceptance of this shader or these IDs'
full driving, doors, damage, controller or multiplayer behavior.

Run42 completed all ten spawn/35-part checks and fifteen settled scene records.
All eight candidates and both separate old-shader controls were inspected at
verified noon (day strength .84075, night 0). Compact Ivory and larger Ivory
were inspected at midnight (day 0, night 1), headlights off/on. The unchanged
native street lamps illuminate these scenes orange; they are not blackout tests.
Both headlamp lenses visibly switch, while unlit body/optical surfaces darken.
Cab glass remains transparent and readable, and both paints/base/equipped designs
remain intact. The new finish removes reliance on unavailable reflection inputs;
it does not provide full-scene mirror/skybox reflections.

The source clock/part/headlight assertions are in
[native results](evidence/motorhome-transfer-20261026/native-results.json) and
[scene log](evidence/motorhome-transfer-20261026/native-scenes.txt). Run
`report-material-trial.py LOG OUTPUT.json` to check them; omitted fixture,
missing night/lamp and timeout controls are rejected. A 250 ms native keypress
was required for game polling; the earlier instantaneous CUA keys were missed
and are not counted as observations.

These are bounded visual spot checks from a crowded disposable fixture,
not pixel-matched A/B measurements or complete camera/headings/optical-sorting
acceptance. The controls and candidates use identical mesh/PNG bytes, but their
positions differ. Trees, poles and native vegetation overdraw obscure parts of
some views; no vegetation was removed to improve evidence. Existing solar-cell
speckle and simple per-face material detail remain refinement items. Native
performance, independent tail/brake/bulb-removal/battery behavior, all eight
night conditions, driving, damage and multiplayer are not certified by this run.

Ordinary native workflow images (unaltered app screenshots):

![Compact base, both paints, noon](evidence/motorhome-transfer-20261026/native-compact-base-day.png)
![Compact armored, both paints, noon](evidence/motorhome-transfer-20261026/native-compact-armored-day.png)
![Larger base, both paints, noon](evidence/motorhome-transfer-20261026/native-large-base-day.png)
![Larger armored, both paints, noon](evidence/motorhome-transfer-20261026/native-large-armored-day.png)

The Tour quit normally, saved the disposable world and logged `GameThread exited`.
Its exact process was confirmed absent before restoring only this mod's two
pre-trial payload trees. Temporary helper/reference files are gone; options and
latestSave match the fresh backups byte-for-byte, with only the expected temporary
window-size/latest-save differences before restoration. Source/default enabled
lists are unchanged. Run42 and local raw logs/backups remain recoverable.
The previous Cortado demo snapshot/selected save is preserved. See
[cleanup](evidence/motorhome-transfer-20261026/cleanup.json). Standard preview
deployment is separate from this exact restoration of the earlier Tour snapshot.

`./scripts/sync-previews.sh --mac` repeated the full suite and verified exact
common/42 parity at the standard Mac preview, still disabled. The Deck was
reachable but its real `ProjectZomboid64.exe` process was running during the first
preflight, so that attempt made no transfer. After the user closed the game and
requested a final sync, exact common/42 parity was verified at the established
Proton destination; its existing enabled state was unchanged. See the
[final sync log](evidence/motorhome-transfer-20261026/deck-final-sync.txt).
The user now directs Mac-only testing and deployment, with no further Deck work.
Deployment parity is not physical Deck appearance/controller/performance acceptance.

The two ordinary armored-pair screenshots are committed with the evidence and
attached to COD-123 as attachments **10056** (compact) and **10057** (larger).
After the initial automatic review rejection, the user explicitly approved both
uploads. Both attachment operations succeeded; comment **10670** captions their
native scope. The image-upload hold is resolved; the broader matrix remains open.
