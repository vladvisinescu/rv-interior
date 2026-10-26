# Cortado armour and snowplough Blender study

Blender review v1, 26 October 2026. The user authorized starting the armour in
Blender using KI5 as the reference, and seeing the snowplough before anything
enters the game. [COD-174](https://piurel.atlassian.net/browse/COD-174) tracks
this design. Visual approval is pending.

The study uses Pewter as the shared geometry review vehicle. The accepted
Pewter source is preserved with an unchanged SHA-256; no Cortado game payload,
stock variant, saved world or enabled-mod list changed. No native assets were
exported or deployed. Other colours remain at their accepted checkpoints until
the shared design is reviewed.

## Design

The original snowplough has a shallow V in plan and a curved face in section,
with end plates, rolled upper rails, a bolted replaceable wear edge, five formed
rear ribs, pinned mounts and triangulated chassis supports. Its widest point
is 2.628 m. The assembly extends to about 3.457 m forward of the source origin;
its source-ground bounds are approximately 0.255–0.7905 m. The top stays below
the headlight lenses by about 9.5 mm in this closed authoring pose.

The lower body gains separate dark armour plates, folded top returns, standoffs
and larger fasteners, keeping the existing wheel apertures, door divisions and
Pewter graphics. Cab and rear assemblies retain their moving parents. The
retained winch sits behind the removable blade; recovery/service access needs
the later mechanical fit review.

The two living-side guards now use three substantial horizontal bars and three
vertical ribs per side, with a plated lower half. The rear guard, radiator,
service vent, HVAC grille and roof vent are coarsened too. Original fine grid
geometry is hidden in the study rather than deleted: 230 side/rear/radiator
members are excluded from its visible design. Windscreen/headlamp guard frames
are thickened without changing their paths.

KI5's ['85 Chevrolet Step-Van](https://steamcommunity.com/sharedfiles/filedetails/?id=3614034284)
is the construction and part-ownership reference: substantial bumpers, window
protection and independently identifiable equipment. Its installed bumper
template was inspected read-only. The Cortado study uses original geometry and
does not incorporate KI5 meshes, code or artwork.

## Review images

These are ordinary Blender material-colour views, not in-game screenshots.

![Cortado armour front review](evidence/cortado-armour-study-20261026/front-three-quarter.png)

![Curved snowplough detail](evidence/cortado-armour-study-20261026/plough-detail.png)

[Rear and side armour view](evidence/cortado-armour-study-20261026/rear-three-quarter.png).
The final front view and plough detail are attached to COD-174 as
`armour-v1-review.png` and `plough-detail.png`; its earlier
`front-three-quarter.png` attachment is a progress view.

## Editable source and checks

The separate working file is
`.local/cortado-armour-study-20261026/v1/Cortado_Pewter_ARMOUR_STUDY_v1.blend`.
Live Blender is left on this study's front three-quarter view. The accepted
source remains
`.local/cortado-pewter-study-20261026/Pewter-v2/Cortado_Pewter_REVIEW_20261026.blend`.
Both hashes are recorded in the [source manifest](evidence/cortado-armour-study-20261026/source-manifest.json).

Focused checks pass on the live study and on a fresh-source background rebuild:

* 1,255 protected original objects retain their geometry, transforms and parents.
  A deliberately moved source vertex is rejected and restored.
* The 241 new authoring objects have valid required parents. Checked mesh solids
  have no nonmanifold edges, degenerate faces or loose vertices.
* Actual triangle checks find no blade-face intersections with its six pin,
  lug and upright mounting objects. The full plough remains below both lamps.
* Added evaluated geometry is 18,664 vertices and 36,424 triangles. These are
  authoring counts before removal of hidden baselines and native optimisation,
  not a runtime budget or performance result.

See [live geometry checks](evidence/cortado-armour-study-20261026/geometry-checks.json)
and [fresh-source replay checks](evidence/cortado-armour-study-20261026/replay-checks.json).
The authoring and verification scripts compile. Full repository validation
passed: upstream hashes, 50 Lua files, 15 translation tables, 20 Lua and 21
Python host specs. The sandboxed background process initially failed during
Metal startup; a normal approved background invocation completed the rebuild
and checks without changing the live scene.

Rebuild and verify without saving or exporting assets:

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background \
  .local/cortado-pewter-study-20261026/Pewter-v2/Cortado_Pewter_REVIEW_20261026.blend \
  --threads 2 --python tools/cortado/build-armour-study.py \
  --python tools/cortado/verify-armour-study.py
```

## Remaining gates

This is a visual proposal. Full door sweeps, steering/suspension envelopes,
attachment engineering, winch/recovery service, native collision hulls, loaded
ground clearance and moving-camera shimmer on Deck still need their own checks.
Blender topology and lamp-height checks do not certify those behaviours.
Native fitting follows the user's design review; functional armour protection,
damage states and the workshop manual remain separate work.
