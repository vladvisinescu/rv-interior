#version 120
// Cortado satin finish: native scene lighting, with no unbound skybox samplers.
varying vec3 camperNormal;
varying vec2 camperUV;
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
float ambientExposure(vec3 n) {
    // B42 ModelSlotRenderData uses interpolated square lighting as ambient;
    // it is already the full scene brightness, not a weak PBR ambient term.
    // A bounded Y-up hemisphere gives roofs/sides/undersides readable form.
    // Local native lights remain directional and are added separately below.
    return 0.64 + 0.30 * max(n.y, 0.0) - 0.18 * max(-n.y, 0.0);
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
    vec3 light = AmbientColour * ambientExposure(n);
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
    vec4 material = texture2D(TextureMask, camperUV);
    vec3 mask = material.rgb;
    float roughness = clamp(material.a, 0.12, 1.0);
    vec4 lamp = texture2D(TextureLights, camperUV);
    // Separate optical masks leave colored dashboard and seatbelt materials opaque.
    float glass = lampZone(mask, vec3(0.125, 0.5, 0.875));
    float mirror = lampZone(mask, vec3(0.875, 0.5, 0.125));
    float metal = lampZone(mask, vec3(0.125, 0.75, 0.875));
    // B42's OpenGL21/reflections-off path never binds skybox units 8/9.
    // Its automatic _noreflect fallback covers vanilla shader names only.
    // Use supplied local lights for a small broad fitting/lens highlight;
    // neither clip-position Fresnel nor undefined environment texels belong
    // on aged paint. Legacy Nightcap's unclassified solids stay diffuse.
    vec3 sheen = Light0Colour * pow(lightAmount(n, Light0Direction), 6.0);
    sheen += Light1Colour * pow(lightAmount(n, Light1Direction), 6.0);
    sheen += Light2Colour * pow(lightAmount(n, Light2Direction), 6.0);
    sheen += Light3Colour * pow(lightAmount(n, Light3Direction), 6.0);
    sheen += Light4Colour * pow(lightAmount(n, Light4Direction), 6.0);
    float sheenWeight = metal * 0.035 * (1.0 - 0.65 * roughness)
        + glass * 0.045 + mirror * 0.10;
    color += min(sheen, vec3(1.0)) * sheenWeight * TintColour;
    // Native bulb/battery state remains authoritative; apply lens light last.
    color = mix(color, lamp.rgb, clamp(lamp.a * lampEnabled(mask), 0.0, 1.0));
    gl_FragColor = vec4(color, surface.a * TexturePainColor.a);
}
