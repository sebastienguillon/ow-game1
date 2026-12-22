class_name CameraRig
extends Node3D
## Third-person camera. On foot it orbits the player (mouse / right stick).
## In a vehicle it swings back behind the car after you stop looking around,
## lags a little, and widens the field of view with speed.

var target: Node3D
var vehicle_mode := false
var yaw := 0.0
var pitch := -0.2
var mouse_sensitivity := 0.0025
var distance_override := 0.0     ## > 0 forces a distance (screenshots).
var camera: Camera3D
var arm: SpringArm3D
var _free_look := 0.0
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
	_free_look = 0.0


func _unhandled_input(event: InputEvent) -> void:
	var mm := event as InputEventMouseMotion
	if mm != null and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		# screen_relative: the UI's scale must not change the speed of the camera.
		yaw -= mm.screen_relative.x * mouse_sensitivity
		pitch = clampf(pitch - mm.screen_relative.y * mouse_sensitivity, -1.35, 0.5)
		_free_look = 1.5


func _process(delta: float) -> void:
	if target == null or not is_instance_valid(target) or not target.is_inside_tree():
		return
	var look := Input.get_vector("look_left", "look_right", "look_up", "look_down")
	if look.length() > 0.1:
		yaw -= look.x * 2.6 * delta
		pitch = clampf(pitch - look.y * 1.8 * delta, -1.35, 0.5)
		_free_look = 1.5
	var t := target.get_global_transform_interpolated()
	var desired_dist := 4.3
	var fov := 70.0
	if vehicle_mode:
		var v := target as Vehicle
		var speed := v.linear_velocity.length()
		_free_look -= delta
		if _free_look <= 0.0:
			var f := -t.basis.z
			var heading := atan2(-f.x, -f.z)
			var k := 1.0 - exp(-(2.0 + speed * 0.05) * delta)
			yaw = lerp_angle(yaw, heading, k)
			pitch = lerpf(pitch, -0.2, 1.0 - exp(-2.0 * delta))
		desired_dist = 6.8 + clampf(speed / 50.0, 0.0, 1.0) * 2.2
		fov = 70.0 + clampf(speed / 45.0, 0.0, 1.0) * 14.0
		_pivot = _pivot.lerp(t.origin + Vector3.UP * 1.7, 1.0 - exp(-14.0 * delta))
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
	var f := -target.global_transform.basis.z
	yaw = atan2(-f.x, -f.z)
	_pivot = target.global_position + Vector3.UP * (1.7 if vehicle_mode else 1.55)
