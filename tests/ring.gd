extends SceneTree
## Once around the Boulevard Périphérique: the AI drives the player's car over a part of it and stays on it.
##   godot --headless --fixed-fps 60 --path . -s tests/ring.gd -- --way=0 --part=3 --of=8
## --way: 0 with the city on the right, 1 with the city on the left. --lane: from the right (default 1). --cars: others on the road (default 0).
## --slips: the slip roads and motorways instead, each from the lane it leaves to the lane it joins.
## --circle=x,z,x,z,inner,outer: once around a large roundabout instead (CIRCLES in tests/test_all.gd), in --lane 0 (the outer one), 1 or 2.
## Prints how far it came and every place where something hit the car, where it stood still, fell or left the road.

class RingDriver:
	extends ParisDriver
	var after := {}            ## The lane that follows each one in the chain.
	func _weight(t: int) -> float:
		return 1.0 if after.get(lane, -1) == roads.turn_to[t] else 0.0


var game: Node
var roads: ParisRoads


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var c: Node = load("res://scripts/autoload/controls.gd").new()
	c.name = "Controls"
	if root.get_node_or_null("Controls") == null:
		root.add_child(c)
	Settings.path = "user://ring_%d.cfg" % OS.get_process_id()       # several may run at once
	var opt := {"way": "0", "part": "0", "of": "1", "lane": "1", "cars": "0", "car": "fiesta"}
	for a in OS.get_cmdline_user_args():
		if a == "--slips":
			opt["slips"] = "1"
		var kv := a.trim_prefix("--").split("=")
		if kv.size() == 2:
			opt[kv[0]] = kv[1]
	game = load("res://scenes/main.tscn").instantiate()
	game.args = {"demo": "1", "hour": "14.5", "cars": opt["cars"], "peds": "0", "car": opt["car"]}
	root.add_child(game)
	for i in 5:
		await physics_frame
	roads = City.paris.roads
	if opt.has("slips"):
		roads.node_lights.fill(ParisRoads.FREE)      # nobody else is about: no waiting for a green light
		var all := _slips()
		for i in range(int(opt["part"]), all.size(), int(opt["of"])):
			var along: float = all[i][1]
			print("slip road %d of %d" % [i, all.size()])
			while all[i][2] - along > 20.0:
				along += await _drive(all[i][0], along, all[i][2]) + 40.0
		DirAccess.remove_absolute(Settings.path)
		quit()
		return
	var sections := _round(int(opt["way"]), int(opt["lane"])) if not opt.has("circle") else _circle((opt["circle"] as String).split_floats(","), int(opt["lane"]))
	if opt.has("circle"):
		roads.node_lights.fill(ParisRoads.FREE)
	var total := 0.0
	for s: Array in sections:
		total += s[2] - s[1]
	var first := total * int(opt["part"]) / int(opt["of"])
	var last := total * (int(opt["part"]) + 1) / int(opt["of"])
	var before := 0.0
	for s: Array in sections:
		var along: float = s[1] + maxf(first - before, 0.0)
		var to: float = minf(s[2], s[1] + last - before)
		while to - along > 20.0:
			along += await _drive(s[0], along, to) + 40.0      # it goes on beyond a place where the car got stuck
		before += s[2] - s[1]
	DirAccess.remove_absolute(Settings.path)
	quit()


## The whole circle as [chain, from, to]: the longest chain of lanes, and what it leaves out from the others. A lane may end at a slip road.
func _round(way: int, k: int) -> Array:
	const CELL := 40.0
	var out := []
	var done := {}
	for chain: PackedInt32Array in chains(way, k):
		var start := -1.0
		var along := 0.0
		var mine := {}
		for l in chain:
			var u := 0.0
			while u < roads.lane_length[l]:
				var p: Vector3 = roads.place_on(l, u)[0]
				var c := Vector2i(floori(p.x / CELL), floori(p.z / CELL))
				mine[c] = true
				if done.has(c):
					if start >= 0.0 and along + u - start > 60.0:
						out.append([chain, start, along + u])
					start = -1.0
				elif start < 0.0:
					start = along + u
				u += 10.0
			along += roads.lane_length[l]
		if start >= 0.0 and along - start > 60.0:
			out.append([chain, start, along])
		for c: Vector2i in mine:
			for x in range(-1, 2):
				for z in range(-1, 2):
					done[c + Vector2i(x, z)] = true
	return out


## One lane of a large roundabout as [chain, from, to].
func _circle(c: PackedFloat64Array, k: int) -> Array:
	var a := Vector2(c[0], c[1])
	var b := Vector2(c[2], c[3])
	var far := func(p: Vector3) -> float:
		var q := Vector2(p.x, p.z)
		return q.distance_to(a if a == b else Geometry2D.get_closest_point_to_segment(q, a, b))
	var ring := {}
	for l in roads.lanes:
		var inside := true
		for i in range(roads.lane_at[l], roads.lane_at[l + 1]):
			var d: float = far.call(roads.lane_points[i])
			if d < c[4] or d > c[5]:
				inside = false
				break
		if inside:
			ring[l] = true
	# Those that go on straight from junction to junction, each circle of them once.
	var chains_ := []
	var done := {}
	for l: int in ring:
		if done.has(l):
			continue
		var chain := PackedInt32Array()
		var at := l
		while at >= 0 and not done.has(at):
			done[at] = true
			chain.append(at)
			var next := -1
			for t in roads.turns[at]:
				if ring.has(roads.turn_to[t]) and (next < 0 or roads.turn_kind[t] == ParisRoads.STRAIGHT):
					next = roads.turn_to[t]
			at = next
		if chain.size() > 4:
			chains_.append(chain)
	chains_.sort_custom(func(x: PackedInt32Array, y: PackedInt32Array) -> bool: return far.call(roads.lane_points[roads.lane_at[x[1]]]) > far.call(roads.lane_points[roads.lane_at[y[1]]]))
	if k >= chains_.size():
		return []
	var long := 0.0
	for l: int in chains_[k]:
		long += roads.lane_length[l]
	return [[chains_[k], 0.0, long]]


## All lanes for fast traffic that are not on the ring as [chain, from, to]. A chain begins and ends with 80 m of the road that it leaves or joins.
func _slips() -> Array:
	const JOIN := 80.0
	var from := {}            # a lane that leads to each one, best a fast one
	for l in roads.lanes:
		for t in roads.turns[l]:
			var to := roads.turn_to[t]
			if not from.has(to) or roads.lane_fast[l] and not roads.lane_fast[from[to]]:
				from[to] = l
	var starts: Array[int] = []
	for l in roads.lanes:
		if roads.lane_fast[l] and not roads.on_ring(l):
			if from.has(l) and roads.lane_fast[from[l]] and not roads.on_ring(from[l]):
				starts.push_back(l)
			else:
				starts.push_front(l)
	var out := []
	var done := {}
	for l in starts:
		if done.has(l):
			continue
		var chain := PackedInt32Array([l])
		done[l] = true
		while true:
			var next := -1
			var rest := -1
			for t in roads.turns[chain[-1]]:
				var to := roads.turn_to[t]
				if roads.lane_fast[to] and not roads.on_ring(to) and not done.has(to):
					next = to
				elif not chain.has(to):
					rest = to
			if next < 0:
				if rest >= 0:
					chain.append(rest)
				break
			done[next] = true
			chain.append(next)
		var long := 0.0
		for k in chain:
			long += roads.lane_length[k]
		if chain.size() > 1 and done.get(chain[-1], false) == false:
			long -= maxf(roads.lane_length[chain[-1]] - JOIN, 0.0)
		var start := 0.0
		if from.has(l) and not chain.has(from[l]):
			chain.insert(0, from[l])
			start = maxf(roads.lane_length[from[l]] - JOIN, 0.0)
			long += roads.lane_length[from[l]]
		out.append([chain, start, long])
	return out


## The lanes of the ring one after the other, in each piece of it that hangs together. First the one that goes furthest, then the one with
## the most lanes that the first does not have, and so on: the number `k` of them comes first. Most go around in a circle and have no beginning.
func chains(way: int, k: int) -> Array[PackedInt32Array]:
	var out: Array[PackedInt32Array] = []
	var fed := {}
	for l in roads.lanes:
		if roads.on_ring(l):
			for t in roads.turns[l]:
				if roads.on_ring(roads.turn_to[t]):
					fed[roads.turn_to[t]] = true
	var starts: Array[int] = []
	for l in roads.lanes:
		if roads.on_ring(l):
			if fed.has(l):
				starts.push_back(l)
			else:
				starts.push_front(l)
	var known := {}
	for l in starts:
		if known.has(l):
			continue
		var chain := PackedInt32Array([l])
		var seen := {l: true}
		while true:
			var next := -1
			for t in roads.turns[chain[-1]]:
				if roads.on_ring(roads.turn_to[t]) and not seen.has(roads.turn_to[t]):
					next = roads.turn_to[t]
			if next < 0:
				break
			seen[next] = true
			chain.append(next)
		known.merge(seen)
		out.append(chain)
	# Clockwise or not? Seen from the middle of the city.
	var some: Array[PackedInt32Array] = []
	for chain in out:
		var turn := 0.0
		var long := 0.0
		for l in chain:
			for i in range(roads.lane_at[l], roads.lane_at[l + 1] - 1):
				var a := roads.lane_points[i]
				var b := roads.lane_points[i + 1]
				turn += Vector2(a.x + 600.0, a.z + 200.0).angle_to(Vector2(b.x + 600.0, b.z + 200.0))
				long += a.distance_to(b)
		if (turn > 0.0) == (way == 0) and long > 200.0:
			some.append(chain)
	var sorted: Array[PackedInt32Array] = []
	var had := {}
	while not some.is_empty() and sorted.size() < 8:
		var best := 0
		var most := -1.0
		for i in some.size():
			var fresh := 0.0
			for l in some[i]:
				fresh += 0.0 if had.has(l) else roads.lane_length[l]
			if fresh > most:
				best = i
				most = fresh
		for l in some[best]:
			had[l] = true
		sorted.append(some.pop_at(best))
	sorted.append_array(some)
	sorted.push_front(sorted.pop_at(mini(k, sorted.size() - 1)))
	return sorted


## How long the way from `start` to `to` is (both without the turns between the lanes), with those turns.
func _with_turns(chain: PackedInt32Array, start: float, to: float) -> float:
	var out := to - start
	var along := 0.0
	for i in chain.size() - 1:
		along += roads.lane_length[chain[i]]
		if along < start or along >= to:
			continue
		for t in roads.turns[chain[i]]:
			if roads.turn_to[t] == chain[i + 1]:
				var last: Vector3 = roads.lane_points[roads.lane_at[chain[i] + 1] - 1]
				for p in roads.turn_points.slice(roads.turn_at[t], roads.turn_at[t + 1]) + PackedVector3Array([roads.lane_points[roads.lane_at[chain[i + 1]]]]):
					out += last.distance_to(p)
					last = p
				break
	return out


## Drives from `start` to `to` (m along the chain) and returns how far it came.
func _drive(chain: PackedInt32Array, start: float, to: float) -> float:
	var goal := _with_turns(chain, start, to)
	var from := start
	var at := 0
	while from > roads.lane_length[chain[at]] and at < chain.size() - 1:
		from -= roads.lane_length[chain[at]]
		at += 1
	var tm: ParisTraffic = game.traffic
	var v: Vehicle = game.vehicle
	var old: AIDriver = v.controller
	if old != null:
		tm.drivers.erase(old)
	v.controller = null
	var ai := RingDriver.new()
	ai.id = 100000
	ai.kind = v.preset
	ai.fleet = tm._fleets[v.preset]
	ai.paint = v.paint
	ai.half_length = v.half_extents.z
	ai.half_width = v.half_extents.x
	for i in chain.size() - 1:
		ai.after[chain[i]] = chain[i + 1]
	ai.start_on(tm, chain[at], from)
	game._set_focus(ai.pos)
	game.chunks.load_now()
	City.paris.sync_street(ai.pos)
	v.process_mode = Node.PROCESS_MODE_INHERIT
	v.place(ai.pos + Vector3.UP * v.ride_height, ai.fwd)
	ai.pinned = true
	ai.take_wheel(v)
	tm._forget_obstacle(v)
	tm.drivers.append(ai)
	var last := v.global_position
	var way := 0.0
	var tick := 0
	var still := 0
	var marks := PackedVector3Array()          ## where the car was, second by second
	var fastest := 0.0
	var before := 0.0                          ## its speed a tick ago
	var low := INF
	var high := -INF
	var seen := {}
	var tell := func(what: String, p: Vector3) -> void:
		var key := "%s %d %d" % [what.get_slice(" ", 0), floori(p.x / 20.0), floori(p.z / 20.0)]
		if not seen.has(key):
			seen[key] = true
			print("  %s at (%.1f, %.1f, %.1f)" % [what, p.x, p.y, p.z])
	v.knock = 0.0
	v.contact_monitor = true
	v.max_contacts_reported = 4
	while way < goal and tick < 60 * 600:
		await physics_frame
		tick += 1
		if ai.gone:                                 # the game has put the car on the way back already
			tell.call("end of the road", last)
			break
		if tick % 30 == 0:
			game.chunks.load_now()      # faster than real time the threads fall behind
		var p := v.global_position
		way += p.distance_to(last)
		last = p
		var speed := v.linear_velocity.length()
		fastest = maxf(fastest, speed)
		if tick > 60:
			if before - speed > 2.0:                # no brake does that within a tick
				var what := v.get_colliding_bodies().map(func(b: Node3D) -> String: return "%s of layer %d at (%.1f, %.1f, %.1f)" % [b.get_class(), b.collision_layer, b.global_position.x, b.global_position.y, b.global_position.z])
				tell.call("hit from %.0f to %.0f m/s (%s)" % [before, speed, ", ".join(what) if not what.is_empty() else "the city"], p)
			if v.knock > 0.8:
				tell.call("knock %.1f m/s" % v.knock, p)
			if v.thump > 0.02:
				tell.call("thump %.0f cm" % (v.thump * 100.0), p)
			var off: float = p.y - v.ride_height - ai._point_ahead(0.0).y
			if absf(off) > 0.45:
				tell.call("height off by %.1f m" % off, p)
		before = speed
		v.knock = 0.0
		v.thump = 0.0
		if tick % 60 == 0:
			marks.append(p)
		still = still + 1 if marks.size() > 12 and marks[-12].distance_to(p) < 12.0 else 0
		if still > 60 or not is_instance_valid(v) or p.y < -20.0:
			tell.call("stuck", p)
			break
		var ground := City.ground_height(p.x, p.z)
		low = minf(low, p.y - ground)
		high = maxf(high, p.y - ground)
	var begin := _start_of(chain, start)
	var end := _start_of(chain, to)
	if way >= goal and Vector2(end.x, end.z).distance_to(Vector2(last.x, last.z)) > 100.0:
		print("  astray at (%.0f, %.0f, %.0f) instead of (%.0f, %.0f)" % [last.x, last.y, last.z, end.x, end.z])
	print("way %.0f m of %.0f, %.1f m/s on average, %.1f at most; from (%.0f, %.0f) to (%.0f, %.0f); %.1f m below the ground to %.1f above" % [way, goal, way / tick * 60.0, fastest,
		begin.x, begin.z, last.x, last.z, -low, high])
	return way * (to - start) / goal


func _start_of(chain: PackedInt32Array, along: float) -> Vector3:
	for l in chain:
		if along <= roads.lane_length[l]:
			return roads.place_on(l, along)[0]
		along -= roads.lane_length[l]
	return Vector3.ZERO
