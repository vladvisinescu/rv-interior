# Cortado Nightcap wider cab windows

The current Blender model is Cortado_Nightcap_HD.blend in this folder. Both narrow quarter lights and their cages are removed; the main cab panes extend forward as continuous glazing. The pane edges and rebuilt door fronts follow the curved, raked cab body. Structural window reveals connect the door skin to the glazing, and restored A-pillar strips close the corner left by the old quarter-light openings.

The prior live scene contained unsaved changes. Its full state was preserved in pre-window-edit.blend before editing, and the earlier v002 file remains untouched. The roof contrast, paint, living-window guards, wheelbase and roof equipment are retained.

Static coverage checks sampled 144 rays around both cab corners, excluding the intended narrow door seam. No uncovered samples remained. Evaluated new doors, glass, reveals and pillar pieces had zero non-manifold edges. These checks do not certify door movement; animation and opening clearances remain pending.

The front and cab-corner PNGs are actual Blender Cycles renders. Complete source is ../modeling/build_nightcap_hd_wide_windows.py. Use only a clean background process and a fresh output folder to rebuild. No game files were changed or exported.
