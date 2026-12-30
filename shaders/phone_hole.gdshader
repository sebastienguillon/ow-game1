// The bullet hole in the telephone booth of "Le Père Noël est une ordure" (PhoneBooths). The picture is drawn by tools/bullet_hole.py: red: how white the glass is, green and blue: which way a splinter
// leans, alpha: how much of the view it hides.
shader_type spatial;
render_mode blend_mix, cull_disabled, depth_draw_never, diffuse_burley, specular_schlick_ggx, shadows_disabled;

#include "res://shaders/city_light.gdshaderinc"
#include "res://shaders/phone_lamp.gdshaderinc"

uniform sampler2D hole : hint_default_transparent, filter_linear_mipmap_anisotropic, repeat_disable;

varying vec3 at;
varying vec3 n;

void vertex() {
	at = VERTEX;
	n = NORMAL;
}

void fragment() {
	vec4 glass = texture(hole, UV);
	vec2 lean = (glass.gb - 0.5) * 1.6;
	vec3 side = FRONT_FACING ? n : -n;
	// The pane faces +x in the space of the booth.
	vec3 facet = normalize(side + vec3(0.0, lean.y, lean.x));
	NORMAL = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(facet, 0.0)).xyz);
	// Broken glass is a little green, and scatters what comes from behind it, too.
	ALBEDO = vec3(0.60, 0.69, 0.68) * pow(glass.r, 1.3);
	// Gone before the pane is (PhoneBooths.NEAR).
	ALPHA = glass.a * smoothstep(68.0, 45.0, -VERTEX.z);
	ROUGHNESS = 0.18;
	SPECULAR = 0.9 * step(0.05, glass.r);
	EMISSION = TUBES * ALBEDO * (tube_light(at, -side) * 0.8 + tube_light(at, vec3(0.0, 1.0, 0.0)) * 0.45) * tubes_on(1.0);
	BACKLIGHT = ALBEDO * 0.7;
	CITY_LIGHT
}
