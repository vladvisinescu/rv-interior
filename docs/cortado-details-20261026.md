# Cortado rear ladder and roof equipment — 2026-10-26

User feedback requested a fitted rear ladder (removal only if fitting failed),
cream roof equipment slightly darker than the Sunbrew/Critical Brew roofs, and
much lighter equipment on plum Nightcap. Vegetation over the rear door is a
separate investigation, not another claim that the earlier cab floor fix cures
native object overdraw.

## Source and installed changes

New frozen source is
`.local/cortado-detail-source-v2-20261026/Cortado_FITTED_LADDER_ROOF_20261026.blend`,
SHA-256 `446f40c922af69c175e533aa027c6eaceb644ca64616a4419f62545a73f59d74`.
Its predecessor is the accepted clean-seam source `a187a54f…`; that master and
all older archives/references remain intact. `tools/cortado/build-detail-pass.py`
builds the isolated revision in background Blender without altering the live
Blender scene.

The ladder is retained. Its outer rail moves 90 mm inward, both rails/rungs
move 80 mm toward the rear wall, and the rung span narrows from 335 to 245 mm.
The inner rail stays clear of the entry and rear marker lights. Two old offset
brackets are replaced by four fitted body shoes, standoffs and rail collars,
at 0.50/1.94 m on both rails. Each shoe follows nine ray hits on the actual
curved body and seats 2 mm into the source wall. Export checks independently
verify wall intersection and connected shoe/arm/collar/rail volumes; deliberate
15 mm separation is rejected. Rear inspection also shows the upper returns
reaching the roof.

The vent curb/frame/louvers and AC shroud share the existing dedicated vent
paint material. Grilles, recesses, gaskets, solar hardware and other equipment
retain their colors. Nightcap receives pale plum, linear RGB `.44,.34,.40`;
Sunbrew/Critical Brew receive 78% of their roof's linear RGB, giving a modest
visible shade difference. The vent color tile changes (38 in Nightcap/Sunbrew, 41 in Critical Brew);
Nightcap roof tile 17 also changes following the user’s live feedback. Every other color texel is independently compared
to the frozen predecessor. Material slots/roles, mask and light PNGs are
unchanged. Contact surfaces are rebaked for the fitted geometry.

The first native preview kept the old near-black plum roof. The user found it
too flat-looking and requested a lighter roof too. Revision v2 uses medium dusty
plum (linear RGB `.20,.10,.17`) on the existing rounded crown; the narrow brow
retains its dark accent. The lighter equipment remains pale plum. Every model
corner/owner digest, all support PNGs, and both cream-edition color PNGs match
the first fitted-ladder revision exactly. The source and reference for that
intermediate preview remain preserved separately; it is superseded by v2.

All three compatible bodies/driver leaves and atlases are exported/installed;
shared wheels, scripts, IDs, shader code, maps and ownership behavior do not
change. Optional passenger/rear leaves remain development exports, unbound in
the installed compatible body. The accepted clean cab seams/enclosure remain.

## Verification

The independently captured `detail-v2-reference.json` pins every model corner,
owner, material role and eighteen compatible file hashes; SHA-256
`6d81d536f873a53d0931e25bad24d2b4763662fabdee66a3ff19de1cf9c97faa`.
Predecessor comparison preserves 1,068 unaffected owner geometries in Nightcap
and Sunbrew and 1,836 in Critical Brew. Only the eleven ladder rail/rung owners
move; only two old brackets disappear and twelve mount owners are added.

All 21 staged meshes and nine door rigs pass the bundled native importer,
including its wrong-pivot negative control. The largest staged split-vertex
count is 61,599, below the 65k native limit. The complete host suite passes
20 Lua and 19 Python specifications, including 48 ladder contact rays,
floating-joint rejection and roof contrast checks. The assembly checker also
fixes a local variable shadow that had made aperture rays use a fallback pivot;
they now use the actual pinned revision pivot. These are host/importer results;
the dated runtime record below is separate.

## Export and deployment

Three-edition export archive:
`.local/cortado-detail-export-v2-20261026/Cortado_fitted_ladder_dusty_plum_three_editions_20261026.zip`,
30,282,220 bytes; SHA-256
`36690f6dd4b0ed99ee22fd16b295311c7114029f95163eb740f0c24de57296f1`.
It includes optional inspection meshes; install only the compatible main body,
DriverDoor and four PNGs per edition, as selected by the installer.

`./scripts/sync-previews.sh --mac` passes validation and checksum-syncs both
payload roots in the isolated Mac preview. Its default stays disabled. Tour
receives the same compatible payload with a temporary world-gated test helper.
No enabled-mod lists change; Deck deployment/testing remains deferred at the
user's request.

## Mac observation and handoff

After the user confirmed reload availability, Run39 exited normally. Its old
pending cleanup baseline was superseded by the user's subsequent play/display
changes; current preferences were backed up before this pass. No display/input
options were written by the test.

Fresh disposable Run40 (clone of Run31) cold-loaded the fitted-ladder build.
Nightcap's front/rear views showed pale housings and connected ladder mounts;
Sunbrew/Critical Brew showed the requested warm housings. Native Nightcap
open/close and Critical Brew close actions reported the expected closed/open
states. This is focused visual/action coverage, not a repeat of Run39's forty
steps or a new controller/MP certification.

A vanilla `Base.StepVan` replaced only the owned Nightcap fixture at the same
10840,9940 tile and N heading, then the Cortado was restored. Both render plants
over opaque vehicle surfaces. The two vehicles have different footprints and
settle slightly differently; this is a same-location native behavior comparison,
not a pixel-identical silhouette control. Nearby grass/bush sprites were listed
with an 11×11 bounded scan (56 objects, maximum 30 logged), without removing or
changing vegetation. The clear vanilla screenshot shows a bush covering the
cab/body and grass over the rear bumper. Installed 42.21.0 classfile inspection
also identifies separate floor/vegetation/object render calls; call offsets do
not independently establish which conditional branches ran. Combined evidence
supports native vegetation/vehicle draw ordering. No additional cab holes or
transparent roof/body material were found. This remains a visual limitation;
there is no vegetation suppression, world cleanup or production renderer patch.

After the user's lighter-roof request, Run40 exited normally. Fresh Run41,
cloned from Run40, cold-loaded the final v2 source/export. Daylight inspection
shows a medium dusty-plum roof with readable crown/shoulder shading and still
lighter housings. All model corner/owner digests and both cream-edition color
PNGs are unchanged from Run40's build. No additional broad action suite is
claimed for this color-only follow-up.

Run41 is left paused on Nightcap for the requested demo. Its real vehicle key
was granted once and the temporary key handler detached via the guarded
handoff. The exact temporary helper file was removed; Tour `common/` and `42/`
now checksum-match canonical source. Original latest-save selection (Run39) is
restored; the active Run41 demo remains available, and normal user play/exit may
update that selection again. User/runtime option changes were retained. Mod
lists remain unchanged, canonical Mac preview stays disabled by default, and
Deck remains untouched. The old source/export archives are retained, and the
new archive is the final three-edition delivery.
