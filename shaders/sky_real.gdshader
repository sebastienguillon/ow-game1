// A photographed sky, turned so that its sun matches the game's, fading to a plain night sky.
shader_type sky;

uniform sampler2D pano : filter_linear_mipmap, repeat_enable;
uniform float turn = 0.0;
uniform float day : hint_range(0.0, 1.0) = 1.0;
uniform vec3 day_tint = vec3(1.0);
uniform vec3 night_top = vec3(0.004, 0.006, 0.015);
uniform vec3 night_low = vec3(0.03, 0.026, 0.028);

void sky() {
	float u = atan(EYEDIR.x, -EYEDIR.z) / TAU + 0.5 + turn;
	float v = acos(clamp(EYEDIR.y, -1.0, 1.0)) / PI;
	vec3 c = textureLod(pano, vec2(u, min(v * 2.0, 0.999)), AT_CUBEMAP_PASS ? 2.0 : 0.0).rgb;
	if (AT_CUBEMAP_PASS) {
		c = min(c, vec3(12.0));
	}
	// Below the horizon: roughly what a street reflects.
	c = mix(c, vec3(0.13, 0.125, 0.12), smoothstep(0.0, -0.08, EYEDIR.y));
	vec3 night_c = mix(night_low, night_top, smoothstep(0.0, 0.5, EYEDIR.y));
	COLOR = c * day_tint * day + night_c * (1.0 - day);
}
