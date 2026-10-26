/* Development-only import assertion against the isolated game's bundled Assimp.
 * Compile with the existing pinned ECJ into ignored .local/, then run with the
 * isolated projectzomboid.jar on the classpath. First arg: libjassimp.dylib path;
 * remaining args: FBX files. No game is launched or modified; no Java ships.
 */
import jassimp.*;
import java.util.*;
public class CheckNativeNormals {
 public static void main(String[] args) throws Exception {
  if(args.length<2) throw new IllegalArgumentException("Expected isolated native library and FBX paths");
  Jassimp.setLibraryLoader(new JassimpLibraryLoader() {
   public void loadLibrary() {System.load(args[0]);}
  });
  for(int file=1;file<args.length;file++) {
   AiScene scene=Jassimp.importFile(args[file],EnumSet.of(
      AiPostProcessSteps.TRIANGULATE,AiPostProcessSteps.JOIN_IDENTICAL_VERTICES));
   if(scene.getMeshes().isEmpty()) throw new AssertionError("No mesh: "+args[file]);
   for(AiMesh mesh:scene.getMeshes()) {
    if(!mesh.hasNormals()) throw new AssertionError("Bundled Assimp discarded normals: "+args[file]);
    if(mesh.getNumVertices()>=65000) throw new AssertionError("Native vertex ceiling: "+args[file]);
    if(mesh.getName().startsWith("Cortado_") && !mesh.getName().contains("Wheel")) {
     if(!mesh.hasTexCoords(1)) throw new AssertionError("Native contact UV channel missing: "+args[file]);
     int receivers=0;
     for(int i=0;i<mesh.getNumVertices();i++) {
      float u=mesh.getTexCoordU(i,1),v=mesh.getTexCoordV(i,1);
      if(!Float.isFinite(u)||!Float.isFinite(v)) throw new AssertionError("Invalid contact UV: "+args[file]);
      if(u>=0 && (u>1.0001 || v<0 || v>.5001)) throw new AssertionError("Contact UV outside mirrored half: "+args[file]);
      if(u<0 && (Math.abs(u+1)>.0001 || Math.abs(v+1)>.0001)) throw new AssertionError("Invalid unbaked contact sentinel: "+args[file]);
      if(u>=0 && u<=1 && v>=0 && v<=.5001) receivers++;
     }
     if(receivers<1000) throw new AssertionError("Contact UV charts collapsed: "+args[file]);
    }
    float[] lo={1,1,1},hi={-1,-1,-1};
    for(int i=0;i<mesh.getNumVertices();i++) {
     float[] n={mesh.getNormalX(i),mesh.getNormalY(i),mesh.getNormalZ(i)};
     float length=0;
     for(int axis=0;axis<3;axis++) {
      if(!Float.isFinite(n[axis])) throw new AssertionError("Nonfinite normal: "+args[file]);
      lo[axis]=Math.min(lo[axis],n[axis]);hi[axis]=Math.max(hi[axis],n[axis]);
      length+=n[axis]*n[axis];
     }
     if(Math.abs(length-1)>.002) throw new AssertionError("Nonunit normal: "+args[file]);
    }
    for(int axis=0;axis<3;axis++) if(lo[axis]>-.9 || hi[axis]<.9)
      throw new AssertionError("Collapsed normal direction: "+args[file]);
    System.out.println("PASS "+args[file]+": "+mesh.getNumVertices()+" imported vertices, normals "+Arrays.toString(lo)+".."+Arrays.toString(hi));
   }
  }
 }
}
