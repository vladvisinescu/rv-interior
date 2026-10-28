#version 120
// Native scene/local lighting. OpenGL21 skips the native skybox bindings.
varying vec3 camperNormal;
varying vec2 camperUV;
varying vec2 camperContactUV;
varying vec3 camperView;
uniform sampler2D Texture0;
uniform sampler2D TextureMask;
uniform sampler2D TextureLights;
uniform mat4 TextureLightsEnables2;
// B42 identifies vehicle shaders by an active TextureRust uniform. Keep this
// sample live so the renderer supplies the body transform and vehicle alpha.
uniform sampler2D TextureRust;
uniform float TextureRustA;
uniform vec4 TexturePainColor;
uniform vec3 TintColour;
uniform vec3 AmbientColour;
uniform vec3 Light0Direction; uniform vec3 Light0Colour;
uniform vec3 Light1Direction; uniform vec3 Light1Colour;
uniform vec3 Light2Direction; uniform vec3 Light2Colour;
uniform vec3 Light3Direction; uniform vec3 Light3Colour;
uniform vec3 Light4Direction; uniform vec3 Light4Colour;
float lightAmount(vec3 n, vec3 direction) {
    vec3 unitDirection = direction / max(length(direction), 0.00001);
    return max(0.0, dot(n, unitDirection));
}
float ambientExposure(vec3 n) {
    // Authored Y-up ambient exposure, not a simulated directional sun.
    // Native local lights are added independently and retain their full response.
    return 0.64 + 0.30 * max(n.y, 0.0) - 0.18 * max(-n.y, 0.0);
}
float localHighlight(vec3 n, vec3 view, vec3 direction) {
    vec3 l = direction / max(length(direction), 0.00001);
    vec3 halfVector = l + view;
    halfVector /= max(length(halfVector), 0.00001);
    return max(dot(n, l), 0.0) * pow(max(dot(n, halfVector), 0.0), 48.0);
}
float lampZone(vec3 mask, vec3 zone) {
    // Native zone colors use quarter steps; tolerate RGBA8 rounding only.
    return 1.0 - step(0.01, length(mask - zone));
}
float lampEnabled(vec3 mask) {
    // B42 uploads this native matrix with transpose=true. These are the
    // headlight/tail/brake entries; bulb and battery checks stay in the engine.
    float rightHead = TextureLightsEnables2[0][1];
    float leftHead = TextureLightsEnables2[0][2];
    float rightTail = TextureLightsEnables2[0][3];
    float leftTail = TextureLightsEnables2[1][0];
    // The camper's red rear lenses combine a dim tail and a full brake lamp.
    float rightBrake = max(0.35 * rightTail, TextureLightsEnables2[1][1]);
    float leftBrake = max(0.35 * leftTail, TextureLightsEnables2[1][2]);
    return clamp(lampZone(mask, vec3(0.25, 0.0, 0.0)) * rightHead
        + lampZone(mask, vec3(0.75, 0.0, 0.0)) * leftHead
        + lampZone(mask, vec3(0.0, 0.75, 0.0)) * rightTail
        + lampZone(mask, vec3(0.0, 0.25, 0.0)) * leftTail
        + lampZone(mask, vec3(0.5, 0.25, 0.0)) * rightBrake
        + lampZone(mask, vec3(0.5, 0.75, 0.0)) * leftBrake, 0.0, 1.0);
}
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
    if (nomadLocal.z < -10.62) {
        // Fixed cab-side wings, ahead of the opaque entry leaves. This cut is
        // invisible while intact and adds no frame, seam or geometry.
        if (nomadLocal.z > -28.497 && abs(nomadLocal.x) > 10.85)
            return nomadLocal.x < 0.0 ? state[2][0] : state[1][2]; // 2 / 9
        return state[2][2]; // Windshield, native index 10
    }
    return nomadLocal.x < 0.0 ? state[2][1] : state[1][3]; // indices 6 / 13
}
float nomadPanel(mat4 first, mat4 second) {
    return first[0][1]; // native TruckBed/body sector, index 4
}
float nomadHash(vec2 p) { return fract(sin(dot(p, vec2(83.17, 219.61))) * 17319.13); }
float nomadLengthScale() { return 1.18; }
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
        vec3 fractureTone = nomadLocal.z < -10.62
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

void main() {
    vec3 n = camperNormal / max(length(camperNormal), 0.00001);
    vec3 mask = texture2D(TextureMask, camperUV).rgb;
    float glass = lampZone(mask, vec3(0.125, 0.5, 0.875));
    float mirror = lampZone(mask, vec3(0.875, 0.5, 0.125));
    float contact = 1.0;
    // Independent UV2 reads visibility from the existing mask's unused alpha.
    // Rust remains in its original sampler/UV0; no texture memory is added.
    if (camperContactUV.x >= 0.0 && camperContactUV.x <= 1.0
            && camperContactUV.y >= 0.0 && camperContactUV.y <= 0.5
            && glass + mirror < 0.5) {
        contact = 0.58 + 0.42 * clamp(texture2D(TextureMask, camperContactUV).a, 0.0, 1.0);
    }
    vec3 light = AmbientColour * ambientExposure(n) * contact;
    light += Light0Colour * lightAmount(n, Light0Direction);
    light += Light1Colour * lightAmount(n, Light1Direction);
    light += Light2Colour * lightAmount(n, Light2Direction);
    light += Light3Colour * lightAmount(n, Light3Direction);
    light += Light4Colour * lightAmount(n, Light4Direction);
    vec4 surface = texture2D(Texture0, camperUV);
    vec3 paint = nomadDamage(surface.rgb, mask);
    vec4 rust = texture2D(TextureRust, camperUV);
    paint = mix(paint, rust.rgb, clamp(TextureRustA * rust.a, 0.0, 1.0));
    vec3 color = paint * clamp(light, 0.0, 1.0) * TintColour;
    vec4 lamp = texture2D(TextureLights, camperUV);
    // Separate optical masks leave colored dashboard and seatbelt materials opaque.
    vec3 view = camperView / max(length(camperView), 0.00001);
    vec3 sheen = Light0Colour * localHighlight(n, view, Light0Direction);
    sheen += Light1Colour * localHighlight(n, view, Light1Direction);
    sheen += Light2Colour * localHighlight(n, view, Light2Direction);
    sheen += Light3Colour * localHighlight(n, view, Light3Direction);
    sheen += Light4Colour * localHighlight(n, view, Light4Direction);
    // Existing masks classify optics and lamps only. Unclassified solids stay
    // diffuse until their authored material roles receive a separately tested atlas.
    color += min(sheen, vec3(1.0)) * (glass * 0.10 + mirror * 0.18) * TintColour;
    // Engine-owned bulb/battery state controls emission; no optical glow floor.
    color = mix(color, lamp.rgb, clamp(lamp.a * lampEnabled(mask), 0.0, 1.0));
    gl_FragColor = vec4(color, surface.a * TexturePainColor.a);
}
