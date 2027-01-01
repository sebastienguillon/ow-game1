class_name PedestrianManager
extends Node3D
## The crowd: people walking around city blocks on the sidewalks near the player,
## sometimes crossing at a crosswalk, keeping out of the way of the player's car, and tumbling when hit.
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
const TWINS := 12.0                       ## Nobody appears this close (m) to somebody dressed the same.
const TURN_RATE := 10.0
const LOOK_AHEAD := 3.0                   ## How far people who are not close by look at the ground ahead of them (m).
const REVIEW_TICKS := 16                  ## Everyone is reviewed once in this many ticks.
# What people make of the player's car (see _watch_out)
const WATCH_TICKS := 4                    ## Everyone looks out for it once in this many ticks.
const ALARMING := 4.0                     ## Slower than this (m/s), it frightens nobody...
const RECKLESS := 18.0                    ## ...and from here on, also those it will only just miss.
const FARTHEST := 75.0                    ## Nobody minds it from further away (m).
const HARD_BRAKING := 7.0                 ## Who sees it brake trusts that it slows down like this (m/s2).
const RUN := 3.2                          ## Running, times the walking speed.
const CLEAR := 1.1                        ## How far they jump clear of its way (m): it may swerve.
const ALERT_TICKS := 180                  ## Whoever has noticed it needs no time to react again so soon after.
const FROZEN := 0.05                      ## Share of the people who stand rooted to the spot instead of jumping aside.
const PED_CELL := 16.0                    ## Dynamic spatial-hash cell size (m) for O(local) collisions & NPC queries.
const PED_INV_CELL := 1.0 / PED_CELL
const NO_CELL := -1
const NO_BUCKET := 255
const STRIDES := [1, 2, 4, 8, 16]
const STRIDE_BUCKETS := 31                ## 1 + 2 + 4 + 8 + 16 intrusive stride-phase lists.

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
var _goal_y := PackedFloat32Array()       ## How high the ground is a few steps ahead (Paris, see _look_ahead),
var _slope := PackedFloat32Array()        ## how much it rises up to there per meter,
var _look_at := PackedFloat32Array()      ## and how much of the way is left when they look again.
var _pause := PackedFloat32Array()        ## Seconds of standing still left.
var _aside := PackedByteArray()           ## Off the path: 1 = jumping out of the way, 2 = on the way back to...
var _home := PackedVector3Array()         ## ...where they left it.
var _noticed := PackedInt32Array()        ## The tick at which the car became a danger...
var _seen := PackedInt32Array()           ## ...and the last one at which it was.
var _ped_cell := PackedInt64Array()       ## Current packed spatial-hash cell key per person (NO_CELL when unlisted).
var _ped_prev := PackedInt32Array()       ## Intrusive doubly-linked list previous index (-1 if cell head).
var _ped_next := PackedInt32Array()       ## Intrusive doubly-linked list next index (-1 if cell tail).
var _ped_head := {}                       ## int packed cell key -> int head person index.
var _sb_bucket := PackedByteArray()       ## Current stride-phase bucket per person (NO_BUCKET when unlisted).
var _sb_prev := PackedInt32Array()        ## Intrusive stride-bucket previous index (-1 if head).
var _sb_next := PackedInt32Array()        ## Intrusive stride-bucket next index (-1 if tail).
var _sb_head := PackedInt32Array()        ## Bucket (0..30) -> head person index (-1 if empty).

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

# The player's car in this tick (see _look_at_car). It is expected to go on along its present curve.
var _car_comes := false
var _car_pos := Vector3.ZERO
var _car_dir := Vector3.FORWARD
var _car_right := Vector3.RIGHT
var _car_speed := 0.0
var _car_curve := 0.0                     ## 1 / radius, positive to the right.
var _car_front := 2.3                     ## Half its length...
var _car_wide := 1.7                      ## ...and half the width that people want to be clear of.
var _car_reach := 0.0                     ## It comes no further than this (m).


func _ready() -> void:
	_rng.randomize()
	_sb_head.resize(STRIDE_BUCKETS)
	_sb_head.fill(-1)
	_view.name = "CrowdView"
	add_child(_view)
	_resize(target_count)


func _resize(count: int) -> void:
	var old := state.size()
	for a: Variant in [state, pos, step, left, walk_speed, flee, _yaw, _turning, _cos, _sin, _size, _inset, _block,
			_corner, _clockwise, _stride, _crosswalk, _crossing, _goal_y, _slope, _look_at, _pause, _aside, _home, _noticed, _seen,
			_ped_cell, _ped_prev, _ped_next, _sb_bucket, _sb_prev, _sb_next]:
		a.resize(count)
	for i in range(old, count):
		_ped_cell[i] = NO_CELL
		_ped_prev[i] = -1
		_ped_next[i] = -1
		_sb_bucket[i] = NO_BUCKET
		_sb_prev[i] = -1
		_sb_next[i] = -1
	for i in range(count - 1, old - 1, -1):
		_free.append(i)
	_view.resize(count)
	for i in count:
		if state[i] == WALKING:
			_view.set_motion(i, walk_speed[i] * (RUN if flee[i] > 0.0 else 1.0), flee[i] > 0.0)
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
	_look_at_car()
	var n := state.size()
	var sb_head := _sb_head
	var sb_next := _sb_next
	var neg_t := -_tick_count
	for every: int in STRIDES:
		var m := every - 1
		var idx := sb_head[m + (neg_t & m)]
		var step_dt := delta * every
		while idx >= 0:
			var nxt := sb_next[idx]
			_walk(idx, step_dt)
			idx = nxt
	for i in range(_tick_count % REVIEW_TICKS, n, REVIEW_TICKS):
		_review(i)
	if _tick_count % 30 == 11:
		_update_bounds()
	if _tick_count % 12 == 5:
		_view.choose_near_from(peds_near(focus, CrowdView.NEAR + 4.0), state, pos, _stride, focus)
	if _car_comes:
		var phase := _tick_count % WATCH_TICKS
		if n <= 400:
			for i in range(phase, n, WATCH_TICKS):
				if state[i] == WALKING:
					_watch_out(i)
		else:
			var cx0 := floori((_car_pos.x - _car_reach) * PED_INV_CELL)
			var cx1 := floori((_car_pos.x + _car_reach) * PED_INV_CELL)
			var cz0 := floori((_car_pos.z - _car_reach) * PED_INV_CELL)
			var cz1 := floori((_car_pos.z + _car_reach) * PED_INV_CELL)
			var head_map := _ped_head
			var nxt_arr := _ped_next
			for cz in range(cz0, cz1 + 1):
				var row := (cz + 16384) * 32768 + 16384
				for cx in range(cx0, cx1 + 1):
					var idx: int = head_map.get(row + cx, -1)
					while idx >= 0:
						if idx % WATCH_TICKS == phase:
							_watch_out(idx)
						idx = nxt_arr[idx]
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
	_update_bounds()
	_view.flush()


func _update_bounds() -> void:
	var reach := Vector3(despawn_distance + 60.0, 80.0, despawn_distance + 60.0)
	_view.bounds(AABB(focus - reach, reach * 2.0), focus)


## Takes everyone off the streets, before the player turns up somewhere else.
func clear() -> void:
	while not _ragdolls.is_empty():
		_retire(_ragdolls.size() - 1)
	for i in state.size():
		if state[i] == WALKING:
			_remove(i)


## Indices of all WALKING pedestrians within horizontal `radius` (m) of `p` (O(local)).
func peds_near(p: Vector3, radius: float) -> PackedInt32Array:
	var out := PackedInt32Array()
	var cx0 := floori((p.x - radius) * PED_INV_CELL)
	var cx1 := floori((p.x + radius) * PED_INV_CELL)
	var cz0 := floori((p.z - radius) * PED_INV_CELL)
	var cz1 := floori((p.z + radius) * PED_INV_CELL)
	var r2 := radius * radius
	var head_map := _ped_head
	var nxt_arr := _ped_next
	var pos_arr := pos
	for cz in range(cz0, cz1 + 1):
		var row := (cz + 16384) * 32768 + 16384
		for cx in range(cx0, cx1 + 1):
			var idx: int = head_map.get(row + cx, -1)
			while idx >= 0:
				var q := pos_arr[idx]
				var dx := q.x - p.x
				var dz := q.z - p.z
				if dx * dx + dz * dz <= r2:
					out.append(idx)
				idx = nxt_arr[idx]
	return out


static func _ped_cell_key(x: float, z: float) -> int:
	return (floori(z * PED_INV_CELL) + 16384) * 32768 + (floori(x * PED_INV_CELL) + 16384)


func _ped_grid_add(i: int, x: float, z: float) -> void:
	if _ped_cell[i] != NO_CELL:
		_ped_grid_remove(i)
	var key := _ped_cell_key(x, z)
	_ped_cell[i] = key
	var head: int = _ped_head.get(key, -1)
	_ped_prev[i] = -1
	_ped_next[i] = head
	if head >= 0:
		_ped_prev[head] = i
	_ped_head[key] = i


func _ped_grid_remove(i: int) -> void:
	var key := _ped_cell[i]
	if key == NO_CELL:
		return
	var prv := _ped_prev[i]
	var nxt := _ped_next[i]
	if prv >= 0:
		_ped_next[prv] = nxt
	elif nxt >= 0:
		_ped_head[key] = nxt
	else:
		_ped_head.erase(key)
	if nxt >= 0:
		_ped_prev[nxt] = prv
	_ped_cell[i] = NO_CELL
	_ped_prev[i] = -1
	_ped_next[i] = -1


func _ped_grid_move(i: int, x: float, z: float) -> void:
	var key := _ped_cell_key(x, z)
	if key == _ped_cell[i]:
		return
	_ped_grid_remove(i)
	_ped_cell[i] = key
	var head: int = _ped_head.get(key, -1)
	_ped_prev[i] = -1
	_ped_next[i] = head
	if head >= 0:
		_ped_prev[head] = i
	_ped_head[key] = i


## Those with a skeleton: the nearest ones.
func people_near() -> Array:
	return _view.near()


func _stride_set(i: int, every: int) -> void:
	_stride[i] = every
	var b := (every - 1) + (i & (every - 1))
	if _sb_bucket[i] == b:
		return
	if _sb_bucket[i] != NO_BUCKET:
		_stride_remove(i)
	_sb_bucket[i] = b
	var head := _sb_head[b]
	_sb_prev[i] = -1
	_sb_next[i] = head
	if head >= 0:
		_sb_prev[head] = i
	_sb_head[b] = i


func _stride_remove(i: int) -> void:
	var b := _sb_bucket[i]
	if b == NO_BUCKET:
		return
	var prv := _sb_prev[i]
	var nxt := _sb_next[i]
	if prv >= 0:
		_sb_next[prv] = nxt
	else:
		_sb_head[b] = nxt
	if nxt >= 0:
		_sb_prev[nxt] = prv
	_sb_bucket[i] = NO_BUCKET
	_sb_prev[i] = -1
	_sb_next[i] = -1


## Removes a person who is far away, or decides how often to update them.
func _review(i: int) -> void:
	if state[i] != WALKING:
		return
	var p := pos[i]
	var d2 := p.distance_squared_to(focus)
	if d2 > despawn_distance * despawn_distance:
		_remove(i)
		return
	var every: int
	if flee[i] > 0.0:
		every = 1
	elif _has_cam and d2 > 625.0 and _cam_fwd.dot(p - _cam_pos) < -4.0:
		every = 16
	else:
		every = 1 if d2 < 784.0 else (2 if d2 < 4225.0 else (4 if d2 < 13225.0 else 8))
	_stride_set(i, every)
	_view.review(i, sqrt(d2))


# --- Walking -----------------------------------------------------------------------

func _walk(i: int, delta: float) -> void:
	var speed := walk_speed[i]
	if _pause[i] > 0.0:
		_pause[i] -= delta
		if _pause[i] > 0.0:
			var pp := pos[i]
			_ped_grid_move(i, pp.x, pp.z)
			if _view.is_near(i):
				_view.show_flat(i, _cos[i], _sin[i], _size[i], pp, 0.0, false)
			return
		_pause[i] = 0.0
		_view.set_motion(i, speed, false)
	if flee[i] > 0.0:
		flee[i] -= delta
		if flee[i] <= 0.0:
			flee[i] = 0.0
			_view.set_motion(i, speed, false)
		else:
			speed *= RUN
	var s := speed * delta
	if left[i] <= s:
		if _aside[i] == 1:
			# Safe. A moment to get over it, then back to the path: straight on from here could lead along the road.
			_aside[i] = 2
			_stand(i, _rng.randf_range(0.6, 1.8))
			_go_home(i)
			return
		if _aside[i] == 2:
			_aside[i] = 0
			_carry_on(i)
			return
		_arrive(i)
		if _pause[i] > 0.0:
			return
	left[i] -= s
	var p := pos[i] + step[i] * s
	if hilly:
		if _crossing[i] == 1 or _aside[i] != 0 or _view.is_near(i):
			p.y = move_toward(p.y, City.ground_height(p.x, p.z), 2.5 * delta)
		else:
			if left[i] < _look_at[i]:
				_look_ahead(i, p)
			p.y = move_toward(p.y, _goal_y[i], absf(_slope[i]) * s + 0.1 * delta)
	elif _crossing[i] == 1 or _aside[i] != 0:
		p.y = move_toward(p.y, City.ground_height(p.x, p.z), 2.5 * delta)
	elif p.y != City.CURB_H:
		p.y = move_toward(p.y, City.CURB_H, 2.5 * delta)
	pos[i] = p
	_ped_grid_move(i, p.x, p.z)
	var turned := _turning[i] == 1
	if turned:
		var dir := step[i]
		var goal := atan2(-dir.x, -dir.z)
		_yaw[i] = lerp_angle(_yaw[i], goal, minf(TURN_RATE * delta, 1.0))
		if absf(angle_difference(_yaw[i], goal)) < 0.01:
			_turning[i] = 0
		_face(i)
	_view.show_flat(i, _cos[i], _sin[i], _size[i], p, speed, turned)


## Whoever is further away looks at the ground every few steps only. A path can run straight on for 100 m over uneven ground.
func _look_ahead(i: int, p: Vector3) -> void:
	var ahead := minf(left[i], LOOK_AHEAD)
	var y := City.ground_height(p.x + step[i].x * ahead, p.z + step[i].z * ahead)
	_goal_y[i] = y
	_slope[i] = (y - p.y) / maxf(ahead, 0.05)
	_look_at[i] = left[i] - ahead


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


## Heads for the same place as before, after a detour.
func _carry_on(i: int) -> void:
	_head_for_corner(i)


## Back to the place where the person left the path.
func _go_home(i: int) -> void:
	var to := _home[i] - pos[i]
	to.y = 0.0
	left[i] = to.length()
	if left[i] > 0.001:
		step[i] = to / left[i]
		_turning[i] = 1


## Back to where the person comes from.
func _turn_back(i: int) -> void:
	if _crossing[i] == 1:
		for pick: Array in CROSSINGS[_corner[i]]:
			var offset: Vector2i = pick[0]
			if step[i].x * offset.x + step[i].z * offset.y < -0.5:
				_block[i] += offset
				_corner[i] = pick[1]
				break
	else:
		_clockwise[i] = 1 - _clockwise[i]
		_corner[i] = _next_corner(_corner[i], _clockwise[i])
	_head_for_corner(i)


func _stand(i: int, seconds: float) -> void:
	_pause[i] = seconds
	flee[i] = 0.0
	_view.set_motion(i, 0.0, false)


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
			if _car_crosses(pos[i], _corner_pos(i, pick[1])):
				_block[i] -= offset
				_corner[i] = k
				_stand(i, _rng.randf_range(0.7, 1.5))      # at the curb, and then look again
				return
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


# --- Keeping out of the way ------------------------------------------------------------

## Where the player's car is and where it goes, for everyone who looks at it in this tick.
func _look_at_car() -> void:
	_car_comes = false
	var v := player_vehicle
	if v == null or v.flight != null or v.below:
		return
	var vel := v.linear_velocity
	vel.y = 0.0
	_car_speed = vel.length()
	if _car_speed < ALARMING:
		return
	_car_comes = true
	_car_pos = v.global_position
	_car_dir = vel / _car_speed
	_car_right = Vector3(-_car_dir.z, 0.0, _car_dir.x)
	_car_curve = clampf(-v.angular_velocity.y / _car_speed, -0.12, 0.12)
	_car_front = v.half_extents.z
	_car_wide = v.half_extents.x + 0.8
	_car_reach = FARTHEST
	if v.braking and not v.reversing:
		_car_reach = minf(_car_reach, _car_front + 1.0 + _car_speed * _car_speed / (2.0 * HARD_BRAKING))


## How far ahead of the car `p` is (x), and how far to the right of the way it will take (y).
func _from_car(p: Vector3) -> Vector2:
	var dx := p.x - _car_pos.x
	var dz := p.z - _car_pos.z
	var ahead := dx * _car_dir.x + dz * _car_dir.z
	return Vector2(ahead, dx * _car_right.x + dz * _car_right.z - 0.5 * _car_curve * ahead * absf(ahead))


## Will the car pass between `a` and `b` while someone walks from one to the other?
func _car_crosses(a: Vector3, b: Vector3) -> bool:
	if not _car_comes or absf(a.y - _car_pos.y) > 8.0:
		return false
	var u := _from_car(a)
	var w := _from_car(b)
	if maxf(u.x, w.x) < -_car_front or minf(u.y, w.y) > _car_wide or maxf(u.y, w.y) < -_car_wide:
		return false
	var nearest := minf(u.x, w.x) - _car_front
	return nearest < _car_reach - _car_front and nearest < _car_speed * (a.distance_to(b) / 1.3 + 0.7)


## Is the car about to hit person `i`? Then they wait, run or jump, after a moment of shock. Some notice it late.
func _watch_out(i: int) -> void:
	if _aside[i] == 1:
		return
	var p := pos[i]
	var dx := p.x - _car_pos.x
	var dz := p.z - _car_pos.z
	if absf(dx) > _car_reach or absf(dz) > _car_reach or absf(p.y - _car_pos.y) > 8.0:
		return
	var at := _from_car(p)
	if at.x < -_car_front or at.x > _car_reach or absf(at.y) > 9.0 or at.x * absf(_car_curve) > 0.8:
		return      # past, too far, or beyond a bend: nobody drives in circles
	var character := fmod(i * 0.7549, 1.0)
	var time := maxf(at.x - _car_front, 0.0) / _car_speed      # until it is here
	if time > 1.4 + 1.6 * character:
		return
	var turn := _car_curve * at.x
	var right := (_car_right - _car_dir * turn).normalized()      # across the way of the car, where it passes here
	var across := step[i].dot(right) if _pause[i] <= 0.0 else 0.0
	var inside := absf(at.y) < _car_wide
	var pace := walk_speed[i] * (RUN if flee[i] > 0.0 else 1.0) * absf(across)
	var gone := time + 2.0 * _car_front / _car_speed
	if not inside:
		var towards := at.y * across < 0.0 and pace > 0.3
		if not towards or absf(at.y) - _car_wide > pace * (gone + 0.3) or absf(at.y) + _car_wide < pace * (time - 0.4):
			# It will be past, or they will.
			if _car_speed > RECKLESS and _crossing[i] == 0 and time < 1.2 and flee[i] <= 0.0 and absf(at.y) < _car_wide + 1.5 and _shocked(i, character):
				_scare(i, _car_pos)
			return
	if not _shocked(i, character):
		return
	if not inside:
		_stand(i, clampf(gone + 0.3, 0.4, 3.0))
		return
	if fmod(i * 0.5698, 1.0) < FROZEN:
		if _pause[i] <= 0.0:
			startled.emit(p, _view.is_woman(i), false)
			_stand(i, 1.5)
		return
	if _crossing[i] == 1 and _aside[i] == 0 and absf(step[i].dot(right)) > 0.5:
		# Across the street: whichever way is shorter.
		var forward := at.y * signf(step[i].dot(right))
		if forward < -0.2 and flee[i] <= 0.0:
			_turn_back(i)
		_pause[i] = 0.0
		_run_off(i)
		return
	_jump_aside(i, at.y, right)


## True once person `i` has had the time to react since the car became a danger.
func _shocked(i: int, character: float) -> bool:
	if _tick_count - _seen[i] > ALERT_TICKS:
		_noticed[i] = _tick_count
	_seen[i] = _tick_count
	return _tick_count - _noticed[i] >= 8 + int(16.0 * fmod(character * 7.0, 1.0))


## Off the path to the side of the car's way that is reached first, but not into a wall, and rather not into the road.
func _jump_aside(i: int, off: float, right: Vector3) -> void:
	var p := pos[i]
	var best := INF
	var to := Vector3.ZERO
	var far := 0.0
	for side: float in [1.0, -1.0]:
		var d := _car_wide - off * side + CLEAR
		var way := right * side
		Vehicle.ray.from = p + Vector3.UP * 0.9
		Vehicle.ray.to = Vehicle.ray.from + way * (d + 0.3)
		if not get_world_3d().direct_space_state.intersect_ray(Vehicle.ray).is_empty():
			continue
		var there := p + way * d
		var drop := p.y - City.ground_height(there.x, there.z)
		if absf(drop) > 0.6:
			continue      # a quay, a cutting or a wall
		var cost := d + (2.0 if drop > 0.08 else 0.0)
		if cost < best:
			best = cost
			to = way
			far = d
	if best == INF:
		if flee[i] <= 0.0:
			_scare(i, _car_pos)
		return
	if _aside[i] == 0:
		_home[i] = p
	_aside[i] = 1
	_pause[i] = 0.0
	step[i] = to
	left[i] = far
	_turning[i] = 1
	_run_off(i)


## Run away from a car, along the sidewalk.
func _scare(i: int, from: Vector3) -> void:
	if flee[i] <= 0.0 and _crossing[i] == 0 and _aside[i] == 0 and step[i].dot(from - pos[i]) > 0.0:
		_turn_back(i)
	_pause[i] = 0.0
	_run_off(i)


func _run_off(i: int) -> void:
	if flee[i] <= 0.0:
		startled.emit(pos[i], _view.is_woman(i), false)
		_stride_set(i, 1)
		_view.set_motion(i, walk_speed[i] * RUN, true)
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


## What draws the crowd.
func view() -> CrowdView:
	return _view


## Somebody with that look joins the crowd at `p`, off the footpaths: they run to `safe`, get over it, and walk to the nearest path. Or they walk there at once (`calm`), if it is no further than `calm` metres away.
## Returns their number, or -1. If the city is full, whoever is furthest away makes room.
func join(p: Vector3, look: int, yaw: float, safe: Vector3, calm := 0.0) -> int:
	var i := _room()
	if i < 0:
		return -1
	var home := _find_path(i, safe)
	if not home.is_finite() or (calm > 0.0 and Vector2(home.x - p.x, home.z - p.z).length() > calm):
		return -1
	_place_person(i, p)
	_view.dress(i, look)
	_home[i] = home
	if calm > 0.0:
		_aside[i] = 2
		_go_home(i)
		_show_new(i)
		_yaw[i] = yaw
		_face(i)
		_write(i, walk_speed[i], 0.0)
		_view.snap(i)
		_view.welcome(i)
		return i
	_aside[i] = 1
	var to := safe - p
	to.y = 0.0
	left[i] = to.length()
	step[i] = to / maxf(left[i], 0.01)
	_show_new(i)
	_yaw[i] = yaw
	_face(i)
	_turning[i] = 1
	_run_off(i)
	_write(i, walk_speed[i] * RUN, 0.0)
	_view.snap(i)
	_view.welcome(i)
	return i


## A number for somebody new, or -1. If the city is full, whoever is furthest away makes room.
func _room() -> int:
	if _free.is_empty():
		var far := -1
		var far_d := 0.0
		for i in state.size():
			if state[i] == WALKING and pos[i].distance_squared_to(focus) > far_d:
				far_d = pos[i].distance_squared_to(focus)
				far = i
		if far < 0:
			return -1
		_remove(far)
	return _free[_free.size() - 1]


## Whether person `i` has a skeleton, and so is in the very next picture. The light copies wait for the next tick.
func is_near(i: int) -> bool:
	return i >= 0 and _view.is_near(i)


## Gives person `i` the footpath nearest to `p` to walk on. Returns where they get there, or INF.
func _find_path(i: int, p: Vector3) -> Vector3:
	_block[i] = City.block_of(p)
	_inset[i] = _rng.randf_range(9.2, 10.6)
	_clockwise[i] = _rng.randi_range(0, 1)
	var best := Vector3.INF
	for k in 4:
		var at := Geometry3D.get_closest_point_to_segment(p, _corner_pos(i, k), _corner_pos(i, _next_corner(k, 1)))
		if not best.is_finite() or at.distance_squared_to(p) < best.distance_squared_to(p):
			best = at
			_corner[i] = _next_corner(k, 1) if _clockwise[i] == 1 else k
	return best


## Takes the last free number, `i`, for someone who starts walking at `p`...
func _place_person(i: int, p: Vector3) -> void:
	_free.pop_back()
	alive += 1
	state[i] = WALKING
	pos[i] = p
	flee[i] = 0.0
	_pause[i] = 0.0
	_aside[i] = 0
	_seen[i] = -1000
	walk_speed[i] = _rng.randf_range(1.1, 1.6)
	_size[i] = _rng.randf_range(0.92, 1.07)
	_crossing[i] = 0
	var look := PeopleDistribution.pick(p.x, p.z, _rng.randf(), _rng.randf())
	for k in peds_near(p, TWINS):
		if _view.look_of(k) == look:
			look = PeopleDistribution.pick(p.x, p.z, _rng.randf(), _rng.randf())      # once: a few twins don't matter
			break
	_view.dress(i, look)
	_stride_set(i, 1)
	_ped_grid_add(i, p.x, p.z)


## ...and shows them, once their direction is known.
func _show_new(i: int) -> void:
	_yaw[i] = atan2(-step[i].x, -step[i].z)
	_face(i)
	_view.set_motion(i, walk_speed[i], false)
	_write(i, walk_speed[i], 0.0)
	_view.snap(i)


func _remove(i: int) -> void:
	_leave_crosswalk(i)
	_ped_grid_remove(i)
	_stride_remove(i)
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
	var reach := maxf(4.5, v.furthest() + 0.8)
	var cx0 := floori((vp.x - reach) * PED_INV_CELL)
	var cx1 := floori((vp.x + reach) * PED_INV_CELL)
	var cz0 := floori((vp.z - reach) * PED_INV_CELL)
	var cz1 := floori((vp.z + reach) * PED_INV_CELL)
	var head_map := _ped_head
	var nxt_arr := _ped_next
	for cz in range(cz0, cz1 + 1):
		var row := (cz + 16384) * 32768 + 16384
		for cx in range(cx0, cx1 + 1):
			var idx: int = head_map.get(row + cx, -1)
			while idx >= 0:
				var nxt := nxt_arr[idx]
				var p := pos[idx]
				if absf(p.x - vp.x) <= reach and absf(p.z - vp.z) <= reach and _touches(v, p):
					knock_down(idx, v)
				idx = nxt


func _check_crosswalks(v: Vehicle) -> void:
	var vp := v.global_position
	var corner := Vector2i(roundi(vp.x / City.BLOCK), roundi(vp.z / City.BLOCK))
	var at := City.intersection_pos(corner)
	if absf(vp.x - at.x) > 16.0 or absf(vp.z - at.z) > 16.0:
		return
	for arm: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
		var list: Variant = _on_crosswalks.get(_arm_key(corner, arm))
		if list != null:
			var arr: Array = list
			for k in range(arr.size() - 1, -1, -1):
				var i: int = arr[k]
				if _touches(v, pos[i]):
					knock_down(i, v)


func _touches(v: Vehicle, p: Vector3) -> bool:
	var local := (p + Vector3(0.0, 0.8, 0.0) - v.global_position) * v.global_transform.basis
	if absf(local.x) < v.half_extents.x + 0.3 and absf(local.z) < v.half_extents.z + 0.3 and absf(local.y) < 1.6:
		return true
	if v.rear == null:
		return false
	var r := v.rear
	var to := p - r.pos
	return absf(to.dot(r.fwd)) < r.half_length + 0.3 and absf(to.x * r.fwd.z - to.z * r.fwd.x) < r.half_width + 0.3 and absf(to.y) < 1.6


## The person is thrown by the vehicle: a physics body takes over.
func knock_down(i: int, v: Vehicle) -> void:
	if state[i] != WALKING:
		return
	_leave_crosswalk(i)
	_ped_grid_remove(i)
	_stride_remove(i)
	alive -= 1
	state[i] = DOWN
	startled.emit(pos[i], _view.is_woman(i), true)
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
