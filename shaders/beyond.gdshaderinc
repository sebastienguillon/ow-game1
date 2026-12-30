// The edge of the map, where the suburbs give way to the holodeck (see Holodeck): tile by tile, as the player comes near.

global uniform sampler2D city_beyond : filter_nearest, repeat_disable, hint_default_black;     // a pixel per square: g in the ring around the map and beside it, r not on the map
global uniform vec4 city_beyond_at;           // xy: its first square, z: how much of the holodeck there is, 0 to 1

const float BEYOND_TILE = 4.0;                // m: a square of the grid

// A number from 0 to 1 for each tile: it changes over when there is that much of the holodeck.
float beyond_tile(vec2 tile) {
	vec3 q = fract(vec3(tile.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z) * 0.98 + 0.01;
}

vec2 beyond_square(vec2 p) {
	return texelFetch(city_beyond, ivec2(floor(p / 200.0) - city_beyond_at.xy), 0).rg;
}

// Whether a point of the suburbs has made room. `inside`: beyond_square().g of the corners. Along the outline of a house MSAA works with points
// beside it, which can lie far outside: such pixels stayed behind as white hairlines. `up` tells apart what lies above each other on a wall; 0 on the ground, whose tiles
// must match those of the floor.
bool beyond_gone(vec2 p, float up, float inside) {
	return beyond_tile(floor(p / BEYOND_TILE) + floor(up / BEYOND_TILE) * 7.0) < city_beyond_at.z && (inside > 0.99 || beyond_square(p).g > 0.5);
}
