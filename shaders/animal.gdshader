// An animal of the zoo, drawn as one of many instances and without a skeleton node: its clips lie in a texture (see AnimalKind and tools/animals/motion.py).
// A row per picture of a clip, three pixels per bone: where it takes a point of the skin. In between two pictures the texture's filter goes over smoothly.
// INSTANCE_CUSTOM: x, y = the rows of two clips, z = how much of the second one, w = how light its skin is (1: as painted).
// Below zero, z says that a clip plays by itself: x = its first row, y = how many pictures it has, -1 - z = where in it it was when `clock` was 0.
shader_type spatial;
render_mode cull_back, diffuse_burley;

#include "res://shaders/city_light.gdshaderinc"

// Full sun is so bright here that the film bleaches everything. The colours in the pictures make up for that (before_film in tools/animals/paint.py); this is how much light they need then.
const float FILM = 0.38;

uniform sampler2D color_map : source_color, filter_linear_mipmap_anisotropic;      // alpha: how much it shines
uniform sampler2D face_map : filter_linear_mipmap_anisotropic;                     // which way the skin faces, in the animal's own space; alpha: how much sky it sees
uniform sampler2D motion : filter_linear, repeat_disable;
uniform float clock;                                                                // (s)
const float PICTURES = 8.0;                                                         // per second (ZooAnimals.PICTURES)

varying mat3 bent;          // from the animal's own space, as it was drawn, to the camera's
varying float side;         // both halves share their pictures: -1 on the left

void vertex() {
	vec2 pixel = 1.0 / vec2(textureSize(motion, 0));
	vec4 row0 = vec4(0.0);
	vec4 row1 = vec4(0.0);
	vec4 row2 = vec4(0.0);
	float row = INSTANCE_CUSTOM.x;
	float over = INSTANCE_CUSTOM.z;
	if (over < -0.5) {
		row += fract(clock * PICTURES / INSTANCE_CUSTOM.y - 1.0 - over) * INSTANCE_CUSTOM.y;
		over = 0.0;
	}
	float a = (row + 0.5) * pixel.y;
	float b = (INSTANCE_CUSTOM.y + 0.5) * pixel.y;
	for (int i = 0; i < 4; i++) {
		float w = CUSTOM1[i];
		if (w > 0.002) {
			float x = (floor(CUSTOM0[i] * 255.0 + 0.5) * 3.0 + 0.5) * pixel.x;
			float wa = w * (1.0 - over);
			row0 += wa * textureLod(motion, vec2(x, a), 0.0);
			row1 += wa * textureLod(motion, vec2(x + pixel.x, a), 0.0);
			row2 += wa * textureLod(motion, vec2(x + 2.0 * pixel.x, a), 0.0);
			if (over > 0.0) {
				float wb = w * over;
				row0 += wb * textureLod(motion, vec2(x, b), 0.0);
				row1 += wb * textureLod(motion, vec2(x + pixel.x, b), 0.0);
				row2 += wb * textureLod(motion, vec2(x + 2.0 * pixel.x, b), 0.0);
			}
		}
	}
	vec4 p = vec4(VERTEX, 1.0);
	VERTEX = vec3(dot(row0, p), dot(row1, p), dot(row2, p));
	mat3 turn = transpose(mat3(row0.xyz, row1.xyz, row2.xyz));
	NORMAL = turn * NORMAL;
	bent = mat3(VIEW_MATRIX) * mat3(MODEL_MATRIX) * turn;
	side = COLOR.r * 2.0 - 1.0;
	COLOR.a = INSTANCE_CUSTOM.w;
}

void fragment() {
	vec4 c = texture(color_map, UV);
	vec4 face = texture(face_map, UV);
	vec3 n = face.xyz * 2.0 - 1.0;
	n.x *= side;
	NORMAL = normalize(bent * n);
	ALBEDO = c.rgb * COLOR.a * FILM;
	ROUGHNESS = 1.0 - 0.75 * c.a;
	SPECULAR = 0.15 + 0.35 * c.a;
	AO = face.a;
	CITY_LIGHT
}
