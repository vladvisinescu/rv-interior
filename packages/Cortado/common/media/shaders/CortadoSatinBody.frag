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
// Original Cortado damage response. Native matrices own condition/uninstall
// state. Coordinates recover closed SOURCE space (10 units/metre) from B42's
// MAKE_LEFT_HANDED import. Opening a skinned door cannot change its owner.
uniform mat4 TextureDamage1Enables1;
uniform mat4 TextureDamage1Enables2;
uniform mat4 TextureDamage2Enables1;
uniform mat4 TextureDamage2Enables2;
uniform mat4 TextureUninstall1;
uniform mat4 TextureUninstall2;
varying vec3 camperLocal;

float cortadoGlassState(mat4 state) {
    // B42.21 BaseVehicle.doWindowDamage indices, with transpose=true upload.
    // Driver front=2, passenger front=9, windshield=10, rear windshield=14,
    // living left=6, living right=13. These are NOT the misleading zone names
    // in the generic vanilla fragment shader.
    if (abs(camperLocal.x) < 10.5)
        return camperLocal.z < 0.0 ? state[2][2] : state[2][3];
    if (camperLocal.z < -12.0)
        return camperLocal.x < 0.0 ? state[2][0] : state[1][2];
    return camperLocal.x < 0.0 ? state[2][1] : state[1][3];
}

float cortadoPanelState(mat4 first, mat4 second) {
    // Existing native front doors, rear door, engine cover and bodywork.
    // Fixed fittings follow the collision sector beneath them; this provides
    // visual wear, not extra armour protection or a separate collision hull.
    if (camperLocal.z < -12.0 && camperLocal.y < 17.0) {
        if (camperLocal.x < -10.5) return first[1][0];
        if (camperLocal.x > 10.5) return first[0][2];
        return second[2][1];
    }
    if (camperLocal.z > 26.5 && camperLocal.x > -0.7
            && camperLocal.x < 5.1 && camperLocal.y < 17.5) return second[2][2];
    return first[0][1]; // TruckBed bodywork sector
}

float cortadoCracks(vec2 p, float severe) {
    // Original branching impact star and small secondary cracks, in metres.
    vec2 q = p - vec2(0.19, 1.22);
    float radius = length(q);
    float angle = atan(q.y, q.x);
    // Divide by the angular frequency to approximate perpendicular distance.
    // Without this, a nominal 7.5mm crack is only about 1.5mm wide and flickers
    // out at gameplay zoom. Derivative coverage softens subpixel edges without
    // changing healthy glass or adding another fine repeating mesh.
    float rays = abs(sin(angle * 5.0 + 0.11 * sin(radius * 24.0))) * radius / 5.0;
    float coverage = max(fwidth(rays), 0.001);
    float mainCrack = 1.0 - smoothstep(0.005 - coverage, 0.005 + coverage, rays);
    float branchDistance = abs(sin(angle * 9.0 - radius * 8.0)) * radius / 9.0;
    float branchCoverage = max(fwidth(branchDistance), 0.001);
    float branches = 1.0 - smoothstep(0.003 - branchCoverage, 0.003 + branchCoverage, branchDistance);
    float reach = 1.0 - smoothstep(0.42 + severe * 0.30, 0.82 + severe * 0.30, radius);
    return clamp((mainCrack + severe * 0.7 * branches) * reach, 0.0, 1.0);
}

float cortadoHash(vec2 p) {
    return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float cortadoNoise(vec2 p) {
    vec2 cell = floor(p), f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    return mix(mix(cortadoHash(cell), cortadoHash(cell + vec2(1.0, 0.0)), f.x),
        mix(cortadoHash(cell + vec2(0.0, 1.0)), cortadoHash(cell + vec2(1.0)), f.x), f.y);
}

float cortadoStroke(vec2 p, vec2 a, vec2 b, float width) {
    vec2 line = b - a;
    float t = clamp(dot(p - a, line) / max(dot(line, line), 0.0001), 0.0, 1.0);
    return 1.0 - smoothstep(width, width + 0.006, length(p - a - line * t));
}

vec3 cortadoDamage(vec3 paint, vec3 mask) {
    float glass = lampZone(mask, vec3(0.125, 0.5, 0.875));
    if (glass > 0.5) {
        if (cortadoGlassState(TextureUninstall1) > 0.5) discard;
        float minor = cortadoGlassState(TextureDamage1Enables1);
        float major = cortadoGlassState(TextureDamage2Enables1);
        vec2 pane = abs(camperLocal.x) > 10.5 ? camperLocal.zy : camperLocal.xy;
        if (abs(camperLocal.x) > 10.5 && camperLocal.z < -12.0) pane.x += 20.9;
        if (abs(camperLocal.x) < 10.5 && camperLocal.z < 0.0) pane.x = abs(pane.x);
        float crack = cortadoCracks(pane / 10.0, major) * max(minor, major);
        return mix(paint, vec3(0.42, 0.46, 0.47), crack * 0.90);
    }
    float eligible = max(lampZone(mask, vec3(0.125, 0.125, 0.125)),
        lampZone(mask, vec3(0.125, 0.75, 0.875)));
    float minor = cortadoPanelState(TextureDamage1Enables1, TextureDamage1Enables2);
    float major = cortadoPanelState(TextureDamage2Enables1, TextureDamage2Enables2);
    // Roof marks need X/Z projection: X/Y would stretch one noise sample
    // along the entire roof length and produce broad artificial stripes.
    vec2 panel = abs(camperNormal.y) > 0.65 ? camperLocal.xz
        : (abs(camperLocal.x) > 10.5 ? camperLocal.zy : camperLocal.xy);
    panel /= 10.0;
    // Short, irregular impact clusters instead of continuous contour bands.
    // Metre-space cells only seed the marks; their borders are never drawn.
    vec2 cell = floor(panel * vec2(1.8, 2.2));
    vec2 local = fract(panel * vec2(1.8, 2.2));
    float seed = cortadoHash(cell);
    vec2 centre = vec2(0.27 + 0.42 * seed, 0.28 + 0.38 * cortadoHash(cell + 19.3));
    vec2 extent = vec2(0.10 + 0.18 * seed, (seed - 0.5) * 0.14);
    float scratch = cortadoStroke(local, centre - extent, centre + extent, 0.004);
    scratch = max(scratch, 0.7 * cortadoStroke(local,
        centre - extent * 0.65 + vec2(0.0, 0.055), centre + extent * 0.8 + vec2(0.0, 0.055), 0.003));
    scratch *= step(0.52, seed);
    float patch = cortadoNoise(panel * 4.7 + vec2(5.1, 9.7));
    float gouge = major * smoothstep(0.62, 0.84, patch);
    float scuff = smoothstep(0.35, 0.80, cortadoNoise(panel * 7.1));
    float wear = eligible * clamp(scratch * max(minor, major) * 0.74 + gouge * 0.55, 0.0, 0.86);
    paint *= 1.0 - eligible * scuff * (minor * 0.10 + major * 0.16);
    // All damage is lit by the same actual scene light as the original paint.
    return mix(paint, mix(vec3(0.28, 0.29, 0.29), vec3(0.12, 0.13, 0.13), gouge), wear);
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
    vec3 paint = cortadoDamage(surface.rgb, mask);
    vec3 color = paint * clamp(light, 0.0, 1.0) * TintColour;
    vec4 lamp = texture2D(TextureLights, camperUV);
    // Separate optical masks leave colored dashboard and seatbelt materials opaque.
    float glass = lampZone(mask, vec3(0.125, 0.5, 0.875));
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
