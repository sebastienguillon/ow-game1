// The city plan on the minimap and the big map, printed on paper. Of an invented city: roads, blocks colored by zone,
// and the sea, for any map size. `zones` has one pixel per city block (see City.zone_map). Of Paris: a picture of the whole map.
shader_type canvas_item;

uniform sampler2D zones : filter_nearest, repeat_disable;
uniform vec4 zone_colors[5] : source_color;
uniform vec4 road : source_color = vec4(1.0, 1.0, 0.985, 1.0);
uniform vec4 sea : source_color = vec4(0.62, 0.792, 0.886, 1.0);
uniform vec4 sheet : source_color = vec4(0.984, 0.957, 0.886, 1.0);
uniform float block = 100.0;
uniform float road_half = 7.0;
uniform float half_blocks = 20.0;
uniform float coast = 2024.0;
uniform vec2 center = vec2(0.0);   // world position (x, z) in the middle
uniform float yaw = 0.0;
uniform vec2 meters = vec2(400.0); // world size covered

uniform sampler2D plan : source_color, filter_linear_mipmap, repeat_disable;     // Paris: the whole map as a picture
uniform vec4 plan_area = vec4(0.0);                                              // its corner and 1 / its size, or 0
uniform sampler2D outline : filter_nearest, repeat_disable;                      // a pixel for each square of it, and of one more around: 1 there is a map, 0.5 the holodeck

// The plan is baked in the colors of a screen (`tones` in tools/paris/bake.py). These are the inks they are printed with:
// house, street, sidewalk, court, garden, path, water, ring road, landmark.
const vec3 BAKED[9] = {
	vec3(0.282, 0.290, 0.314), vec3(0.659, 0.675, 0.706), vec3(0.439, 0.451, 0.478), vec3(0.345, 0.357, 0.384), vec3(0.259, 0.439, 0.243),
	vec3(0.549, 0.518, 0.408), vec3(0.173, 0.345, 0.478), vec3(0.839, 0.737, 0.502), vec3(0.620, 0.502, 0.345) };
const vec3 INKS[9] = {
	vec3(0.898, 0.827, 0.729), vec3(1.000, 1.000, 0.984), vec3(0.969, 0.945, 0.886), vec3(0.933, 0.882, 0.796), vec3(0.698, 0.816, 0.588),
	vec3(0.910, 0.898, 0.745), vec3(0.620, 0.792, 0.886), vec3(0.961, 0.698, 0.282), vec3(0.769, 0.502, 0.439) };

// Between two colors of the plan, along an edge or far zoomed out, lies a mixture of their inks: each counts by how near it is.
vec3 printed(vec3 c) {
	vec3 sum = vec3(0.0);
	float all = 0.0;
	for (int i = 0; i < 9; i++) {
		vec3 d = c - BAKED[i];
		float near = dot(d, d) + 1e-4;
		float w = 1.0 / (near * near * sqrt(near));
		sum += INKS[i] * w;
		all += w;
	}
	return sum / all;
}

void fragment() {
	vec4 light = COLOR;                                      // `modulate`: the paper is darker at night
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
	vec4 color = mix(land, sea, smoothstep(-px, px, max(abs(p.x), abs(p.y)) - coast));
	if (plan_area.z > 0.0) {
		ivec2 k = ivec2(floor((p - plan_area.xy) / 200.0)) + 1;
		ivec2 n = textureSize(outline, 0);
		float there = k.x >= 0 && k.y >= 0 && k.x < n.x && k.y < n.y ? texelFetch(outline, k, 0).r : 0.0;
		// Beyond the map the sheet is blank, but for the holodeck, 200 m deep.
		vec2 grid = abs(fract(p / 25.0 - 0.5) - 0.5) * 25.0;
		float lines = (1.0 - smoothstep(0.35 * px, 1.1 * px, min(grid.x, grid.y))) * step(0.25, there) * clamp(2.6 - px, 0.0, 1.0);
		vec3 beyond = mix(sheet.rgb, vec3(0.85, 0.50, 0.18), lines * 0.6);
		color = vec4(there < 0.75 ? beyond : printed(picture.rgb), 1.0);
	}
	COLOR = color * light;
}
