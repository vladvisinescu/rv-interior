/* Development-only. Compare source glass corners with B42's real import flags.
 * Args: isolated libjassimp.dylib, source-points TSV, [omit-handedness-control].
 * No Java or generated classes ship in the mod.
 */
import jassimp.*;
import java.nio.file.*;
import java.util.*;
public class CheckNomadGlazing {
 public static void main(String[] args) throws Exception {
  Jassimp.setLibraryLoader(new JassimpLibraryLoader(){public void loadLibrary(){System.load(args[0]);}});
  var flags=EnumSet.of(AiPostProcessSteps.FIND_INSTANCES,AiPostProcessSteps.MAKE_LEFT_HANDED,
   AiPostProcessSteps.LIMIT_BONE_WEIGHTS,AiPostProcessSteps.TRIANGULATE,
   AiPostProcessSteps.OPTIMIZE_MESHES,AiPostProcessSteps.REMOVE_REDUNDANT_MATERIALS,
   AiPostProcessSteps.JOIN_IDENTICAL_VERTICES);
  if(args.length>2)flags.remove(AiPostProcessSteps.MAKE_LEFT_HANDED);
  Map<String,List<double[]>> points=new LinkedHashMap<>();
  for(String line:Files.readAllLines(Path.of(args[1]))){
   String[] row=line.split("\t");if(row.length!=4)throw new AssertionError("Invalid source fixture");
   points.computeIfAbsent(row[0],k->new ArrayList<>()).add(new double[]{
    Double.parseDouble(row[1]),Double.parseDouble(row[2]),Double.parseDouble(row[3])});
  }
  for(var entry:points.entrySet()){
   AiScene scene=Jassimp.importFile(entry.getKey(),flags);
   if(scene.getMeshes().size()!=1)throw new AssertionError("Single mesh required");
   AiMesh mesh=scene.getMeshes().get(0);
   for(double[] source:entry.getValue()){
    double best=Double.POSITIVE_INFINITY;
    for(int i=0;i<mesh.getNumVertices();i++){
     double dx=source[0]-mesh.getPositionX(i),dy=source[1]-mesh.getPositionY(i),dz=-source[2]-mesh.getPositionZ(i);
     best=Math.min(best,dx*dx+dy*dy+dz*dz);
    }
    if(best>1e-8)throw new AssertionError("B42 handedness/source corner mismatch: "+entry.getKey()+" "+Arrays.toString(source));
   }
   System.out.println("PASS B42 imported glass XYZ=(source X,Y,-Z): "+Path.of(entry.getKey()).getFileName()+", corners="+entry.getValue().size());
  }
 }
}
