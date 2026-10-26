# Cortado exterior shader repair — 2026-10-26

> Follow-up: [native normal import repair](cortado-native-normals-20261026.md)
> identifies the systemic flat shading cause and records the resumed Mac checks.

User feedback: exteriors looked glassy and apparently lit from every angle.
This pass changes material/light response on all three editions. Approved FBX
geometry, color/light/mask PNGs, vehicle scripts, physics, cab opacity, opaque
rear panes, durable ownership and furnishings stay unchanged. The pinned HD
master and live Blender scene are untouched.

## Verified causes and limits

Read-only evidence comes from the installed isolated Build 42.21.0 game under
`/Users/visinescu/Applications/PZ Testing/Game/PZ Testing.app/Contents/Java/`:

- `ModelManager.modifyShaderName` substitutes `_noreflect` only for the exact
  vanilla `vehicle`, `vehicle_multiuv` and `vehicle_norandom_multiuv` names when
  reflections are unavailable. Custom Cortado shader names bypass this route.
- `Model.DrawVehicle` binds skybox textures on units 8/9 only when reflections
  are enabled and `Core.getUseOpenGL21()` is false. `Shader.onProgramCompiled`
  assigns sampler indices but supplies no fallback textures; `ShaderProgram`
  compilation/start does not bind a fallback either. The native Mac console
  reports OpenGL 2.1 Metal. Sampling these units from Cortado is consequently
  unsupported and can read unbound/stale texture state. The prior offscreen
  harness explicitly supplied textures and could not expose that engine gap.
- `ModelSlotRenderData.init` gets vehicle ambient from interpolated square
  lighting; `Model.DrawVehicle` uploads that brightness without the character
  path's 0.45 reduction. It is already scene illumination, not a weak PBR
  ambient term. The additional lights come from `VehicleModelInstance.getLights`.
  Bright diffuse ambient plus the old very shallow face multiplier explains
  weak daytime form. This renderer supplies no directional sun uniform here.
- Native `vehicle_static.vert` transforms normals with `transform`, and
  `Shader.setLight` converts light directions to the vehicle convention.
  Cortado follows that same contract. No unsupported axis/sign correction is
  justified by this inspection.
- Native `vehicle_static.vert` computes its sphere-map eye input from projected
  position. That optical approximation is not a matching world/view-space
  direction for the satin candidate's paint Fresnel dot product.
- The original Nightcap shader applied optical environment color after scene
  lighting, bypassing illumination and tint. The satin candidate gated it but
  still depended on the unavailable samplers and gave paint a view-dependent
  environment contribution. Neither path was appropriate for this finish.

These establish concrete code defects and rendering constraints. They do not
prove that every perceived highlight in a screenshot had the same cause.

## Focused changes

Both `CortadoBody` and `CortadoSatinBody` now use deterministic native scene and
local light inputs, with no skybox sampler or projected-eye dependency. Paint,
rubber and cloth are diffuse; authored metal roughness reduces a small broad
local-light sheen. Glass and mirrors retain distinct authored tint/opacity and
slightly stronger local-light highlights. No full-scene reflection is claimed.
Legacy Nightcap's unclassified solid mask texels conservatively stay diffuse;
its original atlases are preserved rather than silently re-encoded.

A bounded Y-up ambient hemisphere exposes roofs more than sides and undersides
(0.94 / 0.64 / 0.46). It multiplies only supplied ambient; directional local
lights are added independently. This is authored ambient exposure, not a moving
sun, physically accurate PBR, occlusion, or new shadow simulation. Both wheel
shaders use the same separation and a smaller metal-only local sheen. Continuous
Lambert response replaces Nightcap's remaining diffuse quantization.

Native bulb/battery enables still determine head/tail/brake emission, applied
last. Non-lamp surfaces receive no emission floor. `TextureRust` stays active
because PZ uses it to classify vehicle shaders and supply body transform/alpha.
All shader names and exact vehicle IDs remain stable. No runtime Lua change,
new uniform uploader, external dependency or recurring callback ships.

## Checks

Run `python3 tools/cortado/check-shaders.py` on macOS. It compiles/links and draws
all four actual installed shaders with B42's OpenGL 2.1 attribute/version
translation in ignored staging files. The framebuffer checks exercise:

- Roof/side/underside ambient contrast and zero-light darkness.
- Opposed local-light directions and a transformed normal.
- Inactive skybox samplers and active `TextureRust` vehicle classification.
- Paint environment invariance, matte rubber/cloth, roughness-dependent subdued
  metal sheen, and dark glass/mirrors.
- Original cab alpha and disabled/enabled native headlamp zones.

Successful host/OpenGL checks do not establish native uniform uploads, visual
acceptance or Deck performance. Native evidence and deployment results follow
below after the disposable comparison.

## Native observations and pause boundary

The baseline was inspected in the isolated Tour session, disposable clone
`RVInteriorRepair_CortadoShaders_20261026_Run32`, derived from Run31. The original
Nightcap successfully returned from its furnished room through the existing
exit path. Baseline noon and midnight scenes were observed, including the
native orange streetlamp contribution; those are observations of the previous
committed shaders and previous roof geometry. An early screenshot labeled
`baseline-midnight.png` actually preceded the successful time change and must
not be used as night evidence; `baseline-midnight-actual.png` is the verified
night scene. Raw captures and console evidence are ignored under
`.local/cortado-shading-v3/`.

The baseline process was normally saved and quit. The revised shaders and an
exact-world development helper were copied into the stopped Tour preview,
then a fresh isolated process was launched. Before completing scene review,
the newer user instruction to keep the game untouched arrived through the
coordinating Cortado chat. Native UI actions and Tour payload updates stopped
immediately. No native acceptance is claimed for these revised shaders, and
Sunbrew/Critical Brew were not spawned in this shader run.

The Tour process is left running without further interaction. Temporary
`options.ini`/`latestSave.ini` backups are under
`.local/cortado-shading-v3/preferences/`; the exact-world helper remains only in
the isolated Tour mod as `CortadoShaderProbe.lua`. Its callbacks are world-gated
and bounded. Remove that helper and restore the backed-up preferences after a
future authorized clean shutdown, checking for subsequent user preference
changes first. Do not clean up through a running session against the user's
instruction. Nothing from this probe ships in `common/` or `42/`.

Concurrent commit `afd9a4d` restores the roof crown in all three body meshes.
This shader iteration preserves those corrected meshes and manifest geometry.
The running Tour contains the earlier geometry snapshot, so its later review
must load the final roof and shaders together after an authorized restart.
Physical Deck appearance/performance and MP visual replication remain pending.

## Repository validation and deployment

Full `./scripts/validate.sh` passes with upstream hashes intact, 50 payload Lua
files, 15 translation tables, 20 Lua and 14 Python specifications. All four
revised shaders pass the separate offscreen macOS OpenGL runner. Asset manifests
verify the new shader hashes alongside `afd9a4d`'s corrected roof geometry.
Installers now mark future rebuilt assets as requiring native review rather than
carrying forward a host-check claim automatically.

The required standard preview sync was attempted but automatic approval review
rejected it because writing Mac/Deck payloads conflicts with the newer explicit
instruction to keep the game untouched. No sync command executed and no workaround
was attempted. At that point, standard Mac/Deck previews retained the roof-only
`afd9a4d` snapshot with previous committed shaders. No enabled mod list was
changed and the Deck game was not launched.

The user subsequently explicitly authorized **“Sync Deck files only”** in the
coordinating roof chat. `./scripts/sync-previews.sh --deck` then completed:
the full host suite passed again, and common/ and 42/ checksums matched the
established Deck Proton destination. The Deck now contains shader revision
`0582878` together with `afd9a4d`'s restored roofs for all three editions.
Its default mod list was already enabled and remains unchanged. Standard Mac
and running Tour payloads were not updated. No game session, launch, restart
or preference was changed. The sync log is ignored under
`.local/cortado-shading-v4/deck-shader-sync.txt`. File parity does not establish
native visual acceptance, which remains pending.
