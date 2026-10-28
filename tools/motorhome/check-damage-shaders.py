"""Execute Nomad damage/window matrix contracts plus existing optical regressions.

A probe controls closed local coordinates; actual vertex programs still use the
unchanged native corner data. No runtime/state acceptance is implied.
"""
from pathlib import Path
import re,subprocess,sys
ROOT=Path(__file__).resolve().parents[2];stage=Path(sys.argv[1]).resolve();work=stage/'offscreen';work.mkdir(exist_ok=True)
extra=r'''
    {
      float state[16]={0};
      const char *uniforms[]={"TextureUninstall1","TextureDamage1Enables1","TextureDamage1Enables2","TextureDamage2Enables1","TextureDamage2Enables2","TextureLightsEnables2"};
      for(int u=0;u<6;u++)glUniformMatrix4fv(glGetUniformLocation(p,uniforms[u]),1,GL_TRUE,state);
      v3(p,"AmbientColour",1,1,1);v3(p,"Light0Colour",0,0,0);tex(p,2,"TextureLights",0,0,0,0);
      tex(p,0,"Texture0",.055,.075,.085,1);tex(p,1,"TextureMask",.125,.5,.875,1);
      // Actual approved pane positions, including the front living pane's
      // negative-Z leading edge and both fixed outer rear panes.
      const float points[][3]={{0,16,-26.95},{-10.87,16,3},{10.87,16,3},{0,16,27.58},{-10.9,16,-19},{10.9,16,-19},
        {-10.87,16,-2.9},{10.87,16,-2.9},{-5.7,15.9,27.3},{5.7,15.9,27.3}};
      const int cells[]={10,6,13,14,2,9,6,13,6,13};
      const int order[]={0,1,2,4,5,6,7,8,9};
      int rear=strstr(argv[2],"RearDoor")!=NULL, opaque=door && !rear;
      float lengthScale=strstr(argv[2],"LargeBody")?1.18:1.0;
      int panes=opaque?0:(rear?1:9), cases=0, cracked=0;
      for(int pane=0;pane<panes;pane++) {
        int at=rear?3:order[pane];v3(p,"NomadProbeLocal",points[at][0],points[at][1],points[at][2]*lengthScale);
        sample(p,pixel);require(pixel[3]==255,"intact Nomad glazing");
        for(int removed=0;removed<16;removed++){
          state[removed]=1;glUniformMatrix4fv(glGetUniformLocation(p,"TextureUninstall1"),1,GL_TRUE,state);
          sample(p,pixel);require(pixel[3]==(removed==cells[at]?0:255),"window removal isolation / transposed native cell");cases++;
          state[removed]=0;
        }
        glUniformMatrix4fv(glGetUniformLocation(p,"TextureUninstall1"),1,GL_TRUE,state);
        if(at>=6)continue; // Additional real edge/outer-pane ownership probes.
        int changed=0;
        for(int x=0;x<32;x++)for(int y=0;y<32;y++){
          if(at==1||at==2)v3(p,"NomadProbeLocal",points[at][0],12.6+y*(6.4/31),(-3.0+x*(12.0/31))*lengthScale);
          else if(at>=4)v3(p,"NomadProbeLocal",points[at][0],12+y*.24,(-23.8+x*.28)*lengthScale);
          else v3(p,"NomadProbeLocal",(at==3?-2.0:-10.0)+x*(at==3?.13:.64),12+y*.24,points[at][2]*lengthScale);
          sample(p,pixel);int healthy=pixel[0];state[cells[at]]=1;
          glUniformMatrix4fv(glGetUniformLocation(p,"TextureDamage1Enables1"),1,GL_TRUE,state);
          sample(p,pixel);if(pixel[0]>healthy+4)changed++;
          v3(p,"AmbientColour",0,0,0);sample(p,pixel);require(pixel[0]==0&&pixel[1]==0&&pixel[2]==0,"cracks remain scene-lit");
          v3(p,"AmbientColour",1,1,1);state[cells[at]]=0;glUniformMatrix4fv(glGetUniformLocation(p,"TextureDamage1Enables1"),1,GL_TRUE,state);
        }
        printf("pane=%d changed=%d\n",at,changed); require(changed>20,"moderate window damage must produce readable crack coverage");cracked+=changed;
        if(at==0){
          // Measured endpoints of the shipped cab-glass atlas, with its native
          // 0.55 alpha: the old pale fracture passes a dark synthetic texel but
          // disappears on these actual pale surfaces.
          const float cab[][3]={{165/255.0,184/255.0,186/255.0},{183/255.0,203/255.0,204/255.0}};
          for(int material=0;material<2;material++){
            tex(p,0,"Texture0",cab[material][0],cab[material][1],cab[material][2],1);int readable=0;
            for(int x=0;x<32;x++)for(int y=0;y<32;y++){
              nomadProbe(p,-10+x*.64,12+y*.24,points[at][2]*lengthScale);
              sample(p,pixel);int healthy=pixel[0];state[10]=1;
              glUniformMatrix4fv(glGetUniformLocation(p,"TextureDamage1Enables1"),1,GL_TRUE,state);sample(p,pixel);
              if(abs((int)pixel[0]-healthy)*.55>10)readable++;
              state[10]=0;glUniformMatrix4fv(glGetUniformLocation(p,"TextureDamage1Enables1"),1,GL_TRUE,state);
            }
            require(readable>20,"actual pale cab atlas fracture contrast through native alpha");
            printf("cab material=%d readable=%d\n",material,readable);
          }
          tex(p,0,"Texture0",.055,.075,.085,1);
        }
      }
      if(!door){
        int expected=strstr(argv[2],"LargeBody")?2:10;
        v3(p,"NomadProbeLocal",-11,16,-26);
        for(int cell=0;cell<16;cell++){
          state[cell]=1;glUniformMatrix4fv(glGetUniformLocation(p,"TextureUninstall1"),1,GL_TRUE,state);
          sample(p,pixel);require(pixel[3]==(cell==expected?0:255),"family-specific continuous windshield zone");state[cell]=0;
        }
        glUniformMatrix4fv(glGetUniformLocation(p,"TextureUninstall1"),1,GL_TRUE,state);
      }
      tex(p,0,"Texture0",.3,.32,.34,1);tex(p,1,"TextureMask",0,0,0,1);
      int cell=4,set=1;if(strstr(argv[2],"DriverDoor"))cell=1;else if(strstr(argv[2],"PassengerDoor"))cell=8;else if(rear){cell=10;set=2;}
      const char *minor=set==1?"TextureDamage1Enables1":"TextureDamage1Enables2";
      const char *major=set==1?"TextureDamage2Enables1":"TextureDamage2Enables2";
      int changed=0,progressed=0;
      for(int x=0;x<16;x++)for(int y=0;y<16;y++){
        v3(p,"NomadProbeLocal",-11,3+y*.7,-10+x*1.5);sample(p,pixel);int healthy=pixel[0];
        state[cell]=1;glUniformMatrix4fv(glGetUniformLocation(p,minor),1,GL_TRUE,state);sample(p,pixel);int worn=pixel[0];if(worn!=healthy)changed++;
        state[cell]=0;glUniformMatrix4fv(glGetUniformLocation(p,minor),1,GL_TRUE,state);
        state[cell]=1;glUniformMatrix4fv(glGetUniformLocation(p,major),1,GL_TRUE,state);sample(p,pixel);if(pixel[0]!=worn)progressed++;
        state[cell]=0;glUniformMatrix4fv(glGetUniformLocation(p,major),1,GL_TRUE,state);
      }
      printf("panels changed=%d progressed=%d\n",changed,progressed); require(changed>8&&progressed>8,"native panel condition progressive scuffs");
      if(!door){
        v3(p,"NomadProbeLocal",0,7,0);sample(p,pixel);int furniture=pixel[0];state[4]=1;
        glUniformMatrix4fv(glGetUniformLocation(p,"TextureDamage2Enables1"),1,GL_TRUE,state);sample(p,pixel);
        require(pixel[0]==furniture,"fixed cab furniture must not acquire exterior wear");
      }
      printf("PASS Nomad damage: %d window selectors, %d independent removal cells, %d crack samples, %d/%d progressive panel samples\n",panes,cases,cracked,changed,progressed);
    }
'''
source=(ROOT/'tools/motorhome/check-shaders.c').read_text().replace('#include "../cortado/check-shaders.c"','#include "'+str(ROOT/'tools/cortado/check-shaders.c')+'"')
source=source.replace('    printf("PASS motorhome:',extra+'\n    printf("PASS motorhome:')
assert 'NomadProbeLocal' in source
# Source fixtures are deliberately converted into the actual B42 imported
# vertex space. The real vertex shader must undo MAKE_LEFT_HANDED for its
# source-authored procedural coordinates; a constant source-space varying
# would conceal the exact regression caught by native individual removal.
source=source.replace('v3(p,"NomadProbeLocal",','nomadProbe(p,')
source=source.replace('int main(', 'static void nomadProbe(GLuint p,float x,float y,float z){v3(p,"NomadProbeLocal",x,y,-z);}\nint main(',1)
(work/'check.c').write_text(source);exe=work/'check'
subprocess.run(['clang','-Wno-deprecated-declarations',str(work/'check.c'),'-framework','OpenGL','-o',str(exe)],check=True)
logs=[]
for name in ('NW_MotorhomeBody','NW_MotorhomeLargeBody','NW_MotorhomeDriverDoor','NW_MotorhomePassengerDoor','NW_MotorhomeRearDoor'):
    door='Door' in name;suffix='.vert' if door else '_static.vert'
    vertex=(stage/(name+suffix)).read_text().replace('#version 330','#version 120')
    vertex=re.sub(r'layout\(location = \d+\) in ','attribute ',vertex)
    vertex=vertex.replace('varying vec3 nomadLocal;','varying vec3 nomadLocal;\nuniform vec3 NomadProbeLocal;')
    assert 'nomadLocal = vec3(vertex.x, vertex.y, -vertex.z);' in vertex
    vertex=vertex.replace('nomadLocal = vec3(vertex.x, vertex.y, -vertex.z);','nomadLocal = vec3(NomadProbeLocal.x, NomadProbeLocal.y, -NomadProbeLocal.z);')
    path=work/(name+'.vert');path.write_text(vertex)
    result=subprocess.run([str(exe),str(path),str(stage/(name+'.frag')),'--door' if door else '--contact'],capture_output=True,text=True)
    logs.append(name+'\n'+result.stdout+result.stderr);(stage/'offscreen-results.txt').write_text(''.join(logs))
    assert result.returncode==0,logs[-1]
for name,old,new,reason in [('NW_MotorhomeBody','return state[2][2];','return state[0][0];','window removal isolation'),
                           ('NW_MotorhomeBody','nomadLocal.z < -9.0','nomadLocal.z < 0.0','window removal isolation'),
                           ('NW_MotorhomeDriverDoor','return first[1][0];','return 0.0;','native panel condition progressive scuffs'),
                           ('NW_MotorhomeBody','vec3(0.30,0.34,0.35)','vec3(0.77,0.80,0.81)','actual pale cab atlas fracture contrast')]:
    fragment=(stage/(name+'.frag')).read_text();assert old in fragment
    wrong=work/(name+'-corrupt.frag');wrong.write_text(fragment.replace(old,new,1))
    result=subprocess.run([str(exe),str(work/(name+'.vert')),str(wrong),'--door' if 'Door' in name else '--contact'],capture_output=True,text=True)
    assert result.returncode!=0 and reason in result.stderr,result.stdout+result.stderr
    logs.append('PASS negative control '+name+': '+reason+'\n')
name='NW_MotorhomeBody'
vertex=(work/(name+'.vert')).read_text()
assert '-NomadProbeLocal.z' in vertex
wrong=work/(name+'-wrong-handed.vert');wrong.write_text(vertex.replace('-NomadProbeLocal.z','NomadProbeLocal.z'))
result=subprocess.run([str(exe),str(wrong),str(stage/(name+'.frag')),'--contact'],capture_output=True,text=True)
assert result.returncode!=0 and 'window removal isolation' in result.stderr,result.stdout+result.stderr
logs.append('PASS negative control: omitted native handedness correction rejected\n')
(stage/'offscreen-results.txt').write_text(''.join(logs))
print(''.join(logs))
