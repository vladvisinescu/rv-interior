# Runtime Lua structure and cleanup review — 2026-11-06

## Scope and conclusion

Source inspection of `common/media/lua` against immutable `upstream/RV_Interior/media/lua`, plus the relevant bundled script callbacks, API contract and existing performance notes. `42/` has selection metadata, not a second Lua implementation. No game, network connection, deployment, enabled-mod list, save, upstream file or runtime payload was changed. A small host-Lua probe exercised one existing registration helper; it does not establish native behavior.

The code has grown substantially, but there is **no evidence for a large safe dead-code deletion**. The most useful next work is a small inherited correctness fix, hardening/measuring transition zombie protection, and keeping the expanded transition and power logic understandable. Removing compatibility registrations, migrations or public entry points to reduce line count would be risky and save little runtime work.

## Inventory and upstream comparison

Counts include `.lua` files only, using `splitlines()` for physical source lines; comments and blank lines count. Translation JSON/TXT and vehicle scripts are excluded. Bytes are source file sizes, not RAM or loaded engine memory.

| Runtime Lua | Upstream 1.4.14 | Working payload | Change |
| --- | ---: | ---: | ---: |
| Files | 38 | 52 | +14 |
| Physical lines | 2,222 | 4,089 | +1,867 (+84.0%) |
| Bytes | 98,281 | 193,690 | +95,409 (+97.1%) |
| Client files / lines | 2 / 679 | 3 / 939 | +260 lines |
| Server files / lines | 35 / 1,315 | 41 / 2,202 | +887 lines |
| Shared files / lines | 1 / 228 | 8 / 948 | +720 lines |

Of the original 38 Lua paths, 24 remain byte-identical and 14 changed; none disappeared. The 14 new files contribute 1,325 lines, about 71% of the net growth. This is largely added functionality/data: curated layout policy (228 lines), Ford supplies (227), Step-Van supplies (164), the public API (155), map repair (150), optional armory stocking (93), and vehicle/furniture/visual compatibility modules. The generated curated-layout file explicitly directs edits to its JSON source, and only changes fresh allocation (`common/media/lua/shared/rvInteriorCuratedLayouts.lua:1–3`).

The three main runtime files still have the original names and roles:

| File | Upstream lines | Working lines | Role |
| --- | ---: | ---: | --- |
| `server/rvInteriorServer.lua` | 666 | 853 | Authority, allocation, persistence, energy, administration |
| `client/rvInteriorClient.lua` | 487 | 687 | Menus, transitions, recovery, driving watchers |
| `shared/rvInteriorShared.lua` | 228 | 279 | Registration, canonical identity, coordinate/persistence helpers |

This is an evolutionary repair, not a second parallel implementation. Existing improvements already include bounded return search (eight vehicles per tick), one active power pass, exception isolation, actual local-player routing and per-player transition cleanup. They should be retained. The prior return-search investigation already separates host update-count improvements from native elapsed time (`docs/performance-20261021.md`, “Bounded return-search improvement”).

## Ranked findings and opportunities

### 1. Fix the generator-offset append guard before extending it — proven latent bug, small scope

`common/media/lua/shared/rvInteriorShared.lua:79–88` tests the singular field `deleteGeneratorOffset`, but initializes/appends the plural `deleteGeneratorOffsets`. Nothing in the bundled payload assigns the singular field. Consequently a second call replaces the first offset instead of appending it. The `else` append branch is unreachable through this helper's normal initialization path. This is inherited unchanged from `upstream/RV_Interior/media/lua/shared/rvInteriorShared.lua:67–76`.

A read-only `/opt/homebrew/bin/lua` probe loaded the shared helpers, registered a temporary in-memory test pool, then supplied `{0,1,0}` and `{0,2,0}`. Result: `offset_count=1 first_y=2`, confirming replacement. Current bundled registrations call it once each for the school bus and sailing yacht, so this is not evidence that today's rooms have lost multiple cleanup offsets (`server/BusSchoolServerDeal.lua:3–5`; `server/BoatSailingYachtServerDeal.lua:3–6`).

**Recommended iteration:** correct the guard to the plural field and add a behavioral test that registers two offsets and checks both computed cleanup coordinates. Keep the API and existing coordinates intact. This repairs functionality; it is not a meaningful FPS optimization.

### 2. Harden and measure temporary zombie protection — strongest transition CPU candidate

`common/media/lua/client/rvInteriorClient.lua:313–335` registers an `OnTick` closure for 1.5 seconds after successful entry or return (`:413`, `:591`). Every tick scans the entire loaded zombie list, checks list membership through each zombie's square, then calculates distance to the player. At an illustrative 60 ticks/s, that is about 90 full-list passes per transition; actual tick count/rate must be measured. The algorithm is inherited from upstream client `:226–248`.

There are two concrete cleanup details: the expiry branch removes the callback but does not return, so one final full scan still runs; and `zombie:getSquare():...` has no nil-square guard. A live native zombie with a transient missing square could throw before normal completion, but that native scenario was not reproduced here. There is no one-job-per-player registry or death cancellation for these short protection jobs, unlike entry/exit cleanup at client `:338`, `:471`, `:656–667`.

**Recommended iteration:** early return on expiry, capture/check the zombie square, and explicitly own/cancel one protection job per player. Measure calls, zombie count and total/max callback time in a disposable dense-area transition before changing search strategy or sampling cadence. A spatial neighborhood query might avoid global scans, but validate the installed native API and preserve the same radius, Z/distance semantics and protection duration. Do not remove the protection as “unused.”

### 3. Profile native power work before changing its cadence — bounded, but potentially redundant

The hourly pass snapshots **all** loaded vehicles, then checks one every 11 ticks (`common/media/lua/server/rvInteriorServer.lua:822–853`; the snapshot helper is `shared/rvInteriorShared.lua:270–279`). It already avoids overlapping hourly passes and isolates a bad vehicle. Unsupported vehicles are rejected quickly (`server/rvInteriorServer.lua:690–706`). This is not an every-frame global scan in steady state.

For a supported room with its generator loaded, the path visits obsolete generator positions, scans generator-square objects, ensures connection/condition, reconciles energy, writes battery/fuel/activation, recalculates surrounding electricity and re-registers the ModData record (`:335–394`, `:690–719`). A towing vehicle can resolve to its interior-capable trailer, which may also appear independently in the snapshot; this makes duplicate same-pass room work possible. No incorrect double drain is established by that fact.

**Recommended measurements:** snapshot size/time; supported/assigned/loaded-generator counts; duplicate canonical room identities; time in `setSurroundingElectricity`; time in record writes; pass duration. If meaningful, deduplicate transient work by canonical pool plus instance **within one pass**, or avoid proven unchanged native refreshes. Do not persist session IDs, cache live native iterators across ticks, reduce energy reconciliation without tests, or simulate unloaded generators. Filtering the snapshot reduces worker lifetime, but still costs a full snapshot scan; validate the tradeoff.

### 4. Give transition lifecycle ownership a clearer internal boundary — maintainability, not speed

Entry request validation, radial presentation, token matching, boat callback suspension, entry streaming, return search, seating, recovery, API events and driving watchers coexist in the 687-line client (`client/rvInteriorClient.lua:38–125`, `:135–242`, `:340–415`, `:419–593`, `:600–667`). The server likewise combines authority, persistent allocation, energy/migration, admin commands and hourly work in 853 lines (`server/rvInteriorServer.lua:64–139`, `:149–394`, `:524–683`, `:690–853`).

The concern is the number of responsibilities and cleanup contracts, not file length itself. The current bounded callbacks and per-player registries are valuable. A useful incremental extraction would centralize **private transition-job ownership** (replace/cancel/complete and death cleanup), followed independently by the pure energy-accounting function. Keep the public namespace stable, retain server-side authorization, and avoid turning advisory eligibility into an authority check. No large rewrite is justified by this audit.

Focused verification should cover rapid repeated replies, simultaneous local players, missing squares/vehicles, death during each phase, boat callback restoration, and exactly-once completion. Existing host tests provide a base; engine movement ordering and multiplayer require separate native acceptance.

### 5. Supplies share mechanics, but their differences are intentional — modest maintenance opportunity

Ford and Step-Van supply modules repeat container identification, persistent coordinate/role ledgers, native item creation, nested backpack filling, capacity checks and diagnostics (`server/rvInteriorFordSupplies.lua:91–212`; `server/rvInteriorStepVanSupplies.lua:80–164`). These event paths are guarded and one-shot for accepted coordinates, so they are not a persuasive recurring performance target.

A small private helper for bounded item insertion/reporting could prevent fixes diverging. Keep each home's role/layout declarations separate. In particular, Ford applies its 0.01 weight reserve specifically to armories (`FordSupplies.lua:145–151`), whereas Step-Van applies it to all kits (`StepVanSupplies.lua:125–130`); water/bucket preparation and diagnostic handling also differ. Do not mechanically merge them or change ledger keys: those keys prevent supplies regenerating after pickup/replacement and persist beyond object life (`FordSupplies.lua:137–143`; `StepVanSupplies.lua:120–124`).

### 6. Avoid premature indexing and micro-optimization — lower priority, measure only if consumers poll

`shared/rvInteriorShared.lua:183–195` scans the complete registration table to find a player's canonical region; aliases are skipped by checking `entryPoint`. `shared/RVInterior_API.lua:55–70` likewise scans registration entries to identify a reserved generator. The client visibility module already builds an indexed coordinate lookup once and uses cheap rejection on square/object events (`client/rvInteriorGeneratorVisuals.lua:6–27`, `:29–49`).

An index of canonical regions/generator positions could reduce repeated API reads if an external UI polls frequently, but there is no idle API worker (`docs/API.md:10–13`). Any index needs a clear invalidation/finalization contract because registrations are public and some are event-driven. Do not trade registration compatibility for a cache without measurements. Allocation searches are explicitly bounded to 25 slots (`shared/rvInteriorShared.lua:120–135`); optimizing those is unlikely to matter.

## Dead-code classification: what is and is not established

- **Proven dead/ineffective branch under bundled registration behavior:** the plural-offset append branch described in finding 1. Correct its guard; deleting it would discard the intended multi-offset API.
- **No proven removable runtime module:** all new files have registrations, event hooks, generated policy data, explicit consumers or a documented public API role. A text-based single-occurrence check found no unreferenced named local function, but this is a heuristic rather than a Lua control-flow proof.
- **Public API is not dead because this repository has no direct caller:** `RVInteriorAPI` methods are documented for optional consumers (`docs/API.md:15–22`, `:30–50`); `RVInterior.enterInterior` and `exitInterior` deliberately expose the existing requests (`client/rvInteriorClient.lua:124–125`, `:198–206`). Preserve capability checks, snapshot freshness and plain-data events.
- **Native/dynamic callbacks need non-Lua-call inspection:** `RVInterior.initNomadSolar` appears in the runtime-generated vehicle script's `lua.init` field (`shared/rvInteriorNomadExterior.lua:4–6`, `:39–46`). `RVInterior.noPlaceholderStorage` is installed as a native container test (`shared/rvInteriorCamperCompatibility.lua:3–7`, `:18–24`). Neither is safe to delete for lack of a normal call expression. Event callbacks and command dispatch tables are also indirect roots.
- **Legacy migration is live compatibility code:** school-bus start events still invoke SP/MP migrations and install old ownership aliases (`server/BusSchoolServerDeal.lua:19–39`); analogous registrations exist for other original families. `server/rvInteriorServer.lua:524–566` and `shared/rvInteriorShared.lua:219–237` preserve old room/vehicle data. A new clean-world test cannot establish that they are obsolete.
- **Compatibility guards are not unused feature implementations:** testing optional `TickControl`, `ChimeTick` and vehicle-script availability permits supported third-party content to be absent. Keep this project independent; absence of those mods in one test instance is not grounds to remove their bounded compatibility paths.

## Recommended order and limits

1. Correct the offset append guard with one focused behavioral test.
2. Harden zombie-protection callback ownership, then measure that short transition window natively.
3. Capture one controlled power-pass profile and one return-search profile with representative vehicle counts, separately from map streaming and save loading.
4. Extract a small private lifecycle/accounting boundary only where it reduces maintenance risk; preserve public globals, canonical pool/instance identity, alias migrations, fuel-version conversion and supply ledgers.

No elapsed-time, FPS, memory or native multiplayer improvement is claimed. The previous Deck observations are not a controlled enabled/disabled benchmark (`docs/performance-20261021.md`); this source review adds no timing evidence. This report authorizes no cleanup, migration, payload changes or deployment by itself.
