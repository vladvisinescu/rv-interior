# Swamp Atlas paint option C

Superseded packaging: Swamp Atlas is now the fixed paint for
[A Nomad Step-Van 3](nomad-numbered-variants-20261025.md), alongside separate
numbered A and B variants. The single-texture trial below is a historical record.

The user approved continuing with the third armored exterior concept, then
reported that the Deck was off. The new paint and a ready-to-sync exterior
snapshot are prepared locally; **this revision has not been deployed**.
The Deck retains its checksum-verified Moss + Ochre trial from `512ca20`.
No SSH retry, game launch, enabled-mod change or save edit is needed while it
is off. The prior Mac runtime-testing exclusion remains in effect.

Option C uses pale celadon sage `#9AA58C`, bottle green `#263D33`, subdued contour
ink `#77866D` and copper `#A57958`. It replaces the diagonal/curved ribbons with
a horizontal two-tone division, thin copper separator and irregular nested
contour islands on the side panels, with quiet echoes on the hood and rear
doors. No lettering is present. Copper cab-frame details are paint accents;
no new armor or hardware geometry is introduced for this option.

Reproduce with the development Python runtime containing Pillow and NumPy:

```
python3 tools/nomad-exterior/build-livery-options.py READ_ONLY_KI5_WHITE_SHELL.png --option swamp-atlas
```

Native alpha, dark glass/rubber and signal-colored pixels are preserved exactly
against the same resampled white KI5 reference used by A. The generator's
assertions check these invariants during generation. The palette, source hash
and output hash are recorded in `tools/nomad-exterior/livery-manifest.json`.

The only runtime file changed from the deployed A trial is
`common/media/textures/Vehicles/NW_ANomad_Shell.png`. The equipped solar/tool
roof, native armor, vehicle/part identity, cargo, room ownership, power behavior
and interiors remain unchanged. Original KI5 vehicle artwork remains KI5's;
upstream RV Interior attribution is retained. No publication is authorized.

Actual-model review render:
`.local/nomad-exterior-design-study-20261025/swamp-atlas/asset-front-v2.png`.
The earlier imagegen concept illustrates the direction; this render checks the
authored texture on the reference model without launching the game.

Source validation: upstream hashes, 48 Lua files, 15 translations, 16 Lua specs
and eight Python specs. The prepared Deck snapshot retains its prior interior
baseline and validates 47 Lua files, 15 translations, 15 Lua specs and seven
Python specs. In-game visual acceptance remains pending the user's Deck test.
When the Deck is available, back up and compare its current A payload before
using the normal sync script from the prepared snapshot. Fully restart the
game to load the replacement texture.
