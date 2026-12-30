// The two tubes behind the ceiling of a telephone booth (PhoneModel). All places are in the booth's own space: y up from the sidewalk, the door on the side of +z.

const vec3 TUBES = vec3(0.70, 0.86, 1.0);
const float CEILING = 2.24;

// 1 when they burn. They come on at dusk.
float tubes_on(float works) {
	return works * smoothstep(0.25, 0.6, city_sky_color.a);
}

// Light at a place that faces n: from the nearest part of the ceiling, and a little from all sides, because the metal in there throws it back.
float tube_light(vec3 at, vec3 n) {
	vec3 to = vec3(clamp(at.x, -0.3, 0.3), CEILING, clamp(at.z, -0.3, 0.3)) - at;
	float d2 = dot(to, to);
	return max(dot(n, to / sqrt(d2 + 0.0001)) + 0.12, 0.0) / (0.55 + d2) + 0.16;
}
