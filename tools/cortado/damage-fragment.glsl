// Original Cortado damage response. Native matrices own condition/uninstall
// state. Coordinates are closed model-space units (10 units/metre), so opening
// a skinned door cannot change which window or panel owns its damage.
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
    float rays = abs(sin(angle * 5.0 + 0.11 * sin(radius * 24.0))) * radius;
    float mainCrack = 1.0 - smoothstep(0.0025, 0.0075, rays);
    float branches = 1.0 - smoothstep(0.002, 0.006,
        abs(sin(angle * 9.0 - radius * 8.0)) * radius);
    float reach = 1.0 - smoothstep(0.42 + severe * 0.30, 0.82 + severe * 0.30, radius);
    return clamp((mainCrack + severe * 0.7 * branches) * reach, 0.0, 1.0);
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
    vec2 panel = abs(camperLocal.x) > 10.5 ? camperLocal.zy : camperLocal.xy;
    panel /= 10.0;
    float stroke = abs(sin(panel.x * 11.7 + panel.y * 32.0 + sin(panel.x * 4.3)));
    float scratch = (1.0 - smoothstep(0.025, 0.11, stroke))
        * smoothstep(0.15, 0.60, abs(sin(panel.x * 2.9 - panel.y * 1.7)));
    float gouge = (1.0 - smoothstep(0.08, 0.30, stroke)) * major;
    float wear = eligible * clamp(scratch * max(minor, major) + gouge * 0.7, 0.0, 0.86);
    float scuff = smoothstep(0.20, 0.85, abs(sin(panel.x * 3.1 + panel.y * 2.3)));
    paint *= 1.0 - eligible * scuff * (minor * 0.16 + major * 0.34);
    // All damage is lit by the same actual scene light as the original paint.
    return mix(paint, mix(vec3(0.24, 0.23, 0.21), vec3(0.065, 0.055, 0.045), gouge), wear);
}
