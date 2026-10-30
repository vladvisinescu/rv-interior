# Cortado preview ladder roof attachment

The user reported the floating ladder top in the armour preview. Both upper
rails stopped above the curved roof: their terminal gaps were approximately
448 mm and 369 mm. The separate repair adds continuous returns into two fitted
roof feet, retaining the existing ladder and all original preview geometry.

![Repaired upper ladder attachment](evidence/cortado-ladder-top-fix-20261026/ladder-roof-feet.png)

The saved pre-fix copy is
`.local/cortado-ladder-top-fix-20261026/v1/Cortado_BEFORE_LADDER_TOP_FIX.blend`;
the repaired source is
`.local/cortado-ladder-top-fix-20261026/v1/Cortado_ARMOUR_LADDER_TOP_FIXED.blend`.
The newer [tall-plough study](cortado-tall-plough-study-20261026.md) already
inherits these four added objects. Keep its newer edits when continuing work.

The [independent check](evidence/cortado-ladder-top-fix-20261026/checks.json)
compares every original object's geometry, transform and parent against the
pre-fix copy: all 2,927 are preserved. Eighteen samples fit the actual roof
within 0.201 mm, and both posts bear into their feet. A deliberately lifted
foot is rejected. The new feet are closed manifold solids. The repair and
verification scripts are `tools/cortado/fix-ladder-top-preview.py` and
`tools/cortado/verify-ladder-top-preview.py`; the latter renders a background
working view without saving temporary camera settings.

This is a Blender preview correction. No native export, game payload or
deployment changed; native ladder fit remains a later acceptance step.

## Archive verification — 31 October 2026

Before committing this previously untracked authoring record, the saved before/
after Blender files matched both SHA-256 pins in `checks.json`. A fresh background
Blender run repeated the checker's geometry and detached-foot control without
rendering or saving either source file: all 2,927 original objects remain
unchanged, all 18 roof samples pass, and the maximum gap is 0.200272 mm.
Both Python scripts parse. Full repository validation is recorded with the
commit in [COD-174](https://piurel.atlassian.net/browse/COD-174).

This archives an earlier preview correction already inherited by the newer
plough study; it does not replace the later installed Cortado checkpoint or
establish a new native result. No runtime payload changed, so no preview sync
is required. The editable `.blend` files remain local, ignored authoring assets;
the scripts, source hashes, independent check report and render are tracked.
