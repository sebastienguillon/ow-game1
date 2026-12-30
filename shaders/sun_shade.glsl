#[compute]
#version 450
// For one chunk of CityLight's map: up to which height buildings hide the sun.

layout(local_size_x = 10, local_size_y = 10, local_size_z = 1) in;

layout(set = 0, binding = 0) uniform sampler2D city_map;
layout(r16f, set = 0, binding = 1) uniform restrict writeonly image2D shade_out;

layout(push_constant, std430) uniform Params {
	vec4 sun;         // xy: horizontal direction to the sun, z: tangent of its height, w: 1 when it shines
	ivec2 chunk;
	float map_size;   // width of the maps (m)
	float pixel;      // width of a pixel of the result (m)
} p;

// The maps repeat. GLSL leaves % undefined for negative numbers, so it cannot do this.
ivec2 wrap(ivec2 v, int size) {
	return v - size * ivec2(floor((vec2(v) + 0.5) / float(size)));
}

void main() {
	int size = int(p.map_size / p.pixel + 0.5);
	ivec2 cell = p.chunk * int(gl_NumWorkGroups.x * gl_WorkGroupSize.x) + ivec2(gl_GlobalInvocationID.xy);
	vec2 at = (vec2(cell) + 0.5) * p.pixel;
	float shade = -20.0;
	float t = 1.5;
	for (int i = 0; i < 64; i++) {
		shade = max(shade, textureLod(city_map, (at + p.sun.xy * t) / p.map_size, 0.0).r * 255.0 - t * p.sun.z);
		t += 2.0 + t * 0.03;
		if (t * p.sun.z > 230.0 - max(shade, 0.0)) {
			break;
		}
	}
	imageStore(shade_out, wrap(cell, size), vec4(p.sun.w > 0.5 ? shade : 300.0));
}
