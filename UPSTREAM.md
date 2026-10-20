# Upstream provenance

Original: RV Interior, version 1.4.14, Workshop item 2822286426.
Source: https://steamcommunity.com/sharedfiles/filedetails/?id=2822286426
Creators credited on the original listing: Maxwelt and RobRendell.
The listing also credits AuD for debug menu, 3D models; retain all original
source comments, translations and bundled assets and their attribution.

Imported on 2026-10-20 from the user's subscribed Workshop download. No source
files from the Workshop installation were modified. `upstream/manifest.json`
records the original relative filenames, byte lengths and SHA-256 hashes for
both `RV_Interior` and `RV_Interior_Vanilla`. The first Git commit preserves
this snapshot; subsequent commits document packaging and repairs separately.
The original mod IDs are `RV_Interior_MP` and `RV_Interior_Vanilla`.

No standalone LICENSE/COPYING file was found in the downloaded payload.
Do not apply a new license to the original code or assets, remove attribution,
or claim authorship of them. This project is for private development. Do not
make this repository public, create a Workshop item, or stage a public release
without the user's explicit instruction and a review of the retained material.
Rewriting Lua alone would not replace upstream maps, art or translations.

The working main payload initially mirrors `upstream/RV_Interior/media` under
`common/media`; new B42 selection metadata uses `RVInteriorRepair`. The
original runtime names are deliberately retained pending a save-compatibility
plan. A different selection ID does not make the two versions safe to co-load.
