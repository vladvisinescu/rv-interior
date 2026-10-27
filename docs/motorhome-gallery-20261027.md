# Eight-variant Nomad Blender review

The user's requested single-scene gallery is saved and open in live Blender:

`.local/motorhome-gallery-20261027/review-v2/Nomad_All_Eight_Variants.blend`

Scene: `Nomad | All Eight Variants`. Front row: four compacts. Rear row: four
larger motorhomes. Each row has Ivory Base, Forest Base, Ivory Armored and Forest
Armored, with labels and a named collection/root for each complete vehicle.
The saved overview camera frames all eight; the material-color Workbench view
opens at a comfortable review zoom. The ground/studio/labels are presentation.

The gallery appends the four variant collections from each latest pinned DoorFit
editable master, retaining their materials, modifiers and closed frame-1 poses.
It translates only each complete vehicle's root, places its lowest point on the
gallery floor, and checks disjoint bounds and unchanged mesh/material/child-pose
signatures. Both master hashes are checked before and after. These are editable
authoring models; the separately tested native assemblies/shaders have their own
acceptance records. This gallery does not promote a payload or resolve the
pending native cab-fracture visual check.

Blender MCP 1.8 / protocol15 / Blender5.1.2 was inspected before live use. The
Cortado chat explicitly confirmed no Blender reservation. The previous open
`Cortado_Pewter_FIVE_ROOF_LIGHTS_v4.blend` had no unsaved changes and remains
preserved. A separate background process built the gallery; its rendered overview
and actual live viewport were visually checked before leaving it open for user
review. Progress/overview images and the `.blend` stay ignored; the reproducible
builder and [source/placement manifest](evidence/motorhome-gallery-20261027/gallery-manifest.json)
are committed.

Rebuild in a fresh directory:

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup \
  --python-exit-code 1 --python tools/motorhome/stage-all-variants.py -- \
  .local/motorhome-gallery-fresh
```

The first sandboxed background inspection crashed before loading a source;
the ordinary Mac-permitted background process succeeded. The first gallery
build rejected Material Preview under the Workbench engine before saving. The
fresh second build uses the supported material-color Solid viewport. Both
failed logs are retained; the final gallery was saved, rendered and opened
successfully. Runtime/Deck results remain in the separate native-room record.
