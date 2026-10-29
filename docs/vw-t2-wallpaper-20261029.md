# Quiet tense — VW T2 iPhone wallpaper

Current full-street revision: [distant moon and 124-zombie crowd](vw-t2-wallpaper-full-street-20261029.md).
The earlier composition below remains preserved.

29 October 2026. Private artwork, separate from the vehicle integration package.
User direction: closed doors; zoomed-out isometric view; front southwest; zombies
on a street at night under one streetlight; scene in the lower half, blurred clouds
above. The user explicitly requested **Blender for the scene, imagegen only for
clouds**, game assets where practical, and a quiet, tense mood.

## Files

Local output root:
`/Users/visinescu/Zomboid/mods/RVInteriorRepair/.local/vw-t2-wallpaper-20261029/`.

- [Final PNG](../.local/vw-t2-wallpaper-20261029/final-v2/T2_Quiet_Tense_iPhone17Pro_1206x2622.png)
- [Editable packed Blender scene](../.local/vw-t2-wallpaper-20261029/final-v2/T2_Quiet_Tense_Wallpaper.blend)
- [Preview](evidence/vw-t2-wallpaper-20261029/preview.png)
- [Verification and file hashes](evidence/vw-t2-wallpaper-20261029/verification.json)

Portrait **1206 × 2622**, matching Apple's
[iPhone 17 Pro display specification](https://support.apple.com/en-ie/125090).
The saved scene has full resolution and 192 CPU Cycles samples, with denoising.
Cloud images and all material textures are packed. The game is not needed to open
or render the saved scene. Source .x files are needed only to rebuild its actors.

## Construction and provenance

All foreground is actual Blender geometry: the prepared T2, 16 scattered zombies,
asphalt, curb/pavement, faded road lines, cracks, streetlamp and its physical light.
The camera is orthographic and isometric. The van is at closed frame 51, facing
southwest in the picture, with headlights off. Warm light and long shadows contrast
with soft blue night fill. No combat, visible gore or frantic action was added.

Read-only inputs from the isolated PZ Build 42 installation:

- `media/models_X/Skinned/{MaleBody,FemaleBody}.x` and the male jacket, trousers,
  shoes and short-hair meshes listed in the local scene manifest.
- `media/anims_X/Zombie/Zombie_Walk.x`, sampled at six phases and baked into
  individual posed meshes. These are real game poses, not generated humans.
- Game zombie skin, jacket and denim textures, plus `textures/puddles_hm.png`
  reused for the road's wet/dry roughness.

The lamp, asphalt geometry, curbs and markings were built in Blender. The bounded inventory found `WorldItems/Lamp.fbx`, but no named 3D streetlight
mesh. A simple column, curved arm and fixture were built for this scene. No game launch, installation, mod sync,
save edit or gameplay integration occurred. Game-derived models/textures remain
local/private and are not added to the vehicle delivery ZIP or Git.

The van comes from the READY source described in the
[coding handoff](vw-t2-coding-handoff-20261028.md). That source and the immutable
accepted high-detail master are unchanged. Original T2 attribution and electrical
asset provenance limits remain as documented there. This artwork does not grant
redistribution rights to any extracted game assets.

## Cloud plate

Only `clouds-imagen.png` was generated, using the built-in imagegen tool. The
Blender compositor scales it, applies a Gaussian blur and lowers exposure, then
places the rendered transparent foreground over it. All compositing happens in
Blender. No AI pass was applied to the van, zombies, street or final render.

Generation prompt:

> Use case: stylized-concept. Generate ONLY a soft cloudy night-sky background plate for compositing into a Blender-rendered portrait iPhone wallpaper. Tall portrait aspect ratio 1206:2622, preferably 1206 x 2622 pixels or proportional high resolution. Dark muted midnight blue and charcoal clouds, very soft out-of-focus diffuse billowing shapes, low contrast, atmospheric and empty. The upper half is blurry cloud forms with generous quiet negative space for a phone clock; the lower half gradually fades into near-black blue fog. No horizon line, no landscape, no street, no vehicles, no people, no zombies, no streetlights, no moon, no stars, no text, no UI, no watermark. The final separate Blender scene will provide all foreground objects and lighting. This output is solely the blurry cloudy backdrop.

## Reproduction

`tools/vw-t2/ExtractWallpaperActors.java` uses the installed bundled Assimp through
the existing development Java/compiler path, reads .x meshes/animation and writes
local posed-mesh JSON. It derives matrix helpers from `CheckT2Assets.java`. The
extractor and scene builder never write inside the game installation.

Load READY in a background Blender process and run
`tools/vw-t2/build-wallpaper-scene.py -- FRESH_SCENE_DIRECTORY INPUT_DIRECTORY`.
Inputs are `pz-actors.json` and `clouds-imagen.png`. Then load that staged scene
and run `tools/vw-t2/render-wallpaper.py -- FRESH_FINAL_DIRECTORY`. It writes a
small composite preview, saves a full-resolution packed scene, and renders the
final PNG. Preserve the accepted source and use fresh output directories.

Blender 5.1 compositor sockets differ from older APIs: Alpha Over must link by
`Background`/`Foreground` names; scale and blur settings live on input sockets.
The final file also retains Assimp’s converted bottom-left UVs for .x actors;
the first pilot mistakenly reversed V again, misaligning game skin/clothes. The
final render corrects actor UVs only. Vehicle UVs and geometry are unchanged.
The initial compositor and actor-UV pilots are not wallpaper deliverables.

![Actual Blender Cycles composite preview](evidence/vw-t2-wallpaper-20261029/preview.png)
