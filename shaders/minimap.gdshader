// The minimap background: roads, blocks colored by zone, and the sea, for any map
// size. `zones` has one pixel per city block (see City.zone_map).
shader_type canvas_item;

uniform sampler2D zones : filter_nearest, repeat_disable;
uniform vec4 zone_colors[5] : source_color;
uniform vec4 road : source_color = vec4(0.6, 0.62, 0.66, 1.0);
uniform vec4 sea : source_color = vec4(0.16, 0.33, 0.45, 1.0);
uniform float block = 100.0;
uniform float road_half = 7.0;
uniform float half_blocks = 20.0;
uniform float coast = 2024.0;
uniform vec2 center = vec2(0.0);   // world position (x, z) in the middle
uniform float yaw = 0.0;
uniform vec2 meters = vec2(400.0); // world size covered

uniform sampler2D plan : source_color, filter_linear_mipmap, repeat_disable;     // Paris: the whole map as a picture
uniform vec4 plan_area = vec4(0.0);                                              // its corner and 1 / its size, or 0

void fragment() {
	vec2 q = (UV - 0.5) * meters;
	float c = cos(yaw);
	float s = sin(yaw);
	vec2 p = center + vec2(q.x * c + q.y * s, -q.x * s + q.y * c);
	float px = fwidth(q.x);
	vec2 at = (p - plan_area.xy) * plan_area.zw;
	vec4 picture = texture(plan, at);

	vec2 b = floor(p / block);
	vec2 local = p - b * block;
	vec2 edge = min(local, block - local) - road_half;       // > 0 inside the block
	float inside = smoothstep(-px, px, min(edge.x, edge.y));
	float valid = step(max(abs(b.x + 0.5), abs(b.y + 0.5)), half_blocks);
	int zone = int(texture(zones, (b + half_blocks + 0.5) / (half_blocks * 2.0)).r * 255.0 + 0.5);
	vec4 land = mix(road, zone_colors[min(zone, 4)], inside * valid);
	COLOR = mix(land, sea, smoothstep(-px, px, max(abs(p.x), abs(p.y)) - coast));
	if (plan_area.z > 0.0) {
		vec2 out_by = abs(at - 0.5);
		COLOR = vec4(mix(picture.rgb, vec3(0.055, 0.058, 0.066), step(0.5, max(out_by.x, out_by.y))), 1.0);
	}
}
