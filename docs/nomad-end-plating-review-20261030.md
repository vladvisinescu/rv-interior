# Nomad front/rear lower plating review — 30 October 2026

User requested front/rear plating matching the flanks, retaining visible lights
and fittings above it. Follow-up authorizes Blender work if RAM permits, no game
focus, and eventual Deck sync; user explicitly wants a rendered preview and
confirmation first. **Current stage: visual review, awaiting user confirmation.**
No game was launched and no runtime asset or Deck file changed.

Source: preserved all-eight windshield-guard review-v3 gallery, SHA-256
`7555890e1e6478de81dc5e2497393608cd3fd08b024b8dd386e578f7fbe89c1c`.
Current native baseline remains the integrated delivery in
[motorhome-handoff.md](motorhome-handoff.md); the gallery is the editable visual
source, not a replacement for the integrated native part pipeline.

Saved review:
`.local/nomad-end-plating-20261030/review-v1/Nomad_End_Plating_Review.blend`.
Builder: `tools/motorhome/add-end-plating-review.py`.
Renders/manifest: `.local/nomad-end-plating-20261030/review-v1/`.
The saved review is open in live Blender; prior T2 wallpaper was clean and idle
before switching and remains unchanged on disk.

Four armored compact/larger × Ivory/Forest variants receive front sheet,
fixed rear cheeks, a separate rear-door sheet, short corner returns and zinc
hex fasteners. Existing graphite-steel material is reused. Front has physical
openings for grille/lights; lower rear ladder feet have relief openings. Door
sheet/fasteners follow the existing rear hinge. Four civilian variants and all
6,701 pre-existing objects retain geometry/material slots/parent links/local poses.
Each variant adds 1,252 raw triangles; evaluated/native costs remain pending.

Passed: pinned-source hash before/after, original-object signature, closed
manifold new meshes, nondegenerate faces, door parenting, actual Blender build
and four Workbench renders. These are rendered Blender previews, not in-game
screenshots. Full door sweeps, independent source/export comparison, actual
bundled import, lamp/mask ownership and native limits still require verification
before promotion. There is no new collision/protection mechanic.

Rebuild in a new output directory:

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background \
  .local/motorhome-windshield-bars-20261027/review-v3/Nomad_All_Eight_Windshield_Bars.blend \
  --threads 2 --python-exit-code 1 \
  --python tools/motorhome/add-end-plating-review.py -- .local/nomad-end-plating-fresh
```

Next after user visual confirmation: refine as requested, verify fit/door sweeps,
export through the integrated assembly pipeline, check actual native importer and
host contracts, then checksum sync the authorized payload to Deck. Keep game
focus/testing excluded for this request and preserve enabled lists/saves.

Repository validation passed: upstream hashes, 52 Lua files, 16 translation
tables, 28 Lua and 29 Python host specs. Builder syntax and `git diff --check`
also pass. Log: `.local/nomad-end-plating-20261030/host-validation.txt`.
