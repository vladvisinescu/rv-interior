# VW T2 — distant moon, full street wallpaper

29 October 2026. Current wallpaper delivery; supersedes the composition in the
[earlier cloudy wallpaper](vw-t2-wallpaper-20261029.md), which remains preserved.
Private offline Blender artwork; no game launch, installation or vehicle code.

## Deliverables

- [Final 1206 × 2622 PNG](../.local/vw-t2-wallpaper-20261029/photo-final-v1/T2_Distant_Moon_iPhone17Pro_1206x2622.png)
- [Packed editable Blender scene](../.local/vw-t2-wallpaper-20261029/photo-final-v1/T2_Distant_Moon_Wallpaper.blend)
- [Preview](evidence/vw-t2-wallpaper-full-street-20261029/preview.png)
- [Render verification](evidence/vw-t2-wallpaper-full-street-20261029/verification.json)
- [Exact wardrobe/copy inventory](evidence/vw-t2-wallpaper-full-street-20261029/wardrobe-manifest.json)

All binary scene inputs and full-resolution output are under the ignored local
`.local/vw-t2-wallpaper-20261029/` directory. Tools, compact manifests and preview
are committed to the private repository. Game/mod sources remain read-only.

## Final user direction

This is a complete night street photograph rather than a lower-half diorama
under a large blurred cloud plate. The van has a **slightly closer perspective
view**, front still pointing southwest and all doors closed. Earlier statements
about zooming out were explicitly corrected by the user to zooming in.

Two houses stand behind fences and hedges, becoming softer in real volumetric
mist. The original lamp illuminates a wider area; another stands on the opposite
side farther down the street. The sky contains a small distant moon and faint
procedural clouds. **No generated cloud image is used in this version.** The
foreground, houses, sky and atmosphere are all rendered in Blender. The earlier
accepted van master and prepared integration source remain untouched.

The final scene has **124 zombies**. The initial 62 receive diverse clothing and
poses, then each is duplicated once with its exact outfit, mesh and pose intact.
Only copy positions and rotations change. This implements the user's clarified
request, rather than assigning new clothes independently to the duplicates.
Linked meshes share geometry/material data to keep the scene lighter; 246 mesh
objects in the copied set share their original data. Occluded/offscreen figures
are part of the modeled crowd; 124 is a scene count, not a visible-head count.

## Clothing and poses

Six outfit families: short-sleeved shirts, hoodies, knit jumpers, long coats,
suits and civilian/military jackets. Colors and trousers vary across the initial
set. Most clothes/skins are bloodstained; ragged alpha tears and actual ripped
texture regions expose the underlying zombie skin. No dismemberment was added.

Read-only game assets supply bodies, shoes, hair, modern `Bob_` clothing meshes,
textures and nine animation sources: `Zombie_Walk`, `Zombie_Walk2`, `Zombie_Walk5`,
`Zombie_Idle`, `Zombie_Idle_Lunge`, `Zombie_DoorClaw`, `Zombie_DoorBang`,
`Zombie_Crawl`, `Zombie_OnKnees_ToIdle`. Six phases per clip are available;
reaching poses are placed near the van, with idle, hunched, kneeling and crawling
figures mixed through the original set. Baked poses remain exact in the copies.

Installed mod clothing used:

- **Vanilla Outfits Expanded**, Workshop 3783094058: three ripped denim variants.
- **Authentic Z**, Workshop 2335368829: blue, red and black short-sleeved shirts.

These selected mod XML definitions have empty model references and use
`m_BaseTextures`, so their clothing is layered onto the body UVs, matching the
game's texture-only outfit approach. Actual game meshes provide the hoodies,
coats, jumpers and jackets. Modern meshes use the matching modern texture folders;
legacy and modern clothing charts should not be mixed. Assimp's converted
bottom-left UV coordinates are retained. Exact texture paths are recorded in the
wardrobe inventory. No extracted game/mod binary is committed or added to the
separate vehicle integration package. No public distribution is authorized.

## Verification

The final renderer asserts 62 initial zombies plus 62 exact dressed copies,
shared data for every copied mesh, two houses, two streetlights, southwest-facing
van, closed frame 51, all textures packed, and no image-based cloud compositor.
The van stays fully inside the frame. Scene builders fingerprint its mesh data
and materials before/after; those remain exact. The accepted high-detail master
and READY source are independently checked against their existing hashes.

Full output: Blender 5.1.2 Cycles CPU, 160 samples with denoising, 1206 × 2622 PNG.
Actual renders were inspected at preview and final resolution. Python syntax,
compiled Java extraction, documentation links and Git whitespace checks pass.
Repository host validation also passes: upstream hashes verified, 52 Lua files
and 16 translation tables parsed, 27 Lua and 28 Python host specs passed. These
are offline checks, without any game/runtime acceptance claim.

## Reproduction

The pipeline deliberately uses fresh output directories:

1. `ExtractWallpaperActors.java` (extends `CheckT2Assets`) reads the isolated
   bundled Assimp and game sources into local posed-mesh JSON. Optional argument
   4 is a comma-separated animation list, default `Zombie_Walk`; optional
   argument 5 appends comma-separated model paths relative to `media/models_X`.
   Inputs for this delivery are `expanded-inputs/pz-actors-modern.json`.
2. Background-load the preserved earlier wallpaper, then run
   `expand-wallpaper-scene.py -- FRESH_OUTPUT ACTOR_JSON` to build the full street.
   The saved layout checkpoint is `expanded-v2/T2_Distant_Moon_Expanded.blend`.
3. Load that checkpoint and run `refine-wallpaper-wardrobe.py -- FRESH_OUTPUT
   MODERN_ACTOR_JSON`. It dresses 62 and copies the dressed set; current staging
   is `expanded-v4/T2_Distant_Moon_Crowd.blend`.
4. Load that dressed source, then run `render-expanded-wallpaper.py --
   FRESH_FINAL_DIRECTORY` for the verified, packed full-resolution scene and PNG.

Read the existing [offline asset tools](../tools/vw-t2/README.md) and
[shared Blender workflow](cortado-development-handoff.md) for this Mac's command
shape and sandbox/Metal constraints. Generated Java classes stay ignored/local.

![Actual Blender full-street preview](evidence/vw-t2-wallpaper-full-street-20261029/preview.png)
