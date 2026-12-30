extends SceneTree
## Does the traffic flow? The AI drives the player's car for 150 s from a place, among 120 others:
##   godot --headless --fixed-fps 60 --path . -s tests/flow.gd -- --at=-4639,-2559
## Prints how far it came, its longest stop and where, then the mean speed of all cars and which share of them has waited for more than 30 and 60 s,
## for how many seconds in all cars stood on a junction (each for more than 8 s: they are in the way of the others there), who gave up,
## how many cars drove past a red light and how many stood in each other (tests/road_faults.gd). One car tells little: the same start gives 20 s one time and 100 s the next. Compare the shares over some 30 places.
## `--at-the-line` lets all cars wait at the painted lines, also where they are in the way of others there (ParisRoads.lane_back), to compare.
## `--old-lights` gives all traffic lights the same times and clocks that don't know of each other, as until 2026-12-28 (tools/paris/lights.py).
## `--every-joint` lets them wait for a free way out at joints where nobody crosses, too (ParisRoads.turn_free).
## `--one-by-one` lets them ask for every junction on its own, also where they can lock each other up in between (tools/paris/groups.py).
## What a jam looks like, `--jam` tells: every car around, whom it waits for and the state of its junction.
## `--where` lists the junctions before which cars wait longest, and why: how many seconds of waiting beyond the first 20 of every car.

const SECONDS := 150


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	if root.get_node_or_null("Controls") == null:
		var c: Node = load("res://scripts/autoload/controls.gd").new()
		c.name = "Controls"
		root.add_child(c)
	Settings.path = "user://flow_%d.cfg" % OS.get_process_id()       # several may run at once
	var at := "106,107"
	var tell := false
	var ask := "--where" in OS.get_cmdline_user_args()
	var blame := {}
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--at="):
			at = a.trim_prefix("--at=")
		tell = tell or a == "--jam"
	var game: Node = load("res://scenes/main.tscn").instantiate()
	game.args = {"at": at, "demo": "1", "hour": "14.5", "cars": "120", "peds": "200", "car": "fiesta"}
	root.add_child(game)
	if "--at-the-line" in OS.get_cmdline_user_args():
		City.paris.roads.lane_back.fill(0.0)
		for d: AIDriver in game.traffic.drivers:      # They have planned their first junctions already.
			for w: ParisDriver.Way in d.pending:
				w.back = 0.0
	if "--one-by-one" in OS.get_cmdline_user_args():
		City.paris.roads.lane_inner.fill(0)
		City.paris.roads.arm_inner.fill(0)
		City.paris.roads.turn_beside.clear()
		for d: AIDriver in game.traffic.drivers:
			for w: ParisDriver.Way in d.pending:
				w.inner = false
	if "--every-joint" in OS.get_cmdline_user_args():
		City.paris.roads.turn_free.fill(0)
	if "--old-lights" in OS.get_cmdline_user_args():
		var r := City.paris.roads
		var old: PackedInt32Array = ParisMap.read("roads.bin")["arm_phase"]
		for i in old.size():
			r.arm_phase[i] = old[i]
		r.node_first.fill(21)
		r.node_second.fill(15)
		for i in r.node_clock.size():
			r.node_clock[i] = i * 17 % 46
	for i in 120:
		await physics_frame
	var last: Vector3 = game.vehicle.global_position
	var where := last
	var way := 0.0
	var stop := 0
	var longest := 0
	var seen := 0
	var speed := 0.0
	var waiting := [0, 0]
	var on_it := 0
	var faults: RefCounted = load("res://tests/road_faults.gd").new()
	for i in 60 * SECONDS:
		await physics_frame
		faults.watch(game.traffic, i)
		var p: Vector3 = game.vehicle.global_position
		way += p.distance_to(last)
		last = p
		stop = stop + 1 if game.vehicle.linear_velocity.length() < 0.3 else 0
		if stop > longest:
			longest = stop
			where = p
		if tell and stop == 45 * 60:
			_tell(game, p)
		if i % 60 == 0 and i > 60 * 30:
			for d: AIDriver in game.traffic.drivers:
				seen += 1
				speed += absf(d.speed)
				waiting[0] += int(d.wait_time > 30.0)
				waiting[1] += int(d.wait_time > 60.0)
				on_it += int(d.wait_time > 8.0 and not d.pending.is_empty() and d.pending[0].entered)
				if ask and d.wait_time > 20.0 and not d.pending.is_empty():
					var why := _why(game, d)
					var n: int = d.pending[0].key.x
					if not blame.has(n):
						blame[n] = {}
					blame[n][why] = blame[n].get(why, 0) + 1
	print("%s: %.0f m, longest stop %.0f s at (%.0f, %.0f) %s; all cars: %.2f m/s, %.2f%% wait for more than 30 s, %.2f%% for more than 60 s; %d s on junctions; gave up: %d; %s"
		% [at, way, longest / 60.0, where.x, where.z, City.paris.street_name(where), speed / seen, 100.0 * waiting[0] / seen, 100.0 * waiting[1] / seen, on_it, game.traffic.give_ups.size(), faults.told()])
	for g: String in game.traffic.give_ups.slice(0, 8) + faults.pairs:
		print("    ", g)
	var worst := blame.keys()
	var total := func(n: int) -> int: return blame[n].values().reduce(func(a: int, b: int) -> int: return a + b, 0)
	worst.sort_custom(func(a: int, b: int) -> bool: return total.call(a) > total.call(b))
	for n: int in worst.slice(0, 6):
		var c := City.paris.roads.node[n]
		print("    %d s at junction %d (%.0f, %.0f) %s: %s" % [total.call(n), n, c.x, c.z, City.paris.street_name(c), blame[n]])
	DirAccess.remove_absolute(Settings.path)
	quit()


## What a driver before or on a junction waits for.
func _why(game: Node, d: AIDriver) -> String:
	var r := City.paris.roads
	var w := d.pending[0] as ParisDriver.Way
	if w.entered:
		return "on it"
	if d.held > 0.0 and d.pos.distance_to(r.lane_points[r.lane_at[r.turn_from[w.turn] + 1] - 1]) > w.back + d.half_length + 3.0:
		return "behind others"
	if r.node_lights[w.key.x] == 1 and r.light(w.key.x, r.arm_phase[w.arm_in], game.traffic.time) == ParisRoads.RED:
		return "red"
	var c: Variant = game.traffic._crossings.get(w.key)
	if c != null:
		for h: Array in c.holders:
			if h[0] != d and not game.traffic._compatible(h[1], w):
				return "another car on it"
	if game.traffic._exit_blocked(w, d):
		return "way out full"
	return "people" if game.traffic.arm_blocked(w.arm_in, d.path[w.stop], d._bulk()) else "its turn"


func _tell(game: Node, p: Vector3) -> void:
	var r := City.paris.roads
	print("  the car has stood for 45 s at (%.1f, %.1f) %s" % [p.x, p.z, City.paris.street_name(p)])
	for d: AIDriver in game.traffic.drivers:
		if d.pos.distance_to(p) > 40.0 or d.wait_time < 5.0:
			continue
		var at := ""
		if not d.pending.is_empty():
			var w := d.pending[0] as ParisDriver.Way
			at = "junction %d, turn %d%s%s" % [w.key.x, w.turn, ", inside" if w.entered else "", ", its way out is full" if game.traffic._exit_blocked(w, d) else ""]
			if r.node_lights[w.key.x] == 1:
				at += ", light %d" % r.light(w.key.x, r.arm_phase[w.arm_in], game.traffic.time)
			var c: Variant = game.traffic._crossings.get(w.key)
			if c != null and not w.granted:
				for h: Array in c.holders:
					if r.conflict((h[1] as ParisDriver.Way).turn, w.turn):
						at += ", waits for %d" % h[0].id
		print("    %d%s %s (%.1f, %.1f) facing (%.2f, %.2f), has waited %.0f s, %.0f of them behind something; %s"
			% [d.id, " (the player's)" if d.vehicle == game.vehicle else "", d.kind, d.pos.x, d.pos.z, d.fwd.x, d.fwd.z, d.wait_time, d.held, at])
