# Six Cortado exterior variants — 2026-10-26

The user approved Pewter's grey angular paintjob and requested three equipped
colors plus three bare vehicles, followed by Steam Deck synchronization.

| Paint | Equipped script ID | Stock script ID |
| --- | --- | --- |
| Pewter | `Base.Cortado65Nightcap` | `Base.Cortado65NightcapStock` |
| Sunbrew | `Base.Cortado65Sunbrew` | `Base.Cortado65SunbrewStock` |
| Critical Brew | `Base.Cortado65CriticalBrew` | `Base.Cortado65CriticalBrewStock` |

Existing equipped IDs remain unchanged for persisted vehicle/interior identity.
The displayed Nightcap name becomes Pewter. Stock is a visual exterior trim:
factory body, windows, mirrors, wipers, lamps, bumpers, wheels and cab enclosure
remain; added armor, guards, winch/recovery gear, roof vent/equipment/rack,
ladder/spare carriers and folding rear step are omitted. This does not add a
repair/upgrade recipe or damage-state conversion. All six keep the established
Step Van mechanics, driver animation and furnished Scamp/L026 interior contract.
There are no new natural spawn rules. Passenger/rear native animation bindings
remain separate work; their optional exported rigs are not installed.

The requested rectangular front frame is removed from every variant. Equipped
Sunbrew/Critical Brew retain their approved paint and roof housings. Pewter
ships the approved neutral greys and replacement angular side graphics.

## Sources and reproducibility

The frozen grey master is the previously approved
`Cortado_Pewter_BLENDER_STUDY_20261026.blend`, SHA-256
`e0401c4b59277723391333edad986b921168c78f53eb8b4a150ec4bff3eb59e7`.
It remains under ignored `.local/cortado-pewter-study-20261026/Pewter-v2/`.
No live Blender scene is changed by preparing/exporting this delivery.

`tools/cortado/prepare-six-sources.py` derives each edition in background Blender.
`tools/cortado/six_variants.py` defines exact identities and the explicit stock
omission policy; `six-source-manifest.json` pins all six resulting sources.
Each stock source omits the same 767 authored objects. Every retained source
object keeps its geometry, world transform and parent. No Workshop/upstream
reference is edited. Prepared sources and export/native logs are under ignored
`.local/cortado-six-20261026/`.

`export-approved-review.py` accepts only pinned source bytes. It preserves the
shared wheel meshes/legacy atlas slots, authored door ownership, opaque glass,
contact chart and material/shader contracts. Independent binary-FBX checks
compare every unaffected equipped owner against the previous fitted-ladder
export, then compare each stock edition to its matching equipped body.
The new write-once `approved-review-20261026/six-reference.json` preserves the
six compatible assemblies; every older acceptance reference remains intact.

## Verification and deployment scope

Evidence is under `docs/evidence/cortado-six-20261026/`. Native import checks use
the isolated Mac game's bundled Assimp: 24 static imports (including repeated
shared wheels), 18 door-rig imports and an intentionally wrong hinge pivot that
must fail. They verify geometry/normals, contact UVs, weights, clips and closure.
The same game jar's ScriptParser accepts all six definitions and their four
model identities; template resolution/gameplay are not exercised by that check.
Optional passenger/rear rigs are checked in staging, not deployed.

Host checks cover all six installed file digests/geometry, exact stock omissions,
essential shells, scripts, labels, paired palettes, wheel slots and interior
registration/furniture ownership. Full repository validation includes upstream
hash verification. Earlier in-game action/visual results in
`cortado-approved-game-check-20261026.md` describe their dated builds; they are
not six-variant native gameplay acceptance. Fresh in-game visual, stock driving,
controller and multiplayer checks remain pending. Vegetation occlusion remains
the previously observed native rendering limitation.

Deployment uses `scripts/sync-previews.sh` only, with checksums for `common/` and
`42/` at the isolated Mac preview and exact Deck Proton mod path. The active
Tour profile is separate and is not replaced. No game is launched on Deck;
enabled-mod lists and gameplay saves remain unchanged. Deployment evidence
records the outcome rather than inferring in-game acceptance from file parity.

The completed first full validation verified upstream hashes, parsed 50 Lua
files and 15 translation dictionaries, and passed 20 Lua plus 20 Python host
specs. The deployment command repeats that validation before copying.
Stock fixed bodies are 34,758–36,294 triangles versus 82,488–84,024 equipped;
the shared road-wheel FBXs are byte-identical. These are geometry counts,
not native timing/performance measurements.

Blender-only exterior inspection:

![Pewter stock front](evidence/cortado-six-20261026/pewter-stock-blender.png)

![Critical Brew stock rear](evidence/cortado-six-20261026/criticalbrew-stock-blender.png)

Deployment completed successfully: checksum parity for both payload roots on
Mac and Deck. Mac default preview remains disabled; Deck default preview was
already enabled. Byte-for-byte Mac default/options/latestSave and Deck default
mod-list hashes are unchanged. The Deck game process was absent before and
after. No Tour payload or gameplay save was changed. See
[deployment log](evidence/cortado-six-20261026/deployment.txt) and
[results/scope](evidence/cortado-six-20261026/results.json).
