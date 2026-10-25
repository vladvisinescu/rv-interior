#version 120
// Cortado satin finish: authored roughness, smooth native lighting and broad reflections.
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
    return diffuse;
}
float surfaceShade(vec3 n) {
    // Native static FBX meshes are Y-up. Keep modest face contrast when the
    // native daylight sum saturates, especially on the ivory AC and roof.
    // This multiplies native lighting; it cannot illuminate an unlit vehicle.
    return clamp(0.86 + 0.12 * max(n.y, 0.0)
        - 0.025 * max(-n.y, 0.0) + 0.015 * n.z, 0.80, 1.0);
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
    vec4 material = texture2D(TextureMask, camperUV);
    vec3 mask = material.rgb;
    float roughness = clamp(material.a, 0.12, 1.0);
    vec4 lamp = texture2D(TextureLights, camperUV);
    // Separate optical masks leave colored dashboard and seatbelt materials opaque.
    float glass = lampZone(mask, vec3(0.125, 0.5, 0.875));
    float mirror = lampZone(mask, vec3(0.875, 0.5, 0.125));
    vec3 eye = camperEye / max(length(camperEye), 0.00001);
    vec3 reflected = reflect(eye, n);
    float denominator = max(2.0 * sqrt(dot(reflected.xy, reflected.xy)
        + (reflected.z + 1.0) * (reflected.z + 1.0)), 0.00001);
    vec2 reflectionUV = reflected.xy / denominator + vec2(0.5);
    // Rough surfaces average a broad environment patch instead of producing
    // sharp pinpricks. Retain the engine's sphere-map and day/night blend.
    vec2 spread = vec2(0.012 * roughness * roughness);
    vec3 reflectionColor = vec3(0.0);
    reflectionColor += mix(texture2D(TextureReflectionB, reflectionUV).rgb,
        texture2D(TextureReflectionA, reflectionUV).rgb, ReflectionParam.x);
    reflectionColor += mix(texture2D(TextureReflectionB, reflectionUV + spread).rgb,
        texture2D(TextureReflectionA, reflectionUV + spread).rgb, ReflectionParam.x);
    reflectionColor += mix(texture2D(TextureReflectionB, reflectionUV - spread).rgb,
        texture2D(TextureReflectionA, reflectionUV - spread).rgb, ReflectionParam.x);
    reflectionColor /= 3.0;
    float metal = lampZone(mask, vec3(0.125, 0.75, 0.875));
    float painted = lampZone(mask, vec3(0.125, 0.125, 0.125));
    float solar = lampZone(mask, vec3(0.375, 0.125, 0.875));
    float grazing = pow(1.0 - clamp(abs(dot(-eye, n)), 0.0, 1.0), 5.0);
    float reflectionWeight = painted * (0.025 + 0.055 * grazing)
        + metal * (0.13 + 0.17 * grazing) * (1.0 - 0.45 * roughness)
        + solar * (0.07 + 0.10 * grazing)
        + glass * (0.13 + ReflectionParam.y * 0.30 + 0.24 * grazing)
        + mirror * 0.72;
    // Reflections share native illumination and tint. No material glows when
    // its ambient and direct lights are zero. Rubber and cloth stay matte.
    vec3 litReflection = reflectionColor * clamp(light, 0.0, 1.0) * TintColour;
    color = mix(color, litReflection, clamp(reflectionWeight, 0.0, 0.85));
    // Native bulb/battery state remains authoritative; apply lens light last.
    color = mix(color, lamp.rgb, clamp(lamp.a * lampEnabled(mask), 0.0, 1.0));
    gl_FragColor = vec4(color, surface.a * TexturePainColor.a);
}
