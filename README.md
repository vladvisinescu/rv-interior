# Nomad Wheels

Nomad Wheels is a private development fork of RV Interior 1.4.14 by Maxwelt and
RobRendell, targeting the isolated Project Zomboid 42.21.0 Mac installation and
the Steam Deck's Proton installation. The displayed name is Nomad Wheels;
the mod ID is `NomadWheels` and the installation folder remains `RVInteriorRepair`.
Repository: https://github.com/vladvisinescu/rv-interior (private).

This is a private development preview. Native Mac checks cover school-bus and
Step-Van entry/return, power, save/reload inside, and existing-save map setup.
The original compiled maps have been converted using the bundled game converter
with full edge coverage. See docs/validation.md for tested scope and remaining
checks. Keep the preview disabled unless explicitly testing it. Do not enable
the original RV Interior alongside it:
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
  `NomadWheels` separates selection from the original mod.
- `scripts/`: local validation and guarded preview deployment.
- `tests/`: focused host regression checks as repairs are implemented.
- `docs/`: compatibility investigation, validation scope and handoff notes.
- `art/`: consolidated historical artwork and original acquisition archives;
  see [artwork index](art/README.md) and the
  [verified consolidation record](docs/development-consolidation-20261031.md).
  Current hash-pinned editable masters under `.local/` retain their paths.

The full vanilla addon is preserved under `upstream/` and is not packaged as an
active addon. The repair includes the vanilla Chevalier Step Van family with its
original room pool and unlocked rear-door entry; see
docs/chevalier-stepvan-20261023.md for verification limits.
The initial import preserved Lua, maps and assets unchanged; subsequent
repair commits are documented in docs/compatibility.md. A B42 folder structure alone does not convert old map data or verify
engine APIs.

## Development loop

### Fresh-world slim package

The optional `RVInteriorRepairSlim` build removes boat interiors and replaces
24 themed cargo designs with same-size empty shells. Ordinary living layouts,
fixed homes and registered vehicle aliases remain. It has a separate selection
ID and is for new worlds only; enable only one RV Interior version.

See [the slim build and remaining asset inventory](docs/slim-build-20261106.md)
for the verified package, build commands, exact scope and native acceptance limits.
The regular preview-sync script continues deploying the full repair payload.

The newer [shared empty-room variant](docs/shared-empty-pools-20261106.md) gives
six repeated footprints 25 shared, independently owned empty rooms each. It
preserves furnished/fixed homes, has the separate ID `RVInteriorRepairSlimShared`,
and also requires a new world. The measured extra saving is about 74 KiB;
substantial map-footprint reduction still requires background/cell work.

### Full repair preview

The six Cortados are in [a separate Build 42 mod](packages/Cortado/README.md).
Enable RV Interior Repair alongside Cortado to add its walkable interiors.

Run `./scripts/validate.sh`, then `./scripts/sync-previews.sh` to synchronize
only `common/` and `42/` to the isolated Mac sandbox and the Steam Deck. Both
copies are checksum verified. Deployment scripts never enable the mod, modify
saved worlds, or launch the game. Individual destinations can be selected with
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

Both GMC vans, three enclosed F700 trucks and six Campers! trailers now have
exact optional registrations and passed isolated Mac round trips. See
docs/ki5-expansion-20261021.md for entry rules and coverage. The follow-up review
and proposed local co-op/multiplayer checks are in docs/review-20261021.md.
