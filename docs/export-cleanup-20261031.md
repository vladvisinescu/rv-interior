# Obsolete export and snapshot cleanup — 31 October 2026

The user explicitly requested removal of old export stages and repeated payload
copies without retaining every historical backup. Source artwork, approved
models, useful evidence, game files and saves were protected.

## Result

Deleted 6,735 files / 2,656,555,128 logical bytes (2.47 GiB):

| Category | Files | Logical bytes |
| --- | ---: | ---: |
| Old full-project and mod-payload snapshots | 4,907 | 1,012,735,065 |
| Superseded Cortado exports and ZIP packages | 313 | 435,499,525 |
| Superseded generated stages | 1,305 | 342,589,731 |
| Superseded T2 model/atlas exports | 205 | 300,480,377 |
| Byte-identical intermediate Blender copies | 5 | 565,250,430 |

Allocated `.local/` size reported by `du -sk` fell from 8.33 GiB to about
5.85 GiB. No replacement backup of deleted exports was made. APFS allocation
and logical file sizes are separate measurements.

## Exact scope

All deletions were individual files under this repository's ignored `.local/`.
The complete path, size, SHA-256 and reason allowlist is retained in compressed
[deleted-files.json.gz](evidence/export-cleanup-20261031/deleted-files.json.gz).
The human-readable categories and explicit stage roots are in
[scope.json](evidence/export-cleanup-20261031/scope.json).

Old full snapshots removed: `nomad-exterior/deploy-4ce55a6`,
`nomad-exterior/runtime-source`, `nomad-exterior-design-study-20261025/deck-trial`,
its `numbered/deck-trial` and `swamp-atlas/deck-trial`,
`cortado-shading-v4/review-snapshot`, and `interior-pruning-20261025/baseline`.
These were stale copies inside `.local/`, not deployed mods or installed games.

Superseded Cortado approved-audit/concealed/detail/detail-v2/clean-seam generated
models, textures, raw reference data and old delivery ZIPs were removed.
Earlier roof/contact/door pilots, old Nomad payload/room stages and T2 v1–v6
model/atlas export directories were selectively pruned. Compact stage manifests,
verification certificates and logs remain; canonical `docs/evidence/`, useful
screenshots, authoring scripts, source masters and original acquisitions remain.

Historical commands targeting those obsolete outputs now require regeneration.
Earlier audit manifests intentionally refer to files removed by this later
authorized cleanup; this receipt supersedes their current-presence claims.

## Source and current pipeline protection

Background Blender 5.1.2 opened all 177 `.blend`/backup scenes with scripts
disabled, inspected image/library/font/sound/movie/volume/cache references, and
saved none. Existing unpacked resources were excluded from deletion. The
scene report remains locally at
`.local/export-cleanup-20261031/art-dependencies.json`.

Before deletion, 182 source-format files represented 172 distinct SHA-256
contents. After deletion, 177 source-format files still preserve all 172
distinct contents. Only five byte-identical generated Blender copies were
removed; the exact removed-to-retained mapping and all retained source hashes
are in [source-preservation.json](evidence/export-cleanup-20261031/source-preservation.json).
Approved/current sources retain their existing paths. No unique `.blend`,
backup scene, glTF, SVG or other authoring source was deleted.

Current Cortado six-variant export/armour predecessor inputs and bodywork
parts-v3 remain. Nomad rig-v2/self-contact inputs, bodywork payload-v8,
integrated payload-v4, guards-v1 and room stage-v5 remain. T2 R2 delivery,
original source/resources and approved v13 masters remain. These older-looking
stage inputs are still used by current build/verification tools.

Every deletion candidate was hash-checked immediately before removal; retained
representatives were checked before identical-source copies were removed.
8,122 other existing files were then verified byte-identical before the follow-up
documentation edits. All unpacked source resources remained present.
See [completed.json](evidence/export-cleanup-20261031/completed.json).

No path outside this repository was a deletion candidate. Canonical `common/`,
`42/`, `upstream/`, installed games, deployed previews, preferences and saves
were not modified. No game was launched and no deployment ran.

## Validation

`PYTHONDONTWRITEBYTECODE=1 ./scripts/validate.sh` passed after cleanup: upstream
hashes, 52 Lua files, 16 translation tables, 28 Lua and 29 Python host specs.
`git diff --check` passed. A separate final hash check confirmed all 1,283
canonical payload, upstream, tool and archived-art files were unchanged, and
all 6,735 allowlisted deletion paths were absent.

Full retained-file baseline and the one-session cleanup script are
local under `.local/export-cleanup-20261031/`; these contain inventories, not
backups of removed data. This work does not change native gameplay acceptance.
