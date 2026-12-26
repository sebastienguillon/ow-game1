class_name Vehicle
extends RigidBody3D
## Arcade raycast car.
##
## Each wheel is a ray. A spring-damper holds the body up, and tire forces are
## applied at the contact point. Grip saturates at mu x load, so the car slides
## when asked too much (drifts with the handbrake) but stays easy to catch.
## Whoever drives writes the inputs each physics tick: Game for the player, or
## an AIDriver.
##
## This is the expensive kind of car (about 60 us per tick), so only the ones near
## the player are Vehicles; see TrafficManager. Wheels are numbered front left,
## front right, rear left, rear right, and their state lives in packed arrays.

const WHEELS := 4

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
var ride_height := 0.54         ## Height of the origin above the road, at rest.
var half_extents := Vector3(0.92, 0.6, 2.3)
var front_drive := false
var rear_drive := true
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
var wheel_mounts := PackedVector3Array()    ## Suspension tops, local space.
var wheel_dist := PackedFloat32Array()      ## Mount to contact point.
var wheel_spin := PackedFloat32Array()
var wheel_nodes: Array[Node3D] = []
var steer_angle := 0.0
var forward_speed := 0.0
var grounded_wheels := 0
var braking := false
var reversing := false
var controller: AIDriver = null
var body_mesh: MeshInstance3D
var mid_mesh: MeshInstance3D    ## Mid-detail mesh with transparent glass drawn between 36 m and 68 m.
var far_mesh: MeshInstance3D    ## Light mesh drawn beyond 68 m.
var paint := Color.WHITE
var occupant: MeshInstance3D    ## Whoever sits at the wheel.
var occupied := false           ## The player is driving.
var animate_wheels := true      ## Off for traffic too far away for it to show.

# For the sounds (see CarSounds).
var drivetrain: Drivetrain = null       ## Only while the player drives: its shifts are felt.
var heard := false                      ## Whether to work out `knock`.
var knock := 0.0                        ## Biggest change of speed from hitting something, since last read (m/s).
var thump := 0.0                        ## How far the suspension went past its stop, since last read (m).
var slide := 0.0                        ## How much the tires slide, 0..1.
var _driven_count := 2
var _cornering := 10000.0
var _brake_shown := -1.0
var _still_time := 0.0
var _expected := Vector3.INF    ## Velocity at the next tick, if the car hits nothing.
var _at_stop := false
var _gravity: float = ProjectSettings.get_setting("physics/3d/default_gravity")
var _air: float = ProjectSettings.get_setting("physics/3d/default_linear_damp")

static var _ray: PhysicsRayQueryParameters3D


## Call once the tuning and wheels are set.
func finalize() -> void:
	_driven_count = maxi((2 if front_drive else 0) + (2 if rear_drive else 0), 1)
	_cornering = mass / WHEELS * 30.0
	drag = engine_force * 0.12 / (max_speed * max_speed)
	wheel_dist.resize(WHEELS)
	wheel_dist.fill(ride_height)
	wheel_spin.resize(WHEELS)
	if _ray == null:
		_ray = PhysicsRayQueryParameters3D.new()
		_ray.collision_mask = Layers.WORLD


func current_steer_lock() -> float:
	return lerpf(max_steer, min_steer, clampf(absf(forward_speed) / steer_falloff_speed, 0.0, 1.0))


func is_flipped() -> bool:
	return global_transform.basis.y.y < 0.3


func heading() -> Vector3:
	var f := -global_transform.basis.z
	f.y = 0.0
	return f.normalized() if f.length_squared() > 1e-6 else Vector3.FORWARD


## Teleports the car, upright, facing `dir`.
func place(pos: Vector3, dir: Vector3) -> void:
	dir.y = 0.0
	sleeping = false
	global_transform = Transform3D(Basis.looking_at(dir.normalized(), Vector3.UP), pos)
	linear_velocity = Vector3.ZERO
	angular_velocity = Vector3.ZERO
	steer_angle = 0.0
	forward_speed = 0.0
	_expected = Vector3.INF
	wheel_dist.fill(ride_height)
	reset_physics_interpolation()


## Puts a stuck car back on its wheels where it is.
func reset_upright() -> void:
	var p := global_position
	p.y = maxf(City.ground_height(p.x, p.z), 0.0) + ride_height + 0.4
	place(p, heading())


## A parked car nobody touches: solid, but without any work for the processor.
func stand_still(on: bool) -> void:
	disable_mode = CollisionObject3D.DISABLE_MODE_MAKE_STATIC if on else CollisionObject3D.DISABLE_MODE_REMOVE
	process_mode = Node.PROCESS_MODE_DISABLED if on else Node.PROCESS_MODE_INHERIT
	if on:
		_update_visuals(0.0)      # nothing else will: the wheels and the driver would be those of its last trip


## Back to a neutral state, for reuse.
func reset_inputs(parked := false) -> void:
	throttle = 0.0
	brake_input = 0.0
	steer_input = 0.0
	handbrake = parked
	braking = false
	reversing = false
	drivetrain = null
	heard = false


func set_paint(c: Color) -> void:
	paint = c
	_brake_shown = -1.0
	refresh_lights()
	if preset == "w123":
		# The steel wheel covers have body-coloured centres.
		for axle in wheel_nodes:
			var rim := axle.get_node("Rim") as MeshInstance3D
			rim.set_instance_shader_parameter("look", Vector4(c.r, c.g, c.b, 0.0))


## Distance from `p` to the car's body box (0 inside).
func distance_to_body(p: Vector3) -> float:
	var local := global_transform.affine_inverse() * p
	return local.distance_to(local.clamp(-half_extents, half_extents))


func _physics_process(delta: float) -> void:
	# A parked car sleeps: no rays, no forces, until something hits it or drives it.
	var parked := handbrake and throttle == 0.0 and brake_input == 0.0
	if sleeping:
		if parked and _still_time > 0.5:
			return
		sleeping = false
	_simulate(delta)
	if parked and grounded_wheels == WHEELS and linear_velocity.length_squared() < 0.01:
		_still_time += delta
		if _still_time > 0.5:
			sleeping = true
	else:
		_still_time = 0.0


func _simulate(delta: float) -> void:
	var xf := global_transform
	var up := xf.basis.y
	var fwd := -xf.basis.z
	var com := xf * center_of_mass
	var vel := linear_velocity
	var spin := angular_velocity
	var speed := vel.length()
	forward_speed = vel.dot(fwd)
	if heard and _expected.x != INF:
		knock = maxf(knock, vel.distance_to(_expected))

	# Steering: less lock at speed; the wheel returns faster than it turns in.
	var target := clampf(steer_input, -1.0, 1.0) * current_steer_lock()
	steer_angle = move_toward(steer_angle, target, (3.0 if absf(target) > absf(steer_angle) else 5.0) * delta)

	# Throttle, brake, reverse (holding brake at a stop reverses).
	var drive := 0.0
	var brake_amount := 0.0
	if throttle > 0.01:
		if forward_speed < -1.0:
			brake_amount = throttle
		else:
			drive = throttle
	if brake_input > 0.01:
		if brake_reverses and drive == 0.0 and forward_speed <= 1.0:
			drive = -brake_input
		else:
			brake_amount = maxf(brake_amount, brake_input)
	braking = brake_amount > 0.05
	reversing = drive < 0.0

	var engine := 0.0
	if drive != 0.0:
		var ratio := clampf(forward_speed / max_speed, 0.0, 1.0) if drive > 0.0 \
			else clampf(-forward_speed / max_reverse_speed, 0.0, 1.0)
		engine = drive * engine_force / _driven_count * (1.0 - pow(ratio, 3.5))
		if drivetrain != null:
			engine *= drivetrain.pull
	var brakes := brake_force / WHEELS * brake_amount

	var space := get_world_3d().direct_space_state
	var ray_len := rest_length + wheel_radius
	var down := up * -ray_len
	var stop_gain := mass / WHEELS / delta     # stopping force of one wheel, per m/s
	var bump := rest_length * 0.85
	var front_fwd := fwd.rotated(up, -steer_angle)
	# Sum everything and apply it once: engine calls cost more than the math.
	var force := Vector3.ZERO
	var torque := Vector3.ZERO
	var on_ground := 0
	var rub := 0.0              # speed of the tire that slides fastest over the road
	var at_stop := false
	for i in WHEELS:
		var mount := xf * wheel_mounts[i]
		_ray.from = mount
		_ray.to = mount + down
		var hit := space.intersect_ray(_ray)
		if hit.is_empty():
			wheel_dist[i] = ray_len
			continue
		on_ground += 1
		var p: Vector3 = hit["position"]
		var n: Vector3 = hit["normal"]
		var dist := mount.distance_to(p)
		wheel_dist[i] = dist
		var compression := ray_len - dist
		var arm := p - com
		var pv := vel + spin.cross(arm)

		# Suspension
		var load := stiffness * compression - damping * pv.dot(up)
		if compression > bump:
			load += stiffness * 4.0 * (compression - bump)  # bump stop
			at_stop = true
			if not _at_stop:
				thump = maxf(thump, compression - bump)
		if load <= 0.0:
			continue
		var suspension := up * load
		force += suspension
		torque += arm.cross(suspension)

		# Tire frame on the ground plane
		var front := i < 2
		var wf := front_fwd if front else fwd
		wf = (wf - n * wf.dot(n)).normalized()
		var wr := wf.cross(n)
		var v_long := pv.dot(wf)
		var limit := load * (grip_front if front else grip_rear)
		var stop := absf(v_long) * stop_gain
		var v_lat := pv.dot(wr)
		var f_lat := -v_lat * _cornering
		var f_long := 0.0
		if handbrake and drive == 0.0 and speed < 2.0:
			# Stationary / parked handbrake holds all 4 wheels at full static grip, offsetting slope gravity.
			var w_mass := mass / WHEELS
			f_long = clampf(-v_long * stop_gain + w_mass * _gravity * wf.y, -limit, limit)
			f_lat = clampf(-v_lat * stop_gain + w_mass * _gravity * wr.y, -limit, limit)
		elif handbrake and not front:
			limit *= handbrake_grip
			f_long = -signf(v_long) * minf(stop, limit)
			if stop > limit:
				rub = maxf(rub, absf(v_long) + absf(v_lat))
		else:
			if front_drive if front else rear_drive:
				f_long = engine
			if brakes > 0.0:
				f_long -= signf(v_long) * minf(stop, brakes)
			if drive == 0.0:
				# Rolling resistance and engine braking; holds the car when stopped.
				f_long -= signf(v_long) * minf(stop, 260.0 + absf(v_long) * 18.0)
		var size := sqrt(f_long * f_long + f_lat * f_lat)
		if size > limit:
			# Too much brake locks the wheel; too much engine only makes it spin a little.
			var excess := absf(f_long) / limit - 1.0
			rub = maxf(rub, absf(v_lat) + (absf(v_long) * clampf(excess * 2.5, 0.0, 0.6) if braking else clampf(excess * 12.0 - 2.0, 0.0, 4.0)))
			f_long *= limit / size
			f_lat *= limit / size
		var tire := wf * f_long + wr * f_lat
		force += tire
		torque += (arm - up * (arm.dot(up) * anti_roll_lift)).cross(tire)
	grounded_wheels = on_ground
	slide = clampf((rub - 0.8) / 7.0, 0.0, 1.0)
	_at_stop = at_stop

	if on_ground > 0:
		force -= up * (downforce * speed * speed)
	else:
		# In the air: slowly level the car so jumps land on the wheels.
		torque += up.cross(Vector3.UP) * (mass * 3.0) - spin * (mass * 0.4)
	force -= vel * (speed * drag)
	_expected = (vel + (force / mass + Vector3.DOWN * _gravity) * delta) * (1.0 - _air * delta)
	apply_central_force(force)
	apply_torque(torque)
	_update_visuals(delta)


func _update_visuals(delta: float) -> void:
	if animate_wheels:
		var roll := forward_speed / wheel_radius * delta
		for i in WHEELS:
			var front := i < 2
			if front or not handbrake:
				wheel_spin[i] = fmod(wheel_spin[i] - roll, TAU)
			var m := wheel_mounts[i]
			m.y -= clampf(wheel_dist[i] - wheel_radius, 0.0, rest_length)
			var b := Basis(Vector3.RIGHT, wheel_spin[i])
			if front and steer_angle != 0.0:
				b = Basis(Vector3.UP, -steer_angle) * b
			wheel_nodes[i].transform = Transform3D(b, m)
	if occupant != null:
		occupant.visible = occupied or controller != null
	refresh_lights()


## Updates headlamp/taillamp shader state immediately (0.0 = parked/off, 0.5 = running, 1.0 = braking).
func refresh_lights() -> void:
	var active := occupied or controller != null
	var is_braking := active and (braking or (handbrake and absf(forward_speed) > 1.0))
	var lit := 1.0 if is_braking else (0.5 if active else 0.0)
	if lit != _brake_shown:
		_show_look(lit)


## Sends the paint and the lamp state to the graphics card.
func _show_look(lit: float) -> void:
	_brake_shown = lit
	var look := Vector4(paint.r, paint.g, paint.b, lit)
	body_mesh.set_instance_shader_parameter("look", look)
	if mid_mesh != null:
		mid_mesh.set_instance_shader_parameter("look", look)
	if far_mesh != null:
		far_mesh.set_instance_shader_parameter("look", look)
