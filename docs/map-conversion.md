# Native map conversion

The user approved a development-only Java launcher on 2026-10-20. The shipped
mod remains Lua plus native PZ assets. Nothing under tools/ or ignored .local/
is copied to the Mac/Deck runtime mod directories.

`tools/RVMapConvert.java` invokes the stages of `zombie.pot.POT` from the
isolated game's own projectzomboid.jar. It initializes the game's two random
sources and redirects the converter's cache to its private development folder.
The helper refuses an existing output directory and never writes to upstream/,
the Workshop download, the game installation or saved worlds.

The game bundles a Java 25 runtime but no compiler. The conversion script uses
Eclipse ECJ 3.44.0 from Maven Central, pinned by SHA-256. The compiler and generated
classes stay in ignored .local/. No JDK is installed system-wide.

Run from this project:

```
python3 scripts/convert-map.py
```

This generates and verifies a new output under .local/ without changing the
working map. Add `--install` to replace this project's working map only after
verification; its previous map remains in the conversion run folder. The
isolated game bundle can be supplied with `--game`; the archive fingerprint
must match the verified 42.21.0 snapshot because the wrapper uses internal APIs.

The 40 original B41 cells produced 88 B42 cells. The stock 42.21 entry point
initially produced only 60: it stopped at the last source cell's origin and
omitted tiles along the far edges. The helper extends POT's iteration bounds by
one original cell before running its native header, lotpack and chunkdata stages.
Source lookup is unchanged, so the extra empty border is harmless. The script
independently checks that every tile extent of all 40 source cells is covered. Header and lotpack magic,
versions and matching chunkdata triplets were verified. Two independent runs
produced identical hashes. docs/map-conversion.json records the exact output
inventory, file hashes and the source game archive fingerprint. Normal host
validation verifies that inventory and rejects Java artifacts in common/ or 42/.

The original map.info and Lua world coordinates are retained. Native conversion
repartitions world tiles into B42 cells; it does not require rescaling the
vehicle entry coordinates. Room geometry, custom sprites and gameplay still
require native validation; binary header checks alone cannot certify them.
