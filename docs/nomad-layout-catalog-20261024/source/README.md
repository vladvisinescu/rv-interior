# Research generator

Run from this repository using a development Python with Pillow:

```sh
/Users/visinescu/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 docs/nomad-layout-catalog-20261024/source/rebuild.py
```

It reads original/current maps, installed binary tile definitions and registration Lua, then writes this catalogue only. It does not run gameplay tests, deploy, change a save, modify the Git index, or commit. The host registration recorder uses `/opt/homebrew/bin/lua`. The map reader imports only the read functions in `scripts/curate-semi-interiors.py`; its curation entry point never runs. Native binary property extraction does not start Java or the game.

`layout-ids.json` preserves image reference numbers. Keep it when refreshing. The rebuild checks custom JSON against all 25 compiled copies, exact original footprint coverage, curation counts, source links and upstream hashes, then removes only its three named intermediate data files. `verification.json` and `source-snapshot.json` preserve the resulting evidence. The hand-written recommendations and methodology are not overwritten.

The inline view source is `inline-template.html`; `fill_inline.py` injects the checked catalogue data. `browser-check.cjs` documents the separate headless browser check; it uses a disposable profile and the local preview at `/private/tmp/nomad-inline-preview.html`. It is not run by the research rebuild. No development dependency ships in the gameplay payload.

`contrast-check.cjs` verifies all 143 diagrams in both light and dark mode with deliberately incorrect host foreground tokens, checks opaque cells and text contrast, and checks a dark host overriding a light OS preference. The catalogue uses native Canvas/CanvasText pairs so host text tokens cannot turn labels black on black.
