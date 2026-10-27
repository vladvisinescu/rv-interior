# Cortado other-colour armour checkpoint — 27 October 2026

This is the historical colour-export checkpoint. The later
[native bodywork delivery](cortado-bodywork-delivery-20261027.md) records game
appearance, native light/access checks and Mac-only promotion for all six IDs.
The Deck is now explicitly deferred by the user; do not retry its earlier timeout.

The user selected all remaining work: other equipped colours, damage/glass, and
a complete usable manual. This checkpoint covers colour exports only. KI5's
installed Step-Van remains a read-only reference; its assets and DAMN dependency
are not copied.

Sunbrew and Critical Brew use the approved v4 plough, coarse guards, folded
plates and five 207.4 mm lamps on two supports. Each editable source starts from
its own pinned colour source, appending the approved grey assembly. Original
object geometry, transforms and parents are checked before saving. Source paths
and hashes are in `tools/cortado/armour-family-sources.json`.

Independent exported-owner checks preserve positions, normals and UV0 exactly
for all retained original owners (711 Sunbrew; 1,473 Critical Brew). They check
382 replaced owners, new assembly membership/door ownership, lamp masks and all
texels in shared-wheel tiles 0, 5, 27 and 29. Moved bodywork and wrong lamp banks
fail the same checker. Blender fit checks sample 76 positions per door, eight
roof contacts, and the original colliding-toe negative control.

Critical Brew initially exceeded the 65,000 split-vertex guard. A trial plate
reduction failed independent shape checks and was discarded. The final export
keeps visible geometry exact, omitting only five internal reflector bowls behind
opaque roof lenses. The full bowls remain in Blender. No ceiling was relaxed.

| Equipped body | Split vertices | Triangles |
| --- | ---: | ---: |
| Sunbrew | 62,553 | 89,578 |
| Critical Brew | 64,895 | 89,674 |

Both pass the installed game's bundled native importer, normals/contact UV
checks, three rigid door rigs, clip/pivot/closure checks and incorrect-hinge
negative control. This is offline importer evidence, not new game acceptance.
Only compatible body/driver models are installed; passenger/rear rigs remain
staged and unbound.

The six-variant baseline and grey v4 reference are immutable. Two new references
overlay Sunbrew/Critical Brew only. Grey, three stock payloads, six IDs, scripts
and shared wheels are unchanged by this stage.

[Fit/export/import reports](evidence/cortado-armour-family-20261027/) record exact
results. New native visual/light/driver/save checks remain pending while the
shared isolated Mac session is occupied. Deck delivery remains pending after
the earlier SSH timeout. No Deck launch or enabled-mod change occurred.

Colour work: [COD-174](https://piurel.atlassian.net/browse/COD-174).
Damage/glass: [COD-116](https://piurel.atlassian.net/browse/COD-116).
Complete manual chain: [COD-175](https://piurel.atlassian.net/browse/COD-175).
