// Development-only entry point for the converter shipped with Project Zomboid.
// This helper and its compiler are never part of common/ or 42/.
package zombie.pot;

import java.nio.file.Files;
import java.nio.file.Path;
import zombie.ZomboidFileSystem;
import zombie.core.random.RandLua;
import zombie.core.random.RandStandard;

public final class RVMapConvert {
    public static void main(String[] args) throws Exception {
        if (args.length != 3) {
            throw new IllegalArgumentException("Expected input-map, new-output-directory, private-cache-directory");
        }
        Path input = Path.of(args[0]).toRealPath();
        Path output = Path.of(args[1]).toAbsolutePath().normalize();
        Path cache = Path.of(args[2]).toAbsolutePath().normalize();
        if (!Files.isDirectory(input) || Files.exists(output) || output.startsWith(input)) {
            throw new IllegalArgumentException("Input must be a directory; output must be new and outside input");
        }
        try (var headers = Files.newDirectoryStream(input, "*.lotheader")) {
            if (!headers.iterator().hasNext()) throw new IllegalArgumentException("No input map headers");
        }
        Files.createDirectories(cache);
        ZomboidFileSystem.instance.setCacheDir(cache.toString());
        RandStandard.INSTANCE.init();
        RandLua.INSTANCE.init();
        System.out.println("[RVInteriorRepair convert] Starting game-native map conversion");
        // POT 42.21 converts up to the last old cell's origin rather than its end.
        // Extend the iteration bounds by one old cell, while leaving source lookup
        // unchanged; otherwise the final rows/columns of rooms are omitted.
        Files.createDirectories(output);
        POT converter = new POT();
        converter.mapDirectoryIn = input.toString();
        converter.mapDirectoryOut = output.toString();
        converter.readFileNames();
        converter.maxX += 1;
        converter.maxY += 1;
        converter.convertLotHeaders();
        converter.convertLotPack();
        converter.convertChunkData();
        converter.convertObjectsLua();
        converter.convertSpawnPointsLua();
        System.out.println("[RVInteriorRepair convert] Converter returned; verify output before installation");
    }
}
