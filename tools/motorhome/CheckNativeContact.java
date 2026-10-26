/* Development-only check of the isolated game's imported secondary UV channel.
 * Generated classes remain ignored. No game is launched and no Java ships.
 */
import jassimp.*;
import java.util.*;
public class CheckNativeContact {
 public static void main(String[] args) throws Exception {
  Jassimp.setLibraryLoader(new JassimpLibraryLoader() {
   public void loadLibrary() {System.load(args[0]);}
  });
  for(int file=1;file<args.length;file++) {
   AiScene scene=Jassimp.importFile(args[file],EnumSet.of(
      AiPostProcessSteps.TRIANGULATE,AiPostProcessSteps.JOIN_IDENTICAL_VERTICES));
   if(scene.getMeshes().size()!=1) throw new AssertionError("One body required");
   for(AiMesh mesh:scene.getMeshes()) {
    if(!mesh.hasNormals() || !mesh.hasTexCoords(0) || !mesh.hasTexCoords(1))
     throw new AssertionError("Missing primary/secondary/native normal channel: "+args[file]);
    if(mesh.getNumVertices()>=65000) throw new AssertionError("Native vertex ceiling");
    int receivers=0,sentinels=0;
    for(int i=0;i<mesh.getNumVertices();i++) {
     float u=mesh.getTexCoordU(i,1),v=mesh.getTexCoordV(i,1);
     if(!Float.isFinite(u)||!Float.isFinite(v)) throw new AssertionError("Nonfinite contact UV");
     if(Math.abs(u+1)<.00001 && Math.abs(v+1)<.00001) sentinels++;
     else if(u>=0 && u<=1.00001 && v>=0 && v<=.50001) receivers++;
     else throw new AssertionError("Invalid contact chart/sentinel: "+u+","+v);
    }
    if(receivers<1000 || sentinels<500) throw new AssertionError("Collapsed receiver policy");
    System.out.println("PASS "+args[file]+": "+mesh.getNumVertices()+" imported vertices; "+receivers+" contact receivers; "+sentinels+" unbaked sentinels");
   }
  }
 }
}
