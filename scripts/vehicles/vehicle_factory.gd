class_name VehicleFactory
extends RefCounted
## Builds Vehicle nodes from presets (tuning, size, collision) and the models of Look.
##
## All cars of a kind share their meshes; the paint color is per instance. Traffic on rails
## uses far_mesh(), a light version of the same car in one piece.

const KINDS := ["rolltop", "coupe", "landau", "taxi"]
const SHARES := {"rolltop": 0.42, "coupe": 0.33, "landau": 0.15, "taxi": 0.10}      ## How common each kind is.
const STATIC_SAG := 0.09        ## Suspension compression at rest (m), unless the preset has its own "sag".

## "idle" to "gears": see Drivetrain. "loops": the engine speeds of its sounds, as in tools/audio/engines.py.
const PRESETS := {
	# A small, simple French four-door of the 1970s: slow, narrow and very softly sprung, so it leans in corners.
	"rolltop": {
		"model": "rolltop", "seat": Vector3(-0.315, 0.56, 0.12), "lamps": 0.425,
		"length": 3.84, "width": 1.48, "body_h": 0.75, "clearance": 0.21,
		"cabin_front": -0.3, "cabin_rear": 1.45, "cabin_h": 0.6, "wheelbase": 2.4, "track": 1.26, "wheel_r": 0.295,
		"rest": 0.36, "sag": 0.14, "level": 0.15, "com_h": 0.36, "mass": 610.0, "engine": 3700.0, "top": 40.0,
		"grip_f": 1.2, "grip_r": 1.2, "steer": 36.0, "drive": "fwd",
		"idle": 850.0, "redline": 5900.0, "gears": [8.5, 17.0, 26.0, 42.0], "loops": [850, 1800, 3300, 5400],
	},
	# A French sports coupe of the early 1970s: light, low and front-wheel driven.
	"coupe": {
		"model": "coupe", "seat": Vector3(-0.345, 0.42, 0.21), "lamps": 0.51,
		"length": 4.26, "width": 1.64, "body_h": 0.63, "clearance": 0.2,
		"cabin_front": -0.55, "cabin_rear": 1.5, "cabin_h": 0.47, "wheelbase": 2.44, "track": 1.38, "wheel_r": 0.293,
		"rest": 0.3, "com_h": 0.33, "mass": 1055.0, "engine": 7600.0, "top": 50.0,
		"grip_f": 1.4, "grip_r": 1.35, "steer": 36.0, "drive": "fwd",
		"idle": 850.0, "redline": 6500.0, "gears": [13.5, 22.5, 32.0, 43.0, 55.0], "loops": [850, 1900, 3500, 5700],
	},
	# An American luxury four-door of the early 1980s: long, heavy and soft. In yellow it is the taxi.
	"landau": {
		"model": "landau", "seat": Vector3(-0.38, 0.53, 0.17), "lamps": 0.6,
		"length": 5.56, "width": 1.96, "body_h": 0.75, "clearance": 0.21,
		"cabin_front": -0.6, "cabin_rear": 1.6, "cabin_h": 0.46, "wheelbase": 2.98, "track": 1.57, "wheel_r": 0.34,
		"rest": 0.3, "com_h": 0.42, "mass": 1830.0, "engine": 10800.0, "top": 47.0,
		"grip_f": 1.3, "grip_r": 1.27, "steer": 38.0, "drive": "rwd",
		"idle": 650.0, "redline": 4600.0, "gears": [17.0, 29.0, 45.0, 66.0], "loops": [650, 1300, 2300, 3900],
	},
}

const ROLLTOP_COLORS := [
	Color(0.80, 0.76, 0.62), Color(0.80, 0.76, 0.62), Color(0.64, 0.67, 0.65), Color(0.58, 0.69, 0.60),
	Color(0.45, 0.59, 0.69), Color(0.70, 0.07, 0.05), Color(0.87, 0.72, 0.15), Color(0.80, 0.35, 0.07),
	Color(0.14, 0.33, 0.45), Color(0.40, 0.08, 0.10), Color(0.68, 0.59, 0.45),
]
const COUPE_COLORS := [
	Color(0.85, 0.64, 0.01), Color(0.82, 0.29, 0.03), Color(0.60, 0.05, 0.04), Color(0.82, 0.80, 0.72),
	Color(0.30, 0.42, 0.54), Color(0.09, 0.19, 0.40), Color(0.20, 0.32, 0.12), Color(0.36, 0.19, 0.09),
	Color(0.62, 0.50, 0.32), Color(0.46, 0.56, 0.08),
]
## The first one, a dark red, is the most common.
const LANDAU_COLORS := [
	Color(0.27, 0.015, 0.075), Color(0.27, 0.015, 0.075), Color(0.04, 0.04, 0.045), Color(0.80, 0.79, 0.74),
	Color(0.06, 0.09, 0.20), Color(0.42, 0.52, 0.60), Color(0.50, 0.51, 0.52), Color(0.56, 0.48, 0.37),
	Color(0.24, 0.13, 0.09), Color(0.10, 0.17, 0.13),
]
const TAXI_COLOR := Color(0.90, 0.65, 0.02)

static var _far_meshes := {}
static var _distant_meshes := {}
static var _ground_meshes := {}
static var _physics_material: PhysicsMaterial


static func random_kind(rg: RandomNumberGenerator) -> String:
	var r := rg.randf()
	for kind: String in KINDS:
		r -= SHARES[kind]
		if r < 0.0:
			return kind
	return KINDS[0]


static func random_color(kind: String, rg: RandomNumberGenerator) -> Color:
	if kind == "taxi":
		return TAXI_COLOR
	var colors: Array = {"rolltop": ROLLTOP_COLORS, "coupe": COUPE_COLORS, "landau": LANDAU_COLORS}[kind]
	return colors[rg.randi_range(0, colors.size() - 1)]


## The preset of a kind ("taxi" is a landau).
static func preset_of(kind: String) -> Dictionary:
	return PRESETS["landau" if kind == "taxi" else kind]


## Height of the vehicle's origin above the road, at rest.
static func ride_height(kind: String) -> float:
	var p := preset_of(kind)
	return float(p["rest"]) + float(p["wheel_r"]) - _sag(p)


static func _sag(p: Dictionary) -> float:
	return p.get("sag", STATIC_SAG)


## Creates a vehicle of `kind` (see KINDS).
static func create(kind: String, paint: Color) -> Vehicle:
	var p := preset_of(kind)
	var v := Vehicle.new()
	v.name = kind.capitalize()
	v.preset = kind
	v.collision_layer = Layers.VEHICLES
	v.collision_mask = Layers.WORLD | Layers.VEHICLES
	v.mass = p["mass"]
	v.continuous_cd = true
	v.angular_damp = 0.6
	if _physics_material == null:
		_physics_material = PhysicsMaterial.new()
		_physics_material.friction = 0.35
		_physics_material.bounce = 0.1
	v.physics_material_override = _physics_material

	var r: float = p["wheel_r"]
	var rest: float = p["rest"]
	var height := ride_height(kind)
	v.ride_height = height
	v.engine_force = p["engine"]
	v.max_speed = p["top"]
	v.brake_force = v.mass * 12.0
	v.max_steer = deg_to_rad(p["steer"])
	v.grip_front = p["grip_f"]
	v.grip_rear = p["grip_r"]
	v.rest_length = rest
	v.wheel_radius = r
	v.wheelbase = p["wheelbase"]
	v.stiffness = v.mass * 9.81 / 4.0 / _sag(p)
	v.damping = 2.0 * sqrt(v.stiffness * v.mass / 4.0) * 0.45
	v.anti_roll_lift = p.get("level", v.anti_roll_lift)
	v.front_drive = p["drive"] != "rwd"
	v.rear_drive = p["drive"] != "fwd"
	v.center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
	v.center_of_mass = Vector3(0.0, float(p["com_h"]) - height, 0.0)

	var length: float = p["length"]
	var width: float = p["width"]
	var bottom: float = float(p["clearance"]) - height
	var top: float = bottom + float(p["body_h"])
	var cabin_h: float = p["cabin_h"]
	var cf: float = p["cabin_front"]
	var cr: float = p["cabin_rear"]
	v.half_extents = Vector3(width * 0.5, (top + cabin_h - bottom) * 0.5, length * 0.5)

	_add_box_shape(v, Vector3(0.0, (bottom + 0.05 + top) * 0.5, 0.0), Vector3(width, top - bottom - 0.05, length))
	_add_box_shape(v, Vector3(0.0, top + cabin_h * 0.5, (cf + cr) * 0.5), Vector3(width - 0.3, cabin_h, cr - cf))

	v.wheel_mounts = _wheel_mounts(p)
	_add_model(v, p)
	v.set_paint(paint)
	v.finalize()
	return v


static func _wheel_mounts(p: Dictionary) -> PackedVector3Array:
	var x := float(p["track"]) * 0.5
	var z := float(p["wheelbase"]) * 0.5
	return PackedVector3Array([Vector3(-x, 0.0, -z), Vector3(x, 0.0, -z), Vector3(-x, 0.0, z), Vector3(x, 0.0, z)])


static func _add_box_shape(v: Vehicle, center: Vector3, size: Vector3) -> void:
	var cs := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	cs.shape = box
	cs.position = center
	v.add_child(cs)


## The meshes. The model stands on the road; vehicles have their origin at ride height.
## Beyond 36 m, a single light "far" mesh replaces the high-detail body, glass, and 4 separate wheels.
static func _add_model(v: Vehicle, p: Dictionary) -> void:
	var model: String = p["model"]
	const DETAIL_RANGE := 36.0
	v.body_mesh = _part(v, "Body", Look.car_mesh(model, "body"))
	v.body_mesh.position.y = -v.ride_height
	v.body_mesh.visibility_range_end = DETAIL_RANGE
	var glass := _part(v.body_mesh, "Glass", Look.car_mesh(model, "glass"))
	glass.visibility_range_end = DETAIL_RANGE
	v.far_mesh = _part(v, "Far", Look.car_mesh(model, "far"))
	v.far_mesh.position.y = -v.ride_height
	v.far_mesh.visibility_range_begin = DETAIL_RANGE
	# The lightest version casts the shadow.
	var shad := Look.car_mesh(model, "tiny" if Look.has_car_mesh(model, "tiny") else "far")
	_part(v.body_mesh, "Shadow", shad).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	_part(v, "Ground", _ground_mesh(v.preset))
	for i in Vehicle.WHEELS:
		var axle := Node3D.new()
		axle.name = "Wheel%d" % i
		axle.position = v.wheel_mounts[i] - Vector3(0.0, v.rest_length - _sag(p), 0.0)
		v.add_child(axle)
		v.wheel_nodes.append(axle)
		var rim := _part(axle, "Rim", Look.car_mesh(model, "wheel"))
		rim.rotation.y = 0.0 if i % 2 == 1 else PI      # the model's outer side is +X
		rim.visibility_range_end = DETAIL_RANGE
	v.occupant = _part(v.body_mesh, "Occupant", Look.seated_mesh(randi() % Person.PEOPLE.size()))
	v.occupant.position = p["seat"]
	v.occupant.visible = false
	v.occupant.visibility_range_end = DETAIL_RANGE


static func _part(parent: Node3D, title: String, mesh: Mesh) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = title
	mi.mesh = mesh
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mi)
	return mi


## Body and wheels in one mesh, for traffic drawn as MultiMesh instances.
static func far_mesh(kind: String) -> ArrayMesh:
	if not _far_meshes.has(kind):
		_far_meshes[kind] = Look.lifted(Look.car_mesh(preset_of(kind)["model"], "far"), -ride_height(kind))
		_darken_ground(_far_meshes[kind], kind)
	return _far_meshes[kind]


## Ultra-light mesh for distant traffic (>105 m): uses "tiny" if available and skips the transparent under-car quad.
static func distant_mesh(kind: String) -> ArrayMesh:
	if not _distant_meshes.has(kind):
		var model: String = preset_of(kind)["model"]
		var part := "tiny" if Look.has_car_mesh(model, "tiny") else "far"
		_distant_meshes[kind] = Look.lifted(Look.car_mesh(model, part), -ride_height(kind))
	return _distant_meshes[kind]


## The dark patch on the road under a car.
static func _ground_mesh(kind: String) -> ArrayMesh:
	if not _ground_meshes.has(kind):
		_ground_meshes[kind] = ArrayMesh.new()
		_darken_ground(_ground_meshes[kind], kind)
	return _ground_meshes[kind]


static func _darken_ground(mesh: ArrayMesh, kind: String) -> void:
	var p := preset_of(kind)
	Look.add_under_car(mesh, Vector2(p["width"], p["length"]) * 0.5, Vector2(p["track"], p["wheelbase"]) * 0.5, -ride_height(kind))
