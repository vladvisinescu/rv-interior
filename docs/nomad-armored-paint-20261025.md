# Armored exterior: Moss + Ochre Deck trial

The user requested two bolder, subdued green paint options, no `nomad` lettering,
fully armored pictures, and a roof filled with practical gear instead of covered
cargo. The user then explicitly requested immediate Deck deployment of one option
and offered to perform the in-game check instead of a Mac runtime run.

Option A, **Moss + Ochre**, is the initial trial: moss `#586448`, forest
`#303C31`, sage `#8B9678` and muted ochre `#B49755`. Angular side graphics and
offset hood/rear stripes replace both words. Native alpha, dark glass/rubber and
signal colors are preserved against the resampled read-only white KI5 texture.
`build-livery-options.py` reproduces it from `paint-uv.json`. Option B,
**Pine + Verdigris**, remains an alternative palette/flowing graphic; it is not
the installed skin. The display/script name remains A Nomad Step-Van.

The custom solar mesh now contains one framed 60-cell panel with dividers, four
feet, crossbars, cable, vented battery enclosure/terminal covers, roof vent,
halogen-style work lamps, CB whip, shovel, crowbar, compact scissor jack, extension
cord and extinguisher. These additions are **visual only**. No charging, battery
capacity, tool grants, radio, ventilation or lamp functionality is added.
Native generator, fuel can, tent and twin spare-wheel part models remain native.
The vehicle's existing installed armor remains under KI5's original part rules;
this update does not force-install armor or change protection statistics.

Only this variant's existing `STP85Roofrack` / `Roofrack0` model reference changes
to the privately derived KI5 rack with its connected cargo-cover component
removed. The native rack item, cargo capacity, inventory, access, install/remove
rules, ladder, and other native vehicles remain unchanged. Installed rack cargo
is not deleted. Native `VehicleScript.LoadPart` and `LoadModel` bytecode confirm
that matching part/model IDs update the existing entries rather than adding
replacement inventory parts. `NWNomadSolar` keeps its existing part and model IDs.
This trial targets the user's fully repaired/equipped variant; newly spawned
unequipped variants are not new acceptance coverage.

`roof-geometry.json` is the reviewed metre-space geometry and UV source, including
the privately derived native rack. Native KI5 geometry/UV authorship is retained;
no publishing or licensing change is implied. `build-roof.py` exports both meshes
and `build-roof-atlas.py` builds the opaque atlas. Exported gear is one mesh with
3,234 vertices and 2,583 faces; the uncovered native rack is 224 vertices and 308
faces. Host reimport checks compare axes, bounds and transform convention with
the previously accepted FBX: local vertices are x10, no additional baked rotation
or node-scale change, then the native model script applies scale 0.1. An earlier
unmatched export was corrected before deployment. The old `build-solar.py` is
historical; use `build-roof.py` for this revision.

Full source host validation passes: immutable upstream hashes, 48 Lua files,
15 translations, 16 Lua specs and eight Python specs. Focused coverage preserves
optional-pack/idempotence/ownership behavior and checks native asset bounds,
topology, measured mesh budgets, export checksums and PNG formats. A host check
does not establish in-game correctness. No Mac or Deck game is launched by the
agent; the user's Deck visual/reload check is pending.

Deployment uses an exterior-only overlay on the previously deployed `4ce55a6`
snapshot. This deliberately leaves the user's current interior payload in place
and does not deploy the separately pending broader pruning. The normal sync
script runs from that reviewed snapshot with `--deck`, checking the exact known
Steam/Proton destination and checksums. No mod list or save file is changed.
The prior two runtime payload directories are backed up locally before copying.
Deployment completed with checksum parity for both payload folders. The 395
backed-up runtime files matched the accepted baseline before the six-file
exterior overlay was copied. Code commit `512ca20` is pushed to private main;
[deployment hashes and scope](nomad-armored-deck-20261025.json) record exactly
what was installed. The brief initial SSH outage recovered before copying.
The game must be fully restarted to reload vehicle textures/models; the agent
does not close or restart the user's session.

Concept pictures were produced with built-in imagegen from the user photograph
and actual Blender reference renders. They illustrate a design direction; extra
body armor plates, camper glazing and hardware detail shown there are not claims
that equivalent game geometry or functions ship. The actual asset review render
shows the texture and roof geometry authored for this trial.
