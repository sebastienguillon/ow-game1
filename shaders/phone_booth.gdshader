// Telephone booths (PhoneModel): everything but the glass. COLOR: the paint; a: how much of the light in the booth gets there.
// UV: a place in the atlas of signs. UV2.x: what it is, UV2.y: its roughness. INSTANCE_CUSTOM.r: 1 if its tubes work, g: how dirty it is.
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

#include "res://shaders/city_light.gdshaderinc"
#include "res://shaders/phone_lamp.gdshaderinc"

const int METAL = 0;
const int PAINTED = 1;
const int PRINT = 2;
const int SIGN = 3;
const int DIFFUSER = 4;
const int CONCRETE = 5;

uniform sampler2D faces : source_color, hint_default_black, filter_linear_mipmap_anisotropic, repeat_disable;

varying vec3 at;
varying vec3 n;
varying vec2 state;

void vertex() {
	at = VERTEX;
	n = NORMAL;
	state = INSTANCE_CUSTOM.rg;
}

float spots(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	vec4 a = i.x + vec4(0.0, 1.0, 0.0, 1.0) + (i.y + vec4(0.0, 0.0, 1.0, 1.0)) * 57.0 + i.z * 113.0;
	vec4 h = mix(fract(sin(a) * 43.758), fract(sin(a + 113.0) * 43.758), f.z);
	return mix(mix(h.x, h.y, f.x), mix(h.z, h.w, f.x), f.y);
}

void fragment() {
	int kind = int(UV2.x + 0.5);
	float on = tubes_on(state.x);
	vec3 light = TUBES * (tube_light(at, normalize(n)) * COLOR.a * on * 1.5);
	ALBEDO = COLOR.rgb;
	ROUGHNESS = UV2.y;
	SPECULAR = 0.35;
	if (kind == METAL || kind == CONCRETE) {
		if (VERTEX.z > -40.0) {
			// Rain and hands leave it uneven, and the street splashes its foot.
			float worn = spots(at * vec3(9.0, 3.5, 9.0)) * 0.6 + spots(at * 31.0) * 0.4;
			float splash = smoothstep(0.55, 0.0, at.y) * (1.0 - COLOR.a);
			ALBEDO *= 1.0 - (0.10 + 0.25 * state.y) * worn - 0.30 * splash * (0.4 + worn);
			ROUGHNESS += 0.12 * worn;
		}
		SPECULAR = kind == METAL ? 0.6 : 0.3;
	} else if (kind == PRINT) {
		ALBEDO = texture(faces, UV).rgb * 0.55;
	} else if (kind == SIGN) {
		// A plastic that lets light through: at night the letters stand out by themselves. Seen from inside they are pale.
		vec3 ink = texture(faces, UV).rgb;
		ALBEDO = mix(vec3(0.22), ink * 0.75, clamp(COLOR.r * 1.6 - 0.5, 0.0, 1.0));
		EMISSION = ALBEDO * light + pow(ink, vec3(0.65)) * vec3(0.92, 0.96, 1.0) * 0.21 * on;
	} else if (kind == DIFFUSER) {
		EMISSION = TUBES * 3.2 * on;
	}
	if (kind != SIGN && kind != DIFFUSER) {
		EMISSION = ALBEDO * light;
	}
	CITY_LIGHT
}
