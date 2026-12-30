// The dark patch on the road under a car, where hardly any skylight gets in. Without it cars seem
// to float. Multiplies what is already on screen. Made by Look.under_car().
// UV: metres from the middle of the car. UV2: half its width and length. COLOR.rg: half track and
// half wheelbase, / 4 m.
shader_type spatial;
render_mode blend_mul, unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;

#include "res://shaders/city_light.gdshaderinc"

const float CLEARANCE = 0.22;    // height of the floor of the car (m)
const float FLANK = 0.7;         // height of its sides (m)

varying flat vec4 axes;          // sideways and lengthwise
varying flat float strength;
varying vec3 spot;
varying vec2 g_uv;
varying flat vec2 g_half;
varying flat vec2 g_axles;

void vertex() {
	// Flat on the road, however the car leans.
	// Instanced cars (TrafficManager.car_grounds) pass half width/length and half track/wheelbase (/4) in INSTANCE_CUSTOM.
	axes = vec4(normalize(MODEL_MATRIX[0].xz), normalize(MODEL_MATRIX[2].xz));
	bool inst = INSTANCE_CUSTOM.x > 0.0;
	g_half = inst ? INSTANCE_CUSTOM.xy : UV2;
	g_axles = inst ? INSTANCE_CUSTOM.zw : COLOR.rg;
	vec3 vtx = inst ? vec3(VERTEX.x * (g_half.x + 0.5), 0.0, VERTEX.z * (g_half.y + 0.5)) : VERTEX;
	g_uv = inst ? vtx.xz : UV;
	float under = MODEL_MATRIX[3].y + vtx.y;
	float road = under > 0.09 ? 0.15 : 0.0;      // sidewalk (City.CURB_H) or street
	strength = (1.0 - smoothstep(0.15, 0.6, abs(under - road))) * smoothstep(0.5, 0.9, MODEL_MATRIX[1].y);
	spot = vec3(MODEL_MATRIX[3].x, road + 0.015, MODEL_MATRIX[3].z);
	spot.xz += axes.xy * vtx.x + axes.zw * vtx.z;
	if (city_ground_area.z > 0.0) {
		// Hills: flat under the wheels, wherever those stand.
		road = city_ground_at(MODEL_MATRIX[3].xz);
		strength = (1.0 - smoothstep(0.35, 0.8, abs(under - road))) * smoothstep(0.5, 0.9, MODEL_MATRIX[1].y);
		spot = (MODEL_MATRIX * vec4(vtx, 1.0)).xyz + vec3(0.0, 0.025, 0.0);
	}
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(spot, 1.0);
}

void fragment() {
	// How much sky the spot sees past the edge of the car: a low gap from under it, a low wall from outside.
	vec2 q = abs(g_uv) - (g_half - 0.12);
	float out_by = length(max(q, 0.0));
	float in_by = max(-max(q.x, q.y), 0.0);
	float beside = 0.5 + 0.5 * out_by / sqrt(out_by * out_by + FLANK * FLANK);
	float below = 0.5 - 0.5 * in_by / sqrt(in_by * in_by + CLEARANCE * CLEARANCE);
	float sky = out_by > 0.0 ? beside : below + 0.03;
	vec2 tyre = max(abs(abs(g_uv) - g_axles * 4.0) - vec2(0.08, 0.05), 0.0);
	sky *= mix(0.25, 1.0, smoothstep(0.0, 0.2, length(tyre)));

	// Where the sun shines on the road, the sky matters less.
	vec2 away = max(q, 0.0) * sign(g_uv) + vec2(1e-4);
	vec2 side = normalize(axes.xy * away.x + axes.zw * away.y);
	float shade = textureLod(city_shade, spot.xz / CITY_MAP_SIZE, 0.0).r;
	float sunny = smoothstep(1.5, -1.5, shade) * smoothstep(-0.1, 0.2, city_sun_dir.y) * step(0.01, city_sun_color.r);
	sunny *= smoothstep(-0.25, 0.25, dot(side, normalize(city_sun_dir.xz + vec2(1e-4)))) * smoothstep(0.0, 0.05, out_by);
	sky = mix(sky, 1.0, 0.75 * sunny);

	float edge = 1.0 - smoothstep(0.25, 0.6, out_by);
	ALBEDO = vec3(mix(1.0, sky, edge * strength));
}
