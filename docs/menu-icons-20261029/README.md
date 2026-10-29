# Nomad Wheels menu icons — 2026-10-29

The user approved this family and requested final menu integration using the
original large artwork, with particular care to preserve the doors. Eight
transparent runtime textures now ship in `common/media/textures/`; active and
unavailable entry retain their existing texture paths. Exit, the admin parent
and its four actions use native `iconTexture` fields. Labels, callbacks, access
rules, other menu entries and reset confirmation are unchanged.

The sheet below is the approved AI-generated master, not an in-game screenshot.
No new artwork was generated for production. Unrelated ladder work is untouched.

![First icon concept](nomad-wheels-menu-icons-concept-v1.png)

## Initial source audit (before this replacement)

`common/media/lua/client/rvInteriorClient.lua` uses two bundled 64×64 PNGs:

- `common/media/textures/rvInteriorEnter.png`, active entry.
- `common/media/textures/rvInteriorEnterGrey.png`, unavailable entry.

At the initial audit, both were byte-identical to the corresponding files under
`upstream/RV_Interior/media/textures/`. Their SHA-256 digests are respectively
`4cd58f12a03628fb7710fb16284c52cf176c241c25b371c494315aac33ba3065`
and `ccff8abab64193ed117394780df0e46d81362b47f7868d9196126466516722ae`.
They therefore come directly from the imported RV Interior 1.4.14 payload.
The individual icon artist or any earlier source is not identified by these
files. Preserve the upstream attribution described in `UPSTREAM.md`.

The original exit context option had no texture. The admin parent and its four
action entries in `rvInteriorClientAdminMenu.lua` also had no textures. Admin
informational rows and modal Apply/Cancel controls need no additional icons.

## Shipped family

| Action | Motif | Runtime target |
| --- | --- | --- |
| Enter interior | Open door, green inward arrow | Existing active radial texture |
| Entry unavailable | Grey matching door/arrow, diagonal slash | Existing unavailable radial texture |
| Exit interior | Matching door, amber outward arrow | Exit context option |
| Interior tools | Door and spanner | Admin submenu parent |
| Room number | Numbered key tag | Get assigned room number |
| Teleport to room | Door and location pin | Admin teleport option |
| Assign room | Numbered tag and pencil | Manual room assignment |
| Reset assignment | Numbered tag and reset arrow | Existing reset option |

The sheet's captions are review labels, not proposed translation changes.
Arrows distinguish entry and exit without relying on colour. Key tags connect
the related admin actions visually. Warm ivory, muted green and amber suit a
dark menu; heavy outlines and restrained shading aim to keep shapes readable.

## Production export and source preservation

The user's later instruction supersedes the initial proposal to simplify or
redraw context-menu forms: crop and resize the original artwork directly.
`tools/menu-icons/export.py` pins the approved board's SHA-256, extracts each
whole symbol, and changes only alpha while removing its connected exterior
charcoal backdrop. Enclosed dark door openings/windows and black contours stay
opaque. Every extracted master retains the source RGB values byte-for-byte,
including its transparent texels. Masters are saved under `masters/`.

Each shipping PNG is 64×64 RGBA8, fitted proportionally with two pixels of clear
padding on its long side. Lanczos is a resampling filter that downsizes the
existing pixels; it does not invent a new door. Filtering uses premultiplied
alpha (colour weighted by opacity) to prevent dark background fringes. The game
then scales the same textures to its context-menu icon boxes. There is no
separate reimagined small-icon family.

Rebuild with a development Python containing Pillow:
`python3 tools/menu-icons/export.py --install`. Pillow never ships with the mod.
The manifest `textures.json` records source boxes, master bounds and hashes for
all eight exported PNGs.

![Final exports: 64px, 29px, 19px and enlarged door pixels](final-textures-preview.png)

This is an offline contact sheet of the actual PNGs, not a native game capture.

The read-only installed B42 `ISContextMenu.lua` confirms returned option tables
support `iconTexture` and render through `drawTextureScaledAspect` in
`renderOptionTextureOrColor`. Exit/admin icons therefore use the game's native
UI, without a UI-library or another-mod dependency.

The offline contact sheet was inspected at 64px, 29px and 19px and at 3× pixel
magnification. Native Mac menu appearance and Deck/controller acceptance remain
separate checks; no game was launched or save changed during this iteration.

Focused regressions exercise the registered menus and their real callback
arguments, exit eligibility, admin gating, retention of unrelated options and
reset confirmation. The independent asset check decodes the original RGB board
and RGBA masters without Pillow, compares every master RGB pixel to its exact
source crop, probes the door interior/window, and verifies runtime alpha edges,
padding, dimensions and hashes. Host checks do not certify runtime rendering.

## Validation and deployment result

`./scripts/sync-previews.sh` completed successfully on 2026-10-29. Its full
validator verified immutable upstream hashes, parsed 52 Lua files and 16
translation tables, and passed 28 Lua plus 29 Python host specs. Both `common/`
and `42/` were copied and checksum-verified at the established isolated Mac and
Steam Deck Proton destinations. The Deck game-closed preflight passed.

Enabled lists were unchanged: Mac preview remains disabled; the Deck preview
was already enabled. No game, gameplay save, Workshop payload or unrelated
project was changed. Native visual/controller verification remains pending.

## Generation record

Created with the built-in image generation tool. The exact prompt is saved in
`prompt.txt`. The saved board is 1536×1024 RGB and intentionally includes its
presentation background. Production uses deterministic extraction and resizing
only, following the user's explicit approval and preservation instruction.
