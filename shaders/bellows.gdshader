// The bellows between the two parts of an articulated bus. The mesh is straight, around the joint (z = 0, on the road), and belongs to the
// rear part. `bend` says how far the front part is turned to the left and pitched up from there (rad); each fold turns by its share.
// COLOR.r: how much open sky the spot sees (baked), as in car.gdshader.
shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;

#include "res://shaders/city_light.gdshaderinc"

uniform float half_long = 0.45;               // from the joint to either end (m)
instance uniform vec2 bend = vec2(0.0);

vec3 turned(vec3 v, vec2 a) {
	vec2 c = cos(a);
	vec2 s = sin(a);
	v.yz = vec2(c.y * v.y - s.y * v.z, s.y * v.y + c.y * v.z);
	return vec3(c.x * v.x + s.x * v.z, v.y, c.x * v.z - s.x * v.x);
}

void vertex() {
	float f = clamp(0.5 - 0.5 * VERTEX.z / half_long, 0.0, 1.0);
	// The middle line is a curve that leaves both parts straight.
	vec3 middle = vec3(0.0, 0.0, half_long) * (1.0 - f) * (1.0 - f) + turned(vec3(0.0, 0.0, -half_long), bend) * f * f;
	VERTEX = middle + turned(vec3(VERTEX.xy, 0.0), bend * f);
	NORMAL = turned(NORMAL, bend * f);
}

void fragment() {
	float sky = COLOR.r;
	ALBEDO = vec3(0.52, 0.51, 0.47) * mix(0.45, 1.0, sky);      // light grey cloth, like ENAMEL of the stiff ones further away
	ROUGHNESS = 0.75;
	SPECULAR = 0.35;
	AO = sky;
	AO_LIGHT_AFFECT = 0.35;
	if (!FRONT_FACING) {
		NORMAL = -NORMAL;
	}
	CITY_LIGHT
}
