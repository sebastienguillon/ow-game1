extends SceneTree
## Headless checks for the city, vehicles, player, traffic and pedestrians.
## run_tests.cmd runs all groups side by side. For a single one, from the project folder:
##   tools\godot\Godot_v4.8-stable_win64_console.exe --headless --fixed-fps 60 --path . -s res://tests/test_all.gd -- --only=traffic
## Several run one after the other: --only=traffic,crowd.
## Groups: one per vehicle preset, plus city, look, streaming, paint, player, traffic, crowd, game, demo, people, paris, paris_places, paris_map,
## sounds, city_sounds, budgets, distribution, gps.

var failures := 0
var world: Node3D
var _checked_at := 0           # when the last check ended: slow ones say how long they took


func _initialize() -> void:
	_run.call_deferred()


func check(cond: bool, msg: String) -> void:
	var now := Time.get_ticks_msec()
	if now - _checked_at > 1000:
		msg += "  [%.1f s]" % ((now - _checked_at) / 1000.0)
	_checked_at = now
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
	Settings.path = "user://test_settings_%d.cfg" % OS.get_process_id()      # leave the player's alone
	var only := PackedStringArray()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--only="):
			only = a.trim_prefix("--only=").split(",", false)
	var groups := {
		"city": _test_city, "look": _test_look, "streaming": _test_streaming, "paint": _test_paint,
		"player": _test_player, "traffic": _test_traffic, "crowd": _test_crowd,
		"game": _test_game, "demo": _test_demo, "people": _test_people, "paris": _test_paris,
		"paris_places": _test_paris_places, "paris_map": _test_paris_map,
		"sounds": _test_sounds, "city_sounds": _test_city_sounds, "budgets": _test_budgets,
		"distribution": _test_distribution, "gps": _test_gps,
	}
	for kind: String in VehicleFactory.PRESETS:
		groups[kind] = _test_vehicle.bind(kind)
	for name in only:
		if not groups.has(name):
			check(false, "there is a test group called %s" % name)
	for name: String in groups:
		if only.is_empty() or only.has(name):
			world = Node3D.new()
			world.name = "World"
			root.add_child(world)
			print(name.capitalize())
			await groups[name].call()
			world.queue_free()
			await frames(2)
	DirAccess.remove_absolute(Settings.path)
	print("%d failure(s)" % failures)
	for i in 6:                 # the tests run faster than time: let the sound thread end its last sounds
		OS.delay_msec(50)
		await process_frame
	quit(1 if failures > 0 else 0)


## A flat, empty test track.
func _add_ground(center := Vector3.ZERO) -> void:
	var ground := StaticBody3D.new()
	ground.collision_layer = Layers.WORLD
	var cs := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(4000.0, 20.0, 4000.0)
	cs.shape = box
	cs.position = center + Vector3.DOWN * 10.0
	ground.add_child(cs)
	world.add_child(ground)


func _test_paint() -> void:
	var kinds := VehicleFactory.KINDS
	check(VehicleFactory.PALETTES.size() == kinds.size() and VehicleFactory.PAINT_NAMES.size() == kinds.size(), "one named palette per vehicle kind")
	var rg := RandomNumberGenerator.new()
	rg.seed = 1984
	for kind: String in kinds:
		var colors: Array = VehicleFactory.PALETTES.get(kind, [])
		var names: Array = VehicleFactory.PAINT_NAMES.get(kind, [])
		var valid := not colors.is_empty() and colors.size() == names.size()
		var seen := {}
		for i in colors.size():
			var paint: Color = colors[i]
			valid = valid and paint.a == 1.0 and not seen.has(paint) and i < names.size() and not str(names[i]).is_empty()
			seen[paint] = true
		check(valid, "%s: %d unique, opaque, named paints" % [kind, colors.size()])
		if not valid:
			continue
		check(VehicleFactory.default_color(kind) == colors[0], "%s: default belongs to palette" % kind)
		var selectable := true
		for paint: Color in colors:
			var hex := "#" + paint.to_html(false).to_upper()
			selectable = selectable and VehicleFactory.starter_color(kind, hex) == paint
		check(selectable, "%s: every listed swatch can be selected" % kind)
		check(VehicleFactory.starter_color(kind, "") == colors[0] and VehicleFactory.starter_color(kind, "ff00ff") == colors[0], "%s: absent or unlisted colours fall back to the default" % kind)
		var draws_valid := true
		for i in 128:
			draws_valid = draws_valid and colors.has(VehicleFactory.random_color(kind, rg))
		check(draws_valid, "%s: random paints belong to palette" % kind)
	var before := rg.state
	var fiesta_paint: String = VehicleFactory.PAINT_NAMES["fiesta"][1]
	check(VehicleFactory.starter_color("fiesta", fiesta_paint.to_upper()) == VehicleFactory.PALETTES["fiesta"][1], "starter paint can be chosen by name")
	check(VehicleFactory.PALETTES["taxi"].size() == 1 and VehicleFactory.random_color("taxi", rg) == VehicleFactory.default_color("taxi") and rg.state == before, "taxi keeps its fixed livery and does not consume RNG")


func _test_city() -> void:
	var a := City.block_buildings(Vector2i(3, -2))
	var b := City.block_buildings(Vector2i(3, -2))
	check(a.size() == b.size() and a.size() > 0 and a[0]["min"] == b[0]["min"], "layout is deterministic (%d buildings in block 3,-2)" % a.size())
	var counts := {}
	for bz in range(-City.half_blocks, City.half_blocks):
		for bx in range(-City.half_blocks, City.half_blocks):
			var z := City.block_zone(Vector2i(bx, bz))
			counts[z] = counts.get(z, 0) + 1
	var names := ["downtown", "midtown", "residential", "industrial", "park"]
	var parts: Array[String] = []
	for z in counts.keys():
		parts.append("%s %d" % [names[z], counts[z]])
	print("    zones: ", ", ".join(parts))
	check(City.block_zone(Vector2i(-4, -5)) == City.Zone.DOWNTOWN, "the towers stand in the center")
	check(is_equal_approx(City.ground_height(-350.0, -490.0), City.CURB_H), "sidewalk height on the sidewalk")
	check(City.ground_height(-350.0, -500.0) == 0.0, "road height on the road")


	# A bigger map keeps the original city and adds other districts.
	var before: Array = []
	for bz in range(-10, 10):
		for bx in range(-10, 10):
			before.append(City.block_zone(Vector2i(bx, bz)))
	var t0 := Time.get_ticks_usec()
	City.configure(80)
	var ms := (Time.get_ticks_usec() - t0) * 0.001
	var same := true
	var i := 0
	for bz in range(-10, 10):
		for bx in range(-10, 10):
			same = same and City.block_zone(Vector2i(bx, bz)) == before[i]
			i += 1
	check(same, "a 16 x 16 km map has the same city center")
	var downtown := City.zone_map().count(City.Zone.DOWNTOWN)
	check(downtown > counts[City.Zone.DOWNTOWN] * 3, "and more districts (%d downtown blocks, zoned in %.0f ms)" % [downtown, ms])
	City.configure()


func _test_streaming() -> void:
	ChunkBuilder.warm_up()
	var t0 := Time.get_ticks_usec()
	for cz in range(-3, 0):
		for cx in range(-3, 0):
			ChunkBuilder.build(Vector2i(cx, cz))
	print("    %.2f ms per downtown chunk, on a worker thread" % ((Time.get_ticks_usec() - t0) / 9000.0))
	var cm := ChunkManager.new()
	world.add_child(cm)
	cm.focus = Vector3(-1500.0, 0.0, -498.0)
	var light := CityLight.create()
	light.focus = cm.focus
	world.add_child(light)
	cm.light = light
	cm.load_now()
	light.refresh()
	check(_on_light_map(light, cm) == 64, "the light knows the 64 chunks around the player")
	var first: CityChunk = cm.chunks[City.chunk_of(cm.focus)]
	var modelled := first.detail
	check(modelled != null and modelled._instances.size() > modelled.things.size(), "the chunk around the player is modelled in detail")
	check(cm.chunks.size() > 60 and cm.is_loaded_at(cm.focus), "%d chunks loaded at the start" % cm.chunks.size())
	# Drive 1.6 km at 250 km/h, in real time so that the workers get their usual share.
	var worst := 0.0
	var holes := 0
	var solid := true
	var bare := 0
	var steps := 0
	cm.last_ms = 0.0      # loading does not count
	var last := Time.get_ticks_usec()
	while cm.focus.x < 100.0:
		await process_frame
		OS.delay_msec(8)
		var now := Time.get_ticks_usec()
		cm.focus.x += 70.0 * (now - last) * 1e-6
		light.focus = cm.focus
		last = now
		worst = maxf(worst, cm.last_ms)
		solid = solid and cm.is_loaded_at(cm.focus) and cm.is_loaded_at(cm.focus + Vector3(100.0, 0.0, 0.0))
		steps += 1
		var here: CityChunk = cm.chunks.get(City.chunk_of(cm.focus))
		bare += int(here == null or here.detail == null)
		for dz in range(-3, 4):
			for dx in range(-1, 4):
				var k := City.chunk_of(cm.focus) + Vector2i(dx, dz)
				if City.chunk_has_land(k) and not cm.chunks.has(k):
					holes += 1
	check(solid, "there is always collision under and ahead of the player at 250 km/h")
	check(holes == 0, "no missing chunk within 600 m (%d)" % holes)
	check(bare < steps / 20, "and the detail arrives in time (missing around the player in %d of %d frames)" % [bare, steps])
	check(first.detail == null and modelled._instances.is_empty(), "what is left behind goes back to the simple version")
	print("    worst main-thread cost in a frame: %.2f ms" % worst)
	# Turn back: the chunks ahead have taken the place of those behind on the light's map.
	cm.focus.x -= 700.0
	light.focus = cm.focus
	var until := Time.get_ticks_msec() + 5000
	while Time.get_ticks_msec() < until and _on_light_map(light, cm) < 64:
		await process_frame
	check(_on_light_map(light, cm) == 64, "and the light still knows what is around after driving away and back")
	cm.focus = Vector3(City.coast - 5.0, 0.0, 60.0)
	cm.load_now()
	await frames(2)
	check(_height(City.coast - 5.0, 60.0) > 0.1 and _height(City.half_extent, 60.0) < 0.05, "the coast has its promenade and road")
	check(_height(City.coast + 1.0, 60.0) < -50.0, "and ends at the sea")


## How many of the chunks around the focus are on the map that the light is computed from.
func _on_light_map(light: CityLight, cm: ChunkManager) -> int:
	var n := 0
	for dz in range(-4, 4):
		for dx in range(-4, 4):
			var k := City.chunk_of(cm.focus) + Vector2i(dx, dz)
			n += int(light._map_keys[posmod(k.y, 8) * 8 + posmod(k.x, 8)] == k)
	return n


## Height of the ground at (x, z), or -100.
func _height(x: float, z: float) -> float:
	var q := PhysicsRayQueryParameters3D.create(Vector3(x, 50.0, z), Vector3(x, -30.0, z), Layers.WORLD)
	var hit := world.get_world_3d().direct_space_state.intersect_ray(q)
	return -100.0 if hit.is_empty() else (hit["position"] as Vector3).y


func _test_vehicle(kind: String) -> void:
	_add_ground()
	if kind == "landau":
		await _test_far_away(kind)
	if true:
		var v := VehicleFactory.create(kind, Color.WHITE)
		world.add_child(v)
		if kind == "peugeot504":
			check(v.rear_drive and not v.front_drive, "the 504 is rear-wheel drive")
		_check_room(v)
		var model: String = VehicleFactory.preset_of(kind)["model"]
		for part in ["body", "far", "tiny"]:
			if part == "tiny" and not Look.has_car_mesh(model, part):
				continue
			check(_panel_lighting_ok(Look.car_mesh(model, part)),
				"%s %s has no black baked shadows across broad paint panels" % [kind, part])
		v.place(Vector3(0.0, 0.8, 0.0), Vector3.FORWARD)
		await frames(90)
		check(v.grounded_wheels == 4 and absf(v.linear_velocity.y) < 0.05, "%s settles on its 4 wheels (height %.2f)" % [kind, v.global_position.y])
		check(absf(v.global_position.y - v.ride_height) < 0.03, "at the height used for traffic on rails (%.2f)" % v.ride_height)

		# Parked, it goes to sleep, and wakes up when hit.
		v.reset_inputs(true)
		await frames(60)
		check(v.sleeping, "%s sleeps when parked" % kind)
		v.apply_central_impulse(Vector3.RIGHT * v.mass * 3.0)
		await frames(5)
		check(not v.sleeping, "and wakes up when pushed")
		v.reset_inputs()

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


## A corner hidden by a lamp or bumper used to black out an entire boot lid.
## Check wide, upright paint triangles above the sill, leaving recesses and
## small trim free to receive contact shadows. UV.x and COLOR.r match car.gdshader.
func _panel_lighting_ok(mesh: Mesh) -> bool:
	var arrays := mesh.surface_get_arrays(0)
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var sky: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
	var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	if indices.is_empty() or sky.size() != points.size() or uv.size() != points.size():
		return false
	for t in range(0, indices.size(), 3):
		var a := indices[t]
		if roundi(uv[a].x) != 0:
			continue
		var b := indices[t + 1]
		var c := indices[t + 2]
		if (points[a].y + points[b].y + points[c].y) / 3.0 < 0.44:
			continue
		var normal := (points[b] - points[a]).cross(points[c] - points[a])
		if normal.length() > 0.02 and absf(normal.normalized().y) < 0.25:
			if (sky[a].r + sky[b].r + sky[c].r) / 3.0 < 0.15:
				return false
	return true


## Everyone who may sit at the wheel fits between the floor and the roof.
func _check_room(v: Vehicle) -> void:
	var tallest := 0.0
	for who: String in Person.PEOPLE:
		var model := Person.model(who)
		world.add_child(model)
		var anim: AnimationPlayer = model.find_children("*", "AnimationPlayer", true, false)[0]
		var skel: Skeleton3D = model.find_children("*", "Skeleton3D", true, false)[0]
		anim.play("drive", 0.0)
		anim.seek(0.0, true)
		var head := skel.get_bone_global_pose(skel.find_bone("head")).origin - skel.get_bone_global_pose(skel.find_bone("pelvis")).origin
		tallest = maxf(tallest, head.y + 0.17)      # up to the hair
		model.free()
	var seat := v.occupant.position.y
	var roof := 0.0
	for p: Vector3 in v.body_mesh.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]:
		if absf(p.x - v.occupant.position.x) < 0.25 and absf(p.z - v.occupant.position.z) < 0.4:
			roof = maxf(roof, p.y)
	roof -= 0.04      # its thickness
	check(seat + tallest < roof, "%s has room for the tallest driver (%.2f m, roof at %.2f)" % [v.preset, seat + tallest, roof])
	check(seat - CrowdView.SEATED_DEPTH > float(VehicleFactory.preset_of(v.preset)["clearance"]), "and nobody sticks out below")


## Physics must stay stable at the edge of a 20 x 20 km map (32-bit positions).
func _test_far_away(kind: String) -> void:
	_add_ground(Vector3(10000.0, 0.0, 10000.0))
	var v := VehicleFactory.create(kind, Color.WHITE)
	world.add_child(v)
	v.place(Vector3(10000.0, 0.8, 10000.0), Vector3.FORWARD)
	await frames(90)
	var y := v.global_position.y
	var wobble := 0.0
	for i in 60:
		await physics_frame
		wobble = maxf(wobble, absf(v.global_position.y - y))
	check(v.grounded_wheels == 4 and wobble < 0.003, "%s stands still 14 km from the origin (%.1f mm)" % [kind, wobble * 1000.0])
	v.queue_free()


func _reach(v: Vehicle, speed: float) -> void:
	var n := 0
	while v.forward_speed < speed and n < 900:
		v.throttle = 1.0
		await physics_frame
		n += 1
	v.throttle = 0.0


func _test_player() -> void:
	_add_ground()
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
	check(walked > 3.0 and walked < 4.5, "player walks forward (%.1f m in 2 s)" % walked)
	Input.action_press("move_forward")
	Input.action_press("sprint")
	await frames(60)
	var ran := p.velocity.length()
	await frames(150)
	var sprinted := p.velocity.length()
	Input.action_release("move_forward")
	Input.action_release("sprint")
	check(ran > 4.5 and ran < 6.5 and sprinted > 7.5, "runs, and sprints after a while (%.1f, then %.1f m/s)" % [ran, sprinted])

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
	Input.action_press("sprint")
	await frames(90)
	Input.action_release("move_forward")
	Input.action_release("sprint")
	check(absf(p.global_position.y - City.CURB_H) < 0.02 and p.global_position.z < -16.0, "player steps up a curb (y %.2f)" % p.global_position.y)
	slab.queue_free()

	# Sprinting straight into a parked car stops abruptly with recoil, without falling or sprinting in place.
	var parked := VehicleFactory.create("fiesta", Color.WHITE)
	world.add_child(parked)
	parked.place(Vector3(80.0, parked.ride_height, -35.0), Vector3.RIGHT)
	parked.reset_inputs(true)
	await frames(20)
	p.teleport(Vector3(80.0, 0.0, -20.0))
	var bump_hits := [0]
	var bump_cb := func(_at: Vector3, _s: float, on_car: bool) -> void:
		if on_car:
			bump_hits[0] += 1
	p.bumped.connect(bump_cb)
	var fell_on_parked := false
	var saw_recoil := false
	var saw_jolt := false
	Input.action_press("move_forward")
	Input.action_press("sprint")
	for i in 180:
		await physics_frame
		if p.stun > 0.0 or p.visual.clip == "fall":
			fell_on_parked = true
		if p.recoil > 0.0:
			saw_recoil = true
		if p.visual._tilt.length() > 0.04:
			saw_jolt = true
	var held_clip := p.visual.clip
	var held_speed := Vector2(p.velocity.x, p.velocity.z).length()
	Input.action_release("move_forward")
	Input.action_release("sprint")
	p.bumped.disconnect(bump_cb)
	check(not fell_on_parked and p.grounded, "sprinting into a parked car never knocks the player down")
	check(saw_recoil and saw_jolt and bump_hits[0] == 1 and held_speed < 0.5 and held_clip == "idle",
		"running into a parked car stops abruptly with a single braced recoil (bumps %d, clip %s)" % [bump_hits[0], held_clip])

	# Jumping from the ground onto a parked car, then from car to car, keeps the player upright.
	var parked_b := VehicleFactory.create("peugeot504", Color.WHITE)
	world.add_child(parked_b)
	parked_b.place(Vector3(80.0, parked_b.ride_height, -38.8), Vector3.RIGHT)
	parked_b.reset_inputs(true)
	await frames(20)
	p.teleport(Vector3(80.0, 0.0, -32.2))
	await frames(5)
	var fell_jumping := false
	Input.action_press("move_forward")
	Input.action_press("sprint")
	for i in 80:
		if i == 16:
			Input.action_press("jump")
		elif i == 20:
			Input.action_release("jump")
		await physics_frame
		if p.stun > 0.0 or p.visual.clip == "fall":
			fell_jumping = true
		if p.global_position.y > 0.7 and p.grounded:
			break
	Input.action_release("jump")
	Input.action_release("move_forward")
	Input.action_release("sprint")
	check(p.global_position.y > 0.7 and p.grounded and not fell_jumping,
		"jumping from the ground onto a parked car lands upright (y %.2f)" % p.global_position.y)

	p.teleport(Vector3(80.0, 1.5, -35.0))
	await frames(20)
	var start_roof_y := p.global_position.y
	Input.action_press("move_forward")
	Input.action_press("sprint")
	for i in 110:
		if i == 12:
			Input.action_press("jump")
		elif i == 15:
			Input.action_release("jump")
		await physics_frame
		if p.stun > 0.0 or p.visual.clip == "fall":
			fell_jumping = true
		if p.global_position.z < -38.3 and p.grounded:
			break
	Input.action_release("jump")
	Input.action_release("move_forward")
	Input.action_release("sprint")
	check(start_roof_y > 1.0 and p.global_position.y > 0.8 and p.global_position.z < -37.2 and p.grounded and not fell_jumping,
		"jumping from car to car lands upright without falling (y %.2f -> %.2f, z %.1f)" % [start_roof_y, p.global_position.y, p.global_position.z])
	parked.queue_free()
	parked_b.queue_free()
	await frames(2)

	# A slow rolling car nudges the player on their feet without knocking them down.
	p.teleport(Vector3(80.0, 0.0, -35.0))
	var v := VehicleFactory.create("landau", Color.WHITE)
	world.add_child(v)
	v.place(Vector3(80.0, 0.6, -20.0), Vector3.FORWARD)
	await frames(15)
	var fell_slow := false
	var nudged := false
	for i in 300:
		v.throttle = clampf((3.8 - v.forward_speed) * 0.4, 0.0, 0.5)
		await physics_frame
		if p.stun > 0.0 or p.visual.clip == "fall":
			fell_slow = true
		if p.recoil > 0.0:
			nudged = true
		if v.global_position.z < -38.0:
			break
	check(not fell_slow and nudged and p.grounded, "a slow rolling car nudges the player aside without knocking them down")

	# A fast car driving into a standing player knocks them down and keeps going.
	p.teleport(Vector3(80.0, 0.0, -60.0))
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


## Lifelike walking and running: a foot on the ground stays where it is, and the hips hardly go up and down.
func _check_gaits() -> void:
	var slide := 0.0
	var bob := 0.0
	var steps := PackedStringArray()
	for who: String in Person.PEOPLE:
		var scene := Person.model(who)
		world.add_child(scene)
		var skel: Skeleton3D = scene.find_children("*", "Skeleton3D", true, false)[0]
		var anim: AnimationPlayer = scene.find_children("*", "AnimationPlayer", true, false)[0]
		for c: String in Person.GAITS:
			var speed := Person.ground_speed(who, scene, c)
			var length := anim.get_animation(c).length
			var low := INF
			var high := -INF
			var from := INF
			var to := -INF
			anim.play(c, 0.0)
			for i in 40:
				anim.seek(length * i / 40.0, true)
				var hips := skel.get_bone_global_pose(skel.find_bone("pelvis")).origin.y
				low = minf(low, hips)
				high = maxf(high, hips)
				if i >= 3 and i <= 8:       # on the ground in every gait
					var foot := skel.get_bone_global_pose(skel.find_bone("ball_l")).origin.z + speed * length * i / 40.0
					from = minf(from, foot)
					to = maxf(to, foot)
			slide = maxf(slide, to - from)
			bob = maxf(bob, high - low)
			if who == "man_jacket":
				steps.append("%.2f" % (speed * length / 2.0))
		scene.free()
	check(slide < 0.02 and bob < 0.1, "nobody slides (%.0f mm) or bounces (%.0f mm); steps of %s m" % [slide * 1000.0, bob * 1000.0, ", ".join(steps)])


## The real game scene: walk to the car, get in, drive, get out.
func _test_game() -> void:
	var game: Node = load("res://scenes/main.tscn").instantiate()
	game.args = {"city": "invented", "car": "solara"}
	root.add_child(game)
	await frames(30)
	var p: Player = game.player
	check(p.grounded and absf(p.global_position.y - City.CURB_H) < 0.02, "player spawns on the sidewalk")
	check(p.visual is Person, "the player is a lifelike person")
	check(game.nearest_vehicle(2.6) == null, "the car is not in reach from the spawn point")
	var to_car: Vector3 = game.last_vehicle.global_position - p.global_position
	game.rig.yaw = atan2(-to_car.x, -to_car.z)
	Input.action_press("move_forward")
	await frames(80)
	Input.action_release("move_forward")
	await frames(10)
	check(game.nearest_vehicle(2.6) != null, "walking toward the curb brings the car in reach")
	game._toggle_vehicle()
	check(game.vehicle != null and not p.is_inside_tree(), "the player gets in the car")
	check(game.vehicle.preset == "solara" and game.sounds.own.sound_set == "cleon",
		"the starter Solara uses the sound set of the four with rattling tappets")
	_clear_street(game.traffic, game.vehicle.global_position)
	Input.action_press("accelerate")
	await frames(150)
	Input.action_release("accelerate")
	var v: Vehicle = game.vehicle
	check(v.forward_speed > 11.0, "the player drives away (%.0f km/h after 2.5 s)" % (v.forward_speed * 3.6))
	Input.action_press("brake")
	var n := 0
	while v.forward_speed > 0.5 and n < 300:
		await physics_frame
		n += 1
	Input.action_release("brake")
	await _check_camera(game)
	game._toggle_vehicle()
	await frames(10)
	check(game.vehicle == null and p.is_inside_tree() and p.global_position.distance_to(v.global_position) < 4.0, "the player gets out next to the car")
	check(p.grounded and p.stun == 0.0 and p.global_position.y < v.global_position.y + 0.5, "and lands on their feet beside the door without falling")

	# Exiting a moderately moving car (~36 km/h) stumbles upright to an abrupt stop instead of falling.
	game._enter_vehicle(v)
	await frames(5)
	v.linear_velocity = v.heading() * 10.0
	game._toggle_vehicle()
	var fell_mod := p.stun > 0.0
	var stumbled_mod := p.recoil > 0.0
	for i in 40:
		await physics_frame
		if p.stun > 0.0 or p.visual.clip == "fall":
			fell_mod = true
	check(not fell_mod and stumbled_mod and p.grounded, "getting out at moderate speed (36 km/h) braces to a stop without falling")

	# Exiting at extreme speed (> 54 km/h) still tumbles and falls.
	game._enter_vehicle(v)
	await frames(5)
	v.linear_velocity = v.heading() * 20.0
	game._toggle_vehicle()
	await frames(5)
	check(p.stun > 0.0, "bailing out at extreme speed (72 km/h) still knocks the player down")
	p.stun = 0.0
	await frames(20)

	# Carjacking: take a traffic car that has a driver, and nobody waiting in front of it.
	var taken: AIDriver = null
	var space: PhysicsDirectSpaceState3D = game.get_world_3d().direct_space_state
	var ahead_is_free := false
	n = 0
	while not ahead_is_free and n < 60 * 20:
		await physics_frame
		n += 1
		for ai: AIDriver in game.traffic.drivers:
			if ai.vehicle != null and not ai.gave_up:
				taken = ai
				var from := ai.vehicle.global_position
				var ray := PhysicsRayQueryParameters3D.create(from, from - ai.vehicle.global_basis.z * 30.0,
					Layers.WORLD | Layers.VEHICLES, [ai.vehicle.get_rid()])
				# The ray slips past a car that stands a little to the side, so the first metres must be free across the whole width.
				var lane := PhysicsShapeQueryParameters3D.new()
				lane.shape = BoxShape3D.new()
				lane.shape.size = Vector3(2.0, .6, 11.0)
				lane.transform = Transform3D(ai.vehicle.global_basis, from + ai.vehicle.global_basis * Vector3(0, .25, -5.5))
				lane.collision_mask = Layers.WORLD | Layers.VEHICLES
				lane.exclude = [ai.vehicle.get_rid()]
				ahead_is_free = space.intersect_ray(ray).is_empty() and space.intersect_shape(lane, 1).is_empty()
				if ahead_is_free:
					break
	check(taken != null, "there is traffic nearby")
	if taken != null:
		var stolen := taken.vehicle
		game._enter_vehicle(stolen)
		await frames(5)
		check(game.vehicle == stolen and stolen.controller == null and not game.traffic.drivers.has(taken), "a traffic car can be taken from its driver")
		Input.action_press("accelerate")
		var fastest := 0.0
		for i in 90:
			await physics_frame
			fastest = maxf(fastest, stolen.forward_speed)       # other traffic may get in the way later
		Input.action_release("accelerate")
		check(stolen.visible and fastest > 3.0, "and driven away (%.0f km/h)" % (fastest * 3.6))
	await _check_city_map(game, KEY_M)
	await _check_pause(game)
	game.queue_free()
	await frames(2)


## The view from the car, with the car standing still.
func _check_camera(game: Node) -> void:
	var v: Vehicle = game.vehicle
	var rig: CameraRig = game.rig
	var side := func() -> float: return rad_to_deg(angle_difference(heading_of(v), rig.yaw))
	await frames(120)
	check(absf(side.call()) < 1.0, "the camera goes behind the car after getting in")
	Input.action_press("look_right")
	await frames(30)
	Input.action_release("look_right")
	Input.action_press("look_up")
	await frames(10)
	Input.action_release("look_up")
	var chosen: float = side.call()
	var tilt := rig.pitch
	await frames(300)
	check(absf(chosen) > 45.0 and absf(side.call() - chosen) < 0.5 and is_equal_approx(rig.pitch, tilt),
		"the view stays where the player puts it (%.0f degrees, %.0f after 5 s)" % [chosen, side.call()])
	v.place(v.global_position, v.global_basis.x)
	await frames(240)
	check(absf(side.call() - chosen) < 0.5, "and turns with the car (%.0f degrees after a right turn)" % side.call())
	await _tap(KEY_C)
	await frames(240)
	check(absf(side.call()) < 0.5 and absf(rig.pitch - CameraRig.DEFAULT_PITCH) < 0.01, "C puts it back behind the car")

	Settings.auto_center = true
	Input.action_press("look_right")
	await frames(30)
	Input.action_release("look_right")
	chosen = side.call()
	await frames(80)
	var kept: bool = absf(side.call() - chosen) < 0.5
	await frames(300)
	check(kept and absf(chosen) > 45.0 and absf(side.call()) < 0.5, "with auto-center it goes back by itself, after a moment")
	Settings.auto_center = false


## Removes the traffic around `at`, so that nobody drives into what is being tested.
func _clear_street(tm: TrafficManager, at: Vector3, keep: AIDriver = null) -> void:
	for i in range(tm.drivers.size() - 1, -1, -1):
		if tm.drivers[i] != keep and tm.drivers[i].pos.distance_to(at) < 70.0:
			tm._remove_driver(tm.drivers[i], i)


## The AI at the wheel of the player's car (--demo), in both cities.
func _test_demo() -> void:
	await _demo_drive({"city": "invented"}, 80.0, 40.0)
	await _demo_drive({}, 250.0, 120.0)


func _demo_drive(args: Dictionary, far: float, limit: float) -> void:
	var game: Node = load("res://scenes/main.tscn").instantiate()
	game.demo = true
	game.args = args
	root.add_child(game)
	await frames(60)
	check(game.vehicle != null and game.traffic.drivers.size() > 100 and game.peds.alive > 300, "the city is busy from the start")
	var driven := 0.0
	var seconds := 1.0
	while driven < far and seconds < limit:      # there may be a queue at the crossing
		await physics_frame
		seconds += 1.0 / 60.0
		driven += absf(game.vehicle.forward_speed) / 60.0
	check(driven >= far, "in demo mode, the AI drives off (%.0f m in %.0f s)" % [driven, seconds])
	game.queue_free()
	await frames(2)


## Parked cars near the player are real ones that stay asleep. They must not look like whoever used them last.
func _check_parked_look(traffic: ParisTraffic) -> void:
	for f: TrafficManager.Fleet in traffic._fleets.values():
		for v in f.idle:
			v.body_mesh.set_instance_shader_parameter("look", Vector4.ZERO)
			v.wheel_nodes[0].rotation.y = 0.5
			v.occupant.visible = true
	var parking := traffic.parking
	var made := 0
	for i in parking._shown:
		if made < 12 and parking._state[i] == ParisParking.COPY:
			parking._batch[i].remove(-1 - i)
			parking._make_real(i)
			made += 1
	var wrong := {}
	for i: int in parking._real:
		var v: Vehicle = parking._real[i]
		var c := parking._paint[i]
		if v.body_mesh.get_instance_shader_parameter("look") != Vector4(c.r, c.g, c.b, 0.0):
			wrong["paint"] = true
		if absf(v.wheel_nodes[0].basis.x.z) > 0.01:
			wrong["wheels"] = true
		if v.occupant.visible:
			wrong["driver"] = true
	check(made == 12 and wrong.is_empty(), "parked cars close by have their own paint, straight wheels and no driver (%d; wrong: %s)" % [parking._real.size(), wrong.keys()])
	await frames(2)


## The game in Paris.
func _test_paris() -> void:
	var game: Node = load("res://scenes/main.tscn").instantiate()
	root.add_child(game)
	await frames(30)
	var map := City.paris
	var p: Player = game.player
	check(p.grounded and absf(p.global_position.y - map.ground_height(p.global_position.x, p.global_position.z)) < 0.3, "the player stands on the ground (%.1f m above the sea)" % (p.global_position.y + 28.0))
	var street := map.street_name(p.global_position)
	check(street.contains("Notre-Dame") or street == "Rue de la Cité", "on the square before Notre-Dame (%s)" % street)
	check(map.street_name(Vector3(0.0, 0.0, 405.0)) == "Boulevard Saint-Germain" and map.street_name(Vector3(5000.0, 0.0, 0.0)) == "", "streets have their names")
	check(game.traffic.drivers.size() > 100 and game.peds.alive > 300 and game.traffic.parking.count(1) > 100, "there are cars, people and parked cars (%d, %d, %d)" % [
		game.traffic.drivers.size(), game.peds.alive, game.traffic.parking.count(1)])
	_check_paris_ground(game)
	_check_terraces(game, map)
	await _check_parked_look(game.traffic)

	# On foot to the car, and away with it.
	var to_car: Vector3 = game.last_vehicle.global_position - p.global_position
	game.rig.yaw = atan2(-to_car.x, -to_car.z)
	Input.action_press("move_forward")
	var n := 0
	while game.nearest_vehicle(2.6) == null and n < 600:
		await physics_frame
		n += 1
	Input.action_release("move_forward")
	check(game.nearest_vehicle(2.6) != null, "the player walks to the car (%.0f s)" % (n / 60.0))
	game._toggle_vehicle()
	var v: Vehicle = game.vehicle
	check(v != null and v.preset == "fiesta" and v.front_drive and not v.rear_drive
			and game.sounds.own.sound_set == "small4", "and gets in the front-drive Mk1 Fiesta with small four-cylinder audio")
	if v != null:
		_clear_street(game.traffic, v.global_position)
		Input.action_press("accelerate")
		await frames(120)
		Input.action_release("accelerate")
		check(v.forward_speed > 9.0, "the car drives away (%.0f km/h after 2 s)" % (v.forward_speed * 3.6))
		Input.action_press("brake")
		n = 0
		while v.forward_speed > 0.5 and n < 300:
			await physics_frame
			n += 1
		Input.action_release("brake")
		await _check_paris_posts(game, v)
		game._toggle_vehicle()
		await frames(20)
		check(game.vehicle == null and p.grounded, "the player gets out")

	# A minute of traffic.
	var wrecked: int = game.traffic.give_ups.size()
	var fastest := 0.0
	var off_road := 0
	for i in 60 * 40:
		await physics_frame
		if i % 60 == 0:
			var sum := 0.0
			for d: AIDriver in game.traffic.drivers:
				sum += d.speed
				if absf(d.pos.y - map.ground_height(d.pos.x, d.pos.z)) > 1.5:
					off_road += 1
			fastest = maxf(fastest, sum / game.traffic.drivers.size())
	check(fastest > 2.5, "traffic flows (on average up to %.0f km/h)" % (fastest * 3.6))
	check(off_road == 0, "on the roads and bridges (%d cars above or below them)" % off_road)
	check(game.traffic.give_ups.size() - wrecked <= 2, "and hardly any driver gets stuck (%s)" % [game.traffic.give_ups.slice(wrecked)])
	await _check_far_side(game)
	await _check_ground_in_memory(game, map)
	await _check_city_map(game, KEY_ESCAPE)
	game.queue_free()
	await frames(2)
	check(City.paris == null, "afterwards the other city is back")
	var released: WeakRef = weakref(map)
	map = null
	check(released.get_ref() == null, "unloading Paris releases its terrain and plan")


## Streets, bridges, stairs and landmarks all over Paris: the player jumps from one to the next.
func _test_paris_places() -> void:
	var game: Node = load("res://scenes/main.tscn").instantiate()
	root.add_child(game)
	await frames(30)
	await _check_eastern_routes(game)
	await _check_southern_routes(game)
	await _check_northern_routes(game)
	await _check_montmartre(game)
	await _check_far_east(game)
	await _check_far_south(game)
	await _check_palaces(game)
	game.queue_free()
	await frames(2)


## What the bake wrote, all over the map, without the game. This grows with the city, and most of it is reading the chunks: do that only once.
func _test_paris_map() -> void:
	var map := ParisMap.open()
	_check_lanes(map)
	_check_parking_places(map.roads)
	_check_paris_lights(map)
	var paths := _paths_by_place(map)
	var edges := {}
	var parks := {"trees": 0, "afloat": 0, "in_way": 0, "rails": 0, "barred": []}
	var cafes := {"cafes": 0, "astray": []}
	for k: Vector2i in map._keys:
		var data := ParisMap.read_chunk(k)
		_collect_edges(map, k, data, edges)
		_look_at_parks(map, k, data, paths, parks)
		_look_at_cafes(k, data, cafes)
	_check_sheet_edges(map, edges)
	_check_parks(parks)
	_check_cafes(map, paths, cafes)
	map.close()


## The sheets of the map are worked out one by one. Measures the finished ground 1 cm to both sides of every edge between two of them, every
## 25 cm: nothing may stick up there. (Curbs that run almost along an edge would, 5 cm away.) Up to a meter counts as the end of a wall.
## (The heights in map.bin say nothing about that: the bake gives both sheets the same row.)
func _check_sheet_edges(map: ParisMap, edges: Dictionary) -> void:
	var corner := Vector2i(map.corner)
	var size := Vector2i(map.size)
	var sheet := map._sheet / 2                                  # m
	var places := 0
	var steps := PackedStringArray()
	for across in [0, 1]:                                       # edges at an x, then at a z
		var axis: int = across * 2
		for at in range(corner[across] + sheet[across], corner[across] + size[across], sheet[across]):
			for from in range(corner[1 - across], corner[1 - across] + size[1 - across], int(City.CHUNK)):
				var near: PackedVector3Array = edges.get(Vector3i(across, at, from), PackedVector3Array())
				var a := _ground_along(near, axis, at - 0.01, from)
				var b := _ground_along(near, axis, at + 0.01, from)
				var run := 0
				var high := 0.0
				for k in a.size() + 1:
					var step := 0.0
					if k < a.size() and not is_nan(a[k]) and not is_nan(b[k]):
						places += 1
						step = absf(a[k] - b[k])
					if step > 0.10:
						run += 1
						high = maxf(high, step)
					elif run > 0:
						if run > 4:
							steps.append("%.2f m over %.1f m at %s = %d, %s = %.0f" % [high, run * 0.25, "xz"[across], at, "zx"[across], from + (k - run) * 0.25])
						run = 0
						high = 0.0
	check(places > 100000 and steps.is_empty(), "the ground of neighbouring sheets meets at %d places (steps: %s)" % [places, "; ".join(steps)])


## The ground of a chunk along the edges of its sheet, for _check_sheet_edges: Vector3i(across, at, from) -> triangles from both sides.
func _collect_edges(map: ParisMap, key: Vector2i, chunk: Dictionary, edges: Dictionary) -> void:
	var corner := Vector2i(map.corner)
	var size := Vector2i(map.size)
	var sheet := map._sheet / 2
	for across in [0, 1]:
		for side in [0, 1]:
			var at: int = (key[across] + side) * int(City.CHUNK)
			var into: int = at - corner[across]
			if into <= 0 or into >= size[across] or into % sheet[across] != 0:
				continue
			var edge := Vector3i(across, at, key[1 - across] * int(City.CHUNK))
			var near: PackedVector3Array = edges.get(edge, PackedVector3Array())
			near.append_array(_ground_near(chunk, key, across * 2, at))
			edges[edge] = near


## The ground triangles of a chunk that come within 10 cm of this line across the map.
func _ground_near(chunk: Dictionary, key: Vector2i, axis: int, at: float) -> PackedVector3Array:
	var v: PackedVector3Array = chunk["v"]
	var index: PackedInt32Array = chunk["i"]
	var o := Vector3(key.x, 0, key.y) * City.CHUNK
	var out := PackedVector3Array()
	for i in range(0, int(chunk["ground"]) * 3, 3):
		var a := v[index[i]] + o
		var b := v[index[i + 1]] + o
		var c := v[index[i + 2]] + o
		if minf(a[axis], minf(b[axis], c[axis])) < at + 0.1 and maxf(a[axis], maxf(b[axis], c[axis])) > at - 0.1:
			out.append(a)
			out.append(b)
			out.append(c)
	return out


## The height of the topmost of these triangles along that line, every 25 cm for a chunk's length. NAN where there is none.
func _ground_along(triangles: PackedVector3Array, axis: int, at: float, from: float) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	out.resize(int(City.CHUNK) * 4)
	out.fill(NAN)
	var on := 2 - axis
	for i in range(0, triangles.size(), 3):
		var ends := PackedVector3Array()
		for e in 3:
			var a := triangles[i + e]
			var b := triangles[i + (e + 1) % 3]
			if (a[axis] - at) * (b[axis] - at) <= 0.0 and absf(a[axis] - b[axis]) > 1e-6:
				ends.append(a.lerp(b, (at - a[axis]) / (b[axis] - a[axis])))
		if ends.size() < 2:
			continue
		var low := ends[0]
		var high := ends[0]
		for p in ends:
			low = p if p[on] < low[on] else low
			high = p if p[on] > high[on] else high
		if high[on] - low[on] < 1e-4:
			continue
		for k in range(maxi(0, ceili((low[on] - from) * 4.0)), mini(out.size(), floori((high[on] - from) * 4.0) + 1)):
			var y := lerpf(low.y, high.y, (from + k * 0.25 - low[on]) / (high[on] - low[on]))
			if is_nan(out[k]) or y > out[k]:
				out[k] = y
	return out


## Jump to a place and wait for its ground to load.
func _visit(game: Node, at: Vector2) -> Vector3:
	var to := Vector3(at.x, City.ground_height(at.x, at.y), at.y)
	game.player.teleport(to)
	var n := 0
	while n < 3000 and (n < 60 or game.chunks.pending() > 0 or _settling(game, to)):
		await process_frame
		n += 1
	await frames(30)
	return to


## True while a chunk around `at` has no collision yet. It comes after the chunk itself, in what is left of each frame's time budget:
## on a busy PC the ground 150 m away can still be missing when nothing is `pending` any more.
func _settling(game: Node, at: Vector3) -> bool:
	for dz in range(-1, 2):
		for dx in range(-1, 2):
			if game.chunks.is_coming_at(at + Vector3(dx, 0.0, dz) * City.CHUNK):
				return true
	return false


## At both ends of the map every chunk is drawn once: as it is, or as it looks from afar.
func _check_far_side(game: Node) -> void:
	var twice := []
	var count := func() -> int:
		for k: Vector2i in City.paris.chunk_keys():
			if game.chunks.chunks.has(k) == game.around.shows(k):
				twice.append(k)
		return game.chunks.chunks.size()
	var loaded: int = count.call()
	check(loaded < City.paris.chunk_keys().size() and twice.is_empty(), "%d of %d chunks are loaded, the others drawn from afar (wrong: %s)" % [loaded, City.paris.chunk_keys().size(), twice])
	var p: Player = game.player
	var near := City.paris.roads.nearest_walk(Vector3(-3500.0, 0.0, -2075.0))      # the Champs-Elysees below the Arc de Triomphe, 4 km away
	var to := await _visit(game, near)
	await frames(600)
	count.call()
	check(game.chunks.is_loaded_at(to) and twice.is_empty(), "after a jump to the other end of Paris the chunks there are loaded, and none is drawn twice (%s)" % [twice])
	check(p.grounded and p.global_position.distance_to(to) < 3.0, "the player stands there")
	var cars := 0
	for d: AIDriver in game.traffic.drivers:
		cars += int(d.pos.distance_to(to) < game.traffic.despawn_distance)
	check(cars > 90 and game.peds.alive > 250, "with cars and people around (%d, %d)" % [cars, game.peds.alive])
	var before := {}
	for d: AIDriver in game.traffic.drivers:
		before[d] = d.pos
	await frames(300)
	var gone := 0.0
	for d: AIDriver in game.traffic.drivers:
		gone += d.pos.distance_to(before.get(d, d.pos))
	check(gone / game.traffic.drivers.size() > 8.0, "and the traffic flows there too (%.0f m in 5 s)" % (gone / game.traffic.drivers.size()))

	var saint_paul := Vector3(1100.0, 0.0, -86.0)
	near = City.paris.roads.nearest_walk(saint_paul)
	to = await _visit(game, near)
	count.call()
	check(to.distance_to(saint_paul) < 30.0 and game.chunks.is_loaded_at(to) and twice.is_empty(), "Saint-Paul loads after a jump from the west, with no gaps or duplicate chunks (wrong: %s)" % [twice])
	check(p.grounded and p.global_position.distance_to(to) < 3.0, "the player stands on a footpath at Saint-Paul (%s)" % City.paris.street_name(to))

	var montparnasse := Vector2(-1790.0, 1240.0)
	near = City.paris.roads.nearest_walk(Vector3(montparnasse.x, 0.0, montparnasse.y))
	to = await _visit(game, near)
	count.call()
	check(near.distance_to(montparnasse) < 10.0 and game.chunks.is_loaded_at(to) and twice.is_empty() and p.grounded and p.global_position.distance_to(to) < 3.0,
			"the player lands at Montparnasse with every chunk drawn once (wrong: %s)" % [twice])
	near = City.paris.roads.nearest_walk(Vector3(676.0, 0.0, -2821.0))
	to = await _visit(game, near)
	count.call()
	check(near.distance_to(Vector2(676, -2821)) < 30.0 and game.chunks.is_loaded_at(to) and twice.is_empty() and p.grounded and p.global_position.distance_to(to) < 3.0,
			"the player can jump from Montparnasse to Gare du Nord with every chunk drawn once (wrong: %s)" % [twice])
	to = await _visit(game, Vector2(-172, -3528))
	count.call()
	check(to.y > 90.0 and game.chunks.is_loaded_at(to) and twice.is_empty() and p.grounded and p.global_position.distance_to(to) < 3.0,
			"the player stands above Paris on the Sacré-Cœur forecourt with each chunk shown once")


## Follow legal turns, including one-way streets around the squares.
func _can_drive(roads: ParisRoads, start: int, goal: int) -> bool:
	var seen := PackedByteArray()
	seen.resize(roads.lanes)
	var todo: Array[int] = [start]
	seen[start] = 1
	while not todo.is_empty():
		var lane: int = todo.pop_back()
		if lane == goal:
			return true
		for turn in roads.turns[lane]:
			var other := roads.turn_to[turn]
			if not seen[other]:
				seen[other] = 1
				todo.append(other)
	return false


## Lanes and footpaths continue through a former city boundary.
func _check_routes(axis: int, edge: float, destinations: Array[Vector2]) -> void:
	var r := City.paris.roads
	var outward := 0
	var inward := 0
	for lane in r.lanes:
		if r.turns[lane].is_empty():
			continue
		var a := r.lane_points[r.lane_at[lane]][axis]
		var b := r.lane_points[r.lane_at[lane + 1] - 1][axis]
		var outside_a := a < edge if edge < 0 else a >= edge
		var outside_b := b < edge if edge < 0 else b >= edge
		outward += int(outside_b and not outside_a)
		inward += int(outside_a and not outside_b)
	check(outward > 0 and inward > 0, "drivers cross the old edge and turn at the next junction (%d out, %d back)" % [outward, inward])
	var walk_axis := Vector2.AXIS_X if axis == Vector3.AXIS_X else Vector2.AXIS_Y
	var paths := 0
	for i in range(0, r.links.size(), 3):
		var a := r.links[i]
		var b := r.links[i + 1]
		if (r.walk[a][walk_axis] < edge) != (r.walk[b][walk_axis] < edge) and r.ways[a].size() >= 4 and r.ways[b].size() >= 4:
			paths += 1
	check(paths > 0, "%d footpaths cross the old edge and continue on both sides" % paths)
	var home: int = r.nearest(ParisMap.START_CAR)[0]
	for point in destinations:
		var at := Vector3(point.x, City.ground_height(point.x, point.y), point.y)
		var near := r.nearest(at)
		check(near[2] < 6.0 and _can_drive(r, home, near[0]) and _can_drive(r, near[0], home),
				"traffic can get from Notre-Dame to %s and back" % City.paris.street_name(at))


func _check_southern_routes(game: Node) -> void:
	_check_routes(Vector3.AXIS_Z, 800.0, [Vector2(-150, 863), Vector2(-1750, 1240), Vector2(-3671, 1351), Vector2(1055, 1357)])
	var barred := await _barred(game, [Vector4(-360, 792.1, -310.9, 808.6)], 2.5)
	check(barred.is_empty(), "Rue Soufflot crosses the old southern edge on the way to the Panthéon (barred at %s)" % [barred])
	barred = await _barred(game, [Vector4(-672, 1114, -671, 1092), Vector4(-636, 1114, -635, 1095)], 0.6)
	check(barred.is_empty(), "both southern gates of the Luxembourg open towards the Observatoire (barred at %s)" % [barred])
	barred = await _barred(game, [Vector4(1401.4, 1130.8, 1544.6, 1009.1)], 3.0)
	check(barred.is_empty(), "Pont d'Austerlitz meets both banks of the Seine (barred at %s)" % [barred])
	barred = await _barred(game, [Vector4(1456.4, 808.1, 1488.9, 846.5), Vector4(1410.5, 841.4, 1441.9, 900.6)], 3.8)
	check(barred.is_empty(), "Pont Morland and Voie Mazas carry traffic over the Arsenal lock (barred at %s)" % [barred])
	await _check_landmark_fronts(game, [Vector4(-75, 888, -47, 897), Vector4(-1798, 1388, -1782, 1374)])


func _check_northern_routes(game: Node) -> void:
	_check_routes(Vector3.AXIS_Z, -2400.0, [Vector2(-2675, -2912), Vector2(-622, -3094), Vector2(674, -2830), Vector2(1128, -2867)])
	check(City.paris.street_name(Vector3(1474, 0, -2555)) == "Pont Eugène-Varlin", "the canal bridge has its 1984 name")
	check(City.ground_height(-1816.6, -3112.2) > 24.0 and City.ground_height(-1810, -3081.1) > 24.0,
			"both carriageways of Boulevard des Batignolles span the Saint-Lazare tracks")
	var barred := await _barred(game, [Vector4(1106.2, -2924.5, 1191.8, -2983.5), Vector4(1059.6, -2840.8, 1187.1, -2890.7)], 3.0)
	check(barred.is_empty(), "Rue de l’Aqueduc and Rue La Fayette cross the tracks at street level (barred at %s)" % [barred])
	check(City.ground_height(1149, -2954) > 25.0 and City.ground_height(1123, -2866) > 24.0,
			"the bridge decks stay above the tracks at Gare de l’Est")
	barred = await _barred(game, [Vector4(1483.6, -2549.4, 1465.1, -2560.7)], 2.0)
	check(barred.is_empty(), "Pont Eugène-Varlin crosses the Canal Saint-Martin at the lock (barred at %s)" % [barred])
	barred = await _barred(game, [Vector4(-2689, -2899, -2678, -2880.4), Vector4(-2660.1, -2897.1, -2658.7, -2890.3)], 0.6)
	check(barred.is_empty(), "both gates beside the Rotonde de Chartres open onto Parc Monceau (barred at %s)" % [barred])
	await _check_landmark_fronts(game, [Vector4(676, -2821, 684.85, -2849.52), Vector4(986, -2425, 993.47, -2443.77), Vector4(-997.76, -1883.14, -1001.44, -1896.86),
			Vector4(-1553.3, -2382.4, -1556.2, -2398.2), Vector4(-1403.8, -2409.9, -1406.8, -2426.0)])


func _check_montmartre(game: Node) -> void:
	_check_routes(Vector3.AXIS_Z, -3200.0, [Vector2(-3922, -3720), Vector2(-2231, -3738), Vector2(-1354, -3247),
			Vector2(-590, -3651), Vector2(-170, -3499), Vector2(435, -3255)])
	var barred := await _barred(game, [Vector4(-1074, -3453, -955, -3568)], 2.5)
	check(barred.is_empty(), "Rue Caulaincourt crosses Montmartre cemetery (barred at %s)" % [barred])
	barred = await _barred(game, [Vector4(815.1, -3318.3, 941.2, -3329.9), Vector4(942.1, -3306.6, 803.2, -3292.7)], 2.0)
	check(barred.is_empty() and City.ground_height(875, -3324) > 27.0,
			"both carriageways pass above the Nord tracks and below the metro (barred at %s)" % [barred])
	barred = await _barred(game, [Vector4(-146, -3329, -148, -3345)], 0.6)
	check(barred.is_empty(), "the lower gate of Square Willette is open (barred at %s)" % [barred])
	# Stairs are steeper than a road. Walk the player up from the terrace through the gate, and up Rue Foyatier beside the funicular.
	for way: PackedVector2Array in [[Vector2(-160, -3460), Vector2(-165.5, -3493)], [Vector2(-216.6, -3361), Vector2(-217.7, -3378.3), Vector2(-221.3, -3426.4), Vector2(-225.5, -3484)]]:
		var end := await _climb(game, way)
		check(end.distance_to(Vector3(way[-1].x, end.y, way[-1].y)) < 2.0 and end.y > City.ground_height(way[0].x, way[0].y) + 12.0,
				"the player can climb the stairs from %s to %s (stops at %s)" % [way[0], way[-1], end])
	await _check_landmark_fronts(game, [Vector4(-172.3, -3530, -173.82, -3551.94), Vector4(-971.3, -3297.18, -968.92, -3304.02),
			Vector4(-604.94, -3659.55, -607.76, -3665.20)])


## From the Bastille to Père-Lachaise and from the Gare de Lyon to La Villette.
func _check_far_east(game: Node) -> void:
	_check_routes(Vector3.AXIS_X, 1600.0, [Vector2(2276, -1925), Vector2(2598, -365), Vector2(2882, 1352), Vector2(1812, -3145), Vector2(2487, -2434), Vector2(3167, -599)])
	var barred := await _barred(game, [Vector4(1993.6, 1188.8, 2085.6, 1266.8), Vector4(2085.6, 1266.8, 2177.6, 1344.7)], 1.0)
	check(barred.is_empty(), "Rue de Bercy lies level where a slab covers it today (barred at %s)" % [barred])
	barred = await _barred(game, [Vector4(2983.2, -3094.7, 2956.4, -3130.9)], 1.0)
	check(barred.is_empty(), "Rue de Crimée crosses the Petite Ceinture (barred at %s)" % [barred])
	barred = await _barred(game, [Vector4(3192.2, 117.1, 3239.2, 103.0)], 1.0)
	barred.append_array(await _barred(game, [Vector4(3274.9, 1311.3, 3295.2, 1341.1)], 1.0))
	check(barred.is_empty(), "two streets lead through the gaps between new houses (barred at %s)" % [barred])
	# Both bridges to the island in the Buttes-Chaumont, and over the canal on two of the footbridges that rise in the middle.
	for way: PackedVector2Array in [[Vector2(2622, -2931.6), Vector2(2640, -2931.9), Vector2(2680, -2932.8), Vector2(2697, -2933.2)], [Vector2(2751.6, -2837), Vector2(2751.4, -2864)]]:
		var end := await _climb(game, way)
		check(end.distance_to(Vector3(way[-1].x, end.y, way[-1].y)) < 2.0 and end.y > (40.0 if way.size() > 2 else 50.0),
				"the player crosses the bridge from %s to the island in the park, high above the lake (stops at %s)" % [way[0], end])
	await _check_landmark_fronts(game, [Vector4(1709, 188, 1709, 172), Vector4(1777, 212, 1779.2, 225.2), Vector4(1760, -3185, 1758.5, -3198.5)])


func _check_far_south(game: Node) -> void:
	_check_routes(Vector3.AXIS_Z, 1600.0, [Vector2(-4265.3, 2197.8), Vector2(-2603, 2354.1), Vector2(-708.4, 3019.9), Vector2(864.3, 2720.4), Vector2(2195.2, 2710.1), Vector2(2861, 2980)])
	var barred := await _barred(game, [Vector4(2060.3, 1895.1, 2117.1, 1848.9), Vector4(2124.1, 1847.9, 2180.7, 1801.8)], 1.0)
	check(barred.is_empty(), "Pont de Bercy carries traffic beside the viaduct of the métro (barred at %s)" % [barred])
	barred = await _barred(game, [Vector4(2564.7, 2415.6, 2629.9, 2362.3)], 1.0)
	barred.append_array(await _barred(game, [Vector4(2912.3, 3045.4, 3004.0, 2979.1)], 1.0))
	check(barred.is_empty(), "so do Pont de Tolbiac and Pont National (barred at %s)" % [barred])
	barred = await _barred(game, [Vector4(2229.9, 2685.6, 2183.1, 2723.9)], 1.0)
	check(barred.is_empty(), "Rue de Tolbiac crosses the yards of Austerlitz (barred at %s)" % [barred])
	# Boulevard de Bercy, Rue Proudhon, Rue d'Alésia, Rue de la Procession and Quai d'Ivry.
	barred = []
	for way in [Vector4(2910.5, 1703.9, 3007.3, 1730.5), Vector4(3111.5, 2005.3, 3142.2, 1994.0), Vector4(-733.3, 3014.3, -708.4, 3019.9), Vector4(-2443.7, 2163.4, -2484.4, 2127.4), Vector4(3031.0, 3179.1, 3018.1, 3165.6)]:
		barred.append_array(await _barred(game, [way], 1.0))
	check(barred.is_empty(), "streets lead under the railways and the ring road (barred at %s)" % [barred])
	barred = await _barred(game, [Vector4(822.0, 2742.8, 862.0, 2721.6)], 1.0)
	check(barred.is_empty(), "Avenue Edison leads through a tower (barred at %s)" % [barred])
	await _check_landmark_fronts(game, [Vector4(-1409.4, 2898, -1407.5, 2884.1), Vector4(1602.4, 2722.6, 1611.6, 2733.2), Vector4(302.7, 3183.5, 296.7, 3173.1), Vector4(-3477.6, 1651.9, -3484.7, 1642.3),
			Vector4(2998.2, 2058.4, 3007.5, 2050.8)])
	await _visit(game, Vector2(-3400, 2482))
	check(City.paris.floor_at(Vector3(-3358, 0, 2492)) == ParisMap.GRASS and City.paris.floor_at(Vector3(-3444, 0, 2367)) == ParisMap.GRAVEL, "Parc Georges-Brassens has lawns and gravel")


## However large the map is, only the ground near the player is in memory.
func _check_ground_in_memory(game: Node, map: ParisMap) -> void:
	var side := Vector2(map._sheet) * 0.5
	for i in map._ground.size():
		var middle := map.corner + (Vector2(map.sheet_at(i)) + Vector2(0.5, 0.5)) * side
		map.ground_height(middle.x, middle.y)
	var read := map._ground.size() - map._ground.count(PackedByteArray())
	await _visit(game, Vector2(-3500, -2075))      # far enough away to let go of everything around Notre-Dame as well
	await _visit(game, Vector2(106, 107))
	await frames(5)
	var there := 0
	for g in map._ground:
		there += int(not g.is_empty())
	check(there >= 1 and there <= 6 and map._ground.size() > 40 and read == map._ground.size(),
			"%d of %d sheets of the ground are in memory, after %d had been read" % [there, map._ground.size(), read])
	var far := map.corner + map.size * 0.98
	check(map.ground_height(far.x, far.y) > -3.0 and map.floor_at(Vector3(far.x, 0, far.y)) <= ParisMap.GRASS, "the others are read when something asks for them")


## Lets the player run along a line. Returns where they end.
func _climb(game: Node, way: PackedVector2Array) -> Vector3:
	await _visit(game, way[0])
	var p: Player = game.player
	var next := 1
	Input.action_press("move_forward")
	Input.action_press("sprint")
	for i in 1500:
		var to := way[next] - Vector2(p.global_position.x, p.global_position.z)
		if to.length() < 1.0:
			next += 1
			if next == way.size():
				break
			continue
		game.rig.yaw = atan2(-to.x, -to.y)
		await physics_frame
	Input.action_release("sprint")
	Input.action_release("move_forward")
	return p.global_position


## Check the entrances where landmark models replace ordinary houses.
func _check_landmark_fronts(game: Node, approaches: Array[Vector4]) -> void:
	for approach in approaches:
		var start := await _visit(game, Vector2(approach.x, approach.y)) + Vector3.UP * 2.0
		var front := Vector3(approach.z, start.y, approach.w)
		var ray := PhysicsRayQueryParameters3D.create(start, front + start.direction_to(front) * 5.0, Layers.WORLD)
		var space: PhysicsDirectSpaceState3D = game.get_world_3d().direct_space_state
		var hit := space.intersect_ray(ray)
		check(not hit.is_empty() and hit["position"].distance_to(front) < 3.0, "the landmark has a solid front at %s" % front)


func _check_eastern_routes(game: Node) -> void:
	_check_routes(Vector3.AXIS_X, 600.0, [Vector2(1427, -44), Vector2(1332, -1420)])
	var barred := await _barred(game, [Vector4(584.0, 556.7, 616.0, 558.9)], 1.0)
	check(barred.is_empty(), "Boulevard Saint-Germain is open across the old edge (barred at %s)" % [barred])
	barred = await _barred(game, [Vector4(670.0, 485.4, 737.1, 373.4)], 2.5)
	check(barred.is_empty(), "Pont de la Tournelle is open from the Left Bank onto Île Saint-Louis (barred at %s)" % [barred])
	barred = await _barred(game, [Vector4(598.4, 120.7, 657.2, 27.0)], 2.5)
	check(barred.is_empty(), "Pont Louis-Philippe is open to the Right Bank (barred at %s)" % [barred])
	barred = await _barred(game, [Vector4(815.0, 560.2, 958.0, 494.1), Vector4(1042.0, 455.2, 1128.0, 418.6)], 2.5)
	check(barred.is_empty(), "both arms of Pont de Sully are open (barred at %s)" % [barred])
	barred = await _barred(game, [Vector4(958.5, 414.0, 966.4, 398.1)], 1.25)
	check(barred.is_empty(), "Rue de Bretonvilliers passes under the arch (barred at %s)" % [barred])
	barred = await _barred(game, [Vector4(1423.4, -30.0, 1430.8, -56.0), Vector4(1464.2, -182.0, 1471.0, -207.0)], 1.25)
	check(barred.is_empty(), "both roads under the pavilions of Place des Vosges are clear (barred at %s)" % [barred])
	# Test beyond the ends of the decks. The survey has quay walls across some landings.
	barred = await _barred(game, [Vector4(1359.3, -2071.7, 1337.9, -2049.5), Vector4(1331.0, -2067.1, 1358.1, -2080.6),
			Vector4(1282.9, -2146.7, 1315.0, -2162.2)], 0.6, 0.5)
	barred.append_array(await _barred(game, [Vector4(1455.1, -1809.9, 1480.6, -1821.8), Vector4(1462.4, -1804.1, 1486.1, -1815.9),
			Vector4(1402.1, -1906.7, 1437.7, -1923.6), Vector4(1515.7, -1687.1, 1545.0, -1701.3)], 0.6, 0.5))
	check(barred.is_empty(), "the seven crossings of Canal Saint-Martin meet both banks (barred at %s)" % [barred])
	barred = await _barred(game, [Vector4(1528.7, 586.1, 1591.2, 605.4)], 0.6)
	check(barred.is_empty(), "the footbridge over the Bassin de l'Arsenal is open (barred at %s)" % [barred])


## One can walk into the square court of the Louvre from all four sides, under the arcades of the Palais-Royal and between its columns.
func _check_palaces(game: Node) -> void:
	var barred := await _barred(game, [Vector4(-562.0, -567.0, -546.0, -616.0), Vector4(-498.0, -752.0, -512.0, -709.0), Vector4(-430.0, -627.1, -489.0, -647.5), Vector4(-623.0, -695.0, -573.0, -678.0)], 1.2)
	check(barred.is_empty(), "the Louvre's square court is open to people on all four sides (barred at %s)" % [barred])
	barred = await _barred(game, [Vector4(-658.7, -1096.8, -624.5, -1195.5), Vector4(-523.5, -1189.4, -568.9, -1065.0), Vector4(-625.6, -1041.8, -612.6, -1075.2)], 0.6)
	check(barred.is_empty(), "people can walk under the arcades of the Palais-Royal and between its columns (barred at %s)" % [barred])
	barred = await _barred(game, [Vector4(-3734.4, -2194.0, -3680.7, -2167.1)], 4.0)
	check(barred.is_empty(), "and through the Arc de Triomphe (barred at %s)" % [barred])
	barred = await _barred(game, [Vector4(-3818.8, -512.1, -3705.6, -398.9)], 4.0)
	check(barred.is_empty(), "and below the Eiffel Tower (barred at %s)" % [barred])
	barred = await _barred(game, [Vector4(-3238.4, -1106.2, -3230.0, -949.9), Vector4(-3222.4, -1107.0, -3214.0, -950.7)], 4.0, 0.35, 0.15)
	check(barred.is_empty(), "both carriageways of Pont de l'Alma are clear (barred at %s)" % [barred])
	barred = await _barred(game, [Vector4(479.0, 200.8, 535.5, 183.8)], 3.0, 0.35, 0.10)
	check(barred.is_empty(), "Pont Saint-Louis is clear at both landings (barred at %s)" % [barred])


## Where a wall, a step or a hole bars one of the `ways` (from x, z, to x, z), `wide` on both sides of it. The canal's footbridges are `steep`.
func _barred(game: Node, ways: Array, wide: float, steep := 0.35, low := 1.0) -> Array:
	await _visit(game, Vector2(ways[0].x, ways[0].y))
	var space: PhysicsDirectSpaceState3D = game.get_world_3d().direct_space_state
	var heights := PackedFloat32Array([1.0]) if low >= 1.0 else PackedFloat32Array([low, 0.45, 1.0])
	var barred := []
	for w: Vector4 in ways:
		var from := Vector3(w.x, 0.0, w.y)
		var to := Vector3(w.z, 0.0, w.w)
		var last := NAN
		for i in int(from.distance_to(to)) + 1:
			var at := from.move_toward(to, i)
			at.y = City.ground_height(at.x, at.z)
			var ray := PhysicsRayQueryParameters3D.create(at + Vector3.UP, at + Vector3.DOWN, Layers.WORLD)
			var hit := space.intersect_ray(ray)
			if hit.is_empty():
				barred.append("%s: no ground, solid %s, player at %s" % [at.round(), game.chunks.is_loaded_at(at), game.player.global_position.round()])
				break
			var y: float = hit["position"].y
			var stop := absf(y - last) > steep
			var why := "a step of %.2f m" % (y - last)
			if not is_nan(last) and not stop:
				var side := (to - from).normalized().cross(Vector3.UP) * wide
				for q: Vector3 in [Vector3.ZERO, side, -side]:
					var back := from.move_toward(to, i - 1) + q
					for h in heights:
						var p0 := Vector3(back.x, last + h, back.z)
						var p1 := Vector3(at.x + q.x, y + h, at.z + q.z)
						var wall := space.intersect_ray(PhysicsRayQueryParameters3D.create(p0, p1, Layers.WORLD))
						if wall.is_empty() and low < 1.0:
							wall = space.intersect_ray(PhysicsRayQueryParameters3D.create(p1, p0, Layers.WORLD))
						if not wall.is_empty():
							stop = true
							why = "a wall at %s (%s)" % [wall["position"], wall["collider"]]
							break
					if stop:
						break
			if stop:
				barred.append("%s: %s" % [at.round(), why])
				break
			last = y
	return barred


## Where the map says there is ground, there is something to stand on; and walls are solid.
func _check_paris_ground(game: Node) -> void:
	var space: PhysicsDirectSpaceState3D = game.get_world_3d().direct_space_state
	var at: Vector3 = game.player.global_position
	var bad := 0
	var n := 0
	for q in _paris_ways(at, 75.0):
		var y := City.ground_height(q.x, q.y)
		n += 1
		var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(q.x, y + 0.6, q.y), Vector3(q.x, y - 0.6, q.y), Layers.WORLD))
		if hit.is_empty() or absf(hit["position"].y - y) > 0.3:
			bad += 1
	check(n > 100 and bad == 0, "the ground is solid (%d holes in %d places where people walk and cars drive)" % [bad, n])
	var front := Vector3(238.2, 8.5, 133.4)              # the west front of Notre-Dame
	var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(at + Vector3.UP * 1.5, front + (front - at).normalized() * 12.0, Layers.WORLD))
	check(not hit.is_empty() and hit["position"].distance_to(front) < 25.0, "Notre-Dame is solid")


## Points on the footpaths and lanes around a place.
func _paris_ways(at: Vector3, reach: float) -> PackedVector2Array:
	var roads := City.paris.roads
	var out := PackedVector2Array()
	for i in range(0, roads.links.size(), 3):
		var a := roads.walk[roads.links[i]]
		var b := roads.walk[roads.links[i + 1]]
		out.append(a.lerp(b, 0.5))
	for p in roads.lane_points:
		out.append(Vector2(p.x, p.z))
	var here := PackedVector2Array()
	for q in out:
		if q.distance_to(Vector2(at.x, at.z)) < reach:
			here.append(q)
	return here


## Lights never give way to two streets at once, and every one belongs to a junction.
## No lane runs into a hole or a wall, also where a bridge meets its street.
func _check_lanes(map: ParisMap) -> void:
	const TILT := 0.8
	var r := map.roads
	var places := 0
	var bad := PackedStringArray()
	var tilted := {}
	for kind in [[r.lane_at, r.lane_points], [r.turn_at, r.turn_points]]:
		var at: PackedInt32Array = kind[0]
		var points: PackedVector3Array = kind[1]
		for l in at.size() - 1:
			for i in range(at[l], at[l + 1] - 1):
				var a := points[i]
				var b := points[i + 1]
				var side := Vector2(a.z - b.z, b.x - a.x).normalized() * 0.8
				var n := maxi(int(a.distance_to(b) * 0.7), 1)
				places += n
				for k in n:
					var p := a.lerp(b, float(k) / n)
					if absf(map.ground_height(p.x, p.z) - p.y) > 0.8:
						bad.append("(%.0f, %.0f)" % [p.x, p.z])
					if absf(map.ground_height(p.x + side.x, p.z + side.y) - map.ground_height(p.x - side.x, p.z - side.y)) > TILT:
						tilted["(%.0f, %.0f)" % [snappedf(p.x, 4.0), snappedf(p.z, 4.0)]] = true
	check(bad.is_empty(), "every lane lies on the ground (%d places looked at%s)" % [places, "" if bad.is_empty() else ", %d are not: %s" % [bad.size(), ", ".join(bad.slice(0, 6))]])
	# The height smoothed across a wall reached into the street as a bar of up to 0.9 m.
	check(tilted.is_empty(), "no lane is much higher on one side%s" % ("" if tilted.is_empty() else " (%d places: %s)" % [tilted.size(), ", ".join(tilted.keys().slice(0, 8))]))
	# A street that passes under another one must not climb over it: our ground has a single level.
	const RUN := 6.0
	bad.clear()
	for l in r.lanes:
		var last := r.lane_at[l + 1] - 1
		for i in range(r.lane_at[l], last):
			var a := r.lane_points[i]
			var k := i + 1
			while k < last and a.distance_to(r.lane_points[k]) < RUN:
				k += 1
			var b := r.lane_points[k]
			if absf(b.y - a.y) > 0.3 * maxf(Vector2(b.x - a.x, b.z - a.z).length(), RUN) + 0.4:
				bad.append("(%.0f, %.0f)" % [a.x, a.z])
	check(bad.is_empty(), "no lane climbs a wall%s" % ("" if bad.is_empty() else " (%d places: %s)" % [bad.size(), ", ".join(bad.slice(0, 6))]))


## A parked car in a lane or a turn holds up a whole street.
func _check_parking_places(r: ParisRoads) -> void:
	const CELL := 12.0
	var cells := {}
	for i in r.spaces.size():
		var c := Vector2i(floori(r.spaces[i].x / CELL), floori(r.spaces[i].z / CELL))
		if not cells.has(c):
			cells[c] = PackedInt32Array()
		cells[c].append(i)
	var bad := {}
	for kind in [[r.lane_at, r.lane_points], [r.turn_at, r.turn_points]]:
		var at: PackedInt32Array = kind[0]
		var points: PackedVector3Array = kind[1]
		for l in at.size() - 1:
			for i in range(at[l], at[l + 1] - 1):
				var a := points[i]
				var b := points[i + 1]
				var a2 := Vector2(a.x, a.z)
				var b2 := Vector2(b.x, b.z)
				for z in range(floori((minf(a.z, b.z) - 2.0) / CELL), floori((maxf(a.z, b.z) + 2.0) / CELL) + 1):
					for x in range(floori((minf(a.x, b.x) - 2.0) / CELL), floori((maxf(a.x, b.x) + 2.0) / CELL) + 1):
						for k: int in cells.get(Vector2i(x, z), PackedInt32Array()):
							var p := r.spaces[k]
							var q := Vector2(p.x, p.z)
							if absf(p.y - a.y) < 3.0 and Geometry2D.get_closest_point_to_segment(q, a2, b2).distance_to(q) < 1.8:
								bad[k] = "(%.0f, %.0f)" % [p.x, p.z]
	# The bake drops places that overlap. A limit as long as the places themselves once dropped every other car of a row.
	var in_rows := 0
	for i in r.spaces.size() - 1:
		in_rows += int(absf(r.spaces[i].distance_to(r.spaces[i + 1]) - 5.9) < 0.15)
	check(in_rows > r.spaces.size() * 0.7, "parked cars stand in rows without gaps (%d of %d are next to another)" % [in_rows, r.spaces.size()])
	check(bad.is_empty(), "no car is parked in a lane or a turn (%d places%s)" % [r.spaces.size(), "" if bad.is_empty() else ", %d are: %s" % [bad.size(), ", ".join(bad.values().slice(0, 6))]])


func _check_paris_lights(map: ParisMap) -> void:
	var both := 0
	var green := [0, 0]
	for n in map.roads.node.size():
		if map.roads.node_lights[n] == 0:
			continue
		for t in range(0, 46):
			var a := map.roads.light(n, 0, t)
			var b := map.roads.light(n, 1, t)
			if a != ParisRoads.RED and b != ParisRoads.RED:
				both += 1
			green[0] += int(a == ParisRoads.GREEN)
			green[1] += int(b == ParisRoads.GREEN)
	check(both == 0 and green[0] > 0 and green[1] > 0, "traffic lights let one street go at a time")
	var astray := 0
	for i in range(0, map.signals.size(), ParisSignals.CELL):
		var at := Vector3(map.signals[i], 0.0, map.signals[i + 2])
		var node: Vector3 = map.roads.node[int(map.signals[i + 4])]
		if Vector2(at.x - node.x, at.z - node.z).length() > 55.0:
			astray += 1
	check(map.signals.size() > 1000 and astray == 0, "%d lights stand at their junctions" % (map.signals.size() / ParisSignals.CELL))


const PLACE := 10.0      ## Side of a square in _paths_by_place (m).

## Which footpaths touch a square: Vector2i -> numbers in roads.links.
func _paths_by_place(map: ParisMap) -> Dictionary:
	var near := {}
	var links := map.roads.links
	for i in range(0, links.size(), 3):
		var a := map.roads.walk[links[i]]
		var b := map.roads.walk[links[i + 1]]
		for k in ceili(a.distance_to(b) / 5.0) + 1:
			var c := Vector2i((a.move_toward(b, k * 5.0) / PLACE).floor())
			for d: Vector2i in [Vector2i.ZERO, Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
				if not near.has(c + d):
					near[c + d] = {}
				near[c + d][i] = true
	return near


func _on_path(map: ParisMap, near: Dictionary, q: Vector2, room: float) -> bool:
	for l: int in near.get(Vector2i((q / PLACE).floor()), {}):
		if Geometry2D.get_closest_point_to_segment(q, map.roads.walk[map.roads.links[l]], map.roads.walk[map.roads.links[l + 1]]).distance_to(q) < room:
			return true
	return false


## Counts the cafes of a chunk, and those whose terrace does not stand before them.
func _look_at_cafes(k: Vector2i, data: Dictionary, found: Dictionary) -> void:
	var c: PackedFloat32Array = data["cafes"]
	var f := ParisFacades.new()
	for i in range(0, c.size(), ParisDetail.CAFE):
		f.read(data["walls"], int(c[i]), data["homes"])
		var from := int(c[i + 1])
		var to := from + int(c[i + 2])
		found["cafes"] += 1
		if not f.shops or to > f.bays or (f.door >= from and f.door < to):
			found["astray"].append((f.a + Vector3(k.x, 0.0, k.y) * City.CHUNK).round())


## Terraces stand before a cafe and leave the footpaths free.
func _check_cafes(map: ParisMap, near: Dictionary, found: Dictionary) -> void:
	check(found["cafes"] > 100 and found["astray"].is_empty(), "%d cafes have their tables outside their own front (wrong: %s)" % [found["cafes"], found["astray"]])

	var rows := map.guests
	var afloat := 0
	var in_way := 0
	for i in range(0, rows.size(), CafeGuests.GUEST):
		afloat += int(absf(map.ground_height(rows[i], rows[i + 2]) - rows[i + 1]) > 0.25)
		in_way += int(_on_path(map, near, Vector2(rows[i], rows[i + 2]), 0.5))
	var n := rows.size() / CafeGuests.GUEST
	check(n > 1000 and afloat <= n / 100 and in_way <= n / 100, "%d guests sit on the ground (%d do not) and beside the footpaths (%d on one)" % [n, afloat, in_way])


## Terraces have guests by day.
func _check_terraces(game: Node, map: ParisMap) -> void:
	var g: CafeGuests = game.guests
	var rows := map.guests
	var was := [g.focus, g.hour]
	g.focus = Vector3(rows[0], rows[1], rows[2])
	var shown := []
	for h: float in [4.0, 15.0, 4.0]:
		g.hour = h
		g.look_around(1000)
		shown.append(g.shown())
	check(shown[0] == 0 and shown[1] > 3 and shown[2] == 0 and not g._near.has(0), "the terraces are full by day and empty at 4 in the morning %s" % [shown])
	g.focus = was[0]
	g.hour = was[1]


## Counts the trees and railings of a chunk, and those in the wrong place.
func _look_at_parks(map: ParisMap, k: Vector2i, data: Dictionary, near: Dictionary, found: Dictionary) -> void:
	var links := map.roads.links
	var origin := Vector3(k.x, 0.0, k.y) * City.CHUNK
	for i in range(0, (data["trees"] as PackedFloat32Array).size(), ParisChunks.TREE):
		var at: Vector3 = ParisChunks.tree_at(data["trees"], i, origin)["pos"]
		var q := Vector2(at.x, at.z)
		found["trees"] += 1
		found["afloat"] += int(absf(map.ground_height(at.x, at.z) - at.y) > 0.6)
		found["in_way"] += int(_on_path(map, near, q, 0.3))
	var r: PackedFloat32Array = data["rails"]
	for i in range(0, r.size(), ParisDetail.RAIL):
		var a := Vector2(r[i] + origin.x, r[i + 2] + origin.z)
		var b := Vector2(r[i + 3] + origin.x, r[i + 5] + origin.z)
		found["rails"] += 1
		for l: int in near.get(Vector2i(((a + b) * 0.5 / PLACE).floor()), {}):
			if Geometry2D.segment_intersects_segment(a, b, map.roads.walk[links[l]], map.roads.walk[links[l + 1]]) != null:
				found["barred"].append(a.round())
				break


## Trees stand on the ground and railings beside the footpaths: neither is in anybody's way.
func _check_parks(found: Dictionary) -> void:
	var trees: int = found["trees"]
	var afloat: int = found["afloat"]
	var in_way: int = found["in_way"]
	var rails: int = found["rails"]
	var barred: Array = found["barred"]
	check(trees > 1500 and afloat <= trees / 100, "%d trees stand on the ground (%d do not)" % [trees, afloat])
	check(in_way <= trees / 100, "and leave room to walk (%d on a footpath)" % in_way)
	check(rails > 100 and barred.is_empty(), "%d railings, and none bars a footpath (wrong: %s)" % [rails, barred])


## A car stops at a lamp post.
func _check_paris_posts(game: Node, v: Vehicle) -> void:
	var here := v.global_position
	var posts: Array[Vector3] = []
	for l: Vector4 in City.paris.lamps_near(here, 60.0):
		var at := Vector3(l.x, City.ground_height(l.x, l.z), l.z)
		if l.y - at.y > 3.0 and l.y - at.y < 5.0:        # a lantern, not a mast or a lamp under an awning
			posts.append(at)
	posts.sort_custom(func(a: Vector3, b: Vector3) -> bool: return a.distance_squared_to(here) < b.distance_squared_to(here))
	var nearest := v.half_extents.z + 1.2                    # it bounces back a little
	var along := -INF
	for post in posts.slice(0, 8):
		var way: Vector3 = City.nearest_lane(post)["dir"]
		v.place(post - way * 9.0 + Vector3.UP * 0.8, way)
		_clear_street(game.traffic, post)
		await frames(30)
		Input.action_press("accelerate")
		await frames(110)
		Input.action_release("accelerate")
		along = (v.global_position - post).dot(way)
		if along > -nearest:
			break                                            # else something before the post was in the way: try another
	check(along > -nearest and along < 1.0, "a lamp post stops the car (%.1f m from it, of %d posts)" % [-along, posts.size()])


## What makes the city look real up close: see StreetLayout and ChunkDetail.
func _test_look() -> void:
	var blocks: Array[Vector2i] = []
	for z in range(-City.half_blocks, City.half_blocks, 2):
		for x in range(-City.half_blocks, City.half_blocks):
			if City.block_valid(Vector2i(x, z)):
				blocks.append(Vector2i(x, z))
	var things := 0
	var blocked := 0
	var clashes := 0
	for b in blocks:
		var boxes: Array[AABB] = []
		for p: Array in StreetLayout.props(b):
			var box := Transform3D(Basis(Vector3.UP, p[2]), p[1]) * StreetLayout.collision_box(p[0])
			boxes.append(box)
			# On the sidewalk, and clear of the strip where pedestrians walk.
			for c: Vector3 in [box.position, box.end]:
				var x := c.x - b.x * City.BLOCK
				var z := c.z - b.y * City.BLOCK
				var d := minf(minf(x, City.BLOCK - x), minf(z, City.BLOCK - z))
				if d < City.ROAD_HALF or d > 9.0:
					blocked += 1
		for t: Dictionary in City.block_trees(b):
			boxes.append(AABB(t["pos"] - Vector3(0.23, 0.0, 0.23), Vector3(0.46, 3.0, 0.46)))
		for i in boxes.size():
			for k in i:
				if boxes[i].intersects(boxes[k]):
					clashes += 1
		things += boxes.size()
	check(things > 10000 and blocked == 0, "%d trees, lamps, signs and benches leave room to walk" % things)
	check(clashes == 0, "and none stands in another (%d)" % clashes)

	for zone: int in [City.Zone.MIDTOWN, City.Zone.RESIDENTIAL, City.Zone.INDUSTRIAL]:
		var key := Vector2i.ZERO
		for b in blocks:
			if City.block_zone(b) == zone and City.block_zone(b + Vector2i(1, 1)) == zone:
				key = Vector2i(floori(b.x / 2.0), floori(b.y / 2.0))
		var ch := ChunkBuilder.build(key)
		var d := ChunkDetail.build(key)
		var triangles := 0
		for m in d.blocks:
			triangles += m.surface_get_array_index_len(0) / 3
		check(d.things.size() > 50 and triangles > ch.mesh.surface_get_array_index_len(0) / 3 * 3,
			"%s is modelled up close (%d triangles instead of %d, %d things)" % [["", "midtown", "a suburb", "a factory district"][zone], triangles,
				ch.mesh.surface_get_array_index_len(0) / 3, d.things.size()])
		_check_picture(key, ch.picture)
	await frames(1)


## The people, and the light at night.
func _test_people() -> void:
	# Growing the dense array must not hide an existing café guest in the sparse index.
	var guests := InstanceBatch.new(BoxMesh.new(), "Guests", false)
	for id: int in [3000, 4096, 3500, 11670]:
		guests.add(id, Transform3D(Basis.IDENTITY, Vector3(id, 0, 0)), Color.WHITE)
	guests.remove(4096)
	check(guests.size() == 3 and guests.place_of(11670).origin.x == 11670.0,
		"removing a guest after the batch grows preserves the last guest's slot")
	guests.node.free()

	var game: Node = load("res://scenes/main.tscn").instantiate()
	game.args = {"city": "invented"}
	root.add_child(game)
	await frames(60)
	var p: Player = game.player
	var body := p.visual as Person
	var crowd: CrowdView = game.peds._view
	check(crowd._near.size() > 0 and crowd._near.size() <= CrowdView.POOL * Person.PEOPLE.size(),
		"the nearest %d people have a skeleton" % crowd._near.size())

	Input.action_press("move_forward")
	await frames(25)
	check(body.clip == "brisk", "the player walks (%s)" % body.clip)
	Input.action_press("sprint")
	await frames(25)
	check(body.clip == "jog", "runs with Shift (%s)" % body.clip)
	Input.action_release("sprint")
	Input.action_release("move_forward")
	_check_gaits()
	p.stun = 0.8
	await frames(5)
	check(body.clip == "fall", "falls when hit")
	await frames(90)
	check(body.clip == "idle", "and gets up again")

	var v: Vehicle = game.last_vehicle
	game._enter_vehicle(v)
	Input.action_press("accelerate")
	await frames(90)
	Input.action_release("accelerate")
	check(v.occupant.visible and v.forward_speed > 5.0, "someone sits at the wheel while driving (%.0f km/h)" % (v.forward_speed * 3.6))
	Input.action_press("brake")
	var n := 0
	while v.forward_speed > 0.5 and n < 300:
		await physics_frame
		n += 1
	Input.action_release("brake")
	game._toggle_vehicle()
	await frames(5)
	check(not v.occupant.visible, "and the seat is empty afterwards")
	game.tod.hour = 22.0
	await frames(3)
	check(game.lamps.lit_count() >= 3, "the street lamps are lit at night (%d with shadows)" % game.lamps.lit_count())
	game.queue_free()
	await frames(2)


## The height map that the daylight is computed from (see CityLight).
func _check_picture(key: Vector2i, picture: PackedByteArray) -> void:
	var wrong := 0
	var seen := 0
	for bz in 2:
		for bx in 2:
			for bd: Dictionary in City.block_buildings(key * 2 + Vector2i(bx, bz)):
				if bd["collide"] and bd["min"].y < 1.0:
					var at := Vector2i(((bd["min"] + bd["max"]) * 0.5 - Vector3(key.x, 0.0, key.y) * City.CHUNK).x,
						((bd["min"] + bd["max"]) * 0.5 - Vector3(key.x, 0.0, key.y) * City.CHUNK).z)
					seen += 1
					if picture[(at.y * CityLight.PIXELS + at.x) * 4] < floori(bd["max"].y):
						wrong += 1
			for c: Array in StreetLayout.containers(key * 2 + Vector2i(bx, bz)):
				var at: Vector3 = (c[0] + c[1]) * 0.5 - Vector3(key.x, 0.0, key.y) * City.CHUNK
				seen += 1
				if picture[(int(at.z) * CityLight.PIXELS + int(at.x)) * 4] < 2:
					wrong += 1
	check(seen > 0 and wrong == 0 and picture[(100 * CityLight.PIXELS + 100) * 4] == 0,
		"  and its light knows every building (%d)" % seen)


## In a moving car in the invented city, and on foot in Paris.
func _check_city_map(game: Node, close_key: Key) -> void:
	var menu: PauseMenu = game.pause_menu
	await _tap(KEY_M, KEY_SEMICOLON)  # M on an AZERTY keyboard
	var city_map := menu.city_map
	check(paused and city_map.is_visible_in_tree(), "M opens the city map and pauses the game")
	check(not game.hud.visible and not menu.resume_button.is_visible_in_tree(), "the HUD and pause buttons stay out of the way")
	var screen := root.get_visible_rect().size
	check(city_map.get_global_rect().is_equal_approx(Rect2(screen * 0.05, screen * 0.9)), "the map leaves 5% on each side")
	var before := _snapshot(game)
	var area := Rect2(City.paris.corner, City.paris.size) if City.paris != null else Rect2().grow(City.coast)
	var full := city_map._scale
	var mid := city_map.center
	var fit := city_map.size / area.size
	check(city_map._project(area.get_center()).is_equal_approx(city_map.size * 0.5)
			and is_equal_approx(full, minf(fit.x, fit.y)), "the entire city fits at the same scale on both axes")
	for i in 4:
		await _tap(KEY_PLUS)
	var zoomed := city_map.center
	check(city_map._scale > full and city_map._player == Vector2(game.hud.minimap.center.x, game.hud.minimap.center.z)
			and Rect2(Vector2.ZERO, city_map.size).has_point(city_map._project(city_map._player)), "zoom keeps the player on the map")
	await _tap(KEY_RIGHT if zoomed.x < mid.x else KEY_LEFT)
	check(city_map.center != zoomed, "the arrow keys pan while paused")
	await _tap(KEY_HOME)
	check(city_map.center.is_equal_approx(mid) and is_equal_approx(city_map._scale, full), "Home restores the overview")
	await _tap(KEY_T)
	await frames(10)
	check(_snapshot(game) == before, "the city stands still and T cannot change the time")
	await _tap(close_key)
	check(not paused and not menu.visible and game.hud.visible and _snapshot(game) != before,
			"%s returns straight to the moving game with its HUD" % OS.get_keycode_string(close_key))


## The pause menu, through real key events, while everything is moving.
func _check_pause(game: Node) -> void:
	var menu: PauseMenu = game.pause_menu
	await _tap(KEY_ESCAPE)
	check(menu.visible and paused, "Esc opens the pause menu")
	await _tap(KEY_M)
	check(menu.resume_button.has_focus() and not menu.city_map.is_visible_in_tree(), "M leaves the pause menu alone")
	await frames(3)
	var before := _snapshot(game)
	await frames(60)
	check(_snapshot(game) == before, "cars, people and the clock stand still")
	await _tap(KEY_ESCAPE)
	check(not menu.visible and not paused, "Esc closes it")
	await frames(60)
	check(_snapshot(game) != before, "and the city moves again")
	await _tap(KEY_ESCAPE)
	await _tap(KEY_ENTER)
	check(not menu.visible and not paused, "Enter chooses Resume")

	# Settings, with the keyboard alone.
	Settings.auto_center = false
	await _tap(KEY_ESCAPE)
	await _tap(KEY_DOWN)
	await _tap(KEY_ENTER)
	check(menu.settings.visible and menu.settings.auto_center.has_focus(), "Down and Enter open the settings, on the first one")
	await _tap(KEY_M)
	check(menu.settings.auto_center.has_focus() and not menu.city_map.is_visible_in_tree(), "M leaves settings alone")
	await _tap(KEY_ENTER)
	var changed := Settings.auto_center
	Settings.auto_center = false
	Settings.load_saved()
	check(changed and Settings.auto_center, "Enter switches auto-center on, and it is saved")
	await _tap(KEY_ENTER)
	Settings.load_saved()
	check(not Settings.auto_center, "and off again")
	await _tap(KEY_DOWN)
	check(menu.settings.back_button.has_focus(), "Down goes to Back")
	for key: Key in [KEY_UP, KEY_UP, KEY_RIGHT, KEY_DOWN]:
		await _tap(key)
	check(menu.settings.volume.has_focus(), "the arrow keys reach the volume on the next tab")
	var loud := AudioServer.get_bus_volume_db(0)
	await _tap(KEY_LEFT)
	var softer := Settings.volume
	Settings.volume = 80
	Settings.load_saved()
	check(softer == 75 and Settings.volume == 75 and AudioServer.get_bus_volume_db(0) < loud, "Left turns it down, and it is saved")
	await _tap(KEY_RIGHT)
	await _tap(KEY_ESCAPE)
	check(menu.visible and not menu.settings.visible and menu.settings_button.has_focus(), "Esc goes back to the pause menu")
	await _tap(KEY_ESCAPE)
	check(not menu.visible and not paused, "and Esc again to the game")
	var broken := FileAccess.open(Settings.path, FileAccess.WRITE)
	broken.store_string("[camera]\nauto_center=\"maybe\"\n")
	broken.close()
	Settings.load_saved()
	check(not Settings.auto_center, "nonsense in the settings file is ignored")


func _snapshot(game: Node) -> Array:
	var car_positions := PackedVector3Array()
	for ai: AIDriver in game.traffic.drivers:
		car_positions.append(ai.pos)
	return [car_positions, game.peds.pos.duplicate(), game.vehicle.global_position if game.vehicle != null else Vector3.ZERO, game.tod.hour]


func _tap(key: Key, physical: Key = KEY_NONE) -> void:
	for down in [true, false]:
		var ev := InputEventKey.new()
		ev.keycode = key
		ev.physical_keycode = key if physical == KEY_NONE else physical
		ev.pressed = down
		Input.parse_input_event(ev)
		await process_frame
		await process_frame


## The sound files, the gears, and which cars are heard.
func _test_sounds() -> void:
	Sound.prepare()
	# A sound that Godot has not imported leaves a car silent: tools/ensure_imports.ps1 has to notice.
	var absent := Array(DirAccess.get_files_at(Sound.FOLDER)).filter(func(f: String) -> bool:
		return f.ends_with(".wav") and Sound._files.get(f.get_basename()) == null)
	check(absent.is_empty() and Sound._files.size() > 200, "all %d sounds are imported %s" % [Sound._files.size(), absent])
	var bad: Array[String] = []
	for kind: String in VehicleFactory.PRESETS:
		var preset: Dictionary = VehicleFactory.PRESETS[kind]
		var loops: Array = preset["loops"]
		var samples: String = preset.get("sound", kind)
		var titles := [samples + "_idle"]
		for k in range(1, loops.size()):
			titles.append_array(["%s_on%d" % [samples, k], "%s_off%d" % [samples, k]])
		for title: String in titles:
			var w := Sound.file(title)
			if w == null:
				bad.append(title)
				continue
			# In step means: a whole number of turns of the engine in every loop.
			var cycles := w.loop_end / (w.mix_rate * 120.0 / CarVoice.REFERENCE)
			if w.loop_mode != AudioStreamWAV.LOOP_FORWARD or absf(cycles - roundf(cycles)) > 1e-4 or _seam(w) > 1.0:
				bad.append(title)
		var horn_title := "horn_" + String(preset.get("horn", samples))
		var door_title := "door_" + String(preset.get("door", samples))
		var starter_title := "starter_" + String(preset.get("starter", samples))
		for req: String in [horn_title, door_title, starter_title]:
			if not Sound._files.has(req):
				bad.append(req)
	for title: String in ["roll", "wind", "skid", "scrape", "reverse",
			"horn_rolltop", "horn_small", "horn_coupe", "horn_german", "horn_italian", "horn_van", "horn_landau"]:
		if Sound.file(title).loop_mode != AudioStreamWAV.LOOP_FORWARD or _seam(Sound.file(title)) > 1.0:
			bad.append(title)
	for title: String in ["pop", "shift"]:
		if Sound.count(title) < 2:
			bad.append(title)
	check(bad.is_empty(), "every loop runs into its start without a click, in whole turns of the engine %s" % [bad])

	for kind: String in VehicleFactory.PRESETS:
		_check_gears(kind)
	await _check_own_car()
	await _check_voices()


func _test_city_sounds() -> void:
	Sound.prepare()
	var bad: Array[String] = []
	for title: String in ["hum", "leaves", "river", "fountain", "trickle", "murmur_few1", "murmur_few2", "murmur_many1", "murmur_many2"]:
		if Sound.file(title).loop_mode != AudioStreamWAV.LOOP_FORWARD or _seam(Sound.file(title)) > 1.0:
			bad.append(title)
	for title: String in ["talk_m", "talk_w", "cry_m", "cry_w", "cry_thief", "step_sole", "step_soft", "step_gravel", "step_grass",
			"sparrow", "pigeon", "blackbird", "swifts", "cup", "plate", "glass", "spoon", "chair"]:
		if Sound.count(title) < 2:
			bad.append(title)
	check(bad.is_empty(), "the loops of the city have no click, and there is more than one of every other sound %s" % [bad])
	check(CitySounds.song("blackbird", 5.0) > 0.9 and CitySounds.song("blackbird", 13.0) < 0.3 and CitySounds.song("swifts", 19.0) > 0.9, "blackbirds sing at dawn, swifts call in the evening")
	check(CitySounds.song("sparrow", 23.0) + CitySounds.song("blackbird", 23.0) + CitySounds.song("swifts", 23.0) + CitySounds.song("pigeon", 23.0) == 0.0, "and at night no bird does")
	check(CitySounds.bustle(3.0) < 0.35 and CitySounds.bustle(15.0) == 1.0, "the traffic in the distance dies down at night")

	# Next to the biggest terrace within earshot of Notre-Dame, a quarter past two.
	var rows: PackedFloat32Array = ParisMap.read("sounds.bin")["cafes"]
	var best := -1
	for i in range(0, rows.size(), 4):
		if Vector2(rows[i] - 230.0, rows[i + 2] - 150.0).length() < 500.0 and (best < 0 or rows[i + 3] > rows[best + 3]):
			best = i
	var game: Node = load("res://scenes/main.tscn").instantiate()
	game.args = {"at": "%f,%f" % [rows[best], rows[best + 2]], "hour": "14.2", "peds": "0", "cars": "0"}
	root.add_child(game)
	var beside := City.paris.roads.nearest_walk(Vector3(rows[best], 0.0, rows[best + 2]))
	game.player.teleport(Vector3(beside.x, City.ground_height(beside.x, beside.y), beside.y))
	var c: CitySounds = game.city_sounds
	var spent := 0.0
	for i in 700:
		await physics_frame
		spent += c.last_ms
	print("    %.2f ms a tick" % (spent / 700.0))
	check(_sounding(c.cafes) > 0 and _heard(c, "talk_") > 0 and _heard(c, "cup") > 0, "at a cafe one hears voices (%d phrases) and cups" % _heard(c, "talk_"))
	check(_heard(c, "step_") == 0, "nobody walks yet")
	check(_sounding(c.leaves) > 0 and _too_far(c) == 0, "what sounds is near")

	c.played.clear()
	game.rig.yaw = _free_way(game)
	Input.action_press("move_forward")
	var from: Vector3 = game.player.global_position
	await frames(240)
	Input.action_release("move_forward")
	await frames(20)
	var steps := _heard(c, "step_")
	var way := from.distance_to(game.player.global_position)
	check(way > 3.0 and way / steps > 0.5 and way / steps < 1.6, "the player's steps are heard: %d on %.0f m" % [steps, way])
	check(c.floor_at(Vector3(-757.0, 0.0, 747.0)) == 1 and c.floor_at(Vector3(371.0, 0.0, -238.0)) == 0 and c.floor_at(Vector3(407.0, 0.0, 213.0)) == 2, "on gravel in the park, on grass and on stone")

	# Three o'clock: Notre-Dame, some hundred meters away, strikes three times.
	c.played.clear()
	game.tod.hour = 14.99
	await frames(60 * 18)
	check(c.played.count("bell0") == 3, "Notre-Dame strikes three at three o'clock (%d)" % c.played.count("bell0"))
	c.played.clear()
	game.tod.hour = 15.99
	await frames(60 * 4)
	check(_heard(c, "bell") == 0, "and not at four")
	game.tod.hour = 11.99
	await frames(60 * 14)
	check(_heard(c, "bell") > 20, "at noon the bells ring")

	c.played.clear()
	game.peds.startled.emit(game.player.global_position, true, false)
	c.robbed(game.player.global_position)
	await frames(90)
	check(_heard(c, "cry_w") == 1 and _heard(c, "cry_thief") == 1, "people cry out")

	game.tod.hour = 4.0
	await frames(200)
	check(_sounding(c.cafes) == 0, "at four in the morning the cafe is silent")
	game.queue_free()
	await frames(3)


## The camera angle in which the player can walk the furthest.
func _free_way(game: Node) -> float:
	var best := 0.0
	var most := 0.0
	var at: Vector3 = game.player.global_position + Vector3.UP * 0.5
	for i in 24:
		var yaw := i * TAU / 24.0
		var to := at + Vector3(-sin(yaw), 0.0, -cos(yaw)) * 20.0
		var hit: Dictionary = game.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(at, to, Layers.WORLD))
		var free := 20.0 if hit.is_empty() else at.distance_to(hit["position"])
		if free > most:
			most = free
			best = yaw
	return best


func _heard(c: CitySounds, what: String) -> int:
	return c.played.filter(func(title: String) -> bool: return title.begins_with(what)).size()


func _sounding(loops: CitySounds.Loops) -> int:
	return loops.players.filter(func(p: AudioStreamPlayer3D) -> bool: return p.playing).size()


## Loops that play although their place is out of earshot.
func _too_far(c: CitySounds) -> int:
	var n := 0
	for loops: CitySounds.Loops in [c.leaves, c.river, c.fountains, c.cafes]:
		for p in loops.players:
			n += int(p.playing and p.position.distance_to(c.camera.global_position) > loops.hear + 10.0)
	return n


## The jump from the end of a loop to its start, compared with the biggest step inside it.
func _seam(w: AudioStreamWAV) -> float:
	var samples := w.data          # once: every read of the property copies it
	var biggest := 1
	for i in range(2, w.loop_end * 2, 6):
		biggest = maxi(biggest, absi(samples.decode_s16(i) - samples.decode_s16(i - 2)))
	return absf(samples.decode_s16(0) - samples.decode_s16(w.loop_end * 2 - 2)) / biggest


func _check_gears(kind: String) -> void:
	var p: Dictionary = VehicleFactory.PRESETS[kind]
	var d := Drivetrain.new(p)
	var top: float = p["top"]
	var step := 1.0 / 60.0
	var highest := 1
	var fine := true
	for i in 60 * 14:       # up to the top speed and back
		var speed := top * (i / 600.0 if i < 600 else maxf(1.0 - (i - 600) / 200.0, 0.0))
		d.step(step, speed, 1.0 if i < 600 else 0.0)
		highest = maxi(highest, d.gear)
		fine = fine and d.rpm >= d.idle * 0.99 and d.rpm <= d.redline * 1.05
	check(fine and highest >= d.tops.size() - 1 and d.gear == 1 and d.rpm < d.idle * 1.1,
		"%s: changes up to gear %d and back to 1, always between idle and the redline" % [kind, highest])
	var shifts := 0
	for s in range(2, int(top)):
		for throttle: float in [0.1, 0.4, 1.0]:
			d.settle(s)
			for i in 60:
				d.step(step, s, throttle)
			var gear := d.gear
			for i in 180:
				d.step(step, s, throttle)
				shifts += int(d.gear != gear)
				gear = d.gear
	check(shifts == 0, "%s: at a steady speed it stays in one gear (%d changes)" % [kind, shifts])


func _add_sounds(tm: TrafficManager) -> CarSounds:
	var cam := Camera3D.new()
	world.add_child(cam)
	var sounds := CarSounds.new()
	sounds.traffic = tm
	sounds.camera = cam
	world.add_child(sounds)
	return sounds


func _check_own_car() -> void:
	_add_ground()
	var tm := TrafficManager.new()
	tm.target_count = 0
	world.add_child(tm)
	var sounds := _add_sounds(tm)
	var v := VehicleFactory.create("coupe", Color.WHITE)
	world.add_child(v)
	v.place(Vector3(0.0, v.ride_height, 0.0), Vector3.FORWARD)
	var wall := StaticBody3D.new()
	wall.collision_layer = Layers.WORLD
	var cs := CollisionShape3D.new()
	cs.shape = BoxShape3D.new()
	(cs.shape as BoxShape3D).size = Vector3(20.0, 4.0, 2.0)
	wall.add_child(cs)
	wall.position = Vector3(0.0, 2.0, -150.0)
	world.add_child(wall)
	v.occupied = true
	sounds.enter(v, false)
	check(sounds.played.has("starter_coupe") and sounds.own.drivetrain.rpm == 0.0, "a parked car has to be started")
	await frames(90)
	var idle := sounds.own.drivetrain.rpm
	check(absf(idle - sounds.own.drivetrain.idle) < 120.0 and sounds.own._engine.playing, "then it idles (%.0f rpm)" % idle)
	v.throttle = 1.0
	var revs := 0.0
	for i in 150:
		await physics_frame
		revs = maxf(revs, sounds.own.drivetrain.rpm)
	check(revs > 5000.0 and sounds.own.drivetrain.gear > 1 and sounds.own._road.playing, "and revs when driving off (%.0f rpm)" % revs)
	check(not sounds.own._skid.playing, "without squealing tires")
	v.throttle = 0.0
	v.steer_input = 1.0
	v.handbrake = true
	await frames(20)
	check(v.slide > 0.4 and sounds.own._skid.playing, "the tires squeal in a slide")
	v.reset_inputs()
	v.drivetrain = sounds.own.drivetrain
	v.heard = true
	await frames(120)
	check(not sounds.own._skid.playing, "and fall silent after it")
	sounds.played.clear()
	v.place(Vector3(0.0, v.ride_height, -130.0), Vector3.FORWARD)
	v.linear_velocity = Vector3.FORWARD * 15.0
	await frames(100)
	check(sounds.played.any(func(s: String) -> bool: return s.begins_with("crash")), "driving into a wall is heard (%s)" % [sounds.played])
	sounds.horn = true
	await frames(3)
	check(sounds._horn.playing, "the horn works")
	sounds.horn = false
	await frames(3)
	check(not sounds._horn.playing, "and stops")
	v.place(Vector3(0.0, v.ride_height, 0.0), Vector3.FORWARD)
	v.linear_velocity = Vector3.ZERO
	v.brake_input = 1.0
	await frames(60)
	check(v.reversing and sounds.own._reverse.playing, "reversing produces straight-cut reverse gear whine")
	v.reset_inputs(true)
	v.occupied = false
	sounds.leave(v)
	await frames(120)
	check(not sounds.own.in_use(), "the engine stops when the player gets out")
	sounds.queue_free()
	tm.queue_free()
	v.queue_free()
	await frames(2)


func _check_voices() -> void:
	_add_city()
	var tm := TrafficManager.new()
	world.add_child(tm)
	tm.rng.seed = 5
	tm.focus = DOWNTOWN
	tm.target_count = 200
	var sounds := _add_sounds(tm)
	sounds.camera.position = DOWNTOWN + Vector3.UP * 2.0
	tm.prefill()
	var most := 0
	var wrong := 0
	var cost := 0.0
	for s in 20:
		await frames(60)
		cost += sounds.last_ms
		var used := sounds.voices.filter(func(x: CarVoice) -> bool: return x.in_use() and not x.leaving)
		most = maxi(most, used.size())
		var heard := {}
		var farthest := 0.0
		for x: CarVoice in used:
			heard[x.driver] = true
			farthest = maxf(farthest, x.driver.pos.distance_to(sounds.camera.position))
		var in_use := sounds.voices.filter(func(x: CarVoice) -> bool: return x.in_use()).size()
		var sure := farthest * 0.7 if in_use == CarSounds.VOICES else CarSounds.HEAR * 0.9
		for ai in tm.drivers:
			wrong += int(not heard.has(ai) and ai.pos.distance_to(sounds.camera.position) < sure)
	print("    script cost per tick %.2f ms" % (cost / 20.0))
	check(most > 4 and wrong == 0, "of %d cars, the nearest are heard (up to %d)" % [tm.drivers.size(), most])
	sounds.camera.position += Vector3.UP * 500.0
	await frames(60)
	check(not sounds.voices.any(func(x: CarVoice) -> bool: return x.in_use()), "none of them from far away")

	# Block this driver's actual route. Another driver starting in the same lane
	# can plan a different turn and pass the parked car without stopping.
	var ai := tm.spawn_car(Vector2i(-4, -5), Vector2i(1, 0), 0, 20.0, "rolltop")
	var ahead := ai._point_ahead(28.0)
	_clear_street(tm, ahead, ai)
	var mine := VehicleFactory.create("coupe", Color.WHITE)
	world.add_child(mine)
	mine.place(ahead + Vector3.UP * mine.ride_height, ai.fwd)
	mine.reset_inputs(true)
	tm.keep_vehicle(mine)
	tm.focus = ahead
	sounds.camera.position = ahead + Vector3.UP * 3.0
	sounds.enter(mine, true)
	var honked := false
	var n := 0
	while not honked and n < 60 * 15:
		await physics_frame
		n += 1
		honked = sounds._other_horn.playing and sounds._honking.driver == ai
	check(honked, "a driver behind the player's car honks after a while (%.0f s)" % (n / 60.0))


const DOWNTOWN := Vector3(-350.0, 0.0, -450.0)


func _add_city() -> ChunkManager:
	var cm := ChunkManager.new()
	cm.view_radius = 2
	world.add_child(cm)
	cm.focus = DOWNTOWN
	cm.load_now()
	return cm


func _test_traffic() -> void:
	_add_city()
	var tm := TrafficManager.new()
	world.add_child(tm)
	tm.rng.seed = 7
	tm.focus = DOWNTOWN
	tm.target_count = 90
	tm.prefill()
	check(tm.drivers.size() == 90, "90 cars on the streets at once")
	await frames(60)
	var speed_sum := 0.0
	var speed_n := 0
	var stopped := 0
	var near := 0
	var overlaps := 0
	var flipped := 0
	var cost := 0.0
	var worst := 0.0
	var seconds := 60
	for s in seconds:
		for i in 60:
			await physics_frame
			cost += tm.last_ms
			worst = maxf(worst, tm.last_ms)
		near += tm.cars.size()
		for i in tm.drivers.size():
			var a := tm.drivers[i]
			speed_sum += absf(a.speed)
			speed_n += 1
			if a.wait_time > 20.0:
				stopped += 1
			if a.vehicle != null and a.vehicle.is_flipped():
				flipped += 1
			for j in range(i + 1, tm.drivers.size()):
				if a.pos.distance_squared_to(tm.drivers[j].pos) < 2.0 * 2.0:
					overlaps += 1
	var avg := speed_sum / maxf(speed_n, 1.0)
	print("    %d s: average speed %.1f m/s, %.0f physics cars; script cost per tick %.2f ms (worst %.2f)" % [
		seconds, avg, float(near) / seconds, cost / (seconds * 60), worst])
	print("    waiting > 20 s: %.1f %%, overlapping pairs per second: %.2f, gave up: %d" % [
		100.0 * stopped / speed_n, float(overlaps) / seconds, tm.give_ups.size()])
	for g in tm.give_ups:
		print("      ", g)
	check(avg > 4.0, "traffic keeps moving")
	check(near > seconds * 2, "some of it as physics bodies (%.0f cars on average)" % (float(near) / seconds))
	check(tm.drivers.size() >= 85, "the streets stay full (%d cars)" % tm.drivers.size())
	check(tm.give_ups.size() <= 6, "few cars get stuck or lost")
	check(flipped == 0, "no car flips over")
	check(float(overlaps) / seconds < 1.0, "cars do not drive through each other")

	# The player moves: far cars become physics cars and back, and nodes are reused.
	var nodes := Performance.get_monitor(Performance.OBJECT_NODE_COUNT)
	for i in 6:
		tm.focus = DOWNTOWN + Vector3(100.0 if i % 2 == 0 else -100.0, 0.0, 0.0)
		await frames(90)
		for v in tm.cars:
			if v.global_position.y < -1.0:
				flipped += 1
	check(flipped == 0, "switching between physics and rails loses no car")
	var grown := Performance.get_monitor(Performance.OBJECT_NODE_COUNT) - nodes
	check(grown < 200, "vehicle nodes are pooled (%d more nodes)" % grown)


func _test_crowd() -> void:
	_add_city()
	var tm := TrafficManager.new()
	world.add_child(tm)
	tm.focus = DOWNTOWN
	tm.target_count = 40
	var pm := PedestrianManager.new()
	world.add_child(pm)
	pm.traffic = tm
	tm.peds = pm
	pm.focus = DOWNTOWN
	pm.target_count = 240
	pm.prefill()
	tm.prefill()
	check(pm.alive == 240, "240 people on the sidewalks at once")
	var start := pm.pos.duplicate()
	var cost := 0.0
	var worst := 0.0
	var crossed := 0
	for i in 60 * 40:
		await physics_frame
		cost += pm.last_ms
		worst = maxf(worst, pm.last_ms)
		crossed = maxi(crossed, pm._on_crosswalks.size())
	var walked := 0
	var on_ground := 0
	var on_road := 0
	for i in pm.state.size():
		if pm.state[i] != PedestrianManager.WALKING:
			continue
		if start[i].distance_to(pm.pos[i]) > 10.0:
			walked += 1
		if pm.pos[i].y >= -0.01 and pm.pos[i].y <= City.CURB_H + 0.01:
			on_ground += 1
		if City.ground_height(pm.pos[i].x, pm.pos[i].z) < 0.1 and pm._crossing[i] == 0:
			on_road += 1
	print("    script cost per tick %.2f ms (worst %.2f), up to %d crosswalks in use" % [cost / 2400.0, worst, crossed])
	check(pm.alive >= 225, "the crowd stays full (%d)" % pm.alive)
	check(walked >= pm.alive * 0.9, "people walk (%d of %d moved > 10 m in 40 s)" % [walked, pm.alive])
	check(on_ground == pm.alive, "people stay on the ground")
	check(on_road == 0, "and off the road, unless crossing")
	check(crossed > 0, "some cross the street")

	# A car on the sidewalk scares people away and knocks down the one it hits.
	tm.target_count = 0
	var victim := -1
	for i in pm.state.size():
		if pm.state[i] == PedestrianManager.WALKING and pm._crossing[i] == 0 and pm.left[i] > 25.0 \
				and City.block_zone(pm._block[i]) == City.Zone.DOWNTOWN:   # no street trees there
			victim = i
			break
	var v := VehicleFactory.create("landau", Color.WHITE)
	world.add_child(v)
	tm.keep_vehicle(v)
	pm.player_vehicle = v
	tm.focus = pm.pos[victim]
	v.place(pm.pos[victim] - pm.step[victim] * 6.0 + Vector3.UP * v.ride_height, pm.step[victim])
	v.linear_velocity = pm.step[victim] * 15.0
	await frames(4)
	check(pm.flee[victim] > 0.0, "people run from a fast car")
	await frames(40)
	check(pm.state[victim] == PedestrianManager.DOWN, "someone hit at speed is knocked down")
	await frames(120)
	check(pm.pos[victim].y > -0.5 and pm.pos[victim].y < 4.0, "and ends up on the ground (y %.2f)" % pm.pos[victim].y)


func _mesh_tris(m: Mesh) -> int:
	if m == null:
		return -1
	var tot := 0
	for s in m.get_surface_count():
		var a: Array = m.surface_get_arrays(s)
		if a[Mesh.ARRAY_INDEX] != null:
			tot += (a[Mesh.ARRAY_INDEX] as PackedInt32Array).size() / 3
		elif a[Mesh.ARRAY_VERTEX] != null:
			tot += (a[Mesh.ARRAY_VERTEX] as PackedVector3Array).size() / 3
	return tot


## Surface of the parts `ids` (see carkit.py) of a car's opaque mesh, in square metres.
func _part_area(mesh: Mesh, ids: Array[int]) -> float:
	var a := mesh.surface_get_arrays(0)
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var uv: PackedVector2Array = a[Mesh.ARRAY_TEX_UV]
	var idx: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	var area := 0.0
	for k in range(0, idx.size(), 3):
		if int(uv[idx[k]].x + 0.5) in ids:
			area += (v[idx[k + 1]] - v[idx[k]]).cross(v[idx[k + 2]] - v[idx[k]]).length() * 0.5
	return area


## The surface (m²) of what shines red with the rear lamps but is no lamp: lettering, or anything more than 0.75 m ahead of the tail.
func _false_lamp_area(mesh: Mesh) -> float:
	var a := mesh.surface_get_arrays(0)
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var uv: PackedVector2Array = a[Mesh.ARRAY_TEX_UV]
	var idx: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	var tail := mesh.get_aabb().end.z - 0.75
	var area := 0.0
	for k in range(0, idx.size(), 3):
		if int(uv[idx[k]].x + 0.5) == 4 and (v[idx[k]].z < tail or int(uv[idx[k]].y + 0.5) == 2):
			area += (v[idx[k + 1]] - v[idx[k]]).cross(v[idx[k + 2]] - v[idx[k]]).length() * 0.5
	return area


## The surface of the emblems (`badge` 1) or the lettering (2) of a car, which its models carry in UV.y.
func _badge_area(mesh: Mesh, badge: int) -> float:
	var a := mesh.surface_get_arrays(0)
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var uv: PackedVector2Array = a[Mesh.ARRAY_TEX_UV]
	var idx: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	var area := 0.0
	for k in range(0, idx.size(), 3):
		if int(uv[idx[k]].y + 0.5) == badge:
			area += (v[idx[k + 1]] - v[idx[k]]).cross(v[idx[k + 2]] - v[idx[k]]).length() * 0.5
	return area


## Automated performance & asset budget guardrails (see CLAUDE.md).
func _test_budgets() -> void:
	# 1. Vehicle model LODs, wheel budgets, instanced detail batches, and pool size.
	VehicleFactory.prepare_details()
	var seen_models := {}
	var bad_far := []
	var bad_tiny := []
	var bad_wheel := []
	var bad_detail := []
	var bad_origin := []
	var bad_shape := []
	var bad_badges := []
	var bad_lamps := []
	var bad_distant := []
	for kind: String in VehicleFactory.PRESETS:
		check(kind in VehicleFactory.KINDS and not VehicleFactory.PALETTES.get(kind, []).is_empty(),
				"%s has paint colours and is available as a starter and in traffic" % kind)
	for kind: String in VehicleFactory.KINDS:
		var pool: int = TrafficManager.POOL.get(kind, 0)
		check(CarDistribution.CATALOG.has(kind) and pool >= 1 and pool <= 3, "%s has a place in the distribution and 1-3 pooled cars" % kind)
		var model: String = VehicleFactory.preset_of(kind)["model"]
		var dm := VehicleFactory.distant_mesh(kind)
		if dm.get_surface_count() != 1:
			bad_distant.append("%s(%d)" % [kind, dm.get_surface_count()])
		var fm := VehicleFactory.far_mesh(kind)
		if fm.get_surface_count() != 1:
			bad_distant.append("%s:far(%d)" % [kind, fm.get_surface_count()])
		if seen_models.has(model):
			continue
		seen_models[model] = true
		var far_t := _mesh_tris(Look.car_mesh(model, "far"))
		var wheel_t := _mesh_tris(Look.car_mesh(model, "wheel"))
		var tiny_t := _mesh_tris(Look.car_mesh(model, "tiny")) if Look.has_car_mesh(model, "tiny") else -1
		var mid_m := VehicleFactory.mid_mesh(kind)
		var det_m := VehicleFactory.detail_mesh(kind)
		var det_t := _mesh_tris(det_m)
		if far_t <= 0 or far_t > 3000:
			bad_far.append("%s(%d)" % [model, far_t])
		if tiny_t <= 0 or tiny_t > 1800:
			bad_tiny.append("%s(%d)" % [model, tiny_t])
		if wheel_t <= 0 or wheel_t > 2800:
			bad_wheel.append("%s(%d)" % [model, wheel_t])
		if mid_m.get_surface_count() != 2 or det_m.get_surface_count() != 3 or det_t < 4000 or det_t > 25000:
			bad_detail.append("%s(mid=%d,det=%d,tris=%d)" % [model, mid_m.get_surface_count(), det_m.get_surface_count(), det_t])
		# The simplified car keeps its lamps and its outline (a W123 without a face stood at the curb for a while).
		var body := Look.car_mesh(model, "body")
		var lamps := _part_area(mid_m, VehicleFactory.LAMP_PARTS) / (_part_area(body, VehicleFactory.LAMP_PARTS)
				+ 4.0 * _part_area(Look.car_mesh(model, "wheel"), VehicleFactory.LAMP_PARTS))
		var off := (mid_m.get_aabb().size - body.get_aabb().size).abs()
		if lamps < 0.85 or off.x > 0.03 or off.z > 0.03:
			bad_shape.append("%s(lamps %d%%, width off by %.2f m, length by %.2f m)" % [model, lamps * 100, off.x, off.z])
		# Its maker's emblem stays on; the lettering, a pixel high from there, doesn't. (The Saab only has lettering.)
		var emblems := _badge_area(body, 1)
		var letters := _badge_area(body, 2)
		if emblems + letters < 0.0005 or _badge_area(mid_m, 1) < emblems * 0.6 or _badge_area(mid_m, 2) > 0.0:
			bad_badges.append("%s(emblems %.1f cm2, %.1f simplified, letters %.1f cm2)" % [model, emblems * 1e4, _badge_area(mid_m, 1) * 1e4, letters * 1e4])
		# The red coachline of the Lauréate was made of tail lamp, and shone along the whole car with the brakes.
		if _false_lamp_area(body) + _false_lamp_area(mid_m) + _false_lamp_area(fm) > 0.0:
			bad_lamps.append("%s(%.1f cm2)" % [model, _false_lamp_area(body) * 1e4])
		if det_m.get_aabb().position.y < -0.05 or fm.get_aabb().position.y < -0.05:
			bad_origin.append("%s(det=%.2f,far=%.2f)" % [model, det_m.get_aabb().position.y, fm.get_aabb().position.y])
	check(bad_shape.is_empty(), "simplified cars at 16-68 m keep their lamps and their outline (%s)" % [bad_shape])
	check(bad_badges.is_empty(), "every car wears its maker's badges, and keeps the emblems at 16-68 m (%s)" % [bad_badges])
	check(bad_lamps.is_empty(), "nothing but the rear lamps shines with the rear lamps (%s)" % [bad_lamps])
	check(bad_far.is_empty(), "all %d car models keep 'far' <= 3000 tris (%s)" % [seen_models.size(), bad_far])
	check(bad_tiny.is_empty(), "all %d car models include 'tiny' <= 1800 tris (%s)" % [seen_models.size(), bad_tiny])
	check(bad_wheel.is_empty(), "all %d car models keep 'wheel' <= 2800 tris (%s)" % [seen_models.size(), bad_wheel])
	check(bad_detail.is_empty(), "all %d car models build simplified instanced detail LODs <= 25000 tris (%s)" % [seen_models.size(), bad_detail])
	check(bad_origin.is_empty(), "instanced car LODs stay unlifted at road y=0 to match Vehicle shader (%s)" % [bad_origin])
	check(bad_distant.is_empty(), "far and distant traffic car meshes carry no car_ground decal (%s)" % [bad_distant])
	var pool_total := 0
	for n: int in TrafficManager.POOL.values():
		pool_total += n
	check(pool_total <= 32, "TrafficManager.POOL stays lean at startup (%d pooled cars)" % pool_total)

	# 2. Tree shadow proxies and bush budgets.
	var bad_trees := []
	for name: String in ["shade", "round_shade", "plane_shade"]:
		var t := _mesh_tris(Look.thing_mesh(name))
		if t <= 0 or t > 2200:
			bad_trees.append("%s(%d)" % [name, t])
	for name: String in ["far_shade", "round_far_shade", "plane_far_shade"]:
		var t := _mesh_tris(Look.thing_mesh(name))
		if t <= 0 or t > 450:
			bad_trees.append("%s(%d)" % [name, t])
	var bush_t := _mesh_tris(Look.thing_mesh("bush"))
	if bush_t <= 0 or bush_t > 500:
		bad_trees.append("bush(%d)" % bush_t)
	check(bad_trees.is_empty(), "tree shadow proxies and bush stay within triangle budgets (%s)" % [bad_trees])

	# 3. Surface normal maps capped at <= 1024 px in .import files.
	var dir := DirAccess.open("res://assets/surfaces")
	var normals_checked := 0
	var bad_normals := []
	if dir != null:
		for f: String in dir.get_files():
			if not f.ends_with("_normal.webp.import"):
				continue
			normals_checked += 1
			var text := FileAccess.get_file_as_string("res://assets/surfaces/" + f)
			var limit := 0
			for line in text.split("\n"):
				if line.begins_with("process/size_limit="):
					limit = int(line.trim_prefix("process/size_limit="))
					break
			if limit <= 0 or limit > 1024:
				bad_normals.append("%s(%d)" % [f, limit])
	check(normals_checked >= 15 and bad_normals.is_empty(), "%d surface normal maps capped <= 1024 px (%s)" % [normals_checked, bad_normals])

	# 4. Rendering settings: occlusion culling, MSAA <= 2x, 2-split shadows, dusk/night-only Glow.
	check(bool(ProjectSettings.get_setting("rendering/occlusion_culling/use_occlusion_culling", false)), "occlusion culling is enabled in project.godot")
	var msaa := int(ProjectSettings.get_setting("rendering/anti_aliasing/quality/msaa_3d", 0))
	check(msaa <= 1, "MSAA stays at 2x or lower (setting %d)" % msaa)
	var env := Environment.new()
	var sun := DirectionalLight3D.new()
	var moon := DirectionalLight3D.new()
	world.add_child(sun)
	world.add_child(moon)
	Look.light(env, sun)
	check(sun.directional_shadow_mode == DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS and not sun.directional_shadow_blend_splits,
		"sun uses 2 unblended shadow splits")
	var light := CityLight.create()
	world.add_child(light)
	var lamps := StreetLamps.new()
	world.add_child(lamps)
	var tod := TimeOfDay.new()
	tod.sun = sun
	tod.moon = moon
	tod.env = env
	tod.city_light = light
	tod.lamps = lamps
	world.add_child(tod)
	tod.hour = 14.0
	tod.apply()
	var day_glow := env.glow_enabled
	tod.hour = 22.0
	tod.apply()
	var night_glow := env.glow_enabled
	check(not day_glow and night_glow, "Glow is off by day and on at night")

	# 5. Shader invariants: dedicated lightweight far shaders and no per-vertex inverse(MODEL_MATRIX).
	check(ParisLook.far_material().shader != ParisLook.material().shader and ParisLook.far_wall_material().shader != ParisLook.wall_material().shader,
		"distant Paris sheets use dedicated lightweight far shaders")
	check(ParisLook.around_material().shader == ParisLook.far_material().shader and ParisLook.around_wall_material().shader == ParisLook.far_wall_material().shader,
		"outer around blocks share the lightweight far shaders")
	var bad_shaders := []
	for path: String in ["res://shaders/leaves.gdshaderinc", "res://shaders/bark.gdshader"]:
		for line in FileAccess.get_file_as_string(path).split("\n"):
			var code := line.split("//")[0]
			if code.contains("inverse(MODEL_MATRIX)"):
				bad_shaders.append(path)
				break
	check(bad_shaders.is_empty(), "foliage shaders avoid per-vertex inverse(MODEL_MATRIX) (%s)" % [bad_shaders])

	# 6. Paris lazy startup, occluders, and ParisAround invariants.
	var map := ParisMap.open()
	City.paris = map
	var lazy_walk := 0
	for y in map.roads.walk_y:
		if is_nan(y):
			lazy_walk += 1
	check(lazy_walk == map.roads.walk.size() and lazy_walk > 100000, "ParisRoads.walk_y stays 100%% lazy at startup (%d verts)" % lazy_walk)
	var h0 := map.roads.walk_height(0)
	check(not is_nan(h0) and not is_nan(map.roads.walk_y[0]), "walk_height() computes and caches on first access")

	var tr := ParisTraffic.new()
	world.add_child(tr)
	tr.focus = ParisMap.START
	var eager_park := tr.parking._place_ready.count(1)
	tr.parking.fill()
	tr.flush_fleets()
	var filled_park := tr.parking._place_ready.count(1)
	check(eager_park == 0 and filled_park > 50 and filled_park < map.roads.spaces.size() / 20,
		"ParisParking computes transforms lazily (%d at init, %d of %d after fill)" % [eager_park, filled_park, map.roads.spaces.size()])
	var f_r5 := tr.fleet_of("renault5")
	check(f_r5.detail.node.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		and f_r5.close.node.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		and f_r5.distant.node.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		and f_r5.shadow.node.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		and f_r5.shadow.mm.mesh == VehicleFactory.distant_mesh("renault5"),
		"Fleet casts shadows only via lightweight tiny shadow-only proxy batch")
	check(tr.fleet_of("taxi").detail == tr.fleet_of("landau").detail and tr._batches.size() == seen_models.size() * 4,
		"taxi shares landau MultiMesh batches (%d unique batches for %d models)" % [tr._batches.size(), seen_models.size()])
	var detail_cars := 0
	for k in seen_models.keys():
		detail_cars += tr.fleet_of(k).detail.size()
	check(ParisParking.NEAR <= 16.0 and detail_cars > 5,
		"parked cars use instanced high-detail LODs up to %.0f m without expanding physics radius (%d in detail)" % [TrafficManager.DETAIL_RANGE, detail_cars])
	var jump := ParisMap.START + Vector3(-500.0, 0.0, -500.0)
	tr.focus = jump
	tr.flush_fleets()
	check(f_r5.detail.mm.custom_aabb.has_point(jump) and f_r5.detail.mm.custom_aabb.size.y >= 60.0,
		"flush_fleets updates MultiMesh bounds immediately on focus jumps with hill-safe height")
	# Place Vendôme previously had curved/duplicate spaces overlapping up to 3 m.
	tr.focus = Vector3(-1140.7, 5.5, -1473.1)
	tr.parking.fill()
	var parked_overlaps := 0
	var shown := tr.parking._shown
	for a in shown.size():
		var ia := shown[a]
		var pa := tr.parking._place[ia]
		var pra := VehicleFactory.preset_of(tr.parking._kind[ia])
		var pos_a := pa.origin + pa.basis.z * float(pra.get("body_z", 0.0))
		for b in range(a + 1, shown.size()):
			var ib := shown[b]
			var pb := tr.parking._place[ib]
			if pos_a.distance_squared_to(pb.origin) > 49.0:
				continue
			var prb := VehicleFactory.preset_of(tr.parking._kind[ib])
			var pos_b := pb.origin + pb.basis.z * float(prb.get("body_z", 0.0))
			if TrafficManager._boxes_overlap(pos_a, -pa.basis.z, float(pra["length"]) * 0.5, float(pra["width"]) * 0.5,
					pos_b, -pb.basis.z, float(prb["length"]) * 0.5, float(prb["width"]) * 0.5):
				parked_overlaps += 1
	check(shown.size() > 100 and parked_overlaps == 0,
		"Place Vendôme parked cars have zero overlapping footprints (%d shown, %d overlaps)" % [shown.size(), parked_overlaps])
	var pv := VehicleFactory.create("landau", VehicleFactory.default_color("landau"))
	var mover := VehicleFactory.create("fiesta", VehicleFactory.default_color("fiesta"))
	world.add_child(pv)
	world.add_child(mover)
	pv.place(Vector3(0.0, pv.ride_height, 0.0), Vector3.FORWARD)
	mover.place(Vector3(3.0, mover.ride_height, 5.0), Vector3.FORWARD)
	mover.linear_velocity = Vector3.FORWARD * 15.0
	var pass_wake := ParisParking._approaching_hit(mover, pv)
	mover.place(Vector3(0.0, mover.ride_height, 5.5), Vector3.FORWARD)
	mover.linear_velocity = Vector3.FORWARD * 15.0
	var hit_wake := ParisParking._approaching_hit(mover, pv)
	mover.place(Vector3(0.0, mover.ride_height, 5.5), Vector3.BACK)
	mover.linear_velocity = Vector3.BACK * 15.0
	var away_wake := ParisParking._approaching_hit(mover, pv)
	check(not pass_wake and hit_wake and not away_wake,
		"parked car wake-up ignores parallel pass-by/retreating traffic and wakes on collision course")
	pv.queue_free()
	mover.queue_free()
	# Stationary handbrake holds heavy cars on steep Montmartre slopes (18 deg) without rolling into neighbors.
	var ramp := StaticBody3D.new()
	ramp.collision_layer = Layers.WORLD
	var rcs := CollisionShape3D.new()
	var rbox := BoxShape3D.new()
	rbox.size = Vector3(40.0, 2.0, 40.0)
	rcs.shape = rbox
	rcs.position = Vector3(0.0, -1.0, 0.0)
	ramp.add_child(rcs)
	ramp.rotation.x = deg_to_rad(18.0)
	world.add_child(ramp)
	var hill_car := VehicleFactory.create("landau", VehicleFactory.default_color("landau"))
	world.add_child(hill_car)
	var hf := Vector3(0.0, -sin(deg_to_rad(18.0)), -cos(deg_to_rad(18.0))).normalized()
	var hr := hf.cross(Vector3.UP).normalized()
	var hup := hr.cross(hf)
	hill_car.place(hup * hill_car.ride_height, -hf)
	hill_car.global_transform = Transform3D(hr, hup, -hf, hup * hill_car.ride_height)
	hill_car.reset_inputs(true)
	await frames(120)
	check(hill_car.sleeping and hill_car.linear_velocity.length() < 0.05,
		"parked handbrake holds a heavy car asleep on an 18 deg hill (v=%.2f, sleep=%s)" % [hill_car.linear_velocity.length(), hill_car.sleeping])
	hill_car.queue_free()
	ramp.queue_free()

	var ch := ParisChunks.build(City.chunk_of(ParisMap.START))
	check(ch.occluder == null and not ch.occluder_indices.is_empty(), "Paris workers prepare wall geometry without registering occluders")
	ch.show(world.get_world_3d().scenario)
	check(ch.occluder != null and ch.occluder.get_rid().is_valid(), "showing a Paris chunk registers its building-wall occluder")
	ch.dispose()

	var around := ParisAround.new()
	world.add_child(around)
	around.start()
	around.finish(light)
	var dup_sheet_specks := 0
	for i in around._n_sheets:
		dup_sheet_specks += around._parts[i].specks.size()
	check(dup_sheet_specks == 0 and around._woods.size() > 0, "ParisAround registers far-sheet trees once (no duplicate CityChunk specks)")
	check(around._landmarks.size() < map.landmarks, "far-only landmark LODs skip shadow tracking (%d of %d tracked)" % [around._landmarks.size(), map.landmarks])
	City.paris = null


## Parked headlights off, vehicle make+model names, Paris arrondissements, HUD banners, and car distribution.
func _test_distribution() -> void:
	# 1. Vehicle display names: every preset has a make + model.
	var missing_names: Array[String] = []
	for kind: String in VehicleFactory.KINDS:
		var dn := VehicleFactory.display_name(kind)
		if dn.is_empty() or not dn.contains(" "):
			missing_names.append(kind)
	check(missing_names.is_empty(), "every vehicle kind has a make + model display name (%s)" % [missing_names])

	# 2. Parked headlights off (day & night), running/braking lights active only when driven.
	var v := VehicleFactory.create("fiesta", Color(0.8, 0.2, 0.1))
	world.add_child(v)
	var look_parked: Vector4 = v.body_mesh.get_instance_shader_parameter("look")
	check(is_equal_approx(look_parked.w, 0.0), "parked vehicle starts with lights off (a=%.2f)" % look_parked.w)
	v.occupied = true
	v.refresh_lights()
	var look_run: Vector4 = v.body_mesh.get_instance_shader_parameter("look")
	check(is_equal_approx(look_run.w, 0.5), "occupied vehicle turns running lights on (a=%.2f)" % look_run.w)
	v.braking = true
	v.refresh_lights()
	var look_brake: Vector4 = v.body_mesh.get_instance_shader_parameter("look")
	check(is_equal_approx(look_brake.w, 1.0), "braking vehicle turns brake lights on (a=%.2f)" % look_brake.w)
	v.occupied = false
	v.reset_inputs(true)
	v.refresh_lights()
	var look_after: Vector4 = v.body_mesh.get_instance_shader_parameter("look")
	check(is_equal_approx(look_after.w, 0.0), "exited parked vehicle turns lights off again (a=%.2f)" % look_after.w)
	var car_shader := FileAccess.get_file_as_string("res://shaders/car.gdshader")
	check(car_shader.contains("lights_on") and car_shader.contains("lights_on * night"),
		"car.gdshader gates headlamp/taillamp emission on lights_on")

	# 3. HUD banners for vehicle name and arrondissement.
	var hud := Hud.new()
	world.add_child(hud)
	await frames(2)
	hud.show_vehicle(VehicleFactory.display_name("fiesta"))
	hud._process(0.3)
	check(hud.vehicle_label.visible and hud.vehicle_label.text == "Ford Fiesta 1.1 L" and hud.vehicle_label.modulate.a > 0.9,
		"vehicle HUD banner shows make + model on entry")
	hud._process(4.0)
	check(not hud.vehicle_label.visible, "vehicle HUD banner fades out automatically")
	hud.show_district(ParisDistricts.title(8), ParisDistricts.subtitle(8))
	hud._process(0.4)
	check(hud.district_box.visible and hud.district_label.text == "8e arrondissement" and hud.district_sub_label.text == "Élysée",
		"district HUD banner shows arrondissement and official name")
	hud._process(4.5)
	check(not hud.district_box.visible, "district HUD banner fades out automatically")

	# 4. Paris arrondissements: all 20 present, accurate landmark lookup.
	check(ParisDistricts.INFO.size() == 20 and ParisDistricts.POLYS.size() == 20, "all 20 Paris arrondissements are defined")
	check(ParisDistricts.at(ParisMap.START) == 4 and ParisDistricts.subtitle(4) == "Hôtel-de-Ville",
		"Notre-Dame lies in 4e arrondissement (Hôtel-de-Ville)")
	check(ParisDistricts.at(Vector3(-850.0, 0.0, -550.0)) == 1 and ParisDistricts.title(1) == "1er arrondissement",
		"Louvre lies in 1er arrondissement")
	check(ParisDistricts.at(Vector3(0.0, 0.0, 405.0)) == 5, "Boulevard Saint-Germain (east) lies in 5e arrondissement")
	check(ParisDistricts.at(Vector3(-3650.0, 0.0, -150.0)) == 7, "Eiffel Tower lies in 7e arrondissement")
	check(ParisDistricts.at(Vector3(-2800.0, 0.0, -1480.0)) == 8 and ParisDistricts.profile(8) == "affluent",
		"Champs-Élysées lies in affluent 8e arrondissement")
	check(ParisDistricts.at(Vector3(1100.0, 0.0, -1800.0)) == 10 and ParisDistricts.profile(10) == "popular",
		"Canal Saint-Martin lies in popular 10e arrondissement")
	check(ParisDistricts.at(Vector3(1550.0, 0.0, -1200.0)) == 11 and ParisDistricts.profile(11) == "popular",
		"Eastern Paris (Popincourt) lies in popular 11e arrondissement")
	check(ParisDistricts.at(Vector3(50000.0, 0.0, 50000.0)) == 0, "far outside Paris returns arrondissement 0")

	# 5. Car distribution: catalog completeness, rarity, context, and neighborhood skew.
	var uncataloged: Array[String] = []
	for kind: String in VehicleFactory.KINDS:
		if not CarDistribution.CATALOG.has(kind) or CarDistribution.base_weight(kind) <= 0.0:
			uncataloged.append(kind)
	check(uncataloged.is_empty(), "every vehicle kind is cataloged in CarDistribution (%s)" % [uncataloged])
	var park_shares := CarDistribution.shares_for("affluent", "parking")
	check(is_equal_approx(float(park_shares["taxi"]), 0.0), "taxis never spawn in static parking spaces")

	var hist := CarDistribution.shares_for("historic", "traffic")
	check(float(hist["renault5"]) > float(hist["landau"]) * 5.0 and float(hist["rolltop"]) > float(hist["coupe"]) * 2.5,
		"common everyday cars spawn much more often than rare luxury/sports models")

	# Sample real Paris positions (Champs-Élysées 8e vs Canal Saint-Martin 10e).
	City.paris = ParisMap.open()
	var rg := RandomNumberGenerator.new()
	rg.seed = 1984
	var affluent_pos := Vector3(-2800.0, 0.0, -1480.0)
	var popular_pos := Vector3(1100.0, 0.0, -1800.0)
	var aff_upscale := 0
	var pop_upscale := 0
	var aff_util := 0
	var pop_util := 0
	const SAMPLES := 3000
	for i in SAMPLES:
		var ka := CarDistribution.pick(rg, affluent_pos, "traffic")
		var kp := CarDistribution.pick(rg, popular_pos, "traffic")
		var ta := CarDistribution.tier_of(ka)
		var tp := CarDistribution.tier_of(kp)
		if ta in ["executive", "sports", "luxury", "exotic"]:
			aff_upscale += 1
		if tp in ["executive", "sports", "luxury", "exotic"]:
			pop_upscale += 1
		if ta == "utility":
			aff_util += 1
		if tp == "utility":
			pop_util += 1
	check(aff_upscale > pop_upscale * 4, "luxury/executive/sports cars spawn far more often in affluent 8e (%d vs %d / %d)" % [aff_upscale, pop_upscale, SAMPLES])
	check(pop_util > aff_util * 2, "utility vans spawn far more often in popular 10e (%d vs %d / %d)" % [pop_util, aff_util, SAMPLES])
	City.paris = null

	# Invented city zone mapping also respects affluent vs industrial skew.
	City.configure()
	var dt_pos := Vector3.ZERO
	var ind_pos := Vector3.ZERO
	for bz in range(-City.half_blocks, City.half_blocks):
		for bx in range(-City.half_blocks, City.half_blocks):
			var z := City.block_zone(Vector2i(bx, bz))
			if dt_pos == Vector3.ZERO and z == City.Zone.DOWNTOWN:
				dt_pos = City.block_center(Vector2i(bx, bz))
			elif ind_pos == Vector3.ZERO and z == City.Zone.INDUSTRIAL:
				ind_pos = City.block_center(Vector2i(bx, bz))
	check(CarDistribution.profile_at(dt_pos) == "affluent" and CarDistribution.profile_at(ind_pos) == "popular",
		"invented city maps Downtown to affluent and Industrial to popular")


## GPS routing in the invented city and in 1984 Paris, plus CityMap & HUD integration.
func _test_gps() -> void:
	# 1. Formatting and invented-city street naming helpers.
	check(GpsRouter.format_distance(12.0) == "12 m" and GpsRouter.format_distance(47.0) == "45 m"
			and GpsRouter.format_distance(324.0) == "320 m" and GpsRouter.format_distance(4240.0) == "4.2 km",
		"distance formatting rounds cleanly for meters and kilometers")
	check(SignNames.avenue_name(-20) == "1st Ave" and SignNames.avenue_name(-19) == "2nd Ave"
			and SignNames.avenue_name(-18) == "3rd Ave" and SignNames.avenue_name(-10) == "11th Ave"
			and SignNames.avenue_name(0) == "21st Ave",
		"invented-city avenues use proper ordinal suffixes")
	var park_center := City.block_center(City.CENTRAL_PARK.position)
	check(SignNames.place_at(Vector2(park_center.x, park_center.z)) == "Central Park",
		"Central Park is named on the invented city map")

	# 2. Invented city routing: turns, cardinal signs, scaling, reroute, arrival.
	City.configure()
	var gps := GpsRouter.new()
	check(gps._seg_count == 0, "GpsRouter starts lazily with zero Paris graph data")
	# Same-street straight line (heading east along z = 0)
	check(gps.set_destination(Vector3(20.0, 0.0, 0.0), Vector2.RIGHT, Vector2(380.0, 0.0), "", true),
		"invented city routes straight along a single street")
	check(gps.maneuvers.size() == 1 and gps.maneuvers[0]["kind"] == GpsRouter.Turn.ARRIVE and absf(gps.total_distance - 360.0) < 5.0,
		"straight route has no spurious turns (%.0f m)" % gps.total_distance)

	# Heading East -> turn RIGHT (South) vs turn LEFT (North).
	gps.set_destination(Vector3(10.0, 0.0, 0.0), Vector2.RIGHT, Vector2(300.0, 260.0), "", true)
	check(gps.maneuvers.size() == 2 and gps.maneuvers[0]["kind"] == GpsRouter.Turn.RIGHT
			and gps.maneuvers[0]["street"] == SignNames.avenue_name(3),
		"heading east to south-east gives a right turn onto %s" % gps.maneuvers[0]["street"])
	gps.set_destination(Vector3(10.0, 0.0, 0.0), Vector2.RIGHT, Vector2(300.0, -260.0), "", true)
	check(gps.maneuvers.size() == 2 and gps.maneuvers[0]["kind"] == GpsRouter.Turn.LEFT,
		"heading east to north-east gives a left turn")

	# Heading North -> turn RIGHT (East) vs turn LEFT (West).
	gps.set_destination(Vector3(0.0, 0.0, -10.0), Vector2.UP, Vector2(260.0, -300.0), "", true)
	check(gps.maneuvers.size() == 2 and gps.maneuvers[0]["kind"] == GpsRouter.Turn.RIGHT
			and gps.maneuvers[0]["street"] == SignNames.street_name(-3),
		"heading north to north-east gives a right turn onto %s" % gps.maneuvers[0]["street"])
	gps.set_destination(Vector3(0.0, 0.0, -10.0), Vector2.UP, Vector2(-260.0, -300.0), "", true)
	check(gps.maneuvers.size() == 2 and gps.maneuvers[0]["kind"] == GpsRouter.Turn.LEFT,
		"heading north to north-west gives a left turn")
	# Driving West just before an intersection prefers turning at the upcoming corner over a mid-block U-turn.
	gps.set_destination(Vector3(220.0, 0.0, -300.0), Vector2.LEFT, Vector2(900.0, 600.0), "", true)
	var first_step := (gps.points[1] - gps.points[0]).normalized()
	check(first_step.dot(Vector2.LEFT) > 0.9 and gps.maneuvers[0]["kind"] == GpsRouter.Turn.LEFT,
		"driving heading prefers turning at the next intersection over a mid-block U-turn")

	# Large 16 x 16 km map routes in O(1) time.
	City.configure(80)
	var big_ok := gps.set_destination(Vector3(-6500.0, 0.0, -5200.0), Vector2.RIGHT, Vector2(7200.0, 6100.0), "", true)
	check(big_ok and gps.total_distance > 24000.0 and gps.last_compute_ms < 5.0,
		"16 x 16 km invented city routes in %.2f ms (%.1f km)" % [gps.last_compute_ms, gps.total_distance * 0.001])
	City.configure()

	# Progress, off-route rerouting, and arrival on the invented grid.
	gps.set_destination(Vector3(10.0, 0.0, 0.0), Vector2.RIGHT, Vector2(300.0, 260.0), "Test Dest", true)
	var rem0 := gps.remaining_distance
	gps.update(Vector3(150.0, 0.0, 2.0), Vector2.RIGHT, true, 0.5)
	check(gps.remaining_distance < rem0 - 100.0, "progress along the route reduces remaining distance")
	# Move 90 m off-route so automatic reroute triggers.
	gps.update(Vector3(150.0, 0.0, -100.0), Vector2.RIGHT, true, 2.0)
	check(gps.active and gps.off_route_distance < 10.0 and gps.progress_point.distance_to(Vector2(150.0, -100.0)) < 10.0,
		"drifting off-route automatically recalculates from the player's new position")
	var arrived := gps.update(Vector3(300.0, 0.0, 255.0), Vector2.DOWN, true, 0.1)
	check(arrived == "Test Dest" and not gps.active, "reaching the destination clears GPS and reports arrival")

	# 3. Paris routing: all 44 landmarks, cross-city routes, zero ground disk I/O, async reroute, clean unload.
	var map := ParisMap.open()
	City.paris = map
	var loaded_before := 0
	for g in map._ground:
		loaded_before += int(not g.is_empty())
	var all_places := CityMap.PLACES.merged(CityMap.LOCAL_PLACES)
	var failed_places: Array[String] = []
	var bad_detours: Array[String] = []
	for pname: String in all_places:
		var pt: Vector2 = all_places[pname]
		var ok := gps.set_destination(ParisMap.START, Vector2.LEFT, pt, pname, true)
		if not ok:
			failed_places.append(pname)
		var direct := Vector2(ParisMap.START.x, ParisMap.START.z).distance_to(pt)
		if direct > 250.0 and gps.total_distance > direct * 2.3:
			bad_detours.append("%s(%.0f/%.0f)" % [pname, gps.total_distance, direct])
	check(failed_places.is_empty(), "every Paris landmark (%d) is routable from Notre-Dame (failed: %s)" % [all_places.size(), failed_places])
	check(bad_detours.is_empty(), "Paris landmark routes stay direct without wild detours (%s)" % [bad_detours])
	var loaded_after := 0
	for g in map._ground:
		loaded_after += int(not g.is_empty())
	check(loaded_after == loaded_before, "routing across all of Paris loads zero extra ground sheets (%d -> %d)" % [loaded_before, loaded_after])

	# Cross-city diagonals and previously tricky one-way-exit landmarks.
	var pairs := [
		["Arc de Triomphe", "Père-Lachaise"],
		["Père-Lachaise", "Arc de Triomphe"],
		["Sacré-Cœur", "Tour Montparnasse"],
		["Madeleine", "Saint-Eustache"],
		["Saint-Lazare", "Gare de Lyon"],
	]
	var cross_ok := true
	for pair in pairs:
		var a: Vector2 = all_places[pair[0]]
		var b: Vector2 = all_places[pair[1]]
		var ok := gps.set_destination(Vector3(a.x, 10.0, a.y), Vector2.RIGHT, b, pair[1], true)
		var direct := a.distance_to(b)
		cross_ok = cross_ok and ok and gps.total_distance >= direct * 0.9 and gps.total_distance <= direct * 2.0 and gps.maneuvers.size() >= 2
	check(cross_ok, "cross-city Paris routes follow legal lanes with reasonable distances and maneuvers")

	# Async off-route reroute in Paris uses WorkerThreadPool cleanly, and standing off-road in a park doesn't spam reroutes.
	gps.set_destination(Vector3(-641.0, 20.0, 832.0), Vector2.UP, all_places["Tour Eiffel"], "Tour Eiffel", false)
	gps.update(Vector3(-641.0, 20.0, 832.0), Vector2.UP, false, 3.0)
	check(gps._reroute_task < 0, "standing inside a park does not spam redundant reroutes")
	gps.set_destination(ParisMap.START, Vector2.LEFT, all_places["Tour Eiffel"], "Tour Eiffel", true)
	var off_pt := Vector3(480.0, 8.0, -340.0)     # Rue de Rivoli north of Hôtel de Ville, well off the Left Bank route
	gps.update(off_pt, Vector2.LEFT, true, 2.0)
	check(gps._reroute_task >= 0, "Paris off-route reroute runs asynchronously on WorkerThreadPool")
	var deadline := Time.get_ticks_msec() + 3000
	while gps._reroute_task >= 0 and Time.get_ticks_msec() < deadline:
		OS.delay_msec(5)
		await process_frame
		gps.update(off_pt, Vector2.LEFT, true, 0.016)
	check(gps._reroute_task < 0 and gps.active and gps.progress_point.distance_to(Vector2(off_pt.x, off_pt.z)) < 40.0,
		"async Paris reroute completes cleanly from the new position (%.1f m away)" % gps.progress_point.distance_to(Vector2(off_pt.x, off_pt.z)))
	gps.close()
	var map_ref: WeakRef = weakref(map)
	map.close()
	map = null
	City.paris = null
	check(map_ref.get_ref() == null, "GpsRouter holds no strong reference that leaks ParisMap")

	# 4. End-to-end CityMap & HUD integration in the invented city.
	var game: Node = load("res://scenes/main.tscn").instantiate()
	game.args = {"city": "invented"}
	root.add_child(game)
	await frames(20)
	var menu: PauseMenu = game.pause_menu
	var cmap: CityMap = menu.city_map
	check(not game.gps.active and not game.hud.gps_card.visible, "GPS starts inactive with card hidden")
	await _tap(KEY_M)
	var click_world := Vector2(600.0, 500.0)
	var click_px := cmap._project(click_world)
	await _mouse_click(cmap, click_px, MOUSE_BUTTON_LEFT)
	check(game.gps.active and game.gps.is_road_route and game.gps.destination.distance_to(click_world) < 15.0,
		"left-clicking the invented city map sets a road GPS route")
	# Zooming in and dragging must pan without moving the waypoint.
	var saved_dest: Vector2 = game.gps.destination
	await _tap(KEY_PLUS)
	await _tap(KEY_PLUS)
	var before_pan := cmap.center
	await _mouse_drag(cmap, cmap.size * 0.5, cmap.size * 0.5 + Vector2(60.0, 0.0))
	check(cmap.center != before_pan and game.gps.destination == saved_dest,
		"dragging the zoomed city map pans without replacing the GPS waypoint")
	await _tap(KEY_M)
	await frames(3)
	check(game.hud.gps_card.visible and game.hud.minimap.gps == game.gps,
		"closing the map shows the route on the minimap and the turn-by-turn HUD card")
	# Right-click clears the waypoint.
	await _tap(KEY_M)
	await _mouse_click(cmap, cmap.size * 0.5, MOUSE_BUTTON_RIGHT)
	check(not game.gps.active, "right-clicking the city map clears the GPS route")
	# Keyboard Enter sets a waypoint at map center, Backspace clears it.
	await _tap(KEY_ENTER)
	check(game.gps.active, "Enter places a GPS waypoint at the city map center")
	await _tap(KEY_BACKSPACE)
	check(not game.gps.active, "Backspace clears the GPS waypoint")
	await _tap(KEY_M)
	# Arrival notification banner on HUD.
	var p: Player = game.player
	var near_dest := Vector2(p.global_position.x + 120.0, p.global_position.z)
	game.gps.set_destination(p.global_position, Vector2.RIGHT, near_dest, "Oak Corner", false)
	await frames(3)
	p.teleport(Vector3(near_dest.x, City.ground_height(near_dest.x, near_dest.y), near_dest.y))
	await frames(4)
	check(not game.gps.active and game.hud.gps_card.visible and game.hud.gps_card._arrived_mode,
		"arriving at the destination shows the arrival toast on the HUD")
	game.hud.gps_card.step(4.0)
	check(not game.hud.gps_card.visible, "and the arrival toast fades out automatically")
	game.queue_free()
	await frames(2)

	# 5. End-to-end Paris CLI --gps and landmark snapping/toggling on CityMap.
	var pgame: Node = load("res://scenes/main.tscn").instantiate()
	pgame.args = {"gps": "Tour Eiffel", "cars": "0", "peds": "0"}
	root.add_child(pgame)
	await frames(15)
	check(pgame.gps.active and pgame.gps.destination_name == "Tour Eiffel" and pgame.hud.gps_card.visible,
		"--gps='Tour Eiffel' starts Paris with an active route and turn-by-turn HUD")
	await _tap(KEY_M)
	var pcmap: CityMap = pgame.pause_menu.city_map
	var louvre_px := pcmap._project(CityMap.PLACES["Louvre"])
	await _mouse_click(pcmap, louvre_px + Vector2(4.0, -3.0), MOUSE_BUTTON_LEFT)
	check(pgame.gps.active and pgame.gps.destination_name == "Louvre"
			and pgame.gps.destination == CityMap.PLACES["Louvre"],
		"clicking near a Paris landmark snaps the GPS waypoint to it")
	# Clicking on the active pin toggles it off.
	await _mouse_click(pcmap, louvre_px, MOUSE_BUTTON_LEFT)
	check(not pgame.gps.active, "clicking directly on the active GPS pin clears the route")
	await _tap(KEY_M)
	pgame.queue_free()
	await frames(2)


func _mouse_click(ctrl: Control, local_pos: Vector2, button: MouseButton) -> void:
	for down in [true, false]:
		var ev := InputEventMouseButton.new()
		ev.button_index = button
		ev.pressed = down
		ev.position = local_pos
		ev.global_position = ctrl.global_position + local_pos
		ctrl._gui_input(ev)
		await process_frame


func _mouse_drag(ctrl: Control, from_pos: Vector2, to_pos: Vector2) -> void:
	var down := InputEventMouseButton.new()
	down.button_index = MOUSE_BUTTON_LEFT
	down.pressed = true
	down.position = from_pos
	down.global_position = ctrl.global_position + from_pos
	ctrl._gui_input(down)
	await process_frame
	var prev := from_pos
	for step in range(1, 5):
		var cur := from_pos.lerp(to_pos, step / 4.0)
		var move := InputEventMouseMotion.new()
		move.button_mask = MOUSE_BUTTON_MASK_LEFT
		move.position = cur
		move.global_position = ctrl.global_position + cur
		move.relative = cur - prev
		ctrl._gui_input(move)
		prev = cur
		await process_frame
	var up := InputEventMouseButton.new()
	up.button_index = MOUSE_BUTTON_LEFT
	up.pressed = false
	up.position = to_pos
	up.global_position = ctrl.global_position + to_pos
	ctrl._gui_input(up)
	await process_frame
