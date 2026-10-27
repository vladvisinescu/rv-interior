/* Offline macOS OpenGL shader execution checks, not a PZ runtime result.
 * clang -Wno-deprecated-declarations THIS -framework OpenGL -o IGNORED_BINARY
 * BINARY COMPATIBILITY_VERTEX FRAGMENT
 * The caller translates B42 static-vertex attribute syntax to GLSL 120.
 */
#include <OpenGL/OpenGL.h>
#include <OpenGL/gl.h>
#include <OpenGL/glext.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static char *read_file(const char *path) {
    FILE *f=fopen(path,"rb");if(!f){perror(path);exit(1);}
    fseek(f,0,SEEK_END);long n=ftell(f);rewind(f);
    char *s=calloc((size_t)n+1,1);if(fread(s,1,n,f)!=(size_t)n)exit(1);
    fclose(f);return s;
}
static GLuint compile(GLenum type,const char *path) {
    const char *source=read_file(path);GLuint shader=glCreateShader(type);
    glShaderSource(shader,1,&source,NULL);glCompileShader(shader);free((void*)source);
    GLint ok;glGetShaderiv(shader,GL_COMPILE_STATUS,&ok);
    if(!ok){char log[8192];glGetShaderInfoLog(shader,sizeof(log),NULL,log);fprintf(stderr,"%s: %s\n",path,log);exit(1);}
    return shader;
}
static void v3(GLuint p,const char *name,float x,float y,float z) {
    glUniform3f(glGetUniformLocation(p,name),x,y,z);
}
static void tex(GLuint p,int unit,const char *name,float r,float g,float b,float a) {
    GLubyte pixel[4]={(GLubyte)(r*255+.5),(GLubyte)(g*255+.5),(GLubyte)(b*255+.5),(GLubyte)(a*255+.5)};
    GLuint texture;glGenTextures(1,&texture);glActiveTexture(GL_TEXTURE0+unit);glBindTexture(GL_TEXTURE_2D,texture);
    glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_NEAREST);glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_NEAREST);
    glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA8,1,1,0,GL_RGBA,GL_UNSIGNED_BYTE,pixel);
    glUniform1i(glGetUniformLocation(p,name),unit);
}
static void sample(GLuint p,GLubyte out[4]) {
    glClearColor(0,0,0,0);glClear(GL_COLOR_BUFFER_BIT);
    glDrawArrays(GL_TRIANGLE_STRIP,0,4);glFinish();glReadPixels(0,0,1,1,GL_RGBA,GL_UNSIGNED_BYTE,out);
    if(glGetError()!=GL_NO_ERROR){fprintf(stderr,"OpenGL draw failed\n");exit(1);}
}
static void require(int ok,const char *message) {if(!ok){fprintf(stderr,"FAIL %s\n",message);exit(1);}}
int main(int argc,char **argv) {
    if(argc!=3 && argc!=4)return 2;
    int skinned=argc==4 && strcmp(argv[3],"skinned")==0;
    int uvAttribute=skinned?4:2, surfaceAttribute=skinned?5:3;
    const char *poseUniform=skinned?"MatrixPalette[1]":"transform";
    GLboolean poseTranspose=skinned?GL_TRUE:GL_FALSE;
    CGLPixelFormatAttribute attrs[]={kCGLPFAAccelerated,kCGLPFAAllowOfflineRenderers,(CGLPixelFormatAttribute)0};
    CGLPixelFormatObj format=NULL;GLint count=0;CGLContextObj context=NULL;
    require(CGLChoosePixelFormat(attrs,&format,&count)==kCGLNoError && count>0,"offline pixel format");
    require(CGLCreateContext(format,NULL,&context)==kCGLNoError,"offline context");
    CGLDestroyPixelFormat(format);CGLSetCurrentContext(context);
    GLuint p=glCreateProgram();glAttachShader(p,compile(GL_VERTEX_SHADER,argv[1]));glAttachShader(p,compile(GL_FRAGMENT_SHADER,argv[2]));
    glBindAttribLocation(p,0,"vertex");glBindAttribLocation(p,1,"normal");glBindAttribLocation(p,uvAttribute,"uv");glBindAttribLocation(p,surfaceAttribute,"uv2");
    if(skinned){glBindAttribLocation(p,2,"boneWeights");glBindAttribLocation(p,3,"boneIndices");}glLinkProgram(p);
    GLint linked;glGetProgramiv(p,GL_LINK_STATUS,&linked);
    if(!linked){char log[8192];glGetProgramInfoLog(p,sizeof(log),NULL,log);fprintf(stderr,"%s\n",log);return 1;}
    glUseProgram(p);
    const GLfloat identity[]={1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1};
    glUniformMatrix4fv(glGetUniformLocation(p,"ModelViewProjection"),1,GL_FALSE,identity);
    glUniformMatrix4fv(glGetUniformLocation(p,poseUniform),1,poseTranspose,identity);
    glUniform1f(glGetUniformLocation(p,"targetDepth"),.5);
    glUniform4f(glGetUniformLocation(p,"TexturePainColor"),0,0,1,1);
    glUniform1f(glGetUniformLocation(p,"Alpha"),1);
    v3(p,"TintColour",1,1,1);v3(p,"ReflectionParam",.5,.4,.4);
    for(int i=0;i<5;i++){char key[64];snprintf(key,sizeof(key),"Light%dDirection",i);v3(p,key,0,0,1);snprintf(key,sizeof(key),"Light%dColour",i);v3(p,key,0,0,0);}
    GLuint target,frame;glGenTextures(1,&target);glBindTexture(GL_TEXTURE_2D,target);
    glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA8,1,1,0,GL_RGBA,GL_UNSIGNED_BYTE,NULL);
    glGenFramebuffersEXT(1,&frame);glBindFramebufferEXT(GL_FRAMEBUFFER_EXT,frame);
    glFramebufferTexture2DEXT(GL_FRAMEBUFFER_EXT,GL_COLOR_ATTACHMENT0_EXT,GL_TEXTURE_2D,target,0);
    require(glCheckFramebufferStatusEXT(GL_FRAMEBUFFER_EXT)==GL_FRAMEBUFFER_COMPLETE_EXT,"render target");glViewport(0,0,1,1);
    const GLfloat vertices[]={-1,-1,0,1, 1,-1,0,1, -1,1,0,1, 1,1,0,1};
    GLfloat normals[]={0,0,1,0, 0,0,1,0, 0,0,1,0, 0,0,1,0};
    const GLfloat uvs[]={.65,.03125,.65,.03125,.65,.03125,.65,.03125};
    glVertexAttribPointer(0,4,GL_FLOAT,GL_FALSE,0,vertices);glEnableVertexAttribArray(0);
    glVertexAttribPointer(1,4,GL_FLOAT,GL_FALSE,0,normals);glEnableVertexAttribArray(1);
    glVertexAttribPointer(uvAttribute,2,GL_FLOAT,GL_FALSE,0,uvs);glEnableVertexAttribArray(uvAttribute);
    if(skinned){
        glVertexAttrib4f(2,1,0,0,0);glVertexAttrib4f(3,1,0,0,0);
        require(glGetUniformLocation(p,"MatrixPalette[0]")>=0,"native bone palette must be active");
    }
    glVertexAttrib2f(surfaceAttribute,.5,.25);
    int wheel=strstr(argv[2],"Wheel")!=NULL;
    tex(p,0,wheel?"Texture":"Texture0",.3,.32,.34,1);
    if(!wheel){
        tex(p,1,"TextureMask",.125,.125,.125,.6);tex(p,2,"TextureLights",1,.87,.64,0);
        tex(p,3,"TextureRust",0,0,0,0);
        require(glGetUniformLocation(p,"TextureRust")>=0,"active TextureRust must preserve native vehicle classification");
        require(glGetUniformLocation(p,"TextureReflectionA")==-1 && glGetUniformLocation(p,"TextureReflectionB")==-1,
            "custom shader must not depend on skybox units skipped by OpenGL21/reflections-off");
    }
    GLubyte pixel[4];v3(p,"AmbientColour",0,0,0);sample(p,pixel);
    require(pixel[0]==0 && pixel[1]==0 && pixel[2]==0 && pixel[3]==255,"unlit material must stay dark and opaque");
    v3(p,"AmbientColour",.6,.6,.6);sample(p,pixel);require(pixel[0]>20 && pixel[0]<230,"bounded daylight material");
    // Scene ambient is already bright in B42. Roof, side and underside must
    // retain form without inventing a directional sun or an emissive floor.
    v3(p,"AmbientColour",1,1,1);
    for(int i=0;i<4;i++){normals[i*4]=0;normals[i*4+1]=1;normals[i*4+2]=0;}
    sample(p,pixel);int roof=pixel[0];
    for(int i=0;i<4;i++){normals[i*4+1]=-1;}
    sample(p,pixel);int underside=pixel[0];
    for(int i=0;i<4;i++){normals[i*4+1]=0;normals[i*4+2]=1;}
    sample(p,pixel);int side=pixel[0];
    require(roof>side+12 && side>underside+8,"scene ambient must retain hemisphere contrast");
    // Move the actual supplied local light through opposite directions. No
    // absolute dot products or fixed face multiplier may light the back face.
    v3(p,"AmbientColour",0,0,0);v3(p,"Light0Colour",.65,.65,.65);
    v3(p,"Light0Direction",0,0,1);sample(p,pixel);int facing=pixel[0];
    v3(p,"Light0Direction",0,0,-1);sample(p,pixel);
    require(facing>30 && pixel[0]==0,"local light must respect face direction");
    // Native transform must affect normals as well as positions. This rotation
    // leaves the test plane drawable while reversing its Z normal.
    GLfloat turned[]={-1,0,0,0,0,1,0,0,0,0,-1,0,0,0,0,1};
    glUniformMatrix4fv(glGetUniformLocation(p,poseUniform),1,poseTranspose,turned);
    sample(p,pixel);require(pixel[0]>30,"transformed normal must face reversed local light");
    glUniformMatrix4fv(glGetUniformLocation(p,poseUniform),1,poseTranspose,identity);
    if(skinned){
        GLfloat moved[16];memcpy(moved,identity,sizeof(moved));moved[3]=4; // Native row-form palette is uploaded with transpose=true.
        glUniformMatrix4fv(glGetUniformLocation(p,poseUniform),1,poseTranspose,moved);
        sample(p,pixel);require(pixel[3]==0,"bone pose must move door positions outside the old aperture");
        glUniformMatrix4fv(glGetUniformLocation(p,poseUniform),1,poseTranspose,identity);
    }
    v3(p,"Light0Colour",0,0,0);v3(p,"AmbientColour",.6,.6,.6);
    if(!wheel){
        // The unique contact atlas uses native UV2 and affects ambient only.
        // Unbaked small fittings explicitly retain ordinary illumination.
        v3(p,"AmbientColour",1,1,1);sample(p,pixel);int openSurface=pixel[0];
        tex(p,3,"TextureRust",0,0,0,1);sample(p,pixel);
        require(openSurface>pixel[0]+15,"contact bake must shade ambient recesses");
        glVertexAttrib2f(surfaceAttribute,-1,-1);sample(p,pixel);
        require(pixel[0]==openSurface,"unbaked UV2 sentinel must not darken fittings");
        glVertexAttrib2f(surfaceAttribute,.5,.25);v3(p,"AmbientColour",0,0,0);
        v3(p,"Light0Direction",0,0,1);v3(p,"Light0Colour",.65,.65,.65);
        sample(p,pixel);int litContact=pixel[0];
        tex(p,3,"TextureRust",1,1,1,1);sample(p,pixel);
        require(pixel[0]==litContact,"baked contact must not alter native direct light");
        v3(p,"Light0Colour",0,0,0);v3(p,"AmbientColour",.6,.6,.6);
        const float opticalMasks[][3]={{.375,.125,.875},{.125,.5,.875},{.875,.5,.125}};
        for(int i=0;i<3;i++){
            tex(p,1,"TextureMask",opticalMasks[i][0],opticalMasks[i][1],opticalMasks[i][2],.24);
            tex(p,3,"TextureRust",1,1,1,1);sample(p,pixel);int cleanOptical=pixel[0];
            tex(p,3,"TextureRust",0,0,0,1);sample(p,pixel);
            require(pixel[0]==cleanOptical,"thin optical layers must not acquire baked self-occlusion speckle");
        }
        // Orthographic camera orientation must move a real local highlight;
        // it must not be inferred from projected fragment positions.
        tex(p,1,"TextureMask",.875,.5,.125,.12);
        v3(p,"AmbientColour",0,0,0);v3(p,"Light0Colour",.65,.65,.65);
        sample(p,pixel);int faceOnHighlight=pixel[0];
        const GLfloat oblique[]={.5,0,-.8660254,0,0,1,0,0,.8660254,0,.5,0,0,0,0,1};
        glUniformMatrix4fv(glGetUniformLocation(p,"ModelViewProjection"),1,GL_FALSE,oblique);
        sample(p,pixel);require(faceOnHighlight>pixel[0]+10,"local sheen must follow orthographic view direction");
        glUniformMatrix4fv(glGetUniformLocation(p,"ModelViewProjection"),1,GL_FALSE,identity);
        v3(p,"Light0Colour",0,0,0);v3(p,"AmbientColour",.6,.6,.6);
        tex(p,1,"TextureMask",.125,.125,.125,.6);
        tex(p,3,"TextureRust",0,0,0,0);
        // Changing the environment must not turn paint into glass.
        tex(p,4,"TextureReflectionA",0,0,0,1);tex(p,5,"TextureReflectionB",0,0,0,1);
        sample(p,pixel);int paintBlack=pixel[0];
        tex(p,4,"TextureReflectionA",1,1,1,1);tex(p,5,"TextureReflectionB",1,1,1,1);
        sample(p,pixel);require(pixel[0]==paintBlack,"paint must not reflect environment");
        tex(p,1,"TextureMask",.375,.875,.125,.94);sample(p,pixel);int rubber=pixel[0];
        tex(p,1,"TextureMask",.875,.375,.125,.96);sample(p,pixel);
        require(pixel[0]==rubber,"cloth and rubber must stay matte");
        v3(p,"Light0Direction",0,0,1);v3(p,"Light0Colour",.8,.8,.8);
        tex(p,1,"TextureMask",.125,.75,.875,.2);sample(p,pixel);int smoothMetal=pixel[0];
        tex(p,1,"TextureMask",.125,.75,.875,.95);sample(p,pixel);
        require(smoothMetal>pixel[0],"roughness must subdue metal local sheen");
        v3(p,"Light0Colour",0,0,0);
        for(int i=0;i<2;i++){
            tex(p,1,"TextureMask",i?.875:.125,.5,i?.125:.875,.24);
            v3(p,"AmbientColour",0,0,0);sample(p,pixel);
            require(pixel[0]==0 && pixel[1]==0 && pixel[2]==0,"glass and mirror must not glow in darkness");
        }
        v3(p,"AmbientColour",.6,.6,.6);
        v3(p,"Light0Colour",.8,.8,.8);
        tex(p,1,"TextureMask",.375,.875,.125,.94);sample(p,pixel);rubber=pixel[0];
        tex(p,1,"TextureMask",.125,.75,.875,.64);sample(p,pixel);require(pixel[0]>rubber,"metal must have more local sheen than rubber");
        v3(p,"Light0Colour",0,0,0);
        tex(p,0,"Texture0",.055,.075,.085,1);tex(p,1,"TextureMask",.125,.5,.875,.24);sample(p,pixel);
        require(pixel[3]==255,"opaque smoked window must remain opaque in rendered output");
        require(pixel[0]<20 && pixel[1]<20 && pixel[2]<20,"smoked windows must retain their dark tint in daylight");
        glUniform4f(glGetUniformLocation(p,"TexturePainColor"),0,0,1,.25);sample(p,pixel);
        require(pixel[3]>=63 && pixel[3]<=65,"opaque windows must retain native vehicle fading");
        glUniform4f(glGetUniformLocation(p,"TexturePainColor"),0,0,1,1);
        if(skinned){
            float uninstall[16]={0};uninstall[2]=1;
            glUniformMatrix4fv(glGetUniformLocation(p,"TextureUninstall1"),1,GL_TRUE,uninstall);
            sample(p,pixel);require(pixel[3]==0,"native missing/smashed/open driver window must remove only its glass");
            tex(p,1,"TextureMask",.125,.125,.125,.6);sample(p,pixel);
            require(pixel[3]==255,"missing driver glass must preserve the opaque metal door leaf");
            uninstall[2]=0;glUniformMatrix4fv(glGetUniformLocation(p,"TextureUninstall1"),1,GL_TRUE,uninstall);
        }
        v3(p,"AmbientColour",0,0,0);tex(p,0,"Texture0",.2,.27,.28,1);tex(p,1,"TextureMask",.75,0,0,.25);tex(p,2,"TextureLights",1,.87,.64,1);
        float bulbs[16]={0};glUniformMatrix4fv(glGetUniformLocation(p,"TextureLightsEnables2"),1,GL_FALSE,bulbs);
        sample(p,pixel);require(pixel[0]==0,"disabled bulb must not emit");bulbs[2]=1;
        glUniformMatrix4fv(glGetUniformLocation(p,"TextureLightsEnables2"),1,GL_FALSE,bulbs);
        sample(p,pixel);require(pixel[0]>240 && pixel[1]>200,"native enabled bulb must illuminate lens at night");
        tex(p,1,"TextureMask",.25,0,0,.25);sample(p,pixel);
        require(pixel[0]==0,"left bulb must not enable the right roof-light bank");
        bulbs[2]=0;bulbs[1]=1;
        glUniformMatrix4fv(glGetUniformLocation(p,"TextureLightsEnables2"),1,GL_FALSE,bulbs);
        sample(p,pixel);require(pixel[0]>240 && pixel[1]>200,"right native bulb must illuminate its roof-light bank");
        tex(p,1,"TextureMask",.75,0,0,.25);sample(p,pixel);
        require(pixel[0]==0,"right bulb must not enable the left roof-light bank");
    }
    printf("PASS %s%s: compile/link, hemisphere, directed/transformed light and offscreen illumination%s\n",argv[2],skinned?" (skinned door)":"",wheel?"":"/material/opacity/bulb checks");
    CGLSetCurrentContext(NULL);CGLDestroyContext(context);return 0;
}
