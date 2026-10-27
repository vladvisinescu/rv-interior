/* Offline execution of the installed motorhome shader; no game launches.
 * Reuse only the small CGL/texture/draw helpers from the Cortado harness.
 * The material contract here is deliberately different: transparent cab and
 * living glazing and legacy rust. Optional contact checks use mask alpha/UV2.
 */
#define main cortado_harness_unused_main
#include "../cortado/check-shaders.c"
#undef main

int main(int argc, char **argv) {
    if(argc!=3 && argc!=4)return 2;
    int contact=argc==4;
    int door=contact && strcmp(argv[3],"--door")==0;
    int uvAttribute=door?4:2, contactAttribute=door?5:3;
    const char *poseUniform=door?"MatrixPalette[1]":"transform";
    GLboolean poseTranspose=door?GL_TRUE:GL_FALSE;
    CGLPixelFormatAttribute attrs[]={kCGLPFAAccelerated,kCGLPFAAllowOfflineRenderers,(CGLPixelFormatAttribute)0};
    CGLPixelFormatObj format=NULL;GLint count=0;CGLContextObj context=NULL;
    require(CGLChoosePixelFormat(attrs,&format,&count)==kCGLNoError && count>0,"offline pixel format");
    require(CGLCreateContext(format,NULL,&context)==kCGLNoError,"offline context");
    CGLDestroyPixelFormat(format);CGLSetCurrentContext(context);
    GLuint p=glCreateProgram();glAttachShader(p,compile(GL_VERTEX_SHADER,argv[1]));glAttachShader(p,compile(GL_FRAGMENT_SHADER,argv[2]));
    glBindAttribLocation(p,0,"vertex");glBindAttribLocation(p,1,"normal");glBindAttribLocation(p,uvAttribute,"uv");glBindAttribLocation(p,contactAttribute,"uv2");
    if(door){glBindAttribLocation(p,2,"boneWeights");glBindAttribLocation(p,3,"boneIndices");}glLinkProgram(p);
    GLint linked;glGetProgramiv(p,GL_LINK_STATUS,&linked);
    if(!linked){char log[8192];glGetProgramInfoLog(p,sizeof(log),NULL,log);fprintf(stderr,"%s\n",log);return 1;}
    glUseProgram(p);
    if(contact)require(glGetAttribLocation(p,"uv2")>=0,"active contact UV2 attribute");
    require(glGetUniformLocation(p,"TextureRust")>=0,"active rust sampler preserves native vehicle classification");
    require(glGetUniformLocation(p,"TextureReflectionA")==-1 && glGetUniformLocation(p,"TextureReflectionB")==-1,
            "must not depend on skybox units skipped by native OpenGL21/reflections-off");
    const GLfloat identity[]={1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1};
    glUniformMatrix4fv(glGetUniformLocation(p,"ModelViewProjection"),1,GL_FALSE,identity);
    glUniformMatrix4fv(glGetUniformLocation(p,poseUniform),1,poseTranspose,identity);
    glUniform1f(glGetUniformLocation(p,"targetDepth"),.5);
    glUniform4f(glGetUniformLocation(p,"TexturePainColor"),0,0,1,1);
    glUniform1f(glGetUniformLocation(p,"TextureRustA"),0);
    v3(p,"TintColour",1,1,1);
    for(int i=0;i<5;i++){char key[64];snprintf(key,sizeof(key),"Light%dDirection",i);v3(p,key,0,0,1);snprintf(key,sizeof(key),"Light%dColour",i);v3(p,key,0,0,0);}
    GLuint target,frame;glGenTextures(1,&target);glBindTexture(GL_TEXTURE_2D,target);
    glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA8,1,1,0,GL_RGBA,GL_UNSIGNED_BYTE,NULL);
    glGenFramebuffersEXT(1,&frame);glBindFramebufferEXT(GL_FRAMEBUFFER_EXT,frame);
    glFramebufferTexture2DEXT(GL_FRAMEBUFFER_EXT,GL_COLOR_ATTACHMENT0_EXT,GL_TEXTURE_2D,target,0);
    require(glCheckFramebufferStatusEXT(GL_FRAMEBUFFER_EXT)==GL_FRAMEBUFFER_COMPLETE_EXT,"render target");glViewport(0,0,1,1);
    const GLfloat vertices[]={-1,-1,0,1,1,-1,0,1,-1,1,0,1,1,1,0,1};
    GLfloat normals[]={0,0,1,0,0,0,1,0,0,0,1,0,0,0,1,0};
    glVertexAttribPointer(0,4,GL_FLOAT,GL_FALSE,0,vertices);glEnableVertexAttribArray(0);
    glVertexAttribPointer(1,4,GL_FLOAT,GL_FALSE,0,normals);glEnableVertexAttribArray(1);glVertexAttrib2f(uvAttribute,.5,.5);
    if(door){glVertexAttrib4f(2,1,0,0,0);glVertexAttrib4f(3,1,0,0,0);require(glGetUniformLocation(p,"MatrixPalette[0]")>=0,"active native bone palette");}
    glVertexAttrib2f(contactAttribute,-1,-1);
    tex(p,0,"Texture0",.3,.32,.34,1);tex(p,1,"TextureMask",0,0,0,1);
    tex(p,2,"TextureLights",1,.87,.64,0);tex(p,3,"TextureRust",0,0,0,0);
    GLubyte pixel[4];v3(p,"AmbientColour",0,0,0);sample(p,pixel);
    require(pixel[0]==0 && pixel[1]==0 && pixel[2]==0 && pixel[3]==255,"unlit solid stays black/opaque");
    v3(p,"AmbientColour",1,1,1);
    for(int i=0;i<4;i++){normals[i*4+1]=1;normals[i*4+2]=0;}
    sample(p,pixel);int roof=pixel[0];
    for(int i=0;i<4;i++)normals[i*4+1]=-1;
    sample(p,pixel);int underside=pixel[0];
    for(int i=0;i<4;i++){normals[i*4+1]=0;normals[i*4+2]=1;}
    sample(p,pixel);int side=pixel[0];
    require(roof>side+12 && side>underside+8,"bounded roof/side/underside ambient exposure");
    if(contact){
        glVertexAttrib2f(contactAttribute,.5,.25);tex(p,1,"TextureMask",0,0,0,0);sample(p,pixel);
        require(pixel[0]<side-15 && pixel[0]>=side*.56,"bounded mask-alpha contact affects ambient");
        glVertexAttrib2f(contactAttribute,-1,-1);sample(p,pixel);require(pixel[0]==side,"unbaked sentinel stays neutral");
        glVertexAttrib2f(contactAttribute,.5,.25);
    }
    v3(p,"AmbientColour",0,0,0);v3(p,"Light0Direction",0,0,1);v3(p,"Light0Colour",.65,.65,.65);
    sample(p,pixel);int facing=pixel[0];require(facing>=49 && facing<=51,"direct light is independent of ambient exposure");
    v3(p,"Light0Direction",0,0,-1);sample(p,pixel);require(pixel[0]==0,"opposed direct light stays dark");
    const GLfloat turned[]={-1,0,0,0,0,1,0,0,0,0,-1,0,0,0,0,1};
    glUniformMatrix4fv(glGetUniformLocation(p,poseUniform),1,poseTranspose,turned);
    sample(p,pixel);require(pixel[0]==facing,"native transform rotates normal response");
    glUniformMatrix4fv(glGetUniformLocation(p,poseUniform),1,poseTranspose,identity);
    if(door){GLfloat moved[16];memcpy(moved,identity,sizeof(moved));moved[3]=4;
        glUniformMatrix4fv(glGetUniformLocation(p,poseUniform),1,poseTranspose,moved);sample(p,pixel);
        require(pixel[3]==0,"native transposed bone pose moves the leaf");
        glUniformMatrix4fv(glGetUniformLocation(p,poseUniform),1,poseTranspose,identity);}
    v3(p,"Light0Direction",0,0,1);
    tex(p,1,"TextureMask",.875,.5,.125,1);sample(p,pixel);int mirror=pixel[0];
    const GLfloat oblique[]={.5,0,-.8660254,0,0,1,0,0,.8660254,0,.5,0,0,0,0,1};
    glUniformMatrix4fv(glGetUniformLocation(p,"ModelViewProjection"),1,GL_FALSE,oblique);
    sample(p,pixel);require(mirror>pixel[0]+10,"optical highlight follows orthographic camera");
    glUniformMatrix4fv(glGetUniformLocation(p,"ModelViewProjection"),1,GL_FALSE,identity);
    v3(p,"Light0Colour",0,0,0);
    for(int optic=0;optic<2;optic++){
        tex(p,1,"TextureMask",optic?.875:.125,.5,optic?.125:.875,1);sample(p,pixel);
        require(pixel[0]==0 && pixel[1]==0 && pixel[2]==0,"optics cannot glow without scene light");
    }
    v3(p,"AmbientColour",.6,.6,.6);tex(p,1,"TextureMask",.125,.5,.875,1);
    tex(p,0,"Texture0",.3,.32,.34,.55);sample(p,pixel);require(pixel[3]>=139 && pixel[3]<=141,"accepted cab alpha .55");
    if(contact){
        int cab=pixel[0];tex(p,1,"TextureMask",.125,.5,.875,0);sample(p,pixel);
        require(pixel[0]==cab,"optical glazing excluded from contact response");
    }
    tex(p,0,"Texture0",.3,.32,.34,.62);sample(p,pixel);require(pixel[3]>=157 && pixel[3]<=159,"accepted living alpha .62");
    glUniform4f(glGetUniformLocation(p,"TexturePainColor"),0,0,1,.25);sample(p,pixel);
    require(pixel[3]>=39 && pixel[3]<=40,"native vehicle fading multiplies glazing alpha");
    glUniform4f(glGetUniformLocation(p,"TexturePainColor"),0,0,1,1);
    tex(p,0,"Texture0",.3,.32,.34,1);tex(p,1,"TextureMask",0,0,0,1);sample(p,pixel);int original=pixel[0];
    tex(p,3,"TextureRust",.02,.02,.02,1);glUniform1f(glGetUniformLocation(p,"TextureRustA"),1);sample(p,pixel);
    require(original>pixel[0]+15,"legacy rust color/strength remains supported");
    glUniform1f(glGetUniformLocation(p,"TextureRustA"),0);sample(p,pixel);require(pixel[0]==original,"zero rust strength preserves paint");
    v3(p,"AmbientColour",0,0,0);tex(p,2,"TextureLights",1,.87,.64,1);
    const float zones[][3]={{.25,0,0},{.75,0,0},{0,.75,0},{0,.25,0},{.5,.25,0},{.5,.75,0}};
    const int enable[]={1,2,3,4,5,6};
    for(int zone=0;zone<6;zone++){
        tex(p,1,"TextureMask",zones[zone][0],zones[zone][1],zones[zone][2],contact?0:1);
        for(int bulb=0;bulb<6;bulb++){
            float bulbs[16]={0};bulbs[enable[bulb]]=1;
            glUniformMatrix4fv(glGetUniformLocation(p,"TextureLightsEnables2"),1,GL_FALSE,bulbs);sample(p,pixel);
            int expected=(zone==bulb)?255:((zone==4 && bulb==2)||(zone==5 && bulb==3)?89:0);
            require(abs((int)pixel[0]-expected)<=1,"six independent head/tail/brake channels and dim tail contribution");
        }
    }
    printf("PASS motorhome: compile/link; no skybox dependency; ambient/direct/transformed lighting; optical view/darkness; cab/living alpha/fade; legacy rust; all six lamp roles%s\n",contact?"; bounded mask-alpha contact, sentinel and optical exclusion":"");
    CGLSetCurrentContext(NULL);CGLDestroyContext(context);return 0;
}
