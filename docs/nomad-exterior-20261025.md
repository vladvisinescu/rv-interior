# A Nomad Step-Van — exterior development

Requested design: muted olive-grey paint, dark trim, lowercase `nomad` once per
side in tall, narrow lettering, and one low-profile solar panel. Display name:
**A Nomad Step-Van**; vehicle script: **Base.ANomadStepVan**.

This is a variant inside Nomad Wheels. It reuses KI5's installed Chevrolet
Step-Van and Expanded stock templates and requires those optional vehicle assets
to be present. The original Complete Repair vehicle remains unchanged. The new
identity aliases its furnished 3×8 interior pool, retaining separate vehicle
ownership and the existing rear-entry rules. No room migration is performed.

The solar fitting is visual only; it does not generate electricity or alter
battery/generator accounting. No natural-world spawn distribution has been added.
The variant can be selected by script/name in a compatible debug vehicle spawner.

## Assets and reproduction

The livery derives privately from KI5's read-only white shell texture. Original
vehicle geometry, parts, animations, damage masks and their authorship remain
KI5's; they are referenced through existing templates rather than copied. The
white texture's SHA-256 and livery settings are recorded in
`tools/nomad-exterior/livery-manifest.json`. No publication or new license is
implied. Maxwelt and RobRendell's RV Interior attribution is retained separately
in `UPSTREAM.md`.

`tools/nomad-exterior/build-livery.py` uses development-only Pillow/NumPy and the
recorded body-side UV triangles. The two labels follow the actual opposite UV
directions, avoiding mirrored text. Its source image argument must point at a
read-only reference. The output is a native 1024×1024 PNG.

`tools/nomad-exterior/build-solar.py` is a Blender development script producing
one 128-vertex, 96-quad mesh: frame, cells, ten dividers and four mounting feet.
The preview footprint is 1.10×1.70 metres. UVs reference the accompanying tiny
three-band texture atlas. The FBX export bakes the roof position and explicit
unit conversion; the model script uses native formats only. Neither Python nor
Blender is a gameplay dependency. The live unrelated Blender scene was preserved.

`docs/images/nomad-exterior-first-20261025.png` and its opposite-side companion
are **Blender design previews**, not native game screenshots. The opposite-side
study contains reference-model door rendering artifacts and is not acceptance
proof.

## Checks and current limits

The host optional-pack/idempotence/ownership regression is
`tests/nomad_exterior_spec.lua`. The full validator passes, including immutable
upstream verification. Native tests run only in disposable isolated Mac world
`RVInteriorRepair_ANomadExterior_20261025_Run25`, cloned from the earlier
six-crate inspection fixture; the inspection fixture itself is preserved.

Native registration, display name and inheritance pass: 51 parts versus the
original 50, one custom skin and the Complete Repair interior alias. Both words
read correctly in native rendering. The first solar export obscured the scene;
hiding only that fitting restored it, identifying the asset fault. That export
was replaced with explicit unit/position baking. The corrected fitting now renders at roof size on both native vehicles, with
no scene obstruction; see `images/nomad-native-both-sides-20261025.jpg`.
Entry/exit, full restart persistence and preview deployment are still pending.
Do not treat the initial spawn screenshots or host checks as final acceptance.
