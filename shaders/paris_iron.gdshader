// Railings of Paris: cast iron drawn on a sheet that you can see through.
// UV: meters along the railing and up from its foot. UV2: height, 0 plain, 1 with scrolls, 2 around a park.
shader_type spatial;
render_mode cull_disabled, diffuse_burley, alpha_to_coverage;

#include "res://shaders/city_light.gdshaderinc"

uniform float night : hint_range(0.0, 1.0) = 0.0;

#include "res://shaders/city_parts.gdshaderinc"

varying vec3 wpos;
varying vec3 wnormal;
varying vec2 rail;

#include "res://shaders/paris_parts.gdshaderinc"

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnormal = MODEL_NORMAL_MATRIX * NORMAL;
	rail = UV * vec2(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz));
}

void fragment() {
	vec2 fw = fwidth(rail);
	float px = max(fw.x, fw.y);
	float covered = ironwork(rail, UV2.x, px, UV2.y);
	if (covered < 0.02) {
		discard;
	}
	// The engine sharpens the edges of see-through parts: (ALPHA - 0.5) / fwidth(ALPHA) + 0.5, where the
	// width is at least 0.0001. This leaves exactly `covered`: that share of the pixel's samples is iron.
	ALPHA = 0.5 + (covered - 0.5) * 0.0001;
	ALPHA_SCISSOR_THRESHOLD = 0.4;
	ALPHA_ANTIALIASING_EDGE = 0.1;
	ALPHA_TEXTURE_COORDINATE = vec2(0.0);
	ALBEDO = UV2.y > 1.5 ? vec3(0.010, 0.026, 0.017) : vec3(0.014);
	ROUGHNESS = 0.55;
	SPECULAR = 0.4;
	CITY_LIGHT
}
