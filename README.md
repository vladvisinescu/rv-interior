# Nomad Wheels

**Build 42.23 rewrite in progress.** See [standalone](standalone/README.md)
for the isolated candidate and its tests. The root payload and preview
instructions below belong to the existing private fork. Do not deploy them
as the rewrite.

## Existing fork

Nomad Wheels is a private development fork of RV Interior 1.4.14 by Maxwelt and
RobRendell, targeting the isolated Project Zomboid 42.21.0 Mac installation and
the Steam Deck's Proton installation. The displayed name is Nomad Wheels;
the mod ID is `NomadWheels` and the installation folder remains `RVInteriorRepair`.
Repository: https://github.com/vladvisinescu/rv-interior (private).

This is a private development preview for fresh worlds. Enable Nomad Wheels
before creating the world. The map folder is `vehicle_interior_basements`
(Nomad Wheels Interiors). For a dedicated server, put
`vehicle_interior_basements;Muldraugh, KY` in the map list.
Enable only one RV Interior version. The earlier static-map builds and their
save setup are documented in docs/existing-save-20261021.md.

Unlike Camper Van UI, this separate project intentionally preserves RV
Interior's walkable mapped rooms and teleportation. It does not depend on
Camper Van UI, Zom-Boy, KnoxDeck, or NeatUI. Preserve the original design first;
redesigns and integrations require a separate decision.

## Source and layout

- `upstream/`: untouched Workshop snapshot, original metadata and optional
  vanilla addon, plus a SHA-256 inventory. Never edit this reference tree.
- `common/media/`: working payload, including the generated basement assets.
- `42/`: B42 development metadata and original poster/icon; mod ID
  `NomadWheels` separates selection from the original mod.
- `tools/static-map/`: converted and curated map sources used to build the
  basement assets. They sit outside the install payload.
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

The optional static-map `RVInteriorRepairSlim` build removes boat interiors and replaces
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

Run `python3 scripts/build-basements.py` after editing the static map sources,
room allocation policy or vehicle pool registration. The generator preserves
the curated room slots and stamps native building templates below their original
map coordinates. The repository validator checks the generated payload.

The install payload (`common/` and `42/`) is 7.30 MB, down from 78.74 MB.
The isolated Build 42.21.0 server created all 924 usable room placements across
37 pools from 126 templates. Native checks sampled entries and generator pads
in all pools and checked the second deck and the 13-tile semi aisle. A Step Van
completed rear entry, battery lighting, return, re-entry, and cargo and power
verification after a full Solo restart.
[Native results](docs/evidence/basement-catalogue-20261109/native.txt) and
[in-game screenshot](docs/evidence/basement-catalogue-20261109/step-van.png).

The six Cortados and their bodywork manual are in
[a separate Build 42 mod](packages/Cortado/README.md).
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

The basement build checks the new map chain before opening a room. The offline
save setup tool in docs/existing-save-20261021.md applies to the historical
static-map build.

Both GMC vans, three enclosed F700 trucks and six Campers! trailers now have
exact optional registrations and passed isolated Mac round trips. See
docs/ki5-expansion-20261021.md for entry rules and coverage. The follow-up review
and proposed local co-op/multiplayer checks are in docs/review-20261021.md.
