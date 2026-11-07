#version 330
// Native B42 vehicle-part skinning. UV2 retains the authored contact atlas.
layout(location = 0) in vec4 vertex;
layout(location = 1) in vec4 normal;
layout(location = 2) in vec4 boneWeights;
layout(location = 3) in vec4 boneIndices;
layout(location = 4) in vec2 uv;
layout(location = 5) in vec2 uv2;
uniform mat4 ModelViewProjection;
uniform mat4 MatrixPalette[60];
uniform float targetDepth = 0.5;
varying vec3 camperNormal;
varying vec2 camperUV;
varying vec2 camperSurfaceUV;
varying vec3 camperView;
varying vec3 camperLocal;
void main() {
    camperLocal = vec3(vertex.x, vertex.y, -vertex.z);
    camperUV = uv;
    camperSurfaceUV = uv2;
    vec3 right = vec3(ModelViewProjection[0][0], ModelViewProjection[1][0], ModelViewProjection[2][0]);
    vec3 up = vec3(ModelViewProjection[0][1], ModelViewProjection[1][1], ModelViewProjection[2][1]);
    vec3 view = cross(right, up);
    camperView = view / max(length(view), 0.00001);
    mat4 pose = mat4(0.0);
    if (boneWeights.x > 0.0) pose += MatrixPalette[int(boneIndices.x)] * boneWeights.x;
    if (boneWeights.y > 0.0) pose += MatrixPalette[int(boneIndices.y)] * boneWeights.y;
    if (boneWeights.z > 0.0) pose += MatrixPalette[int(boneIndices.z)] * boneWeights.z;
    if (boneWeights.w > 0.0) pose += MatrixPalette[int(boneIndices.w)] * boneWeights.w;
    camperNormal = (pose * vec4(normal.xyz, 0.0)).xyz;
    vec4 position = ModelViewProjection * pose * vec4(vertex.xyz, 1.0);
    position.z += 2.0 * (targetDepth - 0.5);
    gl_Position = position;
}
