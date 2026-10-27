#version 120
// Cortado satin finish: native scene lighting, with no unbound skybox samplers.
varying vec3 camperNormal;
varying vec2 camperUV;
varying vec2 camperSurfaceUV;
varying vec3 camperView;
uniform sampler2D Texture0;
uniform sampler2D TextureMask;
uniform sampler2D TextureLights;
uniform mat4 TextureLightsEnables2;
// Driver-window native missing/smashed/open state; this shader draws only its door.
uniform mat4 TextureUninstall1;
// The existing native rust slot carries our original contact-visibility bake.
// It remains active for PZ vehicle classification; this family previously used
// a transparent neutral rust map, so no visible native rust treatment is lost.
uniform sampler2D TextureRust;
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
float localHighlight(vec3 n, vec3 view, vec3 direction, float roughness) {
    vec3 l = direction / max(length(direction), 0.00001);
    vec3 halfVector = l + view;
    halfVector /= max(length(halfVector), 0.00001);
    float exponent = mix(6.0, 96.0, (1.0 - roughness) * (1.0 - roughness));
    return max(dot(n, l), 0.0) * pow(max(dot(n, halfVector), 0.0), exponent);
}
void main() {
    vec3 n = camperNormal / max(length(camperNormal), 0.00001);
    vec4 material = texture2D(TextureMask, camperUV);
    vec3 mask = material.rgb;
    float roughness = clamp(material.a, 0.12, 1.0);
    vec4 contact = texture2D(TextureRust, camperSurfaceUV);
    float receiver = step(0.0, camperSurfaceUV.x) * step(0.0, camperSurfaceUV.y)
        * step(camperSurfaceUV.x, 1.0) * step(camperSurfaceUV.y, 1.0) * step(0.5, contact.a);
    // Baked visibility darkens ambient contact/recesses only. Direct native
    // lights and enabled lamps remain independent; zero scene light stays dark.
    // Thin optical/cell layers overlap their backing by design; baking those
    // coplanar layers creates self-occlusion noise rather than useful contact.
    float optical = lampZone(mask, vec3(0.125, 0.5, 0.875))
        + lampZone(mask, vec3(0.875, 0.5, 0.125)) + lampZone(mask, vec3(0.375, 0.125, 0.875));
    float accessibility = mix(1.0, 0.40 + 0.60 * contact.r, receiver * (1.0 - optical));
    vec3 light = AmbientColour * ambientExposure(n) * accessibility;
    light += Light0Colour * lightAmount(n, Light0Direction);
    light += Light1Colour * lightAmount(n, Light1Direction);
    light += Light2Colour * lightAmount(n, Light2Direction);
    light += Light3Colour * lightAmount(n, Light3Direction);
    light += Light4Colour * lightAmount(n, Light4Direction);
    vec4 surface = texture2D(Texture0, camperUV);
    vec3 paint = surface.rgb;
    vec3 color = paint * clamp(light, 0.0, 1.0) * TintColour;
    vec4 lamp = texture2D(TextureLights, camperUV);
    // Separate optical masks leave colored dashboard and seatbelt materials opaque.
    float glass = lampZone(mask, vec3(0.125, 0.5, 0.875));
    if (glass > 0.5 && TextureUninstall1[2][0] > 0.5) discard;
    float mirror = lampZone(mask, vec3(0.875, 0.5, 0.125));
    float metal = lampZone(mask, vec3(0.125, 0.75, 0.875));
    float painted = lampZone(mask, vec3(0.125, 0.125, 0.125));
    float solar = lampZone(mask, vec3(0.375, 0.125, 0.875));
    vec3 view = camperView / max(length(camperView), 0.00001);
    vec3 sheen = Light0Colour * localHighlight(n, view, Light0Direction, roughness);
    sheen += Light1Colour * localHighlight(n, view, Light1Direction, roughness);
    sheen += Light2Colour * localHighlight(n, view, Light2Direction, roughness);
    sheen += Light3Colour * localHighlight(n, view, Light3Direction, roughness);
    sheen += Light4Colour * localHighlight(n, view, Light4Direction, roughness);
    // Distinct local material response, with no unavailable environment sampler.
    // Rubber/cloth are matte. Worn paint has a small dielectric lobe; metal and
    // optical fittings are stronger but still gated by actual native lighting.
    float sheenWeight = painted * 0.018 + metal * 0.075 * (1.0 - 0.65 * roughness)
        + solar * 0.045 + glass * 0.10 + mirror * 0.18;
    color += min(sheen, vec3(1.0)) * sheenWeight * TintColour;
    // Native bulb/battery state remains authoritative; apply lens light last.
    color = mix(color, lamp.rgb, clamp(lamp.a * lampEnabled(mask), 0.0, 1.0));
    gl_FragColor = vec4(color, surface.a * TexturePainColor.a);
}
