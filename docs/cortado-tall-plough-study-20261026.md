# Cortado tall snowplough Blender revision

The user requested raising the plough's upper lip almost to the windshield's
lower lip. Blender review v2 raises it by 0.3875 m, from 0.7905 m to 1.1780 m
above the source ground plane. The upper edge sits 30 mm below the windshield
rubber trim in height. Width, forward position and lower wear edge are retained.
The taller blade rises in front of the original lamps and grille; their
geometry has not been moved for this shape review.

The blade face, end caps, central spine and five rear ribs are extended together.
The two upper rails move upward without stretching their cross-sections.
Eleven objects change; 1,489 unrelated objects retain geometry, transforms and
parents. This includes the newer ladder-top correction already present in the
live Blender source. The saved v1 study and accepted vehicle source are preserved.

![Tall plough detail](evidence/cortado-tall-plough-20261026/plough-detail-v2.png)

[Full vehicle view](evidence/cortado-tall-plough-20261026/front-review-v2.png).
These are Blender design views. [COD-174](https://piurel.atlassian.net/browse/COD-174)
remains In Review; visual approval and game fitting are separate.

The editable revision is
`.local/cortado-armour-study-20261026/v2/Cortado_Pewter_TALL_PLOUGH_v2.blend`.
Its source is the saved
`.local/cortado-ladder-top-fix-20261026/v1/Cortado_ARMOUR_LADDER_TOP_FIXED.blend`.
The bounded revision script is `tools/cortado/raise-plough-lip.py`; run it only
on a saved prior armour study. It rejects a second application and saves the
result separately. Live Blender is left on the new revision.

Focused checks confirm the measured 30 mm vertical trim gap, unchanged unrelated
geometry, healthy changed mesh solids, and no triangle intersections between
the blade face and its six mount/pin/upright objects. See
[geometry checks](evidence/cortado-tall-plough-20261026/geometry-checks.json) and
[source manifest](evidence/cortado-tall-plough-20261026/source-manifest.json).
The v1 check requiring the blade to sit below the headlights is intentionally
superseded for this requested taller shape; the v1 checkpoint remains intact.

No native asset export, game payload, saved world or deployment changes are
included. Native visibility, airflow, mechanical fit, driving clearance and
functional armour remain later acceptance work.

The subsequent [roof spotlight v3 study](cortado-roof-lights-study-20261026.md)
addresses the user's observation that the taller blade covers the front lamps.
The v2 file and images remain preserved as the height-change checkpoint.
