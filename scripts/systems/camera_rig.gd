class_name CameraRig
extends Node3D
## Third-person camera. On foot it orbits the player (mouse / right stick).
## In a vehicle it keeps the view you chose, seen from the car: it turns with the car, with a little
## lag. Getting in and center() put it behind the car; with Settings.auto_center it also goes back
## there when you stop looking around. The field of view widens with speed.

const DEFAULT_PITCH := -0.2
const PATIENCE := 1.5            ## Seconds without looking around before auto-center sets in.

var target: Node3D
var vehicle_mode := false
var yaw := 0.0
var pitch := DEFAULT_PITCH
var mouse_sensitivity := 0.0025
var distance_override := 0.0     ## > 0 forces a distance (screenshots).
var camera: Camera3D
var arm: SpringArm3D
var _heading := 0.0              ## The car's direction, followed smoothly.
var _side := 0.0                 ## The view the player wants in a car: angle from behind it...
var _tilt := DEFAULT_PITCH       ## ...and pitch. The camera eases there.
var _idle := 0.0                 ## Seconds since the player last looked around.
var _dist := 4.5
var _pivot := Vector3.ZERO


func _ready() -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	arm = SpringArm3D.new()
	arm.collision_mask = Layers.WORLD
	arm.margin = 0.3
	var sphere := SphereShape3D.new()
	sphere.radius = 0.25
	arm.shape = sphere
	add_child(arm)
	camera = Camera3D.new()
	camera.fov = 70.0
	camera.near = 0.1
	camera.far = 2500.0
	arm.add_child(camera)
	camera.current = true


func follow(t: Node3D, is_vehicle: bool) -> void:
	target = t
	vehicle_mode = is_vehicle
	_pivot = t.global_position
	_heading = _heading_of(t.global_basis)
	_side = 0.0


## Goes back behind the car.
func center() -> void:
	_side = 0.0
	_tilt = DEFAULT_PITCH


static func _heading_of(b: Basis) -> float:
	return atan2(b.z.x, b.z.z)


## The player looks around. This moves the camera and the view it goes to alike, so that it stays there.
func _look(turn: float, tilt: float) -> void:
	yaw += turn
	pitch = clampf(pitch + tilt, -1.35, 0.5)
	if vehicle_mode:
		_side = wrapf(_side + turn, -PI, PI)
		_tilt = clampf(_tilt + tilt, -1.35, 0.5)
	_idle = 0.0


func _unhandled_input(event: InputEvent) -> void:
	var mm := event as InputEventMouseMotion
	if mm != null and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		# screen_relative: the UI's scale must not change the speed of the camera.
		_look(-mm.screen_relative.x * mouse_sensitivity, -mm.screen_relative.y * mouse_sensitivity)
	elif event.is_action_pressed("center_camera") and vehicle_mode:
		center()


func _process(delta: float) -> void:
	if target == null or not is_instance_valid(target) or not target.is_inside_tree():
		return
	var look := Input.get_vector("look_left", "look_right", "look_up", "look_down")
	if look.length() > 0.1:
		_look(-look.x * 2.6 * delta, -look.y * 1.8 * delta)
	var t := target.get_global_transform_interpolated()
	var desired_dist := 4.3
	var fov := 70.0
	if vehicle_mode:
		var v := target as Vehicle
		var speed := v.linear_velocity.length()
		_idle += delta
		if Settings.auto_center and _idle > PATIENCE:
			center()
		var k := 1.0 - exp(-(2.0 + speed * 0.05) * delta)
		var side := lerp_angle(yaw - _heading, _side, k)
		_heading = lerp_angle(_heading, _heading_of(t.basis), k)
		yaw = _heading + side
		pitch = lerpf(pitch, _tilt, 1.0 - exp(-2.0 * delta))
		desired_dist = 6.8 + clampf(speed / 50.0, 0.0, 1.0) * 2.2
		fov = 70.0 + clampf(speed / 45.0, 0.0, 1.0) * 14.0
		var lift := maxf(1.7, v.half_extents.y * 2.0 + 0.26)
		_pivot = _pivot.lerp(t.origin + Vector3.UP * lift, 1.0 - exp(-14.0 * delta))
		arm.position = Vector3.ZERO
	else:
		_pivot = _pivot.lerp(t.origin + Vector3.UP * 1.55, 1.0 - exp(-20.0 * delta))
		arm.position = Vector3(0.45, 0.0, 0.0)
	if distance_override > 0.0:
		desired_dist = distance_override
		arm.collision_mask = 0
	_dist = lerpf(_dist, desired_dist, 1.0 - exp(-4.0 * delta))
	global_position = _pivot
	rotation = Vector3(pitch, yaw, 0.0)
	arm.spring_length = _dist
	camera.fov = lerpf(camera.fov, fov, 1.0 - exp(-3.0 * delta))


## Puts the camera right behind the target instantly.
func snap() -> void:
	if target == null:
		return
	_heading = _heading_of(target.global_basis)
	_side = 0.0
	yaw = _heading
	var lift := maxf(1.7, (target as Vehicle).half_extents.y * 2.0 + 0.26) if vehicle_mode else 1.55
	_pivot = target.global_position + Vector3.UP * lift
