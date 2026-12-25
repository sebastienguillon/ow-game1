class_name VehicleFactory
extends RefCounted
## Builds Vehicle nodes from presets (tuning, size, collision) and the models of Look.
##
## All cars of a kind share their meshes; the paint color is per instance. Traffic on rails
## uses far_mesh(), a light version of the same car in one piece.

const KINDS := ["rolltop", "fiesta", "gs", "peugeot504", "coupe", "solara", "landau", "taxi",
	"w123", "j7", "renault5", "renault9", "renault11", "saab99", "golf1"]
const SHARES := {
	"rolltop": 0.12, "fiesta": 0.07, "gs": 0.08, "peugeot504": 0.09, "coupe": 0.05, "solara": 0.07, "landau": 0.04, "taxi": 0.08,
	"w123": 0.05, "j7": 0.04, "renault5": 0.11, "renault9": 0.06, "renault11": 0.05, "saab99": 0.03, "golf1": 0.06,
}
const DISPLAY_NAMES := {
	"w123": "Mercedes-Benz 230 E",
	"j7": "Peugeot J7",
	"renault5": "Renault 5 TL",
	"renault9": "Renault 9 GTL",
	"renault11": "Renault 11 GTL",
	"saab99": "Saab 99 GL",
	"golf1": "Volkswagen Golf I CL",
	"rolltop": "Citroën 2CV 6",
	"fiesta": "Ford Fiesta 1.1 L",
	"gs": "Citroën GS 1220 Club",
	"peugeot504": "Peugeot 504 GL",
	"coupe": "Renault 17 TS",
	"solara": "Talbot Solara 1.6 GLS",
	"landau": "Lincoln Town Car",
	"taxi": "Lincoln Town Car Taxi",
}
const MID_RANGE := 36.0         ## Physics Vehicle switches from full body+wheels to mid mesh here (m).
const DETAIL_RANGE := 68.0      ## Distance up to which cars keep high-detail body, wheels, and transparent glass (m).
const STATIC_SAG := 0.09        ## Suspension compression at rest (m), unless the preset has its own "sag".

## "idle" to "gears": see Drivetrain. "loops": the engine speeds of its sounds, as in tools/audio/engines.py.
const PRESETS := {
	# Mercedes-Benz W123 230 E
	"w123": {
		"model": "w123", "seat": Vector3(-0.361, 0.495, 0.068), "lamps": 0.53,
		"length": 4.725, "body_z": 0.122, "width": 1.786, "body_h": 0.756, "clearance": 0.2,
		"cabin_front": -0.630, "cabin_rear": 1.426, "cabin_h": 0.482,
		"wheelbase": 2.795, "track": 1.446, "wheel_r": 0.321,
		"rest": 0.340, "sag": 0.115, "com_h": 0.39, "mass": 1360.0, "engine": 9150.0, "top": 49.5,
		"grip_f": 1.31, "grip_r": 1.28, "steer": 36.0, "drive": "rwd",
		"idle": 850.0, "redline": 6100.0, "gears": [14.0, 25.0, 37.0, 53.0],
		"sound": "coupe", "loops": [850, 1900, 3500, 5700],
	},
	# Peugeot J7 panel van
	"j7": {
		"model": "j7", "seat": Vector3(-0.507, 1.012, -1.198), "lamps": 0.718,
		"length": 4.74, "body_z": 0.11, "width": 2, "body_h": 1.090, "clearance": 0.2,
		"cabin_front": -2.030, "cabin_rear": 2.310, "cabin_h": 1.060,
		"wheelbase": 2.5, "track": 1.6, "wheel_r": 0.348,
		"rest": 0.346, "sag": 0.121, "com_h": 0.47, "mass": 1670.0, "engine": 10400.0, "top": 36.0,
		"grip_f": 1.31, "grip_r": 1.28, "steer": 33.0, "drive": "fwd",
		"idle": 850.0, "redline": 5400.0, "gears": [9.0, 17.0, 25.0, 38.0],
		"sound": "coupe", "loops": [850, 1900, 3500, 5700],
	},
	# Renault 5 TL
	"renault5": {
		"model": "renault5", "seat": Vector3(-0.311, 0.468, 0.095), "lamps": 0.545,
		"length": 3.521, "body_z": 0.032, "width": 1.525, "body_h": 0.670, "clearance": 0.2,
		"cabin_front": -0.371, "cabin_rear": 1.417, "cabin_h": 0.530,
		"wheelbase": 2.419, "track": 1.283, "wheel_r": 0.279,
		"rest": 0.335, "sag": 0.11, "com_h": 0.328, "mass": 765.0, "engine": 4590.0, "top": 39.2,
		"grip_f": 1.31, "grip_r": 1.28, "steer": 35.0, "drive": "fwd",
		"idle": 850.0, "redline": 6100.0, "gears": [10.0, 18.0, 28.0, 42.0],
		"sound": "coupe", "loops": [850, 1900, 3500, 5700],
	},
	# Renault 9 GTL
	"renault9": {
		"model": "renault9", "seat": Vector3(-0.339, 0.469, 0.084), "lamps": 0.56,
		"length": 4.063, "body_z": 0.089, "width": 1.65, "body_h": 0.708, "clearance": 0.2,
		"cabin_front": -0.508, "cabin_rear": 1.244, "cabin_h": 0.497,
		"wheelbase": 2.477, "track": 1.368, "wheel_r": 0.29,
		"rest": 0.326, "sag": 0.101, "com_h": 0.34, "mass": 875.0, "engine": 5330.0, "top": 43.8,
		"grip_f": 1.31, "grip_r": 1.28, "steer": 35.0, "drive": "fwd",
		"idle": 850.0, "redline": 6100.0, "gears": [11.0, 19.0, 28.0, 38.0, 49.0],
		"sound": "coupe", "loops": [850, 1900, 3500, 5700],
	},
	# Renault 11 GTL
	"renault11": {
		"model": "renault11", "seat": Vector3(-0.339, 0.469, 0.084), "lamps": 0.57,
		"length": 3.973, "body_z": 0.044, "width": 1.66, "body_h": 0.708, "clearance": 0.2,
		"cabin_front": -0.508, "cabin_rear": 1.497, "cabin_h": 0.492,
		"wheelbase": 2.483, "track": 1.368, "wheel_r": 0.29,
		"rest": 0.323, "sag": 0.098, "com_h": 0.336, "mass": 915.0, "engine": 5710.0, "top": 44.4,
		"grip_f": 1.31, "grip_r": 1.28, "steer": 35.0, "drive": "fwd",
		"idle": 850.0, "redline": 6100.0, "gears": [11.0, 20.0, 29.0, 39.0, 50.0],
		"sound": "coupe", "loops": [850, 1900, 3500, 5700],
	},
	# Saab 99 GL
	"saab99": {
		"model": "saab99", "seat": Vector3(-0.35, 0.47, 0.124), "lamps": 0.58,
		"length": 4.53, "body_z": 0.106, "width": 1.69, "body_h": 0.731, "clearance": 0.2,
		"cabin_front": -0.507, "cabin_rear": 1.290, "cabin_h": 0.499,
		"wheelbase": 2.473, "track": 1.397, "wheel_r": 0.312,
		"rest": 0.330, "sag": 0.105, "com_h": 0.35, "mass": 1120.0, "engine": 7240.0, "top": 46.6,
		"grip_f": 1.31, "grip_r": 1.28, "steer": 34.0, "drive": "fwd",
		"idle": 850.0, "redline": 6100.0, "gears": [13.0, 23.0, 34.0, 51.0],
		"sound": "coupe", "loops": [850, 1900, 3500, 5700],
	},
	# Volkswagen Golf Mk I CL
	"golf1": {
		"model": "golf1", "seat": Vector3(-0.328, 0.458, 0.079), "lamps": 0.548,
		"length": 3.705, "body_z": 0.022, "width": 1.61, "body_h": 0.671, "clearance": 0.2,
		"cabin_front": -0.434, "cabin_rear": 1.502, "cabin_h": 0.539,
		"wheelbase": 2.4, "track": 1.368, "wheel_r": 0.285,
		"rest": 0.318, "sag": 0.093, "com_h": 0.316, "mass": 810.0, "engine": 5150.0, "top": 42.5,
		"grip_f": 1.31, "grip_r": 1.28, "steer": 36.0, "drive": "fwd",
		"idle": 850.0, "redline": 6100.0, "gears": [11.0, 20.0, 30.0, 46.0],
		"sound": "coupe", "loops": [850, 1900, 3500, 5700],
	},
	# A small, simple French four-door of the 1970s: slow, narrow and very softly sprung, so it leans in corners.
	"rolltop": {
		"model": "rolltop", "seat": Vector3(-0.315, 0.56, 0.12), "lamps": 0.425,
		"length": 3.84, "width": 1.48, "body_h": 0.75, "clearance": 0.21,
		"cabin_front": -0.3, "cabin_rear": 1.45, "cabin_h": 0.6, "wheelbase": 2.4, "track": 1.26, "wheel_r": 0.295,
		"rest": 0.36, "sag": 0.14, "level": 0.15, "com_h": 0.36, "mass": 610.0, "engine": 3700.0, "top": 40.0,
		"grip_f": 1.2, "grip_r": 1.2, "steer": 36.0, "drive": "fwd",
		"idle": 850.0, "redline": 5900.0, "gears": [8.5, 17.0, 26.0, 42.0], "loops": [850, 1800, 3300, 5400],
	},
	# European Mk1 Fiesta 1.1 L, a light three-door with short gearing.
	"fiesta": {
		"model": "fiesta", "seat": Vector3(-0.322, 0.431, 0.078), "lamps": 0.566,
		"length": 3.565, "body_z": 0.0465, "width": 1.567, "body_h": 0.663, "clearance": 0.187,
		"cabin_front": -0.43, "cabin_rear": 1.39, "cabin_h": 0.51, "wheelbase": 2.286, "track": 1.322, "wheel_r": 0.268,
		"rest": 0.31, "sag": 0.098, "com_h": 0.319, "mass": 725.0, "engine": 4430.0, "top": 39.72,
		"grip_f": 1.29, "grip_r": 1.28, "steer": 34.0, "drive": "fwd",
		"idle": 850.0, "redline": 6200.0, "gears": [10.8, 18.8, 28.0, 42.5],
		"sound": "coupe", "loops": [850, 1900, 3500, 5700],
	},
	# Citroen GS 1220 Club. Long, soft suspension travel with roll control.
	"gs": {
		"model": "gs", "seat": Vector3(-0.332, 0.425, 0.09), "lamps": 0.535,
		"length": 4.12, "width": 1.608, "body_h": 0.7, "clearance": 0.184,
		"cabin_front": -0.5, "cabin_rear": 1.39, "cabin_h": 0.465, "wheelbase": 2.55, "track": 1.354, "wheel_r": 0.306,
		"rest": 0.36, "sag": 0.135, "level": 0.24, "com_h": 0.34, "mass": 855.0, "engine": 5010.0, "top": 42.5,
		"grip_f": 1.26, "grip_r": 1.24, "steer": 35.0, "drive": "fwd",
		"idle": 850.0, "redline": 6800.0, "gears": [11.5, 20.5, 31.0, 46.5],
		"sound": "coupe", "loops": [850, 1900, 3500, 5700],
	},
	# Peugeot 504 GL 2.0. The boot extends 37 cm farther past its axle than the nose.
	"peugeot504": {
		"model": "peugeot504", "seat": Vector3(-0.351, 0.46, 0.12), "lamps": 0.57,
		"length": 4.49, "body_z": 0.185, "width": 1.69, "body_h": 0.71, "clearance": 0.2,
		"cabin_front": -0.56, "cabin_rear": 1.48, "cabin_h": 0.50, "wheelbase": 2.74, "track": 1.404, "wheel_r": 0.316,
		"rest": 0.34, "sag": 0.115, "level": 0.43, "com_h": 0.38, "mass": 1230.0, "engine": 7350.0, "top": 45.56,
		"grip_f": 1.31, "grip_r": 1.27, "steer": 36.0, "drive": "rwd",
		"idle": 850.0, "redline": 6100.0, "gears": [12.5, 22.0, 33.5, 48.0],
		"sound": "coupe", "loops": [850, 1900, 3500, 5700],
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
	# 1983 Talbot Solara 1.6 GLS. Uses the coupe's four-cylinder samples.
	"solara": {
		"model": "solara", "seat": Vector3(-0.35, 0.46, 0.12), "lamps": 0.545,
		"length": 4.393, "width": 1.68, "body_h": 0.7, "clearance": 0.2,
		"cabin_front": -0.57, "cabin_rear": 1.28, "cabin_h": 0.49, "wheelbase": 2.604, "track": 1.412, "wheel_r": 0.298,
		"rest": 0.32, "sag": 0.105, "com_h": 0.365, "mass": 1060.0, "engine": 6950.0, "top": 46.94,
		"grip_f": 1.31, "grip_r": 1.29, "steer": 34.0, "drive": "fwd",
		"idle": 850.0, "redline": 6100.0, "gears": [12.0, 21.0, 30.0, 41.0, 54.0],
		"sound": "coupe", "loops": [850, 1900, 3500, 5700],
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
const FIESTA_COLORS := [
	Color("e44832"), Color("e9ddba"), Color("e8e8de"), Color("259693"),
	Color("acb2b6"), Color("812933"), Color("efa028"),
]
const GS_COLORS := [
	Color(0.55, 0.77, 0.64), Color(0.17, 0.62, 0.71), Color(0.79, 0.71, 0.55),
	Color(0.84, 0.82, 0.75), Color(0.68, 0.22, 0.08), Color(0.34, 0.45, 0.56),
]
const PEUGEOT504_COLORS := [
	Color("e8e4d3"), Color("c4b99f"), Color("abbdca"), Color("bfc2c8"),
	Color("773431"), Color("284258"), Color("617061"),
]
const SOLARA_COLORS := [
	Color(0.33, 0.52, 0.65), Color(0.85, 0.84, 0.78), Color(0.67, 0.54, 0.34),
	Color(0.39, 0.43, 0.26), Color(0.51, 0.09, 0.10), Color(0.76, 0.77, 0.54),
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

const PALETTES := {
	"w123": [Color("d5b886"), Color("71899a"), Color("e0dbbd"), Color("334339"), Color("742d29"), Color("28272b")],
	"j7": [Color("eee2c3"), Color("b03222"), Color("437b67"), Color("dad9cf"), Color("46739c")],
	"renault5": [Color("f3d87c"), Color("df7756"), Color("e6e6db"), Color("4b8095"), Color("9ca654"), Color("c74128")],
	"renault9": [Color("95afc0"), Color("cebb99"), Color("f1e5d6"), Color("872b2e"), Color("365c80")],
	"renault11": [Color("446b9d"), Color("7e2032"), Color("c4c6c8"), Color("eee4d7"), Color("3e4448")],
	"saab99": [Color("cc5426"), Color("a3c3cf"), Color("882932"), Color("e6d9bb"), Color("466540")],
	"golf1": [Color("d9dacf"), Color("b7bec6"), Color("a42f24"), Color("3c5a75"), Color("446947"), Color("d9a227")],
	"rolltop": ROLLTOP_COLORS, "fiesta": FIESTA_COLORS, "gs": GS_COLORS, "peugeot504": PEUGEOT504_COLORS,
	"coupe": COUPE_COLORS, "solara": SOLARA_COLORS, "landau": LANDAU_COLORS, "taxi": [TAXI_COLOR],
}

static var _detail_meshes := {}
static var _mid_meshes := {}
static var _far_meshes := {}
static var _distant_meshes := {}
static var _ground_meshes := {}
static var _physics_material: PhysicsMaterial


static func display_name(kind: String) -> String:
	return String(DISPLAY_NAMES.get(kind, kind.capitalize()))


static func random_kind(rg: RandomNumberGenerator, pos := Vector3.INF, context := "traffic") -> String:
	if pos.x != INF:
		return CarDistribution.pick(rg, pos, context)
	return CarDistribution.pick_for_profile(rg, "historic", context)


static func random_color(kind: String, rg: RandomNumberGenerator) -> Color:
	if kind == "taxi":
		return TAXI_COLOR
	var colors: Array = PALETTES[kind]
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

	_add_box_shape(v, Vector3(0.0, (bottom + 0.05 + top) * 0.5, p.get("body_z", 0.0)), Vector3(width, top - bottom - 0.05, length))
	_add_box_shape(v, Vector3(0.0, top + cabin_h * 0.5, (cf + cr) * 0.5), Vector3(width - (0.03 if kind == "j7" else 0.3), cabin_h, cr - cf))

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
## Beyond MID_RANGE (36 m), a single simplified "mid" mesh (still with transparent glass & wheels) replaces
## the 49k-tri body and 4 animated wheels; beyond DETAIL_RANGE (68 m), the light "far" mesh takes over.
static func _add_model(v: Vehicle, p: Dictionary) -> void:
	var model: String = p["model"]
	v.body_mesh = _part(v, "Body", Look.car_mesh(model, "body"))
	v.body_mesh.position.y = -v.ride_height
	v.body_mesh.visibility_range_end = MID_RANGE
	var glass := _part(v.body_mesh, "Glass", Look.car_mesh(model, "glass"))
	glass.visibility_range_end = MID_RANGE
	v.mid_mesh = _part(v, "Mid", mid_mesh(v.preset))
	v.mid_mesh.position.y = -v.ride_height
	v.mid_mesh.visibility_range_begin = MID_RANGE
	v.mid_mesh.visibility_range_end = DETAIL_RANGE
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
		rim.visibility_range_end = MID_RANGE
	v.occupant = _part(v.body_mesh, "Occupant", Look.seated_mesh(randi() % Person.PEOPLE.size()))
	v.occupant.position = p["seat"]
	v.occupant.visible = false
	v.occupant.visibility_range_end = MID_RANGE


static func _part(parent: Node3D, title: String, mesh: Mesh) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = title
	mi.mesh = mesh
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mi)
	return mi


## Precomputes simplified ~11k-tri mid/detail meshes for all unique car models in parallel on worker threads.
static func prepare_details() -> void:
	var todo: Array[String] = []
	for kind: String in KINDS:
		var model: String = preset_of(kind)["model"]
		if not _mid_meshes.has(model) and model not in todo:
			todo.append(model)
	if todo.is_empty():
		return
	# Read mesh arrays on the main thread (renderer buffers must not be read back from workers).
	var inputs: Array = []
	for model in todo:
		inputs.append(_read_model_arrays(model))
	var results: Array = []
	results.resize(todo.size())
	var job := WorkerThreadPool.add_group_task(func(i: int) -> void:
		var inp: Array = inputs[i]
		results[i] = _build_mid_arrays(inp[1], inp[2], inp[3], inp[6]),
		todo.size(), -1, true, "Car mid LODs")
	WorkerThreadPool.wait_for_group_task_completion(job)
	for i in todo.size():
		_store_model_details(todo[i], inputs[i], results[i])


static func _ensure_model_details(model: String) -> void:
	if _mid_meshes.has(model):
		return
	var inp := _read_model_arrays(model)
	_store_model_details(model, inp, _build_mid_arrays(inp[1], inp[2], inp[3], inp[6]))


static func _read_model_arrays(model: String) -> Array:
	var body := Look.car_mesh(model, "body") as ArrayMesh
	var wheel := Look.car_mesh(model, "wheel") as ArrayMesh
	var glass := Look.car_mesh(model, "glass") as ArrayMesh
	return [model, body.surface_get_arrays(0), wheel.surface_get_arrays(0), glass.surface_get_arrays(0),
		body.surface_get_material(0), glass.surface_get_material(0), preset_of(model)]


static func _store_model_details(model: String, inp: Array, built: Array) -> void:
	var mid := ArrayMesh.new()
	mid.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, built[0])
	mid.surface_set_material(0, inp[4])
	mid.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, built[1])
	mid.surface_set_material(1, inp[5])
	_mid_meshes[model] = mid
	var det := ArrayMesh.new()
	det.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, built[0])
	det.surface_set_material(0, inp[4])
	det.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, built[1])
	det.surface_set_material(1, inp[5])
	_darken_ground(det, model, 0.0)
	_detail_meshes[model] = det


static func _simplify_indices(arrays: Array, target_tris: int) -> PackedInt32Array:
	var orig: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var im := ImporterMesh.new()
	im.add_surface(Mesh.PRIMITIVE_TRIANGLES, arrays)
	im.generate_lods(60.0, 25.0, [])
	var best := orig
	var best_t := orig.size() / 3
	for k in im.get_surface_lod_count(0):
		var idx := im.get_surface_lod_indices(0, k)
		var t := idx.size() / 3
		if t >= target_tris and t < best_t:
			best_t = t
			best = idx
	return best


## Compacts vertex buffers to only vertices referenced by `idx` so simplified meshes use ~70% less VRAM.
static func _compact_arrays(arrays: Array, idx: PackedInt32Array) -> Array:
	var src_v: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var src_n: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
	var src_uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var src_c: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
	var remap := PackedInt32Array()
	remap.resize(src_v.size())
	remap.fill(-1)
	var out_v := PackedVector3Array()
	var out_n := PackedVector3Array()
	var out_uv := PackedVector2Array()
	var out_c := PackedColorArray()
	var out_i := PackedInt32Array()
	out_i.resize(idx.size())
	var next := 0
	for k in idx.size():
		var old := idx[k]
		var m := remap[old]
		if m < 0:
			m = next
			remap[old] = m
			next += 1
			out_v.append(src_v[old])
			out_n.append(src_n[old])
			out_uv.append(src_uv[old])
			out_c.append(src_c[old])
		out_i[k] = m
	return [out_v, out_n, out_uv, out_c, out_i]


## Thread-safe builder for simplified body + 4 wheels + full transparent glass (~11.5k tris total).
static func _build_mid_arrays(ba: Array, wa: Array, ga: Array, p: Dictionary) -> Array:
	var body_c := _compact_arrays(ba, _simplify_indices(ba, 6200))
	var wheel_c := _compact_arrays(wa, _simplify_indices(wa, 420))
	var verts: PackedVector3Array = body_c[0]
	var norms: PackedVector3Array = body_c[1]
	var uvs: PackedVector2Array = body_c[2]
	var cols: PackedColorArray = body_c[3]
	var idx: PackedInt32Array = body_c[4]
	var wv: PackedVector3Array = wheel_c[0]
	var wn: PackedVector3Array = wheel_c[1]
	var wuv: PackedVector2Array = wheel_c[2]
	var wc: PackedColorArray = wheel_c[3]
	var wi: PackedInt32Array = wheel_c[4]
	var wn_flip: PackedVector3Array = Transform3D(Basis(Vector3.UP, PI), Vector3.ZERO) * wn
	var half_track := float(p["track"]) * 0.5
	var half_wb := float(p["wheelbase"]) * 0.5
	var wr := float(p["wheel_r"])
	var mounts := [
		[Vector3(-half_track, wr, -half_wb), true],
		[Vector3(half_track, wr, -half_wb), false],
		[Vector3(-half_track, wr, half_wb), true],
		[Vector3(half_track, wr, half_wb), false],
	]
	var idx_pos := idx.size()
	idx.resize(idx_pos + wi.size() * 4)
	for m in mounts:
		var base := verts.size()
		var flip: bool = m[1]
		var xf := Transform3D(Basis(Vector3.UP, PI) if flip else Basis.IDENTITY, m[0] as Vector3)
		verts.append_array(xf * wv)
		norms.append_array(wn_flip if flip else wn)
		uvs.append_array(wuv)
		cols.append_array(wc)
		for k in wi.size():
			idx[idx_pos + k] = wi[k] + base
		idx_pos += wi.size()
	var merged := []
	merged.resize(Mesh.ARRAY_MAX)
	merged[Mesh.ARRAY_VERTEX] = verts
	merged[Mesh.ARRAY_NORMAL] = norms
	merged[Mesh.ARRAY_TEX_UV] = uvs
	merged[Mesh.ARRAY_COLOR] = cols
	merged[Mesh.ARRAY_INDEX] = idx
	var gclean := []
	gclean.resize(Mesh.ARRAY_MAX)
	gclean[Mesh.ARRAY_VERTEX] = ga[Mesh.ARRAY_VERTEX]
	gclean[Mesh.ARRAY_NORMAL] = ga[Mesh.ARRAY_NORMAL]
	gclean[Mesh.ARRAY_INDEX] = ga[Mesh.ARRAY_INDEX]
	return [merged, gclean]


## Mid-detail body + 4 wheels + transparent glass (no under-car quad), for Vehicle nodes between MID_RANGE and DETAIL_RANGE.
static func mid_mesh(kind: String) -> ArrayMesh:
	var model: String = preset_of(kind)["model"]
	_ensure_model_details(model)
	return _mid_meshes[model]


## Mid-detail body + 4 wheels + transparent glass + under-car patch (road at y = 0), for MultiMesh cars up to DETAIL_RANGE.
static func detail_mesh(kind: String) -> ArrayMesh:
	var model: String = preset_of(kind)["model"]
	_ensure_model_details(model)
	return _detail_meshes[model]


## Light "far" mesh (road at y = 0, 1 opaque surface, no decal) for cars between DETAIL_RANGE (68 m) and SHADOW_REACH (105 m).
static func far_mesh(kind: String) -> ArrayMesh:
	var model: String = preset_of(kind)["model"]
	if not _far_meshes.has(model):
		_far_meshes[model] = Look.car_mesh(model, "far") as ArrayMesh
	return _far_meshes[model]


## Ultra-light mesh (road at y = 0) for distant traffic (>105 m) and near shadow proxies: uses "tiny" and no decal.
static func distant_mesh(kind: String) -> ArrayMesh:
	var model: String = preset_of(kind)["model"]
	if not _distant_meshes.has(model):
		var part := "tiny" if Look.has_car_mesh(model, "tiny") else "far"
		_distant_meshes[model] = Look.car_mesh(model, part) as ArrayMesh
	return _distant_meshes[model]


## The dark patch on the road under a car (attached to Vehicle, whose origin sits at ride_height).
static func _ground_mesh(kind: String) -> ArrayMesh:
	if not _ground_meshes.has(kind):
		_ground_meshes[kind] = ArrayMesh.new()
		_darken_ground(_ground_meshes[kind], kind, -ride_height(kind))
	return _ground_meshes[kind]


static func _darken_ground(mesh: ArrayMesh, kind: String, road_y: float) -> void:
	var p := preset_of(kind)
	Look.add_under_car(mesh, Vector2(p["width"], p["length"]) * 0.5, Vector2(p["track"], p["wheelbase"]) * 0.5, road_y)
