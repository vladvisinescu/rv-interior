# PZ development MCP — Cortado test feedback

The local skill successfully revealed the bridge and its static capability
catalog during the Cortado game test on 2026-10-26. Its live tools were not
exposed to this chat, so this is workflow/design feedback rather than a claim
about current connection latency or live read reliability. No bridge owner,
profile, active agent or MCP configuration was changed.

The useful existing contracts are explicit disposable-world identity,
ready/responsive checks, bounded loaded-only scans, fresh epoch-scoped vehicle
handles, explicit truncation and plain inventory/part data. The separation of
historical native acceptance from current readiness is clear. Keep these
contracts as the toolset grows.

The highest-value additions for this actual test are:

1. **Bounded frame-time capture.** Record a fixed warm-up and sampling duration,
   frame-time distribution, actual resolution, zoom, frame cap, simulation speed,
   world/vehicle identities and any available draw/model counters. Support
   matched one-vehicle and several-vehicle reference/candidate fixtures with
   repeated, alternating order. Report whether results hit the frame cap and
   distinguish render-callback timing from GPU/frame-present timing.
2. **Native screenshots with provenance.** Capture the selected game window,
   exact world/epoch, current vehicle handle and relevant door/window/light state.
   Return a local artifact and a fixed named view preset. This would reduce
   desktop-focus friction and connect visual evidence to the observed state.
3. **Guarded fixture creation and cleanup.** Require an explicit disposable-world
   opt-in, named script IDs, loaded/free footprint and vehicle-clearance checks,
   operation ID, bounds and an owned-fixture marker. Expose the outcome and
   loaded reconciliation before allowing a retry. Cleanup should target only
   fixtures owned by the selected operation.
4. **Save/reload verification.** A bounded named workflow should track save
   completion, process/world lifecycle, fresh readiness and retained fixture
   identity/state after reload. It would directly support open-door, cargo and
   room-ownership checks without relying on a session vehicle ID.
5. **A concise availability summary.** Make the selected connection owner/world,
   unsupported-build state, busy state and next actionable step easy to discover
   from a mod chat, with credentials kept private. The static skill already
   helps discovery; the remaining friction here was unavailable live tools.

Named native action scenarios would also help: open/close, locked rejection,
normal enter/exit, window state and door-item removal/restoration, with bounded
waits, cancellation, state assertions and attached evidence. Preserve narrow
operations and explicit per-world opt-in as these mutations are introduced.
