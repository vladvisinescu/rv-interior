# 65 Cortado Nightcap

Original authored Cortado assets, independent from the Nomad vehicle IDs and
Blender masters. User authorized native Mac integration on 2026-10-25, then
selected an existing furnished interior. Nightcap has native Mac acceptance.
The requested Sunbrew and Critical Brew editions now have HD review files,
native asset exports and independent vehicle IDs; their native scene review is
pending while the user reviews Nightcap.

The high-definition master stays in the independent Clark Cortez study:
`outputs/nightcap-hd-v003-wide-cab-windows/Cortado_Nightcap_HD.blend`.
The exporter pins its SHA-256 and never saves over it. No runtime asset points
to that workspace. The payload contains only original FBX meshes, RGBA PNG
atlases, shaders and supported native script/Lua definitions.

## Reproduce

Run Blender in the background with that approved master, then:

```
--python-exit-code 1 --python tools/cortado/export-nightcap.py -- FRESH_DIRECTORY
python3 tools/cortado/install-nightcap.py FRESH_DIRECTORY
./scripts/validate.sh
./scripts/sync-previews.sh --mac
```

The installed manifest records exact source and asset hashes, object reductions,
triangle and split-vertex counts, material roles and native model bounds.
Temporary export edits reduce bevels, remove sub-pixel optical flutes and cable
filaments, dissolve near-coplanar faces and share per-object UV projections.
The main silhouette, enlarged cab glazing, repaired corner structures, roof
contrast, decorations and rear spare remain. Four road wheels are separate
native rotating/steering models. The source front is -Y; export rotates it to
the tested +Y convention. Native script X is negated for wheel placement.

The vehicle is `Base.Cortado65Nightcap`, displayed as **65 Cortado Nightcap**.
It derives mechanics directly from vanilla StepVan, with its own dimensions,
axles, access areas and tow points. It does not inherit a Nomad template.
The StepVan-compatible base mass retains suspension headroom; it is gameplay
tuning rather than a claim about the real vehicle's curb weight.

Rear access shares the existing compact 2x4 furnished Scamp room pool, through
the normal RV Interior ownership/allocation and transition guards. New Cortados
select its existing L026 furnished theme (eight shared slots). Existing durable
allocations stay unchanged. On entry, only the Cortado's original tall bookcase
is replaced with a native half fridge; all stored item objects transfer intact.
Player-replaced furniture is preserved. Shared Scamp map assets stay unchanged.
All three exact Cortado editions are registered. There is no natural spawn
distribution yet: use the native debug vehicle spawner for this development
version, or the dedicated disposable-world smoke helper.

Roof solar, dish, winch and armor remain visible equipment without new power,
recovery or protection simulation. Native part installation, fuel, battery,
mechanics, seats and cargo use the existing vanilla mechanics. Door/window
geometry is closed and does not animate or disappear with native damage.
Custom destruction and animated door assets remain later production work.

`native-smoke.lua` is a development-only helper. Never place it in the shipped
payload. It checks one exact disposable world and has bounded callbacks; drive
sampling is opt-in and expires within 20 seconds. It never simulates input.
See `docs/cortado-nightcap-mac-20261025.md` for observed Mac results and limits.

The polish pass uses opaque smoked living/rear glazing, retains transparent
front cab glazing and removes the residential section of the export's floor.
Both seated characters are enabled, with the driver aligned to the cab seat
and steering wheel. Softer diffuse shading, darker bright trim and removal of
sub-pixel silver solar wires reduce harsh glints. This is asset polish, not a
full-scene anti-aliasing implementation. Native Screen Filter = Linear was
checked separately in the isolated game; the mod never forces global settings.
See `docs/cortado-nightcap-polish-20261025.md` for the second native review.

## Other paint editions and satin shader candidate

`build-color-variants.py` opens the pinned v003 master in background Blender,
changes material values, adds original flat paint/decal geometry and saves into
a new output directory. It never changes the live scene or the Nightcap file.
Sunbrew has a faded orange body, warm cream roof and paired cream side sweeps.
Critical Brew has a petrol-teal body, cream roof, quiet period stripes, a small
rear constellation/orbit and five small hobby badges per side. Its cab/front
and armor carry no hobby motifs.

Export each new .blend with `export-nightcap.py -- NEW_STAGE Sunbrew` or
`CriticalBrew`, then run `install-color-variants.py SUNBREW_STAGE HOBBY_STAGE`.
Edition atlases reserve the original Nightcap material slots so shared road
wheel UVs remain correct. Original road-wheel mesh files are reused under
edition-specific model IDs. Physics and access dimensions match Nightcap.

The initial new-edition candidate used `CortadoSatinBody` / `CortadoSatinWheel`. Smooth native
diffuse lighting replaces quantized bands. Mask RGB selects paint, metal,
rubber, solar and cloth; mask alpha stores roughness without changing cab glass
opacity. Three environment samples broaden rough reflections, native light
and tint gate reflected color, and native bulb controls apply last. This is a
lightweight native-compatible satin approximation, not a full PBR renderer or
anti-aliasing implementation. Nightcap's accepted shaders/atlases remain intact
for comparison. Do not claim a Blender render proves the game shader's result.

`check-shaders.c` is development-only macOS OpenGL tooling. It compiles/links
the candidate and draws into a one-pixel offscreen target to check dark versus
lit materials, metal/rubber separation, glass opacity and native lamp switches.
Translate the B42 static vertex's version/attribute syntax to GLSL 120 in an
ignored staging copy before running it. This does not launch a game and does
not certify engine uniform uploads or Steam Deck performance.

## Exterior lighting repair — 2026-10-26

All three editions now use native ambient/direct lighting without environment
samplers. The installed B42 OpenGL 2.1/reflections-off path skips skybox texture
binding, while its automatic no-reflection fallback applies only to vanilla
shader names. The previous custom shaders could read unavailable textures;
Nightcap also applied optical reflections after lighting. Both issues are
removed. Paint/rubber/cloth stay diffuse, metal has subdued roughness-dependent
local sheen, and cab glass preserves its original tint and alpha. A bounded
Y-up ambient hemisphere restores roof/side/underside form without inventing a
sun input. Native light direction and bulb/battery controls are preserved.

Run `python3 tools/cortado/check-shaders.py` for all four shader compile/link and
framebuffer checks. This replaces the manual staging procedure above and checks
native binding requirements, directed/transformed light, dark optics, matte
materials and lamp switches. Only generated files under ignored `.local/` are
written. Native roof/shader comparisons and the subsequent normal-import repair
are recorded in `docs/cortado-native-normals-20261026.md`. See
`docs/cortado-exterior-shaders-20261026.md` for shader causes, evidence and limits.

The requested working-door and hinge implementation is planned separately in
`docs/cortado-doors-hinges-plan-20261026.md`. No animated doors ship in this pass.

## Native FBX normal import check

`fbx_normals.py` converts fresh Blender exports to `ByPolygonVertex/Direct`
normals. The isolated game's bundled Assimp silently drops the previous
`ByVertice/IndexToDirect` channel. `tests/cortado_normals_spec.py` checks all three
body files and both shared wheels; `CheckNativeNormals.java` additionally imports
those files through the actual bundled native library, without launching PZ.

From this repository on the isolated arm64 Mac, use the existing cached ECJ
3.44.0 compiler (the same pinned compiler described in `docs/map-conversion.md`).
Its SHA-256 must be
`14c46ddc2e511c46c998da728f6a80f13a689c920f3832402f7ad150f6a6188d`.
The following uses the already-present cache; it downloads and installs nothing:

```sh
CORTADO_BUNDLE='/Users/visinescu/Applications/PZ Testing/Game/PZ Testing.app'
CORTADO_JAVA="$CORTADO_BUNDLE/Contents/PlugIns/jre-aarch64/Contents/Home/bin/java"
CORTADO_JAR="$CORTADO_BUNDLE/Contents/Java/projectzomboid.jar"
CORTADO_ECJ='.local/bridge-prototype/ecj-3.44.0.jar'
shasum -a 256 "$CORTADO_ECJ"
mkdir -p .local/cortado-native-check
"$CORTADO_JAVA" -jar "$CORTADO_ECJ" -25 -cp "$CORTADO_JAR" \
  -d .local/cortado-native-check tools/cortado/CheckNativeNormals.java
"$CORTADO_JAVA" --enable-native-access=ALL-UNNAMED \
  -cp ".local/cortado-native-check:$CORTADO_JAR" CheckNativeNormals \
  "$CORTADO_BUNDLE/Contents/Java/libjassimp.dylib" \
  common/media/models_X/vehicles/Cortado_Nightcap.fbx \
  common/media/models_X/vehicles/Cortado_Sunbrew.fbx \
  common/media/models_X/vehicles/Cortado_CriticalBrew.fbx \
  common/media/models_X/vehicles/Cortado_WheelDriver.fbx \
  common/media/models_X/vehicles/Cortado_WheelPassenger.fbx
```

Generated classes stay under ignored `.local/`. No Java or compiler is a runtime
mod dependency. A passing import proves the library receives varied unit normals;
native lighting, appearance and physical Deck results remain separate checks.
See `docs/cortado-native-normals-20261026.md` for the diagnosed fallback and native
comparison evidence. Working doors/hinges remain the separate planned follow-up.

## Contact/material realism candidate — 2026-10-26

The current exporter also bakes original contact visibility from the approved
geometry in background CPU Cycles. It keeps original positions, normals and
paint UVs, adding separate charts for broad receiving assemblies. A mirrored
2048-square `_Surface.png` is bound through the family's formerly neutral
`textureRust` slot. Ambient-only contact shading, consistent material roughness
and camera-aware local highlights add depth without changing the design or
introducing a skybox dependency. Shared wheel files/UV slots remain intact.
`surface_bake.py` refuses to run in live Blender. Its temporary UV/bake mesh is
separate from the exported mesh and the approved master.

`cortado_surface_spec.py` verifies the approved geometry/primary UV fingerprints
and samples the actual roof-case contact region. The native importer checker
also requires a usable secondary UV channel and the 65,000-vertex bound. Full
host checks and the expanded offscreen shader checks pass. The initial Mac
contact-shading comparison was observed; the Mac locked before the final optical
refinement and remaining native checks/cleanup. These remain pending manual
unlock. Deck delivery remains pending because the user closed the Deck.
See `docs/cortado-realism-20261026.md` for the read-only KI5 study, exact scope,
resource cost and verification boundaries.

## Approved audit revision — three-edition staged export

Use `export-approved-review.py` for the user-approved 2026-10-26 corrections.
It reads the hash-pinned corrected source, derives Nightcap/Sunbrew/Critical Brew
from the same geometry, retains edition art, and exports from actual authored
door ownership instead of the legacy face-index splitter. `review_parts.py`
keeps a compatible body/driver set and optional unbound passenger/rear rigs.
`review_edition_art.py` reuses the original edition palettes and paint shapes.

Run `check-review-export.py` and `check-review-native.py` on the staged directory
before considering integration. The latter extends the existing door importer
check with an explicit side and pivot; its default driver behavior is retained.
The corrected HD body exceeds the legacy triangle target, so export success is
not an installation or performance acceptance. See
[the export record](../../docs/cortado-approved-export-20261026.md) for exact
commands, measured costs, evidence, and remaining native work.

## Six equipped/stock variants — 2026-10-26

The current delivery replaces Nightcap's appearance/name with approved Pewter
while retaining its internal ID. Sunbrew and Critical Brew keep their palettes.
Each has a separate bare stock script. See
[the six-variant record](../../docs/cortado-six-variants-20261026.md) for identities,
source pins, omission policy, commands, verification and deployment scope.

On the hash-pinned grey master, background Blender runs
`prepare-six-sources.py -- FRESH_DIR EDITION`; export each resulting pinned
source with `export-approved-review.py -- FRESH_DIR EDITION`. Independently run
`check-review-export.py STAGE_ROOT --negative-controls --predecessor OLD_V2_STAGE`
and `check-review-native.py STAGE_ROOT`. After both pass,
`capture-cab-reference.py STAGE_ROOT --six` writes the reference once;
`install-approved-review.py STAGE_ROOT --check` preflights all six before an
installation without `--check`. Existing references are never overwritten.
