# Cortado armour development handoff

Latest installed scope: [bodywork, damage and manual delivery](cortado-bodywork-delivery-20261027.md).
All three equipped colours retain this approved v4 design; their stock partners
remain bare. Native part bindings, all six access cases, three electrical passes
and the fabrication/repair/reload chain now have Run47 evidence. The later
[glass-readability delivery](cortado-glass-readability-20261027.md) completed
Mac/Deck checksum sync. On 28 October the user confirmed physical Deck testing
and accepted driving feel: "they feel good to drive so far." Deck driving is
checked off; multiplayer testing is explicitly deferred for another time.
The design/source record below is preserved; later native promotion supersedes
its original staging-only scope and historical sleeping-Deck deferral.

Current Blender checkpoint: v4, 27 October 2026, tracked in
[COD-174](https://piurel.atlassian.net/browse/COD-174). The user likes the tall
plough and requested exactly five slightly smaller roof lamps on two supports.
The light array and continued armour fit work are implemented in the separate
v4 study. The plough's geometry is unchanged.

The user subsequently selected **grey equipped armour/plough/working lamps
first**, with damage/glass/manual deferred. Native export and host checks now
pass in the [grey delivery record](cortado-pewter-armour-delivery-20261027.md).
That record supersedes the Blender-only deployment scope below; game and Deck
acceptance remain explicitly recorded there. Other five trims stay unchanged.

## Current design and source

The five lamp rims are approximately 207 mm across, 15 percent smaller than
v3. Their centres are at X −0.86, −0.43, 0, 0.43 and 0.86 m. Two supports at
X ±0.9 m carry a 2.06 m rail. The retained pads follow the actual roof crown.
Lamp saddles stay seated when the complete lamp/yoke assemblies shrink.

![Current armoured Cortado](evidence/cortado-roof-lights-v4-20261027/front-review-v4.png)

[Lamp detail](evidence/cortado-roof-lights-v4-20261027/roof-lights-detail-v4.png)
and [cab opening clearance](evidence/cortado-roof-lights-v4-20261027/cab-clearance-v4.png)
are ordinary Blender views, not game screenshots. The front image is attached
to COD-174 as `front-review-v4.png`.

Editable file:
`.local/cortado-armour-study-20261027/v4/Cortado_Pewter_FIVE_ROOF_LIGHTS_v4.blend`.
Derivation source:
`.local/cortado-armour-study-20261026/v3/Cortado_Pewter_ROOF_LIGHTS_v3.blend`.
The v3 source hash is unchanged. See the
[source manifest](evidence/cortado-roof-lights-v4-20261027/source-manifest.json).
V1–v3, the accepted six-variant sources and the fitted ladder-top source remain
preserved. Live Blender is left on v4 with the doors restored closed.

## Continued fit work

The new forward cab armour panels clipped the retained original bumper at
65–70 degrees of opening. Both small panel lower edges now stop at Z 0.49 m;
six lower fasteners move upward to remain seated. The upper edges, adjacent
panels and accepted plough stay fixed. These eight intended changes leave
1,492 other pre-array objects geometrically unchanged.

The revised roof array and changed solids pass topology checks. For each of
Driver, Passenger and Rear, 76 poses cover 0–70 degrees and additional
near-closed positions. The check compares all visible moving geometry with
new fixed armour, and new moving armour with all visible fixed geometry. No
triangle intersections remain in those comparisons. It restores every pose.
Recreating the former low driver panel in memory produces 26 overlapping
triangle pairs, proving the check rejects the observed fault; the panel is
then restored. Eight roof-pad samples pass against the actual roof triangles.

A fresh-source background replay passes the same design and fit checks. Both
scripts compile. Full repository validation passes upstream hashes, 50 Lua
files, 15 translation tables, 20 Lua and 21 Python host specs.

Evidence: [design checks](evidence/cortado-roof-lights-v4-20261027/geometry-checks.json),
[fit checks](evidence/cortado-roof-lights-v4-20261027/fit-checks.json) and
[assembly ownership and evaluated costs](evidence/cortado-roof-lights-v4-20261027/assembly-manifest.json).
The roof array has 6,728 evaluated triangles; that count is Blender authoring
geometry, not imported native cost or measured performance.

Rebuild/check in memory without saving over the current study:

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background \
  .local/cortado-armour-study-20261026/v3/Cortado_Pewter_ROOF_LIGHTS_v3.blend \
  --threads 2 --python-exit-code 1 \
  --python tools/cortado/refine-roof-spotlights-v4.py \
  --python tools/cortado/check-armour-fit-v4.py
```

## Remaining scope

The original v4 authoring checkpoint was Blender-only. The subsequent grey
delivery now has native exports, light switch/beam/bulb/power checks, driver
actions, a short move/brake and cold-load evidence in the linked delivery record.
The standard Mac preview is synced and disabled; Deck copy is pending while
unreachable. All three stock trims retain their original payloads. The other
equipped colours have independently checked native exports; see the
[colour checkpoint](cortado-armour-family-20261027.md) for preservation,
Critical Brew's hidden-reflector LOD and pending game acceptance. No protective
armour or plough-specific collision mechanics are claimed.

Further work includes mechanical/service part integration and native acceptance
of the other equipped colours. Damage and broken/removable glass remain
[COD-116](https://piurel.atlassian.net/browse/COD-116); the complete manual,
recipe/item/part chain remains [COD-175](https://piurel.atlassian.net/browse/COD-175).
The [unreleased bodywork prototype](cortado-bodywork-prototype-20261027.md) now
contains concrete damage/manual candidates and offline evidence. Its Mac launch
was blocked by the locked screen; do not treat it as installed or game-tested.
Preserve all six script identities, room ownership and inventory through later
native work. Blender sweeps do not certify native actor access or physics.
