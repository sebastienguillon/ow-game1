// What a train mirrors in the sheds of the Gare de Lyon. The map has the roof of the building there and nothing below it, so the houses that `city_mirror` looks for are no use: panes looked shattered.
// Include city_light.gdshaderinc first.

uniform vec3 station_corner = vec3(1.0e7, 0.0, 1.0e7);    // where the axes of the station begin, and the way they go (see terminus.gdshader; `across` is a name that CITY_LIGHT_MIRROR uses)
uniform vec3 station_along = vec3(1.0, 0.0, 0.0);
uniform vec3 station_across = vec3(0.0, 0.0, 1.0);

// A place in the station: along the tracks, across them, and the height above the street.
vec3 in_station(vec3 world) {
	vec3 q = world - station_corner;
	return vec3(dot(q, station_along), dot(q, station_across), q.y);
}

bool is_in_shed(vec3 at) {
	return at.x > 26.0 && at.x < 211.0 && at.y > 0.0 && at.y < 82.0;
}

// The windows in their walls, the glass in the roof, the floor. p: a place in the station, back: where the view goes from there, rough: of the surface. What is rough sees no single pane.
vec3 in_the_shed(vec3 p, vec3 back, float rough) {
	vec3 d = vec3(dot(back, station_along), dot(back, station_across), back.y);
	vec3 glass = city_sky_color.rgb * 0.60 + city_sun_color.rgb * 0.11 * max(city_sun_dir.y, 0.0);
	vec3 stone = glass * vec3(0.30, 0.25, 0.19) + vec3(0.060, 0.046, 0.030) * city_sky_color.a;
	vec3 even = mix(stone * 0.8, glass * 0.55, smoothstep(-0.2, 0.9, d.z));
	float dull = smoothstep(0.25, 0.45, rough);
	if (dull >= 1.0) {
		return even;
	}
	float far = (d.y > 0.0 ? 82.0 - p.y : p.y) / max(abs(d.y), 1e-3);
	float h = p.z + d.z * far;
	float blur = 0.3 + far * 0.01;
	vec3 sharp;
	if (h < 11.4) {
		sharp = stone * 0.8;
	} else if (h < 24.85) {
		float u = abs(fract((p.x + d.x * far - 26.0) / 6.1667) - 0.5) * 6.1667;
		float pane = smoothstep(14.6 - blur, 14.6 + blur, h) * (1.0 - smoothstep(18.2 - blur, 18.2, h) * smoothstep(20.2 + blur, 20.2, h)) * smoothstep(2.65 + blur, 2.65 - blur, u);
		sharp = mix(stone * (h < 14.6 ? 0.35 : 1.0), city_sky_color.rgb * 0.75, pane);
	} else {
		vec2 q = p.xy + d.xy / max(d.z, 1e-3) * (29.0 - p.z);
		float x = abs(abs(q.y - 41.0) - 20.5);
		float bay = abs(fract((q.x - 26.0) / 12.3333) - 0.5) * 12.3333;
		sharp = mix(stone * 0.2, glass, smoothstep(1.5, 2.5, x) * smoothstep(16.0, 14.8, x) * smoothstep(5.1, 4.2, bay));
	}
	return mix(sharp, even, dull);
}
