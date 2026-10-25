#version 120
// Original finished-model atlas lighting and native environment reflections.
varying vec3 camperNormal;
varying vec2 camperUV;
varying vec3 camperEye;
uniform sampler2D TextureReflectionA;
uniform sampler2D TextureReflectionB;
uniform vec3 ReflectionParam;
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
    float diffuse = max(0.0, dot(n, unitDirection));
    float stepped = floor(diffuse * 3.0 + 0.5) / 3.0;
    // Retain the game's broad light bands without abrupt jumps on small bevels.
    return mix(diffuse, stepped, 0.15);
}
float surfaceShade(vec3 n) {
    // Native static FBX meshes are Y-up. Keep modest face contrast when the
    // native daylight sum saturates, especially on the ivory AC and roof.
    // This multiplies native lighting; it cannot illuminate an unlit vehicle.
    return clamp(0.80 + 0.18 * max(n.y, 0.0)
        - 0.04 * max(-n.y, 0.0) + 0.02 * n.z, 0.72, 1.0);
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
    vec3 light = AmbientColour;
    light += Light0Colour * lightAmount(n, Light0Direction);
    light += Light1Colour * lightAmount(n, Light1Direction);
    light += Light2Colour * lightAmount(n, Light2Direction);
    light += Light3Colour * lightAmount(n, Light3Direction);
    light += Light4Colour * lightAmount(n, Light4Direction);
    vec4 surface = texture2D(Texture0, camperUV);
    vec3 paint = surface.rgb;
    vec4 rust = texture2D(TextureRust, camperUV);
    paint = mix(paint, rust.rgb, clamp(TextureRustA * rust.a, 0.0, 1.0));
    vec3 color = paint * clamp(light, 0.0, 1.0) * surfaceShade(n) * TintColour;
    vec3 mask = texture2D(TextureMask, camperUV).rgb;
    vec4 lamp = texture2D(TextureLights, camperUV);
    // Active lenses remain visible at night; they do not light other surfaces.
    color = mix(color, lamp.rgb, clamp(lamp.a * lampEnabled(mask), 0.0, 1.0));
    // Separate optical masks leave colored dashboard and seatbelt materials opaque.
    float glass = lampZone(mask, vec3(0.125, 0.5, 0.875));
    float mirror = lampZone(mask, vec3(0.875, 0.5, 0.125));
    vec3 eye = camperEye / max(length(camperEye), 0.00001);
    vec3 reflected = reflect(eye, n);
    float denominator = max(2.0 * sqrt(dot(reflected.xy, reflected.xy)
        + (reflected.z + 1.0) * (reflected.z + 1.0)), 0.00001);
    vec2 reflectionUV = reflected.xy / denominator + vec2(0.5);
    vec3 reflectionColor = mix(texture2D(TextureReflectionB, reflectionUV).rgb,
        texture2D(TextureReflectionA, reflectionUV).rgb, ReflectionParam.x);
    color = mix(color, reflectionColor,
        clamp(glass * (0.20 + ReflectionParam.y * 0.40) + mirror * 0.75, 0.0, 1.0));
    gl_FragColor = vec4(color, surface.a * TexturePainColor.a);
}
