# Cortado procedural damage coordinate correction — 27 October 2026

At `a681e05`, the damage shaders classify raw imported vertices as source
coordinates. B42 reverses source Z during FBX import, so fixed-body window and
panel ownership can select the opposite longitudinal region. Nomad's later
individual-pane review exposed the gap in both families' earlier raw-import and
source-space GPU probes. Cortado's matrix upload is correct; this is a separate
coordinate defect. Earlier all-window damage views could not establish individual
fixed-body pane isolation.

## Correction

`shaders-v7` under `.local/cortado-bodywork-20261027/` changes only the procedural
varying to `vec3(vertex.x, vertex.y, -vertex.z)` and clarifies its source-space
comment. Actual rendered vertices, normals, bone palettes, transforms, UVs,
materials, lighting and approved geometry remain unchanged. All three rigid
leaves retain their explicit window/condition selectors.

The installed game's `FileTask_LoadMesh.loadFBX` supplies seven default flags:
`FIND_INSTANCES`, `MAKE_LEFT_HANDED`, `LIMIT_BONE_WEIGHTS`, `TRIANGULATE`,
`OPTIMIZE_MESHES`, `REMOVE_REDUNDANT_MATERIALS`, `JOIN_IDENTICAL_VERTICES`.
Cortado adds no script postprocess overrides. `ImportedStaticMesh` writes the
imported X/Y/Z directly into vertex attribute zero; model transforms remain a
separate render operation. The old raw checker used only triangulation/joining.

`check-native-glazing.py` now checks all 24 installed glass-bearing meshes using
the actual bundled importer and those seven flags. Immutable semantic owner/face
ranges supply 42 window owners and 1,200 unique corners. It compares imported
XYZ to source X/Y/−Z and records the actual matched native vertex values for the
GPU probe. Omitting handedness fails against those same source corners.

The strengthened GPU harness preserves the shipped vertex recovery expression
and supplies the actual imported coordinates, instead of replacing the entire
varying with source-space test points. Nine programs pass 125,184 independent
corner/native-cell removal cases. Existing crack, darkness, progressive wear,
light/contact/fade checks pass, with five additional fixed-body condition regions.
Corrupt controls reject omitted Z recovery, incorrect matrix upload transpose,
and the earlier full-length roof-stripe projection.

Reproduce without launching a game or touching Blender:

```sh
PYTHONPYCACHEPREFIX=.local/pycache python3 tools/cortado/check-native-glazing.py FRESH_NATIVE_OUTPUT
PYTHONPYCACHEPREFIX=.local/pycache python3 tools/cortado/stage-damage-shaders.py FRESH_SHADER_STAGE
PYTHONPYCACHEPREFIX=.local/pycache python3 tools/cortado/check-damage-shaders.py FRESH_SHADER_STAGE FRESH_NATIVE_OUTPUT/native-points.tsv
```

The final command requires macOS offscreen OpenGL access. Generated Java/classes
stay ignored and never ship. [Evidence](evidence/cortado-glazing-handedness-20261027/README.md)
records exact inputs, hashes and the current acceptance level.

## Native verification and delivery

Run50 now verifies 24 controlled native pane-state cases on grey equipped and
stock: all six panes separately at 50 and 0, each with the other five at 100.
Native window destruction, condition and item absence assertions pass. Selected
front/rear views corroborate the original failure's correction: both windshield
halves show fine crack marks at 50, disappear at zero and expose the cab structure;
destroying rear glass leaves the windshield intact. Rear glass opens its own
aperture. Full side-pane readability is not certified by the dark backing and
guarded views; actual-import/GPU tests independently cover every glass corner.

The failed stock placement ran out of clear loaded slots. The existing bounded
factory action pad retired only the owned diagnostic vehicle, preserving all
source-world/crafted vehicles. A malformed long console alias call and debugger
images are excluded. Short binding calls recovered the fixture. The temporarily
changed debugger-on-error preference was explicitly restored before normal quit.

The owned game normally saved/quit. Exact fresh Tour common/42 payload snapshots,
options/latestSave and enabled lists were restored; the source Run41 save is
unchanged and the helper is removed. Nomad received the explicit cleanup handoff
and owns Tour again for Run51. Blender and the normal game were untouched.
The correction is promoted to all eighteen shader sources and six asset manifests;
approved geometry/scripts/textures remain unchanged. The sleeping Deck has not
been contacted. Final validation and Mac-only checksum sync pass; the preview remains disabled
and its enabled list is unchanged. Receipts are recorded with the
[native evidence](evidence/cortado-glazing-native-20261027/README.md).

The owned console and observed screenshots are archived under that attempt,
with hashes in `acceptance.json`. The narrow
`install-glazing-correction.py --check` promotion guard requires both grey
equipped/stock programs to have all six panes individually at 50 and 0 while
the other five remain at 100, observed image hashes, exact candidate sources and
unchanged predecessor/manifested assets. Its installer updates only the eighteen
shader sources and six asset manifests. It performs no runtime or preview access.
Cleanup also supports a prepared attempt that never launched, without attributing
the previous owner's console to Cortado.

Run47's existing crafting, learning, fitting, repair, save/reload, electrical,
door/access and model-preservation evidence retains its recorded scope. Its old
source-space shader/raw-import checks do not certify this handedness fix. Keep
the approved plough, five small roof lamps/two supports, all six identities and
original evidence unchanged. The sleeping Deck remains explicitly deferred.

Track this correction on [COD-116](https://piurel.atlassian.net/browse/COD-116).
