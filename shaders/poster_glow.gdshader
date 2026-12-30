// The light of a poster's lamp on the panels around it: a sheet right in front of them that only adds light (ParisPosters). COLOR: their paint.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_back, shadows_disabled;

#include "res://shaders/city_light.gdshaderinc"
#include "res://shaders/poster_lamp.gdshaderinc"

varying vec3 at;

void vertex() {
	at = VERTEX;
	VERTEX *= step(0.001, city_sky_color.a);      // nothing to draw by day
}

void fragment() {
	ALBEDO = COLOR.rgb * LAMP_COLOR * floodlight(at, vec3(0.0, 0.0, 1.0));
}
