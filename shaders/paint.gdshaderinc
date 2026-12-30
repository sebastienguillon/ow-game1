// Paint of cars and trains as the catalogue has it. Include city_light.gdshaderinc first.

// The light that the film of our camera (AgX, see Look.light) turns into the colour `c`: its curve backwards.
// Full sun is so bright here that the film bleaches all paint: silver came out white, beige as cream, and a
// Ferrari's red as salmon.
vec3 before_film(vec3 c) {
	c = clamp(mat3(vec3(0.5708, 0.1306, 0.0891), vec3(0.3776, 0.8430, 0.1874), vec3(0.0516, 0.0264, 0.7235)) * c, 1e-4, 0.95);
	c = pow(0.4902 * c / (1.0 - c), vec3(1.0 / 1.3));
	return max(mat3(vec3(2.1145, -0.3705, -0.1659), vec3(-1.0274, 1.5529, -0.2547), vec3(-0.0871, -0.1824, 1.4206)) * c, 0.0) / 1.45;
}

// The paint takes less sunlight, until it shows the colour of the catalogue in full sun. `raised` makes up
// for that in all other light: in the shade and at night a car looks as if nothing had been done.
vec3 in_the_sun(vec3 srgb, out float raised, out float strong) {
	const vec3 GREY = vec3(0.3, 0.6, 0.1);
	vec3 full = pow(srgb, vec3(2.2));
	float sun = min(city_sun_color.r, 1.0);
	float most = max(max(full.r, max(full.g, full.b)), 1e-4);
	strong = clamp(1.4 * (most - min(full.r, min(full.g, full.b))), 0.0, 1.0) * sun;
	float red = clamp(1.4 * (full.r - 2.5 * max(full.g, full.b)), 0.0, 1.0) * sun;     // 2.5: or golden yellow is half red
	vec3 seen = before_film(full);
	// Film and sunlight turn red towards orange, and yellow too: golden yellow the most, lemon hardly.
	seen.b += 0.015 * red * seen.r;
	seen.g *= 1.0 + max(full.g - full.b, 0.0) / most * clamp(0.6 - 0.5 * full.g / max(full.r, 1e-4), 0.0, 1.0) * sun;
	seen *= max(1.0 - 0.35 * dot(full, GREY) / dot(seen, GREY), 0.1);      // so much comes from the sky already
	seen /= max(city_sun_color.r, 1.0) * (1.0 + 0.45 * strong + 0.75 * red);
	vec3 c = mix(full, min(seen, full), sun);
	raised = max(pow(dot(full, GREY) / max(dot(c, GREY), 1e-4), 0.95), 1.0);
	return c;
}
