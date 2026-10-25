# A Nomad Step-Van — exterior development

Current source: [three numbered spawnable paint variants](nomad-numbered-variants-20261025.md).
Moss + Ochre is 1, Pine + Verdigris is 2 and Swamp Atlas is 3. Deck sync is pending
while it is off. The deployed version is the user's
[armored paint and equipment trial](nomad-armored-paint-20261025.md), which
removes the lettering, adds Moss + Ochre paint and a visual solar/tool roof,
and replaces the rack's covered-cargo visual. The original acceptance record
below describes the previous exterior, not acceptance of the new Deck trial.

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
Native rear entry, furnished-room checks, return, cargo/battery preservation and
full process restart now pass. Room 22 retained its identity after both saves;
all 24 floor/room cells and roof tiles were present, with six fully stocked
flat crates, 16 container compartments and total nominal capacity 695. Vehicle
session IDs changed across restarts, while durable room ownership persisted.
Battery charge after the round trip was 0.6495999693870544 from a 0.65 fixture.
The final restart also verified cargo count, solar fitting and the single skin.
See `nomad-exterior-acceptance-20261025.json` and the reloaded exterior screenshot.

The committed exterior snapshot `4ce55a6` passed 47 Lua / 15 translation /
15 Lua spec / six Python spec validation, then checksum deployment to both the
standard Mac preview and exact Deck Proton destination. No enabled lists or
Deck saves were changed and no Deck game was launched by the agent. The user
subsequently reported that the Deck copy looks great. This is user-reported
visual acceptance, not an automated Deck gameplay or multiplayer test.

The combined repository including the separately approved pruning passes
48 Lua / 15 translation / 16 Lua spec / seven Python spec checks. Its standard
Mac preview is synced; the Deck keeps exterior snapshot `4ce55a6` during the
user's play session. The broader pruning still needs its own native checks.
Native multiplayer and absent-optional-pack behavior remain unverified; the
latter has host regression coverage. Temporary test-only drivers are removed
from the Tour payload, and its original options/latest-save preferences restored.
The Mac game is left open, paused on the Nomad exterior.
