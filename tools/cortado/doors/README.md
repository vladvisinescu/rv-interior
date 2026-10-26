# Driver door development tools

These tools derive the first articulated Cortado driver door from a **complete**
approved body export. They run offline. They never save the pinned `.blend`,
control the live Blender scene, install a payload, or start the game. Passenger
and rear doors remain static.

`build-driver-prototype.py` reconstructs original object-to-face provenance from
one pinned master, verifies every reduced face against the supplied full FBX,
and calls `driver_export.export_driver`. For example, from the repository root:

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background \
  /absolute/pinned/Cortado_Nightcap_HD.blend --python-exit-code 1 \
  --python tools/cortado/doors/build-driver-prototype.py -- \
  --edition Nightcap --source-fbx /absolute/complete/Cortado_Nightcap.fbx \
  --offset-hinge --cowl-leaf --output .local/cortado-driver-door-v1/fresh-nightcap
```

Use `Sunbrew` or `CriticalBrew` with its corresponding pinned master/full FBX.
Master hashes come from the existing asset manifest. Output must be a new
folder. The six Nightcap or four other-edition ribbon/arch seam polygons are
partitioned at source Y=-1.2317 m. Palette-specific stripes start behind that
edge and remain on the fixed body.

`driver_export.export_driver(full_fbx, source_face_owners, output, edition,
source_master_sha256)` is the reusable background-Blender integration point for
a future canonical export. Call it after the complete body/contact bake and
native normal normalization. Pass the canonical exporter's in-memory semantic
owner array in polygon order. Do not read an already split body as input.
The 105 bounded cowl/sill source faces use compact immutable corner-index maps
from the bundled native Assimp triangulator. Each map pins the master, source
face count and exact affected position arrays; other source faces are retained
without triangulation changes.

The function writes a static body, a rigid leaf, and review manifests; it does
not rebake or modify any color, light, mask, or Surface atlas.

The derived hinge axis is source (1.225,-2.6817,0.87) m, or native FBX
(-12.25,5.05,-26.817). A `VehicleSkeleton`/`VehicleRoot`/
`CortadoDriverHinge` rig carries `CortadoDriverClosing`: -70 degrees open to
closed over one second. Native opening reverses this clip. The original
inboard decorative hinges are replaced by paired original mounts and coaxial
knuckles. The closed leaf, glass, handles, mirror, armor and original body
surfaces retain their existing coordinates.

The original front cowl overlaps the closed wrapped leaf. A strictly bounded
front-return patch moves with the leaf; the original outer sill lip/grooves
also move while the inner step remains fixed. Original face IDs are retained
on both sides of every split. New fixed jamb caps use existing dark-metal UVs
and the unbaked-contact sentinel. Untouched corner normals are restored exactly
after Blender export, avoiding Blender's compressed custom-normal rounding.

`manifest.json` records the pinned input hash, pivot/clip, replaced hardware,
partitioned/relieved/transferred source IDs and new cap faces. `face-owners.json`
records the original owner table and output-face-to-source IDs. A null source ID
means explicitly new hinge hardware or a jamb cap.

Verification layers are separate:

* `check-assembly.py` independently verifies approved closed geometry,
  attributes, bounded edits, aperture and script contracts. Its immutable
  baseline capture requires the original approved surface fingerprints.
* `CheckNativeDoor.java` imports through the isolated game's actual bundled JNI
  and checks skeleton lookup, clip name/duration/endpoints, rigid weights,
  normals, UV2, pivot drift and closed skinning. Compile/run it with the pinned
  ECJ/runtime described in `../README.md`; generated classes stay in `.local/`.
  The checker takes `libjassimp.dylib --pivot -12.25 5.05 -26.817 door.fbx ...`.
* `check-staged-clearance.py` uses actual staged FBX geometry and Blender's
  mathutils in a fresh background process. It records a 1-degree sweep, local
  closed front/side ray comparisons and the native entry-station corridor.
  Coplanar lower-return contacts and the inherited closed A-pillar seal must be
  distinguished from penetration. This is a geometry screen, not native player
  or physics acceptance.

The other study/measure/search scripts preserve the measured original hinge,
aperture and clearance investigation. Their older defaults refer to ignored
prototype evidence; the reusable build and independent checks above are the
current workflow. Host/native-import success does not establish in-game entry,
locks, missing parts, window states, reload or multiplayer behavior.

`install-derived-driver.py` installs final accepted assembly FBXs from an
existing approved static payload without any texture/contact rebake. It requires
the independent immutable `closed-reference-<edition>.json`, checks the actual
assembly before writing, verifies existing palette/wheel hashes, and preserves
the complete pre-split asset inventory under `source_full_body`. First review:

```sh
python3 tools/cortado/doors/install-derived-driver.py --check \
  .local/cortado-driver-door-v1/nightcap-native-v10 \
  .local/cortado-driver-door-v1/sunbrew-native-v10 \
  .local/cortado-driver-door-v1/criticalbrew-native-v10
```

Omitting `--check` writes only the two edition FBXs and its asset manifest into
this repository. Script/template binding and shader hash review are separate;
this installer never copies a shader, texture, wheel, script or game profile.
The permanent canonical exporter also invokes `export_driver` after every fresh
complete contact bake; its installable file list excludes development references.

## Isolated native checks and Mac input recovery

`native-smoke.lua` is a development-only, exact-world-guarded runner for disposable
Run35. Copy it only into the authorized isolated Tour test snapshot. It queues
native door open/close and normal seat entry/exit actions, checks locked opening,
and separately probes native window/item visibility state for all three editions.
Every step is bounded and pauses on an assertion failure. Startup uses simulation
ticks so time spent at Click to Start cannot exhaust a wall-clock deadline.
For a cold-pose check, save with the door open, normally quit, set the test copy's
`AUTO_ON_START=false`, and restart; fixture lookup preserves the saved door state.
The helper is never part of common/ or 42/.

On the tested Computer Use helper 26.1021.1001631, coordinate routing first filters
an app's windows against the on-screen macOS window list. A window on another
Space can remain readable through accessibility while clicks fail with
`noWindowsAvailable` before activation. Fresh bindings, AX Raise and restarting
only the helper did not resolve this case; both OS permissions were already on.
Using Finder to open the **already-running isolated PZ RV Tour.app** activated its
existing window on the active desktop. Rebinding the game then restored coordinate
clicks and console input. This is a tested activation workaround, not a patch to
the installed control service. Do not launch the normal game, reset permissions,
or alter the live Blender scene to recover test input.

## Opaque windows and simplified exterior cab

The user-approved v11 revision removes exactly 31 content owners/522 polygons
from each fixed body. `cab_contents.py` is the export allowlist; the independent
checker pins its own inventory and deletion overlays to e352b9f. Structural
floor/sills and every articulated driver leaf remain. `build-closed-cab.py` derives
a fresh stage from that Git baseline in background Blender, without opening or
saving an original master. The canonical full exporter applies the same omission
after the complete bake/split so original UV charts and native source-face IDs stay
stable. Use `install-derived-driver.py --check` before installing a derived stage.

`../derive-opaque-glass.py` stages or installs only the three color PNGs. Its
immutable pixel reference requires every declared glass/privacy tile to be dark
and alpha 255, every other color texel unchanged, and mask/lamp PNGs untouched.
Install accepted body stages before changing color atlases, then refresh only
reviewed manifest records. Native vehicle fade and open/missing driver glass keep
their original shader paths. See the implementation record and evidence under
`docs/cortado-driver-door-20261026.md` for native checks and deployment state.
