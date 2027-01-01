// What hangs, stands and shines in the stations of the métro above the streets (RailStation.add_detail): seen from close by only.
// UV2.x is the part, UV2.y 1 in a closed room, where the lamps are on all day, COLOR.rgb its colour, COLOR.a how much of the station's lamps it gets, UV in metres (or the place in the picture of the signs).
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

#include "res://shaders/city_light.gdshaderinc"

uniform sampler2D signs : source_color, hint_default_white, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float night : hint_range(0.0, 1.0) = 0.0;

const int PLAIN = 0;
const int GLASS = 1;            // wired glass, seen from inside: the daylight comes through
const int SIGN = 2;             // enamel
const int PAPER = 3;            // posters
const int LAMP = 4;
const int LATTICE = 5;          // a girder of flat iron
const vec3 LAMPLIGHT = vec3(1.0, 0.90, 0.70);

void fragment() {
	int part = int(UV2.x + 0.5);
	vec3 c = COLOR.rgb;
	vec3 glow = vec3(0.0);
	float lamps = max(night, UV2.y);
	ROUGHNESS = 0.55;
	SPECULAR = 0.35;
	if (part == GLASS) {
		// Panes 0.45 m wide between bars of iron, with a soot-grey veil towards the lower end.
		vec2 e = abs(fract(UV / vec2(0.45, 1.9)) - 0.5) * vec2(0.45, 1.9);
		vec2 w = fwidth(UV);
		vec2 bar = smoothstep(vec2(0.225, 0.95) - vec2(0.020, 0.024) - w, vec2(0.225, 0.95) - vec2(0.020, 0.024) + w * 0.2, e);
		float iron = max(bar.x, bar.y) * clamp(0.05 / max(w.x, 0.001), 0.25, 1.0);
		vec2 id = floor(UV / vec2(0.45, 1.9));
		float dirt = 0.78 + 0.22 * fract(sin(dot(id, vec2(12.9898, 78.233))) * 43758.5453);
		vec3 day = (city_sky_color.rgb * 0.62 + city_sun_color.rgb * 0.10 * max(city_sun_dir.y, 0.0)) * vec3(0.92, 1.0, 0.95) * dirt;
		c = mix(vec3(0.10, 0.11, 0.105), vec3(0.030, 0.036, 0.036), iron);
		glow = day * (1.0 - iron) + c * LAMPLIGHT * night * 0.35;
		ROUGHNESS = 0.4;
	} else if (part == SIGN) {
		c = texture(signs, UV).rgb;
		ROUGHNESS = 0.22;
		SPECULAR = 0.5;
	} else if (part == PAPER) {
		vec3 ink = texture(signs, UV).rgb;
		c = 0.004 + ink * mix(0.30 + 0.40 * ink, vec3(0.68), lamps);
		ROUGHNESS = 0.6;
		SPECULAR = 0.2;
	} else if (part == LAMP) {
		glow = LAMPLIGHT * mix(1.2, 3.4, lamps);
	} else if (part == LATTICE) {
		// Two rows of flat bars that cross. What is between them is not there.
		vec2 q = vec2(UV.x / 0.62, UV.y);
		float zig = abs(fract(q.x) - 0.5) * 2.0;
		float bar = min(abs(q.y - zig), abs(q.y - 1.0 + zig));
		float w = fwidth(bar);
		float there = 1.0 - smoothstep(0.10, 0.10 + w, bar);
		there = max(there, step(0.88, abs(q.y - 0.5) * 2.0));
		if (there < 0.5) {
			discard;
		}
	}
	if (part != GLASS && part != LAMP) {
		glow = c * LAMPLIGHT * COLOR.a * mix(0.10, 0.75, lamps);
	}
	ALBEDO = c;
	EMISSION = glow;
	CITY_LIGHT_MIRROR(0.1)
}
