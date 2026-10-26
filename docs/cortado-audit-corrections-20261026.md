# Cortado Nightcap audit corrections — 2026-10-26

This is the separate Blender authoring revision for findings F01–F12 from the
independent approved-design audit. The user authorized the corrections and Jira
updates on 2026-10-26. Work is tracked in [COD-123](https://piurel.atlassian.net/browse/COD-123)
under [COD-97, Nomad Wheels — 3D modeling and interiors](https://piurel.atlassian.net/browse/COD-97).
The broader eight-variant refinement task remains In Progress. This iteration
covers the approved Nightcap preview only; it does not propagate to other
paint/size variants or replace shipped native assets.

## User approval — 2026-10-26

The user explicitly approved the corrected Blender revision: “I approve the
changes.” This closes visual review of F01–F12 for this Nightcap authoring
iteration. COD-123 and COD-97 retain their broader In Progress scope.

An unchanged byte copy of the reviewed working file is preserved as
`.local/cortado-audit-fixes-20261026/Cortado_Nightcap_APPROVED_CORRECTIONS_20261026.blend`,
SHA-256 `5eb88ee3d0e5480172595b5123e5fbe68fe4741e98a01d7c9e4f3a275c4cb460`.
The local `approval.json` records the statement, date, scope and source commit.
The earlier approved checkpoint remains preserved. Approval does not establish
native export/integration, deployment, variant propagation or in-game acceptance.

## Protected source and working revision

Approved source (unchanged):

`/Users/visinescu/.codex/visualizations/2026/10/25/01a17561-6f80-7a51-a36f-c83d1aad6f7d/roof-rack-study/Cortado_Nightcap_APPROVED_20261026.blend`

SHA-256: `feb51ffa2aa423aefa7b5c528887a186b43ecbd8169b8a68ee177f85515d6b79`.
The original HD master also remains unchanged at
`f5e08c50a2ac8ae2290b8bd2fe81714a5eb38ddc870fc79901d221863a5e7672`.

Corrected working file:

`.local/cortado-audit-fixes-20261026/Cortado_Nightcap_AUDIT_FIXES_20261026.blend`

SHA-256: `5eb88ee3d0e5480172595b5123e5fbe68fe4741e98a01d7c9e4f3a275c4cb460`.
It is left open at frame 1, with all three door pivots closed. Its active scene
is `Nightcap - compact rack vehicle preview`.

No scene objects were shared with the two reference/study scenes. Active-scene
mesh/curve/font data were made single-user before editing, protecting shared
reference datablocks. Existing materials were reused without editing their
shader values. No approved checkpoint save, game export, common/42 change,
preview sync, game launch or mod-enable change occurred. Deck sync remains pending.

## Corrections

| Audit | Implemented authoring change |
| --- | --- |
| F01 | Local fixed floor-corner relief, hinge-side seal/return clearance, fixed arch/ribbon end relief; fixed/moving sill grooves split correctly. Preserve hidden return thickness, all three hinge axes, apertures and outer silhouette. |
| F02 | Match both passenger wheel-tub sections to their existing driver-side counterparts; remove the oversized front-tub/closed-leaf interference. Road wheels and axle locations are unchanged. |
| F03 | Six shallow connected longitudinal bearers, solar feet, case/auxiliary pads, can tray, controller bedding and canvas saddles give the existing loads visible bearing support. Generator forward restraints now attach behind the controller on the bearer grid. |
| F04 | Formed cab mounting plinths and rear door/body pads bridge the hinge-gasket gaps, keeping the pin axes and stylized knuckle interfaces. |
| F05 | Join four windshield bars to their frame centreline; add fixed cowl/roof brackets and seat the anchor heads on actual surfaces. |
| F06 | Fit parked wiping edges to the raked glass; connect arms to body-mounted pivot boots. No animated wiper sweep is claimed. |
| F07 | Add compact door-mounted bosses at both mirror roots. |
| F08 | Continue the solar-output loom through supported clips to a sealed roof gland; terminate the antenna lead in an underside gland. |
| F09 | Rebuild case/can wraps around full-width cargo upper hulls, retain anchor ends, align buckles, and put strap thickness outside the envelope. Preserve the already-approved tire straps. |
| F10 | Join crossmembers to the side rails and expose shoe-bolt heads on accessible plate areas. |
| F11 | Add the rear spare carrier/post and formed steel/rubber saddles following the full tire/tread radial hull. Keep the carrier clear of rear lamps and the rear leaf. |
| F12 | Seat all four marker lamps; lift the front pair 55 mm onto the fixed roof shoulder to clear the cab-leaf top. Match the small cab-window reveal discrepancy. |

These are small fit/connection changes around the approved composition. Rack
length, solar/case/can/generator/canvas positions, both full-size spares,
windshield rake, A/C/antenna/vent placement, roof/brow palette and door pivot axes
remain the approved design references.

## Source and verification

- `tools/motorhome/refine-cortado-audit-20261026.py` reconstructs the corrections
  from a fresh working copy of the named approved checkpoint. It refuses the
  approved path, other scenes and repeat application. Save a separate copy under
  `.local/cortado-audit-fixes-20261026/` before running it in Blender. It saves
  only that working file and has no export/deployment path.
- `tools/motorhome/verify-cortado-audit-20261026.py` checks evaluated mesh/curve
  geometry in the active corrected scene and prints JSON. It does not save.
- The stages were applied and checked in live Blender 5.1.2. The consolidated
  replay script is syntax-checked; a fresh-file end-to-end replay is not claimed.
- Detailed records and five ordinary workflow PNGs are under
  `.local/cortado-audit-fixes-20261026/`; `verification.json` records the results.
  The five images are attached to COD-123 with captions in the progress comment.

Results:

- **193 moving parts** (59 driver, 59 passenger, 75 rear) against **1,128 fixed
  objects**, at **76 angles per door**: 0–70 degrees at one-degree intervals,
  plus 0.25, 0.5, 0.75, 1.5 and 2.5 degrees. No unexpected sampled contacts.
  Accepted contacts are explicitly limited to matching stylized hinge hardware
  and named cab seal compression at exactly the closed pose.
- **70 required support/attachment interfaces** pass. All four guard joints and
  anchor seats connect. New closed solids and the modified floor/returns/door
  skins have no non-manifold edges or degenerate faces in the focused checks.
- Case/can top-run gaps are **2.000 mm**, with no evaluated intersections with
  their cargo, caps or handles. Protected spare-wheel wraps remain clear of
  tire/tread/rim geometry.
- Rear saddle liners clear the tread by approximately **0.596 mm**, with no
  carcass/tread or rear-lamp intersections. Wiper edges make shallow contact
  with the actual glass; their outer body naturally remains above that edge.
- Negative checks reject a deliberately detached mirror boss and a temporary
  obstacle in the intermediate cab-door sweep. Both probes were removed and
  the original transforms/frame restored.
- `./scripts/validate.sh`: upstream hashes verified; 50 Lua files and 15
  translation tables parsed; **20 Lua + 18 Python host specs passed**. Python
  source syntax and `git diff --check` pass.

The saved active scene has 1,337 objects, including 1,321 evaluated geometry
objects. Excluding the studio ground, the complete authoring scene evaluates to
291,078 vertices, 270,539 polygons and 553,514 triangles, including curve/font
geometry and modifiers. These are HD authoring costs, not native export budgets
or a measured rendering-performance result.

## Remaining acceptance

The corrected Blender revision was visually approved by the user on 2026-10-26. No native
integration, damage states, runtime door/wiper animation, vehicle physics,
manufacturing/strength certification or propagation to other variants is
established. BVH surface checks, ray samples and one-degree motion samples are
bounded evidence; they do not prove continuous collision freedom or exact
engineering tolerances. Existing native/export acceptance tickets remain open.


## Subsequent three-edition export

After this authoring approval, the user requested exports for all three Cortado
editions. The corrected geometry now has verified staged Nightcap, Sunbrew and
Critical Brew exports with their respective paint schemes. See
[cortado-approved-export-20261026.md](cortado-approved-export-20261026.md).
This follow-up establishes export propagation; payload installation and fresh
in-game acceptance remain pending.
