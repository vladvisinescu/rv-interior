# Motorhome exterior prototypes, 2026-10-25

The user requested both paint variants on the isolated Mac, then included armored
versions too, and instructed: “let me give you feedback in blender before putting
in game”. After reviewing the four compact variants, the user approved continuing
with “looks good go on”, then requested the larger vehicle's variants and the
side quest too. The compact exterior is now an isolated Mac prototype. The bodies, wraparound windshields and steel rims now render in the native
Mac trial; this remains an exterior prototype, not a completed game-ready vehicle.

This side project started with the 1965 Clark Cortez, then moved toward an original,
much blockier Hymer Mobil 520-inspired body with a continuous wraparound cab
windshield. It remains distinct from the larger Brave/Travco/GMC concept with
tandem rear wheels. This compact model has two axles and four road wheels.

## Current Blender reviews

`build-preview.py` hand-builds original geometry and procedural materials in
background Blender. It does not import another author's vehicle mesh or texture.
The separate review file is generated at:

`.local/motorhome-review-20261025-v3/Nomad_Block_Camper_Review.blend`

The separate larger, three-axle review is generated at:

`.local/motorhome-large-review-20261025-v3/Nomad_Large_Motorhome_Review.blend`

Both reviews contain four paint/equipment combinations. Following the user's
wheel/door-overlap feedback, the entry doors were moved behind the front wheel
arches on both sizes. The larger version remains a Blender review; its native
game export has not been implemented. The v3 reviews also correct inward-facing
windshield face winding; the compact native export includes that correction.

Its scenes are:

- `00 Four Variant Comparison`
- `01 Ivory Base`
- `02 Forest Base`
- `03 Ivory Armored`
- `04 Forest Armored`

Each individual scene has front, rear and top cameras. Both base versions retain
ordinary living-area windows, a mostly empty roof, a small AC unit and a vent.
The equipped versions add opaque metal window barricades, lower armor, a front
guard, solar panels, small conventional dish, compact generator, spare wheel,
secured cases and camping gear. Earlier suggestions to remove rear windows were
superseded by the user's request for barricaded windows.

The generated file was opened in the connected Blender only after confirming
that the previously open ZomBoy file had no unsaved changes; that unrelated file
was not modified or saved. The review model and its generated renders stay in
ignored `.local/`; the builder provides reproducible development source.

## Rebuild

From the repository root:

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup \
  --python tools/motorhome/build-preview.py -- .local/motorhome-review-20261025-v3
```

Use a separate output directory and append `--large` to build the larger review.

This replaces the generated review file and renders. Do not run it over user
edits without preserving them first. The initial model build and both renders
completed successfully with Blender 5.1.2. Builder syntax and the full repository
validator passed; immutable upstream hashes were verified.

## Isolated Mac prototype status

See the [dated native preview notes](../../docs/compact-camper-native-preview-2026-10-25.md)
for the renderer binding correction, test evidence and remaining runtime checks.

`export-native.py` exports the compact bodies, separate road wheels and original
material texture atlases. The four compact vehicle scripts are available for
the isolated Mac exterior test. All four have passed native spawning and direct
driver-seat entry/exit checks in a disposable test world. Both paint colors and
both armor styles are now visible in the native game. The Mac context is OpenGL
2.1 Metal, and the game's preprocessing translates GLSL 330 vertex layouts into
GLSL 120 attributes with explicit bindings. The original body and wheel shaders
retain vertex layout locations 0/1/2 and explicit `ModelViewProjection`/`transform`
uniforms, paired with GLSL 120 fragment varyings and `gl_FragColor`. An active
`TextureRust` binding selects the native vehicle shader path. Installed StepVan
shader behavior was a read-only compatibility reference; no KI5 code was copied.
The corrected windshield winding and swapped left/right wheel mesh assignments
(native `BaseVehicle` negates script X) were confirmed in the live view after a
clean restart. A recorded reload found all four
persisted fixtures and repeated the script/property and direct-seat checks.
Those limited checks do not establish complete visual acceptance, driving,
collision or general save/reload correctness. The exterior
armor, solar panels, generator and other roof equipment are visual details; they
do not add armor or power bonuses. Native damage visuals and animated door panels
are not implemented.

The smaller mattress/weapon-cabinet/red-lamp/shag interior remains a design task;
no mapped interior has been registered for these new vehicles. These prototypes
do not change existing mapped interiors, room ownership, cargo or battery state.
The current native trial is Mac-only, using the isolated testing installation;
the normal game, production saves and Deck are outside this trial.

## Code and graphics follow-up

After the native review, the user reported that the engine runs but the vehicle
does not move, and asked this chat to keep working on code and graphics while
another session uses the game. The driving cause remains unresolved. No further
live-game or preview-profile changes are made during this follow-up.

The revised exporter uses spatial face UVs and deterministic original paint,
metal, rubber, fabric and smoked-glass detail from `camper_materials.py`. Its
manifest records actual assigned UV coverage and tile borders. Bounded zero-area
bevel remnants are omitted; every retained face has nonconstant UVs. The fragment
shaders add modest face contrast and smoother light bands while retaining native
night lighting, tint and alpha. These revised materials await native review.

For the next authorized game test, `native-driving-check.lua` exposes the manual,
read-only `NWCompactDriveProbe.snapshot()` and `.start(10)` diagnostic. The monitor
is world/vehicle guarded, samples at most four times per second, and stops within
20 seconds, even while paused through the native render event. It reports throttle,
transmission, engine, driver and movement-blocking state without changing them.
The separate test-only `NWCompactReadyToDrive(index)` preparation helper repairs
the selected fixture, supplies its key, resumes play, hides the console and uses
the normal walking/door entry action. Preparation is not a successful drive test.
