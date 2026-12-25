class_name Look
extends RefCounted
## The look of the game: materials, models and light. Other classes take theirs from here.

const SURFACES := ["brick_red", "brick_brown", "plaster", "concrete", "paving", "gravel", "asphalt",
	"siding", "shingles", "corrugated", "grass"]      ## The layers of WallBuilder.
const SUN_IN_SKY := 0.5951       ## Where the sun is in the photographed sky (fraction of its width).

const FAR_TWIG := 1.6           ## How much larger the twigs of the trees in the distance are.
const SHADOW_REACH := 100.0      ## How far the sun's shadows are drawn (m). city_light.gdshaderinc takes over there.
const SKY_LIGHT := Vector3(0.76, 0.81, 0.95)      ## Average of the photographed sky, a little less blue.

static var _city: ShaderMaterial
static var _street: ShaderMaterial
static var _sky: ShaderMaterial
static var _cars := {}            ## Model name -> material.
static var _glass: ShaderMaterial
static var _under_car: ShaderMaterial
static var _color_array: Texture2DArray
static var _normal_array: Texture2DArray
static var _night := 0.0
static var _car_meshes := {}     ## Model name -> part name -> mesh.
static var _seated: Array[ArrayMesh] = []
static var _prop: ShaderMaterial
static var _person: ShaderMaterial
static var _street_meshes := {}  ## Trees and street furniture, by name.
static var _leaves: Array[ShaderMaterial] = []   ## Of nearby trees, of distant ones, and of those in large pieces.


# --- Materials ------------------------------------------------------------------------------

## The textures `names` in assets/surfaces as one array. suffix: "color" or "normal".
static func surface_array(names: Array, suffix: String) -> Texture2DArray:
	var images: Array[Image] = []
	for s: String in names:
		# Ignore the resource cache so the individual 2D textures are freed once copied into the array.
		var tex := ResourceLoader.load("res://assets/surfaces/%s_%s.webp" % [s, suffix], "", ResourceLoader.CACHE_MODE_IGNORE) as Texture2D
		var img := tex.get_image() if tex != null else null
		if img == null:
			return null       # no renderer (tests)
		images.append(img)
	var arr := Texture2DArray.new()
	arr.create_from_images(images)
	return arr


static func _give_surfaces(m: ShaderMaterial) -> void:
	if _color_array == null:
		_color_array = surface_array(SURFACES, "color")
		_normal_array = surface_array(SURFACES, "normal")
	m.set_shader_parameter("surface_color", _color_array)
	m.set_shader_parameter("surface_normal", _normal_array)


static func city_material() -> ShaderMaterial:
	if _city == null:
		_city = ShaderMaterial.new()
		_city.shader = load("res://shaders/city.gdshader")
		_give_surfaces(_city)
		_city.set_shader_parameter("tile_size", PackedFloat32Array(WallBuilder.TILE_SIZES))
		_city.set_shader_parameter("signs", load("res://assets/surfaces/signs.png"))
	return _city


static func street_material() -> ShaderMaterial:
	if _street == null:
		_street = ShaderMaterial.new()
		_street.shader = load("res://shaders/street.gdshader")
		_give_surfaces(_street)
	return _street


static func sea_material() -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/river.gdshader" if City.paris != null else "res://shaders/water.gdshader")
	return m


static func sky_material() -> ShaderMaterial:
	if _sky == null:
		_sky = ShaderMaterial.new()
		_sky.shader = load("res://shaders/sky.gdshader")
		_sky.set_shader_parameter("pano", load("res://assets/surfaces/sky.exr"))
	return _sky


static func car_material(model: String) -> ShaderMaterial:
	if not _cars.has(model):
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/car.gdshader")
		var p := VehicleFactory.preset_of(model)
		m.set_shader_parameter("half_size", Vector2(p["width"], p["length"]) * 0.5)
		m.set_shader_parameter("night", _night)
		_cars[model] = m
	return _cars[model]


static func glass_material() -> ShaderMaterial:
	if _glass == null:
		_glass = ShaderMaterial.new()
		_glass.shader = load("res://shaders/car_glass.gdshader")
	return _glass


static func seated_material() -> ShaderMaterial:
	if _person == null:
		_person = ShaderMaterial.new()
		_person.shader = load("res://shaders/person_seated.gdshader")
	return _person


## Average colour of a building's walls (linear), windows aside. See city.gdshader. Thread-safe.
static func wall_color(bd: Dictionary) -> Color:
	var c: Color = bd["color"]
	var lin := Color(pow(c.r, 2.2), pow(c.g, 2.2), pow(c.b, 2.2))
	var code: float = bd["seed"] * 255.0
	match float(bd["style"]):
		City.S_APARTMENT:
			if code < 200.0:
				return (Color(0.30, 0.13, 0.08) if code < 115.0 else Color(0.20, 0.13, 0.09)) * Color.WHITE.lerp(lin * 2.2, 0.35)
			var grey := (lin.r + lin.g + lin.b) / 3.0
			return (Color(grey, grey, grey).lerp(lin, 0.5) * 1.25).clamp()
		City.S_OFFICE:
			return ((lin * 1.9 + Color(0.25, 0.25, 0.25)) * 0.45).clamp()
		City.S_HOUSE:
			var layer := HouseBuilder.house_layer(bd["seed"])
			return (HouseBuilder.house_tint(layer, c) * (Color(0.30, 0.13, 0.08) if layer == WallBuilder.BRICK_RED else Color(0.5, 0.5, 0.5))).clamp()
	return (lin * 0.9).clamp()


static func set_night(night: float) -> void:
	_night = night
	if City.paris != null:
		ParisLook.set_night(night)
	else:
		city_material().set_shader_parameter("night", night)
	for m: ShaderMaterial in _cars.values():
		m.set_shader_parameter("night", night)
	if _prop != null:
		_prop.set_shader_parameter("night", night)


# --- Trees and street furniture ---------------------------------------------------------------

## A tree ("near" with every leaf, "far", "tiny", "speck", or "shade" for its shadow; "round_near", "plane_near"... for the kinds of
## tools/blender/tree.py), a "bush", or a piece of street furniture (see PROPS in tools/blender/props.py).
static func thing_mesh(which: String) -> Mesh:
	_load_street()
	return _street_meshes[which]


## Only the leaves of a tree, for those far away that are drawn many chunks at a time (see ParisAround): one in three of its
## twigs, larger and flat. Not on a worker thread.
static func far_crown(which: String, patchwork := true) -> ArrayMesh:
	var tree := thing_mesh(which) as ArrayMesh
	var m := ArrayMesh.new()
	for s in tree.get_surface_count():
		if tree.surface_get_material(s) != _leaves[1]:
			continue
		var a := tree.surface_get_arrays(s)
		var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var all := {}
		for k in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_TEX_UV2]:
			all[k] = a[k].slice(0, 0)
		var index := PackedInt32Array()
		for i in range(0, v.size() - 5, 18):                      # A twig has six points: 1 and 2 are on its bend.
			var middle := (v[i] + v[i + 3] + v[i + 4] + v[i + 5]) * 0.25
			var at: int = all[Mesh.ARRAY_VERTEX].size()
			for j: int in [i, i + 3, i + 4, i + 5]:
				for k: int in all:
					all[k].append(a[k][j] if k != Mesh.ARRAY_VERTEX else middle + (v[j] - middle) * FAR_TWIG)
			index.append_array([at, at + 1, at + 2, at, at + 2, at + 3])
		var out := []
		out.resize(Mesh.ARRAY_MAX)
		for k: int in all:
			out[k] = all[k]
		out[Mesh.ARRAY_INDEX] = index
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, out)
		m.surface_set_material(m.get_surface_count() - 1, far_leaves() if patchwork else _leaves[1])
	return m


static func far_leaves() -> ShaderMaterial:
	_load_street()
	return _leaves[2]


static func _load_street() -> void:
	if not _street_meshes.is_empty():
		return
	_prop = ShaderMaterial.new()
	_prop.shader = load("res://shaders/prop.gdshader")
	var bark := ShaderMaterial.new()
	bark.shader = load("res://shaders/bark.gdshader")
	var shade := StandardMaterial3D.new()      # only seen by the sun
	shade.cull_mode = BaseMaterial3D.CULL_DISABLED
	_leaves.clear()
	for file in ["leaves", "leaves_far"]:
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/%s.gdshader" % file)
		m.set_shader_parameter("twigs", load("res://assets/street/twigs.webp"))
		_leaves.append(m)
	_leaves.append(_leaves[1].duplicate())
	for file in ["tree", "props"]:
		var scene := (load("res://assets/street/%s.glb" % file) as PackedScene).instantiate()
		for mi: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
			var m := mi.mesh as ArrayMesh
			for i in m.get_surface_count():
				var part := String(m.surface_get_material(i).resource_name)
				if mi.name.ends_with("shade"):
					m.surface_set_material(i, shade)
					continue
				m.surface_set_material(i, _leaves[int(mi.name.ends_with("far") or mi.name.ends_with("tiny") or mi.name.ends_with("speck"))] if part == "leaves" else (bark if part == "bark" else _prop))
			_street_meshes[String(mi.name)] = m
		scene.free()


# --- Cars -----------------------------------------------------------------------------------

## A mesh of a car model ("rolltop", "coupe" or "landau"): its "body", "glass", "wheel", "far", or optional "tiny".
static func car_mesh(model: String, part: String) -> Mesh:
	_load_car(model)
	return _car_meshes[model][part]


static func has_car_mesh(model: String, part: String) -> bool:
	_load_car(model)
	return (_car_meshes[model] as Dictionary).has(part)


static func _load_car(model: String) -> void:
	if not _car_meshes.has(model):
		var parts := {}
		var scene := (load("res://assets/vehicles/%s.glb" % model) as PackedScene).instantiate()
		for mi: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
			var m := mi.mesh as ArrayMesh
			m.surface_set_material(0, glass_material() if mi.name == "glass" else car_material(model))
			parts[String(mi.name)] = m
		scene.free()
		_car_meshes[model] = parts


## Adds the dark patch on the road under a car to `mesh`. `half` is half the car's width and length,
## `wheels` half its track and wheelbase, `road` the height of the road in the mesh.
static func add_under_car(mesh: ArrayMesh, half: Vector2, wheels: Vector2, road: float) -> void:
	if _under_car == null:
		_under_car = ShaderMaterial.new()
		_under_car.shader = load("res://shaders/car_ground.gdshader")
		_under_car.render_priority = -1      # before the windows
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	var vertices := PackedVector3Array()
	var uv := PackedVector2Array()
	for corner: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
		var at := corner * (half + Vector2(0.5, 0.5))
		vertices.append(Vector3(at.x, road, at.y))
		uv.append(at)
	var sizes := PackedVector2Array()
	sizes.resize(4)
	sizes.fill(half)
	var axles := PackedColorArray()
	axles.resize(4)
	axles.fill(Color(wheels.x / 4.0, wheels.y / 4.0, 0.0))
	arrays[Mesh.ARRAY_VERTEX] = vertices
	arrays[Mesh.ARRAY_TEX_UV] = uv
	arrays[Mesh.ARRAY_TEX_UV2] = sizes
	arrays[Mesh.ARRAY_COLOR] = axles
	arrays[Mesh.ARRAY_INDEX] = PackedInt32Array([0, 1, 2, 0, 2, 3])
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	mesh.surface_set_material(mesh.get_surface_count() - 1, _under_car)


## A copy of `mesh` moved up by `dy`.
static func lifted(mesh: Mesh, dy: float) -> ArrayMesh:
	var arrays := mesh.surface_get_arrays(0)
	arrays[Mesh.ARRAY_VERTEX] = Transform3D(Basis.IDENTITY, Vector3(0.0, dy, 0.0)) * (arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array)
	var out := ArrayMesh.new()
	out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	out.surface_set_material(0, mesh.surface_get_material(0))
	return out


## Person number `i` of Person.PEOPLE at the wheel. prepare() makes these.
static func seated_mesh(i: int) -> Mesh:
	return _seated[i] if i < _seated.size() else null


## Makes what needs a scene tree. Call it once, before the traffic starts.
static func prepare(parent: Node) -> void:
	_seated.clear()
	for who: String in Person.PEOPLE:
		_seated.append(CrowdView.seated(who, parent))


# --- Light ----------------------------------------------------------------------------------

## Tells the shaders how bright the sky and the sun are (see city_light.gdshaderinc).
static func set_daylight(sky: Vector3, turn: float, sun: DirectionalLight3D, night: float) -> void:
	var c := SKY_LIGHT * sky + Vector3(0.012, 0.013, 0.02) * night
	var s := sun.light_color.srgb_to_linear() * sun.light_energy if sun.visible else Color.BLACK
	var dir := sun.basis.z
	RenderingServer.global_shader_parameter_set("city_sky_color", Vector4(c.x, c.y, c.z, night))
	RenderingServer.global_shader_parameter_set("city_sun_color", Vector4(s.r, s.g, s.b, 0.5 * (1.0 - night)))
	RenderingServer.global_shader_parameter_set("city_sky_tint", Vector4(sky.x, sky.y, sky.z, turn))
	RenderingServer.global_shader_parameter_set("city_sun_dir", Vector4(dir.x, dir.y, dir.z, 0.0))


## Sets up the sky, the sun's shadows, the fog and the lens.
static func light(env: Environment, sun: DirectionalLight3D) -> void:
	var sky := Sky.new()
	sky.sky_material = sky_material()
	sky.radiance_size = Sky.RADIANCE_SIZE_32        # our shaders look at the sky themselves
	sky.process_mode = Sky.PROCESS_MODE_INCREMENTAL
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_exposure = 1.45
	env.tonemap_agx_contrast = 1.3
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR      # see city_light.gdshaderinc
	env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	RenderingServer.global_shader_parameter_set("city_sky_picture", load("res://assets/surfaces/sky.exr"))
	env.ssao_enabled = true
	env.ssao_radius = 1.2
	env.ssao_intensity = 2.0
	RenderingServer.environment_set_ssao_quality(RenderingServer.ENV_SSAO_QUALITY_LOW, true, 0.5, 1, 40.0, 120.0)
	env.glow_enabled = true
	env.glow_intensity = 0.35
	env.glow_bloom = 0.0
	env.glow_hdr_threshold = 1.6
	env.set_glow_level(0, 0.0)
	env.set_glow_level(1, 0.0)
	env.set_glow_level(2, 1.0)
	env.set_glow_level(3, 0.35)
	env.set_glow_level(4, 0.0)
	env.set_glow_level(5, 0.0)
	env.set_glow_level(6, 0.0)
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_EXPONENTIAL
	env.fog_density = 0.00045
	env.fog_aerial_perspective = 0.4
	env.fog_sky_affect = 0.0
	env.fog_sun_scatter = 0.12
	sun.shadow_enabled = true
	sun.shadow_bias = 0.1
	sun.shadow_normal_bias = 1.6
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_max_distance = SHADOW_REACH
	sun.directional_shadow_fade_start = 0.8
	sun.directional_shadow_blend_splits = false
	sun.directional_shadow_split_1 = 0.20      # sharp shadows on faces and cars up to 20 m; 2 splits halve shadow passes
	sun.shadow_blur = 1.0
	RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_LOW)
