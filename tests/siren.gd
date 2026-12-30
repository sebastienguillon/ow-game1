extends SceneTree
## Does traffic let the fire engine through? A simple driver takes it through the streets as a player would: straight on wherever that is possible, on whichever side of the
## road is free, and past red lights. Once with the siren and once without it (`--quiet`):
##   godot --headless --fixed-fps 60 --path . -s tests/siren.gd -- --at=106,107 --seed=1
## Prints how far it came in 45 s, how long it stood, how many cars it touched, and what a tick of the traffic costs. `--tell` says every 2 s what holds it up.
## One run tells little: compare several places and seeds. The driver is the same in both cases, so the difference is the traffic's.

const SECONDS := 45
const PACE := 14.0             ## As fast as it goes where nothing is in its way (m/s).
const STEP := 3.0              ## Between the places on the route where the width of the street is known (m).
const VIEW := 45.0             ## It looks so far ahead (m).

var game: Node
var tm: ParisTraffic
var truck: Vehicle
var route := PackedVector3Array()
var room := PackedVector2Array()       ## At every place on the route: free to the left and to the right of it.
var lane := -1
var at := 0
var offset := 0.0                      ## It drives so far to the right of the route.
var free := INF                        ## The way ahead is free for so long there...
var pace_ahead := 0.0                  ## ...and what it ends at moves on at this speed.
var stuck := 0                         ## It has stood for so many ticks...
var back := 0                          ## ...and backs up for so many more.
var blocker := ""


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	if root.get_node_or_null("Controls") == null:
		var c: Node = load("res://scripts/autoload/controls.gd").new()
		c.name = "Controls"
		root.add_child(c)
	Settings.path = "user://siren_%d.cfg" % OS.get_process_id()       # several may run at once
	var place := "106,107"
	var quiet := false
	var tell := false
	var number := 1
	var cars := "140"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--at="):
			place = a.trim_prefix("--at=")
		elif a.begins_with("--seed="):
			number = int(a.trim_prefix("--seed="))
		elif a.begins_with("--cars="):
			cars = a.trim_prefix("--cars=")
		quiet = quiet or a == "--quiet"
		tell = tell or a == "--tell"
	game = load("res://scenes/main.tscn").instantiate()
	game.args = {"at": place, "demo": "1", "hour": "14.5", "cars": cars, "peds": "100", "car": "jn90"}
	root.add_child(game)
	for i in 90:
		await physics_frame
	truck = game.vehicle
	tm = game.traffic
	game.demo = false
	tm.evict_driver(truck)
	seed(number)
	tm.clear()
	tm.rng.seed = number
	tm.prefill()
	truck.on_call = not quiet
	var start := tm.roads.nearest(truck.global_position)
	lane = start[0]
	var p: Array = tm.roads.place_on(lane, start[1])
	truck.place(p[0] + Vector3.UP * truck.ride_height, p[1])
	_plan(start[1])
	for i in 60:
		await physics_frame
	var way := 0.0
	var stood := 0
	var touched := {}
	var touching := {}
	var cost := 0.0
	var worst: Array[float] = []
	var from := at
	for tick in 60 * SECONDS:
		if tick % 6 == 0:
			_look()
		_steer()
		await physics_frame
		cost += tm.last_ms
		worst.append(tm.last_ms)
		if absf(truck.forward_speed) < 1.0:
			stood += 1
		if tell and tick % 120 == 0:
			var near := 0
			var aside := 0
			for d in tm.drivers:
				if d.vehicle != null and d.pos.distance_to(truck.global_position) < 60.0:
					near += 1
					aside += int(absf(d._aside) > 0.2)
			print("  %2d s: %4.0f m, %4.1f m/s, %4.1f m to the side, free %4.0f m %s; %d cars near, %d of them aside" % [tick / 60, (at - from) * STEP, truck.forward_speed, offset, free, blocker, near, aside])
		for c in tm.cars:
			if c == truck or c.global_position.distance_squared_to(truck.global_position) > 100.0:
				continue
			if TrafficManager._boxes_overlap(c.global_position, c.heading(), c.half_extents.z, c.half_extents.x, truck.global_position, truck.heading(), truck.half_extents.z + 0.04, truck.half_extents.x + 0.04):
				if not touching.has(c) and tell:
					print("  touched a %s at %.1f m/s, %s" % [c.preset, truck.forward_speed, "parked or wrecked" if c.controller == null else "its driver at %.1f, %.1f of %.1f m aside" % [c.controller.speed, c.controller._aside, c.controller._aside_to]])
				touching[c] = true
				touched[c] = true
			else:
				touching.erase(c)
	way = (at - from) * STEP
	worst.sort()
	for why in tm.give_ups:
		print("  gave up: ", why)
	print("%s seed %d %s: %.0f m in %d s, stood %.0f s, touched %d cars; traffic %.2f ms per tick, 1%% over %.2f ms; gave up %d"
		% [place, number, "quiet" if quiet else "siren", way, SECONDS, stood / 60.0, touched.size(), cost / worst.size(), worst[worst.size() * 99 / 100], tm.give_ups.size()])
	DirAccess.remove_absolute(Settings.path)
	quit()


## Lanes straight on, a place every STEP metres.
func _plan(along := 0.0) -> void:
	var r := tm.roads
	while route.size() - at < 40:
		var pts := PackedVector3Array()
		for i in range(r.lane_at[lane], r.lane_at[lane + 1]):
			pts.append(r.lane_points[i])
		var next := -1
		for want: int in [ParisRoads.STRAIGHT, ParisRoads.RIGHT, ParisRoads.LEFT, ParisRoads.BACK]:
			for t in r.turns[lane]:
				if next < 0 and r.turn_kind[t] == want:
					next = t
		if next < 0:
			return
		for i in range(r.turn_at[next], r.turn_at[next + 1]):
			pts.append(r.turn_points[i])
		lane = r.turn_to[next]
		if route.is_empty():
			route.append(pts[0])
		for q in pts:
			while route[-1].distance_to(q) > STEP:
				route.append(route[-1] + (q - route[-1]).normalized() * STEP)
		if along > 0.0:
			at = mini(int(along / STEP), route.size() - 2)
			along = 0.0


func _way(i: int) -> Vector3:
	var w := route[mini(i + 1, route.size() - 1)] - route[maxi(i - 1, 0)]
	w.y = 0.0
	return w.normalized() if w.length_squared() > 0.001 else Vector3.FORWARD


func _narrowest(r: Vector4) -> Vector2:
	return Vector2(minf(r.x, r.z), minf(r.y, r.w))


## Which side is free for longest, and for how long?
func _look() -> void:
	var here := truck.global_position
	while at < route.size() - 2 and (here - route[at]).dot(_way(at)) > STEP * 0.5:
		at += 1
	_plan()
	var last := mini(at + int(VIEW / STEP), route.size() - 2)
	while room.size() <= last:
		var i := room.size()
		room.append(_narrowest(tm.room_beside(route[i], route[i + 1], 8.0)) if i >= at else Vector2.ZERO)
	# The other cars, by how far along the route and beside it they are.
	var seen: Array[Array] = []
	for d: RoadUser in tm.drivers:
		_note(d, d.fwd * d.speed, seen)
	for c in tm.cars:
		if c.controller == null and c != truck:
			var u := RoadUser.new()
			u.pos = c.global_position
			u.fwd = c.heading()
			u.half_length = c.half_extents.z
			u.half_width = c.half_extents.x
			_note(u, c.linear_velocity, seen)
	var now := (here - route[at]).dot(_way(at).cross(Vector3.UP))
	var best := -INF
	for k in range(-28, 17):
		var o := k * 0.25
		var clear := VIEW
		var why := "open street"
		var on := 0.0
		for i in range(at + 1, last + 1):
			if absf(o) > 0.3 and (o - truck.half_extents.x - 0.2 < -room[i].x or o + truck.half_extents.x + 0.2 > room[i].y):      # the lane itself always fits
				clear = (i - at) * STEP - truck.half_extents.z
				why = "the curb"
				break
		for s in seen:
			if absf(s[1] - o) < s[3] + truck.half_extents.x + 0.35 and s[0] > 0.0:
				var gap: float = s[0] - s[2] - truck.half_extents.z
				var pace: float = s[4]
				gap = gap + pace * 2.0 if pace > 0.0 else gap / (1.0 - pace / PACE)
				if gap < clear:
					clear = gap
					on = maxf(pace, 0.0)
					why = s[5]
		var score := clear - absf(o - now) * 1.5 - absf(o) * 0.5
		if absf(o - now) > 1.5 and clear < 12.0:
			score -= 6.0      # it can't get there any more
		if score > best:
			best = score
			offset = o
			free = clear - on * 2.0
			pace_ahead = on
			blocker = why


func _note(u: RoadUser, vel: Vector3, seen: Array[Array]) -> void:
	if absf(u.pos.y - truck.global_position.y) > 5.0 or u.pos.distance_squared_to(truck.global_position) > 3600.0:
		return
	var best := INF
	var i0 := at
	for i in range(at, mini(at + 18, route.size() - 1)):
		var d := Vector2(u.pos.x - route[i].x, u.pos.z - route[i].z).length_squared()
		if d < best:
			best = d
			i0 = i
	var w := _way(i0)
	var off := (u.pos - route[i0]).dot(w.cross(Vector3.UP))
	if absf(off) > 12.0:
		return
	var along := (i0 - at) * STEP + (u.pos - route[i0]).dot(w) - (truck.global_position - route[at]).dot(_way(at))
	var dot := absf(u.fwd.dot(w))
	var across := absf(u.fwd.cross(w).y)
	var ai := u as AIDriver
	var what := "" if ai == null else " %s at %.1f m/s, %.1f m aside%s, room %s" % [ai.kind, ai.speed, ai._aside, ", in the way" if ai._in_its_way else "", _narrowest(tm.room_beside(ai._point_ahead(0.0), ai._point_ahead(8.0), 6.0)) if ai.pos.distance_to(truck.global_position) < 15.0 else Vector2.ZERO]
	seen.append([along, off, u.half_length * dot + u.half_width * across, u.half_width * dot + u.half_length * across, vel.dot(w), "a car %.1f m to the side%s" % [off, what]])


func _steer() -> void:
	var speed := truck.forward_speed
	var ahead := clampf(4.0 + absf(speed) * 0.45, 5.0, 11.0)
	var i := mini(at + ceili(ahead / STEP), route.size() - 1)
	var to := route[i] + _way(i).cross(Vector3.UP) * offset
	var local := (to - truck.global_position) * truck.global_basis
	local.z -= truck.wheelbase * 0.5
	var dist2 := maxf(local.x * local.x + local.z * local.z, 0.25)
	var steer := clampf(atan(2.0 * truck.wheelbase * local.x / dist2) / truck.current_steer_lock(), -1.0, 1.0)
	stuck = stuck + 1 if absf(speed) < 0.3 else 0
	if stuck > 240:
		stuck = 0
		back = 90
	if back > 0:      # wedged, or behind somebody who does not move: back, and once more
		back -= 1
		steer = -steer
	_press("steer_right", maxf(steer, 0.0))
	_press("steer_left", maxf(-steer, 0.0))
	var want := minf(PACE, pace_ahead + sqrt(2.0 * 4.0 * maxf(free - 1.5 - pace_ahead * 0.5, 0.0)) if free > 1.5 + pace_ahead * 0.5 else pace_ahead * 0.85)
	var far := mini(at + 8, route.size() - 1)
	var bend := absf(_way(at).signed_angle_to(_way(far), Vector3.UP))
	if bend > 0.3:
		want = minf(want, sqrt(4.0 * STEP * 8.0 / bend))
	var err := want - speed
	if back > 0:
		want = 0.0
		speed = 1.0
	_press("accelerate", 0.0 if want < 0.4 or err <= 0.0 else minf(0.3 + err * 0.5, 1.0))
	_press("brake", 1.0 if want < 0.4 and speed > 0.3 else minf(-err * 0.3, 1.0) if err < -1.0 else 0.0)


## The game reads the keys in every tick.
func _press(what: String, strength: float) -> void:
	if strength > 0.0:
		Input.action_press(what, strength)
	else:
		Input.action_release(what)
