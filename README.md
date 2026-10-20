# RV Interior Repair

Private repair project for RV Interior 1.4.14, targeting the isolated Project
Zomboid 42.21.0 Mac installation and the Steam Deck's Proton installation.
Repository: https://github.com/vladvisinescu/rv-interior (private).

This is a development baseline, not a working B42 release. A native smoke test
confirmed that B42 rejects the original interior map format. The working maps
have now been converted using the bundled game converter, with full edge coverage.
Native gameplay checks are in progress. See docs/native-20261020.md for the observed results. Keep the preview disabled until explicitly testing it in a
new, disposable world. Do not enable the original RV Interior alongside it:
upstream runtime globals, map name, tile definition and persistence names are
still shared. Existing saves require explicit preparation and a verified full
backup; enabling the mod alone does not select its interior map. The requested
private Deck trial and its repair are documented in docs/existing-save-20261021.md.

Unlike Camper Van UI, this separate project intentionally preserves RV
Interior's walkable mapped rooms and teleportation. It does not depend on
Camper Van UI, Zom-Boy, KnoxDeck, or NeatUI. Preserve the original design first;
redesigns and integrations require a separate decision.

## Source and layout

- `upstream/`: untouched Workshop snapshot, original metadata and optional
  vanilla addon, plus a SHA-256 inventory. Never edit this reference tree.
- `common/media/`: working copy of the original main payload.
- `42/`: B42 development metadata and original poster/icon; mod ID
  `RVInteriorRepair` separates selection from the original mod.
- `scripts/`: local validation and guarded preview deployment.
- `tests/`: focused host regression checks as repairs are implemented.
- `docs/`: compatibility investigation, validation scope and handoff notes.

The vanilla addon is preserved under `upstream/` but is not yet packaged as an
active addon. The initial import preserved Lua, maps and assets unchanged; subsequent
repair commits are documented in docs/compatibility.md. A B42 folder structure alone does not convert old map data or verify
engine APIs.

## Development loop

Run `./scripts/validate.sh`, then `./scripts/sync-previews.sh` to synchronize
only `common/` and `42/` to the isolated Mac sandbox and the Steam Deck. Both
copies are checksum verified. The scripts never enable the mod, modify saved
worlds, or launch the game. Individual destinations can be selected with
`--mac` or `--deck`; `scripts/deploy-steamdeck.sh` selects the Deck.

Commit and push validated iterations to private `origin/main`; report any
failed validation, sync or push. Runtime tests remain separate from host Lua
checks. Read `AGENTS.md`, `UPSTREAM.md`, and `docs/compatibility.md` before work.


Native single-player checkpoint (2026-10-20, isolated Build 42.21.0): the supported
school bus can enter its converted room, save/reload inside and return. Native room
lighting and controlled battery accounting work; two buses receive separate rooms.
This remains a development preview, with water, controller, towing/recovery and
multiplayer checks outstanding. See docs/native-20261020.md for exact scope.


KI5 '85 Chevrolet Step-Van support now covers standard, 26 Expanded identities
and SWAT. Standard/Library/SWAT were tested on the isolated Mac. Use the unlocked
rear-door V menu; this retains RV Interior's existing rear-entry rule. See
docs/installed-ki5-20261020.md for tested scope and other installed KI5 candidates.

Existing-save protection now rejects entry before teleporting when the interior
map is absent. The offline setup tool changes only the saved map chain after a
verified full backup. Fresh generator creation, energy-preserving recreation,
entry, save/reload inside and return passed in the isolated Mac game; see
docs/existing-save-20261021.md. Deck and multiplayer results remain separate.
