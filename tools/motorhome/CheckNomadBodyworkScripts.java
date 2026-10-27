/* Actual installed B42 parser. Template resolution/gameplay are separate gates. */
import java.nio.file.*;
import java.util.*;
import zombie.scripting.ScriptParser;
public class CheckNomadBodyworkScripts {
 static void need(boolean b,String m){if(!b)throw new AssertionError(m);}
 static String value(ScriptParser.Block b,String key){var v=b.getValue(key);return v==null?"":v.getValue().trim();}
 static String compact(ScriptParser.Block b){var out=new StringBuilder();b.prettyPrint(0,out);return out.toString().replaceAll("\\s+","");}
 public static void main(String[] args)throws Exception{
  var module=ScriptParser.parse(ScriptParser.stripComments(Files.readString(Path.of(args[0])))).children.get(0);
  var old=ScriptParser.parse(ScriptParser.stripComments(Files.readString(Path.of(args[1])))).children.get(0);
  Map<String,ScriptParser.Block> models=new HashMap<>();Set<String> vehicles=new HashSet<>();int count=0;
  for(var b:module.children){if(b.type.equals("model"))need(models.put(b.id,b)==null,"Repeated model");}
  need(models.size()==32,"Expected eight fixed and 24 leaf definitions");
  var templates=module.children.stream().filter(b->b.type.equals("template")).toList();
  var oldTemplates=old.children.stream().filter(b->b.type.equals("template")).toList();
  need(templates.size()==oldTemplates.size(),"Template inventory changed");
  for(int i=0;i<templates.size();i++)need(compact(templates.get(i)).equals(compact(oldTemplates.get(i))),"Physics/template changed");
  for(var previous:old.children){
   if(!previous.type.equals("vehicle"))continue;
   String id=previous.id;var v=module.getBlock("vehicle",id);need(v!=null&&vehicles.add(id),"Vehicle identity changed");count++;
   for(var f:previous.values)need(value(v,f.getKey().trim()).equals(f.getValue().trim()),"Original vehicle field changed");
   for(var c:previous.children){var now=v.getBlock(c.type,c.id);need(now!=null&&compact(now).equals(compact(c)),"Original skin/body changed");}
   String body=value(previous.getBlock("model",null),"file");String prefix="NW_"+body;
   for(String side:List.of("Driver","Passenger","Rear")){
    String partId=side.equals("Driver")?"DoorFrontLeft":side.equals("Passenger")?"DoorFrontRight":"DoorRear";
    var part=v.getBlock("part",partId);need(part!=null,"Missing leaf binding");
    if(!side.equals("Rear")){
     var uninstall=part.getBlock("table","uninstall");
     need(uninstall!=null&&uninstall.getValue("requireUninstalled")!=null&&value(uninstall,"requireUninstalled").isEmpty(),"Opaque entry door still depends on fixed cab glass");
    }
    String name=prefix+"_"+side+"Door";var model=models.get(name);need(model!=null,"Unregistered leaf");
    need(value(model,"shader").equals("NW_Motorhome"+side+"Door"),"Wrong per-part shader");
    need(value(model,"static").equals("false"),"Static leaf");
    need(value(model,"texture").equals("Vehicles/"+prefix),"Wrong family atlas");
    need(value(part.getBlock("model","Default"),"file").equals(name),"Wrong native model slot");
    String family=id.contains("Motorhome")?"Motorhome":"Compact";
    for(String state:List.of("Close","Open","Closed","Opened")){
     var anim=part.getBlock("anim",state);need(anim!=null&&value(anim,"anim").equals("NWNomad"+family+side+"Closing"),"Wrong family clip");
    }
   }
   var rear=v.getBlock("part","WindshieldRear");need(rear!=null&&value(rear,"parent").equals("DoorRear"),"Rear pane detached from native leaf");
   for(String side:List.of("Left","Right")){
    var front=v.getBlock("part","WindowFront"+side);
    need(front!=null&&value(front,"parent").equals("Windshield"),"Fixed cab-side pane parent");
    need(value(front.getBlock("window",null),"openable").equals("false"),"Fixed cab-side pane made openable");
    var p=v.getBlock("part","WindowRear"+side);need(p!=null,"Missing living glazing state");
    need(value(p,"itemType").equals("Base.RearWindow2")&&value(p,"specificItem").equals("false"),"Unknown glazing item/suffix");
    need(value(p.getBlock("window",null),"openable").equals("false"),"Fixed pane made openable");
    need(value(p.getBlock("lua",null),"create").equals("Vehicles.Create.Window"),"Missing native created lifecycle");
    need(value(p.getBlock("lua",null),"init").equals("Vehicles.Init.Window"),"Missing native window init");
    need(v.getBlock("area","NomadLiving"+side)!=null,"Missing mechanic area");
    for(String action:List.of("install","uninstall")){
     var table=p.getBlock("table",action);need(table!=null&&value(table,"skills").equals("Mechanics:3")&&value(table,"time").equals("300")&&value(table,"recipes").equals("Basic Mechanics"),"Changed native maintenance prerequisites");
    }
   }
  }
  need(count==8,"Eight durable Nomad IDs required");
  System.out.println("PASS B42 ScriptParser: eight stable vehicles, unchanged physics/skins, 24 native family clips, per-part shaders, two added fixed window slots and native maintenance callbacks; template/runtime checks separate");
 }
}
