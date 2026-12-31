// Every part of a car except its glass, in one material. UV.x is the part (see
// tools/blender/carkit.py), COLOR.r how much open sky the spot sees (baked). Paint colour
// (rgb) and lamp state (a: 0 = parked/off, 0.5 = running, 1.0 = braking, a sixteenth more if the player has switched the lamps
// on and an eighth if off, 2 more for a taxi with a passenger, 4 more for a fire engine whose beacons turn, 8 more for every step that headlamps have risen) arrive in `look`
// for a Vehicle, and as custom data for traffic on rails.
//
// car.gdshader draws it. While a door is open, car_door.gdshader does, with DOOR defined: see door.gdshaderinc.

#include "res://shaders/city_light.gdshaderinc"
#include "res://shaders/paint.gdshaderinc"
#ifdef DOOR
#include "res://shaders/door.gdshaderinc"
#endif

uniform float night : hint_range(0.0, 1.0) = 0.0;
uniform float night_fare = 0.0;               // 1: the taxis charge fare B
uniform vec2 half_size = vec2(0.8, 2.1);      // half the car's width and length
uniform bool has_livery = false;              // Signs on the paint: how much red, black and white ink lies where (tools/livery_sos.py).
uniform sampler2D livery : hint_default_black, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D vignettes : hint_default_white, filter_linear_mipmap_anisotropic, repeat_disable;      // the tax stickers on the windscreens (tools/vignette.py)
uniform vec3 popup = vec3(0.0);                // Headlamps that rise (tools/blender/popup.py): height and place along the car of their hinge, and by how much they turn (rad). 0: none.
instance uniform vec4 look : instance_index(0) = vec4(0.0);

const float RISE_STEPS = 60.0;                 // Vehicle.RISE_STEPS
const vec2 RISE_AT = vec2(0.30, 0.32);         // How dark it is when the lamps of cars on rails rise. Vehicle.LAMPS_UP lies between the two.

varying flat vec3 paint;       // what the sun shines on (see before_film); for a headlamp, the light it gives
varying flat float lift;       // how much more light the paint gets from everything but the sun
varying flat float vivid;      // 1: a strong colour in daylight
varying flat float glow;       // how brightly a lamp shines; for a headlamp, how straight one looks into it
varying vec3 local;
varying flat vec4 stand;       // where the car stands (xz) and its sideways axis

const vec3 TINTS[43] = {
	vec3(1.0), vec3(0.022), vec3(0.62), vec3(0.9), vec3(0.21, 0.004, 0.006), vec3(0.55, 0.56, 0.58),
	vec3(0.035), vec3(0.72, 0.72, 0.70), vec3(0.020), vec3(0.075, 0.066, 0.058), vec3(0.55), vec3(0.015, 0.02, 0.09),
	vec3(0.75, 0.17, 0.012), vec3(0.78), vec3(1.0), vec3(0.52, 0.51, 0.47), vec3(0.050, 0.051, 0.054),
	vec3(0.012, 0.09, 0.42), vec3(0.30, 0.012, 0.016), vec3(0.76, 0.44, 0.004), vec3(0.01, 0.16, 0.05),   // enamel of emblems
	vec3(0.74, 0.70, 0.57), vec3(0.02, 0.38, 0.30), vec3(0.017, 0.018, 0.020),   // the cream of a two-tone body, the green of the Paris transport board, the black of a police car
	vec3(0.0), vec3(0.74, 0.71, 0.62), vec3(0.50, 0.50, 0.47), vec3(0.68, 0.12, 0.004), vec3(0.01, 0.025, 0.24), vec3(0.36, 0.010, 0.010),   // glass has its own; a taxi's sign, its fares A, B and C, the letters
	vec3(0.15, 0.27, 0.04), vec3(0.020, 0.070, 0.036), vec3(0.56, 0.085, 0.015), vec3(0.30, 0.012, 0.016),
	vec3(0.42, 0.43, 0.44), vec3(0.28, 0.285, 0.29), vec3(0.13, 0.136, 0.142),   // the buses of 1983: light green band, dark green skirt, orange and dark red cloth; pressed glass, steel wheels, slate grey plastic
	vec3(0.012, 0.09, 0.42),   // blue beacons
	vec3(0.010, 0.010, 0.011),   // the satin black of a sports car's bonnet and stripes
	vec3(1.0),   // the tax sticker, which has a picture
	vec3(0.60, 0.52, 0.39),   // cream leather
	vec3(0.150, 0.058, 0.020),   // polished walnut
	vec3(1.0)};   // the second paint of a two-tone car, which follows from the first
const vec3 FINISH[43] = {      // roughness, metal, specular
	vec3(0.07, 0.0, 0.55), vec3(0.5, 0.0, 0.4), vec3(0.12, 1.0, 0.5), vec3(0.2, 0.0, 0.5), vec3(0.08, 0.0, 0.7), vec3(0.42, 0.9, 0.5),
	vec3(0.85, 0.0, 0.3), vec3(0.4, 0.0, 0.5), vec3(0.9, 0.0, 0.25), vec3(0.75, 0.0, 0.3), vec3(0.15, 1.0, 0.5), vec3(0.5, 0.0, 0.4),
	vec3(0.1, 0.0, 0.7), vec3(0.22, 0.85, 0.5), vec3(0.62, 0.0, 0.35), vec3(0.3, 0.0, 0.5), vec3(0.55, 0.0, 0.4),
	vec3(0.2, 0.0, 0.5), vec3(0.2, 0.0, 0.5), vec3(0.2, 0.0, 0.5), vec3(0.2, 0.0, 0.5),
	vec3(0.09, 0.0, 0.5), vec3(0.2, 0.0, 0.5), vec3(0.07, 0.0, 0.55),
	vec3(0.05, 0.0, 0.8), vec3(0.38, 0.0, 0.5), vec3(0.2, 0.0, 0.5), vec3(0.2, 0.0, 0.5), vec3(0.2, 0.0, 0.5), vec3(0.3, 0.0, 0.5),
	vec3(0.12, 0.0, 0.5), vec3(0.12, 0.0, 0.5), vec3(0.7, 0.0, 0.3), vec3(0.7, 0.0, 0.3),
	vec3(0.36, 0.85, 0.5), vec3(0.42, 0.8, 0.5), vec3(0.5, 0.0, 0.4),   // clear pressed glass over its reflector, silver paint of steel wheels, slate grey plastic
	vec3(0.12, 0.0, 0.6), vec3(0.38, 0.0, 0.2), vec3(0.03, 0.0, 0.75),   // blue beacons, satin black, a sticker behind glass (as car_glass.gdshader)
	vec3(0.62, 0.0, 0.35), vec3(0.22, 0.0, 0.5), vec3(0.36, 0.0, 0.45)};   // cream leather, polished walnut, the satin second paint

// France drove with yellow headlamps from 1936 to 1993: yellow bulbs behind clear glass. Lemon, not orange, or they look like street lamps.
// The film bleaches bright light. So a lamp that shines into one's eyes is cream with a yellow glow around it, and one far away, too small to
// glow, must be dimmer to look yellow at all.
const vec3 YELLOW = vec3(1.0, 0.74, 0.0);
const float YELLOW_NEAR = 5.5;
const float YELLOW_FAR = 1.2;

// The roof, the pillars and the bumpers of a Renault Espace: brown with the warm paints, grey with the others (docs/vehicle_colors.txt).
const vec3 SECOND_WARM = vec3(0.427, 0.329, 0.227);
const vec3 SECOND_COOL = vec3(0.384, 0.404, 0.420);

const float LIVERY_WIDE = 3.8;                // m that the picture shows from left to right,
const float LIVERY_HIGH = 1.24;               // and that each of its three bands is high: left side, right side, tail
const float LIVERY_TOP = 1.885;
const vec3 LIVERY_RED = vec3(0.847, 0.216, 0.118);
const vec3 LIVERY_BLACK = vec3(0.106, 0.110, 0.125);
const vec3 LIVERY_WHITE = vec3(0.925, 0.929, 0.922);

// The ink at a point of the van. It goes by the place and not by UVs, so every version of the model wears it, down to the smallest.
vec3 ink_at(vec3 p) {
	vec3 px = dFdx(p);
	vec3 py = dFdy(p);
	float down = LIVERY_TOP - p.y;
	if (down < 0.0 || down > LIVERY_HIGH) {
		return vec3(0.0);
	}
	vec2 at = vec2(p.z + 1.70, down);
	vec2 dx = vec2(px.z, -px.y);
	vec2 dy = vec2(py.z, -py.y);
	if (p.z > 2.156 - 0.112 * p.y) {          // behind this the tail begins, which leans forward
		at = vec2(p.x + 0.95, down + 2.0 * LIVERY_HIGH);
		dx.x = px.x;
		dy.x = py.x;
	} else if (p.x > 0.0) {
		at = vec2(2.10 - p.z, down + LIVERY_HIGH);
		dx.x = -px.z;
		dy.x = -py.z;
	}
	vec3 ink = textureGrad(livery, at / LIVERY_WIDE, dx / LIVERY_WIDE, dy / LIVERY_WIDE).rgb;
	// From close by a pixel of the picture covers several of the screen: keep the edges sharp.
	float px_wide = max(length(dx), length(dy)) / LIVERY_WIDE * float(textureSize(livery, 0).x);
	return clamp((ink - 0.5) * clamp(0.8 / max(px_wide, 1e-3), 1.0, 4.0) + 0.5, 0.0, 1.0);
}

void vertex() {
	vec4 l = look + INSTANCE_CUSTOM;
	float rise = 0.0;
	if (popup.z > 0.0) {
		float steps = floor(l.a * 0.125 + 0.001);
		l.a -= steps * 8.0;
		rise = max(steps / RISE_STEPS, step(0.25, INSTANCE_CUSTOM.a) * smoothstep(RISE_AT.x, RISE_AT.y, night));
		if (UV.y > 31.5) {
			float turn = rise * popup.z;
			vec2 way = vec2(cos(turn), sin(turn));
			vec2 at = VERTEX.yz - popup.xy;
			VERTEX.yz = popup.xy + vec2(at.x * way.x - at.y * way.y, at.x * way.y + at.y * way.x);
			NORMAL.yz = vec2(NORMAL.y * way.x - NORMAL.z * way.y, NORMAL.y * way.y + NORMAL.z * way.x);
		}
	}
	paint = vec3(0.0);
	lift = 1.0;
	vivid = 0.0;
	int part = int(UV.x + 0.5);
	if (part == 0 || part == 14 || part == 42) {
		float raised;
		float strong;
		paint = in_the_sun(part == 42 ? (l.r - l.b > 0.1 ? SECOND_WARM : SECOND_COOL) : l.rgb, raised, strong);
		lift = raised;
		vivid = strong;
	}
	float on_call = step(3.5, l.a);
	float state = l.a - 4.0 * on_call;
	float hired = step(1.5, state);
	state -= 2.0 * hired;
	float driven = step(0.25, state);
	// They shine when it is dark, or as the switch says (Vehicle.Lamps): 1 on, 2 off.
	float chosen = round(fract(state * 2.0) * 8.0);
	float lights_on = driven * (chosen < 0.5 ? night : 2.0 - chosen);
	glow = 0.0;
	if (part > 24 && part < 30) {
		// Free: the sign is lit. With a passenger: the lamp of the fare.
		float lit = part == 26 ? hired * (1.0 - night_fare) : (part == 27 ? hired * night_fare : (part == 28 ? 0.0 : 1.0 - hired));
		glow = lit * driven;
	} else if (part == 37 && on_call > 0.5) {
		// A mirror turns around the bulb, twice per second: one sees it flash when it looks this way. The two are not in step.
		float turn = TIME * 12.566 + (VERTEX.x > 0.0 ? 2.2 : 0.0);
		vec2 to_eye = normalize(CAMERA_POSITION_WORLD.xz - MODEL_MATRIX[3].xz + vec2(1e-4));
		glow = 0.03 + smoothstep(0.6, 1.0, dot(to_eye, vec2(cos(turn), sin(turn))));
	} else if (part == 4) {
		glow = driven * (chosen > 1.5 ? 0.0 : 0.02) + lights_on * 0.45 + step(0.75, state) * 4.0;
	} else if (part == 12) {
		glow = lights_on * 0.5;
	} else if (part == 3 || part == 13) {
		// These two parts are the lamp of the number plate behind the car, and headlamps in front of it.
		paint = vec3(6.6, 6.0, 5.0) * lights_on;
		if (VERTEX.z < 0.0) {
			vec2 to_eye = CAMERA_POSITION_WORLD.xz - (MODEL_MATRIX * vec4(0.0, 0.0, VERTEX.z, 1.0)).xz + vec2(1e-4);
			glow = smoothstep(0.5, 1.0, -dot(normalize(to_eye), normalize(MODEL_MATRIX[2].xz)));
			paint = YELLOW * mix(YELLOW_FAR, YELLOW_NEAR, glow * smoothstep(-45.0, -12.0, -length(to_eye))) * lights_on;
			if (popup.z > 0.0) {
				// These are the headlamps. What such a car has in its nose are driving lamps, which stay dark in town.
				// The mark 40 is the main beam beside the dipped one.
				paint *= UV.y > 31.5 && UV.y < 39.5 ? smoothstep(0.7, 1.0, rise) : 0.0;
			}
		}
	}
	local = VERTEX;
	stand = vec4(MODEL_MATRIX[3].xz, normalize(MODEL_MATRIX[0].xz));
}

// The road next to the car as smooth paint mirrors it, with the car's own shadow on it. `p` is a
// point of the car, `d` the direction it mirrors. Returns road colour and sets `blend` (0 = full road, 1 = full far_away).
vec3 road_beside_col(vec3 p, vec3 d, out float blend) {
	float t = p.y / -d.y;
	vec3 g = p + d * t;
	vec4 m = textureLod(city_map, g.xz / CITY_MAP_SIZE, 0.0);
	if (t > 9.0 || m.r * 255.0 > 1.0) {
		blend = 1.0;
		return vec3(0.0);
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
	blend = smoothstep(5.0, 9.0, t);
	return m.gba * m.gba * light;
}

float hash13(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.zyx + 31.32);
	return fract((p.x + p.y) * p.z);
}

void fragment() {
#ifdef DOOR
	if (not_here(local)) {
		discard;
	}
#endif
	int id = int(UV.x + 0.5);
	float sky = id == 39 ? COLOR.b : COLOR.r;
#ifdef DOOR
	if (door.y < 0.5 && (id == 6 || id == 9 || id == 14)) {
		// Daylight falls in through the open door.
		sky = max(sky, 0.55 * smoothstep(1.35, 0.1, length(vec3(local.x * -door.x, local.y, local.z) - vec3(-0.65, 0.8, 0.5 * (door_box.x + door_box.z)))));
	}
#endif
	float raised = lift;
	float strong = vivid;
	if (id == 24) {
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
		if (id == 0 || id == 23) {
			if (id == 0) {
				c = paint;
				if (has_livery) {
					vec3 ink = ink_at(local);
					float all = ink.r + ink.g + ink.b;
					if (all > 0.004) {
						ink /= max(all, 1.0);
						float up;
						float much;
						vec3 one = in_the_sun((LIVERY_RED * ink.r + LIVERY_BLACK * ink.g + LIVERY_WHITE * ink.b) / (ink.r + ink.g + ink.b), up, much);
						all = min(all, 1.0);
						c = mix(paint, one, all);
						raised = mix(lift, up, all);
						strong = mix(vivid, much, all);
					}
				}
				SPECULAR = f.z * (1.0 - 0.4 * strong);
			}
			// Metal flakes that glitter up close, clear lacquer, and road dust on the lower body.
			if (VERTEX.z > -9.0) {
				float near = smoothstep(9.0, 2.0, length(VERTEX));
				float flake = hash13(floor(local * 700.0));
				c *= 1.0 + near * (step(0.93, flake) * 0.22 - 0.015);
			}
			if (local.y < 0.5) {
				float dust = smoothstep(0.5, 0.2, local.y) * (0.5 + 0.5 * hash13(floor(local * 60.0)));
				c = mix(c, vec3(0.17, 0.15, 0.125) / (id == 0 ? raised : 1.0), dust * 0.22);
				ROUGHNESS = f.x + dust * 0.2;
			}
		} else if (id == 14) {
			// Padded roof and seats: vinyl in the colour of the paint, a little darker and greyer.
			c = mix(paint, vec3(dot(paint, vec3(0.3, 0.6, 0.1))), 0.15) * 0.6 + 0.003;
		} else if (id == 42) {
			c = paint;
		} else if (id == 39) {
			// The tax sticker (Vignette). UV.y: its cell in the picture, from 8 on, COLOR.rg: the place in there.
			int cell = int(UV.y + 0.5) - 8;
			c = in_the_sun(texture(vignettes, (vec2(float(cell % 4), float(cell / 4)) + COLOR.rg) * 0.25).rgb, raised, strong);
		}
		ALBEDO = c * mix(0.45, 1.0, sky);
		AO = sky;
		AO_LIGHT_AFFECT = 0.35;
		if (id == 3 || id == 13) {
			// By day one sees the yellow bulb in its mirror, from in front only.
			ALBEDO *= vec3(1.0, 1.0 - 0.16 * glow, 1.0 - 0.72 * glow);
			EMISSION = paint;
		} else if (id == 4) {
			EMISSION = vec3(1.0, 0.03, 0.02) * glow;
		} else if (id == 12) {
			EMISSION = vec3(1.0, 0.25, 0.01) * glow;
		} else if (id == 37) {
			EMISSION = vec3(0.0, 0.06, 1.0) * glow * 7.0;
		} else if (id > 24) {
			EMISSION = c * vec3(1.0, 0.86, 0.62) * glow * (id == 26 ? 4.0 : (id == 27 ? 1.2 : 0.7) + 0.5 * night);
		}
	}
	{
		vec3 wp = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
		CITY_LIGHT_START_G(city_ground_at(wp.xz))
		float road_blend = 1.0;
		vec3 road_col = vec3(0.0);
		if (ROUGHNESS < 0.35 && VERTEX.z > -32.0 && cl_d.y < -0.02) {
			road_col = road_beside_col(wp, cl_d, road_blend);
		}
		if (road_blend > 0.0) {
			float cl_b = length(fwidth(cl_n)) * 2.0;
			float cl_m = ROUGHNESS < 0.35 ? smoothstep(-110.0, -75.0, VERTEX.z) : 0.0;
			if (cl_m > 0.0) {
				cl_r = city_mirror(cl_p, cl_n, cl_d, cl_b);
			}
			if (cl_m < 1.0) {
				cl_r = mix(city_sheen(cl_p, cl_sky, cl_sun, cl_d), cl_r, cl_m);
			}
			cl_r = road_blend < 1.0 ? mix(road_col, cl_r, road_blend) : cl_r;
		} else {
			cl_r = road_col;
		}
		CITY_LIGHT_END
	}
	if (id == 0 || id == 14 || id == 42) {
		IRRADIANCE.rgb *= raised;
		// The film makes pink of red with a little white light on it: what a strong colour mirrors shows at flat angles only.
		RADIANCE.rgb *= 1.0 - strong * smoothstep(0.1, 0.6, dot(NORMAL, VIEW)) * 0.9;
	} else if (id == 39) {
		IRRADIANCE.rgb *= raised;
	}
}
