# Cortado cab enclosure and clean door seams

Mac Run37 completed all forty native action assertions, but the user identified
grass/foliage visible through the open cab and requested smaller internal hinges.
Run38 tested a recessed hinge-and-cover concept and also passed all forty actions.
The user rejected its covers because they looked open with the door shut. Both
runs were normally closed and their temporary settings/helpers fully restored.

The final direction removes all visible front hinge hardware and covers, retains
the hidden animation pivot, and restores the original continuous door skin and
return. Both front doors retain a simple seam without projecting fittings.
The native driver part/state bindings and one-second 70-degree clip remain.
Passenger/rear native actions remain unbound.

## Source and payload

The editable source is
`.local/cortado-clean-seam-20261026/Cortado_CLEAN_SEAM_CAB_20261026.blend`,
SHA-256 `a187a54fda2d942b3b2c69751663b25476c5d86ce19ffb7e8433f2f3b428c812`.
`tools/cortado/build-clean-cab.py` derives it from the frozen approved audit
source. The accepted master, rejected cover concept and user's live Blender
file are preserved separately. Both source front pivots are X ±1.100 m,
Y −2.640 m, Z .870 m; the removed exposed hinges used X ±1.225 m, Y −2.6817 m.

The predecessor's reduced floor ends at the front wheel's leading tangent.
New opaque centre pan, front-footwell overlap, wheel-recess enclosures, lower
firewall and rear inner backing close the cab view. These exterior-model liners
do not restore decorative seats, dashboard or steering geometry, or alter the
walkable interior maps. Native road-wheel envelopes stay clear.

All three editions use the revised source with their existing paint/art.
Roof/cargo layout, original vehicle IDs, shared road wheels, shaders, scripts,
physics, saved rooms and attribution remain unchanged. Compatible promotion
copies six FBXs and twelve textures into canonical `common/`, and updates the
three manifests. Optional passenger/rear leaves are not installed.

## Verification

Both front doors were screened at 76 angles against the complete evaluated
vehicle. Only closed seal/sill interfaces remain; no other moving/fixed contacts
were found. This is an offline geometric screen, not native collision certification.

Independent staged checks prove complete/disjoint body and door partitions,
exact corner correspondence to the full bake, shared geometry across editions,
unit normals, two UV channels, opaque glass, roof shape and native limits.
`--predecessor .local/cortado-approved-export-20261026` protects every common
original owner, including both door skins and returns: 1,075 owners in each
Nightcap/Sunbrew and 1,843 in Critical Brew. Only old front hinges may disappear;
only the named cab enclosure owners may be added. Original closed door surfaces
are geometrically preserved outside that explicit hardware removal.

The game's bundled importer accepts all 21 staged models and nine rigs, with
front pivots `[-11/+11, 5.05, -26.4]` in native FBX units. A deliberately wrong
pivot fails. Every native imported model stays below 65,000 vertices; the
accepted triangle guard remains 100k per model. Eight installed down-rays per
edition cover floor/wheel-recess locations. Removing the centre pan, changing
a position/normal or changing UVs must fail the preservation contract.

The final `approved-review-20261026/clean-seam-reference.json` pins the candidate
geometry, owner ranges/digests, materials and file hashes, SHA-256
`eb2888823b43111b85dbe0cd7316f47de4139eec4b17ccb148664dffdee739ec`.
Capture requires independent export/native-import evidence and cannot overwrite
a reference. Audit, v003 and rejected cover-concept references remain intact.
Game acceptance is recorded separately.

The final build passes the full 20 Lua and 18 Python host specifications, all
forty native action steps across the three editions, and Nightcap's cold reload
with normal close/reopen. Its active demo handoff and pending post-exit
preference restoration are recorded below.

The revised three-edition export archive is
`.local/cortado-clean-seam-export-20261026/Cortado_clean_seam_three_editions_20261026.zip`,
30,220,100 bytes, SHA-256
`3dd957b68bab057b2a6a03818727ca31043ef2859fd0c33f35e55d968b39cf14`.
It includes compatible and optional development exports; use the installer
to select the eighteen compatible payload files rather than loading every mesh.
The earlier approved and cover-concept archives are preserved separately.

```sh
python3 tools/cortado/install-approved-review.py .local/cortado-clean-seam-export-20261026 --check
python3 tools/cortado/review_contract.py
./scripts/validate.sh
./scripts/sync-previews.sh --mac
```

## Mac demo

Fresh disposable `RVInteriorRepair_CortadoCleanSeam_20261026_Run39` tests the
canonical payload. The user requested Nightcap as the handoff demo and authorized
leaving the isolated game available while model/Jira work continues. Native
observations, handoff state and cleanup obligations are in the
[game-check record](cortado-approved-game-check-20261026.md).
