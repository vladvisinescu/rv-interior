# Cortado native normals repair — 2026-10-26

The flat roof and weak volume across the three editions had a shared import
cause. A temporary shader in disposable Mac world
`RVInteriorRepair_CortadoRoof_20261026_Run33` displayed the normalized surface
normal as RGB. Every body surface, including vertical sides and roof equipment,
returned `(0,1,0)`. A separate diagnostic confirmed the material mask was bound
correctly and the supplied scene light was not clipping. These probes remain
under ignored `.local/` and do not ship.

## Cause and repair

The isolated Build 42.21.0 `ImportedStaticMesh.processAiScene` supplies `(0,1,0)`
when `AiMesh.hasNormals()` is false. A bounded standalone import using the
**actual bundled `libjassimp.dylib`**, without starting a game, returned false
for all three Cortado bodies and both shared road-wheel meshes. A vanilla
vehicle imported with varied normals, excluding a generic shader or test
harness failure.

The FBXs contained valid normals in Blender's `ByVertice/IndexToDirect` form,
but this importer discarded that channel. `tools/cortado/fbx_normals.py` now
expands those same vectors into `ByPolygonVertex/Direct` immediately after a
fresh export. Positions, faces, UVs, transforms, and the normal vectors assigned
to each corner are preserved. No axis correction or regenerated normals are
needed. The corrected five FBXs return `hasNormals=true` in the bundled importer,
with varied finite unit normals. Geometry and UV arrays compare identically
before and after this encoding repair.

The prior roof-only ambient exponent and semantic mask experiment was removed
once this cause was established. Existing committed shaders, color/light/mask
atlases and palettes remain unchanged. The independent geometry improvement
keeps three bevel segments on the crown and four on the projecting front brow;
the existing 0.5-degree roof reduction retains the full 2.220 m source crown.
Other object reduction settings and the pinned source masters remain unchanged.

## Evidence and acceptance

Ignored evidence is under `.local/cortado-normal-import/` (before/after native
imports and the temporary Java inspector) and `.local/cortado-roof-v5/` (native
shader diagnostics, screenshots, and runtime logs). The Java inspection tooling
is development-only and ships no class files or external runtime dependency.

The final five source FBXs passed the bundled native importer check. A fresh
background export from the pinned Nightcap master also passed for body and both
wheels; the old indexed-normal body failed the same native assertion. Independent
comparison preserved every original corner-normal value and every geometry/UV
array. Host regression checks require the compatible mapping itself, avoiding
the earlier gap where valid raw FBX vectors passed but the engine discarded them.

The isolated Mac singleplayer review loaded the final five FBXs with the existing
committed body/wheel shaders and original atlases. All three editions showed
rounded roof edges, fitting/cylinder shading, curved bumpers and wheel-rim depth
at verified noon (day strength 0.84075, night strength 0). The temporary native
normal-color view changed from a constant up vector to varied surface directions.
Critical Brew was also freshly spawned in a second physical heading for a
rear/side view. An earlier `setAngles` attempt was reset by physics; its screenshot
is named `criticalbrew-fixed-repeat-noon.png` and is not heading evidence.

Verified midnight scenes (day strength 0, night strength 1) show the existing
orange streetlamp contribution. Sunbrew headlights and tail marker lenses switch
with the native enable state. A temporary opposite-side point-light probe did not
establish a clear isolated light response, so those captures are not directional
light acceptance. Offscreen tests separately verify directed and transformed
light response. Flat orthogonal vertical panels still share the renderer's ambient
response when no local light distinguishes them. This pass adds no directional
sun approximation or artistic ambient retuning.

Full `./scripts/validate.sh` passes: immutable upstream hashes, 50 parsed Lua files,
15 translation tables, 20 Lua and 15 Python specifications. All four existing
shaders also pass the macOS offscreen compile/link/framebuffer checks. The new
roof spec independently verifies the crown, rounded return and circular brow.
Separate Deck rendering/performance and multiplayer visual acceptance remain
pending. Working doors/hinges remain the committed plan in
`docs/cortado-doors-hinges-plan-20261026.md`.

## Deployment and cleanup

The isolated Tour was saved and quit normally after the final Nightcap midnight
check. All five tested mesh hashes matched the canonical source. Its temporary
probe/reference files were removed by restoring exact common/ and 42/ snapshots,
with checksum verification. Original window dimensions and latest-save preference
were restored after confirming those were the only temporary preference changes.
Normal game files, live Blender scene, production saves and mod enable lists
were untouched. The disposable world and diagnostic evidence remain available.

`./scripts/sync-previews.sh --all` passed the full host suite again and verified
both standard Mac payload checksums. The Mac default remains disabled. The Deck
SSH connection timed out during the initial path validation, before any transfer;
its payload therefore remains the previous deployed build. The Deck may be off,
asleep or disconnected; the user has been asked to check it. No Deck game was
launched. Retry the established `--deck` sync after connectivity is restored.
