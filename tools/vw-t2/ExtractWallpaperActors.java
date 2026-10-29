/* Read-only PZ .x -> posed mesh JSON for a private Blender wallpaper. */
import jassimp.*;
import java.nio.file.*;
import java.util.*;
public class ExtractWallpaperActors extends CheckT2Assets {
 static double phase;
 static double[] poseLocal(AiNode n,Map<String,AiNodeAnim> channels){
  AiNodeAnim c=channels.get(n.getName());if(c==null)return matrix(n.getTransform(W));
  int p=(int)Math.round(phase*(c.getNumPosKeys()-1)),r=(int)Math.round(phase*(c.getNumRotKeys()-1)),s=(int)Math.round(phase*(c.getNumScaleKeys()-1));
  if(p<0||r<0||s<0)return matrix(n.getTransform(W));
  double x=c.getRotKeyX(r),y=c.getRotKeyY(r),z=c.getRotKeyZ(r),w=c.getRotKeyW(r);
  double[] m={1-2*y*y-2*z*z,2*x*y-2*z*w,2*x*z+2*y*w,0,2*x*y+2*z*w,1-2*x*x-2*z*z,2*y*z-2*x*w,0,2*x*z-2*y*w,2*y*z+2*x*w,1-2*x*x-2*y*y,0,0,0,0,1};
  double[] sc={c.getScaleKeyX(s),c.getScaleKeyY(s),c.getScaleKeyZ(s)};
  for(int i=0;i<3;i++)for(int j=0;j<3;j++)m[i*4+j]*=sc[j];
  m[3]=c.getPosKeyX(p);m[7]=c.getPosKeyY(p);m[11]=c.getPosKeyZ(p);return m;
 }
 static double[] poseWorld(AiNode n,Map<String,AiNodeAnim> c){return multiply(n.getParent()==null?identity():poseWorld(n.getParent(),c),poseLocal(n,c));}
 public static void main(String[] args)throws Exception{
  Jassimp.setLibraryLoader(new JassimpLibraryLoader(){public void loadLibrary(){System.load(args[0]);}});
  Path media=Path.of(args[1]),out=Path.of(args[2]);
  var flags=EnumSet.of(AiPostProcessSteps.TRIANGULATE);
  String[] clips=args.length>3 ? args[3].split(",") : new String[]{"Zombie_Walk"};

  String[] baseFiles={"Skinned/MaleBody.x","Skinned/FemaleBody.x","Skinned/Clothes/M_Jacket.x","Skinned/Clothes/M_Trousers.x","Skinned/Clothes/M_ShoesFancy.x","Skinned/Hair/M_Hair_Short.x"};
  List<String> fileList=new ArrayList<>(Arrays.asList(baseFiles));
  if(args.length>4)fileList.addAll(Arrays.asList(args[4].split(",")));
  String[] files=fileList.toArray(new String[0]);
  StringBuilder json=new StringBuilder("{\"assets\":[");boolean first=true;
  for(String clip:clips){
  AiScene anim=Jassimp.importFile(media.resolve("anims_X/Zombie/"+clip+".x").toString(),flags);
  Map<String,AiNodeAnim> channels=new HashMap<>();for(var c:anim.getAnimations().get(0).getChannels())channels.put(c.getNodeName(),c);
  for(String f:files){
   AiScene scene=Jassimp.importFile(media.resolve("models_X").resolve(f).toString(),flags);AiNode root=scene.getSceneRoot(W);
   for(int sample=0;sample<6;sample++){
    phase=sample/6.0;
    for(AiMesh mesh:scene.getMeshes()){
     int count=mesh.getNumVertices();double[][] pts=new double[count][3];double[] weights=new double[count];
     for(AiBone b:mesh.getBones()){
      if(b.getNumWeights()==0)continue;AiNode node=find(root,b.getName());require(node!=null,"Missing bone");
      double[] mat=multiply(poseWorld(node,channels),matrix(b.getOffsetMatrix(W)));
      for(AiBoneWeight w:b.getBoneWeights()){
       int i=w.getVertexId();double[] p=point(mat,mesh.getPositionX(i),mesh.getPositionY(i),mesh.getPositionZ(i));
       for(int k=0;k<3;k++)pts[i][k]+=w.getWeight()*p[k];weights[i]+=w.getWeight();
      }
     }
     if(!first)json.append(',');first=false;json.append("{\"file\":\"").append(f).append("\",\"clip\":\"").append(clip).append("\",\"pose\":").append(sample).append(",\"vertices\":[");
     for(int i=0;i<count;i++){if(i>0)json.append(',');if(weights[i]==0)pts[i]=point(world(owner(root),null,false),mesh.getPositionX(i),mesh.getPositionY(i),mesh.getPositionZ(i));json.append(vector(pts[i]));}
     json.append("],\"uv\":[");for(int i=0;i<count;i++){if(i>0)json.append(',');json.append('[').append(mesh.getTexCoordU(i,0)).append(',').append(mesh.getTexCoordV(i,0)).append(']');}
     json.append("],\"faces\":[");for(int i=0;i<mesh.getNumFaces();i++){if(i>0)json.append(',');json.append('[').append(mesh.getFaceVertex(i,0)).append(',').append(mesh.getFaceVertex(i,1)).append(',').append(mesh.getFaceVertex(i,2)).append(']');}
     json.append("]}");
    }
   }
  }
  }
  json.append("]}");Files.writeString(out,json);System.out.println("PZ_WALLPAPER_ACTORS "+out);
 }
}
