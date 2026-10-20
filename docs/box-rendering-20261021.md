# Cargo-box rendering — 2026-10-21

Build: isolated Mac 42.21.0, 4a0e9546ec, windowed 1280x800.
Enabled mods: damnlib, 85chevyStepVan and RVInteriorRepair.
World: disposable Sandbox/RVInteriorRepair_BoxRender_20261021, cloned from an
earlier RV test world. No gameplay save or Workshop file was edited.

The Step-Van cargo room reproduced the Deck photo: the custom west wall cut
through the tops of vanilla cardboard boxes. Removing that wall in the disposable
world made the same boxes render normally; restoring it reproduced the clipping.
Read-only comparison also found all 24 nearby cardboard-box placements and their
tile order unchanged by map conversion. The vanilla box texture sheet is intact.

The B41-style `pack=rvinterior` declaration loads the 1x pack in this B42 build.
Native texture probes returned a 64x128 original size for `f_rvinterior1_56`,
versus 128x256 for a native west wall. Explicitly selecting the already bundled
`rvinterior2x` pack returns 128x256 and fixes the box clipping. Wall seams, the
rear-door surround and the room's light-switch art also line up visibly.

A fresh game launch with only the pack-selection change confirmed that the boxes
remain complete. The experimental wall-depth assignment and temporary diagnostic
Lua file were removed before this final run. No new depth maps, texture edits,
map changes, container replacements or save migrations are part of the fix.
Console-only probe mistakes produced debugger errors during investigation; these
are separate from mod execution.

`./scripts/validate.sh` passes: immutable upstream and converted-map hashes,
38 Lua files, 14 translation dictionaries, four Lua specs and one Python spec.
This native result covers this cargo room on the Mac. Deck rendering and the
controller shortcuts remain user gameplay checks; other interiors and multiplayer
are not certified by this run. Existing storage contents and room ownership are
untouched by the shipped metadata-only change.
