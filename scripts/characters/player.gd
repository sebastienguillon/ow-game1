class_name Player
extends CharacterBody3D
## The player on foot.
##
## The capsule floats FEET_GAP above the ground and a ray keeps the feet on the
## surface, so curbs and small steps need no special handling. Cars do not
## collide with the player; running into a parked or slow car stops the player
## abruptly with a braced recoil, while only a fast-moving vehicle driving into
## the player (or bailing out at high speed) knocks them down.

signal bumped(at: Vector3, strength: float, on_vehicle: bool)

const FEET_GAP := 0.45
const KNOCKDOWN_CAR_SPEED := 7.0    ## Car must move at least ~25 km/h to knock the player down.
const KNOCKDOWN_CLOSING := 7.0      ## Minimum horizontal closing impact speed for a knockdown (m/s).
const KNOCKDOWN_CAR_TOWARD := 4.5   ## Minimum component of car velocity aimed into the player (m/s).
const BUMP_MIN_SPEED := 3.4         ## Running impact speed into a car/wall that triggers a braced stop (m/s).
const NUDGE_CAR_SPEED := 1.4        ## Slow rolling car speed that shoves the player on their feet (m/s).

var walk_speed := 1.9
var run_speed := 4.6
var sprint_speed := 7.6      ## Reached by running on.
var sprint_build_up := 1.5   ## From running to sprinting (m/s per second).
var jump_speed := 5.4
var gravity := 20.0
var guide := Vector3.INF  ## Somewhere to go by themselves, such as the door of a car (Boarding)...
var guide_speed := 0.0    ## ...and how fast.
var camera_yaw := 0.0     ## Set by Game from the camera, so "forward" is where you look.
var grounded := true
var stun := 0.0           ## Full knockdown recovery timer (s).
var recoil := 0.0         ## Brief braced-stop / stumble timer without falling (s).
var visual: Person
var _heading := 0.0
var _run := 0.0           ## Running speed of the moment; 0 when walking.
var _bump_cooldown := 0.0
var _ignore_vehicle: Vehicle = null
var _ignore_timer := 0.0
var _floor_vehicle: Vehicle = null
var _area: Area3D
var _ray := PhysicsRayQueryParameters3D.new()


func _ready() -> void:
	collision_layer = Layers.PLAYER
	collision_mask = Layers.WORLD | Layers.VEHICLES | Layers.LOOSE
	motion_mode = CharacterBody3D.MOTION_MODE_FLOATING
	var cs := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.32
	cap.height = 1.3
	cs.shape = cap
	cs.position.y = FEET_GAP + 0.65
	add_child(cs)
	visual = Person.create("man_jacket")
	visual.name = "Visual"
	add_child(visual)
	_area = Area3D.new()
	_area.collision_layer = 0
	_area.collision_mask = Layers.VEHICLES
	_area.monitorable = false
	var acs := CollisionShape3D.new()
	var acap := CapsuleShape3D.new()
	acap.radius = 0.42
	acap.height = 1.45
	acs.shape = acap
	acs.position.y = FEET_GAP + 0.65
	_area.add_child(acs)
	add_child(_area)
	_ray.collision_mask = Layers.WORLD | Layers.VEHICLES | Layers.LOOSE
	_ray.exclude = [get_rid()]


func teleport(p: Vector3) -> void:
	global_position = p
	velocity = Vector3.ZERO
	grounded = true
	stun = 0.0
	recoil = 0.0
	_run = 0.0
	_floor_vehicle = null
	reset_physics_interpolation()


## Aligns the visual facing direction immediately (e.g. when stepping out of a car).
func set_heading(dir: Vector3) -> void:
	var flat := Vector2(dir.x, dir.z)
	if flat.length_squared() > 1e-4:
		_heading = atan2(-flat.x, -flat.y)
		if visual != null:
			visual.rotation.y = _heading


## Briefly ignores knockdown/nudge from `v` (used right after stepping out of `v`).
func ignore_vehicle(v: Vehicle, duration := 0.7) -> void:
	_ignore_vehicle = v
	_ignore_timer = duration


## Triggers an upright stumble / braced stop (no fall), e.g. stepping out of a rolling car.
func stumble(push_dir: Vector3, strength := 0.7, duration := 0.32) -> void:
	if stun > 0.0:
		return
	recoil = maxf(recoil, duration)
	_run = 0.0
	if visual != null:
		visual.jolt(push_dir, strength)


func _physics_process(delta: float) -> void:
	if _bump_cooldown > 0.0:
		_bump_cooldown -= delta
	if _ignore_timer > 0.0:
		_ignore_timer -= delta
		if _ignore_timer <= 0.0:
			_ignore_vehicle = null
	if recoil > 0.0:
		recoil = maxf(recoil - delta, 0.0)

	var input := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	if stun > 0.0:
		stun = maxf(stun - delta, 0.0)
		input = Vector2.ZERO
	elif recoil > 0.0:
		input = Vector2.ZERO

	var dir := Vector3(input.x, 0.0, input.y).rotated(Vector3.UP, camera_yaw)
	var guided := guide.x != INF and stun <= 0.0 and recoil <= 0.0
	if guided:
		dir = Vector3(guide.x - global_position.x, 0.0, guide.z - global_position.z).normalized()
	var hv := Vector3(velocity.x, 0.0, velocity.z)
	var floor_hv := Vector3.ZERO
	if grounded and _floor_vehicle != null and is_instance_valid(_floor_vehicle) and _floor_vehicle.is_inside_tree():
		var fv := _floor_vehicle.linear_velocity
		floor_hv = Vector3(fv.x, 0.0, fv.z)
	var rel_hv := hv - floor_hv
	if not Input.is_action_pressed("sprint") or rel_hv.length() < walk_speed * 0.5 or recoil > 0.0 or stun > 0.0:
		_run = 0.0
	else:
		_run = maxf(run_speed, move_toward(_run, sprint_speed, sprint_build_up * delta))
	var accel := 18.0 if grounded and stun <= 0.0 else (2.0 if stun > 0.0 else 8.0)
	if recoil > 0.0 and grounded:
		accel = 22.0
	var target_hv := floor_hv + dir * (maxf(_run, walk_speed) if not guided else guide_speed)
	hv = hv.move_toward(target_hv, accel * delta)
	var vy := velocity.y
	var was_grounded := grounded
	var pre_vy := vy
	if grounded and vy <= 0.0:
		vy = 0.0
		if stun <= 0.0 and recoil <= 0.0 and not guided and Input.is_action_just_pressed("jump"):
			vy = jump_speed
			grounded = false
			_floor_vehicle = null
	else:
		vy -= gravity * delta

	var pre_pos := global_position
	var pre_hv := hv
	velocity = Vector3(hv.x, vy, hv.z)
	move_and_slide()
	if get_slide_collision_count() > 0:
		var moved_hv := Vector3(global_position.x - pre_pos.x, 0.0, global_position.z - pre_pos.z) / maxf(delta, 1e-4)
		velocity.x = moved_hv.x
		velocity.z = moved_hv.z
	_handle_slide_bumps(pre_hv, was_grounded, pre_vy)

	# Keep the feet on the ground or on top of a vehicle hood/roof (steps up to FEET_GAP + 0.3).
	_ray.from = global_position + Vector3.UP * (FEET_GAP + 0.3)
	_ray.to = global_position + Vector3.DOWN * (0.35 if grounded else 0.05)
	var hit := get_world_3d().direct_space_state.intersect_ray(_ray)
	if not hit.is_empty() and velocity.y <= 0.0:
		global_position.y = (hit["position"] as Vector3).y
		velocity.y = 0.0
		grounded = true
		_floor_vehicle = hit["collider"] as Vehicle
		if not was_grounded and pre_vy < -3.5 and stun <= 0.0 and visual != null:
			visual.absorb_landing(clampf((-pre_vy - 3.0) / 5.5, 0.3, 1.1))
	else:
		grounded = false
		_floor_vehicle = null

	_check_vehicle_hits()

	var post_hv := Vector3(velocity.x, 0.0, velocity.z)
	var anim_hv := post_hv - floor_hv if _floor_vehicle != null else post_hv
	var flat_speed := anim_hv.length()
	if flat_speed < walk_speed * 0.5:
		_run = 0.0
	if flat_speed > 0.25 and stun <= 0.0 and recoil <= 0.0 and (guided or input.length_squared() > 0.01):
		_heading = lerp_angle(_heading, atan2(-anim_hv.x, -anim_hv.z), 1.0 - exp(-12.0 * delta))
	visual.pose(_heading, stun > 0.4, delta)
	visual.animate(flat_speed if stun <= 0.0 else 0.0, grounded, delta, recoil > 0.0)


## Stops abruptly with a braced recoil (no fall) when running head-on into a car or solid obstacle.
func _handle_slide_bumps(pre_hv: Vector3, was_grounded: bool, pre_vy: float) -> void:
	if stun > 0.0 or _bump_cooldown > 0.0:
		return
	if not was_grounded and pre_vy > 0.5:
		return                          # Rising into a jump onto a hood/ledge: don't bounce backward off the lip.
	var best_speed := 0.0
	var best_normal := Vector3.ZERO
	var best_is_car := false
	for i in get_slide_collision_count():
		var col := get_slide_collision(i)
		var n := col.get_normal()
		if absf(n.y) > 0.35:
			continue                    # Floor, curb, stairs, or car hood/roof — not a frontal wall/bumper.
		var nh := Vector3(n.x, 0.0, n.z)
		if nh.length_squared() < 0.25:
			continue
		nh = nh.normalized()
		var collider := col.get_collider()
		var car := collider as Vehicle
		if car != null and (car == _ignore_vehicle or car == _floor_vehicle):
			continue
		var obs_hv := Vector3(car.linear_velocity.x, 0.0, car.linear_velocity.z) if car != null else Vector3.ZERO
		var into := -(pre_hv - obs_hv).dot(nh)
		if into > best_speed:
			best_speed = into
			best_normal = nh
			best_is_car = car != null
	if best_speed >= BUMP_MIN_SPEED:
		_trigger_bump(best_normal, best_speed, best_is_car)


func _trigger_bump(away_dir: Vector3, impact_speed: float, on_vehicle: bool) -> void:
	var strength := clampf((impact_speed - 2.4) / 5.0, 0.35, 1.2)
	var bounce := clampf(impact_speed * 0.18, 0.65, 1.35)
	velocity.x = away_dir.x * bounce
	velocity.z = away_dir.z * bounce
	_run = 0.0
	recoil = clampf(0.18 + impact_speed * 0.022, 0.22, 0.34)
	_bump_cooldown = 0.45
	if visual != null:
		visual.jolt(away_dir, strength)
	bumped.emit(global_position + Vector3.UP * 1.0, strength, on_vehicle)


## Handles contact with moving vehicles: slow cars shove the player aside on their feet;
## only a genuinely fast vehicle driving directly into the player knocks them down.
func _check_vehicle_hits() -> void:
	if stun > 0.0:
		return
	var bodies := _area.get_overlapping_bodies()
	if bodies.is_empty():
		return
	var chest := global_position + Vector3.UP * 0.9
	for body in bodies:
		var v := body as Vehicle
		if v == null or v == _ignore_vehicle or v == _floor_vehicle:
			continue
		var car_hv := Vector3(v.linear_velocity.x, 0.0, v.linear_velocity.z)
		var car_speed := car_hv.length()
		if car_speed < NUDGE_CAR_SPEED:
			continue                    # Parked or nearly stationary: slide collision handles the braced stop.
		# Ignore vehicles the player is standing on or landing onto from above (hood / roof parkour).
		var frame := v.global_transform
		var half := v.half_extents
		if v.rear != null and v.rear.pos.distance_squared_to(chest) < frame.origin.distance_squared_to(chest):
			frame = v.rear_frame()
			half = v.rear_half()
		var inv := frame.affine_inverse()
		var local_feet := inv * global_position
		var local_chest := inv * chest
		var closest_world := frame * local_chest.clamp(-half, half)
		var push := chest - closest_world
		var push_h := Vector3(push.x, 0.0, push.z)
		if local_feet.y > 0.18 or push.y > push_h.length():
			continue
		var push_dir := push_h.normalized() if push_h.length_squared() > 1e-4 else car_hv / car_speed
		var car_toward := car_hv.dot(push_dir)
		if car_toward < NUDGE_CAR_SPEED:
			continue                    # Car is driving away or parallel alongside the player.
		var rel_h := car_hv - Vector3(velocity.x, 0.0, velocity.z)
		var closing := rel_h.dot(push_dir)
		if car_speed >= KNOCKDOWN_CAR_SPEED and car_toward >= KNOCKDOWN_CAR_TOWARD and closing >= KNOCKDOWN_CLOSING:
			stun = 1.6
			recoil = 0.0
			_run = 0.0
			_floor_vehicle = null
			velocity = car_hv * 0.78 + push_dir * 1.2 + Vector3.UP * (2.6 + minf(closing, 24.0) * 0.1)
			grounded = false
			bumped.emit(chest, 1.4, true)
			return
		# Slow/moderate car contact: shove cleanly aside on feet with a braced stumble (no fall).
		if _bump_cooldown <= 0.0:
			var shove := clampf(car_toward * 0.95, 2.0, 5.0)
			velocity.x = push_dir.x * shove
			velocity.z = push_dir.z * shove
			_run = 0.0
			recoil = clampf(0.22 + car_toward * 0.03, 0.24, 0.38)
			_bump_cooldown = 0.35
			if visual != null:
				visual.jolt(push_dir, clampf(car_toward / 6.0, 0.45, 1.15))
			bumped.emit(chest, clampf(car_toward / 6.0, 0.4, 1.0), true)
			return
