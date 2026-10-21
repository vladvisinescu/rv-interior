package rvinterior.prototype;

import se.krka.kahlua.integration.annotations.LuaMethod;
import zombie.Lua.LuaManager;
import zombie.characters.IsoPlayer;
import zombie.network.GameServer;
import zombie.network.anticheats.AntiCheatNoClip;

/** Exposes only native teleport bookkeeping, with no coordinates or role changes. */
public final class Bridge {
    private static Thread owner;

    public static void install() {
        if (!GameServer.server) return;
        owner = Thread.currentThread();
        LuaManager.exposer.exposeGlobalFunctions(new Bridge());
        System.out.println("RV_BRIDGE_PROTOTYPE: server-only preparation function installed");
    }

    @LuaMethod(name = "rvInteriorPrototypePrepareTeleport", global = true)
    public static boolean prepareTeleport(IsoPlayer player) {
        if (!GameServer.server || Thread.currentThread() != owner || player == null || player.isDead()
                || GameServer.getConnectionFromPlayer(player) == null
                || !("RVTestPeer".equals(player.getUsername()) || "RVTestAdmin".equals(player.getUsername()))) {
            return false;
        }
        var ai = player.getNetworkCharacterAI();
        if (ai == null) return false;
        // Same server bookkeeping order as this build's GameServer.sendTeleport.
        ai.resetSpeedLimiter();
        AntiCheatNoClip.teleport(player);
        ai.resetState();
        System.out.println("RV_BRIDGE_PROTOTYPE: prepared " + player.getUsername() + " id=" + player.getOnlineID());
        return true;
    }
}
