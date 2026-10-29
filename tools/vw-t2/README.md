# Offline VW T2 art tools

These tools stage a **separate vehicle project**, not the RVInteriorRepair payload.
Offline FBX exports are staged locally. No game install, preview sync or launch
is performed. Read the
[T2 handoff](../../docs/vw-t2-development-handoff-20261028.md) and the shared
[vehicle development lessons](../../docs/cortado-development-handoff.md).

Preserve the user-provided ZIP and its acquisition manifest. `source/` below is
the safely extracted directory containing `source/VWvan.fbx` and `textures/`.
Original TheoClarke geometry/textures are CC BY 4.0; acquired Poly Haven assets
are CC0. Hardware added by the review builder is original adaptation geometry.

Use fresh paths for every import/build. Do not rebuild over manual Blender edits.
Example commands from the repository root:

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup \
  --disable-autoexec --threads 4 --python-exit-code 1 \
  --python tools/vw-t2/import-source.py -- \
  .local/vw-t2-20261028/source .local/vw-t2-20261028/source-review-new

python3 tools/vw-t2/fetch-props.py .local/vw-t2-20261028/assets-v1

/Applications/Blender.app/Contents/MacOS/Blender --background \
  .local/vw-t2-20261028/source-review-new/T2_Source_Review.blend \
  --disable-autoexec --threads 4 --python-exit-code 1 \
  --python tools/vw-t2/build-survival-review.py -- \
  .local/vw-t2-20261028/assets-v1 .local/vw-t2-20261028/survival-review-new

/Applications/Blender.app/Contents/MacOS/Blender --background \
  .local/vw-t2-20261028/survival-review-new/T2_Survival_Review.blend \
  --disable-autoexec --threads 4 --python-exit-code 1 \
  --python tools/vw-t2/check-review.py -- \
  .local/vw-t2-20261028/source-review-new/T2_Source_Review.blend \
  .local/vw-t2-20261028/survival-review-new/source-checks.json
```

The download tool can resume: existing asset bytes must still match the official
MD5. The importer and builder refuse an existing output directory; the checker
refuses an existing report. Maps and Blender files are packed/local, outside
shipping `common/` and `42/`. Any copied tools still need this T2's own axes,
mesh inventory, renderer masks and eventual native acceptance.

## Side-only protection revision

`build-survival-review.py` reconstructs the historical v4 proposal from the
source baseline. The current v5 design is an incremental revision of that saved
review, preserving the unrelated geometry instead of rebuilding it:

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background \
  .local/vw-t2-20261028/survival-review-v4/T2_Survival_Review.blend \
  --disable-autoexec --threads 4 --python-exit-code 1 \
  --python tools/vw-t2/refine-protection.py -- .local/vw-t2-20261028/protection-new

/Applications/Blender.app/Contents/MacOS/Blender --background \
  .local/vw-t2-20261028/protection-new/T2_Survival_Review.blend \
  --disable-autoexec --threads 4 --python-exit-code 1 \
  --python tools/vw-t2/check-protection.py -- \
  .local/vw-t2-20261028/protection-new/protection-manifest.json \
  .local/vw-t2-20261028/protection-new/protection-checks.json
```

Run `check-review.py` against the original imported baseline as well. The new
geometry checker verifies the actual saved frame centerlines against original
pane boundary vertices, rejects moved frames and checks the side-only sections,
front/rear guards and plow removal. It never saves the comparison modifications.

## Rear cargo and retractable awning

`refine-roof-awning.py` takes a saved complete live v5 checkpoint, narrows the
rack without thinning its steel, translates five complete cargo groups aft and
replaces the roll with an original driven awning prototype. Give it a fresh output
directory. `check-roof-awning.py` accepts its `roof-awning-manifest.json` and a
fresh output JSON; it samples all 135 animation frames and checks actual
evaluated arm endpoints/lengths, canopy-to-rail agreement and cargo placement.

Run `check-review.py` against the original baseline and `check-protection.py`
against the v5 protection manifest on the resulting file as well. Live input
was preserved at `.local/vw-t2-20261028/roof-awning-v6-input.blend`; later unsaved
live state is also backed up before opening v6. Never overwrite either checkpoint.

Control: `AWNING | CONTROL | Extension 0 to 1`. Frames 1 / 50 / 135 show stowed /
open / stowed. Constraints, scripted math drivers and shape-key cloth currently
target Blender review; a compatible native clip/rig remains future work.

## All-window protection and stronger front bars

`protect-all-windows.py` starts from the complete saved live v6 checkpoint,
preserves existing panels/guards and adds source-fitted guards for the two cab
windows, windshield and rear glass. It enlarges the front guard tubes/mounts and
adds braces/gussets. Roof feet and awning housing supports are anchored on verified
solid-roof faces, avoiding the sloping glazing and the new cab guards.

Run in a fresh output directory, then use `check-all-windows.py -- OUTPUT.json`
on the saved review. It verifies eight actual frame centerlines, eight shifted
controls, tube diameters, mounting sections and 135 frames of awning clearance.
Also run the original-source checker and the roof/awning checker with the v6
manifest. V7 is a rejected contact pilot; that all-window delivery is v8.

## Selected electrical assemblies and inset rack feet

The electrical placement and rack-support revision is v9. Extract the user-supplied `electrical-boxes.zip` and
its nested original bundle safely into the ignored electrical source directory.
`prepare-electrical-source.py -- EXTRACTED_SOURCE FRESH_INSPECTION` imports the
original FBX and packs its original color/metallic/OpenGL-normal/roughness maps.
It reproduces the 34-object source inventory and four 2K maps.

Run `add-electrical-props.py -- INSPECTION.blend FRESH_OUTPUT` against a saved
complete v8 live checkpoint. Only the 16 source parts matching the two screenshot
assemblies are appended. The same pass moves six rack supports to ±0.50 m and
adds three transverse bearers, preserving the existing rack/cargo and awning.

Run `check-electrical-props.py -- INSPECTION.blend electrical-manifest.json OUTPUT`
on the resulting saved review. It compares actual source mesh/UV/normal arrays,
verifies left-side/ahead-of-medkit placement, and checks mirrored roof contact and
upper support connections. Also run original-source and all-window checks.
The original archive/inspection files remain local; provenance is recorded with
the handoff. No functional electrical parts or native vehicle script is added.

## Connected conduit ends

Conduit review v10 starts from the complete saved v9 live checkpoint.
`connect-conduits.py -- FRESH_OUTPUT` bends all six exposed electrical ends into
the actual side plating, adds joint sleeves and rubber entry seals, and reuses
source pipe atlas sectors. Only the bottom terminal rings of four lower stems
are raised; boxes, original T2, rack, cargo and other prior meshes remain fixed.

Run `check-conduits.py -- INPUT_V9.blend conduit-manifest.json OUTPUT.json`
against the saved v10 review. It compares actual prior geometry, checks the four
scoped terminal edits, and verifies six path joints, wall entry depth and seal
contacts. Shortened geometric normals allow only float noise; all untouched
mesh records remain exact. Also run `check-review.py` against the untouched T2
baseline. Renders and reports are retained with the v10 handoff evidence.
The historical v9 source-exact electrical checker applies before these deliberate
terminal edits. No game import/testing or functional wiring is implemented.

## Exterior finish pass

`refine-exterior.py -- ASSETS FRESH_OUTPUT` starts from the complete saved v10
live checkpoint. It preserves every prior mesh record, adds armor backing
washers and sparse conforming coarse-rust decals, assigns steel only to the
existing solidified plate rims, adds two front shackles, and mounts an unlit
rear work lamp with a clipped cable and verified solid-roof gland. Source maps
are packed; no original broad material or runtime payload is replaced.

Plate contact queries use immutable world-space BVHs copied from evaluated
meshes before material/object mutations. Retaining evaluated-object ray handles
across dependency-graph changes crashed Blender 5.1.2 in an isolated pilot.
Weathering avoids body ends and handle apertures; the builder fails unsupported
surface hits rather than creating floating decals.

Run `check-exterior.py -- INPUT_V10.blend exterior-manifest.json OUTPUT.json`
on the saved v11 file, plus `check-review.py` against the untouched T2 baseline.
The finish checker compares all prior geometry/UVs/normals/poses, tests washer
seating, bumper-mount overlap, roof entry, non-degenerate new faces, and clearance
from window guards and all 135 awning frames. Actual front/rear/detail Cycles
renders are saved for visual inspection. These are art checks, not game tests.

## Camp-side tools, filler and moving details

`refine-camp-side.py -- FRESH_OUTPUT` takes the complete v11 live checkpoint and
adds original decorative shovel/water-service art, three ratchets on existing
cargo restraints, and an awning pull loop/end caps. The new moving details are
children of the existing moving rail; no drivers or old geometry are replaced.
Plate contacts use copied evaluated BVHs. The shaft uses a new procedural wood
material, so this pass needs no new texture downloads or source-license claim.

Run `check-camp-side.py -- INPUT_V11.blend camp-manifest.json OUTPUT.json` on the
saved v12 file, plus the original `check-review.py` against the T2 baseline. Checks
cover exact prior mesh records, actual body contact, ratchet backing overlap,
non-degenerate new faces, windows, all 135 awning frames and pull-loop travel.
Actual stowed/extended/detail Cycles renders are retained. The file saves at
frame 1; the user-facing live review can be left at frame 50. This is exterior
art only, with no native tool, water, cargo or awning behavior.

## Accepted exterior without shovel

`remove-shovel.py -- FRESH_OUTPUT` takes the complete v12 live checkpoint,
removes the 17 `Camp shovel |` objects including every mounting fitting, and
checks all retained mesh records exactly. It saves a fresh editable review and
a byte-identical `T2_Exterior_APPROVED_20261028.blend` snapshot, records the user's
bounded visual acceptance, then renders stowed and extended previews. Run the
existing original-source checker against the saved review. Preserve the accepted
snapshot and derive future runtime work separately. No game work is performed.


## Prepared asset pipeline (28–29 October 2026)

The [coding handoff](../../docs/vw-t2-coding-handoff-20261028.md) is the current
entrypoint. Accepted art is v13; historical builders above are not the prepared
runtime source. Keep every run in a fresh directory. The delivered source is
`T2_Game_Assets_20261028_R2/T2_Game_Source_READY.blend` under the local T2 root.

Use Blender 5.1.2 with `--background --disable-autoexec --threads 4
--python-exit-code 1 --python SCRIPT -- ARGUMENTS`, loading the input blend before
those options. On this Mac background Metal initialization requires execution
outside the restricted shell sandbox. Do not change the live file to run builds.

| Script | Input blend | Arguments / output |
| --- | --- | --- |
| `inspect-game-source.py` | Accepted v13 master | Fresh inspection JSON path |
| `prepare-game-assets.py` | Accepted v13 master | Inspection JSON, fresh asset directory; creates `T2_Prepared_Bake.blend` |
| `bake-game-atlas.py` | `T2_Prepared_Bake.blend` | Asset directory; creates `T2_Atlased.blend`, six maps at 4k/2k |
| `rig-game-assets.py` | `T2_Atlased.blend` | Asset directory; creates audit `T2_Game_Source.blend`, rigs and renders |
| `check-game-source.py` | `T2_Game_Source.blend` | Asset directory; independent source/skin/negative-control checks |
| `export-game-assets.py` | `T2_Game_Source.blend` | Asset directory; creates 29 FBX and clean packed `T2_Game_Source_READY.blend` |
| `split-roof-accessories.py` | `T2_Game_Source_READY.blend` | Asset directory; seven optional roof alternatives, UV ownership |
| `make-native-corner-reference.py` | `T2_Game_Source_READY.blend` | Asset directory; source corner reference for all 36 FBX |

Then run `python3 tools/vw-t2/check-native-assets.py ASSET_DIRECTORY` using the
already installed isolated game's JRE/JAR/Assimp and the pinned development ECJ
compiler. No download, game launch or install is performed. The checker verifies
actual imported corner XYZ/normals/engine UV0, skinning and negative controls.
Compiler/classes remain ignored and never ship. Optional second argument selects
a fresh report basename; existing reports are not overwritten.

`package-game-assets.py ASSET_DIRECTORY ZIP_PATH EVIDENCE_DIRECTORY` builds a
whitelisted portable ZIP, preserves the accepted HD master and provenance, then
verifies every member hash. It excludes bake/audit blends, logs and native classes.
Do not publish the package; electrical-box attribution remains unresolved.

## Quiet tense wallpaper

The separate [wallpaper scene record](../../docs/vw-t2-wallpaper-20261029.md)
describes `ExtractWallpaperActors.java`, `build-wallpaper-scene.py` and
`render-wallpaper.py`. These create private Blender artwork from the prepared van,
read-only game character assets and an imagegen cloud plate. The packed scene and
final PNG stay local; game assets are not part of the vehicle integration package.


The [full-street revision](../../docs/vw-t2-wallpaper-full-street-20261029.md)
adds `expand-wallpaper-scene.py`, `refine-wallpaper-wardrobe.py` and
`render-expanded-wallpaper.py`: two houses, procedural moon/clouds, volumetric
mist, wider lighting and 62 dressed zombies duplicated exactly to 124. The actor
extractor accepts optional comma-separated clips and additional model paths,
retaining backward-compatible defaults. Game/mod clothing inputs stay read-only.
