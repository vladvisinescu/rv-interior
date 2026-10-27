/* Development-only comparison of source glass points with actual B42 vertices.
 * No runtime Java ships. Args: isolated libjassimp.dylib, source TSV,
 * output native TSV, [omit-handedness-control].
 */
import jassimp.*;
import java.nio.file.*;
import java.util.*;
public class CheckNativeCoordinates {
 public static void main(String[] args) throws Exception {
  Jassimp.setLibraryLoader(new JassimpLibraryLoader(){public void loadLibrary(){System.load(args[0]);}});
  var flags=EnumSet.of(AiPostProcessSteps.FIND_INSTANCES,AiPostProcessSteps.MAKE_LEFT_HANDED,
   AiPostProcessSteps.LIMIT_BONE_WEIGHTS,AiPostProcessSteps.TRIANGULATE,
   AiPostProcessSteps.OPTIMIZE_MESHES,AiPostProcessSteps.REMOVE_REDUNDANT_MATERIALS,
   AiPostProcessSteps.JOIN_IDENTICAL_VERTICES);
  if(args.length>3)flags.remove(AiPostProcessSteps.MAKE_LEFT_HANDED);
  Map<String,List<double[]>> points=new LinkedHashMap<>();
  List<String> imported=new ArrayList<>();
  for(String line:Files.readAllLines(Path.of(args[1]))){
   String[] row=line.split("\t");if(row.length!=5)throw new AssertionError("Invalid fixture");
   points.computeIfAbsent(row[0],k->new ArrayList<>()).add(new double[]{Double.parseDouble(row[1]),Double.parseDouble(row[2]),Double.parseDouble(row[3]),Integer.parseInt(row[4])});
  }
  for(var entry:points.entrySet()){
   AiScene scene=Jassimp.importFile(entry.getKey(),flags);
   if(scene.getMeshes().size()!=1)throw new AssertionError("Single mesh required");
   AiMesh mesh=scene.getMeshes().get(0);
   for(double[] point:entry.getValue()){
    double best=Double.POSITIVE_INFINITY;int closest=-1;
    for(int i=0;i<mesh.getNumVertices();i++){
     double dx=point[0]-mesh.getPositionX(i),dy=point[1]-mesh.getPositionY(i),dz=-point[2]-mesh.getPositionZ(i);
     double error=dx*dx+dy*dy+dz*dz;if(error<best){best=error;closest=i;}
    }
    if(best>1e-8)throw new AssertionError("B42 handedness/source corner mismatch: "+entry.getKey()+" "+Arrays.toString(point)+" error="+Math.sqrt(best));
    imported.add(entry.getKey()+"\t"+mesh.getPositionX(closest)+"\t"+mesh.getPositionY(closest)+"\t"+mesh.getPositionZ(closest)+"\t"+(int)point[3]);
   }
   System.out.println("PASS B42 imported XYZ=(source X,Y,-Z): "+Path.of(entry.getKey()).getFileName()+", "+entry.getValue().size()+" actual points");
  }
  Files.write(Path.of(args[2]),imported);
 }
}
