# Cortado Nightcap dark roof equipment review

The current live Blender file is Cortado_Nightcap_HD.blend in this folder. This version adds the user-requested dark grey contrast to the cases, A/C housing, solar frames, rack and dish backside. The lavender roof, blue cells, beige canvas and colored cans remain for contrast. The completed earlier first pass is preserved in ../nightcap-hd-v001/.

The model is an original detailed Blender first review, with separate components and procedural materials. It is not a game export. Static tire-versus-body/door/armor/underbody surface intersection checks passed during the preceding geometry pass. Rear ladder rungs and rails were adjusted clear of the circular lamps. Door/shutter animation, opening-clearance work, final wear and further refinement toward the KI5 benchmark remain future work.

The images in this folder are actual Blender Cycles renders. Source geometry is saved in ../modeling/build_nightcap_hd.py and the source stage history is in the project work/nightcap-hd-v001 folder. The roof recolor stage is stored there separately. No RV mod assets were edited or installed.

The complete dark-roof source builder is ../modeling/build_nightcap_hd_dark_roof.py. It includes all geometry corrections and the final equipment shading pass. Run only in a clean background Blender process with --output naming a fresh folder inside the study. No source assets are imported from the RV mod.
