import java.nio.file.*;
import java.util.*;
import zombie.scripting.ScriptParser;
import zombie.scripting.objects.VehicleScript;

/** Actual B42 shape loader, not Bullet/physical-contact acceptance. */
public class CheckCollisionStudy {
 static String signature(ScriptParser.Block b) {
  StringBuilder s=new StringBuilder(b.type+":"+b.id+"{");
  for(var v:b.values)s.append(v.string.trim());
  for(var c:b.children)if(!"physics".equals(c.type))s.append(signature(c));
  return s.append('}').toString();
 }
 static ScriptParser.Block vehicle(Path p)throws Exception {
  var module=ScriptParser.parse(ScriptParser.stripComments(Files.readString(p))).children.get(0);
  return module.children.stream().filter(b->"vehicle".equals(b.type)).findFirst().orElseThrow();
 }
 public static void main(String[] args)throws Exception {
  var loader=VehicleScript.class.getDeclaredMethod("LoadPhysicsShape",ScriptParser.Block.class);loader.setAccessible(true);
  for(String edition:List.of("Nightcap","Sunbrew","CriticalBrew")) {
   String filename="Cortado65"+edition+".txt";
   var before=vehicle(Path.of(args[0],filename));var after=vehicle(Path.of(args[1],filename));
   if(!signature(before).equals(signature(after)))throw new AssertionError("Non-physics vehicle changes");
   var boxes=after.children.stream().filter(b->"physics".equals(b.type)).toList();
   if(boxes.size()!=2)throw new AssertionError("Expected two new boxes");
   for(int i=0;i<2;i++) {
    var shape=(VehicleScript.PhysicsShape)loader.invoke(new VehicleScript(),boxes.get(i));
    if(!"box".equals(shape.getTypeString()))throw new AssertionError("Not a native box");
    if(Math.abs(shape.getOffset().x()-(i==0?-.65:.65))>.0001||Math.abs(shape.getOffset().y()-.36)>.0001||Math.abs(shape.getOffset().z()-3.27)>.0001||
       Math.abs(shape.getExtents().x()-1.38)>.0001||Math.abs(shape.getExtents().y()-.8)>.0001||
       Math.abs(shape.getExtents().z()-.18)>.0001||
       Math.abs(shape.getRotate().y()-(i==0?-15:15))>.0001)throw new AssertionError("Native shape mismatch");
   }
   System.out.println("PASS "+edition+": actual B42 box loader, original chassis/mechanics/parts/identity unchanged; removal dependency NOT provided");
  }
 }
}
