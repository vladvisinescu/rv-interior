# Nomad contact shading — 27 October 2026

This follows the [shell/cab prototype](motorhome-refinement-20261027.md) for both
motorhomes and all eight paint/equipment variants. It adds original geometry-baked
contact visibility at joints and recesses while preserving approved shapes,
primary UVs, exact normals, paint, transparent furnished cabs and native rust.
Current installation/runtime acceptance is recorded below; the broad COD-123
detail, animated-door, damage and performance matrix remains separate.

## Data and shading contract

The existing 1024-square role mask stores optical/lamp IDs in RGB. Its alpha was
neutral in used material tiles and was not read by the motorhome shader. This
revision places contact visibility in that alpha channel and samples it with a
new secondary UV chart. RGB remains bit-exact. Color and light PNGs remain
byte-identical, and the native rust texture, UV0 and strength retain their
original purpose. No sampler or texture is added: the eight body atlases remain
96 MiB decoded RGBA8 before mipmaps/driver overhead. The added UV channel and
small seam increase still consume vertex-buffer space; no frame-cost claim is made.

Background CPU Cycles bakes 32-sample visibility within 18 cm of existing opaque
geometry. Broad parts receive unique charts; small fittings remain occluders.
Transparent glazing is excluded from opaque occlusion. Optical/mirror surfaces,
lamp faces and thin solar layers use an explicit `(-1,-1)` unbaked sentinel.
The 1024×512 chart is mirrored into mask alpha's two halves to tolerate native V
flipping. The mask's RGB mirror and all primary material/lamp roles remain intact.

The shader bounds contact response to 0.58–1.00 of ambient illumination. Native
direct lights, optical highlights, headlamp/tail/brake emission, glass alpha,
vehicle fading and rust blending retain their contracts. Glazing/mirrors have an
additional explicit shader exclusion. There is no baked sun, world/terrain
shadow, dynamic occluder simulation or new dependency. Existing solar speckle is
a separate texture-detail issue.

The current exterior uses fused closed visual doors. A future native moving-leaf
revision needs its own cross-part occlusion policy; this closed-pose bake does
not establish correct shading for moving geometry.

## Protected evidence and costs

The immutable `tools/motorhome/contact-reference.json` is captured specifically
from independently checked commit `788c7bc`, never from a candidate. It binds the
entire decoded pre-contact FBX structure, original mask RGB, color/light bytes
and semantic owner maps. Contact authoring appends only one UV layer/declaration
to the binary FBX and changes only mask alpha. It does not run a general FBX
re-export or save a source `.blend`.

Independent checks prove the protected FBX data are exact after removing the new
UV layer/declaration: positions, polygons/winding, normals, UV0, model properties
and connections all retain the pinned baseline. Mask RGB and color/light bytes
match. Actual physical roof/AC geometry locates the bake samples: under-AC
visibility is 0/255, versus 243–255/255 on adjacent exposed roof across the eight
variants. Checks reject a changed normal, missing UV2, changed RGB role mask,
flat all-white contact data and a glass receiver chart in each family.

| Family/equipment, either paint | Previous native vertices | Contact native vertices | Added seams |
| --- | ---: | ---: | ---: |
| Compact base | 40,834 | 41,530 | 696 |
| Compact armored | 54,358 | 55,065 | 707 |
| Larger base | 44,474 | 45,185 | 711 |
| Larger armored | 57,998 | 58,706 | 708 |

The actual bundled B42 importer checks complete normals/UV0/UV2, valid chart and
sentinel coordinates, receiver coverage and the 65,000 vertex guard. Native body
triangle totals remain 21,308/28,220/23,284/30,196; four canonical road wheels are
unchanged, and the larger cosmetic rear pair remains part of the body.

Offscreen OpenGL checks pass compile/link, bounded ambient contact, unbaked
fallback, unchanged direct/transformed lights, optical exclusion, accepted
cab/living alpha and fade, real rust strength, and all six independent lamp
channels with dark contact data. The previous shader fails the new active-UV2
negative control. See `docs/evidence/motorhome-contact-20261027/` for exact staged
manifests, host/import/framebuffer reports and subsequent native evidence.

## Reproduction and checkpoint

Editable sources remain the shell/cab v4 files and hashes in the family handoff.
Accepted pre-contact stages remain
`.local/motorhome-refinement-20261026/{compact,large}-export-v3/`.
Contact stages are `.local/motorhome-contact-20261027/{compact,large}-v1/`.
The first compact pilot exposed a stale Blender UV-layer wrapper after edit mode;
reacquiring it fixed the disposable bake. No master or installed asset changed
during that rejected attempt.

Run `bake-contact-native.py` in background factory Blender with source and fresh
stage arguments, then `check-contact-stage.py STAGE --negative-controls`,
`check-native-import.py REPORT COMPACT/models LARGER/models` and
`check-native-contact.py REPORT COMPACT LARGER`. The installer requires the
hash-bound surface and both native reports. The baker never installs a payload.
`check-shaders.py --shader-dir STAGED_SHADERS --contact` covers the shader contract.

## Native observations and cleanup

Disposable isolated Mac `RVInteriorRepair_MotorhomeContact_20261027_Run44`
spawned all eight candidates and two pre-contact armored reference bodies, each
with the retained 35-part inventory. All ten were inspected at settled noon.
Compact Ivory and larger Ivory also passed settled midnight headlamps off/on:
14 scene records. These images show retained paint identity, roof equipment,
glazing and furnished cab visibility, localized joint/recess shading and working
emissive headlamps. They are ordinary game screenshots from the test location,
not pixel-matched before/after captures. Nearby vehicles and native scenery
overlap some views; neither scenery nor vegetation was removed for the images.
Solar-cell speckle remains. Street lighting explains the warm larger-night view.

![Compact base in native daylight](evidence/motorhome-contact-20261027/compact-base-day.png)
![Larger armored in native daylight](evidence/motorhome-contact-20261027/large-armored-day.png)

The log checker rejects omitted fixtures, missing lamp states and failed trials;
it does not turn state assertions into aesthetic or performance acceptance.
Run44 does not establish all-variant night/damage, moving leaves, driving,
suspension, controller, performance, saved-vehicle migration or independent-client
MP behavior. The broad COD-123 matrix and COD-113–116/122 remain open.

Normal save/quit and game-process closure are confirmed. Fresh exact pretrial
Tour payload backups restored 493 common and three version files; original
options/latestSave hashes match, temporary helper/reference assets are removed
and enabled lists are unchanged. Run44, the raw console and backups remain in
`.local/motorhome-contact-20261027/runtime/`. The committed console only normalizes
trailing whitespace. Production game files and gameplay saves were untouched.
Standard Mac preview common/42 checksum deployment passed separately from that
temporary Tour restoration, with the preview disabled and enabled lists unchanged. The user's current instruction permits Mac-only testing and
deployment; no Deck access or publishing is included.

Installed payload validation passes upstream hashes, 50 parsed Lua files, 15
translation tables, 20 Lua and 22 Python host specs. The required Mac deployment
recheck also passed, then including 23 Python specs with concurrent unrelated work
preserved. The separate native-import,
framebuffer and Run44 records provide their own bounded evidence. Full original
editable masters and the detailed shell/cab masters remain unchanged.
