# Compact camper native exterior preview — 2026-10-25

The user approved the four compact Blender variants for an isolated Mac game
prototype after reviewing them. The larger three-axle vehicle remains a separate
Blender review. Both sizes have revised door placement behind the front wheel
arches. See [model source and review files](../tools/motorhome/README.md).

## Native trial

The four compact scripts are `Base.NWBlockCamperIvory`,
`Base.NWBlockCamperForest`, `Base.NWBlockCamperIvoryArmored` and
`Base.NWBlockCamperForestArmored`. They use original exterior meshes and texture
atlases, separate road-wheel meshes and a native StepVan-based mechanical
template. No natural spawn distribution or mapped RV interior is registered.

Testing uses the isolated Mac Tour installation and disposable world
`RVInteriorRepair_CompactCamper_20261025_Run26`. The development-only driver is
[native-smoke.lua](../tools/motorhome/native-smoke.lua); it is not part of the
shipping payload. Its world guard, bounded wait and tagged fixtures keep its
spawning and entry checks confined to this trial. The normal game, production
saves and Deck are outside this test.

## Rendering corrections

An initial body shader used the road-wheel vertex layout and produced incorrect
atlas sampling. Switching to the body UV layout exposed a second native renderer
requirement: the custom body shader must retain an **active `TextureRust`
uniform**. Read-only inspection of the installed game's `Model.DrawVehicle` and
`Shader.isVehicleShader` established that this binding selects the vehicle
shader path, including the body transform and vehicle alpha. A declared but
unused uniform can be optimized away and does not satisfy that check.

The native log confirmed `OpenGL version: 2.1 Metal - 90.5`. Read-only comparison
with the installed StepVan's `damn_vehicle_shader` and inspection of the native
preprocessor established that GLSL 330 vertex layout declarations are translated
into GLSL 120 attributes with explicit bindings. The current original body and
wheel vertex shaders therefore retain layout locations 0/1/2 and explicit
`ModelViewProjection`/`transform` uniforms. Their fragment shaders use GLSL 120
varyings, `texture2D` and `gl_FragColor`. The earlier `fragmentColor` output name
was unsupported by the compatibility conversion, which recognizes `colour`;
the context alone was not the cause of that failure. No KI5 shader code was
copied into the payload.

The original `NW_CamperBody` shader keeps a rust texture sample active, uses
`Texture0` for its own color atlas and `TexturePainColor.a` for vehicle alpha.
The active binding remains necessary for native vehicle classification alongside
the compatible shader contract. Both body paint colors and both armor styles
are now visually confirmed in the native game.

That visual inspection also found inward-facing windshield face winding, now
corrected in the v3 compact export and larger Blender review. The left/right
wheel mesh assignments have been swapped because native `BaseVehicle` negates
the script X coordinate. A clean restart confirmed the wraparound windshield
and outward steel rims in the live game view. The current review files are
`.local/motorhome-review-20261025-v3/Nomad_Block_Camper_Review.blend` and
`.local/motorhome-large-review-20261025-v3/Nomad_Large_Motorhome_Review.blend`.

## Evidence and remaining checks

- **Passed:** all four scripts spawned in the native game. The smoke check found
  four wheels, two seats, one skin, a battery item, a rear door and cargo in each
  vehicle.
- **Passed:** direct native driver-seat `enter`/`exit` calls and the corresponding
  player-vehicle assertions for all four. These bypass normal walking, door
  selection and entry actions, so they do not verify ordinary entry clearance.
- **Passed, limited reload check:**
  `.local/motorhome-native-20261025/third-console.txt` records `RELOAD_FOUND`,
  the four `VEHICLE_PASS` results and four `DRIVER_ENTER_EXIT_PASS` results after
  reopening the disposable world. The persisted fixtures retained the script,
  seat, wheel, battery, door and cargo properties checked by the smoke driver.
  This does not establish general save/reload correctness or visual acceptance.
- **Passed, visual check:** both body paint colors and the base/armored exterior
  styles are rendered in the native game. The corrected windshield and steel
  rims are visible after a clean restart.
- **Pending:** full inspection from every angle, ordinary door entry/exit,
  driving and collision clearance. No multiplayer or Deck result is claimed.

The temporary smoke and diagnostic helpers were removed after testing. The open
trial uses canonical payload files with matching checksums. Original launch
preferences were restored; the disposable world remains available for review.

## Prototype limits

Armor, barricades, solar panels, generator, dish and roof cargo are exterior
visuals. They provide no new armor, electrical production or equipment behavior.
Damage masks and animated door panels are not implemented. The smaller interior
with mattress, weapon cabinet, red emitted lamp light and shag carpet remains a
design task; no new walkable room or teleport mapping is supplied by these
vehicles. Existing mapped interiors and persisted ownership are unchanged.

The generated Blender files, local test preferences and runtime logs remain in
ignored `.local/`. Host validation and direct-seat smoke checks are narrower than
a completed in-game vehicle acceptance test.

## Subsequent code and graphics work

The user then reported that the engine runs but the camper does not move. This
remains an open native issue; the earlier direct-seat checks did not test driving.
Source inspection did not establish a chassis-grounding, hidden-passenger or
stock part-operation defect. The next test will distinguish input, pause,
entry-animation blocking, transmission and physical movement using the manual
[read-only driving probe](../tools/motorhome/native-driving-check.lua).

At the user's request, work continues only in code and graphics while another
session uses the game. The current live Mac view remains on the previously
reviewed `322ea2d` assets; this follow-up has not been synchronized into either
Mac profile or the Deck.

The new material pass replaces constant per-face texel sampling with inset,
spatial UVs, enabling original paint fade, brushed metal, rubber/fabric grain
and a soft smoked-glass reflection. All six assets were regenerated in background
Blender. Export assertions verify zero constant-UV faces and at least 2.5 pixels
of material-tile inset. Exactly 78 zero-area bevel faces per base body and 80 per
armored body were omitted; wheels and all nonzero-area surfaces are retained.
The shaders add subtle face contrast and soften the existing light bands without
emitting light or bypassing native alpha. These appearance changes are host/export
checked and require a later native visual check.
