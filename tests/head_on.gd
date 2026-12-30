extends SceneTree
## Do drivers avoid a head-on crash? Again and again the player's car comes at a driver along that driver's own lane, from 50 m away, and never gives way:
##   godot --headless --fixed-fps 60 --path . -s tests/head_on.gd -- --at=106,107 --speed=14
## Prints in how many cases they crashed and how fast both came together then. `--beside=-3` comes 3 m beside the lane instead (to the driver's left),
## as in the next lane: then nobody should be alarmed. `--tell` prints every case. Afterwards it follows the driver for 3 s: does the car run into something on the way back?

const TRIES := 24


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	if root.get_node_or_null("Controls") == null:
		var c: Node = load("res://scripts/autoload/controls.gd").new()
		c.name = "Controls"
		root.add_child(c)
	Settings.path = "user://head_on_%d.cfg" % OS.get_process_id()       # several may run at once
	var at := "106,107"
	var speed := 14.0
	var beside := 0.0
	var tell := false
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--at="):
			at = a.trim_prefix("--at=")
		elif a.begins_with("--speed="):
			speed = float(a.trim_prefix("--speed="))
		elif a.begins_with("--beside="):
			beside = float(a.trim_prefix("--beside="))
		tell = tell or a == "--tell"
	var game: Node = load("res://scenes/main.tscn").instantiate()
	game.args = {"at": at, "demo": "1", "hour": "14.5", "cars": "140", "peds": "200", "car": "fiesta"}
	root.add_child(game)
	for i in 120:
		await physics_frame
	var v: Vehicle = game.vehicle
	var tm: TrafficManager = game.traffic
	game.demo = false
	tm.evict_driver(v)
	tm.camera = null      # it does not follow these jumps, and cars out of its sight go back on rails too soon
	var struck := 0
	var down := [0]
	game.peds.startled.connect(func(_p: Vector3, _woman: bool, hit: bool) -> void: down[0] += int(hit))
	var tried := {}
	var tries := 0
	var crashes := 0
	var others := 0
	var impact := 0.0
	var alarmed := 0
	var on_curb := 0
	var cost := 0.0
	var ticks := 0
	var home := v.global_transform
	for tick in 60 * 240:
		if tries >= TRIES:
			break
		await physics_frame
		var who: AIDriver = null
		var line := PackedVector3Array()
		for d in tm.drivers:
			if d.vehicle == null or d.vehicle == v or d.speed < 6.0 or d.over > 0.0 or tried.get(d.id, -9999) > tick - 900 or d.pos.distance_to(tm.focus) > 50.0:
				continue
			line.clear()
			for k in 30:      # its way for the next 58 m, and 10 m behind it
				line.append(d._point_ahead(58.0 - k * 2.0))
			if line[0].distance_to(d.pos) < 54.0:      # a bend: they would not see each other
				continue
			var way := (line[1] - line[0]).normalized()
			var from := line[4] + way.cross(Vector3.UP) * beside
			if tm._physics_blocked(from + Vector3.UP * 0.5, way, 3.0, 1.0):
				continue
			var free := true
			for o in tm.drivers:      # nobody in between
				for k in range(0, 26, 2):
					free = free and (o == d or o.pos.distance_to(line[k] + way.cross(Vector3.UP) * beside) > 3.5 + o.over)
			if not free:
				continue
			who = d
			break
		if who == null:
			continue
		tried[who.id] = tick
		tries += 1
		var last := (line[line.size() - 1] - line[line.size() - 2]).normalized()
		line.append(line[line.size() - 1] + last * 60.0)
		var next := 5
		var at_side := func(k: int) -> Vector3: return line[k] + (line[k] - line[k - 1]).normalized().cross(Vector3.UP) * beside
		var start: Vector3 = at_side.call(4)
		v.place(start + Vector3.UP * v.ride_height, at_side.call(5) - start)
		var result := "passed"
		var feared := false
		var most := 0.0
		var past := 0
		var story := ""
		var beside_it := 0.0
		for t in 60 * 6:
			var p := v.global_position
			while next < line.size() - 1 and Vector2(line[next].x - p.x, line[next].z - p.z).length() < 4.0 + absf(beside):
				next += 1
			var to: Vector3 = at_side.call(next) - p
			to.y = 0.0
			to = to.normalized()
			v.angular_velocity.y = clampf(-Vector2(-v.global_basis.z.x, -v.global_basis.z.z).angle_to(Vector2(to.x, to.z)) * 6.0, -2.5, 2.5)
			v.linear_velocity = Vector3(to.x * speed, v.linear_velocity.y, to.z * speed)
			var before: Vector3 = who.vehicle.linear_velocity if who.vehicle != null else Vector3.ZERO
			await physics_frame
			cost += tm.last_ms
			ticks += 1
			if who.vehicle == null:
				result = "lost"
				break
			if "alarm" in who and who.get("alarm") > 0.0:
				feared = true
			if tell and t % 15 == 0:
				story += " %.0f:%.1f%s@%.0f" % [v.global_position.distance_to(who.pos), who.distance_to_path(), "!" if feared else "", who.speed]
			beside_it = maxf(beside_it, who.distance_to_path())
			if absf(City.ground_height(who.pos.x, who.pos.z) - City.ground_height(who._point_ahead(0.0).x, who._point_ahead(0.0).z)) > 0.12:
				most = 1.0
			if TrafficManager._boxes_overlap(who.pos, who.vehicle.heading(), who.half_length, who.half_width, v.global_position, v.heading(), v.half_extents.z + 0.05, v.half_extents.x + 0.05):
				result = "CRASH at %.1f m/s" % (to * speed - before).length()
				crashes += 1
				impact += (to * speed - before).length()
				break
			for c in tm.cars:
				if c != v and c != who.vehicle and TrafficManager._boxes_overlap(c.global_position, c.heading(), c.half_extents.z, c.half_extents.x, v.global_position, v.heading(), v.half_extents.z + 0.05, v.half_extents.x + 0.05):
					result = "another car first"
			if result != "passed":
				others += 1
				break
			if (v.global_position - who.pos).dot(who.fwd) < -4.0:
				past += 1
				if past > 10:
					break
		alarmed += int(feared)
		on_curb += int(most > 0.0)
		if tell:
			print("  %s %s, %.0f m apart, at %.1f m/s, %.1f m beside its path at (%.0f, %.0f), side %s" % [result, "alarmed" if feared else "calm", v.global_position.distance_to(who.pos), who.speed, beside_it, who.pos.x, who.pos.z, "%.1f of %.1f" % [who.get("_aside_to"), who.get("_crash_side")] if "alarm" in who else ""], story)
		v.place(home.origin + Vector3.UP * 0.2, -home.basis.z)
		var last_speed := who.speed
		for i in 180:
			await physics_frame
			if result != "passed" or who.vehicle == null:
				continue
			if last_speed > 4.0 and who.speed < last_speed - 2.0:      # no brakes do that in a tick
				result = "struck"
				struck += 1
				if tell:
					print("    then it hit something at %.1f m/s, %.1f m beside its path at (%.1f, %.1f)" % [last_speed, who.distance_to_path(), who.pos.x, who.pos.z])
			last_speed = who.speed
	var fair := maxi(tries - others, 1)
	print("%s %.0f m/s beside %.1f: %d tries, %d with another car first; %d%% of the rest crashed, at %.1f m/s on average; alarmed %d, on the sidewalk %d, people hit %d, ran into something on the way back %d; traffic %.2f ms per tick"
		% [at, speed, beside, tries, others, 100 * crashes / fair, impact / maxi(crashes, 1), alarmed, on_curb, down[0], struck, cost / maxi(ticks, 1)])
	quit()
