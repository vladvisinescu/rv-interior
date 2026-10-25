# Compact motorhome — Blender review checkpoint, 2026-10-25

The user requested both paint variants on the isolated Mac, then included armored
versions too, and finally instructed: “let me give you feedback in blender before
putting in game”. That review is the current stopping point. No export,
registration, deployment, enablement or game launch has been performed.

This side project started with the 1965 Clark Cortez, then moved toward an original,
much blockier Hymer Mobil 520-inspired body with a continuous wraparound cab
windshield. It remains distinct from the larger Brave/Travco/GMC concept with
tandem rear wheels. This compact model has two axles and four road wheels.

## Current review

`build-preview.py` hand-builds original geometry and procedural materials in
background Blender. It does not import another author's vehicle mesh or texture.
The separate review file is generated at:

`.local/motorhome-review-20261025/Nomad_Block_Camper_Review.blend`

Its scenes are:

- `00 Four Variant Comparison`
- `01 Ivory Base`
- `02 Forest Base`
- `03 Ivory Armored`
- `04 Forest Armored` — initial view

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
  --python tools/motorhome/build-preview.py -- .local/motorhome-review-20261025
```

This replaces the generated review file and renders. Do not run it over user
edits without preserving them first. The initial model build and both renders
completed successfully with Blender 5.1.2. Builder syntax and the full repository
validator passed; immutable upstream hashes were verified.

## Scope still pending

This is the first 3D exterior review, not a finished or game-ready vehicle.
Materials are procedural Blender shaders; native UV/texture baking, vehicle
part separation, wheel/door behavior, damage/lights masks, model export, vehicle
scripts, collision, seats, access and native Mac testing remain to be done after
feedback. No native driving or armor behavior is claimed.

The smaller mattress/weapon-cabinet/red-lamp/shag interior remains concept art.
This file does not implement it or change any existing mapped interior, room
ownership, cargo or battery state. The requested future deployment is Mac-only;
no Deck deployment or launch is authorized by this checkpoint.
