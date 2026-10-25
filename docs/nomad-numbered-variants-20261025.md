# Three numbered, independently spawnable Nomad paints

The user requested every A/B/C paint as a separate vehicle, with the same display
name and a number at the end for easy searching in the vehicle spawn list.

| Spawn-list display name | Vehicle script | Fixed paint |
| --- | --- | --- |
| A Nomad Step-Van 1 | Base.ANomadStepVan | A — Moss + Ochre |
| A Nomad Step-Van 2 | Base.ANomadStepVan2 | B — Pine + Verdigris |
| A Nomad Step-Van 3 | Base.ANomadStepVan3 | C — Swamp Atlas |

Number 1 retains the original `Base.ANomadStepVan` identity and its deployed
Moss + Ochre appearance. The existing van is not converted into a different
vehicle script, and its saved room/cargo/ownership data is not migrated. Its
display name alone gains the `1` suffix. The locally prepared Swamp Atlas trial
is now number 3 instead of a replacement skin for the original vehicle.

Each script gets exactly one fixed skin, so these are three independently
selectable spawner entries rather than randomized skins. All inherit the same
original KI5/Complete Repair templates, native armor/parts/installation rules,
uncovered rack and visual solar/tool roof. No parts are force-installed by this
change. Each aliases the same furnished Complete Repair 3x8 room pool with
rear-entry access; each physical vehicle retains its own durable ownership.
Solar, battery enclosure and roof gadgets remain visual-only.

All three enabled placeholders are populated on boot only when the optional
KI5 Complete Repair definition exists. Without the pack, every present
placeholder is disabled. A missing placeholder does not block the others;
repeated boot callbacks do not duplicate any completed script.

Generate all three native 1024x1024 skins from the read-only KI5 white shell:

```
python3 tools/nomad-exterior/build-livery-options.py READ_ONLY_KI5_WHITE_SHELL.png --all
```

The builder also accepts one `--option`; its default destination is that
option's own texture and manifest, preventing accidental replacement of another
paint. All three preserve native alpha, protected glass/rubber and signal
colors. The two additional skins are checked in under `common/media/textures/`
with separate provenance/checksum manifests; no external runtime dependency is
added. Original KI5 artwork and Maxwelt/RobRendell upstream attribution remain
unchanged, and publication remains unauthorized.

Host checks exercise the distinct fixed skin for each script, optional-pack and
partial-placeholder handling, repeated boot, numbered translations, texture
checksums/format, and three real server allocation requests that receive distinct
owned rooms in the shared canonical pool. Re-entry preserves the first room and
cargo. Full validation remains separate from native in-game registration,
spawning, visual/reload and multiplayer verification, which are pending.

The Deck was last reported off. Its installed A trial remains unchanged. A
numbered-variant snapshot is prepared on that exact deployed baseline, excluding
the separately pending broader pruning; the runtime difference is limited to
the two new skins, three-script boot/definition/names and interior aliases.
No save or enabled-mod list changes are needed. The standard isolated Mac preview
is checksum-synced, remains disabled in its default list, and no game was
launched. Source validation passes 48 Lua files, 15 translations, 16 Lua specs
and eight Python specs. The prepared Deck snapshot validates its older baseline
separately and waits until the Deck is back on. Both require a full game restart
before native spawn-list review.

Prepared snapshot:
`.local/nomad-exterior-design-study-20261025/numbered/deck-trial/`.
Its `scope.json` sibling records the exact six runtime differences from the
installed A baseline. Before Deck sync, back up and compare the currently
installed payload against `numbered/expected-deck-before.json`; then run this
snapshot's `scripts/sync-previews.sh --deck`. This avoids deploying unrelated
interior pruning from current main. No new native in-game result is claimed.
