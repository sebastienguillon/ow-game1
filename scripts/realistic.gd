class_name Realistic
extends RefCounted
## The realistic look, as a sample: `--sample` turns it on around one street corner.
##
## Everything goes through here: other classes only ask whether it is on and take their
## materials and meshes from it. Off, the game never loads any of its files.

const SURFACES := ["brick_red", "brick_brown", "plaster", "concrete", "paving", "gravel", "asphalt"]   ## FacadeBuilder's layers.
const SUN_IN_SKY := 0.5951       ## Where the sun is in the photographed sky (fraction of its width).

static var on := false
static var detailed := {}        ## Blocks whose buildings get real geometry (Vector2i -> true).
static var _city: ShaderMaterial
static var _street: ShaderMaterial
static var _sky: ShaderMaterial
static var _car: ShaderMaterial
static var _glass: ShaderMaterial
static var _color_array: Texture2DArray
static var _normal_array: Texture2DArray
static var _car_meshes := {}
static var _seated: Array[ArrayMesh] = []
static var _prop: ShaderMaterial
static var _street_meshes := {}  ## Trees and street furniture, by name.
static var lamps: Array[Light3D] = []   ## Street lamps, lit at night.


## Turns the look on, with full detail on the blocks around intersection `corner`.
static func enable(corner: Vector2i) -> void:
	on = true
	MeshBuilder.fit_windows = true
	for dz in range(-1, 1):
		for dx in range(-1, 1):
			detailed[corner + Vector2i(dx, dz)] = true


static func disable() -> void:
	on = false
	MeshBuilder.fit_windows = false
	detailed.clear()
	lamps.clear()
	VehicleFactory.forget_far_meshes()
	RenderingServer.gi_set_use_half_resolution(false)


# --- Materials ------------------------------------------------------------------------------

static func _surface_array(suffix: String) -> Texture2DArray:
	var images: Array[Image] = []
	for s: String in SURFACES:
		var img := (load("res://assets/surfaces/%s_%s.webp" % [s, suffix]) as Texture2D).get_image()
		if img == null:
			return null       # no renderer (tests)
		images.append(img)
	var arr := Texture2DArray.new()
	arr.create_from_images(images)
	return arr


static func _give_surfaces(m: ShaderMaterial) -> void:
	if _color_array == null:
		_color_array = _surface_array("color")
		_normal_array = _surface_array("normal")
	m.set_shader_parameter("surface_color", _color_array)
	m.set_shader_parameter("surface_normal", _normal_array)


static func city_material() -> ShaderMaterial:
	if _city == null:
		_city = ShaderMaterial.new()
		_city.shader = load("res://shaders/city_real.gdshader")
		_give_surfaces(_city)
		_city.set_shader_parameter("tile_size", PackedFloat32Array(FacadeBuilder.TILE_SIZES))
	return _city


static func street_material() -> ShaderMaterial:
	if _street == null:
		_street = ShaderMaterial.new()
		_street.shader = load("res://shaders/street_real.gdshader")
		_give_surfaces(_street)
	return _street


static func sky_material() -> ShaderMaterial:
	if _sky == null:
		_sky = ShaderMaterial.new()
		_sky.shader = load("res://shaders/sky_real.gdshader")
		_sky.set_shader_parameter("pano", load("res://assets/surfaces/sky.exr"))
	return _sky


static func car_material() -> ShaderMaterial:
	if _car == null:
		_car = ShaderMaterial.new()
		_car.shader = load("res://shaders/car_real.gdshader")
	return _car


static func glass_material() -> ShaderMaterial:
	if _glass == null:
		_glass = ShaderMaterial.new()
		_glass.shader = load("res://shaders/car_glass.gdshader")
	return _glass


static func set_night(night: float) -> void:
	city_material().set_shader_parameter("night", night)
	car_material().set_shader_parameter("night", night)
	if _prop != null:
		_prop.set_shader_parameter("night", night)
	for l in lamps:
		l.visible = night > 0.05
		l.light_energy = 14.0 * night


# --- Trees and street furniture ---------------------------------------------------------------

## "near" (every leaf), "far" or "tiny".
static func tree_mesh(which: String) -> Mesh:
	_load_street()
	return _street_meshes[which]


## See PROPS in tools/blender/props.py.
static func prop_mesh(which: String) -> Mesh:
	_load_street()
	return _street_meshes[which]


static func _load_street() -> void:
	if not _street_meshes.is_empty():
		return
	_prop = ShaderMaterial.new()
	_prop.shader = load("res://shaders/prop_real.gdshader")
	var bark := ShaderMaterial.new()
	bark.shader = load("res://shaders/bark_real.gdshader")
	var leaves := ShaderMaterial.new()
	leaves.shader = load("res://shaders/leaves_real.gdshader")
	leaves.set_shader_parameter("twigs", load("res://assets/street/twigs.webp"))
	for file in ["tree", "props"]:
		var scene := (load("res://assets/street/%s.glb" % file) as PackedScene).instantiate()
		for mi: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
			var m := mi.mesh as ArrayMesh
			for i in m.get_surface_count():
				var part := String(m.surface_get_material(i).resource_name)
				m.surface_set_material(i, leaves if part == "leaves" else (bark if part == "bark" else _prop))
			_street_meshes[String(mi.name)] = m
		scene.free()


# --- Cars -----------------------------------------------------------------------------------

## A mesh of the sedan: "body", "glass", "wheel" or "far".
static func car_mesh(part: String) -> Mesh:
	if _car_meshes.is_empty():
		var scene := (load("res://assets/vehicles/sedan.glb") as PackedScene).instantiate()
		for mi: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
			var m := mi.mesh as ArrayMesh
			m.surface_set_material(0, glass_material() if mi.name == "glass" else car_material())
			_car_meshes[String(mi.name)] = m
		scene.free()
	return _car_meshes[part]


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
		_seated.append(RealCrowd.seated(who, parent))


# --- Light ----------------------------------------------------------------------------------

static func light(env: Environment, sun: DirectionalLight3D) -> void:
	var sky := Sky.new()
	sky.sky_material = sky_material()
	sky.radiance_size = Sky.RADIANCE_SIZE_256
	sky.process_mode = Sky.PROCESS_MODE_INCREMENTAL
	env.sky = sky
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_exposure = 1.45
	env.tonemap_agx_contrast = 1.3
	env.ambient_light_sky_contribution = 0.75
	env.ssao_radius = 1.2
	env.ssao_intensity = 2.0
	env.sdfgi_enabled = true
	RenderingServer.gi_set_use_half_resolution(true)
	env.sdfgi_use_occlusion = true
	env.sdfgi_cascades = 4
	env.sdfgi_min_cell_size = 0.3
	env.sdfgi_bounce_feedback = 0.45
	env.sdfgi_energy = 1.15
	env.sdfgi_read_sky_light = true
	env.glow_intensity = 0.35
	env.glow_bloom = 0.0
	env.glow_hdr_threshold = 1.6
	env.fog_mode = Environment.FOG_MODE_EXPONENTIAL
	env.fog_density = 0.00045
	env.fog_aerial_perspective = 0.4
	env.fog_sky_affect = 0.0
	env.fog_sun_scatter = 0.12
	sun.shadow_bias = 0.1
	sun.shadow_normal_bias = 1.6
	sun.directional_shadow_max_distance = 200.0
	sun.directional_shadow_split_1 = 0.045      # sharp shadows on faces close by
	sun.directional_shadow_split_2 = 0.13
	sun.directional_shadow_split_3 = 0.36
	sun.light_angular_distance = 0.4
	sun.shadow_blur = 0.8
