# Review requested on 2026-10-21

The first review pass is complete; see `review-20261021.md` for its findings
and local multiplayer feasibility proposal. The four findings have follow-up
repairs and verification in `review-fixes-20261021.md`. It followed the KI5
native checks, diagnostic removal, clean Mac synchronization and preference
restoration. Deck synchronization remains pending reachability.

Review checklist:

1. Compare the repair against the immutable upstream baseline. Check changes to
   map selection, transitions, recovery, native power and vehicle registrations.
2. Trace persisted room ownership and power data through loading, unloading,
   save/reload and failure paths. Keep session vehicle IDs out of durable identity.
3. Review every authoritative mutation for player/vehicle identity, distance,
   occupancy, locks, movement, safehouses and plain-data network payloads.
4. Check callback cleanup, bounded loading waits and recurring work. Measure
   remaining startup/return costs before proposing optimizations.
5. Inspect both payload directories for diagnostics, backups, obsolete assets and
   unused code. Keep provenance snapshots and recovery backups separate from
   shipped files; verify the original manifests.
6. Check mouse/controller menu preservation and the optional UI API. Record
   native controller coverage separately from host checks.

Record concrete findings by severity, with file/line evidence and a focused
reproduction or test. Record untested behavior separately; passing host specs is
not multiplayer or native-game certification. Make any resulting fixes as small,
validated iterations under the normal project workflow.

## Multiplayer feasibility follow-up

After the review, investigate a private local server and two independent client
sessions using the installed isolated game build. The user subsequently authorized
native multiplayer testing. Local co-op
results are in `coop-20261021.md`; independent loopback network results and the
ordinary-player return blocker are in `network-20261021.md`.

- Verify actual server/client and native-library support in the installed build,
  including its no-Steam configuration and macOS architecture.
- Give server and each client separate disposable data/save directories and
  identities. Reuse read-only game assets and copied test payloads.
- Prefer loopback-only connectivity, disable public listing and automatic router
  mapping, and verify bound interfaces before joining. Do not change the router,
  firewall, production saves or normal game installation.
- Keep Save Manager disabled in disposable co-op/MP profiles, as requested; use
  vanilla character/save handling and do not change the Save Manager project.
- Start with native couch co-op in one disposable singleplayer session: exercise
  two local player slots, different online IDs, independent controls, shared room
  occupancy, full return seats and cleanup when one character leaves or dies.
- Then begin with one client plus server, measure memory pressure and swap changes,
  and add the second client only if the Mac remains usable. Budget estimates are
  provisional until measured. Local split-screen alone does not establish two
  independent network clients.
- Test independent room ownership, two occupants of one room, entry/exit while
  another player moves/tows the vehicle, safehouse permissions, locked/missing
  vehicles, occupied return seats, battery accounting, disconnect/reconnect,
  server save/restart and rejected malformed/unauthorized requests.
- Separate local network results from Steam authentication, WAN latency and
  public-server behavior. Those require their own checks.

Deliver the simplest verified setup, expected memory cost and remaining limits
before expanding to the multiplayer test run.

## Follow-up requested during network testing

Completed after the current network checks: one mapped bench seat inside the
Autotsar school-bus room was disassembled through the normal native furniture
action. The bench disappeared, one plank remained, and the floor/room stayed
intact. A verified screenshot was embedded in chat. See `network-20261021.md`.
No furniture redesign or gameplay-save modification was made.
