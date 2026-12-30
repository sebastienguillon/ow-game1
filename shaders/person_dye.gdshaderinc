// The light copies of the people carry their colours in the vertices. The alpha tells what dyes a vertex: FAR_ZONES in
// tools/blender/person.py. Cloth and hair are grey there, around 0.5.

// Full sun is so bright here that the film bleaches everything (see before_film in paint.gdshaderinc). With this much less of it, clothes
// have the colours that Wardrobe gives them.
const float FILM = 0.55;

vec3 person_dye(vec4 c, vec3 above, vec3 below, vec3 hair, vec3 skin) {
	int zone = int(c.a * 4.0 + 0.5);
	vec3 dye = vec3(1.0);
	if (zone == 1) {
		dye = skin;
	} else if (zone == 2) {
		dye = hair / 0.5;
	} else if (zone == 3) {
		dye = below / 0.5;
	} else if (zone == 4) {
		dye = above / 0.5;
	}
	return c.rgb * dye * FILM;
}
