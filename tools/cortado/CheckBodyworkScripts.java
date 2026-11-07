/* Syntax/reference checks with the installed B42 parser, not template/gameplay
 * acceptance. Compile/run under ignored staging with the pinned dev compiler. */
import java.nio.file.*;
import java.util.*;
import zombie.scripting.ScriptParser;
import zombie.scripting.objects.Fixing;
public class CheckBodyworkScripts {
 static String value(ScriptParser.Block b,String key){var v=b.getValue(key);return v==null?"":v.getValue().trim();}
 public static void main(String[] args)throws Exception{
  Map<String,ScriptParser.Block> items=new HashMap<>(),recipes=new HashMap<>(),models=new HashMap<>();
  List<ScriptParser.Block> vehicles=new ArrayList<>(),repairs=new ArrayList<>();Set<String> ids=new HashSet<>();
  try(var files=Files.list(Path.of(args[0]))){for(Path path:files.filter(p->p.toString().endsWith(".txt")).sorted().toList()){
   var parsed=ScriptParser.parse(ScriptParser.stripComments(Files.readString(path)));if(parsed.children.size()!=1)throw new AssertionError(path);
   var module=parsed.children.get(0);if(!"module".equals(module.type)||!"Base".equals(module.id))throw new AssertionError("Module");
   for(var b:module.children){
    switch(b.type){
     case "item":if(items.put(b.id,b)!=null)throw new AssertionError("Duplicate item");break;
     case "craftRecipe":if(recipes.put(b.id,b)!=null)throw new AssertionError("Duplicate recipe");break;
     case "model":if(models.put(b.id,b)!=null)throw new AssertionError("Duplicate model");break;
     case "vehicle":if(!ids.add(b.id))throw new AssertionError("Duplicate vehicle");vehicles.add(b);break;
     case "fixing":repairs.add(b);break;
     default:throw new AssertionError("Unexpected declaration "+b.type);
    }
   }
  }}
  boolean historical=args.length==2&&args[1].equals("--historical-plough");
  if(items.size()!=12||recipes.size()!=(historical?11:10)||vehicles.size()!=6||repairs.size()!=7||
     !items.containsKey("CortadoPlough")||recipes.containsKey("CortadoMakePlough")!=historical)
   throw new AssertionError("Incomplete catalogue or invalid legacy plough scope");
  Set<String> repairedItems=new HashSet<>();
  for(var b:repairs){
   // Generic ScriptParser acceptance does not prove the actual Fixing loader
   // understood an old colon-style field. A malformed entry can break the
   // global FixingManager.getFixes() lookup for unrelated inventory items.
   var fixing=new Fixing();
   fixing.Load(b.id,"{"+String.join(",",b.values.stream().map(v->v.string.trim()).toList())+",}");
   var required=fixing.getRequiredItem();
   if(required==null||required.size()!=1||!required.get(0).startsWith("Base.Cortado"))throw new AssertionError("Invalid native repair target");
   String target=required.get(0).substring(5);
   if(!items.containsKey(target)||!repairedItems.add(target))throw new AssertionError("Unknown/repeated repair target");
   var tool=fixing.getGlobalItem();
   if(tool==null||!tool.getFixerName().equals("Base.BlowTorch")||tool.getNumberOfUse()!=4)throw new AssertionError("Invalid native repair fuel");
   if(fixing.getFixers().size()!=2||!fixing.getFixers().get(0).getFixerName().equals("Base.SheetMetal")||
      fixing.getFixers().get(0).getNumberOfUse()!=1||!fixing.getFixers().get(1).getFixerName().equals("Base.SmallSheetMetal")||
      fixing.getFixers().get(1).getNumberOfUse()!=2)throw new AssertionError("Invalid native repair materials");
   if(Math.abs(fixing.getConditionModifier()-1.2f)>.0001)throw new AssertionError("Invalid native repair modifier");
  }
  if(!ids.equals(Set.of("Cortado65Nightcap","Cortado65Sunbrew","Cortado65CriticalBrew","Cortado65NightcapStock","Cortado65SunbrewStock","Cortado65CriticalBrewStock")))throw new AssertionError("Durable vehicle identities changed");
  var magazine=items.get("CortadoBodyworkManual");
  var learned=new HashSet<>(Arrays.asList(value(magazine,"LearnedRecipes").split(";")));
  if(!learned.equals(recipes.keySet()))throw new AssertionError("Unlearnable/orphan recipe");
  Set<String> outputs=new HashSet<>(),usable=new HashSet<>();
  for(var recipe:recipes.values()){
   if(!value(recipe,"NeedToBeLearn").equalsIgnoreCase("true"))throw new AssertionError("Unlearned fabrication");
   var output=recipe.getBlock("outputs",null);if(output==null||output.values.size()!=1)throw new AssertionError("Output");
   String raw=output.values.get(0).string.trim();var match=java.util.regex.Pattern.compile("item\\s+1\\s+Base\\.(Cortado\\w+)").matcher(raw);
   if(!match.find()||!items.containsKey(match.group(1)))throw new AssertionError("Unknown output "+raw);
   if(!outputs.add(match.group(1)))throw new AssertionError("Repeated fabricated part");
  }
  for(var vehicle:vehicles){
   String edition=vehicle.id.substring("Cortado65".length()),prefix="Cortado_"+edition;
   if(!value(vehicle,"template!").equals("StepVan"))throw new AssertionError("Original part template lost");
   var front=vehicle.getBlock("part","CortadoFrontAssembly");
   String bumper=historical&&!edition.endsWith("Stock")?"Base.CortadoPlough":"Base.CortadoFrontBumper";
   if(!value(front,"itemType").equals(bumper))throw new AssertionError("Incorrect front part for "+edition);
   if(vehicle.children.stream().anyMatch(b->"physics".equals(b.type)))throw new AssertionError("Unapproved physics shape");
   for(var part:vehicle.children){if(!"part".equals(part.type))continue;
    if(part.id.startsWith("DoorFront") && !value(part,"itemType").contains("Base.CortadoFrontDoor"))throw new AssertionError("Missing parsed front item "+vehicle.id+" "+part.id+" "+value(part,"itemType"));
    for(String item:value(part,"itemType").split(";"))if(item.startsWith("Base.Cortado")){
     if(!items.containsKey(item.substring(5)))throw new AssertionError("Unregistered native item "+item);
     usable.add(item.substring(5));
     if(!value(part,"specificItem").equals("false"))throw new AssertionError("Unexpected mechanic suffix");
    }
    for(var m:part.children)if("model".equals(m.type)){
     String file=value(m,"file");if(!models.containsKey(file))throw new AssertionError("Unregistered part model "+file);
    }
   }
   var rear=vehicle.getBlock("part","DoorRear");if(!value(rear,"itemType").contains("Base.RearCarDoorDouble2"))throw new AssertionError("Existing heavy rear item rejected");
   for(String side:List.of("Driver","Passenger","Rear"))if(!models.containsKey(prefix+"_"+side+"Door"))throw new AssertionError("Missing door");
  }
  if(!usable.equals(outputs))throw new AssertionError("Fabricated item lacks a native part slot: "+outputs+" / "+usable);
  System.out.println("PASS installed B42 ScriptParser and Fixing.Load: six stable vehicles, "+outputs.size()+" learned/usable outputs, legacy item definition, registered native models, no extra physics shapes, seven repair definitions");
 }
}
