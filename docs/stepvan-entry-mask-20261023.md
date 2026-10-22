# Interior entry centering and exterior ground masking — 2026-10-23

The user reports occasionally appearing in a corner with the character partly
covered by assets, and visible ground patches outside the Step-Van walls beside
the cardboard boxes. The photo was identified as the Chevrolet Step-Van. The Mac
is locked, so this iteration has no new in-game visual or movement acceptance.

## Entry placement

Installed B42.21.0 `IsoGameCharacter.teleportTo(float,float,int)` applies
`PZMath.fastfloor` before invoking the integer overload. That overload sets X/Y,
last X/Y and calls `ensureOnTile`. Passing the intended half-tile offsets directly
to teleportTo therefore placed the character on the north-west tile corner.
The earlier native door-depth investigation independently demonstrated this
behavior; see `double-door-rendering-20261021.md`.

The entry helper now teleports to the original integer anchor for streaming and
current-square handling, then sets X/Y and last X/Y to that tile's center. These
public setters are verified against the installed `IsoMovingObject` class and
were previously exercised by the disposable native door probes. Both normal
entry and OnNewGame interior respawn reuse the helper. Existing saved-player
positions are not reset during load. Vehicle allocation, canonical entry anchors,
generator coordinates and cargo remain unchanged. This does not select a new
tile when player-built furniture blocks the original entry.

## Exterior mask

Read-only compiled-map inspection finds the original black mask
`f_rvinterior1_0` on the ground outside the Step-Van's 2-by-4 room, including the
edges beside the boxes. The converted map retains those objects and underlying
street floors. The old Mac cargo-box screenshot also contains the exposed grey
patches; the new photo is not the first evidence of this rendering issue.

The black sprite's original tile definition has no properties. It therefore
renders as an ordinary standing object instead of a floor overlay. In the
working `rvinterior.tiles`, only that tile gains:

```
RenderLayer = Floor
diamondFloor =
```

The installed `IsoWorld.LoadTileDefinitions` explicitly maps RenderLayer=Floor
to sprite.renderLayer=1. `IsoGridSquare.renderFloor` includes that layer in its
floor pass and selects FloorShaperDiamond for diamondFloor; renderMinusFloor
excludes that layer. `IsoSprite` also selects native floor depth for that layer.
Vanilla railroad overlays use RenderLayer=Floor, and native diamond floor tiles
use diamondFloor. This addresses the demonstrated missing render classification;
confirmation that every exposed patch disappears is pending a fresh launch.

The same black tile surrounds other original interiors, so they inherit this
rendering correction too. No solidfloor, collision or room flags are added.
Original ground support, object order, texture packs, compiled maps, furniture,
saved objects and upstream references are preserved. No recurring callback or
save migration is needed.

## Host checks and deployment

`./scripts/validate.sh` passes: immutable upstream and converted-map hashes,
40 Lua sources, 14 translation dictionaries, eight Lua specs and two Python
specs. The client fixture now models native teleport truncation and checks
centered current/previous positions, split-screen isolation, slot 25, unchanged
canonical/generator anchors, interior respawn and callback cleanup. The new
binary tile-definition check verifies full parsing, the mask's rendering-only
properties and preservation of every other upstream tile definition and sheet ID.
These checks do not run the Kahlua engine or renderer.

`scripts/sync-previews.sh --mac` checksum-verifies common/ and 42/ in the isolated
Mac preview. Its default enabled list remains disabled. No app was launched or
active test profile altered. The separate Tour snapshot remains unchanged.
The first read-only Deck process check found ProjectZomboid64.exe running, so
deployment waited. After the user confirmed game closure, a second process check
found no client/server process. `scripts/sync-previews.sh --deck` then verified
the known Steam/Proton paths and checksum-synchronized both complete payloads.
The default list already enables the repair and was left unchanged. This sync
also delivers the earlier semi-wall correction. No save was modified or game
launched.

Remaining runtime checks: fresh-launch entry in a furnished Step-Van, clear
character rendering at the centered spawn, outside ground masking beside boxes
at Deck zoom levels, normal movement/exit, saved cargo and reload. Other room
styles and independent-client MP need separate coverage; the existing MP return
anti-cheat blocker is unchanged.
