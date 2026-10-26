import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashSet;
import zombie.scripting.ScriptParser;

/** Syntax/identity check with the installed game's parser; no engine launch. */
public final class CheckNativeScripts {
    public static void main(String[] args) throws Exception {
        HashSet<String> identities = new HashSet<>();
        for (String filename : args) {
            ScriptParser.Block parsed = ScriptParser.parse(Files.readString(Path.of(filename)));
            if (parsed.children.size() != 1) throw new AssertionError("Expected one module");
            ScriptParser.Block module = parsed.children.get(0);
            if (!"module".equals(module.type) || !"Base".equals(module.id)) throw new AssertionError("Module");
            int vehicles = 0;
            HashSet<String> models = new HashSet<>();
            String vehicle = null;
            for (ScriptParser.Block block : module.children) {
                if ("model".equals(block.type)) models.add(block.id);
                if ("vehicle".equals(block.type)) { vehicles++; vehicle = block.id; }
            }
            if (vehicles != 1 || !identities.add(vehicle)) throw new AssertionError("Repeated/missing vehicle");
            String prefix = "Cortado_" + vehicle.substring("Cortado65".length());
            String wheelPrefix = "Cortado65Nightcap".equals(vehicle) ? "Cortado" : prefix;
            if (!models.equals(new HashSet<>(java.util.List.of(
                    prefix, prefix+"_DriverDoor", wheelPrefix+"_WheelDriver", wheelPrefix+"_WheelPassenger"))))
                throw new AssertionError("Model identities for " + vehicle);
            System.out.println("PASS native ScriptParser: Base." + vehicle + ", four independent model definitions (template resolution/gameplay not exercised)");
        }
    }
}
