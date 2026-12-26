// Every part of a car except its glass, in one material. UV.x is the part (see
// tools/blender/carkit.py), COLOR.r how much open sky the spot sees (baked). Paint colour
// (rgb) and lamp state (a: 0 = parked/off, 0.5 = running, 1.0 = braking) arrive in `look`
// for a Vehicle, and as custom data for traffic on rails.
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

#include "res://shaders/city_light.gdshaderinc"

uniform float night : hint_range(0.0, 1.0) = 0.0;
uniform vec2 half_size = vec2(0.8, 2.1);      // half the car's width and length
instance uniform vec4 look = vec4(0.0);

varying flat vec3 paint;
varying flat float lights_on;
varying flat float brake;
varying vec3 local;
varying flat vec4 stand;       // where the car stands (xz) and its sideways axis

const vec3 TINTS[21] = {
	vec3(1.0), vec3(0.022), vec3(0.62), vec3(0.9), vec3(0.21, 0.004, 0.006), vec3(0.55, 0.56, 0.58),
	vec3(0.035), vec3(0.72, 0.72, 0.70), vec3(0.020), vec3(0.075, 0.066, 0.058), vec3(0.55), vec3(0.015, 0.02, 0.09),
	vec3(0.75, 0.17, 0.012), vec3(0.78), vec3(1.0), vec3(0.52, 0.51, 0.47), vec3(0.050, 0.051, 0.054),
	vec3(0.012, 0.09, 0.42), vec3(0.30, 0.012, 0.016), vec3(0.76, 0.44, 0.004), vec3(0.01, 0.16, 0.05)};   // enamel of emblems
const vec3 FINISH[21] = {      // roughness, metal, specular
	vec3(0.07, 0.0, 0.55), vec3(0.5, 0.0, 0.4), vec3(0.12, 1.0, 0.5), vec3(0.2, 0.0, 0.5), vec3(0.08, 0.0, 0.7), vec3(0.42, 0.9, 0.5),
	vec3(0.85, 0.0, 0.3), vec3(0.4, 0.0, 0.5), vec3(0.9, 0.0, 0.25), vec3(0.75, 0.0, 0.3), vec3(0.15, 1.0, 0.5), vec3(0.5, 0.0, 0.4),
	vec3(0.1, 0.0, 0.7), vec3(0.22, 0.85, 0.5), vec3(0.62, 0.0, 0.35), vec3(0.3, 0.0, 0.5), vec3(0.55, 0.0, 0.4),
	vec3(0.2, 0.0, 0.5), vec3(0.2, 0.0, 0.5), vec3(0.2, 0.0, 0.5), vec3(0.2, 0.0, 0.5)};

void vertex() {
	vec4 l = look + INSTANCE_CUSTOM;
	paint = pow(l.rgb, vec3(2.2));
	lights_on = step(0.25, l.a);
	brake = step(0.75, l.a);
	local = VERTEX;
	stand = vec4(MODEL_MATRIX[3].xz, normalize(MODEL_MATRIX[0].xz));
}

// The road next to the car as smooth paint mirrors it, with the car's own shadow on it. `p` is a
// point of the car, `d` the direction it mirrors. (city_mirror() starts too far out for this.)
vec3 road_beside(vec3 p, vec3 d, vec3 far_away) {
	float t = p.y / -d.y;
	vec3 g = p + d * t;
	vec4 m = textureLod(city_map, g.xz / CITY_MAP_SIZE, 0.0);
	if (t > 9.0 || m.r * 255.0 > 1.0) {
		return far_away;
	}
	// The shadow is the car's outline, shifted away from the sun in step with the height that casts it.
	vec2 along = vec2(-stand.w, stand.z);
	vec2 q = vec2(dot(g.xz - stand.xy, stand.zw), dot(g.xz - stand.xy, along));
	vec2 k = vec2(dot(city_sun_dir.xz, stand.zw), dot(city_sun_dir.xz, along)) / max(city_sun_dir.y, 0.05);
	k = mix(vec2(1e-3), k, step(vec2(1e-3), abs(k)));
	vec2 a = (-half_size - q) / k;
	vec2 b = (half_size - q) / k;
	vec2 from = min(a, b);
	vec2 to = max(a, b);
	float own = smoothstep(0.0, 0.25, min(min(to.x, to.y), 1.15) - max(max(from.x, from.y), 0.2));
	float shade = textureLod(city_shade, g.xz / CITY_MAP_SIZE, 0.0).r;
	float lit = smoothstep(-1.5, 1.5, 0.5 - shade) * max(city_sun_dir.y, 0.0) * (1.0 - own);
	vec3 light = city_sun_color.rgb * (lit + 0.03) + city_sky_color.rgb * 0.4 * (1.0 - 0.5 * own) + city_glow(0.0) * 1.5;
	return mix(m.gba * m.gba * light, far_away, smoothstep(5.0, 9.0, t));
}

float hash13(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.zyx + 31.32);
	return fract((p.x + p.y) * p.z);
}

void fragment() {
	int id = int(UV.x + 0.5);
	float sky = COLOR.r;
	if (id >= 21) {
		// Glass, on the light version for distant traffic.
		ALBEDO = vec3(0.012, 0.014, 0.016);
		ROUGHNESS = 0.05;
		SPECULAR = 0.8;
	} else {
		vec3 c = TINTS[id];
		vec3 f = FINISH[id];
		ROUGHNESS = f.x;
		METALLIC = f.y;
		SPECULAR = f.z;
		if (id == 0) {
			c = paint;
			// Metal flakes that glitter up close, clear lacquer, and road dust on the lower body.
			if (VERTEX.z > -9.0) {
				float near = smoothstep(9.0, 2.0, length(VERTEX));
				float flake = hash13(floor(local * 700.0));
				c *= 1.0 + near * (step(0.93, flake) * 0.22 - 0.015);
			}
			if (local.y < 0.5) {
				float dust = smoothstep(0.5, 0.2, local.y) * (0.5 + 0.5 * hash13(floor(local * 60.0)));
				c = mix(c, vec3(0.17, 0.15, 0.125), dust * 0.22);
				ROUGHNESS = f.x + dust * 0.2;
			}
		} else if (id == 14) {
			// Padded roof and seats: vinyl in the colour of the paint, a little darker and greyer.
			c = mix(paint, vec3(dot(paint, vec3(0.3, 0.6, 0.1))), 0.15) * 0.6 + 0.003;
		}
		ALBEDO = c * mix(0.45, 1.0, sky);
		AO = sky;
		AO_LIGHT_AFFECT = 0.35;
		if (id == 3) {
			EMISSION = vec3(1.0, 0.96, 0.9) * lights_on * night * 7.0;
		} else if (id == 4) {
			EMISSION = vec3(1.0, 0.03, 0.02) * (lights_on * (0.02 + night * 0.45) + brake * 4.0);
		} else if (id == 12) {
			EMISSION = vec3(1.0, 0.25, 0.01) * lights_on * night * 0.5;
		} else if (id == 13) {
			// Round lamps of older cars: a mirror by day, lit at night.
			EMISSION = vec3(1.0, 0.93, 0.8) * lights_on * night * 7.0;
		}
	}
	CITY_LIGHT_MIRROR(0.35)
	if (ROUGHNESS < 0.35 && VERTEX.z > -32.0) {
		vec3 d = (INV_VIEW_MATRIX * vec4(reflect(-VIEW, NORMAL), 0.0)).xyz;
		if (d.y < -0.02) {
			RADIANCE.rgb = road_beside((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, d, RADIANCE.rgb);
		}
	}
}
