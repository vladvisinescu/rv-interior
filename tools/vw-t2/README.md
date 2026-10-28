# Offline VW T2 art tools

These tools stage a **separate vehicle project**, not the RVInteriorRepair payload.
No game install, runtime export, preview sync or launch is performed. Read the
[T2 handoff](../../docs/vw-t2-development-handoff-20261028.md) and the shared
[vehicle development lessons](../../docs/cortado-development-handoff.md).

Preserve the user-provided ZIP and its acquisition manifest. `source/` below is
the safely extracted directory containing `source/VWvan.fbx` and `textures/`.
Original TheoClarke geometry/textures are CC BY 4.0; acquired Poly Haven assets
are CC0. Hardware added by the review builder is original adaptation geometry.

Use fresh paths for every import/build. Do not rebuild over manual Blender edits.
Example commands from the repository root:

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup \
  --disable-autoexec --threads 4 --python-exit-code 1 \
  --python tools/vw-t2/import-source.py -- \
  .local/vw-t2-20261028/source .local/vw-t2-20261028/source-review-new

python3 tools/vw-t2/fetch-props.py .local/vw-t2-20261028/assets-v1

/Applications/Blender.app/Contents/MacOS/Blender --background \
  .local/vw-t2-20261028/source-review-new/T2_Source_Review.blend \
  --disable-autoexec --threads 4 --python-exit-code 1 \
  --python tools/vw-t2/build-survival-review.py -- \
  .local/vw-t2-20261028/assets-v1 .local/vw-t2-20261028/survival-review-new

/Applications/Blender.app/Contents/MacOS/Blender --background \
  .local/vw-t2-20261028/survival-review-new/T2_Survival_Review.blend \
  --disable-autoexec --threads 4 --python-exit-code 1 \
  --python tools/vw-t2/check-review.py -- \
  .local/vw-t2-20261028/source-review-new/T2_Source_Review.blend \
  .local/vw-t2-20261028/survival-review-new/source-checks.json
```

The download tool can resume: existing asset bytes must still match the official
MD5. The importer and builder refuse an existing output directory; the checker
refuses an existing report. Maps and Blender files are packed/local, outside
shipping `common/` and `42/`. Any copied tools still need this T2's own axes,
mesh inventory, renderer masks and eventual native acceptance.
