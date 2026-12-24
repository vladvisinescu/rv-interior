# Nomad Wheels API 2.0.0

`require "NomadWheels_API"` returns `NomadWheelsAPI`. API versioning is independent
of the mod. Existing registration helpers and save schemas remain supported.
Consumers must check `hasCapability`; `getCapabilities()` returns a copy.
Never require the optional provider unconditionally: use the global after game
start, or protected `require` when your addon declares the provider dependency.
Without this API, native RV menus remain the compatibility path.

All snapshots are fresh plain Lua copies, owned by the caller. Treat them as
read-only presentation; editing them grants no authority. Reads never allocate
rooms, migrate aliases, create squares, scan vehicles or simulate unloaded cells.
There is no idle worker. Calls should be on demand or bounded while visible.

| Capability | Methods |
| --- | --- |
| `vehicle.read` | `getVehicleSnapshot(vehicle)` → canonical vehicleName, scriptName, session vehicleId, optional interiorInstance, isBoat, freshness |
| `context.read` | `getPlayerContext(player)` → room identity/isBoat, or nil/reason |
| `power.read` | `getPowerSnapshot(room)` → loaded interior reservePercent (10 L = full) or unavailable; `getConnectedPowerSnapshot(vehicle)` → loaded batteryPercent/source or unavailable |
| `generators.identify` | `identifyGenerator({x,y,z})` → room identity/kind for the exact reserved service tile, else nil |
| `transitions.request` | Client-only eligibility and request methods below |
| `transitions.events` | `on` / `off` lifecycle observers below |

`isAvailable()` checks the active map chain. Snapshot availability is explicit:
`loaded` means a currently loaded reading; `unavailable` has no numeric reading.
Consumers may retain their own session-only last-known readings and must label
those historical, never live. Session vehicle IDs are hints, not durable ownership.
Vehicle aliases are read without writing the canonical assignment.

`getEntryEligibility(player)` returns the current target snapshot or nil/reason
(e.g. map_unavailable, locked, rear_access_required, vehicle_moving, safehouse,
or the localized zombie rejection). If the safehouse square is not loaded,
`access=unavailable` is advisory and the existing request/server path decides.
`getExitEligibility(player)` returns current room or nil/reason.
`requestEnter(player, expectedTarget)` and `requestExit(player, expectedRoom)`
recheck eligibility and identity before invoking the original guarded client
request. Returns true for dispatch only, false/reason for local rejection.
Eligibility is never authorization: native/server access, occupancy, movement,
locks and safehouse checks still apply. Existing MP teleport limitations remain.

`on("NomadWheels.transition", "myaddon.listener", callback)` rejects invalid or
duplicate IDs; `off(event,id)` removes it. IDs use letters/numbers/underscore,
dot/hyphen and must contain a namespace dot (max 80 chars). Each callback receives
its own copy and errors are isolated. Keep callbacks short and nonblocking.
Client-local phases: entering (accepted matching server reply, before movement),
entered (room loaded and finish-entry sent), entry_failed (load timeout), exiting
(accepted return reply, before movement), exited (placed and finish-exit sent),
exit_recovered (return failure, recovered inside). They describe local lifecycle,
not server-acknowledged completion. Payload: phase, playerId, playerNum,
vehicleName, interiorInstance and optional vehicleId. Filter the local player.

## Moving from version 1

Use the new global and module name above. Subscribe to `NomadWheels.transition`
for entry and exit notifications. Version 2 has no compatibility alias. The
methods, payload fields, registration helpers and saved room identities are unchanged.

## Acceptance

Host specs cover copies, alias preservation, exact service tiles, unavailable
readings, stale request rejection and listener isolation. Native SP/MP,
existing-save round trips, loaded/unloaded telemetry, upstream fallback and
Deck Y/X, mouse, controller/focus at 1280×800 remain pending for this iteration.
No game was launched by API implementation checks.
