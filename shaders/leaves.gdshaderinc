// Leaves of the trees (see tools/blender/tree.py). Normals point away from the
// middle of the crown, so that the crown is lit as one soft volume.
// UV2.x = floor(open sky * 31) + colour * 0.9, UV2.y = sway in the wind.

#include "res://shaders/city_light.gdshaderinc"

#ifdef SMOOTH_EDGES
#include "res://shaders/patchwork.gdshaderinc"
#include "res://shaders/beyond.gdshaderinc"
#endif

uniform sampler2D twigs : source_color, filter_linear_mipmap_anisotropic, repeat_disable;

uniform float reach = 1700.0;     // of the trees in large pieces (m)

varying vec3 leaf;
varying float sky;

void vertex() {
	vec3 at = MODEL_MATRIX[3].xyz;
#ifdef SMOOTH_EDGES
	// Trees out in the holodeck go one by one.
	bool gone = city_beyond_at.z > 0.0 && beyond_square(at.xz).r > 0.5 && beyond_tile(floor(at.xz / BEYOND_TILE)) < city_beyond_at.z;
	if (gone || patchwork && (place_is_loaded(at.xz) || distance(at.xz, CAMERA_POSITION_WORLD.xz) > reach)) {
		VERTEX = vec3(0.0);
		sky = 0.0;
		leaf = vec3(0.0);
	} else
#endif
	{
		float t = TIME;
		vec3 sway = vec3(sin(t * 0.9 + at.x * 0.3) * 0.05, 0.0, cos(t * 0.7 + at.z * 0.3) * 0.04) * UV2.y;
#ifndef SMOOTH_EDGES
		vec3 p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
		sway += vec3(sin(t * 3.1 + p.x * 2.7 + p.z), sin(t * 2.3 + p.z * 3.1), cos(t * 2.7 + p.y * 2.9)) * 0.018 * UV2.y;
#endif
		// Trees only rotate and scale (orthogonal axes): dot-div-len2 matches inverse(MODEL_MATRIX) without a 4x4 cofactor.
		vec3 c0 = MODEL_MATRIX[0].xyz;
		vec3 c1 = MODEL_MATRIX[1].xyz;
		vec3 c2 = MODEL_MATRIX[2].xyz;
		VERTEX += vec3(dot(sway, c0) / dot(c0, c0), dot(sway, c1) / dot(c1, c1), dot(sway, c2) / dot(c2, c2));
		sky = floor(UV2.x) / 31.0;
		float tone = fract(UV2.x) / 0.9;
		// Every tree has its own shade of green.
		float own = fract(sin(dot(at.xz, vec2(12.9898, 78.233))) * 43758.5453);
		leaf = mix(vec3(0.86, 0.95, 0.85), vec3(1.14, 1.04, 0.92), own) * mix(vec3(0.72, 0.86, 0.75), vec3(1.25, 1.12, 0.85), tone);
	}
}

void fragment() {
	vec4 s = texture(twigs, UV);
	ALBEDO = s.rgb * leaf * mix(0.55, 1.0, sky);
	ALPHA = s.a;
	ALPHA_SCISSOR_THRESHOLD = 0.42;
#ifdef SMOOTH_EDGES
	ALPHA_ANTIALIASING_EDGE = 0.3;
	ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(twigs, 0));
#endif
	ROUGHNESS = 0.62;
	SPECULAR = 0.1;       // more turns the edge of the crown white
	AO = sky;
	AO_LIGHT_AFFECT = 0.45;
	BACKLIGHT = s.rgb * leaf * vec3(1.1, 1.2, 0.5) * sky;
	if (!FRONT_FACING) {
		NORMAL = -NORMAL;      // Godot turns it around on back faces; the crown has none
	}
	CITY_LIGHT
}
