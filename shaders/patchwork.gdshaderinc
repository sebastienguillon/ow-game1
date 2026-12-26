// For what is drawn in large pieces, a sheet of the map each: the city as seen from afar (see ParisAround). The chunks that
// are loaded as they are must not show in it.

uniform bool patchwork = false;
uniform sampler2D loaded_chunks : filter_nearest, repeat_disable, hint_default_black;      // a pixel for each chunk of the map
uniform vec2 first_chunk = vec2(0.0);

// number: of a chunk, see number_of() in tools/paris/bake.py. It says where the chunk lies, not how large the map is.
bool chunk_is_loaded(float number) {
	int n = int(number + 0.5);
	return texelFetch(loaded_chunks, ivec2(n % 1000 - 500, n / 1000 - 500) - ivec2(first_chunk), 0).r > 0.5;
}

bool place_is_loaded(vec2 p) {
	return texelFetch(loaded_chunks, ivec2(floor(p / 200.0) - first_chunk), 0).r > 0.5;
}
