class_name CityLight
extends Node
## Daylight in the streets: how much sky each place sees, and how
## much sunlight reaches it off walls and pavements.
##
## The city is made of boxes, so a height map describes it. Chunks paint their buildings
## into it when they load; the graphics card then walks through the map to fill two light
## volumes around the player (fine cells nearby, coarse ones further out) and a map of the
## sun's shadows. It refreshes one small tile per frame, so the cost is low and constant.
## Shaders read the result through city_light.gdshaderinc.
##
## All maps are fixed to the world and wrap around: moving on replaces only what is new.

const MAP_CHUNKS := 8                 ## Width of the height map, in chunks. Also in the shaders.
const MAP_SIZE := MAP_CHUNKS * City.CHUNK
const PIXELS := 200                   ## Of the height map, per chunk (1 m each).
const SHADE_PIXEL := 2.0              ## Shadow map resolution (m).
const CELLS := 160                    ## Width of the light volumes, in cells.
const LAYERS := 12
const TOP := 90.0                     ## Height of the volumes (m).
const TILE := 16                      ## Cells refreshed at once.
const TILES := CELLS / TILE
const CELL := [2.5, 10.0]             ## Cell width of the near and far volumes (m).
const FIRST_STEP := [1.1, 3.0]
const GROWTH := [1.205, 1.17]
const NAMES := ["city_sky_near", "city_sun_near", "city_sky_far", "city_sun_far"]
const NOWHERE := Vector2i(1 << 30, 0)

var focus := Vector3.ZERO
var sun_dir := Vector3.UP             ## Towards the sun.
var sunny := true
var _rd: RenderingDevice              ## Null without a graphics card (tests).
var _map := RID()
var _staging := RID()                 ## Reused 200 x 200 RGBA8 upload texture for _paint_map().
var _shade := RID()
var _volumes: Array[RID] = []
var _wrappers: Array[Texture] = []
var _nearest := RID()
var _light_shader := RID()
var _light_pipeline := RID()
var _shade_shader := RID()
var _shade_pipeline := RID()
var _light_sets: Array[RID] = []      ## One per volume.
var _shade_set := RID()
var _pictures := {}                   ## Chunk -> its picture, for all chunks in the world.
var _map_keys: Array[Vector2i] = []   ## Which chunk each square of the map holds.
var _due: Array[Vector2i] = []        ## Chunks that came into range and are not on the map yet.
var _tiles: Array = [[], []]          ## Which tile of the world each tile of a volume holds.
var _chunk := NOWHERE
var _centers := [NOWHERE, NOWHERE]
var _new_tiles: Array[Vector3i] = []  ## Tiles to compute first: x, z, volume.
var _new_shades: Array[Vector2i] = []
var _next_tile := 0
var _next_shade := 0


static func create() -> CityLight:
	var l := CityLight.new()
	l.name = "CityLight"
	l._rd = RenderingServer.get_rendering_device()
	l._map_keys.resize(MAP_CHUNKS * MAP_CHUNKS)
	l._map_keys.fill(NOWHERE)
	for v in 2:
		l._tiles[v].resize(TILES * TILES)
		l._tiles[v].fill(NOWHERE)
	if l._rd != null:
		l._make_resources()
	return l


func _exit_tree() -> void:
	if _rd == null:
		return
	RenderingServer.global_shader_parameter_set("city_light_center", Vector4.ZERO)
	for n: String in NAMES + ["city_map", "city_shade"]:
		RenderingServer.global_shader_parameter_set(n, null)
	_wrappers.clear()
	for r: RID in [_light_shader, _shade_shader, _map, _staging, _shade, _nearest] + _volumes:     # frees what depends on them too
		if r.is_valid():
			_rd.free_rid(r)
	_rd = null


# --- The height map ---------------------------------------------------------------------------

## The picture of a chunk: red = height in meters, the rest = square root of the colour.
## `boxes`: [Rect2 (m, inside the chunk), height, linear colour], in any order. Runs on worker threads.
static func paint(boxes: Array) -> PackedByteArray:
	var img := Image.create_empty(PIXELS, PIXELS, false, Image.FORMAT_RGBA8)
	img.fill(_code(0.0, Color(0.085, 0.085, 0.088)))        # streets
	boxes.sort_custom(func(a: Array, b: Array) -> bool: return a[1] < b[1])
	for b: Array in boxes:
		var r: Rect2 = b[0]
		var from := Vector2i(r.position.round())
		img.fill_rect(Rect2i(from, Vector2i(r.end.round()) - from), _code(b[1], b[2]))
	return img.get_data()


static func _code(height: float, c: Color) -> Color:
	return Color(roundf(height) / 255.0, sqrt(c.r), sqrt(c.g), sqrt(c.b))


## Call it when a chunk enters the world. More chunks are loaded than the map holds: this one
## goes on the map when the focus is close enough.
func add_chunk(key: Vector2i, picture: PackedByteArray) -> void:
	_pictures[key] = picture
	if _in_range(key):
		_paint_map(key)


func remove_chunk(key: Vector2i) -> void:
	_pictures.erase(key)


func _in_range(key: Vector2i) -> bool:
	var d := key - City.chunk_of(focus)
	return mini(d.x, d.y) >= -MAP_CHUNKS / 2 and maxi(d.x, d.y) < MAP_CHUNKS / 2


## Puts the picture of chunk `key` on the map, or nothing if it is in the sea.
func _paint_map(key: Vector2i) -> void:
	var slot := Vector2i(posmod(key.x, MAP_CHUNKS), posmod(key.y, MAP_CHUNKS))
	_map_keys[slot.y * MAP_CHUNKS + slot.x] = key
	if _rd == null:
		return
	var picture: PackedByteArray = _pictures.get(key, PackedByteArray())
	if picture.is_empty():
		picture.resize(PIXELS * PIXELS * 4)
	_rd.texture_update(_staging, 0, picture)
	_rd.texture_copy(_staging, _map, Vector3.ZERO, Vector3(slot.x * PIXELS, slot.y * PIXELS, 0), Vector3(PIXELS, PIXELS, 1), 0, 0, 0, 0)
	if not _new_shades.has(key):
		_new_shades.append(key)
	# Light computed before the chunk was there is wrong.
	var area := Rect2(Vector2(key) * City.CHUNK, Vector2.ONE * City.CHUNK).grow(40.0)
	for v in 2:
		var size: float = TILE * CELL[v]
		for i in TILES * TILES:
			var at: Vector2i = _tiles[v][i]
			if at != NOWHERE and area.intersects(Rect2(Vector2(at) * size, Vector2.ONE * size)):
				_ask(at, v)


func _ask(tile: Vector2i, volume: int) -> void:
	var job := Vector3i(tile.x, tile.y, volume)
	if not _new_tiles.has(job):
		_new_tiles.append(job)


# --- Every frame ------------------------------------------------------------------------------

func _process(_delta: float) -> void:
	_follow()
	if not _due.is_empty():
		_paint_map(_due.pop_back())
	if _rd == null:
		return
	var list := _rd.compute_list_begin()
	_compute_shade(list, _new_shades.pop_front() if not _new_shades.is_empty() else _round_shade())
	_rd.compute_list_add_barrier(list)
	_compute_tile(list, _new_tiles.pop_front() if not _new_tiles.is_empty() else _round_tile())
	_rd.compute_list_end()


## Computes everything right now (while loading, or after a jump in time).
func refresh() -> void:
	_follow()
	for key in _due:
		_paint_map(key)
	_due.clear()
	if _rd == null:
		return
	var list := _rd.compute_list_begin()
	for key in _map_keys:
		if key != NOWHERE:
			_compute_shade(list, key)
	_rd.compute_list_add_barrier(list)
	for v in 2:
		for at: Vector2i in _tiles[v]:
			_compute_tile(list, Vector3i(at.x, at.y, v))
	_rd.compute_list_end()
	_new_shades.clear()
	_new_tiles.clear()


func _round_shade() -> Vector2i:
	_next_shade = (_next_shade + 1) % _map_keys.size()
	return _map_keys[_next_shade]


## The near volume gets three turns out of four.
func _round_tile() -> Vector3i:
	_next_tile += 1
	var v := 1 if _next_tile % 4 == 0 else 0
	var i := (_next_tile / 4 if v == 1 else _next_tile - _next_tile / 4) % (TILES * TILES)
	var at: Vector2i = _tiles[v][i]
	return Vector3i(at.x, at.y, v)


## Moves everything along with the focus: lists the chunks and tiles that came into range.
func _follow() -> void:
	var c := City.chunk_of(focus)
	if c != _chunk:
		_chunk = c
		_due.clear()
		for dz in range(-MAP_CHUNKS / 2, MAP_CHUNKS / 2):
			for dx in range(-MAP_CHUNKS / 2, MAP_CHUNKS / 2):
				var k := c + Vector2i(dx, dz)
				if _map_keys[posmod(k.y, MAP_CHUNKS) * MAP_CHUNKS + posmod(k.x, MAP_CHUNKS)] != k and (_pictures.has(k) or not City.chunk_has_land(k)):
					_due.append(k)
	var tiles_moved := false
	for v in 2:
		var size: float = TILE * CELL[v]
		var center := Vector2i(roundi(focus.x / size), roundi(focus.z / size))
		if center == _centers[v]:
			continue
		_centers[v] = center
		tiles_moved = true
		for dz in range(-TILES / 2, TILES / 2):
			for dx in range(-TILES / 2, TILES / 2):
				var at := center + Vector2i(dx, dz)
				var slot := posmod(at.y, TILES) * TILES + posmod(at.x, TILES)
				if _tiles[v][slot] != at:
					_tiles[v][slot] = at
					_ask(at, v)
	# Tiles that went out of range before their turn came.
	if tiles_moved and not _new_tiles.is_empty():
		_new_tiles = _new_tiles.filter(func(j: Vector3i) -> bool:
			return _tiles[j.z][posmod(j.y, TILES) * TILES + posmod(j.x, TILES)] == Vector2i(j.x, j.y))
	RenderingServer.global_shader_parameter_set("city_light_center", Vector4(focus.x, 1.0, focus.z, 0.0))


func _compute_shade(list: int, key: Vector2i) -> void:
	if key == NOWHERE:
		return
	var flat := Vector2(sun_dir.x, sun_dir.z)
	var push := PackedFloat32Array([flat.normalized().x, flat.normalized().y, sun_dir.y / maxf(flat.length(), 0.01), 1.0 if sunny else 0.0]).to_byte_array()
	push.append_array(PackedInt32Array([key.x, key.y]).to_byte_array())
	push.append_array(PackedFloat32Array([MAP_SIZE, SHADE_PIXEL]).to_byte_array())
	_rd.compute_list_bind_compute_pipeline(list, _shade_pipeline)
	_rd.compute_list_bind_uniform_set(list, _shade_set, 0)
	_rd.compute_list_set_push_constant(list, push, push.size())
	var groups := int(City.CHUNK / SHADE_PIXEL / 10.0)
	_rd.compute_list_dispatch(list, groups, groups, 1)


func _compute_tile(list: int, job: Vector3i) -> void:
	if job.x == NOWHERE.x:
		return
	var v := job.z
	var push := PackedFloat32Array([sun_dir.x, sun_dir.y, sun_dir.z, 1.0 if sunny else 0.0]).to_byte_array()
	push.append_array(PackedInt32Array([job.x, job.y]).to_byte_array())
	push.append_array(PackedFloat32Array([CELL[v], FIRST_STEP[v], GROWTH[v], MAP_SIZE, TOP]).to_byte_array())
	push.append_array(PackedInt32Array([CELLS]).to_byte_array())
	_rd.compute_list_bind_compute_pipeline(list, _light_pipeline)
	_rd.compute_list_bind_uniform_set(list, _light_sets[v], 0)
	_rd.compute_list_set_push_constant(list, push, push.size())
	_rd.compute_list_dispatch(list, TILE / 4, TILE / 4, LAYERS / 4)


# --- Resources --------------------------------------------------------------------------------

static func _format(type: RenderingDevice.TextureType, format: RenderingDevice.DataFormat, width: int, depth: int, usage: int) -> RDTextureFormat:
	var f := RDTextureFormat.new()
	f.texture_type = type
	f.format = format
	f.width = width
	f.height = width
	f.depth = depth
	f.usage_bits = usage
	return f


func _make_resources() -> void:
	var sampled := RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_TO_BIT
	var written := sampled | RenderingDevice.TEXTURE_USAGE_STORAGE_BIT
	_map = _rd.texture_create(_format(RenderingDevice.TEXTURE_TYPE_2D, RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM, int(MAP_SIZE), 1, sampled), RDTextureView.new())
	_staging = _rd.texture_create(_format(RenderingDevice.TEXTURE_TYPE_2D, RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM, PIXELS, 1,
		RenderingDevice.TEXTURE_USAGE_CAN_UPDATE_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT), RDTextureView.new())
	_shade = _rd.texture_create(_format(RenderingDevice.TEXTURE_TYPE_2D, RenderingDevice.DATA_FORMAT_R16_SFLOAT, int(MAP_SIZE / SHADE_PIXEL), 1, written), RDTextureView.new())
	_rd.texture_clear(_map, Color(0, 0, 0, 0), 0, 1, 0, 1)
	_rd.texture_clear(_shade, Color(0, 0, 0, 0), 0, 1, 0, 1)
	for i in 4:
		var t := _rd.texture_create(_format(RenderingDevice.TEXTURE_TYPE_3D, RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT, CELLS, LAYERS, written), RDTextureView.new())
		_rd.texture_clear(t, Color(0, 0, 0, 0), 0, 1, 0, 1)
		_volumes.append(t)
	var s := RDSamplerState.new()
	s.repeat_u = RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT
	s.repeat_v = RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT
	_nearest = _rd.sampler_create(s)

	_light_shader = _rd.shader_create_from_spirv((load("res://shaders/city_light.glsl") as RDShaderFile).get_spirv())
	_shade_shader = _rd.shader_create_from_spirv((load("res://shaders/sun_shade.glsl") as RDShaderFile).get_spirv())
	_light_pipeline = _rd.compute_pipeline_create(_light_shader)
	_shade_pipeline = _rd.compute_pipeline_create(_shade_shader)
	_shade_set = _rd.uniform_set_create([_uniform(0, _map, true), _uniform(1, _shade, false)], _shade_shader, 0)
	for v in 2:
		_light_sets.append(_rd.uniform_set_create([_uniform(0, _map, true), _uniform(1, _shade, true),
			_uniform(2, _volumes[v * 2], false), _uniform(3, _volumes[v * 2 + 1], false)], _light_shader, 0))

	for i in 4:
		var w := Texture3DRD.new()
		w.texture_rd_rid = _volumes[i]
		_publish(NAMES[i], w)
	for pair: Array in [["city_map", _map], ["city_shade", _shade]]:
		var w := Texture2DRD.new()
		w.texture_rd_rid = pair[1]
		_publish(pair[0], w)


func _publish(param: String, texture: Texture) -> void:
	_wrappers.append(texture)
	RenderingServer.global_shader_parameter_set(param, texture)


func _uniform(binding: int, texture: RID, sampled: bool) -> RDUniform:
	var u := RDUniform.new()
	u.binding = binding
	u.uniform_type = RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE if sampled else RenderingDevice.UNIFORM_TYPE_IMAGE
	if sampled:
		u.add_id(_nearest)
	u.add_id(texture)
	return u
