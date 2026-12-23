// The realistic people at a distance, drawn as MultiMesh instances without a skeleton.
// Their walk and run are stored in a texture: one column per vertex; for each frame, a
// row of positions and a row of normals (see RealCrowd).
// INSTANCE_CUSTOM: x, y = cosine and sine of the step cycle, z = clip (0 walk, 1 run), w = dye.
shader_type spatial;
render_mode cull_back, diffuse_burley;

#include "res://shaders/city_light.gdshaderinc"

uniform sampler2D motion : filter_nearest, repeat_disable;
uniform int frames = 16;
uniform vec4 dyes[6];      // RealCrowd.DYES

varying vec3 tint;

void vertex() {
	float phase = fract(atan(INSTANCE_CUSTOM.y, INSTANCE_CUSTOM.x) / TAU + 1.0) * float(frames);
	int clip = int(INSTANCE_CUSTOM.z + 0.5);
	int a = int(phase) % frames;
	int b = (a + 1) % frames;
	int base = clip * frames * 2;
	vec3 pa = texelFetch(motion, ivec2(VERTEX_ID, base + a * 2), 0).xyz;
	vec3 pb = texelFetch(motion, ivec2(VERTEX_ID, base + b * 2), 0).xyz;
	VERTEX = mix(pa, pb, fract(phase));
	NORMAL = texelFetch(motion, ivec2(VERTEX_ID, base + a * 2 + 1), 0).xyz;
	vec4 dye = dyes[int(INSTANCE_CUSTOM.w + 0.5) % 6];
	vec3 c = COLOR.rgb;
	vec3 dyed = dye.a > 0.5 ? c * dye.rgb : mix(c, dye.rgb, smoothstep(0.06, 0.2, c.b - c.r));      // as in person_cloth
	tint = mix(c, dyed, COLOR.a);
}

void fragment() {
	ALBEDO = tint;
	ROUGHNESS = 0.8;
	SPECULAR = 0.3;
	CITY_LIGHT
}
