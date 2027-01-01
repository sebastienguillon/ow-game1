class_name ParisPeds
extends PedestrianManager
## The people of Paris: the parent class on the footpaths of ParisRoads.

const PLATFORM := 0.55                   ## As high above the rails as the people on a platform,
const SILL := 0.90                       ## and as the step in the door of a TGV, which takes somebody from there
const CABIN := 1.20                      ## up to its floor (m).
const EACH := 1.7                        ## So long after one the next gets out of the same door (s),
const LASTS := 42.0                      ## and after so long everybody is out.
const BOARDING := 85.0                   ## Before that nobody gets in: those who came with it would do so again at the next door (s).
const IN_TIME := 9.0                     ## Nobody gets in so shortly before the doors close (s).
const SEES := 130.0                      ## Who gets out further away from the player than this is left out (m).
const BOARDS := Vector2(30.0, 40.0)      ## From there one reads the boards of the Gare de Lyon (m along its tracks).
enum { ON_FOOT, GETS_IN, GETS_OUT }

var roads: ParisRoads
var railway: Railway                     ## The trains that people take, or null.
var _goal := PackedInt32Array()          ## The point of ParisRoads.walk the person is walking to...
var _came := PackedInt32Array()          ## ...and where they come from.
var _arm := PackedInt32Array()           ## The crosswalk they are on, or -1.
var _train := PackedByteArray()          ## On the way through the door of a train: GETS_IN or GETS_OUT,
var _door := PackedInt32Array()          ## which one (the index of its first number in RailwayGround.train_doors),
var _stair := PackedByteArray()          ## and the next of the places on that way (_through).
var _turn := PackedFloat32Array()        ## Of each door of the trains: s until the next one gets out.


func _init() -> void:
	roads = City.paris.roads
	hilly = true
	spawn_max = 160.0


func _resize(count: int) -> void:
	for a: Variant in [_goal, _came, _arm, _train, _door, _stair]:
		a.resize(count)
	super(count)


func _head_for_goal(i: int) -> void:
	var g := roads.walk[_goal[i]]
	# Nobody walks exactly in the middle of the path.
	var off := fmod(i * 0.618, 1.0) * 0.7 - 0.35
	var to := Vector3(g.x + off - pos[i].x, 0.0, g.y + off * 0.6 - pos[i].z)
	var d := to.length()
	left[i] = d
	_look_at[i] = INF
	if d > 0.001:
		step[i] = to / d
		_turning[i] = 1


func _arrive(i: int) -> void:
	_leave_crosswalk(i)
	_arm[i] = -1
	var here := _goal[i]
	var at := roads.walk[here]
	var inside := RailwayGround.first_point >= 0 and here >= RailwayGround.first_point
	if inside:
		if _takes_train(i, here):
			return
		# In the concourse they stop before the great boards.
		var along := (Vector3(at.x, 0.0, at.y) - RailwayGround.corner).dot(RailwayGround.along)
		if along > BOARDS.x and along < BOARDS.y and step[i].dot(RailwayGround.along) > 0.7 and flee[i] <= 0.0 and _rng.randf() < 0.5:
			_stand(i, _rng.randf_range(5.0, 25.0))
			return
	var ways_to := roads.ways_to
	var ways_arm := roads.ways_arm
	var ahead := Vector2(step[i].x, step[i].z)
	var best := _came[i]
	var arm := -1
	var score := -1.0
	var unsafe := false
	for k in range(roads.ways_at[here], roads.ways_at[here + 1]):
		var to := ways_to[k]
		if to == _came[i]:
			continue
		var straight := (roads.walk[to] - at).normalized().dot(ahead)
		var s := _rng.randf() * (1.6 + straight)
		var w_arm := ways_arm[k]
		if w_arm >= 0:
			if flee[i] > 0.0 or not (traffic == null or (traffic as ParisTraffic).can_cross(w_arm)):
				continue
			if _car_crosses(roads.arm_a[w_arm], roads.arm_b[w_arm]):
				unsafe = true
				continue
			s += 0.7
		if inside and _draws.has(to):
			s += 1.1
		if s > score:
			score = s
			best = to
			arm = w_arm
	if arm < 0 and (unsafe and _rng.randf() < 0.6 or best == here):
		_stand(i, _rng.randf_range(0.7, 1.5))      # at the curb, and then look again
		return
	_came[i] = here
	_goal[i] = best
	if arm >= 0:
		_arm[i] = arm
		_crossing[i] = 1
		_crosswalk[i] = Vector3i(arm, 0, 0)
		if not _on_crosswalks.has(_crosswalk[i]):
			_on_crosswalks[_crosswalk[i]] = []
		(_on_crosswalks[_crosswalk[i]] as Array).append(i)
	_head_for_goal(i)


# --- The trains at the Gare de Lyon -----------------------------------------------------------

var _draws := {}                         ## The points that lead to a train which leaves soon.


func _place_person(i: int, p: Vector3) -> void:
	_train[i] = ON_FOOT
	super(i, p)


func _tick(delta: float) -> void:
	if railway != null and railway.station.is_there and not RailwayGround.train_doors.is_empty():
		_look_at_trains(delta)
	super(delta)


## Who arrives gets out, one after the other at each door.
func _look_at_trains(delta: float) -> void:
	var doors := RailwayGround.train_doors
	var count := doors.size() / RailwayGround.DOOR
	if _turn.size() != count:
		_turn.resize(count)
	if _tick_count % 60 == 7:
		_draws.clear()
	for k in count:
		var d := k * RailwayGround.DOOR
		var open := railway.doors_open(int(doors[d]))
		if open.x < 0.0:
			_turn[k] = _rng.randf() * EACH
			continue
		if _tick_count % 60 == 7 and open.x > BOARDING and open.y > IN_TIME:
			for n in range(roads.ways_at[int(doors[d + 1]) + RailwayGround.first_point], roads.ways_at[int(doors[d + 1]) + RailwayGround.first_point + 1]):
				_draws[roads.ways_to[n]] = true
			_draws[int(doors[d + 1]) + RailwayGround.first_point] = true
		_turn[k] -= delta
		if open.x < LASTS and _turn[k] <= 0.0:
			_turn[k] = EACH * _rng.randf_range(0.7, 1.5)
			var at := Vector3(doors[d + 2], doors[d + 3] + CABIN, doors[d + 4])
			if at.distance_squared_to(focus) < SEES * SEES and alive < target_count + 60:
				_get_out(d)


func _get_out(door: int) -> void:
	var i := _room()
	if i < 0:
		return
	var p := _through(door, 0)
	_goal[i] = int(RailwayGround.train_doors[door + 1]) + RailwayGround.first_point
	_came[i] = _goal[i]
	_arm[i] = -1
	_place_person(i, p)
	_train[i] = GETS_OUT
	_door[i] = door
	_stair[i] = 1
	var to := _through(door, 1) - p
	step[i] = Vector3(to.x, 0.0, to.z).normalized()
	_show_new(i)
	_view.welcome(i)


## The places on the way through a door: behind the wall, inside it, on its step, and on the platform.
func _through(door: int, k: int) -> Vector3:
	var d := RailwayGround.train_doors
	var at := Vector3(d[door + 2], d[door + 3], d[door + 4])
	var out := Vector3(d[door + 5], 0.0, d[door + 6])
	match k:
		0:
			return at - out * 0.85 + out.cross(Vector3.UP) * 1.25 + Vector3.UP * CABIN
		1:
			return at - out * 0.75 + Vector3.UP * CABIN
		2:
			return at - out * 0.05 + Vector3.UP * SILL
	return at + out * 0.75 + Vector3.UP * PLATFORM


func _takes_train(i: int, here: int) -> bool:
	if railway == null or flee[i] > 0.0:
		return false
	var doors := RailwayGround.train_doors
	for d in range(0, doors.size(), RailwayGround.DOOR):
		if int(doors[d + 1]) + RailwayGround.first_point == here and _came[i] != here:
			var open := railway.doors_open(int(doors[d]))
			if open.x > BOARDING and open.y > IN_TIME and _rng.randf() < 0.55:
				_train[i] = GETS_IN
				_door[i] = d
				_stair[i] = 3
				return true
	return false


func _walk(i: int, delta: float) -> void:
	if _train[i] == ON_FOOT:
		super(i, delta)
		return
	var goal := _through(_door[i], _stair[i])
	var to := goal - pos[i]
	var flat := Vector2(to.x, to.z).length()
	var s := walk_speed[i] * 0.72 * delta
	if flat <= s:
		pos[i] = goal
		if _train[i] == GETS_IN:
			if _stair[i] == 0:
				_remove(i)
				return
			_stair[i] -= 1
		elif _stair[i] == 3:
			_train[i] = ON_FOOT
			_head_for_goal(i)
		else:
			_stair[i] += 1
	else:
		pos[i] += to / flat * s
		step[i] = Vector3(to.x, 0.0, to.z) / flat
	_ped_grid_move(i, pos[i].x, pos[i].z)
	var dir := step[i]
	_yaw[i] = lerp_angle(_yaw[i], atan2(-dir.x, -dir.z), minf(TURN_RATE * delta, 1.0))
	_face(i)
	_view.show_flat(i, _cos[i], _sin[i], _size[i], pos[i], walk_speed[i] * 0.72, true)


## Somebody with that look goes on from `node`, a point of ParisRoads.walk where they have just got to. Returns their number, or -1.
func enter(node: int, p: Vector3, look: int, yaw: float) -> int:
	var i := _room()
	if i < 0:
		return -1
	_came[i] = node
	_goal[i] = node
	_arm[i] = -1
	_place_person(i, p)
	_view.dress(i, look)
	step[i] = Vector3(-sin(yaw), 0.0, -cos(yaw))
	_show_new(i)
	_yaw[i] = yaw
	_face(i)
	_arrive(i)
	_write(i, walk_speed[i] if _pause[i] <= 0.0 else 0.0, 0.0)
	_view.snap(i)
	_view.welcome(i)
	return i


## True when someone on that crosswalk is where a car near `p` will pass, or walks there.
func on_arm(arm: int, p: Vector3, over := 0.0) -> bool:
	var list: Variant = _on_crosswalks.get(Vector3i(arm, 0, 0))
	if list == null:
		return false
	var across := roads.arm_b[arm] - roads.arm_a[arm]
	across.y = 0.0
	across = across.normalized()
	for i: int in list:
		var side := (pos[i] - p).dot(across)
		# A bus cuts the corner with its rear and takes longer to pass.
		if absf(side) < 2.0 + over * 0.4 or (absf(side) < 4.5 + over * 0.7 and side * step[i].dot(across) < 0.0):
			return true
	return false


func _carry_on(i: int) -> void:
	_head_for_goal(i)


func _find_path(i: int, p: Vector3) -> Vector3:
	var link := roads.nearest_link(p)
	if link < 0:
		return Vector3.INF
	_came[i] = roads.links[link]
	_goal[i] = roads.links[link + 1]
	_arm[i] = -1
	if _rng.randf() < 0.5:
		_turn_round(i)
	var at := Geometry2D.get_closest_point_to_segment(Vector2(p.x, p.z), roads.walk[_came[i]], roads.walk[_goal[i]])
	return Vector3(at.x, 0.0, at.y)


func _turn_round(i: int) -> void:
	var back := _came[i]
	_came[i] = _goal[i]
	_goal[i] = back


func _turn_back(i: int) -> void:
	_turn_round(i)
	_head_for_goal(i)


func _try_spawn(at_start: bool) -> void:
	if _free.is_empty():
		return
	var ang := _rng.randf() * TAU
	var nearest := 8.0 if at_start else spawn_min
	var r := sqrt(_rng.randf_range(nearest * nearest, spawn_max * spawn_max))
	var link := roads.random_link(focus + Vector3(cos(ang) * r, 0.0, sin(ang) * r), _rng)
	if link < 0 or roads.links[link + 2] >= 0:
		return
	var a := roads.links[link]
	var b := roads.links[link + 1]
	if _rng.randf() < 0.5:
		var c := a
		a = b
		b = c
	var at := roads.walk[a].lerp(roads.walk[b], _rng.randf())
	var p := Vector3(at.x, City.ground_height(at.x, at.y), at.y)
	var d := p.distance_to(focus)
	if d < nearest * 0.8 or d > despawn_distance - 10.0:
		return
	if not at_start and camera != null and d < 130.0 and camera.is_position_in_frustum(p):
		return
	var i := _free[_free.size() - 1]
	_came[i] = a
	_goal[i] = b
	_arm[i] = -1
	_place_person(i, p)
	_head_for_goal(i)
	_show_new(i)


func _check_crosswalks(v: Vehicle) -> void:
	var vp := v.global_position
	var near := 14.0 + (v.rear.trail if v.rear != null else 0.0)
	for key: Vector3i in _on_crosswalks.keys():
		var m := (roads.arm_a[key.x] + roads.arm_b[key.x]) * 0.5
		if m.distance_squared_to(vp) < near * near:
			var arr: Array = _on_crosswalks[key]
			for k in range(arr.size() - 1, -1, -1):
				var i: int = arr[k]
				if _touches(v, pos[i]):
					knock_down(i, v)
