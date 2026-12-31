class_name ParisPeds
extends PedestrianManager
## The people of Paris: the parent class on the footpaths of ParisRoads.

var roads: ParisRoads
var _goal := PackedInt32Array()          ## The point of ParisRoads.walk the person is walking to...
var _came := PackedInt32Array()          ## ...and where they come from.
var _arm := PackedInt32Array()           ## The crosswalk they are on, or -1.


func _init() -> void:
	roads = City.paris.roads
	hilly = true
	spawn_max = 160.0


func _resize(count: int) -> void:
	for a: Variant in [_goal, _came, _arm]:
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
