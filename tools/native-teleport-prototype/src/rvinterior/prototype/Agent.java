package rvinterior.prototype;

import java.lang.classfile.*;
import java.lang.constant.*;
import java.lang.instrument.*;
import java.security.*;
import java.util.*;
import java.util.zip.*;

/** User-approved isolated-server experiment. Does not modify the game archive. */
public final class Agent {
    private static final String TARGET = "zombie/Lua/LuaManager";
    private static final String EXPECTED = "dcaad0082ca27a15550c7d0a6e14b3aeb71f634a14f32123dec620df180c646d";

    static byte[] transformBytes(byte[] bytes) throws Exception {
        String digest = HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(bytes));
        if (!EXPECTED.equals(digest)) throw new IllegalStateException("Unverified LuaManager build");
        int[] matches = {0};
        ClassFile cf = ClassFile.of();
        byte[] changed = cf.transformClass(cf.parse(bytes), (builder, element) -> {
            if (element instanceof MethodModel method && method.methodName().equalsString("init")
                    && method.methodType().equalsString("()V")) {
                builder.transformMethod(method, MethodTransform.transformingCode((code, instruction) -> {
                    if (instruction instanceof Instruction ins && ins.opcode() == Opcode.RETURN) {
                        matches[0]++;
                        code.invokestatic(ClassDesc.of("rvinterior.prototype.Bridge"), "install",
                                MethodTypeDesc.of(ConstantDescs.CD_void));
                    }
                    code.with(instruction);
                }));
            } else builder.with(element);
        });
        if (matches[0] != 1) throw new IllegalStateException("Expected exactly one init return");
        var errors = cf.verify(changed);
        if (!errors.isEmpty()) throw new IllegalStateException(errors.toString());
        return changed;
    }

    public static void premain(String arguments, Instrumentation instrumentation) {
        String command = System.getProperty("sun.java.command", "");
        if (!"isolated-server".equals(arguments)
                || !command.startsWith("zombie.network.GameServer ")
                || !command.contains("-ip 127.0.0.1 ")
                || !command.contains("-cachedir=/Users/visinescu/Applications/PZ Testing/Sessions/RVInteriorRepairNet_20261021/ServerData ")) {
            throw new IllegalStateException("This prototype is restricted to the isolated loopback server");
        }
        instrumentation.addTransformer(new ClassFileTransformer() {
            @Override public byte[] transform(ClassLoader loader, String name, Class<?> redefined,
                    ProtectionDomain domain, byte[] bytes) throws IllegalClassFormatException {
                if (!TARGET.equals(name)) return null;
                try {
                    byte[] changed = transformBytes(bytes);
                    System.out.println("RV_BRIDGE_PROTOTYPE: verified in-memory Lua init hook");
                    return changed;
                } catch (Exception error) {
                    System.err.println("RV_BRIDGE_PROTOTYPE: hook unavailable: " + error);
                    throw new IllegalClassFormatException(error.toString());
                }
            }
        });
    }

    public static void main(String[] args) throws Exception {
        try (ZipFile archive = new ZipFile(args[0])) {
            byte[] bytes = archive.getInputStream(archive.getEntry(TARGET + ".class")).readAllBytes();
            transformBytes(bytes);
            System.out.println("PASS: pinned native class, single hook, transformed class verification");
            byte[] changedBuild = bytes.clone();
            changedBuild[changedBuild.length - 1] ^= 1;
            try {
                transformBytes(changedBuild);
                throw new AssertionError("Accepted a changed native build");
            } catch (IllegalStateException expected) {
                if (!"Unverified LuaManager build".equals(expected.getMessage())) throw expected;
                System.out.println("PASS: changed native build refused before transformation");
            }
        }
    }
}
