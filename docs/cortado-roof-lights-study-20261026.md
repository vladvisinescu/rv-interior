# Cortado roof spotlight Blender study

This v3 checkpoint is preserved. The [current armour handoff](cortado-armour-handoff.md)
records v4's five smaller lamps, two supports and continued door-clearance work.

Blender review v3 adds the user's requested truck-style roof light array to
the armoured Cortado, retaining the tall plough and the corrected ladder top.
Six round auxiliary lamps sit on a common graphite rail above the cab. Each
has a formed housing, reflector, silver retaining rim, warm lens and a broad
central guard. Four feet bear on the measured roof crown, with individual
yokes and a weatherproof feed to a sealed roof gland.

![Armoured Cortado with roof lights](evidence/cortado-roof-lights-20261026/front-review-v3.png)

[Roof lamp detail](evidence/cortado-roof-lights-20261026/roof-lights-detail-v3.png).
KI5's practical truck accessories remain the construction reference; these
are original Cortado models. The reviewed shared design is shown on Pewter;
other colours and bare stock payloads are unchanged.

Lamp centres are 2.51 m above the source ground plane and aim 8 degrees down.
Six Blender spot lights support later lighting previews; the images above use
material colours. Their forward central rays clear the blade. These Blender
lights are not native PZ vehicle-light bindings: native light control, power,
bulbs, damage and beam behaviour remain game-fitting work.

The saved file is
`.local/cortado-armour-study-20261026/v3/Cortado_Pewter_ROOF_LIGHTS_v3.blend`,
derived from the separately preserved tall-plough v2. Live Blender is left on
v3. `tools/cortado/add-roof-spotlights.py` creates and checks the array.
The lamp solids pass topology checks; all 1,500 prior objects retain geometry,
transforms and parents. Roof-foot contacts use actual roof triangle raycasts.
The [geometry checks](evidence/cortado-roof-lights-20261026/geometry-checks.json)
and [source manifest](evidence/cortado-roof-lights-20261026/source-manifest.json)
record the result. The authoring scripts compile; full repository validation
for this iteration passed upstream hashes, 50 Lua files, 15 translation tables,
20 Lua and 21 Python host specs.

[COD-174](https://piurel.atlassian.net/browse/COD-174) remains In Review with the
new preview attached. No game asset export, deployment, saved-world or mod-list
change is included. The tall plough deliberately covers the original frontal
lamps; this addition is the requested design response, pending native fitting.
