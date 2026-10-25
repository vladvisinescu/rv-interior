# Cortado color editions and satin finish candidate — 2026-10-25

The user requested work on the two remaining approved colors while reviewing
Nightcap, then emphasized improving shaders rather than adding more model
detail. This iteration keeps the approved chassis, cab windows, corner repair,
roof hardware and armor. Only original flat paint/decal meshes are added.
No live Blender scene or running game was controlled.

## HD review files

Background Blender 5.1.2 derived separate Sunbrew and Critical Brew .blend files
from the pinned v003 Nightcap master. Its hash remains
`f5e08c50a2ac8ae2290b8bd2fe81714a5eb38ddc870fc79901d221863a5e7672`.
Each edition has front/rear Cycles renders at 1600×1200, 64 samples with denoising.
These show Blender materials; they do not demonstrate the native game shader.

Sunbrew uses faded orange, warm cream and paired side sweeps. Critical Brew
uses petrol teal, cream, restrained coral/ochre stripes, a small rear
constellation/orbit and five modest club badges per side. Front/cab/armor carry
no hobby icons, and most body paint remains plain. No sourced/copy-pasted art
or third-party vehicle meshes/textures are used.

The game meshes have respectively 39,996 and 43,068 split vertices, with 71,895
and 73,431 body triangles. Both remain below the native 16-bit ceiling. Road
wheel FBXs are shared, with stable reserved material/UV slots and independent
model/texture bindings. No extra physics contacts are introduced.

## Shader candidate

The new editions use independent `CortadoSatinBody` and `CortadoSatinWheel`
shaders. They replace quantized diffuse bands with continuous native lighting.
The body mask stores perceptual roughness in alpha and distinct paint, metal,
rubber, solar and cloth zones in RGB. Existing glass/mirror/lamp zones remain
separate. Three sphere-map samples broaden environment reflections; their
weights differ by material and native light/tint gate the result. Rubber and
cloth remain matte. A broad low-intensity lobe separates metal wheel fittings.
Native bulb/battery state controls lamp emission after material lighting.
This is a lightweight satin approximation, not full PBR or scene anti-aliasing.

Nightcap's accepted FBX meshes, vehicle script, atlases and shaders remain
byte-identical to d80ed58. The candidate is deliberately confined to the new
editions until an in-game comparison can be performed without interrupting the
user's review. It has not been backported to Nightcap.

## Registry and preservation

Exact vehicle IDs are `Base.Cortado65Sunbrew` and
`Base.Cortado65CriticalBrew`. Both derive independent native mechanics from
StepVan and keep Nightcap's dimensions, four contacts, access areas, two
visible seats and opaque rear versus transparent cab glazing. The same original
L026 compact furnished Scamp pool is used, with independent durable ownership.
All three exact Cortado IDs receive the approved lossless bookcase-to-fridge
finish. Existing Nightcap room assignments/version markers are preserved, and
unrelated shared campers remain untouched. No room map is modified. The small
family module uses PZ's shared-global loading convention, with no reliance on
a returned value from native `require`.

Natural spawning, body door/damage animation and functional roof/winch/armor
simulation remain outside this development iteration. Debug-spawn by displayed
name or exact vehicle ID after restarting the game to load the new payload.

## Checks and limits

The two candidate shaders compiled, linked and executed in an isolated macOS
OpenGL offscreen context. The static vertex attribute/version syntax was
translated in an ignored staging copy for the GLSL 120 compatibility path.
Actual framebuffer reads verified zero illumination stays dark, daylight stays
bounded, metal reflects more than rubber, cab alpha remains 0.58, and an enabled
native headlamp zone emits while its disabled state does not. This verifies
shader execution; it does not verify PZ's runtime uniform/texture uploads.

Host checks cover actual installed texels, roughness/optical masks, shared wheel
material slots, color direction, all file hashes, independent vehicle IDs,
vertex limits, exact family registration, item identity preservation and
returnless module loading. Full validation passes with 50 payload Lua sources,
15 translation tables, 20 Lua and 13 Python host specs. Initial test runs exposed
host fixtures without the shared module search path; those fixtures now load
the actual module, without changing the game's loader contract.

New editions have not been spawned or visually accepted in-game. Native shader
lighting across time/weather, driver visibility, both variant room transitions,
save/reload, multiplayer replication and physical Deck controller/performance
checks remain pending. No runtime or performance result is inferred from the
Blender renders or offscreen OpenGL checks.

`./scripts/sync-previews.sh --all` completed with common/ and 42/ checksums
matching both the isolated Mac preview and the established Steam Deck Proton
destination. Mac default remains disabled; Deck default was already enabled.
No enabled-mod list, gameplay save or running game was changed. The new models
and shader definitions are available after a normal game restart; this sync
does not itself establish native shader acceptance.
