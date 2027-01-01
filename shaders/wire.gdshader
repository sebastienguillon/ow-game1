// The wires over the tracks of the main lines (RailwayWires). Each instance is a piece of wire: x of its transform leads from one end to the other, the length of y is how thick it is (m).
// A wire of 2 cm is thinner than a pixel from 15 m on. So each piece is a strip that faces the camera and is never narrower than a pixel, but lets through as much of what lies behind as it is too wide.
shader_type spatial;
render_mode unshaded, skip_vertex_transform, cull_disabled, depth_draw_never, shadows_disabled;

#include "res://shaders/city_light.gdshaderinc"

uniform float reach = 300.0;      // From here on nothing is left of them (m).

varying flat float thick;
varying float wide;

void vertex() {
	vec3 a = (VIEW_MATRIX * MODEL_MATRIX[3]).xyz;
	vec3 way = (VIEW_MATRIX * vec4(MODEL_MATRIX[0].xyz, 0.0)).xyz;
	thick = length(MODEL_MATRIX[1].xyz);
	vec3 p = a + way * UV.x;
	float pixel = 2.0 * max(-p.z, 0.05) / (abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y);
	wide = max(thick, pixel * 1.25);
	vec3 side = cross(way, p);
	VERTEX = p + side / max(length(side), 1e-5) * (UV.y - 0.5) * wide;
	NORMAL = normalize(-p);
}

void fragment() {
	// Old copper, nearly black against the sky, a little lighter with the sun on it.
	ALBEDO = city_sky_color.rgb * 0.045 + city_sun_color.rgb * 0.012;
	ALPHA = clamp(thick / wide, 0.0, 1.0) * smoothstep(reach, reach * 0.5, -VERTEX.z);
}
