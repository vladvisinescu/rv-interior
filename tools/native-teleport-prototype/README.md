# Isolated native teleport prototype

User-approved experiment for the existing B42.21.0 Mac loopback server only.
This folder is outside both shipping payloads. It is not a production installer.

The existing Lua entry/return protocol remains intact. After its server-side
validation, the disposable server fixture prepares that player's native movement
state using the same sequence found in this build's GameServer.sendTeleport:
resetSpeedLimiter, AntiCheatNoClip.teleport, resetState. It does not send a second
teleport packet, change roles, disable anti-cheat, accept client coordinates or
change cargo. This is a narrower experiment than exposing general Java access
or replacing the whole teleport protocol.

Agent.java inserts one in-memory call at the end of LuaManager.init to register
the server-only Lua function. It uses the bundled Java 25 Class-File API and
Instrumentation. The class bytes and game archive are pinned by SHA-256; the
transformed class is verified. The game archive on disk is never modified.
The offline verifier also rejects a deliberately changed native class.
Launch guards restrict this prototype to the exact known loopback ServerData
profile and named disposable users. Bridge.java also requires a connected living
player on the server's Lua owner thread. A missing player is refused.

Run `python3 tools/native-teleport-prototype/build.py` from the repository root.
The checksum-pinned Eclipse compiler, generated classes and approximately 6-KB
agent JAR stay in ignored .local/bridge-prototype. The script uses the isolated
game's existing runtime and only builds/verifies; it neither installs nor launches.
The ignored sandbox launcher passes `-javaagent:<absolute jar>=isolated-server`
before the native server main class. Clients receive matching Lua files for
checksum purposes but do not load the agent; the server fixture returns before
referencing the bridge on a client.

server-fixture.lua is a disposable diagnostic wrapper around outgoing validated
RVInterior enter/leave replies. Production integration would call the bridge at
explicit authorization boundaries rather than retain this global wrapper. Do
not copy it into common/ or 42/ automatically. Native evidence, limitations and
cleanup belong in docs/network-20261021.md. A passed prototype does not certify
all multiplayer cases, hosted co-op, Steam transport or Linux server setup.

Native result: three ordinary-user round trips and a later shared-room round
trip passed without speed/no-clip strikes. An occupied driver-seat return failed
with a rejected native VehicleEnter packet. This prototype addresses movement
bookkeeping only; authoritative seat confirmation/recovery remains open. Both
clients and server closed normally, and the temporary hook was removed from all
three private profiles. See the dated investigation for evidence and limitations.

API reference: https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/classfile/MethodTransform.html
