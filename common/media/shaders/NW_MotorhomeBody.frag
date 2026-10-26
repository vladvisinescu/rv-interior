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
    vec3 paint = surface.rgb;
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
