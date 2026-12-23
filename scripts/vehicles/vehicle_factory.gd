class_name VehicleFactory
extends RefCounted
## Builds Vehicle nodes from presets: tuning, collision, and a low-poly body mesh.
##
## All cars of a kind share one mesh; the paint color is per instance. Distant
## traffic uses far_mesh(), the same car with its wheels merged in.

const KINDS := ["compact", "sedan", "taxi", "sports", "van"]
const STATIC_SAG := 0.09        ## Suspension compression at rest (m).

const PRESETS := {
	"compact": {
		"length": 3.85, "width": 1.72, "body_h": 0.62, "clearance": 0.2,
		"cabin_front": -0.5, "cabin_rear": 1.35, "cabin_h": 0.62, "windshield": 0.55, "rear_slope": 0.22,
		"glass_cabin": true, "wheelbase": 2.4, "track": 1.48, "wheel_r": 0.3, "wheel_w": 0.21,
		"rest": 0.3, "com_h": 0.36, "mass": 1050.0, "engine": 7600.0, "top": 46.0,
		"grip_f": 1.4, "grip_r": 1.35, "steer": 38.0, "drive": "fwd",
	},
	"sedan": {
		"length": 4.6, "width": 1.84, "body_h": 0.62, "clearance": 0.19,
		"cabin_front": -0.62, "cabin_rear": 1.3, "cabin_h": 0.6, "windshield": 0.6, "rear_slope": 0.45,
		"glass_cabin": true, "wheelbase": 2.75, "track": 1.58, "wheel_r": 0.33, "wheel_w": 0.23,
		"rest": 0.3, "com_h": 0.36, "mass": 1350.0, "engine": 10200.0, "top": 52.0,
		"grip_f": 1.4, "grip_r": 1.35, "steer": 36.0, "drive": "rwd",
	},
	"sports": {
		"length": 4.45, "width": 1.96, "body_h": 0.57, "clearance": 0.17,
		"cabin_front": -0.35, "cabin_rear": 1.2, "cabin_h": 0.46, "windshield": 0.65, "rear_slope": 0.5,
		"glass_cabin": true, "wheelbase": 2.65, "track": 1.68, "wheel_r": 0.34, "wheel_w": 0.28,
		"rest": 0.24, "com_h": 0.3, "mass": 1300.0, "engine": 14500.0, "top": 68.0,
		"grip_f": 1.6, "grip_r": 1.55, "steer": 34.0, "drive": "rwd",
	},
	"van": {
		"length": 5.0, "width": 2.0, "body_h": 0.95, "clearance": 0.22,
		"cabin_front": -1.75, "cabin_rear": 2.35, "cabin_h": 1.05, "windshield": 0.35, "rear_slope": 0.05,
		"glass_cabin": false, "wheelbase": 3.1, "track": 1.72, "wheel_r": 0.36, "wheel_w": 0.24,
		"rest": 0.34, "com_h": 0.48, "mass": 2050.0, "engine": 13000.0, "top": 42.0,
		"grip_f": 1.25, "grip_r": 1.2, "steer": 36.0, "drive": "rwd",
	},
}

## Traffic mix: [preset, weight]. "taxi" is a sedan in taxi livery.
const TRAFFIC_MIX := [["compact", 30], ["sedan", 34], ["taxi", 10], ["van", 14], ["sports", 8]]

const CAR_COLORS := [
	Color(0.92, 0.92, 0.9), Color(0.08, 0.08, 0.09), Color(0.62, 0.64, 0.66), Color(0.35, 0.37, 0.4),
	Color(0.12, 0.2, 0.42), Color(0.55, 0.06, 0.06), Color(0.7, 0.62, 0.48), Color(0.13, 0.3, 0.2),
	Color(0.25, 0.45, 0.7), Color(0.85, 0.45, 0.1),
]
const SPORTS_COLORS := [
	Color(0.8, 0.05, 0.04), Color(0.95, 0.75, 0.05), Color(0.95, 0.4, 0.02), Color(0.1, 0.3, 0.85),
	Color(0.06, 0.06, 0.07), Color(0.92, 0.92, 0.9), Color(0.45, 0.8, 0.1),
]
const TAXI_COLOR := Color(0.98, 0.78, 0.08)
const TRIM := Color(0.08, 0.08, 0.09)
const TIRE := Color(0.06, 0.06, 0.065)
const RIM := Color(0.7, 0.72, 0.75)

const ID_PAINT := Vector2(0.0, 0.0)
const ID_GLASS := Vector2(1.0, 0.0)
const ID_TRIM := Vector2(2.0, 0.0)
const ID_HEAD := Vector2(3.0, 0.0)
const ID_TAIL := Vector2(4.0, 0.0)
const ID_RIM := Vector2(5.0, 0.0)

static var _material: ShaderMaterial
static var _wheel_meshes := {}
static var _body_meshes := {}
static var _far_meshes := {}
static var _physics_material: PhysicsMaterial


static func material() -> ShaderMaterial:
	if _material == null:
		_material = ShaderMaterial.new()
		_material.shader = preload("res://shaders/vehicle.gdshader")
	return _material


static func random_kind(rg: RandomNumberGenerator) -> String:
	if Realistic.on:
		return "taxi" if rg.randf() < 0.12 else "sedan"
	var total := 0
	for e in TRAFFIC_MIX:
		total += int(e[1])
	var roll := rg.randi_range(0, total - 1)
	for e in TRAFFIC_MIX:
		roll -= int(e[1])
		if roll < 0:
			return e[0]
	return "sedan"


static func random_color(kind: String, rg: RandomNumberGenerator) -> Color:
	if kind == "taxi":
		return TAXI_COLOR
	var list: Array = SPORTS_COLORS if kind == "sports" else CAR_COLORS
	return list[rg.randi_range(0, list.size() - 1)]


## The preset of a kind ("taxi" is a sedan).
static func preset_of(kind: String) -> Dictionary:
	return PRESETS["sedan" if kind == "taxi" else kind]


## Height of the vehicle's origin above the road, at rest.
static func ride_height(kind: String) -> float:
	var p := preset_of(kind)
	return float(p["rest"]) + float(p["wheel_r"]) - STATIC_SAG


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
	v.stiffness = v.mass * 9.81 / 4.0 / STATIC_SAG
	v.damping = 2.0 * sqrt(v.stiffness * v.mass / 4.0) * 0.45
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

	v.body_mesh = MeshInstance3D.new()
	v.body_mesh.name = "Body"
	v.body_mesh.mesh = _body_mesh(kind)
	v.add_child(v.body_mesh)
	v.set_paint(paint)

	v.wheel_mounts = _wheel_mounts(p)
	for i in Vehicle.WHEELS:
		var wm := MeshInstance3D.new()
		wm.name = "Wheel%d" % i
		wm.mesh = _wheel_mesh(r, p["wheel_w"])
		wm.position = v.wheel_mounts[i] - Vector3(0.0, rest - STATIC_SAG, 0.0)
		v.add_child(wm)
		v.wheel_nodes.append(wm)
	if _is_real(kind):
		_dress_real(v)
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


static func _wheel_mesh(radius: float, width: float) -> ArrayMesh:
	var key := "%.3f_%.3f" % [radius, width]
	if not _wheel_meshes.has(key):
		var mb := MeshBuilder.new()
		mb.add_wheel(radius, width, 14, TIRE, RIM, ID_TRIM, ID_RIM)
		_wheel_meshes[key] = mb.commit(null, material())
	return _wheel_meshes[key]


static func _body_mesh(kind: String) -> ArrayMesh:
	if not _body_meshes.has(kind):
		var mb := MeshBuilder.new()
		_build_body(mb, kind)
		_body_meshes[kind] = mb.commit(null, material())
	return _body_meshes[kind]


## For a change of look (see Realistic).
static func forget_far_meshes() -> void:
	_far_meshes.clear()


## Only the sedan has a realistic model so far.
static func _is_real(kind: String) -> bool:
	return Realistic.on and (kind == "sedan" or kind == "taxi")


## Swaps the plain meshes for the detailed ones. Physics and collision do not change.
static func _dress_real(v: Vehicle) -> void:
	v.body_mesh.mesh = Realistic.car_mesh("body")
	v.body_mesh.position.y = -v.ride_height
	v.body_mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var shadow := MeshInstance3D.new()      # the light mesh is plenty for a shadow
	shadow.name = "Shadow"
	shadow.mesh = Realistic.car_mesh("far")
	shadow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	v.body_mesh.add_child(shadow)
	var glass := MeshInstance3D.new()
	glass.name = "Glass"
	glass.mesh = Realistic.car_mesh("glass")
	glass.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	v.body_mesh.add_child(glass)
	for i in Vehicle.WHEELS:
		v.wheel_nodes[i].mesh = null
		var w := MeshInstance3D.new()
		w.mesh = Realistic.car_mesh("wheel")
		w.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		w.rotation.y = 0.0 if i % 2 == 1 else PI      # the model's outer side is +X
		v.wheel_nodes[i].add_child(w)
	v.occupant = MeshInstance3D.new()
	v.occupant.name = "Occupant"
	v.occupant.mesh = Realistic.seated_mesh(randi() % Person.PEOPLE.size())
	v.occupant.position = Vector3(-0.37, 0.66, 0.2)
	v.occupant.visible = false
	v.occupant.visibility_range_end = 60.0
	v.occupant.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	v.body_mesh.add_child(v.occupant)


## Body and wheels in one mesh, for traffic drawn as MultiMesh instances.
static func far_mesh(kind: String) -> ArrayMesh:
	if not _far_meshes.has(kind) and _is_real(kind):
		# The model stands on the road; vehicles have their origin at ride height.
		_far_meshes[kind] = Realistic.lifted(Realistic.car_mesh("far"), -ride_height(kind))
	if not _far_meshes.has(kind):
		var p := preset_of(kind)
		var mb := MeshBuilder.new()
		_build_body(mb, kind)
		for m in _wheel_mounts(p):
			var first := mb.verts.size()
			mb.add_wheel(p["wheel_r"], p["wheel_w"], 8, TIRE, RIM, ID_TRIM, ID_RIM)
			for i in range(first, mb.verts.size()):
				mb.verts[i] += m - Vector3(0.0, float(p["rest"]) - STATIC_SAG, 0.0)
		_far_meshes[kind] = mb.commit(null, material())
	return _far_meshes[kind]


static func _build_body(mb: MeshBuilder, kind: String) -> void:
	var p := preset_of(kind)
	var paint := Color.WHITE     # the shader applies the instance's color
	var y0 := float(p["clearance"]) - ride_height(kind)
	var length: float = p["length"]
	var hw: float = float(p["width"]) * 0.5
	var hl := length * 0.5
	var y1: float = y0 + float(p["body_h"])
	var cf: float = p["cabin_front"]
	var cr: float = p["cabin_rear"]
	var ch: float = p["cabin_h"]
	var ws: float = p["windshield"]
	var rs: float = p["rear_slope"]
	var r: float = p["wheel_r"]
	var cw := hw - 0.1

	# Lower body, with softened top edges.
	mb.add_hexa(MeshBuilder.corners(Vector3(-hw, y0 + 0.08, -hl), Vector3(hw, y1, hl), 0.06, 0.14, 0.08), paint, ID_PAINT)
	mb.add_hexa(MeshBuilder.corners(Vector3(-hw + 0.05, y0, -hl + 0.2), Vector3(hw - 0.05, y0 + 0.1, hl - 0.2)), TRIM, ID_TRIM)
	# Bumpers
	mb.add_hexa(MeshBuilder.corners(Vector3(-hw + 0.02, y0 + 0.03, -hl - 0.06), Vector3(hw - 0.02, y0 + 0.24, -hl + 0.25)), TRIM, ID_TRIM)
	mb.add_hexa(MeshBuilder.corners(Vector3(-hw + 0.02, y0 + 0.03, hl - 0.25), Vector3(hw - 0.02, y0 + 0.24, hl + 0.06)), TRIM, ID_TRIM)
	# Wheel arches (dark, so the wheels read clearly)
	var wb: float = p["wheelbase"]
	var wheel_y := -(float(p["rest"]) - STATIC_SAG)
	for z in [-wb * 0.5, wb * 0.5]:
		for side in [-1.0, 1.0]:
			var x0: float = side * (hw - 0.03)
			var x1: float = side * (hw + 0.005)
			mb.add_hexa(MeshBuilder.corners(Vector3(minf(x0, x1), y0 + 0.02, z - r - 0.1),
				Vector3(maxf(x0, x1), minf(wheel_y + r + 0.07, y1 - 0.05), z + r + 0.1)), TRIM, ID_TRIM)
	# Cabin
	if p["glass_cabin"]:
		mb.add_hexa(MeshBuilder.corners(Vector3(-cw, y1, cf), Vector3(cw, y1 + ch - 0.05, cr), 0.14, ws, rs), Color.BLACK, ID_GLASS, true)
		mb.add_hexa(MeshBuilder.corners(Vector3(-cw + 0.14, y1 + ch - 0.06, cf + ws), Vector3(cw - 0.14, y1 + ch, cr - rs), 0.03, 0.04, 0.04), paint, ID_PAINT, true)
	else:
		mb.add_hexa(MeshBuilder.corners(Vector3(-cw, y1, cf), Vector3(cw, y1 + ch, cr), 0.06, ws, rs), paint, ID_PAINT, true)
		# Windshield and a band of side windows.
		mb.add_hexa(MeshBuilder.corners(Vector3(-cw - 0.01, y1 + 0.12, cf + 0.02), Vector3(cw + 0.01, y1 + ch - 0.12, cf + 0.75), 0.05, ws * 0.8, 0.0), Color.BLACK, ID_GLASS)
		mb.add_hexa(MeshBuilder.corners(Vector3(-cw - 0.015, y1 + ch * 0.45, cf + 0.9), Vector3(cw + 0.015, y1 + ch - 0.14, cr - 0.4)), Color.BLACK, ID_GLASS)
	# Lights
	for side in [-1.0, 1.0]:
		var xa: float = side * (hw - 0.42)
		var xb: float = side * (hw - 0.1)
		mb.add_hexa(MeshBuilder.corners(Vector3(minf(xa, xb), y1 - 0.2, -hl - 0.03), Vector3(maxf(xa, xb), y1 - 0.06, -hl + 0.06)), Color.WHITE, ID_HEAD)
		mb.add_hexa(MeshBuilder.corners(Vector3(minf(xa, xb), y1 - 0.2, hl - 0.06), Vector3(maxf(xa, xb), y1 - 0.07, hl + 0.03)), Color.WHITE, ID_TAIL)
	# Grille
	mb.add_hexa(MeshBuilder.corners(Vector3(-hw + 0.5, y1 - 0.22, -hl - 0.02), Vector3(hw - 0.5, y1 - 0.08, -hl + 0.05)), TRIM, ID_TRIM)
	if kind == "taxi":
		var roof_y := y1 + ch
		var mid := (cf + ws + cr - rs) * 0.5
		mb.add_hexa(MeshBuilder.corners(Vector3(-0.32, roof_y, mid - 0.14), Vector3(0.32, roof_y + 0.2, mid + 0.14), 0.04, 0.03, 0.03),
			Color(1.0, 0.85, 0.3), ID_HEAD)
