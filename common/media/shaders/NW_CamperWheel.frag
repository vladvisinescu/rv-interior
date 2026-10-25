#version 120
// Original atlas-only lighting; armor/solar effects are deliberately not simulated.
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
    return floor(max(0.0, dot(n, unitDirection)) * 3.0 + 0.5) / 3.0;
}
void main() {
    vec3 n = normalize(camperNormal);
    vec3 light = AmbientColour;
    light += Light0Colour * lightAmount(n, Light0Direction);
    light += Light1Colour * lightAmount(n, Light1Direction);
    light += Light2Colour * lightAmount(n, Light2Direction);
    light += Light3Colour * lightAmount(n, Light3Direction);
    light += Light4Colour * lightAmount(n, Light4Direction);
    vec3 paint = texture2D(Texture, camperUV).rgb;
    gl_FragColor = vec4(paint * clamp(light, 0.0, 1.0) * TintColour, Alpha);
}
