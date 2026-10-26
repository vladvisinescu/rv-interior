# Cortado driver door — implementation record, 2026-10-26

The user requested a visible driver door and normal entry through an opening,
after observing the character clip through the fixed cab. The previous native
DoorFrontLeft part supplied locks and access rules, but its visual door, glass,
handle, armor and mirror were merged into the static body FBX. Native opening
could therefore change state without moving a visible leaf.

## Geometry and native contract

Work uses derived background Blender data and the approved Cortado exports;
the pinned master and live Blender scene remain untouched. Source-object face
provenance is reconstructed and checked against the existing full-body export.
The split retains original paint UVs, contact charts and authored corner normals.
Long paint ribbons and the driver front-arch lip are partitioned at the leaf's
existing rear boundary rather than moved as complete body-wide objects.

The door assembly contains its original skin, glazing/trim/seal, handle/lock,
leaf-mounted mirror, armor and moving hinge hardware. Fixed frame components
remain on the shell. The original decorative hinge line lies inside the wrapped
front corner: moving the complete original leaf around it intersects the cowl,
clearance lamp and, at larger angles, the front bumper/headlamp. The accepted offset hinge pivots at source (1.225,-2.6817,0.87) m,
180 mm outboard of the original decorative line. The original bounded front-return
cowl patch and outer sill lip move with the leaf; the inner step stays fixed.
This preserves the closed exterior while opening a real entry aperture. Local
original mounts, coaxial knuckles and fixed jamb caps complete the joint.

A rigidly weighted original rig uses VehicleSkeleton, VehicleRoot and
CortadoDriverHinge. The embedded CortadoDriverClosing clip runs from the open
pose to closed over one second; native Open reverses it, while Opened/Closed
provide frozen endpoint poses. The new CortadoDriverDoor shader uses the existing
approved fragment lighting/material response and the native MatrixPalette.
Normals turn with the leaf. UV2 continues to sample the existing contact atlas.
Driver glass follows the native missing/smashed/open window mask, scoped only
to this door shader; the rest of the cab glazing is unaffected. This mask-based
window visibility is not a newly authored sliding-window animation.

Native DoorFrontLeft remains the same persisted part, with its inherited locks,
keys, item, sounds and seat-access rules. Native actions own opening and closing.
No recurring gameplay Lua animator or new persistent door state is introduced.
Other doors, vehicle identities, wheel contacts, physics, cargo, room ownership,
furnishings and the existing rear-room access rule remain outside this change.

## Verified host and bundled-import checks

All three final v10 assemblies pass independent checks against immutable
pre-door references. Nightcap retains 25,690 fixed and 1,864 moving protected
faces exactly; Sunbrew retains 25,696/1,864 and Critical Brew 26,464/1,864.
Every protected corner keeps its original position, normal, winding and both
UV channels. The six Nightcap or four other-edition seam partitions and 105
bounded cowl/sill faces are checked separately against the original native
triangulation. The original aggregate surface fingerprints remain unchanged
in the baseline references. Seven deliberate asset mutations are rejected.

All 4,930 closed front/side coverage rays and nine open/closed entry rays pass.
The final 1-degree hinge sweeps clear lamps, bumper and equipment. Remaining
0–14 degree contacts are documented mating A-pillar/lower-return seams; the
assembly clears fully from 15 through 70 degrees. This geometry screen does
not establish native actor or physics behavior by itself.

The isolated game's actual bundled importer accepts every final rigid leaf:
complete weights, normals, both UV channels, expected bone hierarchy and
CortadoDriverClosing clip, one-second 70-degree motion, zero pivot drift and
closed skinning error below 0.000006 FBX units. The actual imported vertex
format carries UV0 at byte 56 and UV2 at byte 64. Five offscreen OpenGL checks
pass, including native transposed bone movement of positions/normals and
native transposed driver-window masking.

The reusable exporter splits a freshly baked complete body after contact
shading and native normal normalization. Its full Nightcap rebuild reproduces
both v10 meshes exactly and all four approved atlas PNGs byte-for-byte. The
no-rebake source installation changes only the fixed/leaf FBXs and their
records, preserving every existing texture and road wheel. The asset manifests
retain original complete-body source metadata explicitly.

`./scripts/validate.sh` passes 20 Lua and 17 Python specs, parses 50 shipped
Lua files and 15 translation tables, and verifies immutable upstream hashes.
`./scripts/sync-previews.sh --mac` verifies both exact payload directories;
the standard Mac preview remains disabled and no enabled-mod list changes.

## Native action and persistence checks

Testing uses only the isolated Tour and disposable
RVInteriorRepair_CortadoDriver_20261026_Run35, cloned from disposable Run31.
The first prototype visibly opened in the native renderer. Final v10 testing
uses native timed actions for opening, closing, normal driver entry and exit;
its bounded development helper is under tools/cortado/doors/native-smoke.lua
and is never shipped. Native window/item probes are separate from actor actions.

The initial wall-clock startup timeout included time spent paused at Click to
Start. The helper now bounds startup by simulation ticks, so loading-screen or
paused time cannot consume its entire wait before play begins. A separate
Mac control-service issue filtered off-desktop windows before activation;
opening the already-running isolated app through Finder restored coordinate
clicks without changing permissions.

The final 40-step native action sequence passes for Nightcap, Sunbrew and
Critical Brew: normal Open/Close, normal driver-seat entry and exit, locked
opening rejection, unlocked recovery, window open/closed state, and door item
removal/reinstallation. The runner reaches AUTO_COMPLETE with no action or
assertion failures. Nightcap's rendered glass disappearance, retained metal and
mirror, removed-door aperture and absence of a ghost leaf are also inspected
directly. See [native action log](evidence/cortado-driver-door-20261026/native-actions.txt),
[open door](evidence/cortado-driver-door-20261026/native-v10-open.png),
[open window](evidence/cortado-driver-door-20261026/native-v10-window-open.png),
and [removed door](evidence/cortado-driver-door-20261026/native-v10-door-removed.png).

The disposable Critical Brew fixture settled against a neighboring test vehicle
and tipped; native entry, exit and state checks still completed. This is not a
claim about vehicle-collision physics. Other approved body/physics settings
remain unchanged. Nightcap
preserves its open state and rendered 70-degree leaf through a normal save,
full process exit and restart. Normal Close works afterward. See the
[cold-reload log](evidence/cortado-driver-door-20261026/native-cold-reload.txt)
and [reloaded open leaf](evidence/cortado-driver-door-20261026/native-v10-reloaded-open.png).
Deck synchronization remains explicitly pending; no Deck connection or launch
was attempted. Independent-client multiplayer remains unverified. Passenger
and rear door visuals remain static and need their own later implementation.

The user requested an opaque-window/cab-content revision after these checks.
That follow-up and its isolated Tour cleanup are complete. The Tour was normally
quit, exact common/42 snapshots were restored with checksum parity, temporary
helpers were removed, and options/latestSave were restored from their backups
after checking for intervening changes.
Normal game files, production saves, pinned masters and the live Blender scene
remain untouched.

## Opaque windows and cab-content follow-up

The user's subsequent request replaces see-through exterior glass with opaque
smoked windows and removes modeled cab contents in all three editions. This
changes exterior rendering only; all walkable rooms, saved ownership, cargo,
seat/access rules and physics settings retain their existing behavior.

Exactly 31 named content objects (522 polygons, 2,504 corners) disappear from each
fixed body: the two seats and pedestals, dashboard/instruments, steering column,
wheel/spokes and upholstery piping. Structural floor, sills, wheel tubs, pillars,
window frames, seals, mirrors, wipers and hinge hardware remain. Each edition loses
1,460 triangles. All three articulated driver FBXs remain byte-identical to the
native-verified e352b9f baseline.

All 32,768 declared window texels in each color atlas have alpha 255 and dark
smoked RGB values. Every non-window color texel and every mask/lamp texel remains
unchanged. The existing vehicle fade multiplier and native missing/open driver
window discard are preserved. Future canonical exports reproduce the tint and
omit the same cab owners after the complete bake and door split.

The original geometry preservation references remain immutable. Small deletion
overlays, pinned to e352b9f and the original reference hashes, reconstruct only the
522 explicitly approved missing polygons for the original protected aggregate.
They are excluded from actual aperture/profile checks. Only five profile rays per
edition change where the old first hit was an approved cab-content face. All other
protected positions, normals and both UV channels remain exact. Nine deliberately
broken asset cases are rejected for every edition.

The revised payload passes 20 Lua and 18 Python host specs, plus all five offscreen
OpenGL checks, including opaque output, native fading and missing-driver-glass
handling. The revised assets load in isolated Run35. Native views show opaque windshields
and cab glazing on all three editions; opening Nightcap's driver door shows the
removed cab contents and retained structure. Normal Open, Close, entry and exit
pass again with the revised Nightcap body. See the [native log](evidence/cortado-opaque-cab-20261026/native-checks.txt),
[closed tint](evidence/cortado-opaque-cab-20261026/nightcap-closed.png),
[open empty cab](evidence/cortado-opaque-cab-20261026/nightcap-open-empty-cab.png),
and [other editions](evidence/cortado-opaque-cab-20261026/sunbrew-closed.png).
The pictured Critical Brew fixture retains its earlier collision/tip from the
disposable door test; the production physics definitions were not changed.

A fresh full Nightcap canonical export reproduces both installed mesh corner
digests and all four decoded atlas images exactly. Mask, Lights and Surface are
also byte-identical; the color PNG differs only in encoding. Mac preview
common/42 checksums pass with its disabled status preserved. Deck sync remains
pending at the user's request.

The Mac locked during final test closure; the user then unlocked it. The Tour
quit normally and saved the disposable world. Exact common/42 checksums pass,
both temporary driver-test helper files are absent, and options/latestSave match
their original backups byte-for-byte. Only the temporary width/height values
differed before restoration. Enabled-mod lists are unchanged and Deck sync is
still pending. See the [cleanup record](evidence/cortado-opaque-cab-20261026/cleanup.json).
