# RV Interior Repair

Private repair fork of RV Interior 1.4.14 by Maxwelt and RobRendell, targeting
Project Zomboid Build 42.21.0 first. Preserve upstream attribution. Read
UPSTREAM.md and docs/compatibility.md. Keep this project independent from
CamperVanUI, ZomBoy and KnoxDeck: their gameplay rules and branding do not
apply here. This project intentionally uses walkable interior maps and
teleportation; preserve the original experience before adding new features. The user also authorizes practical performance and
maintainability improvements beyond bug fixes; preserve behavior and add focused
checks for meaningful changes.

## Source and compatibility

- Workshop downloads and vanilla game files are read-only references.
- Never edit upstream/; its manifest must remain byte-for-byte verifiable.
- Edit common/ and 42/ for the working main payload. The vanilla addon remains
  reference-only until explicitly packaged and tested.
- Preserve persisted rvInterior and rvInteriorMod data until there is a tested
  migration plan. Never key durable ownership solely by a session vehicle ID.
- Original and repair copies share runtime namespaces and assets: never enable
  both together. Keep the repair preview disabled until explicitly requested.
- Do not introduce dependencies on the user's other projects. Use Lua and
  supported PZ formats; no Java extensions or external runtime dependencies.
  User-approved exception (2026-10-20): a development-only Java launcher may
  invoke the converter bundled with the isolated game. Compiler downloads and
  generated classes stay under ignored .local/; only Lua/native assets ship.
  User-approved exception (2026-10-21): prototype a server-only Java teleport
  bridge in the isolated Mac network sandbox. This permits development sources
  under tools/native-teleport-prototype; generated binaries stay ignored. It
  does not authorize production installation or Deck Java deployment.
- Verify uncertain APIs against the isolated installed game or primary sources.
  Keep Kahlua compatibility; host Lua is not the PZ runtime.
- Validate server access, vehicle identity, proximity, occupancy, locks and
  movement at the authoritative mutation boundary. Network/persistent values
  must be plain Lua data. Preserve SP and MP paths, with separate verification.
- Entry/exit must have bounded loading waits, clear failure/recovery and no
  callback leaks. Never leave a player stranded silently. Preserve safehouses,
  cargo, battery charge, room ownership and reconnect/save behavior.
- Avoid unrelated refactors. Preserve other radial entries and input bindings.
  Keep mouse/keyboard and controller support readable at 1280x800.
- Do not pretend unloaded rooms or vehicles are fully simulated. Bound work,
  gate recurring diagnostics and measure before optimizing.

## Vehicle modeling and native integration

Before new or resumed vehicle modeling, materials, export or native testing,
read [docs/cortado-development-handoff.md](docs/cortado-development-handoff.md).
It consolidates verified Cortado lessons, MCP/Mac workflow, reusable checks and
engine limits. Then read the selected family's current handoff/manifests and
latest Jira comments; preserve its own approved design and acceptance scope.

## Interior design preferences

For new or revised interior designs, read [docs/decoration-design-guide.md](docs/decoration-design-guide.md).
User defaults recorded 2026-10-24:

- Include one red-variant lamp with colored red emitted light in every interior design.
- Include shag carpet wherever it fits the room and preserves access and clearances.
- Use mattresses in very small interiors and in suitable small interiors; verify the native footprint and usable bed access.

These guide future designs; they do not authorize automatic retrofits, saved-world migrations or changes to an existing fixed layout during research.

## Workflow

1. Inspect the Git state and relevant code; make small reviewable changes.
2. Run ./scripts/validate.sh and focused regression tests for meaningful fixes.
3. For payload changes run ./scripts/sync-previews.sh; it copies only common/
   and 42/ to the isolated Mac sandbox and known Deck Proton destination and
   verifies checksums. Do not change enabled-mod lists automatically.
4. Commit and push working validated iterations to private origin/main. Inspect
   remote changes before pushing; never force-push over user work.
5. Report what changed, checks run, pending runtime checks, deployment results
   and pushed commit. A successful host check is not an in-game result.

Use /opt/homebrew/bin/lua and /opt/homebrew/bin/luac; verify availability.
Meaningful host specs live in tests/; do not write tests that mirror source.

Mac runtime checks use /Users/visinescu/Applications/PZ Testing only; read its
AGENTS.md before use. Copy only this mod's common/ and 42/ snapshots into
UserData/mods/RVInteriorRepair. Do not modify the normal game, original Workshop
payloads, copied third-party mods, or gameplay saves. The user authorized autonomous in-game checks for this repair work on
2026-10-20: launching this isolated sandbox is allowed. Use new, clearly named
disposable test worlds, back up and restore temporary test preferences, and
leave production saves untouched. This does not authorize launching the normal
game or a Deck session.

Deck SSH alias: steamdeck. Steam root: /home/deck/.local/share/Steam.
App: 108600. Proton userdata: steamapps/compatdata/108600/pfx/drive_c/users/
steamuser/Zomboid beneath that Steam root. Destination: mods/RVInteriorRepair.
Keep deletion scoped to its two exact common/ and 42/ payload directories.
The script checks Steam and Proton paths and reports enabled status. Never
use /home/deck/Zomboid/mods. If unreachable, report that the Deck may be off,
asleep or disconnected and ask the user to check it; do not guess new paths.
Deployment never launches the game. Keep previews disabled unless asked.

No publishing is authorized. Never create a Workshop publishing identity,
make the repository public, or apply a new license to upstream material.
