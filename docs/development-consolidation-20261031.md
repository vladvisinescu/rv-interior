# Development consolidation and exact cleanup — 31 October 2026

Subsequent user-authorized removal of obsolete exports and repeated payload
copies is recorded in [the follow-up cleanup](export-cleanup-20261031.md).
Its explicit deletion receipt supersedes this earlier inventory's presence
claims for those files; source-art content preservation remains verified.

User authorized the previously reviewed consolidation and exact cleanup list,
preserving all source artwork and approved models, verifying copies before
removing originals, and excluding game files and saves.

## Relocated material

Paths below are relative to `/Users/visinescu` in the first column and this
repository in the second. The temporary helper is the sole absolute exception.

| Original path | Repository destination |
| --- | --- |
| `Documents/Codex/2026-10-25/clark-cortez-study/` | `art/history/cortado/clark-cortez-study/` |
| `.codex/visualizations/2026/10/25/01a17561-6f80-7a51-a36f-c83d1aad6f7d/roof-rack-study/` | `art/history/cortado/roof-rack-study/` |
| `.codex/visualizations/2026/10/25/01a174fa-83cf-7342-9f7f-42a55667e6d0/monster-rv-sketch-v1/` | `art/history/nomad/monster-rv-sketch-v1/` |
| `.codex/visualizations/2026/10/24/01a16fc8-15e3-7040-aec6-637b2c8d3088/` | `docs/catalogs/interiors/` |
| `.codex/visualizations/2026/10/29/01a18909-a1da-7e73-8b62-f0c976ab4e66/nomad-icons-actual-size.html` | `docs/catalogs/menu-icons/nomad-icons-actual-size.html` |
| `Downloads/volkswagen-t2-campervan.zip` | `art/acquired/vw-t2/volkswagen-t2-campervan.zip` |
| `Downloads/electrical-boxes.zip` | `art/acquired/electrical-boxes/electrical-boxes.zip` |
| `/private/tmp/build_cortado_review_exporter.py` | Already absent at execution; no copy or deletion performed |

116 files (186,298,194 bytes) were copied without overwriting destinations.
Source and destination inventories, byte lengths and SHA-256 hashes were
compared after copying and rechecked immediately before original removal.
Every available original was then removed, and the destination checked again.
See [copy inventory](evidence/development-consolidation-20261031/copies.json)
and [removal receipts](evidence/development-consolidation-20261031/originals-removed.json).

Background Blender 5.1.2 opened all 21 relocated `.blend`/`.blend1` files with
script execution disabled, without saving scenes or controlling live Blender.
No unpacked image, library, font, sound, movie clip, volume or cache-file
reference pointed into any removed original tree. Nine historical scenes have
an already-missing `Generator` image path and a separate packed generator study
texture; these records were preserved unchanged, not repaired or re-approved.
See [dependency inspection](evidence/development-consolidation-20261031/blender-dependencies.json).
The initial sandboxed Blender startup crashed; the background inspection then
passed outside the sandbox. No Blender source was saved by either attempt.

## Exact cleanup

Only the 24 repository-local `payload-before/` directories listed in
[the allowlist](evidence/development-consolidation-20261031/cleanup-allowlist.json)
and its seven named Python cache directories are deletion targets. Snapshot
roots were checked to contain only this mod's `common/` and `42/` backups,
without source-art formats. Cache roots were checked to contain only `.pyc`.
Per-target inventories were rechecked immediately before removal; new files
or changed contents abort the operation. No entire runtime/session directory
is deleted. Logs, session/cleanup manifests, preferences, save backups and all
non-allowlisted files remain.

Snapshots contain 13,425 files / 3,020,596,858 logical bytes. Cache quantities
are recorded from execution-time inventories, rather than the earlier audit.
Actual completed removals are in
[the cleanup receipt](evidence/development-consolidation-20261031/cleanup-completed.json).
Logical bytes do not guarantee the same physical free-space increase on APFS.

All 161 pre-existing Blender sources/backups, glTF and SVG source files are
hash-recorded in [protected artwork](evidence/development-consolidation-20261031/protected-artwork.json).
The retained-file baseline covers 14,725 files, excluding exact cleanup targets
and `.git/`. Final verification checks every retained file except the explicitly
edited README, shared handoff and catalogue output path. Current `.local/`
sources and their resource/export paths remain intact. No broad duplicate
deletion or Git garbage collection is performed.

## Path maintenance and boundaries

The active interior catalogue builder now writes to `docs/catalogs/interiors/`
instead of recreating its former external visualization directory. README and
the shared handoff point here. Historical evidence and archived builders retain
their original text and hashes; use this index to resolve former paths.

Other projects, website application code and personal journals stay with their
owners. No game installation, Workshop download, deployed mod copy, preference
file or save is modified. No game is launched and no payload deployment runs.
Current approved artwork is preserved; this work adds no gameplay acceptance.

## Validation

Final retained-file and relocation checks are recorded in
[verification.json](evidence/development-consolidation-20261031/verification.json).
Repository host validation runs separately; see the session completion details
below. Raw full-file baseline/deletion inventories and the single-session
execution scripts remain under ignored `.local/consolidation-20261031/`.

### Completion

- Removed exactly 31 allowlisted directories: 3,020,596,858 snapshot bytes and
  2,834,832 Python-cache bytes, totaling 3,023,431,690 bytes (2.82 GiB).
- Verified 14,722 retained pre-existing files byte-for-byte; the only three
  intentional existing-file edits are listed above. All 161 protected source
  artwork files and all 116 relocated files retain their original bytes.
- `PYTHONDONTWRITEBYTECODE=1 ./scripts/validate.sh` passed: upstream hashes,
  52 Lua files, 16 translation tables, 28 Lua and 29 Python host specs.
- Catalogue-builder Python syntax and `git diff --check` passed. The catalogue
  was not regenerated, preserving its archived HTML copies exactly.
- `art/.gitattributes` disables line-ending normalization for archived source
  and original acquisitions. Historical scripts retain their original trailing
  blank lines, with the corresponding archive-only whitespace exception.
- Native gameplay acceptance and deployment are unchanged; neither is needed
  for this source/document consolidation.
