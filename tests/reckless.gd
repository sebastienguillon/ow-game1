extends SceneTree
## Do people keep out of the way? The player's car races through the streets of Paris for 60 s, past red lights and without ever braking, and no other car is about:
##   godot --headless --fixed-fps 60 --path . -s tests/reckless.gd -- --at=106,107 --speed=16
## Prints how many people it hit, how many of them walked into it (from the side), how many stepped off the curb right before it, how often
## someone ran, and what the crowd costs. `--beside=3.5` drives that far to the right of the lane, on the sidewalk in many a street.
## `--calm` lets the AI drive as it always does: then hardly anyone should run.

const SECONDS := 60


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	if root.get_node_or_null("Controls") == null:
		var c: Node = load("res://scripts/autoload/controls.gd").new()
		c.name = "Controls"
		root.add_child(c)
	Settings.path = "user://reckless_%d.cfg" % OS.get_process_id()       # several may run at once
	var at := "106,107"
	var speed := 16.0
	var beside := 0.0
	var calm := false
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--at="):
			at = a.trim_prefix("--at=")
		elif a.begins_with("--speed="):
			speed = float(a.trim_prefix("--speed="))
		elif a.begins_with("--beside="):
			beside = float(a.trim_prefix("--beside="))
		calm = calm or a == "--calm"
	var game: Node = load("res://scenes/main.tscn").instantiate()
	game.args = {"at": at, "demo": "1", "hour": "14.5", "cars": "60" if calm else "0", "peds": "400", "car": "fiesta"}
	root.add_child(game)
	for i in 120:
		await physics_frame
	var v: Vehicle = game.vehicle
	var peds: PedestrianManager = game.peds
	var roads := City.paris.roads
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	var count := {"hit": 0, "ran": 0, "stepped": 0, "walked in": 0}
	peds.startled.connect(func(_p: Vector3, _woman: bool, hit: bool) -> void: count["ran"] += int(not hit))
	var path := PackedVector3Array()
	var lane: int = roads.lanes_near(v.global_position, 60.0)[0]
	path.append_array(roads.lane_points.slice(roads.lane_at[lane], roads.lane_at[lane + 1]))
	if not calm:
		game.demo = false
		game.traffic.evict_driver(v)      # a reckless player is at the wheel
		v.place(path[0] + Vector3.UP * v.ride_height, path[1] - path[0])
	var next := 1
	var crossing := peds._crossing.duplicate()
	var state := peds.state.duplicate()
	var cost := 0.0
	var worst := 0.0
	var way := 0.0
	var was := v.global_position       # half a second ago
	var fair := 60                     # until this tick no hit counts
	var stuck := 0
	for tick in 60 * SECONDS:
		if not calm:
			while next >= path.size() - 1 or path.size() - next < 4:
				var t := roads.turns[lane]
				if t.is_empty():
					break
				var best := t[rng.randi_range(0, t.size() - 1)]
				for k in t:
					if roads.turn_kind[k] == ParisRoads.STRAIGHT and rng.randf() < 0.8:
						best = k
				path.append_array(roads.turn_points.slice(roads.turn_at[best], roads.turn_at[best + 1]))
				lane = roads.turn_to[best]
				path.append_array(roads.lane_points.slice(roads.lane_at[lane], roads.lane_at[lane + 1]))
			var p := v.global_position
			while next < path.size() - 1 and Vector2(path[next].x - p.x, path[next].z - p.z).length() < 5.0:
				next += 1
			var along := path[next] - path[next - 1]
			along.y = 0.0
			var to := path[next] + along.normalized().cross(Vector3.UP) * beside - p
			to.y = 0.0
			var facing := -v.global_basis.z
			var angle := Vector2(facing.x, facing.z).angle_to(Vector2(to.x, to.z))
			v.angular_velocity.y = clampf(-angle * 5.0, -2.5, 2.5)
			var vel := Vector3(facing.x, 0.0, facing.z).normalized() * speed
			if absf(angle) > 0.5:
				vel *= 0.6
			v.linear_velocity = Vector3(vel.x, v.linear_velocity.y, vel.z)
			if tick % 30 == 29:
				if v.global_position.distance_to(was) < 3.0:      # wedged between posts: back to the lane. What happened meanwhile tells nothing.
					stuck += 1
					next = mini(next + 1, path.size() - 2)
					var on := path[next + 1] - path[next]
					v.place(path[next] + Vector3.UP * v.ride_height, on if on.length() > 0.1 else -v.global_basis.z)
					fair = tick + 90
				was = v.global_position
		await physics_frame
		assert(calm or v.controller == null and peds.player_vehicle == v)
		way += v.linear_velocity.length() / 60.0
		cost += peds.last_ms
		worst = maxf(worst, peds.last_ms)
		var dir := v.linear_velocity.normalized()
		for i in peds.state.size():
			if peds.state[i] == PedestrianManager.WALKING and peds._crossing[i] == 1 and crossing[i] == 0 and state[i] == PedestrianManager.WALKING:
				var d := peds.pos[i] - v.global_position
				var ahead := d.dot(dir)
				if ahead > 0.0 and ahead < speed * 2.0 and absf(d.dot(dir.cross(Vector3.UP))) < 9.0:
					count["stepped"] += 1
			elif peds.state[i] == PedestrianManager.DOWN and state[i] == PedestrianManager.WALKING:
				var d := v.global_basis.inverse() * (peds.pos[i] - v.global_position)
				if tick < fair or v.global_position.distance_to(was) < (tick % 30) * 0.1:
					continue
				count["hit"] += 1
				if absf(d.x) > v.half_extents.x and absf(d.z) < v.half_extents.z:
					count["walked in"] += 1
		crossing = peds._crossing.duplicate()
		state = peds.state.duplicate()
	print("%s%s: %.0f m; hit %d (%d walked into the car), stepped off the curb before it %d, ran %d; stuck %d times; crowd %.2f ms per tick, worst %.2f"
		% [at, " calm" if calm else " %.0f m/s beside %.1f" % [speed, beside], way, count["hit"], count["walked in"], count["stepped"], count["ran"], stuck, cost / (60 * SECONDS), worst])
	quit()
