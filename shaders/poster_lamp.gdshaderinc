// The floodlight over a poster (ParisPosters). It burns at night. All places are in the poster's own space: x to the right, y up, z off the wall.

uniform vec3 lamp;

const vec3 LAMP_COLOR = vec3(1.0, 0.82, 0.60);

// Light at a place that faces n. Weaker with the distance than a bare lamp's: the reflector throws most of it down to the lower edge.
float floodlight(vec3 at, vec3 n) {
	vec3 to = lamp - at;
	float d = length(to);
	to /= d;
	float beam = smoothstep(-0.35, 0.55, dot(-to, normalize(vec3(0.0, -1.0, -0.9))));
	return beam * max(dot(n, to) + 0.25, 0.0) / (1.0 + d * (0.6 + 0.35 * d)) * city_sky_color.a;
}
