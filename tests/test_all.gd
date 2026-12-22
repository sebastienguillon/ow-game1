extends SceneTree
## Headless checks for the city, vehicles, player, traffic and pedestrians.
## Run from the project folder (or use run_tests.cmd):
##   tools\godot\Godot_v4.8-stable_win64_console.exe --headless --fixed-fps 60 --path . -s res://tests/test_all.gd

var failures := 0
var world: Node3D


func _initialize() -> void:
	_run.call_deferred()


func check(cond: bool, msg: String) -> void:
	if cond:
		print("  ok    ", msg)
	else:
		failures += 1
		print("  FAIL  ", msg)


func frames(n: int) -> void:
	for i in n:
		await physics_frame


func heading_of(n: Node3D) -> float:
	var f := -n.global_transform.basis.z
	return atan2(-f.x, -f.z)


func _run() -> void:
	if root.get_node_or_null("Controls") == null:
		var c: Node = load("res://scripts/autoload/controls.gd").new()
		c.name = "Controls"
		root.add_child(c)
	world = Node3D.new()
	world.name = "World"
	root.add_child(world)
	var ground := StaticBody3D.new()
	ground.collision_layer = Layers.WORLD
	var cs := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(8000.0, 20.0, 8000.0)
	cs.shape = box
	cs.position.y = -10.0
	ground.add_child(cs)
	world.add_child(ground)

	_test_city()
	_test_chunks()
	await _test_vehicles()
	await _test_player()
	await _test_traffic_and_pedestrians()
	world.queue_free()
	await frames(2)
	await _test_game()
	print("\n%d failure(s)" % failures)
	quit(1 if failures > 0 else 0)


func _test_city() -> void:
	print("City")
	var a := City.block_buildings(Vector2i(3, -2))
	var b := City.block_buildings(Vector2i(3, -2))
	check(a.size() == b.size() and a.size() > 0 and a[0]["min"] == b[0]["min"], "layout is deterministic (%d buildings in block 3,-2)" % a.size())
	var counts := {}
	for bz in range(-City.HALF_BLOCKS, City.HALF_BLOCKS):
		for bx in range(-City.HALF_BLOCKS, City.HALF_BLOCKS):
			var z := City.block_zone(Vector2i(bx, bz))
			counts[z] = counts.get(z, 0) + 1
	var names := ["downtown", "midtown", "residential", "industrial", "park"]
	var parts: Array[String] = []
	for z in counts.keys():
		parts.append("%s %d" % [names[z], counts[z]])
	print("    zones: ", ", ".join(parts))
	check(City.block_zone(Vector2i(-4, -5)) == City.Zone.DOWNTOWN, "spawn block is downtown")
	check(is_equal_approx(City.ground_height(-350.0, -490.0), City.CURB_H), "sidewalk height at the spawn point")
	check(City.ground_height(-350.0, -500.0) == 0.0, "road height on the road")


func _test_chunks() -> void:
	print("Chunks")
	var holder := Node3D.new()
	world.add_child(holder)
	var t0 := Time.get_ticks_usec()
	var built: Array[CityChunk] = []
	for cz in range(-4, 1):
		for cx in range(-4, 1):
			var ch := ChunkBuilder.build(Vector2i(cx, cz))
			holder.add_child(ch)
			built.append(ch)
	var t1 := Time.get_ticks_usec()
	for ch in built:
		ChunkBuilder.add_detail(ch)
	var t2 := Time.get_ticks_usec()
	var tris := 0
	for ch in built:
		var mi := ch.get_node_or_null("City") as MeshInstance3D
		if mi != null:
			tris += mi.mesh.get_faces().size() / 3
	print("    25 downtown chunks: mesh %.2f ms/chunk, trees+collision %.2f ms/chunk, %d triangles total" % [
		(t1 - t0) / 25000.0, (t2 - t1) / 25000.0, tris])
	check((t1 - t0) / 25000.0 < 12.0, "chunk mesh builds fast enough to stream")
	holder.queue_free()


func _test_vehicles() -> void:
	print("Vehicles")
	for kind in ["compact", "sedan", "sports", "van"]:
		var v := VehicleFactory.create(kind, Color.WHITE)
		world.add_child(v)
		v.place(Vector3(0.0, 0.8, 0.0), Vector3.FORWARD)
		await frames(90)
		check(v.grounded_wheels == 4 and absf(v.linear_velocity.y) < 0.05, "%s settles on its 4 wheels (height %.2f)" % [kind, v.global_position.y])

		# Straight line
		v.throttle = 1.0
		var t := 0.0
		var t100 := -1.0
		for i in 60 * 20:
			await physics_frame
			t += 1.0 / 60.0
			if t100 < 0.0 and v.forward_speed * 3.6 >= 100.0:
				t100 = t
		var top := v.forward_speed * 3.6
		v.throttle = 0.0
		var start := v.global_position
		var v0 := v.forward_speed
		v.brake_input = 1.0
		var n := 0
		while v.forward_speed > 0.5 and n < 900:
			await physics_frame
			n += 1
		var braking := start.distance_to(v.global_position)
		v.brake_input = 0.0
		print("    %s: 0-100 km/h in %.1f s, %.0f km/h after 20 s, brakes from %.0f km/h in %.0f m" % [kind, t100, top, v0 * 3.6, braking])
		check(t100 > 0.0 and t100 < 13.0, "%s accelerates" % kind)
		check(not v.is_flipped(), "%s stays upright at top speed" % kind)

		# Steady full-lock corner at 16 m/s
		v.place(Vector3(0.0, 0.7, 0.0), Vector3.FORWARD)
		await frames(20)
		await _reach(v, 16.0)
		var yaw0 := heading_of(v)
		var turned := 0.0
		var prev := yaw0
		for i in 180:
			v.steer_input = 1.0
			v.throttle = clampf((16.0 - v.forward_speed) * 0.5, 0.0, 1.0)
			await physics_frame
			var h := heading_of(v)
			turned += absf(wrapf(h - prev, -PI, PI))
			prev = h
		var radius := 16.0 * 3.0 / maxf(turned, 0.01)
		print("    %s: full lock at 16 m/s turns %.0f deg in 3 s (radius ~%.0f m), speed now %.1f" % [kind, rad_to_deg(turned), radius, v.forward_speed])
		check(not v.is_flipped() and turned > deg_to_rad(90.0), "%s corners without rolling over" % kind)
		v.steer_input = 0.0

		# Slalom at 33 m/s
		v.place(Vector3(0.0, 0.7, 0.0), Vector3.FORWARD)
		await frames(20)
		await _reach(v, 33.0)
		var worst_tilt := 0.0
		for i in 150:
			v.steer_input = 1.0 if (i / 30) % 2 == 0 else -1.0
			v.throttle = 0.6
			await physics_frame
			worst_tilt = maxf(worst_tilt, rad_to_deg(acos(clampf(v.global_transform.basis.y.dot(Vector3.UP), -1.0, 1.0))))
		print("    %s: slalom at 120 km/h, worst body tilt %.0f deg" % [kind, worst_tilt])
		check(not v.is_flipped() and worst_tilt < 45.0, "%s survives a high-speed slalom" % kind)
		v.steer_input = 0.0

		# Handbrake turn at 20 m/s
		v.place(Vector3(0.0, 0.7, 0.0), Vector3.FORWARD)
		await frames(20)
		await _reach(v, 20.0)
		var y0 := heading_of(v)
		v.throttle = 0.0
		v.handbrake = true
		v.steer_input = 1.0
		await frames(72)
		v.handbrake = false
		v.steer_input = 0.0
		var spun := absf(wrapf(heading_of(v) - y0, -PI, PI))
		print("    %s: handbrake turn from 72 km/h rotates %.0f deg in 1.2 s" % [kind, rad_to_deg(spun)])
		check(not v.is_flipped() and spun > deg_to_rad(45.0), "%s drifts with the handbrake" % kind)
		v.queue_free()
		await frames(2)


func _reach(v: Vehicle, speed: float) -> void:
	var n := 0
	while v.forward_speed < speed and n < 900:
		v.throttle = 1.0
		await physics_frame
		n += 1
	v.throttle = 0.0


func _test_player() -> void:
	print("Player")
	var p := Player.new()
	world.add_child(p)
	p.teleport(Vector3(80.0, 0.0, 0.0))
	await frames(10)
	check(p.grounded, "player stands on the ground")
	var start := p.global_position
	Input.action_press("move_forward")
	await frames(120)
	Input.action_release("move_forward")
	var walked := start.distance_to(p.global_position)
	check(walked > 6.0 and walked < 12.0, "player jogs forward (%.1f m in 2 s)" % walked)

	# A curb: the player should step up onto a 0.15 m slab.
	var slab := StaticBody3D.new()
	slab.collision_layer = Layers.WORLD
	var cs := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(10.0, City.CURB_H, 10.0)
	cs.shape = box
	slab.add_child(cs)
	world.add_child(slab)
	slab.position = Vector3(80.0, City.CURB_H * 0.5, -20.0)
	p.teleport(Vector3(80.0, 0.0, -10.0))
	await frames(5)
	Input.action_press("move_forward")
	await frames(90)
	Input.action_release("move_forward")
	check(absf(p.global_position.y - City.CURB_H) < 0.02 and p.global_position.z < -16.0, "player steps up a curb (y %.2f)" % p.global_position.y)
	slab.queue_free()

	# A car driving into a standing player knocks them down and keeps going.
	p.teleport(Vector3(80.0, 0.0, -60.0))
	var v := VehicleFactory.create("sedan", Color.WHITE)
	world.add_child(v)
	v.place(Vector3(80.0, 0.6, 0.0), Vector3.FORWARD)
	await frames(20)
	var before := 0.0
	var after := 99.0
	for i in 400:
		v.throttle = clampf((14.0 - v.forward_speed) * 0.5, 0.0, 1.0)
		await physics_frame
		var dz := v.global_position.z - p.global_position.z
		if dz > 6.0:
			before = v.forward_speed
		elif dz > -6.0:
			after = minf(after, v.forward_speed)
		if dz < -10.0:
			break
	check(p.stun > 0.0 or not p.grounded or p.global_position.distance_to(Vector3(80.0, 0.0, -60.0)) > 3.0, "the player is knocked down")
	check(after > before * 0.6, "the car is not stopped dead by the player (%.1f -> %.1f m/s)" % [before, after])
	v.queue_free()
	p.queue_free()
	await frames(2)


## The real game scene: walk to the car, get in, drive, get out.
func _test_game() -> void:
	print("Game")
	var game: Node = load("res://scenes/main.tscn").instantiate()
	root.add_child(game)
	await frames(30)
	var p: Player = game.player
	check(p.grounded and absf(p.global_position.y - City.CURB_H) < 0.02, "player spawns on the sidewalk")
	check(game.nearest_vehicle(2.6) == null, "the car is not in reach from the spawn point")
	Input.action_press("move_forward")
	await frames(25)
	Input.action_release("move_forward")
	await frames(10)
	check(game.nearest_vehicle(2.6) != null, "walking toward the curb brings the car in reach")
	game._toggle_vehicle()
	check(game.vehicle != null and not p.is_inside_tree(), "the player gets in the car")
	Input.action_press("accelerate")
	await frames(150)
	Input.action_release("accelerate")
	var v: Vehicle = game.vehicle
	check(v.forward_speed > 12.0, "the player drives away (%.0f km/h after 2.5 s)" % (v.forward_speed * 3.6))
	Input.action_press("brake")
	var n := 0
	while v.forward_speed > 0.5 and n < 300:
		await physics_frame
		n += 1
	Input.action_release("brake")
	await frames(5)
	game._toggle_vehicle()
	await frames(10)
	check(game.vehicle == null and p.is_inside_tree() and p.global_position.distance_to(v.global_position) < 4.0, "the player gets out next to the car")
	check(p.grounded, "and lands on their feet")
	game.queue_free()
	await frames(2)


func _test_traffic_and_pedestrians() -> void:
	print("Traffic and pedestrians (90 s around downtown, with curbs and buildings)")
	var focus := Vector3(-350.0, 0.0, -450.0)
	var cm := ChunkManager.new()
	cm.view_radius = 3
	cm.full_radius = 3
	world.add_child(cm)
	cm.focus = focus
	cm.load_now()
	var tm := TrafficManager.new()
	world.add_child(tm)
	tm.focus = focus
	tm.spawn_min = 15.0
	tm.spawn_max = 260.0
	tm.target_count = 24
	var pm := PedestrianManager.new()
	world.add_child(pm)
	pm.focus = focus
	pm.target_count = 30
	await frames(60)
	var speed_sum := 0.0
	var speed_n := 0
	var phys_worst := 0.0
	var start_pos := {}
	for s in 90:
		await frames(60)
		phys_worst = maxf(phys_worst, Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0)
		for v in tm.cars:
			var ai := v.controller as AIDriver
			if ai != null and not ai.gave_up:
				speed_sum += absf(v.forward_speed)
				speed_n += 1
		if s == 10:
			for p in pm.peds:
				start_pos[p] = p.global_position
	var ai_alive := 0
	var gave_up := 0
	var flipped := 0
	for v in tm.cars:
		var ai := v.controller as AIDriver
		if ai != null:
			if ai.gave_up:
				gave_up += 1
			else:
				ai_alive += 1
		if v.is_flipped():
			flipped += 1
	var avg := speed_sum / maxf(speed_n, 1.0)
	print("    %d cars: %d driving, %d gave up, %d flipped; average speed %.1f m/s; physics step worst %.1f ms" % [
		tm.cars.size(), ai_alive, gave_up, flipped, avg, phys_worst])
	check(avg > 4.0, "traffic keeps moving")
	check(gave_up <= tm.cars.size() / 5, "few cars get stuck or lost")
	check(flipped == 0, "no car flips over")
	var walked := 0
	var on_ground := 0
	for p in pm.peds:
		if start_pos.has(p) and (start_pos[p] as Vector3).distance_to(p.global_position) > 10.0:
			walked += 1
		if p.global_position.y >= -0.01 and p.global_position.y <= City.CURB_H + 0.01:
			on_ground += 1
	check(walked >= start_pos.size() * 0.7, "pedestrians walk (%d of %d moved > 10 m)" % [walked, start_pos.size()])
	check(on_ground == pm.peds.size(), "pedestrians stay on the ground")

	# Knock-down: a car hitting a standing pedestrian.
	var ped: Pedestrian = pm.peds[0]
	ped.speed = 0.0
	ped.set_physics_process(false)
	pm.focus = Vector3(400.0, 0.0, 400.0)   # open ground outside the loaded chunks
	ped.global_position = Vector3(400.0, 0.0, 400.0)
	var hp := ped.global_position
	var v := VehicleFactory.create("sedan", Color.WHITE)
	world.add_child(v)
	v.place(Vector3(hp.x, 0.6, hp.z + 30.0), Vector3.FORWARD)
	v.linear_velocity = Vector3(0.0, 0.0, -15.0)
	await frames(150)
	check(not is_instance_valid(ped) or not pm.peds.has(ped), "a pedestrian hit at speed is knocked down")
	v.queue_free()
	tm.queue_free()
	pm.queue_free()
	cm.queue_free()
	await frames(2)
