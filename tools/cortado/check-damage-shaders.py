"""Execute staged damage fragments with native matrix layouts in macOS OpenGL.

Usage: python3 tools/cortado/check-damage-shaders.py SHADER_STAGE NATIVE_POINTS_TSV
Use check-native-glazing.py's actual B42 imported points. Preserve the shipped
vertex coordinate expression in the probe; never bypass handedness recovery.
"""
from pathlib import Path
import hashlib,json,re,subprocess,sys

ROOT=Path(__file__).resolve().parents[2];stage=Path(sys.argv[1]).resolve()
fixture=Path(sys.argv[2]).resolve()
native=[line.split('\t') for line in fixture.read_text().splitlines()]
assert len(native)>1000 and all(len(row)==5 for row in native)
checks=json.loads(fixture.with_name('checks.json').read_text())
assert checks['omitted_handedness_rejected'] and len(checks['assets'])==24
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
assert sha(fixture)==checks['native_points_sha256']
assert all(sha((ROOT/'packages/Cortado')/'common/media/models_X/vehicles'/(a['model']+'.fbx'))==a['sha256'] for a in checks['assets'])
assert {row[0] for row in native}=={str((ROOT/'packages/Cortado')/'common/media/models_X/vehicles'/(a['model']+'.fbx')) for a in checks['assets']}
work=stage/'offscreen';work.mkdir(exist_ok=True)
extra=r'''
    {
        const float points[][3]={{1.9,12.2,-25.5},{1.9,12.2,27},{-12,12.2,-19},{12,12.2,-19},{-11.7,12.2,1.9},{11.7,12.2,1.9}};
        const int cells[]={10,14,2,9,6,13};
        int selectedPane=-1;
        if(strstr(argv[2],"DriverDoor"))selectedPane=2;
        else if(strstr(argv[2],"PassengerDoor"))selectedPane=3;
        else if(strstr(argv[2],"RearDoor"))selectedPane=1;
        float states[16]={0};
        const char *matrices[]={"TextureUninstall1","TextureUninstall2","TextureDamage1Enables1","TextureDamage1Enables2","TextureDamage2Enables1","TextureDamage2Enables2","TextureLightsEnables2"};
        for(int m=0;m<7;m++)glUniformMatrix4fv(glGetUniformLocation(p,matrices[m]),1,GL_TRUE,states);
        tex(p,0,"Texture0",.055,.075,.085,1);tex(p,1,"TextureMask",.125,.5,.875,.24);tex(p,2,"TextureLights",0,0,0,0);
        v3(p,"AmbientColour",1,1,1);v3(p,"Light0Colour",0,0,0);
        /* ACTUAL_NATIVE_CORNERS */
        for(int pane=0;pane<6;pane++) {
            if(selectedPane>=0 && pane!=selectedPane)continue;
            v3(p,"CortadoProbeLocal",points[pane][0],points[pane][1],points[pane][2]);
            sample(p,pixel);require(pixel[3]==255 && pixel[0]<20,"intact glass appearance");int intact=pixel[0];
            states[cells[pane]]=1;
            glUniformMatrix4fv(glGetUniformLocation(p,"TextureDamage1Enables1"),1,GL_TRUE,states);
            sample(p,pixel);require(pixel[3]==255 && pixel[0]>intact+15,"native moderate condition must show cracks");
            v3(p,"AmbientColour",0,0,0);sample(p,pixel);require(pixel[0]==0&&pixel[1]==0&&pixel[2]==0,"cracks must remain unlit in darkness");
            v3(p,"AmbientColour",1,1,1);
            states[cells[pane]]=0;
            glUniformMatrix4fv(glGetUniformLocation(p,"TextureDamage1Enables1"),1,GL_TRUE,states);
            for(int removed=0;removed<6;removed++) {
                states[cells[removed]]=1;
                glUniformMatrix4fv(glGetUniformLocation(p,"TextureUninstall1"),1,GL_TRUE,states);
                sample(p,pixel);require(pixel[3]==(pane==removed?0:255),"native window uninstall must affect only the correct pane");
                states[cells[removed]]=0;
            }
            glUniformMatrix4fv(glGetUniformLocation(p,"TextureUninstall1"),1,GL_TRUE,states);
        }
        // A wrong/transposed matrix cell must not remove any pane above.
        states[3]=1;glUniformMatrix4fv(glGetUniformLocation(p,"TextureUninstall1"),1,GL_TRUE,states);
        for(int pane=0;pane<6;pane++) {
            if(selectedPane>=0 && pane!=selectedPane)continue;
            v3(p,"CortadoProbeLocal",points[pane][0],points[pane][1],points[pane][2]);sample(p,pixel);
            require(pixel[3]==255,"unrelated native uninstall cell removed glazing");
        }
        states[3]=0;glUniformMatrix4fv(glGetUniformLocation(p,"TextureUninstall1"),1,GL_TRUE,states);
        tex(p,0,"Texture0",.3,.32,.34,1);tex(p,1,"TextureMask",.125,.125,.125,.6);
        int changed=0,progressed=0,bodyCell=4,bodySet=1;
        // Independent B42 part-matrix expectation, not generated shader metadata.
        if(strstr(argv[2],"DriverDoor"))bodyCell=1;
        else if(strstr(argv[2],"PassengerDoor"))bodyCell=8;
        else if(strstr(argv[2],"RearDoor")){bodyCell=10;bodySet=2;}
        else if(strstr(argv[2],"ServicePanels")||strstr(argv[2],"FrontAssembly")){bodyCell=6;bodySet=2;}
        const char *minorUniform=bodySet==1?"TextureDamage1Enables1":"TextureDamage1Enables2";
        const char *majorUniform=bodySet==1?"TextureDamage2Enables1":"TextureDamage2Enables2";
        for(int x=0;x<12;x++)for(int y=0;y<12;y++) {
            v3(p,"CortadoProbeLocal",-11.7,5+y*.7,-9+x*1.4);
            sample(p,pixel);int healthy=pixel[0];
            states[bodyCell]=1;glUniformMatrix4fv(glGetUniformLocation(p,minorUniform),1,GL_TRUE,states);
            sample(p,pixel);int minor=pixel[0];if(minor!=healthy)changed++;
            states[bodyCell]=0;glUniformMatrix4fv(glGetUniformLocation(p,minorUniform),1,GL_TRUE,states);
            states[bodyCell]=1;glUniformMatrix4fv(glGetUniformLocation(p,majorUniform),1,GL_TRUE,states);
            sample(p,pixel);if(pixel[0]!=minor)progressed++;
            states[bodyCell]=0;glUniformMatrix4fv(glGetUniformLocation(p,majorUniform),1,GL_TRUE,states);
        }
        require(changed>20 && progressed>20,"bodywork condition must produce visible progressive wear");
        // A horizontal roof must vary along its length. X/Y projection on a
        // flat roof silently stretches each mark into a vehicle-long stripe.
        for(int i=0;i<4;i++){normals[i*4]=0;normals[i*4+1]=1;normals[i*4+2]=0;}
        states[bodyCell]=1;glUniformMatrix4fv(glGetUniformLocation(p,majorUniform),1,GL_TRUE,states);
        int roofFirst=-1,roofDifferent=0;
        for(int z=0;z<24;z++){
            v3(p,"CortadoProbeLocal",3.1,18.7,-12+z*1.3);sample(p,pixel);
            if(z==0)roofFirst=pixel[0];else if(pixel[0]!=roofFirst)roofDifferent++;
        }
        require(roofDifferent>4,"roof damage must not stretch into full-length stripes");
        states[bodyCell]=0;glUniformMatrix4fv(glGetUniformLocation(p,majorUniform),1,GL_TRUE,states);
        if(strstr(argv[2],"CortadoBody.frag")||strstr(argv[2],"CortadoSatinBody.frag")) {
            for(int i=0;i<4;i++){normals[i*4]=0;normals[i*4+1]=0;normals[i*4+2]=1;}
            const float regions[][5]={{0,7,-25,6,2},{-12,7,-19,1,1},{12,7,-19,8,1},{-11.7,7,1.9,4,1},{2,7,27,10,2}};
            for(int region=0;region<5;region++) {
                const char *u=regions[region][4]==1?"TextureDamage2Enables1":"TextureDamage2Enables2";
                int matching=0,unrelated=0;
                for(int j=0;j<32;j++) {
                    cortadoProbe(p,regions[region][0],regions[region][1]+j*.07,regions[region][2]);
                    sample(p,pixel);int healthy=pixel[0];
                    states[(int)regions[region][3]]=1;glUniformMatrix4fv(glGetUniformLocation(p,u),1,GL_TRUE,states);
                    sample(p,pixel);if(pixel[0]!=healthy)matching++;
                    states[(int)regions[region][3]]=0;
                    states[3]=1;glUniformMatrix4fv(glGetUniformLocation(p,u),1,GL_TRUE,states);
                    sample(p,pixel);if(pixel[0]!=healthy)unrelated++;
                    states[3]=0;glUniformMatrix4fv(glGetUniformLocation(p,u),1,GL_TRUE,states);
                }
                printf("fixed-body region=%d matching=%d unrelated=%d\n",region,matching,unrelated);
                require(matching>8 && unrelated==0,"fixed-body native condition sector isolation");
            }
            printf("PASS five fixed-body native condition sectors, unrelated-cell isolation\n");
        }
        printf("PASS %d native glazing selectors, %d removal-isolation cases, cracks/darkness, wrong-cell negative, body wear %d/%d samples\n",selectedPane<0?6:1,selectedPane<0?36:6,changed,progressed);
    }
'''
source=(ROOT/'tools/cortado/check-shaders.c').read_text()
source=source.replace('uninstall[2]',
    'uninstall[strstr(argv[2],"PassengerDoor")?9:strstr(argv[2],"RearDoor")?14:2]')
source=source.replace('GLubyte pixel[4];v3', 'v3(p,"CortadoProbeLocal",-12,12.2,-19);\n    GLubyte pixel[4];v3')
source=source.replace('    printf("PASS %s%s:',extra+'\n    printf("PASS %s%s:')
# Synthetic crack/wear samples are authored in source space. Convert them to
# native space at input, while preserving the shader's real recovery expression.
source=source.replace('v3(p,"CortadoProbeLocal",','cortadoProbe(p,')
source=source.replace('int main(',
    'static void cortadoProbe(GLuint p,float x,float y,float z){v3(p,"CortadoProbeLocal",x,y,-z);}\nint main(',1)
points=',\n'.join('{'+','.join(row[1:])+'}' for row in native)
actual='''
        const float imported[][4]={''' + points + '''};
        int cornerCases=0;
        for(int at=0;at<(int)(sizeof(imported)/sizeof(imported[0]));at++) {
            int expected=(int)imported[at][3];
            if(selectedPane>=0 && expected!=cells[selectedPane])continue;
            v3(p,"CortadoProbeLocal",imported[at][0],imported[at][1],imported[at][2]);
            for(int removed=0;removed<16;removed++) {
                states[removed]=1;
                glUniformMatrix4fv(glGetUniformLocation(p,"TextureUninstall1"),1,GL_TRUE,states);
                sample(p,pixel);require(pixel[3]==(removed==expected?0:255),"actual B42 corner window removal isolation");
                states[removed]=0;cornerCases++;
            }
        }
        glUniformMatrix4fv(glGetUniformLocation(p,"TextureUninstall1"),1,GL_TRUE,states);
        printf("PASS %d actual B42 corner/native-cell isolation cases\\n",cornerCases);
'''
source=source.replace('/* ACTUAL_NATIVE_CORNERS */',actual)
c=work/'check.c';c.write_text(source);exe=work/'check'
subprocess.run(['clang','-Wno-deprecated-declarations',str(c),'-framework','OpenGL','-o',str(exe)],check=True)
for name in ('CortadoBody','CortadoSatinBody','CortadoDriverDoor','CortadoPassengerDoor','CortadoRearDoor',
             'CortadoFrontAssembly','CortadoRearBumper','CortadoServicePanels','CortadoBodyArmour'):
    skinned=name.endswith('Door');vertex=(stage/(name+('.vert' if skinned else '_static.vert'))).read_text()
    assignment='camperLocal = vec3(vertex.x, vertex.y, -vertex.z);'
    assert assignment in vertex
    vertex=vertex.replace('#version 330','#version 120')
    vertex=re.sub(r'layout\(location = \d+\) in ','attribute ',vertex)
    vertex=vertex.replace('varying vec3 camperLocal;','varying vec3 camperLocal;\nuniform vec3 CortadoProbeLocal;')
    vertex=vertex.replace(assignment,assignment.replace('vertex.','CortadoProbeLocal.'))
    path=work/(name+'.vert');path.write_text(vertex)
    subprocess.run([str(exe),str(path),str(stage/(name+'.frag'))]+(['skinned'] if skinned else []),check=True)
negative=work/'wrong-roof-projection.frag'
fragment=(stage/'CortadoBody.frag').read_text()
assert 'abs(camperNormal.y) > 0.65' in fragment
negative.write_text(fragment.replace('abs(camperNormal.y) > 0.65','false',1))
result=subprocess.run([str(exe),str(work/'CortadoBody.vert'),str(negative)],capture_output=True,text=True)
assert result.returncode!=0 and 'roof damage must not stretch' in result.stderr,(result.stdout,result.stderr)
print('PASS negative: vehicle-long roof-stripe projection rejected')
vertex=(work/'CortadoBody.vert').read_text()
negative=work/'CortadoBody-wrong-handed.vert'
negative.write_text(vertex.replace('-CortadoProbeLocal.z','CortadoProbeLocal.z'))
result=subprocess.run([str(exe),str(negative),str(stage/'CortadoBody.frag')],capture_output=True,text=True)
(work/'wrong-handed-control.txt').write_text(result.stdout+result.stderr)
assert result.returncode!=0 and 'actual B42 corner window removal isolation' in result.stderr,(result.stdout,result.stderr)
print('PASS negative: omitted native handedness recovery rejected using actual imported corners')
wrongUpload=work/'wrong-native-upload.c'
wrongUpload.write_text(source.replace(',1,GL_TRUE,states',',1,GL_FALSE,states'))
wrongExe=work/'wrong-native-upload'
subprocess.run(['clang','-Wno-deprecated-declarations',str(wrongUpload),'-framework','OpenGL','-o',str(wrongExe)],check=True)
result=subprocess.run([str(wrongExe),str(work/'CortadoBody.vert'),str(stage/'CortadoBody.frag')],capture_output=True,text=True)
(work/'wrong-upload-control.txt').write_text(result.stdout+result.stderr)
assert result.returncode!=0 and 'actual B42 corner window removal isolation' in result.stderr,(result.stdout,result.stderr)
print('PASS negative: incorrect native matrix upload rejected using actual imported corners')
