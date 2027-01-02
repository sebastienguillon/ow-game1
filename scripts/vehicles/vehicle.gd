class_name Vehicle
extends RigidBody3D
## Arcade raycast car.
##
## Each wheel is a ray. A spring-damper holds the body up, and tire forces are
## applied at the contact point. A tire pulls harder the more it is turned away
## from where it rolls, up to its best angle (`slip`); beyond, it slides and holds
## a little less (`hold`). Where the weight lies, which axle pulls and how much of
## the grip it may take decide whether a car pushes wide or swings its tail out.
## Whoever drives writes the inputs each physics tick: Game for the player, or
## an AIDriver.
##
## This is the expensive kind of car (about 60 us per tick), so only the ones near
## the player are Vehicles; see TrafficManager. Wheels are numbered front left,
## front right, rear left, rear right, and their state lives in packed arrays.

const WHEELS := 4
const OVERSTEP := 1.2           ## At full lock the front tires go this far past their best angle: the car pushes wide and one hears it.
const REAR_SLIP := 0.85         ## The rear tires answer sooner than the front ones, or no car would run straight.
const SLOWEST := 4.0            ## Below this speed (m/s) a tire's angle means little: it only resists going sideways.
enum Lamps { AUTO, ON, OFF }    ## Where the switch of the lamps stands: they come on by themselves in the dark, or always, or never.
const SWITCHED := 0.0625        ## Added to the state of the lamps for ON, and twice for OFF (car.gdshader).
const DARK := 0.35              ## From here on (TimeOfDay.night) the lamps of the player's car light up the street.
const HIRED := 2.0              ## Added when a taxi has a passenger.
const ON_CALL := 4.0            ## Added while the beacons of a fire engine turn.
const RISE_STEPS := 60          ## Headlamps that rise do so in this many steps, each of which adds LIFTED (car.gdshader).
const LIFTED := 8.0
const RISE_TIME := 1.1          ## s
const LAMPS_UP := 0.31          ## How dark it is when they rise (TimeOfDay.night). Those of cars on rails do so in the shader (RISE_AT).
const LINGER := 4.0             ## They stay up for so long without anybody at the wheel (s): the next driver may already be getting in.
const STEER_AI := 3.0           ## Drivers of the traffic turn the wheel this fast in every car (rad/s): the bus's lanes were chosen for it.
const CATCH := 0.8              ## Share of a slide that the front wheels follow by themselves, as those of a real car do.

# Tuning (VehicleFactory fills these in).
var preset := ""
var engine_force := 7000.0      ## Pull from a standstill (N)...
var power := 90000.0            ## ...until the engine runs out of power (W).
var max_speed := 48.0           ## Where the air takes all of that power (m/s).
var max_reverse_speed := 12.0
var brake_force := 9500.0
var max_steer := deg_to_rad(36.0)
var steer_speed := 2.4          ## How fast the wheels turn (rad/s): the driver's arms, the steering's gearing and power assistance.
var front_weight := 0.55        ## Share of the weight on the front axle.
var slip := 0.12                ## Angle at which the front tires hold best (rad). Small: sharp. Large: vague and slow to answer.
var hold := 0.92                ## Share of the grip left once a tire slides.
var traction := 0.7             ## Share of the grip that the engine may take from the driven wheels. Near 1, the gas swings the tail out.
var grip_front := 1.4
var grip_rear := 1.35
var handbrake_grip := 0.45
var sag := 0.09                 ## How far the springs give under the car's own weight (m).
var damping_ratio := 0.45       ## 1 = no bouncing at all.
var rest_length := 0.3
var wheel_radius := 0.33
var wheel_radius_rear := 0.0    ## Rear wheel radius when staggered (0.0 means same as wheel_radius).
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
var rear: RearSection = null    ## Where the part behind the joint of an articulated bus is...
var rear_view: RearView = null  ## ...and what one sees of it.
var body_mesh: MeshInstance3D
var mid_mesh: MeshInstance3D    ## Mid-detail mesh with transparent glass drawn between 36 m and 68 m.
var far_mesh: MeshInstance3D    ## Light mesh drawn beyond 68 m.
var shadow_mesh: MeshInstance3D ## What casts the shadow close by: the lightest version.
var paint := Color.WHITE
var door: CarDoor = null        ## The front door that is open.
var occupant: MeshInstance3D    ## Whoever sits at the wheel.
var passenger: MeshInstance3D   ## Only taxis have one, on the back seat.
var hired := false              ## A taxi with a passenger: the lamp of the fare is lit instead of the sign.
var pops_up := false            ## Its headlamps rise at night...
var rise := 0.0                 ## ...and this is how far they are up (0 to 1).
var on_call := false            ## A fire engine with its beacons and its two-tone horn on.
var lamp_switch := Lamps.AUTO   ## Only the player turns it. It stays with the car until somebody else drives it.
var occupied := false           ## The player is driving.
var claimed := false            ## The player is getting in or out: nobody may put the car away.
var changing := false:          ## The same, as long as a BoardingAct draws whoever would sit at the wheel.
	set(value):
		changing = value
		_show_driver()
var driver_look := 0            ## Who drives it in the traffic (see Wardrobe).
var animate_wheels := true      ## Off for traffic too far away for it to show.
var flight: Flight = null       ## Only while the car flies (see fly).
var below := false              ## The player drives it in a tunnel of the métro.
var stored := false             ## It was left in one that isn't there now (RailTunnel),
var tunnel_at := -1.0           ## and this is its place along the line (m). -1 if it stands in none.

# For the sounds (see CarSounds).
var drivetrain: Drivetrain = null       ## Only while the player drives: its shifts are felt.
var heard := false                      ## Whether to work out `knock`.
var knock := 0.0                        ## Biggest change of speed from hitting something, since last read (m/s).
var thump := 0.0                        ## How far the suspension went past its stop, since last read (m).
var slide := 0.0                        ## How much the tires slide, 0..1.
var tires: TireFeedback                  ## Only for the player, after a tick on the road.
var _driven_count := 2
var _axle_mass := PackedFloat32Array([250.0, 250.0])        ## What one wheel carries, front and rear (kg).
var _brake_shown := -1.0
var _still_time := 0.0
var _left_time := 0.0           ## How long nobody has been at the wheel (s), for the headlamps.
var _expected := Vector3.INF    ## Velocity at the next tick, if the car hits nothing.
var _at_stop := false
var _dropped := false           ## Falling after a flight.
var tread_speed := Vector4.ZERO    ## Signed tread speeds for the four wheel meshes (m/s).
var _gravity: float = ProjectSettings.get_setting("physics/3d/default_gravity")

static var ray: PhysicsRayQueryParameters3D     ## Hits the world only. Shared, to save memory: set both ends before every use.


## One sample per tick, shared by the engine sound, tire squeal and F3. Wheel order is FL, FR, RL, RR.
class TireFeedback:
	var road := Vector4.ZERO       ## Speeds at the contact along and across each wheel (m/s).
	var lateral := Vector4.ZERO
	var grip := -Vector4.ONE       ## Fraction of available force used, or -1 without load.
	var brake := 0.0               ## Sliding speeds summed over the tires, for mixing the squeal.
	var corner := 0.0
	var power := 0.0

	func clear() -> void:
		road = Vector4.ZERO
		lateral = Vector4.ZERO
		grip = -Vector4.ONE
		brake = 0.0
		corner = 0.0
		power = 0.0


## Excess tread speed averaged over the driven wheels. A tight turn alone cannot raise the revs.
func wheelspin_speed() -> float:
	return tires.power / _driven_count if tires != null else 0.0


## Call once the tuning, the shapes and the wheels are set.
func finalize() -> void:
	_driven_count = maxi((2 if front_drive else 0) + (2 if rear_drive else 0), 1)
	_axle_mass[0] = mass * front_weight * 0.5
	_axle_mass[1] = mass * (1.0 - front_weight) * 0.5
	drag = power / (max_speed * max_speed * max_speed)
	downforce = mass * 0.001
	# Godot's own air resistance would slow a bus as much as a sports car.
	linear_damp_mode = DAMP_MODE_REPLACE
	linear_damp = 0.0
	if wheel_radius_rear <= 0.0:
		wheel_radius_rear = wheel_radius
	wheel_dist.resize(WHEELS)
	for i in WHEELS:
		wheel_dist[i] = ride_height + (0.0 if i < 2 else wheel_radius_rear - wheel_radius)
	wheel_spin.resize(WHEELS)
	if ray == null:
		ray = PhysicsRayQueryParameters3D.new()
		ray.collision_mask = Layers.WORLD


## Full lock at the present speed: what the tightest corner takes that the front tires can hold, and a little more.
func current_steer_lock() -> float:
	return minf(max_steer, wheelbase * grip_front * _gravity / maxf(forward_speed * forward_speed, 1.0) + slip * OVERSTEP)


## Angle in degrees between the car's heading and the motion of the rear axle, for forward handling tests.
func rear_slip_angle() -> float:
	var b := global_basis
	var rear := linear_velocity + angular_velocity.cross(b.z * (wheelbase * front_weight))
	return rad_to_deg(atan2(absf(rear.dot(b.x)), maxf(-rear.dot(b.z), 0.1)))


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
	tread_speed = Vector4.ZERO
	tires = null
	slide = 0.0
	_expected = Vector3.INF
	wheel_dist.fill(ride_height)
	if rear != null:
		rear.straighten(on_road())
		rear_view.settle(self, on_road())
	reset_physics_interpolation()


## Its place on the road, under its middle.
func on_road() -> Transform3D:
	var xf := global_transform
	return Transform3D(xf.basis, xf.origin - xf.basis.y * ride_height)


## Puts a stuck car back on its wheels where it is.
func reset_upright() -> void:
	var p := global_position
	ray.from = p + Vector3.UP * 0.5
	ray.to = p + Vector3.DOWN * 5.0
	var hit := get_world_3d().direct_space_state.intersect_ray(ray)
	if not hit.is_empty():
		p.y = (hit["position"] as Vector3).y + ride_height + 0.4      # on a bridge or in a tunnel the ground is another street
	else:
		var ground := City.ground_height(p.x, p.z)
		p.y = maxf(ground, 0.0) + ride_height + 0.4 if ground < p.y + 3.0 else p.y + 0.4
	place(p, heading())


## A parked car nobody touches: solid, but without any work for the processor.
func stand_still(on: bool) -> void:
	disable_mode = CollisionObject3D.DISABLE_MODE_MAKE_STATIC if on else CollisionObject3D.DISABLE_MODE_REMOVE
	process_mode = Node.PROCESS_MODE_DISABLED if on else Node.PROCESS_MODE_INHERIT
	if on:
		_update_visuals(0.0)      # nothing else will: the wheels and the driver would be those of its last trip


## Lifts the car off the road, or gives it back to its wheels: high up, it falls.
func fly(on: bool) -> void:
	if on == (flight != null):
		return
	flight = Flight.new(self) if on else null
	_dropped = not on
	gravity_scale = 0.0 if on else 1.0
	grounded_wheels = 0
	tires = null
	slide = 0.0
	braking = false
	reversing = false
	sleeping = false


## Back to a neutral state, for reuse.
func reset_inputs(parked := false) -> void:
	fly(false)
	tires = null
	slide = 0.0
	throttle = 0.0
	brake_input = 0.0
	steer_input = 0.0
	handbrake = parked
	below = false
	braking = false
	reversing = false
	drivetrain = null
	heard = false


func set_paint(c: Color) -> void:
	paint = c
	_brake_shown = -1.0
	refresh_lights()
	if VehicleFactory.preset_of(preset).get("painted_hubs", false):
		# Wheel covers with body-coloured centres.
		for axle in wheel_nodes:
			var rim := axle.get_node("Rim") as MeshInstance3D
			rim.set_instance_shader_parameter("look", Vector4(c.r, c.g, c.b, 0.0))


## Distance from `p` to the car's body box (0 inside).
func distance_to_body(p: Vector3) -> float:
	var local := global_transform.affine_inverse() * p
	var away := local.distance_to(local.clamp(-half_extents, half_extents))
	if rear != null:
		local = rear_frame().affine_inverse() * p
		away = minf(away, local.distance_to(local.clamp(-rear_half(), rear_half())))
	return away


## The rear section's middle, as high as this vehicle's own...
func rear_frame() -> Transform3D:
	var xf := rear.place
	return Transform3D(xf.basis, xf.origin - xf.basis.z * rear.middle + xf.basis.y * ride_height)


## ...and half its size.
func rear_half() -> Vector3:
	return Vector3(rear.half_width, half_extents.y, rear.half_length)


## Whether a box on the road and this vehicle, grown by `along` and `beside`, overlap.
func overlaps(at: Vector3, way: Vector3, hl: float, hw: float, along := 0.0, beside := 0.0) -> bool:
	if TrafficManager._boxes_overlap(at, way, hl, hw, global_position, heading(), half_extents.z + along, half_extents.x + beside):
		return true
	return rear != null and TrafficManager._boxes_overlap(at, way, hl, hw, rear.pos, rear.fwd, rear.half_length + along, rear.half_width + beside)


## How far any part of it is from its middle, at most (m).
func furthest() -> float:
	return half_extents.z if rear == null else half_extents.z + rear.trail


func _physics_process(delta: float) -> void:
	# A parked car sleeps: no rays, no forces, until something hits it or drives it.
	var parked := handbrake and throttle == 0.0 and brake_input == 0.0
	if sleeping:
		if parked and _still_time > 0.5:
			return
		sleeping = false
	if flight != null:
		_hear_knocks()
		flight.step(delta)
		_expected = linear_velocity
		if rear != null:
			rear_view.pull(self, on_road(), delta)
		_update_visuals(delta)
		return
	if _dropped:
		var before := linear_velocity.y
		Flight.fall(self, delta)
		_expected.y += linear_velocity.y - before
	_simulate(delta)
	_dropped = _dropped and grounded_wheels == 0
	if parked and grounded_wheels == WHEELS and linear_velocity.length_squared() < 0.01:
		_still_time += delta
		if _still_time > 0.5:
			sleeping = true
	else:
		_still_time = 0.0


## Whatever changed the car's speed since the last tick, other than its own forces, was a blow.
func _hear_knocks() -> void:
	if heard and _expected.x != INF:
		knock = maxf(knock, linear_velocity.distance_to(_expected))


## How fast the car was before whatever it has hit since its last tick. Ask before its next one (see PhoneBooths).
func speed_before() -> Vector3:
	return linear_velocity if _expected.x == INF else _expected


func _simulate(delta: float) -> void:
	var xf := global_transform
	var up := xf.basis.y
	var fwd := -xf.basis.z
	var com := xf * center_of_mass
	var vel := linear_velocity
	var spin := angular_velocity
	var speed := vel.length()
	forward_speed = vel.dot(fwd)
	_hear_knocks()

	# Steering: less lock at speed; the wheel returns faster than it turns in. When the tail comes round, the wheels turn into the slide.
	var target := clampf(steer_input, -1.0, 1.0) * current_steer_lock()
	var rear_slip := slip * REAR_SLIP
	if forward_speed > SLOWEST and not handbrake:
		var sideways := vel.dot(xf.basis.x) + spin.dot(up) * wheelbase * front_weight
		var tail := atan2(sideways, forward_speed)
		if absf(tail) > rear_slip:
			target = clampf(target + (tail - signf(tail) * rear_slip) * CATCH, -max_steer, max_steer)
	var turn_rate := steer_speed if controller == null else STEER_AI
	steer_angle = move_toward(steer_angle, target, turn_rate * (1.0 if absf(target) > absf(steer_angle) else 1.7) * delta)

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
		var pull := minf(engine_force, power / maxf(forward_speed, 1.0)) if drive > 0.0 \
			else engine_force * (1.0 - pow(clampf(-forward_speed / max_reverse_speed, 0.0, 1.0), 3.5))
		engine = drive * pull / _driven_count
		if drivetrain != null:
			engine *= drivetrain.pull
	# The front brakes do more than their share of the weight, so that the rear wheels never lock first.
	var front_brakes := minf(front_weight + 0.06, 0.9) * 0.5 * brake_force * brake_amount
	var rear_brakes := 0.5 * brake_force * brake_amount - front_brakes
	# Ease into static grip over the last half metre per second of a stop.
	var holding := 1.0 - smoothstep(0.1, 0.5, speed) if brake_amount > 0.0 and speed < 0.5 else 0.0

	var space := get_world_3d().direct_space_state
	var bump := rest_length * 0.85
	var bounce := 2.0 * damping_ratio * sqrt(_gravity / sag)
	var front_fwd := fwd.rotated(up, -steer_angle)
	# Sum everything and apply it once: engine calls cost more than the math.
	var force := Vector3.ZERO
	var torque := Vector3.ZERO
	var on_ground := 0
	var rub := 0.0              # speed of the tire that slides fastest over the road
	var at_stop := false
	# Traffic and unloaded wheels roll at body speed. In flight the wheels run down separately.
	if occupied and not _dropped:
		if tires == null:
			tires = TireFeedback.new()
		else:
			tires.clear()
	else:
		tires = null
	if not _dropped:
		tread_speed = Vector4.ONE * forward_speed
	for i in WHEELS:
		var front := i < 2
		var r := wheel_radius if front else wheel_radius_rear
		var ray_len := rest_length + r
		var mount := xf * wheel_mounts[i]
		ray.from = mount
		ray.to = mount - up * ray_len
		var hit := space.intersect_ray(ray)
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

		var carried := _axle_mass[0 if front else 1]
		var stop_gain := carried / delta     # stopping force of this wheel, per m/s

		# Suspension
		var stiffness := carried * _gravity / sag
		var load := stiffness * compression - bounce * carried * pv.dot(up)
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
		var wf := front_fwd if front else fwd
		wf = (wf - n * wf.dot(n)).normalized()
		var wr := wf.cross(n)
		var v_long := pv.dot(wf)
		var limit := load * (grip_front if front else grip_rear)
		var stop := absf(v_long) * stop_gain
		var v_lat := pv.dot(wr)
		# The angle to where the tire rolls, 1 at its best: the pull grows to there, then falls to `hold`.
		var angle := absf(v_lat) / (maxf(absf(v_long), SLOWEST) * (slip if front else rear_slip))
		var share := angle * (1.5 - 0.5 * angle * angle) if angle < 1.0 else maxf(1.0 - (angle - 1.0) * 0.05, hold)
		var f_lat := -signf(v_lat) * minf(limit * share, absf(v_lat) * stop_gain * 0.9)
		var f_long := 0.0
		var wheelspin := 0.0
		if handbrake and drive == 0.0 and speed < 2.0:
			# Stationary / parked handbrake holds all 4 wheels at full static grip, offsetting slope gravity.
			f_long = clampf(-v_long * stop_gain + carried * _gravity * wf.y, -limit, limit)
			f_lat = clampf(-v_lat * stop_gain + carried * _gravity * wr.y, -limit, limit)
		elif handbrake and not front:
			limit *= handbrake_grip
			f_lat *= handbrake_grip
			f_long = -signf(v_long) * minf(stop, limit)
			if stop > limit:
				rub = maxf(rub, absf(v_long) + absf(v_lat))
		else:
			if front_drive if front else rear_drive:
				f_long = clampf(engine, -limit * traction, limit * traction)
				wheelspin = absf(engine) / limit - 1.0
			var brakes := front_brakes if front else rear_brakes
			if drive == 0.0:
				# Brakes and rolling resistance share a single stopping force.
				var available := brakes + carried * (0.7 + absf(v_long) * 0.06)
				var demand := -v_long * stop_gain
				if holding > 0.0:
					# Hold against gravity and the component of the spring force along the road.
					var hold_force := Vector3.UP * (carried * _gravity) - suspension
					demand += holding * hold_force.dot(wf)
					var across := hold_force.dot(wr) - v_lat * stop_gain
					f_lat = lerpf(f_lat, clampf(across, -limit, limit), holding)
				f_long = clampf(demand, -available, available)
			elif brakes > 0.0:
				f_long -= signf(v_long) * minf(stop, brakes)
		var size := sqrt(f_long * f_long + f_lat * f_lat)
		var skid := 0.0
		var slipping := angle > 1.0 or wheelspin > 0.0 or size > limit
		if slipping:
			# The same excess demand that makes the tire squeal slows its tread under braking or spins it under power.
			if braking:
				skid = -v_long * clampf((absf(f_long) / limit - 1.0) * 2.5, 0.0, 0.6)
			elif drive != 0.0:
				var excess := wheelspin * 12.0 - 2.0
				if tires != null and size > limit and brake_amount == 0.0 and (front or not handbrake):
					# Cornering also takes grip. Count drive force lost to the combined limit beyond 2% of grip.
					var lost := absf(f_long) / limit * (1.0 - limit / size)
					excess = maxf(excess, (lost - 0.02) * 12.0)
				skid = signf(drive) * clampf(excess, 0.0, 4.0)
			rub = maxf(rub, absf(v_lat) + absf(skid))
		if tires != null:
			var locked := handbrake and not front
			tread_speed[i] = 0.0 if locked else v_long + skid
			tires.road[i] = v_long
			tires.lateral[i] = v_lat
			tires.grip[i] = minf(size / limit, 1.0)
			if slipping or locked:
				tires.corner += absf(v_lat)
			if locked:
				tires.brake += absf(v_long)
			elif braking:
				tires.brake += absf(skid)
			else:
				tires.power += absf(skid)
		if size > limit:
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
	_expected = vel + (force / mass + Vector3.DOWN * _gravity) * delta
	apply_central_force(force)
	apply_torque(torque)
	if rear != null:
		rear_view.pull(self, on_road(), delta)
	_update_visuals(delta)


func _update_visuals(delta: float) -> void:
	if animate_wheels:
		for i in WHEELS:
			var front := i < 2
			var r := wheel_radius if front else wheel_radius_rear
			if flight != null:
				tread_speed[i] = move_toward(tread_speed[i], 0.0, 15.0 * delta)
			elif _dropped:
				tread_speed[i] = move_toward(tread_speed[i], forward_speed, 40.0 * delta)
			if front or not handbrake:
				wheel_spin[i] = fmod(wheel_spin[i] - tread_speed[i] * (delta / r), TAU)
			else:
				tread_speed[i] = 0.0      # locked wheels stay still if the car takes off
			var m := wheel_mounts[i]
			m.y -= clampf(wheel_dist[i] - r, 0.0, rest_length)
			var b := Basis(Vector3.RIGHT, wheel_spin[i])
			if front and steer_angle != 0.0:
				b = Basis(Vector3.UP, -steer_angle) * b
			wheel_nodes[i].transform = Transform3D(b, m)
	_show_driver()
	if passenger != null:
		passenger.visible = hired
	if pops_up:
		_move_lamps(delta)
	refresh_lights()


## Raises or lowers the headlamps by what `delta` allows, all the way if it is 0.
func _move_lamps(delta: float) -> void:
	if occupied or controller != null:
		_left_time = 0.0
	elif delta == 0.0:
		_left_time = LINGER
	else:
		_left_time += delta
	var wanted := lamp_switch == Lamps.ON or (lamp_switch == Lamps.AUTO and (below or Look.night_now() > (LAMPS_UP if rise < 0.5 else LAMPS_UP - 0.04)))
	var to := 1.0 if wanted and _left_time < LINGER and (rise > 0.0 or _left_time == 0.0) else 0.0
	rise = to if delta == 0.0 else move_toward(rise, to, delta / RISE_TIME)


## Whether the lamps of a car that somebody drives shine.
func lamps_lit() -> bool:
	return lamp_switch == Lamps.ON or (lamp_switch == Lamps.AUTO and (below or Look.night_now() > DARK))


## Turns the switch to its next position. The first turn always changes what one sees: off at night, on by day. Then come the other one, and the lamps that see to themselves.
func turn_lamp_switch() -> void:
	var first := Lamps.OFF if below or Look.night_now() > DARK else Lamps.ON
	if lamp_switch == Lamps.AUTO:
		lamp_switch = first
	elif lamp_switch == first:
		lamp_switch = Lamps.ON if first == Lamps.OFF else Lamps.OFF
	else:
		lamp_switch = Lamps.AUTO


## For a car that comes from the rails, where its headlamps are up or not: nobody may see them move.
func settle_lamps() -> void:
	if pops_up:
		_move_lamps(0.0)


func _show_driver() -> void:
	if occupant != null:
		occupant.visible = (occupied or controller != null) and not changing


## Puts somebody with that look at the wheel.
func seat(look: int) -> void:
	occupant.mesh = Look.seated_mesh(Wardrobe.model_of(look), VehicleFactory.preset_of(preset).get("recline", 0.0))
	Person.dye(occupant, look)


## Updates headlamp/taillamp shader state immediately (0.0 = parked/off, 0.5 = running, 1.0 = braking, SWITCHED more once or twice if the player has turned the switch, HIRED more with a passenger,
## ON_CALL more while the beacons turn, and LIFTED more for every step that its headlamps have risen).
func refresh_lights() -> void:
	var active := occupied or controller != null
	var is_braking := active and (braking or (handbrake and absf(forward_speed) > 1.0))
	var lit := 1.0 if is_braking else (0.5 if active else 0.0)
	if active:
		lit += SWITCHED * (Lamps.ON if below and lamp_switch == Lamps.AUTO else lamp_switch)      # the shader knows only how dark it is in the street
	if hired:
		lit += HIRED
	if on_call:
		lit += ON_CALL
	if rise > 0.0:
		lit += LIFTED * roundf(rise * RISE_STEPS)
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
	if pops_up:
		shadow_mesh.set_instance_shader_parameter("look", look)
	if rear_view != null:
		rear_view.set_look(look)
	if door != null:
		door.refresh_paint()
