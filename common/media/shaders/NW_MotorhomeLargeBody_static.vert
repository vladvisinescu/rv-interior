#version 330
// B42 translates these bound attributes for its OpenGL 2.1 renderer.
layout(location = 0) in vec4 vertex;
layout(location = 1) in vec4 normal;
layout(location = 2) in vec2 uv;
layout(location = 3) in vec2 uv2;
uniform mat4 ModelViewProjection;
uniform mat4 transform;
uniform float targetDepth = 0.5;
varying vec3 camperNormal;
varying vec2 camperUV;
varying vec2 camperContactUV;
varying vec3 camperView;
varying vec3 nomadLocal;
void main() {
    nomadLocal = vec3(vertex.x, vertex.y, -vertex.z);
    camperUV = uv;
    camperContactUV = uv2;
    camperNormal = (transform * vec4(normal.xyz, 0.0)).xyz;
    vec4 position = ModelViewProjection * transform * vec4(vertex.xyz, 1.0);
    // PZ uses an orthographic camera. Projected positions are not eye vectors.
    vec3 right = vec3(ModelViewProjection[0][0], ModelViewProjection[1][0], ModelViewProjection[2][0]);
    vec3 up = vec3(ModelViewProjection[0][1], ModelViewProjection[1][1], ModelViewProjection[2][1]);
    camperView = cross(right, up);
    position.z += 2.0 * (targetDepth - 0.5);
    gl_Position = position;
}
