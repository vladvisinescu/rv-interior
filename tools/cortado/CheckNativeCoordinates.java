/* Development-only comparison of host glass points with actual native vertices.
 * No runtime Java ships. Args: isolated libjassimp.dylib, TSV fixture.
 */
import jassimp.*;
import java.nio.file.*;
import java.util.*;
public class CheckNativeCoordinates {
 public static void main(String[] args) throws Exception {
  Jassimp.setLibraryLoader(new JassimpLibraryLoader(){public void loadLibrary(){System.load(args[0]);}});
  Map<String,List<double[]>> points=new LinkedHashMap<>();
  for(String line:Files.readAllLines(Path.of(args[1]))){
   String[] row=line.split("\t");if(row.length!=4)throw new AssertionError("Invalid fixture");
   points.computeIfAbsent(row[0],k->new ArrayList<>()).add(new double[]{Double.parseDouble(row[1]),Double.parseDouble(row[2]),Double.parseDouble(row[3])});
  }
  for(var entry:points.entrySet()){
   AiScene scene=Jassimp.importFile(entry.getKey(),EnumSet.of(AiPostProcessSteps.TRIANGULATE,AiPostProcessSteps.JOIN_IDENTICAL_VERTICES));
   if(scene.getMeshes().size()!=1)throw new AssertionError("Single mesh required");
   AiMesh mesh=scene.getMeshes().get(0);
   for(double[] point:entry.getValue()){
    double best=Double.POSITIVE_INFINITY;
    for(int i=0;i<mesh.getNumVertices();i++){
     double dx=point[0]-mesh.getPositionX(i),dy=point[1]-mesh.getPositionY(i),dz=point[2]-mesh.getPositionZ(i);
     best=Math.min(best,dx*dx+dy*dy+dz*dz);
    }
    if(best>1e-8)throw new AssertionError("Native vertex space differs from shader contract: "+entry.getKey()+" "+Arrays.toString(point)+" error="+Math.sqrt(best));
   }
   System.out.println("PASS native model-space glazing coordinates: "+Path.of(entry.getKey()).getFileName()+", "+entry.getValue().size()+" actual points");
  }
 }
}
