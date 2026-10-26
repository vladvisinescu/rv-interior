# Accepted audit revision — 2026-10-26

The final user direction removes all visible front hinges and covers. Its
`clean-seam-reference.json` is SHA-256
`eb2888823b43111b85dbe0cd7316f47de4139eec4b17ccb148664dffdee739ec`.
The current installer selects that clean-seam revision. The intermediate
`concealed-reference.json` below records the rejected cover concept and is
retained for history, not selected for installation.

The subsequent cab/hinge revision uses a separate `concealed-reference.json`,
SHA-256 `aef631c147538cab2fef3e603c434eaa659d4fb9d68948981877a7fdaa17c20d`.
This predecessor reference remains intact. The checker can still verify the earlier audit revision
using its own source/reference hashes. See `docs/cortado-concealed-cab-20261026.md`
for source, derivation and native demo scope.

`accepted-reference.json` describes the exact exported candidate natively tested
before canonical promotion, at commit `8d08aba846873e0f83b5651d4c3dc5589a448c8f`.
Its SHA-256 is
`842c776eb2ddb282541fa3e4bc0f18507387a763e25e2a33ea6512720983808f`.
`review_contract.py` pins that hash and the approved Blender source hash.

The reference was captured from the frozen staged exports, their partition maps
and complete-body source face-owner maps. It records the six compatible model
digests, every owner's contiguous polygon ranges/digests, all eighteen payload
file hashes, material allocation, native LOD and optical reference. Exact corner
digests include positions, normals and both UV channels. Independent export and
bundled native-import checks preceded this acceptance; native game results are
in `docs/cortado-approved-game-check-20261026.md`.

The approved source has revised topology, rack geometry and atlases, so it has
its own acceptance reference. The older `doors/closed-reference-*.json`,
`opaque-glass-reference.json` and `surface-reference.json` remain unchanged.
The three `legacy-*.json` files are byte-for-byte copies of the asset manifests
at `8d08aba`. They retain the previous source/derivation history. The approved
exporter seeds reserved shared-wheel atlas slots from the SHA-pinned legacy
Nightcap manifest, so installing a new manifest cannot change a future export.

The 100,000-triangle guard applies only to this explicitly identified revision;
legacy checks retain 75,000. Every compatible model must still have fewer than
65,000 split vertices. Current native driver hierarchy, clip and nine open/closed
entry-aperture rays are checked independently of the accepted digests. Optional
passenger/rear rigs are not installed or bound by this promotion.

Run `python3 tools/cortado/install-approved-review.py STAGE --check` to verify
all three candidates before mutation. Omitting `--check` copies only the six
compatible FBXs and twelve textures and updates the three asset manifests.
Run `python3 tools/cortado/review_contract.py` for installed preservation checks
and deliberately corrupt position, normal and UV negative controls.
