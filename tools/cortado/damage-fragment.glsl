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
