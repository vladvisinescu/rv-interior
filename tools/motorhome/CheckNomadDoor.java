/* Nomad rigid-leaf import check, adapted from this repository's Cortado checker.
 * Uses the isolated game's actual bundled JNI; family pivots and 75/80-degree
 * clips are checked independently from the Blender build.
 * Compile into ignored .local/ with the pinned ECJ; no Java ships with the mod.
 * Usage: CheckNomadDoor /absolute/libjassimp.dylib [--side Driver|Passenger|Rear] [--pivot X Y Z] door.fbx [...]
 * Pivot coordinates use imported FBX units; all original family pivots must be supplied explicitly.
 * Checks actual imported data, including closed-pose skinning against the bind
 * pose, rather than trusting Blender's export settings or FBX node labels.
 */
import jassimp.*;
import java.util.*;

public class CheckNomadDoor {
    private static final AiBuiltInWrapperProvider WRAP = new AiBuiltInWrapperProvider();
    private static final String ROOT = "VehicleSkeleton";
    private static final String BASE = "VehicleRoot";
    private static String HINGE = "NWNomadDriverHinge";
    private static String CLIP = "NWNomadDriverClosing";
    private static double OPEN_DEGREES = -75;

    private static void require(boolean yes, String message) {
        if (!yes) throw new AssertionError(message);
    }
    private static double[] identity() {
        return new double[]{1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1};
    }
    private static double[] matrix(AiMatrix4f m) {
        double[] out = new double[16];
        for (int r=0;r<4;r++) for(int c=0;c<4;c++) out[r*4+c]=m.get(r,c);
        return out;
    }
    private static double[] multiply(double[] a, double[] b) {
        double[] out=new double[16];
        for(int r=0;r<4;r++) for(int c=0;c<4;c++)
            for(int k=0;k<4;k++) out[r*4+c]+=a[r*4+k]*b[k*4+c];
        return out;
    }
    private static double[] point(double[] m, double x,double y,double z) {
        return new double[]{m[0]*x+m[1]*y+m[2]*z+m[3],
            m[4]*x+m[5]*y+m[6]*z+m[7],m[8]*x+m[9]*y+m[10]*z+m[11]};
    }
    private static double[] rotationOnly(double[] m) {
        double[] out=identity();
        for(int c=0;c<3;c++) {
            double length=Math.sqrt(m[c]*m[c]+m[4+c]*m[4+c]+m[8+c]*m[8+c]);
            require(length>0,"Collapsed skeletal scale");
            for(int r=0;r<3;r++)out[r*4+c]=m[r*4+c]/length;
        }
        return out;
    }
    private static double distance(double[] a,double[] b) {
        double sum=0;for(int i=0;i<3;i++)sum+=(a[i]-b[i])*(a[i]-b[i]);
        return Math.sqrt(sum);
    }
    private static boolean descendant(AiNode node,AiNode ancestor) {
        for(AiNode n=node;n!=null;n=n.getParent())if(n==ancestor)return true;
        return false;
    }
    private static AiNode findNode(AiNode node,String name) {
        // Bundled AiNode.findNode returns the immediate child containing a
        // descendant match. PZ uses its own recursive search; do the same here.
        if(name.equals(node.getName()))return node;
        for(AiNode child:node.getChildren()) {
            AiNode found=findNode(child,name);if(found!=null)return found;
        }
        return null;
    }
    private static AiNode meshNode(AiNode n,int index) {
        for(int i:n.getMeshes())if(i==index)return n;
        for(AiNode child:n.getChildren()) {
            AiNode found=meshNode(child,index);if(found!=null)return found;
        }
        return null;
    }
    private static double[] quaternion(AiNodeAnim c,int key) {
        return new double[]{c.getRotKeyX(key),c.getRotKeyY(key),c.getRotKeyZ(key),c.getRotKeyW(key)};
    }
    private static double[] rotation(double[] q) {
        double x=q[0],y=q[1],z=q[2],w=q[3];
        return new double[]{1-2*y*y-2*z*z,2*x*y-2*z*w,2*x*z+2*y*w,0,
            2*x*y+2*z*w,1-2*x*x-2*z*z,2*y*z-2*x*w,0,
            2*x*z-2*y*w,2*y*z+2*x*w,1-2*x*x-2*y*y,0,0,0,0,1};
    }
    private static double[] local(AiNode n,Map<String,AiNodeAnim> channels,boolean last) {
        AiNodeAnim c=channels==null?null:channels.get(n.getName());
        if(c==null)return matrix(n.getTransform(WRAP));
        require(c.getNumPosKeys()>0&&c.getNumRotKeys()>0&&c.getNumScaleKeys()>0,
            "Incomplete transform track: "+n.getName());
        int p=last?c.getNumPosKeys()-1:0,r=last?c.getNumRotKeys()-1:0,s=last?c.getNumScaleKeys()-1:0;
        double[] m=rotation(quaternion(c,r));
        double[] scale={c.getScaleKeyX(s),c.getScaleKeyY(s),c.getScaleKeyZ(s)};
        for(int row=0;row<3;row++)for(int col=0;col<3;col++)m[row*4+col]*=scale[col];
        m[3]=c.getPosKeyX(p);m[7]=c.getPosKeyY(p);m[11]=c.getPosKeyZ(p);
        return m;
    }
    private static double[] world(AiNode n,Map<String,AiNodeAnim> channels,boolean last) {
        return multiply(n.getParent()==null?identity():world(n.getParent(),channels,last),local(n,channels,last));
    }
    private static void check(String file,double[] expectedPivot) throws Exception {
        AiScene scene=Jassimp.importFile(file,EnumSet.of(AiPostProcessSteps.TRIANGULATE,
            AiPostProcessSteps.JOIN_IDENTICAL_VERTICES));
        AiNode sceneRoot=scene.getSceneRoot(WRAP),rig=findNode(sceneRoot,ROOT);
        require(rig!=null,"Native vehicle skeleton marker missing: "+file);
        AiNode base=findNode(sceneRoot,BASE),hinge=findNode(sceneRoot,HINGE);
        require(base!=null&&hinge!=null&&descendant(base,rig)&&descendant(hinge,base),
            "Expected VehicleSkeleton > VehicleRoot > NWNomadDriverHinge hierarchy");
        require(scene.getNumAnimations()==1,"Expected exactly one embedded door take");
        AiAnimation animation=scene.getAnimations().get(0);
        String name=animation.getName();int bar=name.indexOf('|');
        if(bar>0)name=name.substring(bar+1);name=name.trim();
        require(CLIP.equals(name),"Native clip lookup mismatch: "+animation.getName());
        require(animation.getTicksPerSecond()>0&&animation.getDuration()>0,"Empty clip duration");
        double seconds=animation.getDuration()/animation.getTicksPerSecond();
        require(seconds>.9&&seconds<1.1,"Expected one-second closing clip, got "+seconds);
        Map<String,AiNodeAnim> channels=new HashMap<String,AiNodeAnim>();
        for(AiNodeAnim c:animation.getChannels())channels.put(c.getNodeName(),c);
        AiNodeAnim channel=channels.get(HINGE);
        require(channel!=null&&channel.getNumRotKeys()>=2,"Hinge rotation keys missing");
        double[] qa=quaternion(channel,0),qb=quaternion(channel,channel.getNumRotKeys()-1);
        double dot=0;for(int i=0;i<4;i++)dot+=qa[i]*qb[i];
        double angle=Math.toDegrees(2*Math.acos(Math.min(1,Math.abs(dot))));
        require(Math.abs(angle-Math.abs(OPEN_DEGREES))<.1,"Unexpected endpoint sweep, got "+angle);
        double[] hingeOpen=world(hinge,channels,false),hingeClosed=world(hinge,channels,true);
        double[] pivot=point(hingeClosed,0,0,0);
        double pivotDrift=distance(point(hingeOpen,0,0,0),pivot);
        require(pivotDrift<.001,"Hinge pivot moves during closing: "+pivotDrift);
        require(distance(pivot,expectedPivot)<.002,"Unexpected hinge pivot: got "+Arrays.toString(pivot)
            +", expected "+Arrays.toString(expectedPivot));
        double[] closedInverse=identity(),closedRotation=rotationOnly(hingeClosed);
        for(int r=0;r<3;r++)for(int c=0;c<3;c++)closedInverse[r*4+c]=closedRotation[c*4+r];
        double[] delta=multiply(rotationOnly(hingeOpen),closedInverse);
        require(Math.abs(delta[1])+Math.abs(delta[4])+Math.abs(delta[6])+Math.abs(delta[9])+Math.abs(delta[5]-1)<.001,
            "Door sweep is not about the exported vertical Y axis");
        double signedAngle=Math.toDegrees(Math.atan2(delta[2],delta[0]));
        require(Math.abs(signedAngle-OPEN_DEGREES)<.1,"Unexpected outward Y sweep, got "+signedAngle);
        require(scene.getNumMeshes()==1,"Door FBX must contain only its moving leaf mesh");
        AiMesh mesh=scene.getMeshes().get(0);
        require(mesh.hasNormals(),"Bundled Assimp discarded door normals");
        require(mesh.getNumVertices()>0&&mesh.getNumVertices()<65000,"Native vertex ceiling/empty mesh");
        require(mesh.hasTexCoords(0)&&mesh.hasTexCoords(1),"Atlas UV0/contact UV1 missing");
        float[] weights=new float[mesh.getNumVertices()];int receivers=0;
        AiBone hingeBone=null;
        for(AiBone b:mesh.getBones()) {
            require(HINGE.equals(b.getName())||b.getNumWeights()==0,"Non-rigid door weights: "+b.getName());
            if(HINGE.equals(b.getName()))hingeBone=b;
            for(AiBoneWeight w:b.getBoneWeights()) {
                require(w.getVertexId()>=0&&w.getVertexId()<weights.length,"Invalid weighted vertex index");
                require(Float.isFinite(w.getWeight())&&Math.abs(w.getWeight()-1)<.0001,"Non-unit rigid weight");
                weights[w.getVertexId()]+=w.getWeight();
            }
        }
        require(hingeBone!=null,"No imported hinge skin weights");
        AiNode meshOwner=meshNode(sceneRoot,0);require(meshOwner!=null,"Mesh owner node missing");
        double[] reference=world(meshOwner,null,true);
        double[] offset=matrix(hingeBone.getOffsetMatrix(WRAP));
        double[] closedSkin=multiply(hingeClosed,offset),openSkin=multiply(hingeOpen,offset);
        double closureError=0,maxTravel=0;
        for(int i=0;i<weights.length;i++) {
            require(Math.abs(weights[i]-1)<.0001,"Unweighted/multiply weighted vertex "+i);
            double x=mesh.getPositionX(i),y=mesh.getPositionY(i),z=mesh.getPositionZ(i);
            double[] closed=point(closedSkin,x,y,z);
            closureError=Math.max(closureError,distance(closed,point(reference,x,y,z)));
            maxTravel=Math.max(maxTravel,distance(closed,point(openSkin,x,y,z)));
            double nx=mesh.getNormalX(i),ny=mesh.getNormalY(i),nz=mesh.getNormalZ(i);
            require(Double.isFinite(nx+ny+nz)&&Math.abs(nx*nx+ny*ny+nz*nz-1)<.002,"Invalid door normal");
            for(int uv=0;uv<2;uv++)require(Float.isFinite(mesh.getTexCoordU(i,uv))&&Float.isFinite(mesh.getTexCoordV(i,uv)),"Invalid UV");
            float u=mesh.getTexCoordU(i,1),v=mesh.getTexCoordV(i,1);
            if(u<0)require(Math.abs(u+1)<.0001&&Math.abs(v+1)<.0001,"Invalid contact sentinel");
            else {require(u<=1.0001&&v>=0&&v<=.5001,"Contact UV outside mirrored half");receivers++;}
        }
        require(receivers>0,"No door contact receivers");
        require(closureError<.002,"Closed animation does not recover bind mesh: "+closureError);
        require(maxTravel>.1,"Clip changes rotations but does not move the leaf");
        System.out.printf(Locale.ROOT,"PASS %s: %s, vertices=%d, rigid weights=%d, contact receivers=%d, clip=%s %.3fs %.3fdeg Y, pivot=%s, pivot drift=%.6g, closure error=%.6g, max travel=%.6g%n",
            file,mesh.getName(),weights.length,weights.length,receivers,name,seconds,signedAngle,
            Arrays.toString(pivot),pivotDrift,closureError,maxTravel);
    }
    public static void main(final String[] args) throws Exception {
        if(args.length<2)throw new IllegalArgumentException("Expected native library, optional --pivot X Y Z, and door FBX paths");
        double[] pivot={Double.NaN,Double.NaN,Double.NaN};
        List<String> files=new ArrayList<String>();boolean hasPivot=false,hasSide=false;
        for(int i=1;i<args.length;i++) {
            if("--pivot".equals(args[i])) {
                if(hasPivot||i+3>=args.length)throw new IllegalArgumentException("Use --pivot X Y Z once");
                hasPivot=true;
                for(int axis=0;axis<3;axis++) {
                    pivot[axis]=Double.parseDouble(args[++i]);
                    if(!Double.isFinite(pivot[axis]))throw new IllegalArgumentException("Pivot must be finite");
                }
            } else if("--side".equals(args[i])) {
                if(hasSide||i+1>=args.length)throw new IllegalArgumentException("Use --side once");
                hasSide=true;String side=args[++i];
                if(!side.equals("Driver")&&!side.equals("Passenger")&&!side.equals("Rear"))
                    throw new IllegalArgumentException("Unknown door side: "+side);
                HINGE="NWNomad"+side+"Hinge";CLIP="NWNomad"+side+"Closing";
                OPEN_DEGREES=side.equals("Rear")?-80:(side.equals("Passenger")?75:-75);
            } else if("--clip".equals(args[i])) {
                if(i+1>=args.length)throw new IllegalArgumentException("Use --clip NAME");
                CLIP=args[++i];
                require(CLIP.matches("NWNomad(Compact|Motorhome)?(Driver|Passenger|Rear)Closing"),"Unknown family clip");
            } else if(args[i].startsWith("--"))throw new IllegalArgumentException("Unknown option: "+args[i]);
            else files.add(args[i]);
        }
        if(files.isEmpty())throw new IllegalArgumentException("No door FBX paths");
        if(!hasPivot)
            throw new IllegalArgumentException("Nomad checks require the original family pivot explicitly");
        Jassimp.setLibraryLoader(new JassimpLibraryLoader(){public void loadLibrary(){System.load(args[0]);}});
        for(String file:files)check(file,pivot);
    }
}
