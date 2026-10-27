"""Rasterize the actual staged crack function at small projected pane sizes.

Usage: python3 THIS CANDIDATE_SHADER_STAGE PREDECESSOR_SHADER_STAGE
An offline coverage/translation check, not native camera/Deck acceptance.
Full native-matrix/lighting checks remain in check-damage-shaders.py.
"""
from pathlib import Path
import hashlib,json,re,subprocess,sys

root=Path(__file__).resolve().parents[2]
stage,previous=map(lambda p:Path(p).resolve(),sys.argv[1:])
work=stage/'raster';assert not work.exists();work.mkdir()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for directory in (stage,previous):
    manifest=json.loads((directory/'manifest.json').read_text())['files']
    assert all(sha(directory/name)==digest for name,digest in manifest.items())
    fragment=(directory/'CortadoBody.frag').read_text()
    function=re.search(r'float cortadoCracks\(.*?(?=\nfloat cortadoHash)',fragment,re.S).group()
    output=work/('candidate.frag' if directory==stage else 'previous.frag')
    output.write_text('#version 120\nuniform vec2 pixels;\nuniform float shift;\nuniform float severe;\n'+function+'''
void main() {
    vec2 pane=(gl_FragCoord.xy+vec2(shift,0.0))/pixels*vec2(2.102,0.682)+vec2(-1.071,0.914);
    float crack=cortadoCracks(pane,severe);
    gl_FragColor=vec4(crack,crack,crack,1.0);
}
''')
(work/'raster.vert').write_text('#version 120\nattribute vec4 vertex;void main(){gl_Position=vertex;}\n')
source=(root/'tools/cortado/check-shaders.c').read_text().split('int main(')[0]
source+='''
int main(int argc,char **argv) {
    require(argc==3,"vertex and fragment arguments");
    CGLPixelFormatAttribute attrs[]={kCGLPFAAccelerated,kCGLPFAAllowOfflineRenderers,(CGLPixelFormatAttribute)0};
    CGLPixelFormatObj format=NULL;GLint count=0;CGLContextObj context=NULL;
    require(CGLChoosePixelFormat(attrs,&format,&count)==kCGLNoError&&count>0,"pixel format");
    require(CGLCreateContext(format,NULL,&context)==kCGLNoError,"context");
    CGLDestroyPixelFormat(format);CGLSetCurrentContext(context);
    GLuint p=glCreateProgram();glAttachShader(p,compile(GL_VERTEX_SHADER,argv[1]));glAttachShader(p,compile(GL_FRAGMENT_SHADER,argv[2]));
    glBindAttribLocation(p,0,"vertex");glLinkProgram(p);GLint linked;glGetProgramiv(p,GL_LINK_STATUS,&linked);require(linked,"link");glUseProgram(p);
    const GLfloat vertices[]={-1,-1,0,1,1,-1,0,1,-1,1,0,1,1,1,0,1};
    glVertexAttribPointer(0,4,GL_FLOAT,GL_FALSE,0,vertices);glEnableVertexAttribArray(0);
    GLuint target,frame;glGenTextures(1,&target);glGenFramebuffersEXT(1,&frame);glBindFramebufferEXT(GL_FRAMEBUFFER_EXT,frame);
    const int widths[]={32,48,64,96,128};
    for(int k=0;k<5;k++) {
        int w=widths[k],h=(int)(w*.682/2.102+.5);glActiveTexture(GL_TEXTURE0);glBindTexture(GL_TEXTURE_2D,target);
        glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA8,w,h,0,GL_RGBA,GL_UNSIGNED_BYTE,NULL);
        glFramebufferTexture2DEXT(GL_FRAMEBUFFER_EXT,GL_COLOR_ATTACHMENT0_EXT,GL_TEXTURE_2D,target,0);
        require(glCheckFramebufferStatusEXT(GL_FRAMEBUFFER_EXT)==GL_FRAMEBUFFER_COMPLETE_EXT,"target");glViewport(0,0,w,h);
        glUniform2f(glGetUniformLocation(p,"pixels"),w,h);
        unsigned char *data=malloc(w*h*4);
        for(int severe=0;severe<=1;severe++)for(int phase=0;phase<8;phase++) {
            glUniform1f(glGetUniformLocation(p,"severe"),severe);glUniform1f(glGetUniformLocation(p,"shift"),phase/8.0f);
            glClearColor(0,0,0,1);glClear(GL_COLOR_BUFFER_BIT);glDrawArrays(GL_TRIANGLE_STRIP,0,4);glFinish();
            glReadPixels(0,0,w,h,GL_RGBA,GL_UNSIGNED_BYTE,data);require(glGetError()==GL_NO_ERROR,"draw");
            long total=0;int visible=0;
            for(int i=0;i<w*h;i++){total+=data[i*4];if(data[i*4]>=32)visible++;}
            printf("%d %d %d %d %ld %d\\n",w,h,severe,phase,total,visible);
        }
        free(data);
    }
    CGLSetCurrentContext(NULL);CGLDestroyContext(context);return 0;
}
'''
(work/'raster.c').write_text(source)
subprocess.run(['clang','-Wno-deprecated-declarations',str(work/'raster.c'),'-framework','OpenGL','-o',str(work/'raster')],check=True)
records={}
for version in ('previous','candidate'):
    result=subprocess.run([str(work/'raster'),str(work/'raster.vert'),str(work/(version+'.frag'))],check=True,text=True,capture_output=True)
    (work/(version+'.txt')).write_text(result.stdout)
    records[version]=[list(map(int,line.split())) for line in result.stdout.splitlines()]
checks=[]
for width in (32,48,64,96,128):
    for severe in (0,1):
        before=[r for r in records['previous'] if r[0]==width and r[2]==severe]
        after=[r for r in records['candidate'] if r[0]==width and r[2]==severe]
        assert len(before)==len(after)==8
        mean=lambda rows:sum(r[4] for r in rows)/8
        gain=mean(after)/mean(before)
        fluctuation=(max(r[4] for r in after)-min(r[4] for r in after))/mean(after)
        assert gain>2.0,(width,severe,'cracks remain too thin',gain)
        assert fluctuation<.30,(width,severe,'subpixel translation is unstable',fluctuation)
        assert min(r[5] for r in after)>width*.20,'insufficient visible crack coverage'
        checks.append(dict(width=width,severe=severe,coverage_gain=gain,translation_range=fluctuation))
report=dict(candidate_manifest_sha256=sha(stage/'manifest.json'),previous_manifest_sha256=sha(previous/'manifest.json'),
            projected_living_pane_metres=[2.102,.682],subpixel_phases=8,checks=checks,native_game_acceptance=False)
(work/'checks.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
