# Cortado material realism pass — 2026-10-26

The user requested the best practical photorealistic attempt and asked to study
KI5's approach. The approved Cortado shape, three palettes, cab/privacy glass,
roof equipment and gameplay remain fixed. This is a material/authoring pass.

## Read-only KI5 study

Inspected the installed isolated copies of KI5's '85 Chevrolet Step-Van,
Campers! and that DAMN Library. The Step-Van's 42.13 vehicle script selects
`damn_vehicle_shader`, with separate body/interior/part meshes and authored
shell, mask, light, rust and damage atlases. Its 1024-square white shell atlas
contains localized panel shading, recessed borders, seals, hardware detail and
restrained painted highlights. Those details are in the source texture, before
native lighting is applied. The common library shader still primarily combines
scene ambient, five native local lights and material/part masks; it is not a
full physically based rendering pipeline.

Relevant read-only source files are under the isolated sandbox's
`UserData/mods/Workshop_3614034284_85chevyStepVan/` and
`UserData/mods/Workshop_3171167894_damnlib/common/media/shaders/`.
No KI5 mesh, texture, shader code or runtime dependency is copied into Cortado.
The original material authoring below adapts the general technique of baking
stable form/contact information into an asset rather than inventing a sun light.

## Original Cortado implementation

Background Blender bakes contact visibility from the existing Cortado geometry,
using a 45 cm AO distance and 32 samples. There is no baked directional sun,
world/terrain shadow, or claim that unloaded surroundings are represented.
Large receiving assemblies get an independent secondary UV channel. Tiny
fittings remain occluders but use an explicit unbaked sentinel to bound seams
and native vertex count. UV operators run on a disposable mesh copy; only the
new chart coordinates transfer back by face/vertex identity. Source masters and
the live Blender scene are never saved or controlled by the baker.

Each original visibility atlas stores 2048×1024 chart pixels in a mirrored
2048×2048 RGBA image. The mirror makes the result invariant to the native V flip,
matching the existing atlas convention. A new regression locates the real roof
cap from shipped FBX geometry and verifies that the point beneath the front
case is more occluded than the adjacent exposed roof, independent of packing.

The native `textureRust` slot binds this family-specific data atlas; the family
previously used a transparent neutral rust texture and had no visible authored
rust treatment. Its sampler stays active for the renderer's vehicle-classification
contract. The shader uses secondary UVs for this data and primary UVs for color,
material and lamps. Contact visibility scales ambient illumination only, with a
bounded 0.40–1.00 multiplier. Direct native lights and active lamp emission remain
independent; no surface gains an emission floor. Invalid/unbaked chart coordinates
retain normal lighting. Thin solar/glass layers are excluded from AO response to
avoid coplanar self-occlusion noise.

Material classes/roughness now apply consistently to Nightcap as well as the
other editions. Original color and light PNGs and all primary material slots
remain unchanged. Paint has a small local dielectric highlight; metal, solar and
optical fittings have their own subdued responses; cloth/rubber stay matte.
Highlights use the light/view half vector. For PZ's orthographic camera, the
cross product of the native MVP's projected right/up rows supplies the viewing
direction in normal space, instead of using projected positions as eye vectors.
No unbound skybox sampler is reintroduced. This remains a native-compatible
approximation, not full PBR, dynamic reflection or scene anti-aliasing.

## Preservation and cost

`surface-reference.json` records semantic array hashes from commit 7318055.
Independent shipped-FBX checks require identical positions, polygon indices,
normal vectors and primary UV arrays. Only the secondary UV data is added.
Shared wheel files remain byte-identical; their slots/rotating models are stable.
Color palettes, paint/decal geometry and all original lamps/opacity are preserved.
Vehicle IDs, dimensions, handling, seats, cargo, native power, durable room state
and furnished interiors have no gameplay change.

The bundled native importer receives 51,732 / 51,747 / 54,819 body vertices for
Nightcap / Sunbrew / Critical Brew, below the 65,000 ceiling. The extra charts
increase vertex seams without adding triangles or draw calls. Each edition adds
one 2048-square data texture: roughly 16 MiB decoded RGBA8, shared by instances
of that edition. A live shader adds one existing-slot texture sample. Physical
Deck performance remains a separate check.

## Verification

Host/import/OpenGL and native comparison results are recorded after the final
review. Evidence and disposable helpers remain ignored under
`.local/cortado-realism-v6/`. No helper, compiler or Java class ships in payloads.

The full host suite passes with upstream intact, 50 Lua sources, 15 translation
tables, 20 Lua and 16 Python specifications. The five actual shipped FBXs pass
the bundled native importer, including the usable mirrored-half secondary charts
and vertex ceiling. Expanded macOS OpenGL framebuffer checks pass for ambient
contact, unbaked-sentinel fallback, unaffected direct lighting, clean optical
layers, view-dependent local highlights, dark surfaces, cab alpha and lamps.

Native testing uses disposable `RVInteriorRepair_CortadoSurface_20261026_Run34`,
cloned from the prior disposable Run33. Previous finish 7318055 is loaded under
a separate development-only reference ID. Both the initial candidate and old
finish were observed at settled noon with day strength 0.84075 and night strength
0. Original geometry/paint is retained; new shade is visible around the front
case, roof fittings and lower recesses. These are visual spot checks, not a
photorealistic-rendering or performance certification. The comparison vehicles
settle at slightly different physics angles; captures are not pixel-matched.
Fine solar-cell patterning is also visible in the old reference. The final
optical AO exclusion avoids amplifying coplanar-layer artifacts, but that final
refinement has only offscreen verification so far.

The Mac locked during the comparison. Native controls stopped; final-refinement
review, other editions/heading/night/lamp checks and clean shutdown remain pending
manual unlock. The isolated Tour is paused in Run34 with its exact-world probe
and reference files; they are not in the source payload. Preferences before this
run are backed up under `.local/cortado-realism-v6/preferences/`. After authorized
resumption, normally save/quit, remove the exact temporary probe/reference files
by restoring common/ and 42/ snapshots, and restore preferences after checking
for intervening user changes. Do not close another session or alter the normal
game to complete this cleanup. The Deck is closed by user instruction; no retry,
transfer or launch was attempted in this iteration.

The final host-validated candidate was checksum-synced with
`./scripts/sync-previews.sh --mac` to the standard isolated Mac preview, which
remains disabled in its default mod list. This does not overwrite the paused
Tour comparison session. The running Tour still has the initial candidate and
reference snapshot; it must load the final optical refinement after a future
authorized restart/review. No enabled-mod list, normal-game payload or Deck file
was changed. The source candidate is reviewable while these native checks remain
pending; it is not a claim of final visual acceptance.
