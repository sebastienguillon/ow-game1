class_name Vehicle
extends RigidBody3D
## Arcade raycast car.
##
## Each wheel is a ray. A spring-damper holds the body up, and tire forces are
## applied at the contact point. Grip saturates at mu x load, so the car slides
## when asked too much (drifts with the handbrake) but stays easy to catch.
## Whoever drives writes the inputs each physics tick: Game for the player, or
## an AIDriver.

class Wheel:
	var mount := Vector3.ZERO     ## Suspension top, local space.
	var front := false
	var driven := false
	var pivot: Node3D             ## Steers.
	var spin_node: Node3D         ## Rolls.
	var grounded := false
	var hit_dist := 0.0
	var spin := 0.0
	var load := 0.0

# Tuning (VehicleFactory fills these in).
var preset := ""
var engine_force := 7000.0
var max_speed := 48.0
var max_reverse_speed := 12.0
var brake_force := 16000.0
var max_steer := deg_to_rad(36.0)
var min_steer := deg_to_rad(7.0)
var steer_falloff_speed := 38.0
var grip_front := 1.4
var grip_rear := 1.35
var handbrake_grip := 0.45
var stiffness := 35000.0
var damping := 3500.0
var rest_length := 0.3
var wheel_radius := 0.33
var wheelbase := 2.7
var half_extents := Vector3(0.92, 0.6, 2.3)
var anti_roll_lift := 0.7       ## 1 = tire forces applied at the center of mass height (no body roll).
var downforce := 1.0
var drag := 0.4

# Inputs, written every physics tick by the driver.
var throttle := 0.0             ## 0..1
var brake_input := 0.0          ## 0..1; reverses when stopped if brake_reverses.
var steer_input := 0.0          ## -1 (left) .. 1 (right)
var handbrake := false
var brake_reverses := true

# State
var wheels: Array[Wheel] = []
var steer_angle := 0.0
var forward_speed := 0.0
var grounded_wheels := 0
var braking := false
var reversing := false
var controller: Node = null     ## The AIDriver, if any.
var body_mesh: GeometryInstance3D
var _driven_count := 1
var _cornering := 10000.0
var _brake_shown := -1.0


func _ready() -> void:
	add_to_group("vehicles")


## Call once the tuning and wheels are set.
func finalize() -> void:
	_driven_count = 0
	for w in wheels:
		if w.driven:
			_driven_count += 1
	_driven_count = maxi(_driven_count, 1)
	_cornering = mass / wheels.size() * 30.0
	drag = engine_force * 0.12 / (max_speed * max_speed)


func current_steer_lock() -> float:
	return lerpf(max_steer, min_steer, clampf(absf(forward_speed) / steer_falloff_speed, 0.0, 1.0))


func is_flipped() -> bool:
	return global_transform.basis.y.dot(Vector3.UP) < 0.3


func heading() -> Vector3:
	var f := -global_transform.basis.z
	f.y = 0.0
	return f.normalized() if f.length_squared() > 1e-6 else Vector3.FORWARD


## Teleports the car, upright, facing `dir`.
func place(pos: Vector3, dir: Vector3) -> void:
	dir.y = 0.0
	global_transform = Transform3D(Basis.looking_at(dir.normalized(), Vector3.UP), pos)
	linear_velocity = Vector3.ZERO
	angular_velocity = Vector3.ZERO
	steer_angle = 0.0
	reset_physics_interpolation()


func reset_upright() -> void:
	place(global_position + Vector3.UP * 1.2, heading())


## Distance from `p` to the car's body box (0 inside).
func distance_to_body(p: Vector3) -> float:
	var local := global_transform.affine_inverse() * p
	var clamped := local.clamp(-half_extents, half_extents)
	return local.distance_to(clamped)


func _physics_process(delta: float) -> void:
	var xf := global_transform
	var up := xf.basis.y
	var fwd := -xf.basis.z
	var com := xf * center_of_mass
	forward_speed = linear_velocity.dot(fwd)
	var speed := linear_velocity.length()

	# Steering: less lock at speed; the wheel returns faster than it turns in.
	var target := clampf(steer_input, -1.0, 1.0) * current_steer_lock()
	var rate := 3.0 if absf(target) > absf(steer_angle) else 5.0
	steer_angle = move_toward(steer_angle, target, rate * delta)

	# Throttle, brake, reverse (holding brake at a stop reverses).
	var drive := 0.0
	var brake_amount := 0.0
	if throttle > 0.01:
		if forward_speed < -1.0:
			brake_amount = throttle
		else:
			drive = throttle
	if brake_input > 0.01:
		if forward_speed > 1.0:
			brake_amount = maxf(brake_amount, brake_input)
		elif brake_reverses and drive == 0.0:
			drive = -brake_input
		else:
			brake_amount = maxf(brake_amount, brake_input)
	braking = brake_amount > 0.05
	reversing = drive < 0.0

	var space := get_world_3d().direct_space_state
	var ray_len := rest_length + wheel_radius
	var wheel_mass := mass / wheels.size()
	grounded_wheels = 0
	for w in wheels:
		var mount := xf * w.mount
		var query := PhysicsRayQueryParameters3D.create(mount, mount - up * ray_len, Layers.WORLD, [get_rid()])
		var hit := space.intersect_ray(query)
		if hit.is_empty():
			w.grounded = false
			w.hit_dist = ray_len
			w.load = 0.0
			continue
		w.grounded = true
		grounded_wheels += 1
		var p: Vector3 = hit["position"]
		var n: Vector3 = hit["normal"]
		w.hit_dist = mount.distance_to(p)
		var compression := ray_len - w.hit_dist
		var pv := linear_velocity + angular_velocity.cross(p - com)

		# Suspension
		var f_susp := stiffness * compression - damping * pv.dot(up)
		if compression > rest_length * 0.85:
			f_susp += stiffness * 4.0 * (compression - rest_length * 0.85)  # bump stop
		f_susp = maxf(f_susp, 0.0)
		w.load = f_susp
		apply_force(up * f_susp, p - xf.origin)

		# Tire frame on the ground plane
		var wf := fwd.rotated(up, -steer_angle) if w.front else fwd
		wf = (wf - n * wf.dot(n)).normalized()
		var wr := wf.cross(n).normalized()
		var v_long := pv.dot(wf)
		var v_lat := pv.dot(wr)
		var locked := handbrake and not w.front
		var grip := grip_front if w.front else grip_rear
		if locked:
			grip *= handbrake_grip
		var limit := grip * f_susp

		var f_lat := -v_lat * _cornering
		var f_long := 0.0
		var stop_long := absf(v_long) * wheel_mass / delta  # force that would stop this wheel now
		if locked:
			f_long = -signf(v_long) * minf(stop_long, limit)
		else:
			if w.driven and drive != 0.0:
				var ratio := clampf(forward_speed / max_speed, 0.0, 1.0) if drive > 0.0 \
					else clampf(-forward_speed / max_reverse_speed, 0.0, 1.0)
				f_long += drive * engine_force / _driven_count * (1.0 - pow(ratio, 3.5))
			if brake_amount > 0.0:
				f_long -= signf(v_long) * minf(stop_long, brake_force / wheels.size() * brake_amount)
			if drive == 0.0:
				# Rolling resistance and engine braking; holds the car when stopped.
				f_long -= signf(v_long) * minf(stop_long, 260.0 + absf(v_long) * 18.0)
		var f := Vector2(f_long, f_lat)
		if f.length() > limit:
			f = f.normalized() * limit
		var h := (com - p).dot(up) * anti_roll_lift
		apply_force(wf * f.x + wr * f.y, p + up * h - xf.origin)

	if grounded_wheels > 0:
		apply_central_force(-up * downforce * speed * speed)
	else:
		# In the air: slowly level the car so jumps land on the wheels.
		apply_torque(up.cross(Vector3.UP) * mass * 3.0 - angular_velocity * mass * 0.4)
	apply_central_force(-linear_velocity * speed * drag)
	_update_visuals(delta)


func _update_visuals(delta: float) -> void:
	for w in wheels:
		if w.pivot == null:
			continue
		var drop := clampf(w.hit_dist - wheel_radius, 0.0, rest_length)
		w.pivot.position = Vector3(w.mount.x, w.mount.y - drop, w.mount.z)
		if w.front:
			w.pivot.rotation.y = -steer_angle
		var roll_speed := forward_speed if not (handbrake and not w.front) else 0.0
		w.spin = fmod(w.spin - roll_speed / wheel_radius * delta, TAU)
		w.spin_node.rotation.x = w.spin
	var b := 1.0 if braking or (handbrake and absf(forward_speed) > 1.0) else 0.0
	if body_mesh != null and b != _brake_shown:
		_brake_shown = b
		body_mesh.set_instance_shader_parameter("brake", b)
