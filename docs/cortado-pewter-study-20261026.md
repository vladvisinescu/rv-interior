# Cortado pewter paint proposal — Blender only, 2026-10-26

The user parked the plum design, retained Sunbrew and Critical Brew, and asked
for a final grey redesign with a new paintjob rather than a palette swap. A
follow-up requests removal of the rectangular frame below the front bumper on
all variants. This proposal is pending design review; it does not replace or
disable any installed vehicle.

## Paint direction

The third study uses neutral grey materials: medium pewter body, lighter roof,
slate lower armor and brow, and grey roof housings. All authored paint colors
have equal RGB channels, with linear values 0.16–0.63; no pure black/white is
introduced into the paint palette. Existing tires, glazing, lights and carried
roof equipment retain their functional materials and colors.

The cream belt is blended into the body and all eight old curved-ribbon pieces
are removed. Fourteen new paint polygons form straight shoulder flashes, short
cab flashes, slate keylines, and a large angular rear-quarter panel with two
diagonal grey bands on each side. These stay below or aft of the living glass;
the cab patches follow their respective door pivots. The diagonal bands sit
1.2 mm above their backing graphic to prevent coplanar flicker/disappearance.
The initial coplanar study was corrected after checking both side and oblique
views. Chassis, roof crown, fitted ladder, apertures and all other source
geometry/transforms remain intact.

## Frame removal and retained variants

The referenced rectangle consists of two horizontal and two vertical fairlead
rollers at the front bumper. Exactly those four objects are removed in every
Blender copy. The bumper, recessed winch and recovery shackles remain intact.
Sunbrew and Critical Brew use the same edition palette/art helpers as their
accepted exports; they receive only this frame removal. Their remaining 1,249
and 2,017 source objects respectively match their pre-removal geometry exactly.
The grey study preserves 1,241 original object geometries after its four frame
and eight old-ribbon removals, then adds the fourteen paint polygons.

## Files and review state

`tools/cortado/build-pewter-study.py` derives fresh study directories from the
frozen fitted-ladder v2 source, SHA-256
`446f40c922af69c175e533aa027c6eaceb644ca64616a4419f62545a73f59d74`.
That accepted master is unchanged. The current live Blender session was backed
up, including unsaved changes, in
`.local/cortado-pewter-study-20261026/Live_Blender_BEFORE_GREY_FINAL.blend`.

The open editable review copy is
`.local/cortado-pewter-study-20261026/Pewter-v2/Cortado_Pewter_REVIEW_20261026.blend`.
The same directory keeps the frozen Workbench study and three inspection PNGs.
The other two Blender copies are:

- `.local/cortado-pewter-study-20261026/Sunbrew/Cortado_Sunbrew_BLENDER_STUDY_20261026.blend`
- `.local/cortado-pewter-study-20261026/CriticalBrew/Cortado_CriticalBrew_BLENDER_STUDY_20261026.blend`

The connector's safe mode allows saving/rendering but prohibits loading external
blend datablocks. The backed-up session was therefore changed to the new study
through Blender's ordinary file-open UI. Safe mode was not disabled. Live
inspection confirms zero frame rollers and fourteen new paint patches.

Source signatures and front/side/rear visual inspection verify the Blender
changes. The existing 20 Lua/19 Python host specs also pass, verifying the
installed payload remains healthy; they do not certify this unexported proposal
in game. `common/` and `42/` have no differences from the preceding commit.
There are no new game-format exports, preview synchronization, game reloads,
mod-list changes, vehicle removals or Deck changes. Jira COD-123 tracks the
proposal separately from the prior accepted game build.
