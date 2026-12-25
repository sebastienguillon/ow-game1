class_name PedestrianManager
extends Node3D
## The crowd: people walking around city blocks on the sidewalks near the player,
## sometimes crossing at a crosswalk, running from fast cars, and tumbling when hit.
##
## A pedestrian is not a node. It is an index into the arrays below, and CrowdView draws
## them all in a few batches. People far from the player are updated less often. Only
## someone who has just been hit gets a physics body, borrowed from a small pool.

## Someone starts running from a car, or is hit by one.
signal startled(at: Vector3, woman: bool, hurt: bool)

enum { FREE, WALKING, DOWN }

## Crossings from each block corner (0 NW, 1 NE, 2 SE, 3 SW): [block offset, corner on that block].
const CROSSINGS := [
	[[Vector2i(-1, 0), 1], [Vector2i(0, -1), 3]],
	[[Vector2i(1, 0), 0], [Vector2i(0, -1), 2]],
	[[Vector2i(1, 0), 3], [Vector2i(0, 1), 1]],
	[[Vector2i(-1, 0), 2], [Vector2i(0, 1), 0]],
]
## The intersection at each corner, relative to the block.
const CORNER_INTERSECTION := [Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1), Vector2i(0, 1)]
const MAX_RAGDOLLS := 12
const RAGDOLL_TIME := 12.0
const TURN_RATE := 10.0
const REVIEW_TICKS := 16                  ## Everyone is reviewed once in this many ticks.

@export var target_count := 400
@export var spawn_min := 45.0
@export var spawn_max := 170.0
@export var despawn_distance := 200.0

var focus := Vector3.ZERO
var camera: Camera3D
var player_vehicle: Vehicle
var traffic: TrafficManager
var alive := 0                     ## People walking right now.
var last_ms := 0.0                 ## Time spent in the last tick (profiling).
var hilly := false                 ## The ground is not level: ask for its height at every step.

# One entry per person, all the same length (see _resize).
var state := PackedByteArray()
var pos := PackedVector3Array()
var step := PackedVector3Array()          ## Walking direction, unit length.
var left := PackedFloat32Array()          ## Meters to the next corner.
var walk_speed := PackedFloat32Array()
var flee := PackedFloat32Array()          ## Seconds of running left.
var _yaw := PackedFloat32Array()
var _turning := PackedByteArray()         ## Not facing the walking direction yet.
var _cos := PackedFloat32Array()          ## Of the yaw, times the size.
var _sin := PackedFloat32Array()
var _size := PackedFloat32Array()
var _inset := PackedFloat32Array()        ## Distance of the path from the road centerline.
var _block: Array[Vector2i] = []
var _corner := PackedInt32Array()         ## The corner the person is walking to.
var _clockwise := PackedByteArray()
var _stride := PackedInt32Array()         ## Updated every this many ticks.
var _crosswalk: Array[Vector3i] = []      ## The crosswalk in use (see _arm_key), if crossing.
var _crossing := PackedByteArray()
var _goal_y := PackedFloat32Array()       ## Target ground height along the current sidewalk link (Paris).
var _slope := PackedFloat32Array()        ## Height change per meter along the current sidewalk link (Paris).

var _free: Array[int] = []
var _on_crosswalks := {}                  ## Vector3i -> Array of indices
var _ragdolls: Array = []                 ## [body, index, seconds left]
var _idle_bodies: Array[RigidBody3D] = []
var _view := CrowdView.new()
var _rng := RandomNumberGenerator.new()
var _tick_count := 0
var _cam_pos := Vector3.ZERO
var _cam_fwd := Vector3.FORWARD
var _has_cam := false


func _ready() -> void:
	_rng.randomize()
	_view.name = "CrowdView"
	add_child(_view)
	_resize(target_count)


func _resize(count: int) -> void:
	var old := state.size()
	for a: Variant in [state, pos, step, left, walk_speed, flee, _yaw, _turning, _cos, _sin, _size, _inset, _block,
			_corner, _clockwise, _stride, _crosswalk, _crossing, _goal_y, _slope]:
		a.resize(count)
	for i in range(count - 1, old - 1, -1):
		_free.append(i)
	_view.resize(count)
	for i in count:
		if state[i] == WALKING:
			_view.set_motion(i, walk_speed[i] * (3.2 if flee[i] > 0.0 else 1.0), flee[i] > 0.0)
			_write(i, walk_speed[i], 0.0)
			_view.snap(i)
	_view.flush()


func _physics_process(delta: float) -> void:
	var t0 := Time.get_ticks_usec()
	_tick(delta)
	last_ms = (Time.get_ticks_usec() - t0) * 0.001


func _tick(delta: float) -> void:
	_tick_count += 1
	if target_count > state.size():
		_resize(target_count)
	_has_cam = camera != null
	if _has_cam:
		_cam_pos = camera.global_position
		_cam_fwd = -camera.global_basis.z
	var n := state.size()
	for i in n:
		if state[i] == WALKING:
			var every := _stride[i]
			if every == 1 or (_tick_count + i) % every == 0:
				_walk(i, delta * every)
	for i in range(_tick_count % REVIEW_TICKS, n, REVIEW_TICKS):
		_review(i)
	if _tick_count % 30 == 1:
		var reach := Vector3(despawn_distance + 60.0, 20.0, despawn_distance + 60.0)
		_view.bounds(AABB(focus - reach, reach * 2.0))
	if _tick_count % 12 == 0:
		_view.choose_near(state, pos, _stride, focus)
	_cars_versus_people()
	_update_ragdolls(delta)
	for k in 3:
		if alive < target_count:
			_try_spawn(false)
	_view.flush()


## Fills the sidewalks at once, for the start of the game.
func prefill() -> void:
	for i in target_count * 4:
		if alive >= target_count:
			break
		_try_spawn(true)
	_view.flush()


## Those with a skeleton: the nearest ones.
func people_near() -> Array:
	return _view.near()


## Removes a person who is far away, or decides how often to update them.
func _review(i: int) -> void:
	if state[i] != WALKING:
		return
	var p := pos[i]
	var d2 := p.distance_squared_to(focus)
	if d2 > despawn_distance * despawn_distance:
		_remove(i)
		return
	if flee[i] > 0.0:
		_stride[i] = 1
	elif _has_cam and d2 > 625.0 and _cam_fwd.dot(p - _cam_pos) < -4.0:
		_stride[i] = 16
	else:
		_stride[i] = 1 if d2 < 784.0 else (2 if d2 < 4225.0 else (4 if d2 < 13225.0 else 8))
	_view.review(i, sqrt(d2))


# --- Walking -----------------------------------------------------------------------

func _walk(i: int, delta: float) -> void:
	var speed := walk_speed[i]
	if flee[i] > 0.0:
		flee[i] -= delta
		if flee[i] <= 0.0:
			flee[i] = 0.0
			_view.set_motion(i, speed, false)
		else:
			speed *= 3.2
	var s := speed * delta
	if left[i] <= s:
		_arrive(i)
	left[i] -= s
	var p := pos[i] + step[i] * s
	if hilly:
		if _crossing[i] == 1 or _view.is_near(i):
			p.y = move_toward(p.y, City.ground_height(p.x, p.z), 2.5 * delta)
		else:
			p.y = move_toward(p.y, _goal_y[i], absf(_slope[i]) * s + 0.1 * delta)
	elif _crossing[i] == 1:
		p.y = move_toward(p.y, City.ground_height(p.x, p.z), 2.5 * delta)
	elif p.y != City.CURB_H:
		p.y = move_toward(p.y, City.CURB_H, 2.5 * delta)
	pos[i] = p
	var turned := _turning[i] == 1
	if turned:
		var dir := step[i]
		var goal := atan2(-dir.x, -dir.z)
		_yaw[i] = lerp_angle(_yaw[i], goal, minf(TURN_RATE * delta, 1.0))
		if absf(angle_difference(_yaw[i], goal)) < 0.01:
			_turning[i] = 0
		_face(i)
	_view.show_flat(i, _cos[i], _sin[i], _size[i], p, speed, turned)


## Shows the person where they are now; the engine interpolates between ticks.
func _write(i: int, speed: float, _moved: float) -> void:
	_view.show_flat(i, _cos[i], _sin[i], _size[i], pos[i], speed)


func _face(i: int) -> void:
	_cos[i] = cos(_yaw[i]) * _size[i]
	_sin[i] = sin(_yaw[i]) * _size[i]


func _corner_pos(i: int, k: int) -> Vector3:
	var x := _block[i].x * City.BLOCK
	var z := _block[i].y * City.BLOCK
	var near := _inset[i]
	var far := City.BLOCK - near
	return Vector3(x + (near if k == 0 or k == 3 else far), 0.0, z + (near if k < 2 else far))


static func _next_corner(k: int, clockwise: int) -> int:
	return (k + 1) % 4 if clockwise == 1 else (k + 3) % 4


func _head_for_corner(i: int) -> void:
	var to := _corner_pos(i, _corner[i]) - pos[i]
	to.y = 0.0
	var d := to.length()
	left[i] = d
	if d > 0.001:
		step[i] = to / d
		_turning[i] = 1


## At a corner: carry on around the block, or cross the street.
func _arrive(i: int) -> void:
	var was_crossing := _crossing[i] == 1
	_leave_crosswalk(i)
	if not was_crossing and flee[i] <= 0.0 and _rng.randf() < 0.3:
		var k := _corner[i]
		var pick: Array = CROSSINGS[k][_rng.randi_range(0, 1)]
		var offset: Vector2i = pick[0]
		var at: Vector2i = _block[i] + CORNER_INTERSECTION[k]
		# The side of the intersection this crosswalk is on.
		var arm := Vector2i(0, 1 if k < 2 else -1) if offset.x != 0 else Vector2i(1 if k == 0 or k == 3 else -1, 0)
		if City.block_valid(_block[i] + offset) and (traffic == null or not traffic.arm_busy(at, arm)):
			_block[i] += offset
			_corner[i] = pick[1]
			_crossing[i] = 1
			_crosswalk[i] = _arm_key(at, arm)
			if not _on_crosswalks.has(_crosswalk[i]):
				_on_crosswalks[_crosswalk[i]] = []
			(_on_crosswalks[_crosswalk[i]] as Array).append(i)
			_head_for_corner(i)
			return
	_corner[i] = _next_corner(_corner[i], _clockwise[i])
	_head_for_corner(i)


static func _arm_key(at: Vector2i, arm: Vector2i) -> Vector3i:
	return Vector3i(at.x, at.y, (arm.x + 1) * 3 + arm.y + 1)


func _leave_crosswalk(i: int) -> void:
	if _crossing[i] == 0:
		return
	_crossing[i] = 0
	var list: Array = _on_crosswalks[_crosswalk[i]]
	list.erase(i)
	if list.is_empty():
		_on_crosswalks.erase(_crosswalk[i])


## True when someone on that crosswalk is in the way of a car driving `heading`,
## `lane_offset` to the right of the centerline, or is about to be.
func on_crosswalk(at: Vector2i, arm: Vector2i, heading: Vector2i, lane_offset: float) -> bool:
	var list: Variant = _on_crosswalks.get(_arm_key(at, arm))
	if list == null:
		return false
	var right := City.right3(heading)
	var lane := City.intersection_pos(at).dot(right) + lane_offset
	for i: int in list:
		var side := pos[i].dot(right) - lane
		if absf(side) < 2.0 or (absf(side) < 4.5 and side * step[i].dot(right) < 0.0):
			return true
	return false


## Run away from a car, along the sidewalk.
func _scare(i: int, from: Vector3) -> void:
	if flee[i] <= 0.0 and _crossing[i] == 0 and step[i].dot(from - pos[i]) > 0.0:
		_clockwise[i] = 1 - _clockwise[i]
		_corner[i] = _next_corner(_corner[i], _clockwise[i])
		_head_for_corner(i)
	_run_off(i)


func _run_off(i: int) -> void:
	if flee[i] <= 0.0:
		startled.emit(pos[i], CrowdView.is_woman(i), false)
		_stride[i] = 1
		_view.set_motion(i, walk_speed[i] * 3.2, true)
	flee[i] = 2.5


# --- Spawning ------------------------------------------------------------------------

func _try_spawn(at_start: bool) -> void:
	if _free.is_empty():
		return
	var ang := _rng.randf() * TAU
	var nearest := 8.0 if at_start else spawn_min
	var r := sqrt(_rng.randf_range(nearest * nearest, spawn_max * spawn_max))
	var b := City.block_of(focus + Vector3(cos(ang) * r, 0.0, sin(ang) * r))
	if not City.block_valid(b) or (City.block_zone(b) == City.Zone.INDUSTRIAL and _rng.randf() < 0.7):
		return
	var i := _free[_free.size() - 1]
	_block[i] = b
	_inset[i] = _rng.randf_range(9.2, 10.6)
	_clockwise[i] = _rng.randi_range(0, 1)
	_corner[i] = _rng.randi_range(0, 3)
	var from := _corner_pos(i, _next_corner(_corner[i], 1 - _clockwise[i]))
	var p := from.lerp(_corner_pos(i, _corner[i]), _rng.randf())
	p.y = City.CURB_H
	var d := p.distance_to(focus)
	if d < nearest * 0.8 or d > despawn_distance - 10.0:
		return
	if not at_start and camera != null and d < 130.0 and camera.is_position_in_frustum(p):
		return
	_place_person(i, p)
	_head_for_corner(i)
	_show_new(i)


## Takes the last free number, `i`, for someone who starts walking at `p`...
func _place_person(i: int, p: Vector3) -> void:
	_free.pop_back()
	alive += 1
	state[i] = WALKING
	pos[i] = p
	flee[i] = 0.0
	walk_speed[i] = _rng.randf_range(1.1, 1.6)
	_size[i] = _rng.randf_range(0.92, 1.07)
	_crossing[i] = 0
	_stride[i] = 1


## ...and shows them, once their direction is known.
func _show_new(i: int) -> void:
	_yaw[i] = atan2(-step[i].x, -step[i].z)
	_face(i)
	_view.set_motion(i, walk_speed[i], false)
	_write(i, walk_speed[i], 0.0)
	_view.snap(i)


func _remove(i: int) -> void:
	_leave_crosswalk(i)
	if state[i] == WALKING:
		alive -= 1
	state[i] = FREE
	_free.append(i)
	_view.hide_person(i)


# --- Cars ----------------------------------------------------------------------------

## Traffic stays on the road, so its cars can only hit people who are crossing.
## A car without an AI driver (the player's, or one out of control) can hit anyone.
func _cars_versus_people() -> void:
	if traffic == null:
		if player_vehicle != null:
			_check_everyone(player_vehicle)
		return
	for v in traffic.cars:
		if v.process_mode == Node.PROCESS_MODE_DISABLED or v.linear_velocity.length_squared() < 9.0:
			continue
		if v.controller == null:
			_check_everyone(v)
		elif not _on_crosswalks.is_empty():
			_check_crosswalks(v)


func _check_everyone(v: Vehicle) -> void:
	var vp := v.global_position
	var vel := v.linear_velocity
	var fast := v == player_vehicle and vel.length() > 7.0
	var reach := 16.0 if fast else 4.5
	for i in state.size():
		if state[i] != WALKING:
			continue
		var dx := pos[i].x - vp.x
		if dx > reach or dx < -reach:
			continue
		var dz := pos[i].z - vp.z
		if dz > reach or dz < -reach:
			continue
		if _touches(v, pos[i]):
			knock_down(i, v)
		elif fast and dx * vel.x + dz * vel.z > 0.0:
			_scare(i, vp)


func _check_crosswalks(v: Vehicle) -> void:
	var vp := v.global_position
	var corner := Vector2i(roundi(vp.x / City.BLOCK), roundi(vp.z / City.BLOCK))
	var at := City.intersection_pos(corner)
	if absf(vp.x - at.x) > 16.0 or absf(vp.z - at.z) > 16.0:
		return
	for arm: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
		var list: Variant = _on_crosswalks.get(_arm_key(corner, arm))
		if list != null:
			for i: int in (list as Array).duplicate():
				if _touches(v, pos[i]):
					knock_down(i, v)


func _touches(v: Vehicle, p: Vector3) -> bool:
	var local := (p + Vector3(0.0, 0.8, 0.0) - v.global_position) * v.global_transform.basis
	return absf(local.x) < v.half_extents.x + 0.3 and absf(local.z) < v.half_extents.z + 0.3 and absf(local.y) < 1.6


## The person is thrown by the vehicle: a physics body takes over.
func knock_down(i: int, v: Vehicle) -> void:
	if state[i] != WALKING:
		return
	_leave_crosswalk(i)
	alive -= 1
	state[i] = DOWN
	startled.emit(pos[i], CrowdView.is_woman(i), true)
	if _ragdolls.size() >= MAX_RAGDOLLS:
		_retire(0)
	var body := _borrow_body()
	body.global_transform = Transform3D(Basis(Vector3.UP, _yaw[i]), pos[i])
	var vel := v.linear_velocity
	body.linear_velocity = vel * 0.85 + Vector3.UP * (2.0 + vel.length() * 0.12)
	body.angular_velocity = Vector3(_rng.randf_range(-6.0, 6.0), _rng.randf_range(-3.0, 3.0), _rng.randf_range(-6.0, 6.0))
	v.apply_central_impulse(-vel * 70.0 * 0.25)
	_ragdolls.append([body, i, RAGDOLL_TIME])
	_view.fall(i, pos[i])


func _borrow_body() -> RigidBody3D:
	if not _idle_bodies.is_empty():
		var idle: RigidBody3D = _idle_bodies.pop_back()
		idle.process_mode = Node.PROCESS_MODE_INHERIT
		idle.sleeping = false
		return idle
	var body := RigidBody3D.new()
	body.name = "Ragdoll"
	body.collision_layer = Layers.DEBRIS
	body.collision_mask = Layers.WORLD | Layers.DEBRIS
	body.mass = 70.0
	var cs := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.28
	cap.height = 1.75
	cs.shape = cap
	cs.position.y = 0.88
	body.add_child(cs)
	add_child(body)
	return body


func _retire(r: int) -> void:
	var body: RigidBody3D = _ragdolls[r][0]
	body.process_mode = Node.PROCESS_MODE_DISABLED
	_idle_bodies.append(body)
	_remove(_ragdolls[r][1])
	_ragdolls.remove_at(r)


func _update_ragdolls(delta: float) -> void:
	for r in range(_ragdolls.size() - 1, -1, -1):
		var item: Array = _ragdolls[r]
		var body: RigidBody3D = item[0]
		item[2] = float(item[2]) - delta
		if item[2] <= 0.0 or body.global_position.distance_to(focus) > despawn_distance:
			_retire(r)
		elif not body.sleeping:
			var i: int = item[1]
			var xf := body.global_transform
			pos[i] = xf.origin
			_view.lie(i, xf)
