class_name ParisLook
extends RefCounted
## The materials of Paris.

## The layers of its surface textures, as in tools/paris/bake.py and paris_parts.gdshaderinc.
enum { LIMESTONE, PLASTER, ZINC, SLATE, COBBLES, GRANITE, ASPHALT, CONCRETE, GRASS, GRAVEL, BRICK, PAVING }
const SURFACES := ["limestone", "plaster", "zinc", "slate", "cobbles", "granite", "asphalt", "concrete",
	"grass", "gravel", "brick_red", "paving"]
const TILE_SIZES := [4.0, 2.0, 2.6, 2.2, 2.4, 1.6, 4.04, 2.71, 1.6, 2.1, 1.0, 1.8]      ## Real sizes (m).

static var _all: Array[ShaderMaterial] = []


## Everything but the flat facades.
static func material() -> ShaderMaterial:
	return _materials()[0]


## Facades drawn by the shader.
static func wall_material() -> ShaderMaterial:
	return _materials()[1]


## Everything of a landmark, floodlit at night.
static func landmark_material() -> ShaderMaterial:
	return _materials()[3]


## The same two for the city as seen from afar, in large pieces.
static func far_material() -> ShaderMaterial:
	return _materials()[4]


static func far_wall_material() -> ShaderMaterial:
	return _materials()[5]


## Lightweight materials for outer suburbs (around_*.bin) without patchwork chunk masking.
static func around_material() -> ShaderMaterial:
	return _materials()[6]


static func around_wall_material() -> ShaderMaterial:
	return _materials()[7]


## The same two for those at the edge of the map while the holodeck takes their place.
static func gone_material() -> ShaderMaterial:
	return _materials()[8]


static func gone_wall_material() -> ShaderMaterial:
	return _materials()[9]


## Tells the large pieces which chunks they must leave out.
static func hide_loaded(chunks: Texture2D, first: Vector2i) -> void:
	for m: ShaderMaterial in [far_material(), far_wall_material(), Look.far_leaves()]:
		m.set_shader_parameter("patchwork", true)
		m.set_shader_parameter("loaded_chunks", chunks)
		m.set_shader_parameter("first_chunk", Vector2(first))


## Railings.
static func iron_material() -> ShaderMaterial:
	return _materials()[2]


## The zinc of a roof, as in roof_triangles of tools/paris/bake.py.
static func zinc_color(seed_: int) -> Color:
	var v := 0.55 / 3.0 * (0.85 + 0.3 * ((seed_ * 37) % 100) / 100.0)
	return Color(v, v, v)


## Gives another material the photographed surfaces.
static func dress(m: ShaderMaterial) -> void:
	for which: String in ["surface_color", "surface_normal", "tile_size"]:
		m.set_shader_parameter(which, _materials()[0].get_shader_parameter(which))


static func _materials() -> Array[ShaderMaterial]:
	if _all.is_empty():
		var color := Look.surface_array(SURFACES, "color")
		var normal := Look.surface_array(SURFACES, "normal")
		for file: String in ["paris", "paris_wall", "paris_iron"]:
			var m := ShaderMaterial.new()
			m.shader = load("res://shaders/%s.gdshader" % file)
			m.set_shader_parameter("surface_color", color)
			m.set_shader_parameter("surface_normal", normal)
			m.set_shader_parameter("tile_size", PackedFloat32Array(TILE_SIZES))
			_all.append(m)
		_all[0].set_shader_parameter("signs", load("res://assets/surfaces/signs_paris.png"))
		_all[0].set_shader_parameter("names", ParisPlates.texture())
		_all.append(_all[0].duplicate())
		_all[3].set_shader_parameter("names", null)
		_all[3].set_shader_parameter("flood", 1.0)
		for file: String in ["paris_far", "paris_wall_far"]:
			var mf := ShaderMaterial.new()
			mf.shader = load("res://shaders/%s.gdshader" % file)
			mf.set_shader_parameter("surface_color", color)
			_all.append(mf)
		_all.append(_all[4].duplicate())
		_all.append(_all[5].duplicate())
		for k in 2:
			var gone := _all[4 + k].duplicate() as ShaderMaterial
			gone.shader = load("res://shaders/%s_gone.gdshader" % ["paris_far", "paris_wall_far"][k])
			_all.append(gone)
		var cur_night := maxf(Look._night, 0.0)
		if cur_night > 0.0:
			for m in _all:
				m.set_shader_parameter("night", cur_night)
	return _all


static func set_names_texture(tex: Texture2D) -> void:
	if not _all.is_empty():
		_all[0].set_shader_parameter("names", tex)


static func set_night(night: float) -> void:
	for m in _all:
		m.set_shader_parameter("night", night)
	RailStation.set_night(night)
