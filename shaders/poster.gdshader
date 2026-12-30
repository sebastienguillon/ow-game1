// A poster in its frame, and the lamp over it (ParisPosters). UV: from the upper left corner of the picture. UV2.x: what it is, UV2.y: its roughness.
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

#include "res://shaders/city_light.gdshaderinc"
#include "res://shaders/poster_lamp.gdshaderinc"

const int PRINT = 0;
const int PAINTED = 1;
const int LENS = 2;

uniform sampler2D picture : source_color, hint_default_black, filter_linear_mipmap_anisotropic, repeat_disable;

varying vec3 at;
varying vec3 n;
varying vec3 eye;

void vertex() {
	at = VERTEX;
	n = NORMAL;
	eye = transpose(mat3(MODEL_MATRIX)) * (CAMERA_POSITION_WORLD - MODEL_MATRIX[3].xyz);      // the poster is only turned, never stretched
}

void fragment() {
	int kind = int(UV2.x + 0.5);
	float light = floodlight(at, normalize(n));
	ROUGHNESS = UV2.y;
	SPECULAR = 0.35;
	if (kind == PRINT) {
		// In the sun the film draws all light tones together, and white letters vanished in white clouds. By day the paper makes up for that.
		// Printed black shows how much a paper shines: with more of that it turned grey.
		vec3 ink = texture(picture, UV).rgb;
		ALBEDO = 0.002 + ink * mix(0.25 + 0.45 * ink * ink * ink, vec3(0.70), city_sky_color.a);
		ROUGHNESS = 0.85;
		SPECULAR = 0.12;
		// The lamp mirrors itself in the print.
		float shine = pow(max(dot(normalize(normalize(lamp - at) + normalize(eye - at)), vec3(0.0, 0.0, 1.0)), 0.0), 90.0);
		EMISSION = LAMP_COLOR * light * (ALBEDO + 0.12 * shine);
	} else if (kind == PAINTED) {
		ALBEDO = COLOR.rgb;
		EMISSION = ALBEDO * LAMP_COLOR * light;
	} else {
		ALBEDO = vec3(0.35);
		EMISSION = LAMP_COLOR * 4.0 * city_sky_color.a;
	}
	CITY_LIGHT
}
