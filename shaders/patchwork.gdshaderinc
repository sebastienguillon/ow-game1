// For what is drawn in large pieces, a sheet of the map each: the city as seen from afar (see ParisAround). The chunks that
// are loaded as they are must not show in it.

uniform bool patchwork = false;
uniform sampler2D loaded_chunks : filter_nearest, repeat_disable, hint_default_black;      // a pixel for each chunk of the map
uniform vec2 first_chunk = vec2(0.0);

// number: of a chunk, row by row.
bool chunk_is_loaded(float number) {
	int n = int(number + 0.5);
	int across = textureSize(loaded_chunks, 0).x;
	return texelFetch(loaded_chunks, ivec2(n % across, n / across), 0).r > 0.5;
}

bool place_is_loaded(vec2 p) {
	return texelFetch(loaded_chunks, ivec2(floor(p / 200.0) - first_chunk), 0).r > 0.5;
}
