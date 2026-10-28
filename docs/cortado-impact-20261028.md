# Cortado actual-impact check — 28 October 2026

## Outcome and user decision

The grey equipped Cortado received native damage from ordinary driving into an
owned vanilla StepVan obstacle. No part condition, crash function, impulse,
engine feature, control field or artificial driving force was injected during
the accepted attempt. This is a low-severity Mac SP impact check against the
unchanged canonical chassis, not a new protective hull or visible-shatter claim.

The user chose to **keep the plough removable and defer the extra collider**.
COD-185 is now Backlog. This follow-up therefore does not block the delivered
armour/plough/manual/damage features; it must not silently become a permanent
plough, shared-script mutation or invisible static blade collider.

## Accepted native segment

Disposable world: `RVInteriorRepair_CortadoImpact_20261028_Run66`, B42.21.0.
Canonical payload baseline: `f86c63e`; no experimental physics boxes installed.
All 40 part conditions were 100 immediately before the accepted segment.
The driver was in seat zero after an ordinary native entry action, with a matching
factory test key. God mode was explicitly disabled and asserted off.

| Part | Before | After |
| --- | ---: | ---: |
| Engine cover (`EngineDoor`) | 100 | 96 |
| Windshield | 100 | 99 |
| Left headlight | 100 | 99 |

All other part conditions and every fitted inventory-item ID stayed unchanged.
The monitor captured 28 samples at approximately 4 Hz; the maximum observed
speed was 19.916 km/h. Near contact it recorded 15.477 km/h, then 5.609, then
0.076 km/h. It paused 500 ms after the first native condition loss.
These are sampled values, not an exact instantaneous contact speed.

The final approach used normal W input, with no steering. Native samples report
the engine running, movement unblocked and text entry unfocused. Earlier normal
S/Space inputs backed away and braked. This is not a complete forward/reverse/
steering/braking, loaded-suspension or road-handling acceptance suite.

![Actual native Mac contact; minor damage remains above visual thresholds](evidence/cortado-impact-20261028/native-contact.png)

This screenshot shows contact, not visible cracks. In the installed build,
`BaseVehicle.checkDamage` enables the first damage matrix at item condition
40–59 and the severe matrix below 40. A 99-condition windshield remains above
those thresholds. Run50/56's controlled damage/removal visuals remain the
separate appearance evidence. This impact does not establish visible cracking
or shattering from a crash, real-time dent deformation, protection balance,
cold persistence, occupied-room ownership, towing, multiplayer, physical Deck,
controller or performance acceptance.

## Pilot failures and corrected setup

Six preceding monitor segments are excluded from damage acceptance. Their full
sequence remains in the excerpt/console, rather than reporting only the success:

- The copied player started seated in an older Nomad fixture. The startup guard
  threw before fixture creation. Recovery exited only that copied seat and
  teleported the disposable player; the source save stayed hash-guarded.
- One long debug-console command was malformed; subsequent commands were short.
  World-guarded preparation then found a clear loaded outside corridor without
  removing scenery or existing vehicles.
- A cardinal spawn included a small yaw offset, causing a near miss. A paused
  orientation attempt was not accepted as successful alignment. Only explicitly
  marked test fixtures were retired/replaced.
- A fresh grey factory fixture at `(10830,9893)` had actual native forward X/Z
  `(0.1842508,0.9828793)`. The obstacle was placed about 20 m along that direction.
  A 25 × 7 native outside/free square query passed for the corrected lane.
- Several 20-second monitors expired while idle or before contact. Arming and
  the planned native input were finally batched to avoid UI/inference delays
  consuming the diagnostic window.
- Most importantly, the setup driver's **god mode also prevented vehicle damage**.
  Installed `BaseVehicle.isDriverGodMode` follows the driver (including towing);
  `addDamageFront/Rear` return immediately when it is true. An aligned contact
  with god mode on was therefore invalid as a damage test. The accepted final
  segment followed explicit `IMPACT_GOD false` and a successful off-mode assertion.

No condition/force changes were used to manufacture the final result. Factory
`repair()` calls belonged to pre-baseline owned fixture creation. Pilot geometry,
direction, direct setup recovery and factory replacement are not ordinary
gameplay or persistence acceptance claims.

## Tools, evidence and cleanup

`prepare-impact-runtime.py prepare|cleanup` owns the one-shot Run66 snapshot.
It refuses another active Tour process, leftover trial helpers, an existing
attempt/world and cleanup replay. It copied only canonical common/42 plus its
temporary diagnostic helper into the isolated Tour, with fresh exact backups.
Do not rerun Run66 or restore its backup over a later resource owner.

The used helper's exact hash is recorded in [proof.json](evidence/cortado-impact-20261028/proof.json).
After the run, the development helper source was hardened to reject god-mode
drivers and leave an initially seated copied player safely pending. Those guard
changes have focused host coverage; the native receipt covers the exact earlier
helper plus the documented explicit console assertions, not a native rerun of
the hardened source. New trials need fresh identities and measured alignment.

Evidence includes the [accepted 28-sample segment](evidence/cortado-impact-20261028/accepted-segment.json),
[excluded pilot summaries](evidence/cortado-impact-20261028/pilot-segments.json),
[native excerpt](evidence/cortado-impact-20261028/native-excerpt.txt), and
[exact cleanup receipt](evidence/cortado-impact-20261028/cleanup.json).
The full console/helper/session inventory remain ignored under
`.local/cortado-impact-20261028/runtime-run66/`.

The game quit normally. Cleanup verified the exact fresh pretrial payload and
preferences, unchanged source-save inventory and enabled lists, and removal
of the helper. No Deck or Blender access occurred. No gameplay payload changed,
so no preview/Deck deployment was needed. The requested Blender scene is untouched.

Validation: `./scripts/validate.sh` passed upstream hashes, 52 payload Lua parses,
16 translation tables, 24 Lua specs and 28 Python specs. The focused diagnostic
guard spec rejects god mode, unrelated worlds, the wrong seat and moving
fixtures, and verifies an initially seated copied player leaves setup inert.
The development Lua/Python tools parse and every recorded evidence-file hash
matches. Host guards and checks do not expand the native coverage above.
