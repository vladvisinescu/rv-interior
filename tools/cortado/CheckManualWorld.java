/* Development-only: native Assimp import plus parsed world-model scale. */
import jassimp.*;
import java.nio.file.*;
import java.util.*;
import zombie.scripting.ScriptParser;
public class CheckManualWorld {
 public static void main(String[] args)throws Exception {
  Jassimp.setLibraryLoader(new JassimpLibraryLoader(){public void loadLibrary(){System.load(args[0]);}});
  var scene=Jassimp.importFile(args[1],EnumSet.of(AiPostProcessSteps.TRIANGULATE,AiPostProcessSteps.JOIN_IDENTICAL_VERTICES));
  if(scene.getMeshes().size()!=1)throw new AssertionError("Expected one original book mesh");
  var mesh=scene.getMeshes().get(0);
  var module=ScriptParser.parse(Files.readString(Path.of(args[2]))).children.get(0);
  var model=module.getBlock("model","CortadoManualWorld");
  float scale=Float.parseFloat(model.getValue("scale").getValue().trim());
  double[] lo={Double.POSITIVE_INFINITY,Double.POSITIVE_INFINITY,Double.POSITIVE_INFINITY};
  double[] hi={Double.NEGATIVE_INFINITY,Double.NEGATIVE_INFINITY,Double.NEGATIVE_INFINITY};
  for(int i=0;i<mesh.getNumVertices();i++){
   float[] p={mesh.getPositionX(i),mesh.getPositionY(i),mesh.getPositionZ(i)};
   for(int axis=0;axis<3;axis++){lo[axis]=Math.min(lo[axis],p[axis]);hi[axis]=Math.max(hi[axis],p[axis]);}
  }
  double[] expected={.21,.014,.29},actual=new double[3];
  for(int axis=0;axis<3;axis++){
   actual[axis]=(hi[axis]-lo[axis])*scale;
   if(Math.abs(actual[axis]-expected[axis])>.0001)throw new AssertionError("Wrong native book dimensions "+Arrays.toString(actual));
  }
  if(mesh.getNumVertices()!=24||!mesh.hasTexCoords(0)||!mesh.hasNormals())throw new AssertionError("Book geometry/UV/normals changed");
  System.out.println("PASS native manual dimensions including script scale: "+Arrays.toString(actual)+" metres; 24 vertices, cover UV and normals");
 }
}
