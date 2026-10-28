// Original Nomad wear/glazing response. Native B42 matrices remain authoritative.
// The wraparound shape stays continuous; native front/side states select zones. Living
// panes and the fixed rear corner panes share the corresponding side window.
uniform mat4 TextureDamage1Enables1;
uniform mat4 TextureDamage1Enables2;
uniform mat4 TextureDamage2Enables1;
uniform mat4 TextureDamage2Enables2;
uniform mat4 TextureUninstall1;
varying vec3 nomadLocal;
float nomadWindow(mat4 state) {
    // The front living pane starts at Z=-3.2; zero is not a cab boundary.
    if (nomadLocal.z < -9.0) {
        // Fixed cab-side wings, ahead of the opaque entry leaves. This cut is
        // invisible while intact and adds no frame, seam or geometry.
        if (nomadLocal.z > -24.15 && abs(nomadLocal.x) > 10.85)
            return nomadLocal.x < 0.0 ? state[2][0] : state[1][2]; // 2 / 9
        return state[2][2]; // Windshield, native index 10
    }
    return nomadLocal.x < 0.0 ? state[2][1] : state[1][3]; // indices 6 / 13
}
float nomadPanel(mat4 first, mat4 second) {
    return first[0][1]; // native TruckBed/body sector, index 4
}
float nomadHash(vec2 p) { return fract(sin(dot(p, vec2(83.17, 219.61))) * 17319.13); }
float nomadLengthScale() { return 1.0; }
vec2 nomadCrackPoint() {
    // Centres come from the approved glass owners, in closed model space.
    float z=nomadLocal.z/nomadLengthScale();
    if(z < -9.0) {
        if(z > -24.15 && abs(nomadLocal.x)>10.85)
            return vec2((z+19.3)/10.0,nomadLocal.y/10.0-1.60);
        return nomadLocal.xy/10.0-vec2(0.20,1.60);
    }
    if(z > 26.5) return vec2((abs(nomadLocal.x)-5.7)/10.0,nomadLocal.y/10.0-1.59);
    return vec2((z-(z<11.7?3.0:18.1))/10.0,nomadLocal.y/10.0-1.58);
}
float nomadNoise(vec2 p) {
    vec2 cell=floor(p), f=fract(p);
    f=f*f*(3.0-2.0*f);
    return mix(mix(nomadHash(cell),nomadHash(cell+vec2(1.0,0.0)),f.x),
        mix(nomadHash(cell+vec2(0.0,1.0)),nomadHash(cell+vec2(1.0,1.0)),f.x),f.y);
}
float nomadStroke(vec2 p, vec2 a, vec2 b, float width) {
    vec2 v = b-a;
    float t = clamp(dot(p-a,v)/max(dot(v,v),0.00001),0.0,1.0);
    return 1.0-smoothstep(width,width+0.004,length(p-a-v*t));
}
vec3 nomadDamage(vec3 paint, vec3 mask) {
    float glass = lampZone(mask, vec3(0.125,0.5,0.875));
    if (glass > 0.5) {
        if (nomadWindow(TextureUninstall1) > 0.5) discard;
        float moderate = nomadWindow(TextureDamage1Enables1);
        float severe = nomadWindow(TextureDamage2Enables1);
        vec2 q=nomadCrackPoint();
        float r=length(q), angle=atan(q.y,q.x);
        // Keep a fracture readable through PZ's small vehicle render target.
        // Bound derivative-based coverage so zooming cannot turn it into a band.
        float coverage=clamp(fwidth(q.x)+fwidth(q.y),0.015,0.045);
        float crack=(1.0-smoothstep(coverage*0.4,coverage,abs(sin(angle*4.0+0.1*sin(r*22.0)))*r/4.0));
        crack*=1.0-smoothstep(0.30+0.15*severe,0.65+0.30*severe,r);
        float secondary=(1.0-smoothstep(coverage*0.3,coverage*0.7,abs(sin(angle*7.0-r*11.0))*r/7.0));
        secondary*=1.0-smoothstep(0.65,0.95,r);
        crack=clamp((crack+0.7*severe*secondary)*max(moderate,severe),0.0,1.0);
        // The actual cab atlas is pale blue-grey (roughly 0.70/0.79/0.79),
        // unlike the darker living panes. Pale fractures disappear against it.
        // Use a darker fracture on the cab only; healthy glass stays exact.
        vec3 fractureTone = nomadLocal.z < -9.0
            ? vec3(0.30,0.34,0.35) : vec3(0.77,0.80,0.81);
        return mix(paint,fractureTone,crack*0.9);
    }
    float lamps=lampZone(mask,vec3(0.25,0,0))+lampZone(mask,vec3(0.75,0,0))
        +lampZone(mask,vec3(0,0.75,0))+lampZone(mask,vec3(0,0.25,0))
        +lampZone(mask,vec3(0.5,0.25,0))+lampZone(mask,vec3(0.5,0.75,0));
    if (lamps>0.5 || lampZone(mask,vec3(0.875,0.5,0.125))>0.5) return paint;
    float moderate=nomadPanel(TextureDamage1Enables1,TextureDamage1Enables2);
    float severe=nomadPanel(TextureDamage2Enables1,TextureDamage2Enables2);
    // Authored exterior only; fixed cab furniture stays protected. A leaf's
    // explicit part program replaces this predicate for its inner/outer panels.
    float exterior=step(10.0,abs(nomadLocal.x))+step(22.0,nomadLocal.y);
    vec2 panel=abs(camperNormal.y)>0.65 ? nomadLocal.xz
        : (abs(nomadLocal.x)>10.0 ? nomadLocal.zy : nomadLocal.xy);
    panel/=10.0;
    vec2 cell=floor(panel*2.0), f=fract(panel*2.0);
    float seed=nomadHash(cell);
    vec2 centre=vec2(0.3+seed*0.4,0.2+0.5*nomadHash(cell+3.7));
    vec2 direction=vec2(0.12+0.12*seed,(seed-0.5)*0.22);
    float scratches=nomadStroke(f,centre-direction,centre+direction,0.003)*step(0.4,seed);
    // Continuous irregular scuffing avoids a visible grid of circular stamps.
    float patch=nomadNoise(panel*4.3+vec2(2.7,9.1));
    float gouge=severe*smoothstep(0.68,0.88,patch);
    float scuff=smoothstep(0.36,0.81,nomadNoise(panel*7.7));
    exterior=clamp(exterior,0.0,1.0);
    paint*=1.0-exterior*scuff*(moderate*0.08+severe*0.14);
    float wear=exterior*clamp(scratches*max(moderate,severe)*0.72+gouge*0.55,0.0,0.83);
    return mix(paint,mix(vec3(0.28,0.29,0.29),vec3(0.12,0.13,0.13),gouge),wear);
}
