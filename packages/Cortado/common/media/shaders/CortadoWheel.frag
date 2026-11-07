#version 120
// Cortado satin wheels: smooth native lighting, matte rubber and soft rim sheen.
varying vec3 camperNormal;
varying vec2 camperUV;
uniform sampler2D Texture;
uniform float Alpha;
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
void main() {
    vec3 n = camperNormal / max(length(camperNormal), 0.00001);
    vec3 light = AmbientColour * ambientExposure(n);
    light += Light0Colour * lightAmount(n, Light0Direction);
    light += Light1Colour * lightAmount(n, Light1Direction);
    light += Light2Colour * lightAmount(n, Light2Direction);
    light += Light3Colour * lightAmount(n, Light3Direction);
    light += Light4Colour * lightAmount(n, Light4Direction);
    vec3 paint = texture2D(Texture, camperUV).rgb;
    // The exporter reserves Nightcap atlas slots for shared wheel UVs.
    // Only bright metal (5) and dark steel (29) receive the broad satin lobe.
    float tile = floor(camperUV.x * 8.0) + floor(camperUV.y * 16.0) * 8.0;
    float metal = 1.0 - step(0.5, min(abs(tile - 5.0), abs(tile - 29.0)));
    vec3 sheen = Light0Colour * pow(lightAmount(n, Light0Direction), 6.0);
    sheen += Light1Colour * pow(lightAmount(n, Light1Direction), 6.0);
    sheen += Light2Colour * pow(lightAmount(n, Light2Direction), 6.0);
    sheen += Light3Colour * pow(lightAmount(n, Light3Direction), 6.0);
    sheen += Light4Colour * pow(lightAmount(n, Light4Direction), 6.0);
    vec3 color = paint * clamp(light, 0.0, 1.0);
    color += metal * min(sheen, vec3(1.0)) * 0.020;
    gl_FragColor = vec4(color * TintColour, Alpha);
}
