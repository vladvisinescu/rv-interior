# Nomad Wheels menu icon concepts — 2026-10-29

First visual proposal for review. The sheet is AI-generated concept artwork,
not an in-game screenshot or a production texture atlas. No runtime icons or
menu behavior have been replaced. Unrelated ladder-preview work is untouched.

![First icon concept](nomad-wheels-menu-icons-concept-v1.png)

## Current icon provenance

`common/media/lua/client/rvInteriorClient.lua` uses two bundled 64×64 PNGs:

- `common/media/textures/rvInteriorEnter.png`, active entry.
- `common/media/textures/rvInteriorEnterGrey.png`, unavailable entry.

Both are byte-identical to the corresponding immutable files under
`upstream/RV_Interior/media/textures/`. Their SHA-256 digests are respectively
`4cd58f12a03628fb7710fb16284c52cf176c241c25b371c494315aac33ba3065`
and `ccff8abab64193ed117394780df0e46d81362b47f7868d9196126466516722ae`.
They therefore come directly from the imported RV Interior 1.4.14 payload.
The individual icon artist or any earlier source is not identified by these
files. Preserve the upstream attribution described in `UPSTREAM.md`.

The exit context option currently has no texture. The admin parent and its four
action entries in `rvInteriorClientAdminMenu.lua` also have no textures. Admin
informational rows and modal Apply/Cancel controls need no additional icons.

## Proposed family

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

## Production follow-up after visual review

Export separate transparent PNG assets with consistent optical size (how large
the visible symbol appears), centering and padding. Target the existing 64×64
radial footprint, then prepare simplified context-menu forms at the installed
game's actual display sizes. Do not treat the large sheet as proof of small-size
readability or crop it directly into release assets.

The read-only installed B42 `ISContextMenu.lua` confirms returned option tables
support `iconTexture` and render through `drawTextureScaledAspect` in
`renderOptionTextureOrColor`. Thus exit/admin icons can use the game's native
UI. Any eventual implementation should retain the current callbacks, eligibility
rules, translations, keyboard/controller behavior and reset confirmation.

Check actual-size silhouettes on dark/selected/disabled backgrounds, transparent
edges, and isolated Mac native rendering at 1280×800. Deck/controller acceptance
remains separate. No preview synchronization is needed for this documentation-
only proposal; no game was launched or save changed.

Host validation for this design iteration: `./scripts/validate.sh` passed;
upstream hashes verified, 52 Lua files and 16 translation tables parsed,
27 Lua and 28 Python host specs passed. The board's PNG format and 1536×1024
dimensions were checked. These checks do not certify runtime icon rendering.

## Generation record

Created with the built-in image generation tool. The exact prompt is saved in
`prompt.txt`. The saved board is 1536×1024 RGB and intentionally includes its
presentation background. Individual transparent shipping textures remain future
work following feedback on this direction.
