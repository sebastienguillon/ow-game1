extends SceneTree
## Headless checks for the city, vehicles, player, traffic and pedestrians.
## run_tests.cmd runs all groups side by side. For a single one, from the project folder:
##   tools\godot\Godot_v4.8-stable_win64_console.exe --headless --fixed-fps 60 --path . -s res://tests/test_all.gd -- --only=traffic
## Several run one after the other: --only=traffic,crowd.
## Groups: one per vehicle preset, plus city, look, streaming, paint, player, traffic, crowd, game, demo, people, paris, paris_places, paris_map,
## sounds, city_sounds, budgets, distribution, gps, handling, doors, rendezvous, trains, stations, riding.

const OPEN_CARS := {"targa": "targa_open", "porsche911": "porsche911_open"}      ## Cars that come in a second version without their roof.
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
		"game": _test_game, "commands": _test_commands, "demo": _test_demo, "people": _test_people, "paris": _test_paris,
		"paris_places": _test_paris_places, "paris_map": _test_paris_map,
		"sounds": _test_sounds, "city_sounds": _test_city_sounds, "budgets": _test_budgets,
		"distribution": _test_distribution, "gps": _test_gps, "handling": _test_handling, "doors": _test_doors, "rendezvous": _test_rendezvous,
		"trains": _test_trains, "stations": _test_riding.bind(true), "riding": _test_riding.bind(false),
		"passengers": _test_passengers, "metro_drive": _test_metro_drive, "railway": _test_railway, "under": _test_under.bind("6"), "under_2": _test_under.bind("2"), "under_5": _test_under.bind("5"), "under_3": _test_under.bind("3"), "under_3bis": _test_under.bind("3bis"), "under_9": _test_under.bind("9"), "under_12": _test_under.bind("12"),
		"under_7bis": _test_under.bind("7bis"), "under_8": _test_under.bind("8"), "under_7": _test_under.bind("7"), "under_13": _test_under.bind("13"), "under_11": _test_under.bind("11"), "under_4": _test_under.bind("4"), "under_1": _test_under.bind("1"), "under_10": _test_under.bind("10"),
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
	# Most Ferraris are red, both versions of the 308 alike, and all in the same red.
	for kind: String in ["targa", "targa_open"]:
		var reds := 0
		var shades := {}
		var wears := {}
		for i in 4000:
			var paint := VehicleFactory.random_color(kind, rg)
			wears[paint] = true
			if paint.s > 0.6 and (paint.h < 0.03 or paint.h > 0.97):
				reds += 1
				shades[paint] = true
		check(absf(reds / 4000.0 - 0.85) < 0.03 and wears.size() == VehicleFactory.PALETTES[kind].size(),
			"%s: %.0f%% are red, and all %d paints turn up" % [kind, reds / 40.0, wears.size()])
		check(shades.keys() == [VehicleFactory.default_color(kind)], "%s: there is one red only (%d)" % [kind, shades.size()])
	var shared := true
	for kind: String in kinds:
		var shares: Array = VehicleFactory.PAINT_SHARES.get(kind, [100.0])
		var sum := 0.0
		for share: float in shares:
			sum += share
			shared = shared and share > 0.0
		shared = shared and absf(sum - 100.0) < 0.05 and shares.size() == VehicleFactory.PALETTES[kind].size()
	check(shared, "every paint of every car has its share")
	# The street wears the colours of 1984 (STREET in tools/vehicle_colors.py): it had too many blue cars and too few red and white ones.
	var worn := {"white": 0, "red": 0, "blue": 0}
	var cars := 0
	while cars < 10000:
		var kind := CarDistribution.pick_for_profile(rg, "historic", "traffic")
		if VehicleFactory.PALETTES[kind].size() == 1:
			continue
		cars += 1
		var paint := VehicleFactory.random_color(kind, rg)
		if paint.v > 0.9 and paint.s < 0.12:
			worn["white"] += 1
		elif paint.s > 0.5 and (paint.h < 0.04 or paint.h > 0.93):
			worn["red"] += 1
		elif paint.s > 0.2 and paint.h > 0.5 and paint.h < 0.72:
			worn["blue"] += 1
	check(absi(worn["white"] - 1400) < 300 and absi(worn["red"] - 2300) < 300 and absi(worn["blue"] - 1500) < 300,
		"of 100 cars %.0f are white, %.0f red and %.0f blue" % [worn["white"] / 100.0, worn["red"] / 100.0, worn["blue"] / 100.0])
	# The livery of the SOS van lies on its own paint only, where tools/livery_sos.py drew it.
	var drawn := FileAccess.get_file_as_string("res://tools/livery_sos.py")
	var on_car := FileAccess.get_file_as_string("res://shaders/car.gdshaderinc")
	var agree := true
	for pair: Array in [["WIDE", "3.8"], ["HIGH", "1.24"], ["TOP", "1.885"]]:
		agree = agree and on_car.contains("LIVERY_%s = %s;" % pair) and drawn.contains(pair[1])
	check(agree, "the shader and the drawing agree on the place of the livery")
	check(Look.car_material("trafic_sos").get_shader_parameter("livery") is Texture2D and Look.car_material("trafic_sos").get_shader_parameter("has_livery") == true
			and Look.car_material("trafic").get_shader_parameter("has_livery") != true, "only the SOS van wears it")
	# The car shader undoes the curve of the film, so it must know the camera's settings.
	var shader := FileAccess.get_file_as_string("res://shaders/paint.gdshaderinc")
	var toe := (1.0 / 0.18 - 1.0) * pow(0.18, Look.CONTRAST)
	check(shader.contains("pow(%.4f * c / (1.0 - c), vec3(1.0 / %s))" % [toe, Look.CONTRAST]) and shader.contains("* c, 0.0) / %s;" % Look.EXPOSURE),
		"the paint of the cars is worked out for the film's exposure (%s) and contrast (%s)" % [Look.EXPOSURE, Look.CONTRAST])
	var before := rg.state
	var fiesta_paint: String = VehicleFactory.PAINT_NAMES["fiesta"][1]
	check(VehicleFactory.starter_color("fiesta", fiesta_paint.to_upper()) == VehicleFactory.PALETTES["fiesta"][1], "starter paint can be chosen by name")
	for fleet: String in ["renault4_ptt", "renault12_police", "sc10", "pr180", "trafic_sos", "jn90", "berliet770"]:
		check(VehicleFactory.PALETTES[fleet].size() == 1 and VehicleFactory.random_color(fleet, rg) == VehicleFactory.default_color(fleet) and rg.state == before, "%s keeps its fixed livery and does not consume RNG" % fleet)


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
		# After a pause of the whole computer a car goes on where it was: the engine makes up for a few ticks only.
		cm.focus.x += 70.0 * minf((now - last) * 1e-6, Engine.max_physics_steps_per_frame / float(Engine.physics_ticks_per_second))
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
	# This is about gaps, not about speed: on a busy PC the workers need 10 s or more.
	var until := Time.get_ticks_msec() + 30000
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


## The shader tells a headlamp (yellow) from the lamp of a number plate (white) by the end of the car that it is on.
func _check_headlamps(v: Vehicle) -> void:
	var model: String = VehicleFactory.preset_of(v.preset)["model"]
	for part in ["body", "far", "tiny"]:
		if part == "tiny" and not Look.has_car_mesh(model, part):
			continue
		var arrays := Look.car_mesh(model, part).surface_get_arrays(0)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
		var sides := [0, 0]
		var behind := AABB()
		for i in points.size():
			if roundi(uv[i].x) != 3 and roundi(uv[i].x) != 13:
				continue
			if points[i].z < 0.0:
				sides[int(points[i].x > 0.0)] += 1
			else:
				behind = AABB(points[i], Vector3.ZERO) if behind == AABB() else behind.expand(points[i])
		check(sides[0] > 0 and sides[1] > 0, "the %s of %s has a headlamp on both sides" % [part, v.preset])
		# One lamp above the plate, or two right beside it (the Rancho): reversing lamps sit further out.
		var beside := maxf(-behind.position.x, behind.end.x) < 0.32 and behind.size.y < 0.1
		check(behind.size.length() < 0.3 or beside, "and behind it only the lamp of its number plate shines white (%.2f m)" % behind.size.length())
		if model == "mustang_marginal":
			_check_mustang_tail(part, points, uv)


## 9 TL 75 has six separate round lenses. Only the two inner ones on either side light up under braking.
func _check_mustang_tail(part: String, points: PackedVector3Array, uv: PackedVector2Array) -> void:
	var lenses := {}
	var correct := true
	for i in points.size():
		var p := points[i]
		var material := roundi(uv[i].x)
		if p.z < 0.0 or material not in [4, 12]:      # tail red, amber
			continue
		var slot := roundi((absf(p.x) - 0.409) / 0.144)
		var centre := Vector2(0.409 + slot * 0.144, 0.646)
		if slot < 0 or slot > 2 or material != (12 if slot == 2 else 4) or Vector2(absf(p.x), p.y).distance_to(centre) > 0.065:
			correct = false
		var key := slot if p.x < 0.0 else slot + 3
		var bounds: AABB = lenses.get(key, AABB(p, Vector3.ZERO))
		lenses[key] = bounds.expand(p)
	for lens: AABB in lenses.values():
		correct = correct and lens.size.x > 0.09 and lens.size.y > 0.09
	check(correct and lenses.size() == 6, "the Mustang's %s has four red rear lamps and two amber outer lamps" % part)


## Headlamps that rise at night: every version of the car has them, they come up high enough to shine ahead, and they follow the
## dark and the driver.
func _check_popups(v: Vehicle) -> void:
	var model: String = VehicleFactory.preset_of(v.preset)["model"]
	var popup := Look.popup_of(model)
	var hinge: Vector3 = popup[0]
	var angle: float = popup[1]
	var meshes := {"mid": VehicleFactory.mid_mesh(v.preset)}
	for part in ["body", "far", "tiny"]:
		meshes[part] = Look.car_mesh(model, part)
	for part: String in meshes:
		var arrays := (meshes[part] as Mesh).surface_get_arrays(0)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
		var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
		var lit := [0, 0]
		var ahead := 0
		var low := INF
		var top_shut := -INF
		var top_open := -INF
		for i in points.size():
			if uv[i].y < 31.5:
				continue
			var at := points[i] - hinge
			var turned := hinge + at.rotated(Vector3.RIGHT, angle)
			top_shut = maxf(top_shut, points[i].y)
			top_open = maxf(top_open, turned.y)
			if (roundi(uv[i].x) == 3 or roundi(uv[i].x) == 13) and uv[i].y < 39.5:
				lit[int(turned.x > 0.0)] += 1
				ahead += int(normals[i].rotated(Vector3.RIGHT, angle).z < -0.5)
				low = minf(low, turned.y)
		var all: int = lit[0] + lit[1]
		check(lit[0] > 0 and lit[1] > 0 and ahead > all * 0.4, "the headlamps of the %s of %s look ahead once they are up (%d of %d points)" % [part, v.preset, ahead, all])
		check(low > 0.5 and top_open > top_shut + 0.08, "they stand %.2f m above the road, and their lids rise by %.2f m" % [low, top_open - top_shut])
	var lamp: Vector3 = popup[2]
	check(lamp.y > 0.55 and lamp.z < -1.5, "the light of the player's car comes from there (%.2f m up)" % lamp.y)
	# They rise when it is dark and somebody drives, and go down some time after the driver has left.
	var night := Look.night_now()
	var states: Array[float] = []
	Look.set_night(0.0)
	v.occupied = true
	await frames(90)
	states.append(v.rise)
	Look.set_night(1.0)
	await frames(roundi(Vehicle.RISE_TIME * 30.0))
	var half := v.rise
	await frames(roundi(Vehicle.RISE_TIME * 40.0))
	states.append(v.rise)
	var look := (v.body_mesh.get_instance_shader_parameter("look") as Vector4).w
	check(is_equal_approx(look, 0.5 + Vehicle.LIFTED * Vehicle.RISE_STEPS)
			and v.shadow_mesh.get_instance_shader_parameter("look") == v.body_mesh.get_instance_shader_parameter("look"), "the shader hears how far they are up, that of the shadow too (%.1f)" % look)
	v.occupied = false
	await frames(roundi(Vehicle.LINGER * 30.0))
	states.append(v.rise)
	await frames(roundi(Vehicle.LINGER * 30.0 + Vehicle.RISE_TIME * 70.0))
	states.append(v.rise)
	check(states == [0.0, 1.0, 1.0, 0.0] and half > 0.3 and half < 0.7, "headlamps: down by day, up at night, still up for whoever gets in next, down when parked (%s, on their way %.2f)" % [states, half])
	v.occupied = true
	v.settle_lamps()
	check(v.rise == 1.0, "a car that comes from the rails at night has them up at once")
	# The switch raises them by day and lowers them at night.
	var switched: Array[float] = []
	for turn: Array in [[1.0, Vehicle.Lamps.OFF], [0.0, Vehicle.Lamps.ON], [0.0, Vehicle.Lamps.AUTO]]:
		Look.set_night(turn[0])
		v.lamp_switch = turn[1]
		await frames(roundi(Vehicle.RISE_TIME * 70.0))
		switched.append(v.rise)
	check(switched == [0.0, 1.0, 0.0], "switched off they go down at night, switched on they rise by day (%s)" % [switched])
	v.occupied = false
	v.settle_lamps()
	Look.set_night(night)


## The driver looks out over the dashboard. Where the cabin was not hollowed out as far as the foot of the screen, the body itself
## stood behind the lower half of the glass, which looked like a huge dashboard.
func _check_windscreen(v: Vehicle) -> void:
	var p := VehicleFactory.preset_of(v.preset)
	var eye := (p["seat"] as Vector3) + Vector3.UP * 0.62
	var body := Look.car_mesh(p["model"], "body").generate_triangle_mesh()
	var arrays := Look.car_mesh(p["model"], "glass").surface_get_arrays(0)
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var order: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var marks: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var all := 0.0
	var covered := 0.0
	for i in range(0, order.size(), 3):
		var a := points[order[i]]
		var b := points[order[i + 1]]
		var c := points[order[i + 2]]
		var middle := (a + b + c) / 3.0
		var out := (c - a).cross(b - a)
		if marks[order[i]].y > 6.5 or middle.z > eye.z - 0.1 or absf(out.z) < 0.25 * out.length() or absf(out.x) > 0.75 * out.length():
			continue      # not the windscreen, but another window or the cover of a headlamp
		for at: Vector3 in [middle, (a + middle) / 2.0, (b + middle) / 2.0, (c + middle) / 2.0]:
			all += out.length()
			if not body.intersect_segment(at + (eye - at).normalized() * 0.012, eye).is_empty():
				covered += out.length()
	check(all > 0.0 and covered < all * 0.2, "the driver of %s sees through the windscreen (%.0f%% of it covered)" % [v.preset, 100.0 * covered / maxf(all, 0.001)])


## The beacons of a fire engine.
func _check_beacons(v: Vehicle) -> void:
	for part in ["body", "far", "tiny"]:
		var seen := {}
		for uv: Vector2 in (Look.car_mesh(v.preset, part).surface_get_arrays(0)[Mesh.ARRAY_TEX_UV] as PackedVector2Array):
			seen[int(uv.x + 0.5)] = true
		check(seen.has(37), "the %s of %s has beacons" % [part, v.preset])
	var states: Array[float] = []
	for call: bool in [true, false]:
		v.on_call = call
		await frames(2)
		states.append((v.body_mesh.get_instance_shader_parameter("look") as Vector4).w)
	check(states == [Vehicle.ON_CALL, 0.0], "they also turn while nobody sits in it, and can be switched off (%s)" % [states])


## Its sign, the lamps of the fares and the passenger.
func _check_taxi(v: Vehicle) -> void:
	for part in ["body", "far", "tiny"]:
		var seen := {}
		for uv: Vector2 in (Look.car_mesh(v.preset, part).surface_get_arrays(0)[Mesh.ARRAY_TEX_UV] as PackedVector2Array):
			seen[int(uv.x + 0.5)] = true
		check(seen.has(25) and seen.has(26) and seen.has(27), "the %s of %s has the sign and the lamps of fares A and B" % [part, v.preset])
	var base := v.preset.trim_suffix("_taxi")
	check(v.max_speed < float(VehicleFactory.PRESETS[base]["top"]) and v.mass > float(VehicleFactory.PRESETS[base]["mass"]), "with its Diesel it is slower and heavier than the ordinary car")
	var states: Array[float] = []
	v.occupied = true
	for hired: bool in [false, true]:
		v.hired = hired
		await frames(2)
		states.append((v.body_mesh.get_instance_shader_parameter("look") as Vector4).w)
		check(v.passenger.visible == hired, "there is %s passenger on the back seat" % ("a" if hired else "no"))
	v.occupied = false
	v.hired = false
	await frames(2)
	states.append((v.body_mesh.get_instance_shader_parameter("look") as Vector4).w)
	check(states == [0.5, Vehicle.HIRED + 0.5, 0.0], "the shader hears if it is free, taken or parked (%s)" % [states])
	var fares: Array[float] = []
	for hour: float in [6.4, 6.6, 21.9, 22.1]:
		Look.set_fare(hour)
		fares.append(Look.car_material(v.preset).get_shader_parameter("night_fare"))
	check(fares == [1.0, 0.0, 0.0, 1.0], "fare B holds from 22:00 to 6:30")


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
		_check_headlamps(v)
		_check_windscreen(v)
		check(v.pops_up == (kind in ["testarossa", "targa", "targa_open", "countach"]), "headlamps that rise: %s" % v.pops_up)
		if v.pops_up:
			await _check_popups(v)
		if kind.ends_with("_taxi"):
			await _check_taxi(v)
		if VehicleFactory.preset_of(kind).has("siren"):
			await _check_beacons(v)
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
		await _check_refuges(v, kind)

		# Straight line
		v.throttle = 1.0
		var bus := kind in ["sc10", "pr180"]
		var lorry := kind in ["jn90", "berliet770"]      # eight and twelve tonnes that never reach 100 km/h
		var reaches := 50.0 if bus else 80.0 if lorry else 100.0
		var t := 0.0
		var t100 := -1.0
		for i in 60 * (40 if bus else 20):
			await physics_frame
			t += 1.0 / 60.0
			if t100 < 0.0 and v.forward_speed * 3.6 >= reaches:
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
		print("    %s: 0-%.0f km/h in %.1f s, %.0f km/h after %.0f s, brakes from %.0f km/h in %.0f m" % [kind, reaches, t100, top, t, v0 * 3.6, braking])
		check(t100 > 0.0 and t100 < (20.0 if bus else 15.0 if kind == "berliet770" else 13.0), "%s accelerates" % kind)
		check(not bus or (top > 58.0 and top < 75.0), "and a bus does not race (%.0f km/h)" % top)
		check(not v.is_flipped(), "%s stays upright at top speed" % kind)

		# Steady full-lock corner at 16 m/s; a bus takes everything slower, and so does a lorry.
		var corner := 8.0 if bus else 13.0 if lorry else 16.0
		v.place(Vector3(0.0, 0.7, 0.0), Vector3.FORWARD)
		await frames(20)
		await _reach(v, corner)
		var yaw0 := heading_of(v)
		var turned := 0.0
		var prev := yaw0
		for i in 180:
			v.steer_input = 1.0
			v.throttle = clampf((corner - v.forward_speed) * 0.5, 0.0, 1.0)
			await physics_frame
			var h := heading_of(v)
			turned += absf(wrapf(h - prev, -PI, PI))
			prev = h
		var radius := corner * 3.0 / maxf(turned, 0.01)
		print("    %s: full lock at %.0f m/s turns %.0f deg in 3 s (radius ~%.0f m), speed now %.1f" % [kind, corner, rad_to_deg(turned), radius, v.forward_speed])
		check(not v.is_flipped() and turned > deg_to_rad(90.0), "%s corners without rolling over" % kind)
		v.steer_input = 0.0

		# Slalom at 33 m/s
		var fast := 17.0 if bus else 21.0 if lorry else 33.0
		v.place(Vector3(0.0, 0.7, 0.0), Vector3.FORWARD)
		await frames(20)
		await _reach(v, fast)
		var worst_tilt := 0.0
		for i in 150:
			v.steer_input = 1.0 if (i / 30) % 2 == 0 else -1.0
			v.throttle = 0.6
			await physics_frame
			worst_tilt = maxf(worst_tilt, rad_to_deg(acos(clampf(v.global_transform.basis.y.dot(Vector3.UP), -1.0, 1.0))))
		print("    %s: slalom at %.0f km/h, worst body tilt %.0f deg" % [kind, fast * 3.6, worst_tilt])
		check(not v.is_flipped() and worst_tilt < 45.0, "%s survives a high-speed slalom" % kind)
		v.steer_input = 0.0
		if v.rear != null:
			await _check_joint(v)

		# Handbrake turn at 20 m/s
		if bus:
			v.queue_free()
			await frames(2)
			return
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
		check(not v.is_flipped() and spun > deg_to_rad(35.0 if lorry else 45.0), "%s drifts with the handbrake" % kind)
		v.queue_free()
		await frames(2)


## The rear part of an articulated bus: it stands on the road behind the front part, bends in a corner and cuts it, and doesn't fold up.
func _check_joint(v: Vehicle) -> void:
	v.place(Vector3(0.0, 0.7, 0.0), Vector3.FORWARD)
	v.reset_inputs()
	await frames(60)
	var r := v.rear
	check(absf(r.turned(v.on_road()).x) < 0.01 and absf(r.axle.y) < 0.03 and absf(r.axle.z - r.joint - r.reach) < 0.1,
		"%s: straight, the rear part stands in line on its own axle (%s)" % [v.preset, r.axle])
	check(absf(v.furthest() - (r.joint + r.reach - r.middle + r.half_length)) < 0.01, "and counts for the length of the bus (%.1f m behind the middle)" % v.furthest())
	await _reach(v, 5.0)
	var most := 0.0
	var gap := 0.0
	for i in 360:
		v.steer_input = 1.0
		v.throttle = clampf(5.0 - v.forward_speed, 0.0, 1.0)
		await physics_frame
		most = maxf(most, absf(r.turned(v.on_road()).x))
		gap = maxf(gap, (v.on_road() * Vector3(0.0, 0.0, r.joint)).distance_to(v.rear_view.global_transform * Vector3(0.0, 0.0, -r.reach)))
	check(most > deg_to_rad(25.0) and most <= RearSection.MOST + 0.01 and gap < 0.02, "it bends in a corner (%.0f deg) and stays on its joint (%.0f mm off)" % [rad_to_deg(most), gap * 1000.0])
	# Seen from the middle of the bend, the third axle runs inside of the second.
	var out := v.on_road()
	var vel := v.linear_velocity + v.angular_velocity.cross(out.origin - v.global_transform * v.center_of_mass)      # the body reports that of its centre of mass
	var middle := out.origin - vel.cross(v.angular_velocity) / v.angular_velocity.length_squared()
	var near := middle.distance_to(r.axle)
	check(near < middle.distance_to(out.origin) - 1.0, "its axle cuts the corner (%.1f m from the middle of the bend, the front part %.1f)" % [near, middle.distance_to(out.origin)])
	var box := v.rear_view.shape.global_position
	check(Vector2(box.x - r.pos.x, box.z - r.pos.z).length() < 0.2, "and what one bumps into goes with it")
	check(v.overlaps(r.pos, r.fwd, 0.5, 0.5) and not v.overlaps(out * Vector3(0.0, 0.0, r.joint + r.reach + 2.0), out.basis.z, 0.3, 0.3),
		"the road is taken where the rear part is, not where it would be if the bus were straight")
	v.steer_input = -0.6
	v.throttle = 0.0
	v.brake_input = 1.0
	await frames(240)
	check(v.forward_speed < -0.5 and absf(r.turned(v.on_road()).x) <= RearSection.MOST + 0.01 and not v.is_flipped(),
		"backing up, it doesn't fold any further (%.0f deg)" % rad_to_deg(r.turned(v.on_road()).x))
	v.reset_inputs()
	# Flying, both parts leave the street.
	v.fly(true)
	v.flight.lever = Flight.NOTCHES.find(100.0)
	v.flight.elevator = 1.0
	await frames(30)
	v.flight.elevator = 0.0
	await frames(270)
	var hangs := v.on_road() * Vector3(0.0, 0.0, r.joint + r.reach)
	check(v.global_position.y > 30.0 and absf(r.axle.y - hangs.y) < 3.0, "it flies in one piece (%.0f m up, the rear axle %.1f m from its place)" % [v.global_position.y, absf(r.axle.y - hangs.y)])
	v.reset_inputs()


## Each kind of vehicle drives in its own way: a soft old car, a hatchback, a limousine, a van, a saloon and two sports cars.
## tests/handling.gd prints the figures of all of them.
## Every car, dropped from a flight high up: it lands on its springs and rolls on. Its floor hit the street until 2026-12-27, which stopped some cars dead.
func _check_drops() -> void:
	var cars: Array[Vehicle] = []
	for kind: String in VehicleFactory.PRESETS:
		var v := VehicleFactory.create(kind, Color.WHITE)
		world.add_child(v)
		cars.append(v)
	for height: float in [30.0, 61.1, 90.0]:
		for i in cars.size():
			cars[i].fly(true)
			cars[i].place(Vector3(i * 12.0, height, 500.0), Vector3.FORWARD)
			cars[i].fly(false)
			cars[i].linear_velocity = Vector3.FORWARD * 100.0 / 3.6
		var landed := PackedInt32Array()
		landed.resize(cars.size())
		landed.fill(-1)
		var speed := PackedFloat32Array()
		speed.resize(cars.size())
		var kept := 1.0
		var bounced := 0.0
		var worst := ""
		for n in 420:
			await physics_frame
			for i in cars.size():
				var v := cars[i]
				if landed[i] < 0:
					if v.grounded_wheels > 0 or v.global_position.y < v.ride_height:
						landed[i] = n
					else:
						speed[i] = v.forward_speed
				elif n <= landed[i] + 60:
					bounced = maxf(bounced, v.global_position.y - v.ride_height)
					if n == landed[i] + 60 and v.forward_speed / speed[i] < kept:
						kept = v.forward_speed / speed[i]
						worst = v.preset
		check(not landed.has(-1) and kept > 0.7 and bounced < 0.6,
			"dropped from %.0f m, every car rolls on with %.0f%% of its speed or more (%s), and none bounces over %.1f m" % [height, kept * 100.0, worst, bounced])
	for v in cars:
		v.queue_free()
	await frames(2)


## The camera's three distances fit every vehicle, from the Fiat 500 to the bus.
func _check_views() -> void:
	var cut: Array[String] = []
	var alike: Array[String] = []
	for kind: String in VehicleFactory.PRESETS:
		var v := VehicleFactory.create(kind, Color.WHITE)
		var near := CameraRig.distance_to(v, 0)
		# How far below the middle of the picture the rear bumper shows (0.35 m above the road), with 70 degrees from top to bottom.
		var bumper := Vector2(near * cos(CameraRig.DEFAULT_PITCH) - v.furthest(),
			CameraRig.lift_of(v) + v.ride_height - near * sin(CameraRig.DEFAULT_PITCH) - 0.35)
		var below := rad_to_deg(bumper.angle() + CameraRig.DEFAULT_PITCH)
		if below > 34.7 or below < 28.0:
			cut.append("%s %.1f" % [kind, below])
		var steps := Vector2(CameraRig.distance_to(v, 1) - near, CameraRig.distance_to(v, 2) - CameraRig.distance_to(v, 1))
		if minf(steps.x, steps.y) < 1.3:
			alike.append("%s %s" % [kind, steps])
		v.free()
	check(cut.is_empty(), "the near view shows every vehicle down to its rear bumper %s" % [cut])
	check(alike.is_empty(), "near, medium and far are clearly different for every vehicle %s" % [alike])


## A driver waiting at a light holds the foot brake, without shifting into reverse.
func _check_foot_brake() -> void:
	var road := StaticBody3D.new()
	road.collision_layer = Layers.WORLD
	var cs := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(60.0, 2.0, 60.0)
	cs.shape = box
	cs.position.y = -1.0
	road.add_child(cs)
	world.add_child(road)
	var v := VehicleFactory.create("landau", Color.WHITE)
	world.add_child(v)
	v.brake_reverses = false
	for slope: float in [0.0, 10.0, 18.0]:
		road.rotation.x = deg_to_rad(slope)
		var b := road.global_basis
		var across := slope == 18.0
		var attitude := b * Basis(Vector3.UP, PI * 0.5) if across else b
		v.place(b.y * v.ride_height, Vector3.FORWARD)
		v.global_basis = attitude
		v.reset_inputs(true)
		await frames(180)
		v.reset_inputs()
		v.sleeping = false
		v.brake_input = 1.0
		v.steer_input = 0.3 if across else 0.0
		v.linear_velocity = Vector3.ZERO if across else -attitude.z * 5.0
		await frames(180)
		var from := v.global_position
		var fastest := 0.0
		for i in 120:
			await physics_frame
			fastest = maxf(fastest, v.linear_velocity.length())
		var drift := from.distance_to(v.global_position)
		check(v.grounded_wheels == 4 and drift < 0.002 and fastest < 0.002,
			"foot brake holds at %.0f degrees without oscillating (%.2f mm, peak %.4f m/s)" % [slope, drift * 1000.0, fastest])
		if slope == 10.0:
			v.brake_input = 0.03
			await frames(60)
			check(v.forward_speed < -0.3, "a light touch of the brake cannot hold the car on a steep hill")
	v.queue_free()
	road.queue_free()
	await frames(2)


## Signed distance travelled by a tire's tread during one tick, including when its angle wraps.
func _tread_step(v: Vehicle, i: int, before: PackedFloat32Array) -> float:
	return angle_difference(v.wheel_spin[i], before[i]) * (v.wheel_radius if i < 2 else v.wheel_radius_rear)


func _check_wheel_motion() -> void:
	var v := VehicleFactory.create("golf1", Color.WHITE)
	world.add_child(v)
	v.occupied = true
	await _roll_at(v, 5.0)
	v.steer_input = 1.0
	var left := 0.0
	var right := 0.0
	for i in 180:
		v.throttle = clampf((5.0 - v.forward_speed) * 0.5, 0.0, 1.0)
		var before := v.wheel_spin.duplicate()
		await physics_frame
		if i >= 120:
			left += _tread_step(v, 2, before)
			right += _tread_step(v, 3, before)
	check(v.tires.road.z > v.tires.road.w and v.wheelspin_speed() == 0.0, "the outside wheel rolls faster in a turn without revving the engine")
	check(left > 5.0 and right > 3.0 and right < 4.3,
		"in a tight right turn the outside rear wheel rolls farther (%.2f m against %.2f m in one second)" % [left, right])

	await _roll_at(v, -5.0)
	var was := v.wheel_spin.duplicate()
	await physics_frame
	check(_tread_step(v, 0, was) < -0.07 and _tread_step(v, 3, was) < -0.07, "front and rear wheels turn backwards in reverse")
	await _roll_at(v, 15.0)
	v.handbrake = true
	was = v.wheel_spin.duplicate()
	await physics_frame
	check(v.tires.brake > 25.0 and v.tires.power == 0.0 and v.tread_speed.z == 0.0 and v.tires.road.z > 14.0, "the handbrake drags both rear tires over the road")
	check(_tread_step(v, 0, was) > 0.2 and v.wheel_spin[2] == was[2] and v.wheel_spin[3] == was[3], "handbrake locks just the rear wheels")
	v.fly(true)
	v.handbrake = false
	await physics_frame
	check(v.wheel_spin[2] == was[2] and v.wheel_spin[3] == was[3], "locked wheels stay still on takeoff")
	check(v.tires == null and v.wheelspin_speed() == 0.0, "flight clears the tire readings")

	await _roll_at(v, 25.0)
	v.brake_input = 1.0
	var skids := false
	for i in 30:
		was = v.wheel_spin.duplicate()
		await physics_frame
		if v.slide > 0.4 and v.tires.brake > 0.0 and v.wheelspin_speed() == 0.0:
			for wheel in Vehicle.WHEELS:
				var speed := _tread_step(v, wheel, was) * 60.0
				if speed > 0.0 and speed < v.forward_speed * 0.85:
					skids = true
	check(skids, "during a straight braking skid a wheel falls behind the road speed")

	# Make the driven axle break traction on demand, without retuning a production preset.
	await _roll_at(v, 0.0)
	v.engine_force *= 3.0
	v.throttle = 1.0
	was = v.wheel_spin.duplicate()
	await physics_frame
	check(v.slide > 0.25 and _tread_step(v, 0, was) > _tread_step(v, 2, was) + 0.04, "only the driven axle spins under power")
	var excess := v.tread_speed - v.tires.road
	check(v.wheelspin_speed() > 2.0 and is_equal_approx(v.wheelspin_speed(), (excess.x + excess.y) * 0.5),
		"engine revs follow excess tread speed on the driven axle")
	v.place(Vector3.UP * 10.0, Vector3.FORWARD)
	await frames(2)
	check(v.tires.grip == -Vector4.ONE and v.wheelspin_speed() == 0.0, "no grip readings or leftover wheelspin off the road")
	v.occupied = false
	await frames(2)
	check(v.tires == null, "traffic keeps no player tire readings")
	v.queue_free()
	await frames(2)

	# With the stock Ferrari the engine alone cannot overwhelm the rear tires on the straight.
	# In a powered turn a portion of the available grip goes into cornering.
	var ferrari := VehicleFactory.create("targa", Color.WHITE)
	world.add_child(ferrari)
	ferrari.occupied = true
	await _roll_at(ferrari, 14.0)
	ferrari.throttle = 1.0
	await frames(12)
	check(ferrari.wheelspin_speed() == 0.0, "the Ferrari pulls cleanly on a straight road")
	ferrari.steer_input = 1.0
	var peak := 0.0
	for i in 90:
		await physics_frame
		if ferrari.tires.corner > 0.0:
			peak = maxf(peak, ferrari.wheelspin_speed())
	check(peak > 0.5, "under power in a turn the Ferrari spins its rear tires by up to %.2f m/s" % peak)
	ferrari.queue_free()
	await frames(2)


## How much room is there to miss an obstacle 15 m ahead? Compare at the same distance, even when braking.
func _check_swerve() -> void:
	var v := VehicleFactory.create("golf1", Color.WHITE)
	world.add_child(v)
	var offsets := PackedFloat32Array()
	for pedal: float in [0.0, 0.2, 1.0]:
		await _roll_at(v, 25.0)
		var start := v.global_position
		var prev := Vector3.ZERO
		v.steer_input = 1.0
		v.brake_input = pedal
		for i in 60:
			await physics_frame
			var pos := v.global_position - start
			if pos.z <= -15.0:
				offsets.append(lerpf(prev.x, pos.x, (-15.0 - prev.z) / (pos.z - prev.z)))
				break
			prev = pos
	check(offsets.size() == 3 and offsets[0] > 1.5 and offsets[1] > offsets[0] * 0.9 and offsets[2] < offsets[1] * 0.9 and offsets[2] > 1.0,
		"the Golf can still steer under full braking and avoids better at 20%% brake (coast, light, full in m %s)" % [offsets])
	v.queue_free()
	await frames(2)


func _test_handling() -> void:
	await _check_foot_brake()
	for kind: String in VehicleFactory.PRESETS:
		var p: Dictionary = VehicleFactory.PRESETS[kind]
		var weakest := minf(p["grip_f"], p["grip_r"])
		check(float(p["brake"]) < weakest * 9.81 * 0.95 and float(p["grip_r"]) > float(p["grip_f"]) * 0.94,
			"%s: full brakes leave some grip to steer with, and its tail is not loose by itself" % kind)
	_check_views()
	_add_ground()
	await _check_wheel_motion()
	await _check_swerve()
	var brake := {}
	var held := {}
	var lean := {}
	var tail := {}
	for kind: String in ["rolltop", "golf1", "landau", "j7", "e21", "targa", "v8gt"]:
		var v := VehicleFactory.create(kind, Color.WHITE)
		world.add_child(v)
		await _roll_at(v, 25.0)
		var from := v.global_position
		v.brake_input = 1.0
		for i in 420:
			await physics_frame
			if v.forward_speed < 0.5:
				break
		brake[kind] = from.distance_to(v.global_position)

		# A steady corner at 16 m/s
		await _roll_at(v, 16.0)
		var g := 0.0
		for i in 150:
			v.steer_input = 1.0
			v.throttle = clampf((16.0 - v.forward_speed) * 0.5, 0.0, 1.0)
			await physics_frame
			if i >= 90:
				g += absf(v.angular_velocity.y) * v.linear_velocity.length() / 9.81 / 60.0
		held[kind] = g
		lean[kind] = rad_to_deg(asin(absf(v.global_transform.basis.x.y)))

		# Full throttle in a corner, then hands off
		await _roll_at(v, 14.0)
		var widest := 0.0
		for i in 150:
			v.steer_input = 1.0
			v.throttle = 1.0
			await physics_frame
			widest = maxf(widest, v.rear_slip_angle())
		tail[kind] = widest
		v.steer_input = 0.0
		v.throttle = 0.0
		await frames(90)
		if kind == "targa":
			check(v.rear_slip_angle() < 9.0, "the Ferrari has caught its slide after 1.5 s (%.1f degrees)" % v.rear_slip_angle())
		await frames(30)
		check(v.rear_slip_angle() < 5.0 and not v.is_flipped(), "%s: the tail comes out %.0f degrees under full throttle, and goes back by itself" % [kind, widest])
		v.queue_free()
		await frames(2)
	await _check_drops()
	print("    braking from 90 km/h (m): ", brake)
	print("    held in a corner (g): ", held)
	print("    lean (degrees): ", lean)
	check(brake["targa"] < brake["golf1"] * 0.9 and brake["golf1"] < brake["rolltop"] * 0.9, "a sports car stops shorter than a hatchback, and that shorter than a 2CV")
	check(held["targa"] > held["golf1"] * 1.08 and held["golf1"] > held["rolltop"] * 1.15 and held["golf1"] > held["landau"] * 1.15, "they corner in the same order")
	check(lean["rolltop"] > lean["golf1"] * 2.5 and lean["landau"] > lean["targa"] * 4.0, "soft cars lean, firm ones don't")
	check(tail["e21"] > 12.0 and tail["v8gt"] > 12.0 and tail["golf1"] < 6.0 and tail["rolltop"] < 8.0, "the gas swings out the tail of a strong rear-wheel drive car only")


## On its wheels at the start of the test track, already moving.
func _roll_at(v: Vehicle, speed: float) -> void:
	v.reset_inputs()
	v.place(Vector3(0.0, v.ride_height, 0.0), Vector3.FORWARD)
	await frames(30)
	v.linear_velocity = Vector3.FORWARD * speed
	await frames(2)


## Off one traffic island and straight on to the next, as at many a crossing: the car dips its nose just before the second curb. Until 2026-12-27
## that stopped it dead, at one speed or another. The gaps and speeds are the ones that caught the most cars.
func _check_refuges(v: Vehicle, kind: String) -> void:
	var worst := 0.0
	var at := Vector3(600.0, 0.0, 0.0)
	for run: Vector2 in [Vector2(2.5, 5.0), Vector2(4.0, 5.0), Vector2(4.0, 8.0), Vector2(6.0, 12.0), Vector2(6.0, 16.0)]:
		at.z -= 60.0
		for k in 2:
			var island := StaticBody3D.new()
			island.collision_layer = Layers.WORLD
			var cs := CollisionShape3D.new()
			var box := BoxShape3D.new()
			box.size = Vector3(10.0, 0.14, 2.0)
			cs.shape = box
			island.add_child(cs)
			island.position = at + Vector3(0.0, 0.07, -(run.x + 2.0) * k)
			world.add_child(island)
		v.place(at + Vector3(0.0, v.ride_height, v.half_extents.z + 3.0 + run.y * 0.5), Vector3.FORWARD)
		await frames(20)
		v.linear_velocity = Vector3.FORWARD * run.y
		var end := at.z - run.x - 5.0 - v.half_extents.z
		for i in int((v.global_position.z - end) / run.y * 90.0):
			v.throttle = clampf((run.y - v.forward_speed) * 0.5, 0.0, 1.0)
			await physics_frame
			worst = maxf(worst, 1.0 - v.forward_speed / run.y)
			if v.global_position.z < end:
				break
		check(v.global_position.z < end and not v.is_flipped(), "%s gets over two traffic islands %.1f m apart at %.0f km/h" % [kind, run.x, run.y * 3.6])
	v.reset_inputs()
	check(worst < 0.3, "and never loses much speed there (%.0f%%)" % (worst * 100.0))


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
	var recline: float = VehicleFactory.preset_of(v.preset).get("recline", 0.0)
	for who: String in Person.PEOPLE:
		var model := Person.model(who)
		world.add_child(model)
		var anim: AnimationPlayer = model.find_children("*", "AnimationPlayer", true, false)[0]
		var skel: Skeleton3D = model.find_children("*", "Skeleton3D", true, false)[0]
		anim.play("drive", 0.0)
		anim.seek(0.0, true)
		if recline > 0.0:
			Puppet.new(null, skel).lie_back(Vector3.RIGHT, recline)
		var head := skel.get_bone_global_pose(skel.find_bone("head")).origin - skel.get_bone_global_pose(skel.find_bone("pelvis")).origin
		tallest = maxf(tallest, head.y + 0.17)      # up to the hair
		model.free()
	var seat := v.occupant.position.y
	var roof := 0.0
	for p: Vector3 in Look.car_mesh(v.preset.trim_suffix("_taxi"), "body").surface_get_arrays(0)[Mesh.ARRAY_VERTEX]:      # without the sign on it
		if absf(p.x - v.occupant.position.x) < 0.25 and absf(p.z - v.occupant.position.z) < 0.4:
			roof = maxf(roof, p.y)
	var above := v.occupant.position + Vector3.UP * 0.6
	var covered := not v.body_mesh.mesh.generate_triangle_mesh().intersect_ray(above, Vector3.UP).is_empty()
	if not covered:
		# A closed glass sunroof sits in the same mesh as the windows.
		var glass := Look.car_mesh(VehicleFactory.preset_of(v.preset)["model"], "glass")
		covered = not glass.generate_triangle_mesh().intersect_ray(above, Vector3.UP).is_empty()
	check(covered != (v.preset in OPEN_CARS.values()), "%s has %s" % [v.preset, "a roof" if covered else "no roof"])
	if covered:
		roof -= 0.04      # its thickness; without one the head only has to stay below the hoop and the windscreen
	check(seat + tallest < roof, "%s has room for the tallest driver (%.2f m, roof at %.2f)" % [v.preset, seat + tallest, roof])
	check(seat - CrowdView.SEATED_DEPTH > float(VehicleFactory.preset_of(v.preset)["clearance"]), "and nobody sticks out below")


## Physics must stay stable at the edge of a 20 x 20 km map (32-bit positions).
func _test_far_away(kind: String) -> void:
	_add_ground(Vector3(10000.0, 0.0, 10000.0))
	var v := VehicleFactory.create(kind, Color.WHITE)
	world.add_child(v)
	v.place(Vector3(10000.0, 0.8, 10000.0), Vector3.FORWARD)
	await frames(240)      # its soft springs take a while to settle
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


## Every model has its looks, and all that the game dyes is there: in the pictures and in the light copies.
func _check_wardrobe() -> void:
	var wrong := PackedStringArray()
	for who: String in Person.PEOPLE:
		var looks: Array = Wardrobe.LOOKS.get(who, [])
		if looks.is_empty() or looks.size() > Wardrobe.SLOTS:
			wrong.append("%s has %d looks" % [who, looks.size()])
		for r: Array in looks:
			if not (r[0] in Wardrobe.KINDS and r[1] in Wardrobe.ORIGINS and Color.html_is_valid(r[3]) and Color.html_is_valid(r[4])
					and Wardrobe.HAIR.has(r[5]) and Wardrobe.SKIN.has(r[6])):
				wrong.append("%s: %s" % [who, r])
		var scene := Person.model(who)
		for mi: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
			if mi.name == "far":
				var zones := {}
				for c: Color in mi.mesh.surface_get_arrays(0)[Mesh.ARRAY_COLOR]:
					zones[roundi(c.a * 4.0)] = true
				if not zones.has_all([1, 2, 4]):
					wrong.append("%s, light copy: only %s" % [who, zones.keys()])
				var lost := _lost_far_away(mi.mesh.surface_get_arrays(0))
				if lost != "":
					wrong.append("%s, far away: %s" % [who, lost])
				continue
			for i in mi.mesh.get_surface_count():
				var title := String(mi.mesh.surface_get_material(i).resource_name)
				if Person._texture(title, "color") == null:
					wrong.append("%s: no picture for %s" % [who, title])
		scene.free()
	check(wrong.is_empty() and Wardrobe.size() > 100, "%d models make %d different people (wrong: %s)" % [Person.PEOPLE.size(), Wardrobe.size(), wrong])
	check(Wardrobe.weight_of(Wardrobe.PLAYER) == 0.0 and Wardrobe.model_of(Wardrobe.PLAYER) == 0, "and nobody in the street looks like the player")


## What a person far away lacks of the light copy (`arrays`). Once whole heads were gone.
func _lost_far_away(arrays: Array) -> String:
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var colors: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
	var fewer := CrowdView.fewer_triangles(arrays)
	var seen := []
	for index: PackedInt32Array in [arrays[Mesh.ARRAY_INDEX], fewer]:
		var area := PackedFloat32Array([0.0, 0.0, 0.0, 0.0, 0.0])
		var box := AABB(points[index[0]], Vector3.ZERO)
		for i in range(0, index.size(), 3):
			var a := points[index[i]]
			area[roundi(colors[index[i]].a * 4.0)] += (points[index[i + 1]] - a).cross(points[index[i + 2]] - a).length()
			for k in 3:
				box = box.expand(points[index[i + k]])
		seen.append([area, box])
	if fewer.size() > 450 * 3:
		return "%d triangles" % (fewer.size() / 3)
	var smaller: Vector3 = seen[0][1].size - seen[1][1].size
	if smaller.y > 0.05 or maxf(smaller.x, smaller.z) > 0.12:      # fingertips may go
		return "size %s, not %s" % [seen[1][1].size, seen[0][1].size]
	for z in 5:
		if seen[1][0][z] < seen[0][0][z] * [0.2, 0.5, 0.2, 0.75, 0.75][z]:      # curls and buttons may go, and fingers
			return "part %d has %.2f of its %.2f m²" % [z, seen[1][0][z] / 2.0, seen[0][0][z] / 2.0]
	return ""


## The real game scene: walk to the car, get in, drive, get out.
func _test_game() -> void:
	var game: Node = load("res://scenes/main.tscn").instantiate()
	game.args = {"city": "invented", "car": "solara"}
	root.add_child(game)
	game.at_once = true      # the way through the door has a group of its own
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
	var hud: Hud = game.hud
	check(hud.tire_stats == null, "no tire display is built before F3")
	hud.show_stats = true
	game._update_hud()
	check(hud.tire_stats.visible and hud.tire_stats._rpm > 0 and hud.tire_stats._rows[0].x == roundi(v.tires.road.x * 3.6),
		"F3 shows the current engine revs and road speed at a tire")
	hud.show_stats = false
	game._update_hud()
	check(not hud.tire_stats.visible, "turning off F3 hides the tire display")
	hud.show_stats = true
	Input.action_press("brake")
	var n := 0
	while v.forward_speed > 0.5 and n < 300:
		await physics_frame
		n += 1
	Input.action_release("brake")
	await _check_camera(game)
	await _check_lamp_switch(game)
	game._toggle_vehicle()
	await frames(10)
	check(game.vehicle == null and p.is_inside_tree() and p.global_position.distance_to(v.global_position) < 4.0, "the player gets out next to the car")
	check(not hud.tire_stats.visible, "F3 stops showing the tires on foot")
	hud.show_stats = false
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
			if ai.vehicle != null and not ai.gave_up and not VehicleFactory.preset_of(ai.kind).has("siren"):      # an ordinary car: see _check_siren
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
		for i in 180:                                           # a diesel on a slope takes its time
			await physics_frame
			fastest = maxf(fastest, stolen.forward_speed)       # other traffic may get in the way later
			if fastest > 3.0:
				break
		Input.action_release("accelerate")
		check(stolen.visible and fastest > 3.0, "and driven away (%s, %.0f km/h)" % [stolen.preset, fastest * 3.6])
	await _check_flight(game)
	await _check_siren(game)
	var facts := SceneFacts.collect(game, Vector2i(1600, 900))
	SceneFacts.look_far(facts, SceneFacts.sight_of(game))
	SceneFacts.finish(facts)
	check(SceneFacts.lines(facts).size() >= 6 and facts["again"].ends_with("--city=invented"), "the facts of a debug screenshot can do without Paris")
	var car: Vehicle = game.vehicle
	var stood := car.global_transform
	car.place(stood.origin + Vector3(3.0, 0.3, 2.0), Vector3.RIGHT)
	for option: String in facts["again"].split(" "):
		if option.begins_with("--drive="):
			game.put_car(car, option.trim_prefix("--drive="))
	await frames(30)
	check(car.global_position.distance_to(stood.origin) < 0.3 and car.global_basis.z.angle_to(stood.basis.z) < 0.02, "and put the player's car back where it was (%.2f m off)" % car.global_position.distance_to(stood.origin))
	await _check_city_map(game, KEY_M)
	await _check_pause(game)
	game.queue_free()
	await frames(2)


## The command line: what it suggests, how it is typed into, and whether every vehicle turns up on its wheels in the streets of Paris.
func _test_commands() -> void:
	Commands.recent.clear()
	var labels := func(typed: String) -> Array: return Commands.suggest(typed).map(func(f: Dictionary) -> String: return f["label"])
	var all: Array = labels.call("voiture ")
	var twice := all.filter(func(l: String) -> bool: return all.count(l) > 1)
	check(all.size() == VehicleFactory.KINDS.size() and twice.is_empty(), "\"voiture\" suggests every vehicle (%d), each under a name of its own %s" % [all.size(), twice])
	check(labels.call("spawn ") == all, "and so does its old English name")
	var expected := {"cx": "Citroën CX 2400 Pallas", "2cv": "Citroën 2CV 6", "r5": "Renault 5 TL", "renault5 t": "Renault 5 TL", "LAUREATE": "Renault 5 Lauréate TL",
		"voiture 504": "Peugeot 504 GL", "taxi merc": "Mercedes-Benz 240 D Taxi", "bus": "Renault PR 180", "sos": "Renault Trafic SOS Dépannage", "ferrari ouvert": "Ferrari 308 GTS Quattrovalvole (toit ouvert)", "ferrari open": "Ferrari 308 GTS Quattrovalvole (toit ouvert)",
		"voiture vw": "Volkswagen Coccinelle 1300", "beetle": "Volkswagen Coccinelle 1300", "4l": "Renault 4 GTL", "fire engine": "Renault JN 90 FPTL", "camion pompiers": "Berliet 770 KB EPA", "echelle": "Berliet 770 KB EPA", "ladder": "Berliet 770 KB EPA"}
	var wrong := {}
	for typed: String in expected:
		var got: Array = labels.call(typed)
		if got.is_empty() or got[0] != expected[typed]:
			wrong[typed] = got.slice(0, 3)
	check(wrong.is_empty(), "a few letters find a vehicle, without accents and in any order %s" % wrong)
	var citroens := VehicleFactory.DISPLAY_NAMES.values().filter(func(l: String) -> bool: return l.begins_with("Citroën")).size()
	check(citroens > 5 and labels.call("voiture citroen").size() == citroens and labels.call("xyz").is_empty(), "and nothing else (%s)" % [labels.call("voiture citroen")])
	var lost := all.filter(func(l: String) -> bool: return labels.call("voiture " + l)[0] != l)
	check(lost.is_empty(), "a completed line suggests its own vehicle first %s" % [lost])

	var game: Node = load("res://scenes/main.tscn").instantiate()
	game.args = {"car": "fiesta"}
	root.add_child(game)
	game.at_once = true
	await frames(30)
	var ui: CommandLine = game.command_line
	var p: Player = game.player
	await _tap(KEY_F2)
	check(ui.visible and paused and ui.line.has_focus() and ui.found.size() == all.size() + Commands.LIST.size(), "F2 opens the command line, with the commands and all vehicles, and the game waits")
	await _type("saab")
	check(ui.line.text == "saab" and ui.found.size() == 1 and ui.selected()["choice"] == "saab99", "the suggestions follow what is typed")
	await _tap(KEY_ESCAPE)
	check(not ui.visible and not paused and not game.pause_menu.visible, "Esc closes it, and nothing else")
	await _tap(KEY_QUOTELEFT)
	await _type("voi")
	await _tap(KEY_ENTER)
	check(ui.visible and ui.line.text == "voiture " and ui.found.size() == all.size(), "the key below Esc opens it too, and Enter completes a command that wants a vehicle")
	await _type("peugeot")
	var first: String = ui.selected()["choice"]
	await _tap(KEY_DOWN)
	var second: String = ui.selected()["choice"]
	await _tap(KEY_UP)
	await _tap(KEY_UP)
	var last: String = ui.selected()["choice"]
	check(first != second and last == ui.found[-1]["choice"], "Up and Down choose, around both ends")
	await _tap(KEY_TAB)
	check(ui.line.text == "voiture " + Commands.label_of(last) and ui.line.has_focus(), "Tab completes the line (%s)" % ui.line.text)
	ui.line.text = "nothing like it"
	ui.line.text_changed.emit(ui.line.text)
	await _tap(KEY_ENTER)
	check(ui.visible and ui.found.is_empty(), "Enter does nothing without a suggestion")
	ui.line.text = "cx"
	ui.line.text_changed.emit(ui.line.text)
	var fiesta: Vehicle = game.last_vehicle
	await _tap(KEY_ENTER)
	var cx: Vehicle = game.last_vehicle
	check(not ui.visible and not paused and cx.preset == "cx" and cx != fiesta and game.vehicle == null, "Enter puts the chosen one before the player")
	await frames(60)
	check(cx.grounded_wheels == 4 and cx.global_position.distance_to(p.global_position) < 20.0 and p.is_inside_tree(), "%.0f m away, on its wheels" % cx.global_position.distance_to(p.global_position))
	check(Commands.suggest("voiture ")[0]["choice"] == "cx", "next time it is on top of the list")
	await _look_for_places(game)
	Settings.commands = false
	await _tap(KEY_F2)
	check(not ui.visible, "the settings can switch it off")
	Settings.commands = true
	await _check_debug_shot(game)

	# Every kind, on foot in a narrow street and beside a boulevard.
	for place: Vector3 in [Vector3(-250.0, 0.0, 405.0), Vector3(0.0, 0.0, 405.0)]:
		game.teleport(Vector2(place.x, place.z))
		while game._jumping:
			await process_frame
		var street := City.paris.street_name(p.global_position)
		var bad := []
		var far := 0
		for kind: String in VehicleFactory.KINDS:
			var stood := p.global_position
			var v: Vehicle = game.spawn_vehicle(kind)
			if v == null:
				bad.append(kind + ": no room")
				continue
			var at := v.global_position
			var beside := ""
			for i in 25:
				await frames(1)
				if beside == "" and Vector2(v.linear_velocity.x, v.linear_velocity.z).length() > 0.5:
					beside = "pushed after %d ticks, %s" % [i + 1, _cars_around(game.traffic, v)]
			if v.grounded_wheels < 4 or v.global_basis.y.y < 0.95 or v.global_position.distance_to(at) > 0.6 or p.stun > 0.0 or p.global_position.distance_to(stood) > 0.5:
				bad.append("%s at (%.1f, %.1f): %d wheels, moved %.1f m, %s" % [kind, at.x, at.z, v.grounded_wheels, v.global_position.distance_to(at), beside])
			far += int(at.distance_to(p.global_position) > 25.0)
			game.traffic.unkeep_vehicle(v)
			game.traffic.return_vehicle(v)
			game.last_vehicle = null
		check(bad.is_empty(), "every vehicle finds its place in %s, %d of them further away %s" % [street, far, bad])
	# Corners of houses reach into the middle of the long bus there: the box that looks for room saw nothing from inside them.
	var inside := []
	for at: Vector2 in [Vector2(17.5, 406.6), Vector2(17.45, 406.55), Vector2(17.54, 406.64)]:
		var road: Variant = VehicleSpawner._ground("pr180", Vector3(at.x, p.global_position.y, at.y), Vector3(0.934, 0.0, 0.356))
		if road == null or VehicleSpawner._is_free(game, "pr180", road):
			inside.append(at)
	check(inside.is_empty(), "no bus is put through the corner of a house %s" % [inside])

	# At the wheel: one after the other in the same place.
	game._enter_vehicle(game.spawn_vehicle("cinquecento"))
	var bad := []
	for kind: String in VehicleFactory.KINDS:
		var old: Vehicle = game.vehicle
		var v: Vehicle = game.spawn_vehicle(kind)
		if v == null:
			bad.append(kind + ": no room")
			continue
		await frames(25)
		if game.vehicle != v or not v.occupied or v.grounded_wheels < 4 or v.global_basis.y.y < 0.95 or p.is_inside_tree() or (old != v and old.occupied) or game.traffic.kept.size() != 1:
			bad.append("%s: %d wheels" % [kind, v.grounded_wheels])
	check(bad.is_empty(), "whoever drives sits in the new one at once %s" % [bad])
	var way: Vehicle = game.spawn_vehicle("peugeot504")
	await frames(20)
	way.linear_velocity = way.heading() * 8.0
	var next: Vehicle = game.spawn_vehicle("bx")
	check(next.linear_velocity.length() > 7.0, "and goes on as fast as before")
	next.fly(true)
	# A smaller car, which surely fits there. The bus found no room between the cars around in one run out of four, and started on another street, on its wheels.
	var glider: Vehicle = game.spawn_vehicle("visa")
	check(glider.flight != null and next.flight == null, "in the air too")
	await frames(10)
	game.queue_free()
	await frames(2)


func _type(text: String) -> void:
	for c in text:
		var ev := InputEventKey.new()
		ev.keycode = OS.find_keycode_from_string(c.to_upper())
		ev.unicode = c.unicode_at(0)
		ev.pressed = true
		Input.parse_input_event(ev)
		await process_frame
		var up: InputEventKey = ev.duplicate()
		up.pressed = false
		Input.parse_input_event(up)
		await process_frame


## The traffic within 12 m of a car: kind, distance (m) and speed (m/s).
func _cars_around(traffic: TrafficManager, v: Vehicle) -> String:
	var out := PackedStringArray()
	for ai in traffic.drivers:
		if ai.vehicle != v and ai.pos.distance_to(v.global_position) < 12.0:
			out.append("%s %.1f m away at %.1f m/s" % [ai.kind, ai.pos.distance_to(v.global_position), ai.speed])
	return "beside: %s" % ", ".join(out) if out else "no traffic within 12 m"


## Typing where the GPS shall lead: in the command line, and on the map.
func _look_for_places(game: Node) -> void:
	var ui: CommandLine = game.command_line
	var map: CityMap = game.pause_menu.city_map
	var gps: GpsRouter = game.gps
	await _tap(KEY_F2)
	await _type("gps riv")
	check(ui.selected()["choice"] == "Rue de Rivoli (1er, 4e)", "gps suggests streets, with where they are (%s)" % ui.selected()["choice"])
	await _tap(KEY_ENTER)
	await frames(3)
	check(not paused and gps.active and gps.is_road_route and gps.destination_name == "Rue de Rivoli" and game.hud.direction.visible, "Enter leads there (%.0f m)" % gps.total_distance)
	await _tap(KEY_F2)
	await _type("panth")
	check(ui.selected()["command"] == "gps" and ui.selected()["choice"] == "Panthéon" and ui.page.read(CommandLine.TOP).begins_with("  Panthéon ") and ui.page.read(CommandLine.TOP).ends_with(" m"),
		"without the command a place is found too, and the page says how far it is (%s)" % ui.page.read(CommandLine.TOP).strip_edges())
	ui.line.text = "gps "
	ui.line.text_changed.emit(ui.line.text)
	check(ui.selected()["choice"] == "Rue de Rivoli (1er, 4e)" and ui.found.size() > ParisPlaces.ring() - 1, "the last destination is on top of the landmarks")
	await _tap(KEY_ESCAPE)
	# The map: F opens the line for places only. What is typed there must not reach the map, which has keys of its own (M, R, Home).
	Settings.commands = false
	await _tap(KEY_M)
	var at := game.player.global_position as Vector3
	var view := map.center
	await _tap(KEY_F)
	check(ui.visible and map.is_visible_in_tree() and ui.line.has_focus() and ui.found.size() > 100 and not String(ui.found[0]["text"]).begins_with("gps "), "F on the map looks for a place, even without the command line")
	await _type("mairie")
	await _tap(KEY_ESCAPE)
	check(not ui.visible and paused and map.is_visible_in_tree() and map.has_focus() and map.center == view and gps.destination_name == "Rue de Rivoli", "Esc goes back to the map, as it was")
	for i in 6:
		await _tap(KEY_PLUS)
	await _mouse_click(map, map._search_box().get_center(), MOUSE_BUTTON_LEFT)
	check(ui.visible and gps.destination_name == "Rue de Rivoli", "a click on the hint does the same, and sets nothing by itself")
	await _type("porte de versailles")
	await _tap(KEY_ENTER)
	await frames(2)
	var pin := map._project(gps.destination)
	check(not ui.visible and paused and map.is_visible_in_tree() and map.has_focus() and gps.destination_name == "Porte de Versailles", "a place chosen on the map becomes the destination")
	check(Rect2(Vector2.ZERO, map.size).has_point(pin) and Input.mouse_mode == Input.MOUSE_MODE_VISIBLE, "and the map shows it, though it lay outside")
	check((game.player.global_position as Vector3).distance_to(at) < 0.01, "nobody was teleported by the letter R")
	await _tap(KEY_BACKSPACE)
	await _tap(KEY_M)
	check(not gps.active and not paused and not map.is_visible_in_tree(), "the map's own keys work again")
	Settings.commands = true


## F12: whether the facts below a debug screenshot are true. What they say about the middle of the picture is checked with the camera on known places.
func _check_debug_shot(game: Node) -> void:
	var rig: CameraRig = game.rig
	var size := Vector2i(rig.get_viewport().get_visible_rect().size)
	var facts_from := func(eye: Vector3, to: Vector3) -> Dictionary:
		var way := (to - eye).normalized()
		rig.fix("%f,%f,%f,%f,%f,70" % [eye.x, eye.y, eye.z, rad_to_deg(atan2(-way.x, -way.z)), rad_to_deg(asin(way.y))])
		await process_frame
		var f := SceneFacts.collect(game, size)
		SceneFacts.look_far(f, SceneFacts.sight_of(game))
		SceneFacts.finish(f)
		return f
	var v3 := func(a: Array) -> Vector3: return Vector3(a[0], a[1], a[2])

	var at: Vector3 = game.player.global_position
	var street := City.ground_height(at.x + 6.0, at.z)
	var f: Dictionary = await facts_from.call(at + Vector3(6.0, 30.0, 0.01), Vector3(at.x + 6.0, street, at.z))
	var w: Dictionary = f["place"]
	check(FileAccess.file_exists("res://assets/paris/sheet_%s.bin" % w["sheet"]) and FileAccess.file_exists("res://assets/paris/chunk_%s.bin" % w["chunk"]) and w["street"] == City.paris.street_name(at)
		and absf(w["lambert93"][0] - 652000.0 - at.x) < 0.01 and absf(6861800.0 - w["lambert93"][1] - at.z) < 0.01, "a debug screenshot knows where it is (%s, sheet %s, chunk %s)" % [w["street"], w["sheet"], w["chunk"]])
	check(v3.call(f["aim"]["at"]).distance_to(Vector3(at.x + 6.0, street, at.z)) < 0.15 and String(f["aim"]["what"]).begins_with("ground"), "and what is in the middle (%s)" % SceneFacts._aim_text(f["aim"]))
	var off := 0.0
	for p: Array in f["points"]:
		off = maxf(off, rig.camera.unproject_position(Vector3(p[2], p[3], p[4])).distance_to(Vector2(p[0], p[1])))
	check(f["points"].size() > 120 and off < 1.5, "%d places in it have their coordinates, right to %.1f pixels" % [f["points"].size(), off])

	# The same options lead back to the same view, whatever happened meanwhile.
	var options := String(f["again"]).split(" ")
	var was := rig.camera.global_transform
	rig.fix("")
	await frames(20)
	var moved := rig.camera.global_position.distance_to(was.origin)
	rig.fix(options[1].trim_prefix("--view="))
	await frames(5)
	check(moved > 5.0 and options[0].begins_with("--at=") and rig.camera.global_position.distance_to(was.origin) < 0.02 and rig.camera.global_basis.z.angle_to(was.basis.z) < 0.001, "the view can be had again (%s)" % options[1])

	# What is too far away to collide with is looked up in the files of the map: near by, both ways must agree.
	f = await facts_from.call(at + Vector3(0.0, 40.0, 0.0), at + Vector3(-90.0, 0.0, -60.0))
	var near: float = f["aim"]["distance"]
	f["aim"] = {"found": false, "distance": INF}
	SceneFacts.look_far(f, SceneFacts.sight_of(game))
	check(absf(f["aim"]["distance"] - near) < 0.1, "the files of the map have the same walls and streets as the world (%.2f and %.2f m)" % [f["aim"]["distance"], near])
	f = await facts_from.call(at + Vector3(0.0, 90.0, 0.0), at + Vector3(700.0, 0.0, 500.0))
	check(f["aim"]["found"] and f["aim"]["distance"] > SceneFacts.SOLID, "so it knows what is far away, too (%s)" % SceneFacts._aim_text(f["aim"]))

	f = await facts_from.call(at + Vector3(0.0, 60.0, 0.0), Vector3(200.0, 60.0, 133.0))
	check(f["aim"].has("landmark") and f["aim"]["above_ground"] > 20.0, "and famous buildings above what one can walk into (%s)" % SceneFacts._aim_text(f["aim"]))

	# A car with a body, and a parked one that is only drawn.
	var car: Vehicle = game.last_vehicle
	f = await facts_from.call(car.global_position + Vector3(4.0, 3.0, 4.0), car.global_position)
	check(f["aim"]["what"] == "car" and f["aim"]["car"]["kind"] == car.preset, "it names the car in the middle (%s)" % SceneFacts._aim_text(f["aim"]))
	var parking := (game.traffic as ParisTraffic).parking
	var told := ""
	for i in parking._shown:
		if parking._state[i] == ParisParking.COPY and parking._copy_place(i).origin.distance_to(at) < 90.0:
			var stands := parking._copy_place(i).origin
			f = await facts_from.call(stands + Vector3(0.0, 4.5, 0.01), stands)
			if f["aim"].get("what") == "car" and f["aim"]["car"].get("space", -1) == i and f["aim"]["car"]["kind"] == parking._kind[i]:
				told = SceneFacts._aim_text(f["aim"])
			break
	check(not told.is_empty(), "also one without a body (%s)" % told)

	# The key itself, with the map open.
	var folder := DebugShot.folder
	DebugShot.folder = OS.get_user_data_dir().path_join("test_shots_%d" % OS.get_process_id())
	game.pause_menu.open(true)
	await _tap(KEY_F12)
	await _tap(KEY_F12)
	var since := Time.get_ticks_msec()      # by the clock: without a window, frames take no time
	while game.debug_shot.busy > 0 and Time.get_ticks_msec() - since < 30000:
		await process_frame
	game.pause_menu.close()
	var saved := DirAccess.get_files_at(DebugShot.folder)
	check(saved.size() == 4, "F12 saves a picture and its facts, with the map open too, and two within a second don't share a name %s" % [saved])
	if saved.size() == 4:
		var picture := Image.load_from_file(DebugShot.folder.path_join(saved[1]))
		var facts: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DebugShot.folder.path_join(saved[0])))
		check(picture.get_width() == size.x and picture.get_height() > size.y and facts["picture"] == saved[1] and facts["covered_by"] == "the city map" and facts["size"] == [float(size.x), float(size.y)],
			"the facts lie below the picture, which stays as it was (%s)" % picture.get_size())
	Settings.debug_shots = false
	await _tap(KEY_F12)
	check(game.debug_shot.busy == 0, "the settings can switch it off")
	Settings.debug_shots = true
	for file in saved:
		DirAccess.remove_absolute(DebugShot.folder.path_join(file))
	DirAccess.remove_absolute(DebugShot.folder)
	DebugShot.folder = folder
	rig.fix("")
	await frames(5)


## In a fire engine, H switches the two-tone horn and the beacons on, and off again. In any other car it is a horn.
func _check_siren(game: Node) -> void:
	var car: Vehicle = game.vehicle
	var place := car.global_position
	await _tap(KEY_H)
	check(not car.on_call and not game.sounds._horn.playing, "H switches nothing on in an ordinary car (%s)" % car.preset)
	var truck := VehicleFactory.create("jn90", VehicleFactory.default_color("jn90"))
	game.add_child(truck)
	truck.place(place + Vector3(12.0, truck.ride_height - car.ride_height, 0.0), Vector3.RIGHT)
	_clear_street(game.traffic, truck.global_position)
	game._enter_vehicle(truck)
	await frames(5)
	var before: bool = truck.on_call or game.sounds._horn.playing
	await _tap(KEY_H)
	await frames(5)
	var on: bool = truck.on_call and game.sounds._horn.playing and game.sounds._horn.stream == Sound.file("horn_firemen")
	await _tap(KEY_H)
	await frames(5)
	check(not before and on and not truck.on_call and not game.sounds._horn.playing, "H switches the two-tone horn of the fire engine on, and off again")


## V lifts the car into the air, where it flies like a plane at whatever speed the mouse wheel sets, and drops it again. In our own city.
func _check_flight(game: Node) -> void:
	if game.vehicle == null:
		game._enter_vehicle(game.last_vehicle)
	var v: Vehicle = game.vehicle
	# Along a street, away from the houses.
	var way := Vector3(-250.0, v.ride_height + 0.05, City.lane_offset(1))
	_clear_street(game.traffic, way)
	v.place(way, Vector3.RIGHT)
	await frames(30)
	await _tap(KEY_V)
	await frames(120)
	var hovers := v.global_position
	await frames(60)
	check(v.flight != null and v.grounded_wheels == 0 and absf(hovers.y - Flight.CLEARANCE) < 0.4 and v.global_position.distance_to(hovers) < 0.01 and Vector2(hovers.x - way.x, hovers.z - way.z).length() < 0.2,
		"V lifts a car that stands off the road, and there it hovers (%.1f m up)" % hovers.y)
	check(game.hud.dial.top == 320 and game.hud.dial._mark.visible and game.hud.dial.set_to == 0.0, "with a scale up to 300 km/h, and a mark at the speed that is set")
	await _scroll(1)
	await frames(60)
	var slow := v.forward_speed * 3.6
	await _scroll(20)
	var most := v.flight.set_speed()
	await _scroll(-5)
	await frames(180)
	check(absf(slow - 10.0) < 0.2 and most == Flight.FASTEST and v.flight.set_speed() == 100.0 and absf(v.forward_speed * 3.6 - 100.0) < 0.5 and absf(v.global_position.y - Flight.CLEARANCE) < 0.4,
		"the mouse wheel sets its speed: %.0f km/h after a click, %.0f at most, and back down to %.0f" % [slow, most, v.forward_speed * 3.6])
	Input.action_press("fly_slower")
	await frames(120)
	Input.action_release("fly_slower")
	var stopped := v.linear_velocity.length() < 0.01 and v.flight.set_speed() == 0.0
	Input.action_press("fly_faster")
	await frames(60)
	Input.action_release("fly_faster")
	check(stopped and v.flight.set_speed() > 30.0 and v.flight.set_speed() < 70.0, "and so do two keys that are held")
	v.flight.lever = Flight.NOTCHES.find(100.0)
	v.place(Vector3(-250.0, 60.0, City.lane_offset(1)), Vector3.RIGHT)
	await frames(180)
	var own: CarVoice = game.sounds.own
	var turned_to := v.wheel_spin.duplicate()
	await frames(5)
	check(not own.drivetrain.running and own.drivetrain.rpm == 0.0 and own._engine.volume_db < -60.0 and not own._road.playing, "with the engine off, in silence")
	check(v.wheel_spin == turned_to, "and with its wheels standing still")
	# S pulls the nose up, Z (W in the tests) pushes it down, and it stays where it is let go.
	var nose := func() -> float: return rad_to_deg(asin(-v.global_basis.z.y))
	var high := v.global_position.y
	var level: float = nose.call()
	await _hold(KEY_S, 45)
	await frames(20)
	var up: float = nose.call()
	var climbs := v.linear_velocity
	await frames(60)
	check(absf(level) < 1.0 and up > 20.0 and absf(nose.call() - up) < 2.0 and absf(rad_to_deg(asin(climbs.normalized().y)) - up) < 2.0 and absf(climbs.length() * 3.6 - 100.0) < 1.0 and v.global_position.y > high + 15.0,
		"S points the nose up, and it climbs that way (%.0f degrees, %.0f m higher, still at %.0f km/h)" % [up, v.global_position.y - high, climbs.length() * 3.6])
	var looks: float = game.rig.rotation.x
	check(absf(rad_to_deg(looks - game.rig._tilt) - up) < 4.0, "the view tilts with the car (%.0f degrees)" % rad_to_deg(looks))
	high = v.global_position.y
	await _hold(KEY_W, 90)
	await frames(20)
	check(nose.call() < -20.0 and v.linear_velocity.y < -8.0 and v.global_position.y < high + 5.0, "Z points it down, and it sinks (%.0f degrees)" % nose.call())
	# Straight at the street, as steep and as fast as it goes.
	v.flight.lever = Flight.NOTCHES.size() - 1
	v.place(Vector3(-400.0, 300.0, City.lane_offset(1)), Vector3.RIGHT)
	Input.action_press("nose_down")
	var lowest := INF
	var steepest := 0.0
	var fastest := 0.0
	for i in 540:
		await physics_frame
		lowest = minf(lowest, v.global_position.y)
		steepest = minf(steepest, nose.call())
		fastest = maxf(fastest, -v.linear_velocity.y)
	Input.action_release("nose_down")
	await frames(30)
	check(lowest > Flight.CLEARANCE - 0.6 and steepest < -60.0 and fastest > 45.0 and absf(nose.call()) < 3.0,
		"out of a dive (%.0f degrees, %.0f km/h down) it levels out by itself, %.1f m above the street" % [steepest, fastest * 3.6, lowest])
	v.flight.lever = Flight.NOTCHES.find(100.0)
	v.place(Vector3(0.0, Flight.CEILING - 30.0, 0.0), Vector3.RIGHT)
	await _hold(KEY_S, 60)
	await frames(240)
	var at := v.global_position
	await frames(60)
	check(absf(v.global_position.y - Flight.CEILING) < 1.0 and absf(v.global_position.distance_to(at) * 3.6 - 100.0) < 3.0 and absf(nose.call()) < 3.0,
		"it stops climbing at %.0f m and flies on (%.0f m in a second)" % [v.global_position.y, v.global_position.distance_to(at)])
	check(game.traffic.drivers.size() > game.traffic.target_count / 2 and game.peds.alive > 0, "the streets below stay busy")
	var before := heading_of(v)
	Input.action_press("steer_left")
	await frames(60)
	var turned := rad_to_deg(angle_difference(before, heading_of(v)))
	var leans := rad_to_deg(asin(v.global_basis.x.y))
	Input.action_release("steer_left")
	await frames(60)
	check(turned > 25.0 and turned < 60.0 and leans > 35.0 and absf(rad_to_deg(asin(v.global_basis.x.y))) < 2.0,
		"left banks it into a turn (%.0f degrees in a second, leaning by %.0f), and then it levels its wings" % [turned, leans])
	v.flight.lever = 0.0
	await frames(120)
	before = heading_of(v)
	# It turns around its centre of mass, which lies up to half a metre ahead of its middle (the CX).
	at = v.to_global(v.center_of_mass)
	Input.action_press("steer_right")
	await frames(60)
	leans = rad_to_deg(asin(v.global_basis.x.y))
	Input.action_release("steer_right")
	turned = rad_to_deg(angle_difference(heading_of(v), before))
	check(turned > 25.0 and turned < 60.0 and absf(leans) < 2.0 and v.to_global(v.center_of_mass).distance_to(at) < 0.3, "hovering, it turns on the spot (%.0f degrees)" % turned)
	var nearest := INF
	for kmh: float in [100.0, Flight.FASTEST]:
		v.flight.lever = Flight.NOTCHES.find(kmh)
		v.place(Vector3(City.coast - 360.0, 60.0, 0.0), Vector3.RIGHT)
		for i in 900 if kmh < 200.0 else 600:
			await physics_frame
			nearest = minf(nearest, City.coast - v.global_position.x)
	check(nearest > 0.0 and City.coast - v.global_position.x < 40.0, "it can't leave the map, however fast it is (%.1f m from its edge)" % nearest)
	# Dropped with its nose straight up.
	v.flight.lever = 0.0
	v.place(Vector3(-250.0, 40.0, City.lane_offset(1)), Vector3.RIGHT)
	await _hold(KEY_S, 110)
	var steep: float = nose.call()
	await _tap(KEY_V)
	await _until(func() -> bool: return v.grounded_wheels > 0, 10.0)
	await frames(60)
	check(steep > 60.0 and v.flight == null and v.grounded_wheels == 4 and v.global_basis.y.y > 0.95, "dropped with its nose up (%.0f degrees), it still lands on its wheels" % steep)
	await _tap(KEY_V)
	v.flight.lever = Flight.NOTCHES.find(100.0)
	v.place(Vector3(-250.0, 90.0, City.lane_offset(1)), Vector3.RIGHT)
	await frames(180)
	await _tap(KEY_V)
	fastest = 0.0
	var gear := 0
	var fits := false
	var started := ""
	var n := 0
	while v.grounded_wheels == 0 and n < 600:
		await physics_frame
		fastest = maxf(fastest, -v.linear_velocity.y)
		n += 1
		if n == 10:
			gear = own.drivetrain.gear
			fits = own.drivetrain.tops[gear - 1] > v.forward_speed and (gear == 1 or own.drivetrain.tops[gear - 2] * 0.45 < v.forward_speed)
			started = "%s at %.0f km/h in gear %d" % [v.preset, v.forward_speed * 3.6, gear]
	check(own.drivetrain.running and own.drivetrain.rpm > 0.0 and fits and game.sounds.played.has("starter_" + own.starter_set),
		"the engine starts again on the way down, in a gear that fits (%s; landing at %.0f km/h in gear %d)" % [started, v.forward_speed * 3.6, own.drivetrain.gear])
	await frames(90)
	check(v.flight == null and fastest < Flight.FALL + 0.5 and v.grounded_wheels >= 2 and v.global_basis.y.y > 0.9 and v.global_position.y < 2.0,
		"V drops it: it lands on its wheels after %.1f s, at %.0f km/h" % [n / 60.0, fastest * 3.6])
	await _tap(KEY_V)
	await frames(30)
	Settings.flying = false
	await frames(5)
	var dropped := v.flight == null
	await _tap(KEY_V)
	check(dropped and v.flight == null, "with the setting off, no car flies")
	Settings.flying = true
	game._back_to_street(v)
	await frames(30)


## The view from the car, with the car standing still.
## E turns the switch of the lamps. The first turn always changes what one sees, by day and at night.
func _check_lamp_switch(game: Node) -> void:
	var v: Vehicle = game.vehicle
	var hour: float = game.tod.hour
	var text := {"Phares automatiques": "auto", "Phares allumés": "on", "Phares éteints": "off"}
	var turns := {}
	for at: float in [12.0, 23.0]:
		game.tod.hour = at
		game.tod.apply()
		await frames(3)
		var seen := []
		for i in 4:
			if i > 0:
				await _tap(KEY_E)
				await frames(2)
			var shines: bool = game._headlights != null and game._headlights.visible
			seen.append("%s%s" % ["" if i == 0 else String(text.get(game.hud.prompt_label.text, "?")) + " ", "lit" if shines else "dark"])
		turns[at] = seen
	check(turns[12.0] == ["dark", "on lit", "off dark", "auto dark"], "by day E switches the lamps on, off, and back to automatic (%s)" % [turns[12.0]])
	check(turns[23.0] == ["lit", "off dark", "on lit", "auto lit"], "at night it switches them off first (%s)" % [turns[23.0]])
	await _tap(KEY_E)
	game._toggle_vehicle()
	await frames(5)
	await _tap(KEY_E)
	var parked: float = (v.body_mesh.get_instance_shader_parameter("look") as Vector4).w
	game._enter_vehicle(v)
	await frames(5)
	check(parked == 0.0 and v.lamp_switch == Vehicle.Lamps.OFF and not game._headlights.visible, "the switch stays as it was while the player is out of the car, and E does nothing on foot")
	v.lamp_switch = Vehicle.Lamps.AUTO
	game.tod.hour = hour
	game.tod.apply()
	var lent: Vehicle = game.traffic.borrow_vehicle("fiesta", Color.WHITE)
	lent.lamp_switch = Vehicle.Lamps.OFF
	game.traffic.return_vehicle(lent)
	var driven: AIDriver = null
	for ai: AIDriver in game.traffic.drivers:
		if ai.vehicle != null and ai.vehicle != v:
			driven = ai
			break
	if driven != null:
		var theirs := driven.vehicle
		driven.leave_wheel()
		theirs.lamp_switch = Vehicle.Lamps.OFF
		driven.take_wheel(theirs)
		check(theirs.lamp_switch == Vehicle.Lamps.AUTO, "drivers of the traffic never drive in the dark")
	check(driven != null and lent.lamp_switch == Vehicle.Lamps.AUTO, "and a car that comes back from the pool is as good as new")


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
	await _tap(KEY_X)
	await frames(240)
	check(absf(side.call()) < 0.5 and absf(rig.pitch - CameraRig.DEFAULT_PITCH) < 0.01, "X puts it back behind the car")
	await _check_camera_distance(rig)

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
	game.args = args.merged({"car": "fiesta"})
	root.add_child(game)
	await frames(60)
	check(game.vehicle != null and game.traffic.drivers.size() > 100 and game.peds.alive > 300, "the city is busy from the start")
	game.hud.show_stats = true
	game._update_hud()
	check(game.hud.tire_stats._rpm > 0 and game.hud.tire_stats._rpm == roundi(game.sounds.own.drivetrain.rpm),
		"the demo shows the revs of the engine one hears, even when the AI drives")
	game.hud.show_stats = false
	var driven := 0.0
	var seconds := 1.0
	while driven < far and seconds < limit:      # there may be a queue at the crossing
		await physics_frame
		seconds += 1.0 / 60.0
		driven += absf(game.vehicle.forward_speed) / 60.0
	check(driven >= far, "in demo mode, the AI drives off (%.0f m in %.0f s)" % [driven, seconds])
	if City.paris != null:
		await _check_end_of_road(game)
	game.queue_free()
	await frames(2)


## Where a motorway ends at the edge of the map, the demo's car turns back. It went off the road like any other once, into the pool, and stood somewhere as a parked car.
func _check_end_of_road(game: Node) -> void:
	var tm: ParisTraffic = game.traffic
	var r := tm.roads
	var end := -1
	for l in r.lanes:
		if r.lane_fast[l] == 1 and r.turns[l].is_empty() and r.lane_length[l] > 60.0:
			end = l
			break
	check(end >= 0, "a motorway ends at the edge of the map")
	if end < 0:
		return
	var v: Vehicle = game.vehicle
	var at := r.place_on(end, r.lane_length[end] - 50.0)
	tm.evict_driver(v)
	game._set_focus(at[0])
	game.chunks.load_now()
	City.paris.sync_street(at[0])
	v.place(at[0] + Vector3.UP * v.ride_height, at[1])
	var ai := tm.chauffeur_here(v)
	var ticks := 0
	while v.controller == ai and ticks < 60 * 30:
		await physics_frame
		ticks += 1
	await frames(30)
	var after := v.controller as ParisDriver
	check(after != null and after != ai and after.pinned and not r.turns[after.lane].is_empty() and tm.cars.has(v), "there the demo's car turns back (after %.0f s)" % (ticks / 60.0))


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
		var c: Color = parking._paint[i]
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
	game.args = {"car": "fiesta"}
	root.add_child(game)
	game.at_once = true
	await frames(30)
	var map := City.paris
	var p: Player = game.player
	check(p.grounded and absf(p.global_position.y - map.ground_height(p.global_position.x, p.global_position.z)) < 0.3, "the player stands on the ground (%.1f m above the sea)" % (p.global_position.y + 28.0))
	var street := map.street_name(p.global_position)
	check(street.contains("Notre-Dame") or street == "Rue de la Cité", "on the square before Notre-Dame (%s)" % street)
	check(map.street_name(Vector3(0.0, 0.0, 405.0)) == "Boulevard Saint-Germain" and map.street_name(Vector3(12000.0, 0.0, 0.0)) == "", "streets have their names")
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
		await _check_siren_in_paris(game)
		game._toggle_vehicle()
		await frames(20)
		check(game.vehicle == null and p.grounded, "the player gets out")

	await _check_boarding_a_bus(game, "sc10", 9.0)
	await _check_boarding_a_bus(game, "pr180", 13.0)
	_check_ladder_starts(game.traffic)

	# A minute of traffic, with more buses than usual. Where cars start is random: one round brings 1 to 12 buses, too few to judge them
	# in one run out of ten. So every other car makes room for a new one until there are enough.
	# Half of them have a joint.
	game.traffic.bus_share = 0.5
	game.traffic.long_share = 0.5
	for round_ in 12:
		var jointed: int = game.traffic.drivers.filter(func(d: AIDriver) -> bool: return d.rear != null).size()
		if jointed >= 3 and game.traffic.drivers.filter(func(d: AIDriver) -> bool: return d.over > 0.0).size() >= 8:
			break
		_bring_buses(game.traffic, jointed < 3)
	var buses := {}
	var long := {}
	var adrift := 0
	var touching := {}
	var astray := 0
	var held := 0
	var let_go := 0
	var wrecked: int = game.traffic.give_ups.size()
	var fastest := 0.0
	var off_road := 0
	var faults: RefCounted = load("res://tests/road_faults.gd").new()
	for i in 60 * 40:
		await physics_frame
		faults.watch(game.traffic, i)
		if i % 60 == 0:
			var sum := 0.0
			for d: AIDriver in game.traffic.drivers:
				sum += d.speed
				if absf(d.pos.y - map.ground_height(d.pos.x, d.pos.z)) > 1.5:
					off_road += 1
				if d.over > 0.0:
					buses[d.id] = true
					# It holds a junction until its tail is out of it.
					for j in d.clearing:
						held += 1
						var c: TrafficManager.Crossing = game.traffic._crossings.get(j.key)
						if c == null or not c.holders.any(func(h: Array) -> bool: return h[0] == d):
							let_go += 1
					var roads: ParisRoads = game.traffic.roads
					if (roads.bus_reach if d.rear == null else roads.long_reach)[(d as ParisDriver).lane] <= 0.0:
						astray += 1
					if d.rear != null:
						long[d.id] = true
						var front := d.vehicle.on_road() if d.vehicle != null else d.rail_transform()
						if absf(d.rear.axle.y - map.ground_height(d.rear.axle.x, d.rear.axle.z)) > 0.6 \
								or absf((front * Vector3(0.0, 0.0, d.rear.joint)).distance_to(d.rear.axle) - d.rear.reach) > 0.4:
							adrift += 1
					for u: AIDriver in game.traffic.drivers:
						if u != d and d.pos.distance_squared_to(u.pos) < 900.0 and absf(d.pos.y - u.pos.y) < 2.5 and _touch(d, u):
							touching["%d and %d (%s, %s)" % [mini(d.id, u.id), maxi(d.id, u.id), d.kind, u.kind]] = d.pos
			fastest = maxf(fastest, sum / game.traffic.drivers.size())
	check(fastest > 2.5, "traffic flows (on average up to %.0f km/h)" % (fastest * 3.6))
	check(faults.entered > 60 and faults.at_red <= 1 and faults.clashes <= 2, "nobody drives past a red light or into others (%s; %s)" % [faults.told(), faults.pairs])
	check(off_road == 0, "on the roads and bridges (%d cars above or below them)" % off_road)
	check(game.traffic.give_ups.size() - wrecked <= 2, "and hardly any driver gets stuck (%s)" % [game.traffic.give_ups.slice(wrecked)])
	check(buses.size() >= 8 and astray <= 3, "buses are on their way (%d), where they fit (%d times elsewhere)" % [buses.size(), astray])
	check(touching.size() <= 2, "they touch hardly anything (%s)" % [touching])
	check(long.size() >= 3 and adrift == 0, "the rear part of an articulated bus stays on its joint and on the road (%d buses, %d times elsewhere)" % [long.size(), adrift])
	await _check_patches(game.traffic)
	check(held > 0 and let_go == 0, "and keep a junction until their tail is out (%d times, %d too early)" % [held, let_go])
	game.traffic.bus_share = ParisTraffic.BUSES
	game.traffic.long_share = ParisTraffic.LONG
	await _check_far_side(game)
	await _check_ground_in_memory(game, map)
	await _check_city_map(game, KEY_ESCAPE)
	game.queue_free()
	await frames(2)
	check(City.paris == null, "afterwards the other city is back")
	var released: WeakRef = weakref(map)
	map = null
	check(released.get_ref() == null, "unloading Paris releases its terrain and plan")


## The junction ahead of a siren is kept free: whoever comes from another street waits, whatever the lights show, and nobody steps onto a crosswalk.
func _check_siren_in_paris(game: Node) -> void:
	var tm: ParisTraffic = game.traffic
	var r := tm.roads
	var v: Vehicle = game.vehicle
	var home := v.global_transform
	var lane := -1
	for l in r.lanes_near(v.global_position, 150.0):
		if r.node_lights[r.arm_node[r.lane_to[l]]] == ParisRoads.LIGHTS and r.length_of(l) > 45.0:
			lane = l
			break
	check(lane >= 0, "a street with lights at its end is near")
	if lane < 0:
		return
	var place := r.place_on(lane, r.length_of(lane) - 30.0)
	_clear_street(tm, place[0])      # or somebody who had no time to stop pushes it along, and then it does not stand still
	v.place(place[0] + Vector3.UP * v.ride_height, place[1])
	await frames(12)
	var quiet := tm.siren == null and tm._kept_free.is_empty()
	v.on_call = true
	await frames(12)
	var own := r.lane_to[lane]
	var node := r.arm_node[own]
	var waiting := 0
	var others := 0
	var crossing := 0
	for arm in r.arm_node.size():
		if r.arm_node[arm] != node:
			continue
		var w := ParisDriver.Way.new()
		w.key = Vector2i(node, 0)
		w.arm_in = arm
		others += int(arm != own)
		waiting += int(arm != own and tm.holds(w))
		if arm == own:
			check(not tm.holds(w), "whoever is ahead of the siren may drive on past red lights")
		crossing += int(tm.can_cross(arm))
	check(quiet and others > 0 and waiting == others and crossing == 0, "the junction ahead of a siren is kept free (%d of %d streets wait, %d crosswalks open)" % [waiting, others, crossing])
	# Where it is needed, life goes on around it.
	tm.siren_still = TrafficManager.SIREN_WAITS
	await frames(2)
	check(tm._kept_free.is_empty(), "but not when it has stood there for %.0f s" % TrafficManager.SIREN_WAITS)
	v.on_call = false
	await frames(2)
	check(tm.siren == null, "and all is as before without it")
	v.place(home.origin, -home.basis.z)
	await frames(30)


## Half the cars make room for new ones. The other buses would fill the few streets where one with a joint gets through: as long as there are too few of those (`jointed`), they make room as well.
func _bring_buses(traffic: ParisTraffic, jointed: bool) -> void:
	traffic.long_share = 1.0 if jointed else 0.5
	for i in range(traffic.drivers.size() - 1, -1, -2):
		var d: AIDriver = traffic.drivers[i]
		if d.vehicle == null and d.rear == null and (d.over == 0.0 or jointed):
			traffic._remove_driver(d, i)
	traffic.prefill()
	traffic.long_share = 0.5


## On rails and near, each part of an articulated bus has a dark patch of its own on the road, which moves with it and goes when it leaves.
func _check_patches(traffic: ParisTraffic) -> void:
	# There are only a few of them. Now and then all are so close to the player that they have bodies, or all have left, and other buses fill the streets where one would fit: then wait, and bring new ones.
	var on_rails := []
	for i in 12:
		on_rails = traffic.drivers.filter(func(d: AIDriver) -> bool: return d.rear != null and d.vehicle == null)
		if not on_rails.is_empty():
			break
		_bring_buses(traffic, true)
		await frames(60)
	if on_rails.is_empty():
		check(false, "an articulated bus is on rails somewhere")
		return
	var bus: AIDriver = on_rails[0]
	var g := traffic.car_grounds
	traffic._show_on_rails(bus, bus.fleet.distant)
	var before := g.size()
	traffic._show_on_rails(bus, bus.fleet.detail)
	var near := g.size()
	var astray := 0.0
	for part: Array in [[bus.id, bus.rail_transform()], [TrafficManager.REAR + bus.id, bus.rear.middle_place()]]:
		var k := g._get_slot(part[0]) * 16
		astray = maxf(astray, Vector3(g._buf[k + 3], g._buf[k + 7], g._buf[k + 11]).distance_to((part[1] as Transform3D).origin))
	traffic._show_on_rails(bus, bus.fleet.distant)
	check(near == before + 2 and astray < 0.01 and g.size() == before, "a dark patch lies under both its parts and leaves with it (%d, %d, %d, %.2f m off)" % [before, near, g.size(), astray])


## Whether any part of one vehicle is where any part of the other is.
func _touch(d: AIDriver, u: AIDriver) -> bool:
	for a: RoadUser in [d, d.rear]:
		for b: RoadUser in [u, u.rear]:
			if a != null and b != null and TrafficManager._boxes_overlap(a.pos, a.fwd, a.half_length - 0.1, a.half_width - 0.05,
					b.pos, b.fwd, b.half_length - 0.1, b.half_width - 0.05):
				return true
	return false


## The ladder truck is as long as a bus for the traffic, but it is drawn like any car: it must start only where a bus can go on.
func _check_ladder_starts(traffic: ParisTraffic) -> void:
	var share := traffic.bus_share
	traffic.bus_share = 0.0
	for i in range(traffic.drivers.size() - 1, -1, -1):
		if traffic.drivers[i].vehicle == null:
			traffic._remove_driver(traffic.drivers[i], i)
	var only := PackedFloat32Array()
	for kind: String in VehicleFactory.KINDS:
		only.append(1.0 if kind == "berliet770" or not only.is_empty() and only[-1] > 0.0 else 0.0)
	for profile: String in CarDistribution.PROFILE_MULT:
		CarDistribution._tables[profile + ":traffic"] = only
	for i in 40:
		traffic._try_spawn(true)
	CarDistribution._tables.clear()
	traffic.bus_share = share
	var trucks := traffic.drivers.filter(func(d: AIDriver) -> bool: return d.kind == "berliet770")
	var roads := traffic.roads
	var lost := trucks.filter(func(d: ParisDriver) -> bool: return roads.bus_reach[roads.turn_from[d.pending[0].turn]] < ParisDriver.BUS_FAR)
	check(trucks.size() >= 5 and lost.is_empty(), "the ladder truck starts where a bus fits (%d of them, %d elsewhere)" % [trucks.size(), lost.size()])
	for d: AIDriver in trucks:
		traffic._remove_driver(d, traffic.drivers.find(d))
	traffic.prefill()


## In at the front of a bus and out again on the pavement's side, where its door is.
func _check_boarding_a_bus(game: Node, kind: String, view: float) -> void:
	var traffic: ParisTraffic = game.traffic
	var p: Player = game.player
	var before := p.global_position
	var place := _place_for_a_bus(traffic, before)
	check(not place.is_empty(), "there is room for a bus with nothing parked at its door")
	if place.is_empty():
		return
	var at: Vector3 = place[1]
	var way: Vector3 = place[2]
	p.teleport(at + Vector3.UP * 0.5)
	await frames(10)
	_clear_street(traffic, at)
	var v := traffic._acquire_vehicle(traffic.fleet_of(kind), VehicleFactory.default_color(kind))
	v.place(at + Vector3.UP * v.ride_height, Vector3(way.x, 0.0, way.z).normalized())
	p.teleport(v.global_transform * Vector3(2.0, -0.3, -4.5))
	await frames(20)
	game._toggle_vehicle()
	check(game.vehicle == v and game.sounds.own.sound_set == "bus", "the player takes the wheel of a bus (%s)" % kind)
	await frames(90)
	var away: float = game.rig.camera.global_position.distance_to(v.global_position)
	check(away > view, "the camera has it all in view (%.1f m away)" % away)
	game._toggle_vehicle()
	await frames(20)
	var out := v.global_transform.affine_inverse() * p.global_position
	check(game.vehicle == null and p.grounded and out.x > 1.4 and out.z < -3.0, "and gets out at the front door (%.1f, %.1f)" % [out.x, out.z])
	traffic._release_vehicle(v)
	p.teleport(before)
	await frames(10)


## A wide street near `before` with no parking space at a bus's front door, because one gets into the nearest vehicle: lane, place and direction.
func _place_for_a_bus(traffic: ParisTraffic, before: Vector3) -> Array:
	var parked := PackedVector3Array()
	for q in traffic.roads.spaces:
		if q.distance_squared_to(before) < 450.0 * 450.0:
			parked.append(q)
	var at := Vector3.INF
	var way := Vector3.ZERO
	var lane := -1
	for l in traffic.roads.lanes_near(before, 400.0):
		if traffic.roads.bus_reach[l] < ParisDriver.BUS_FAR or traffic.roads.length_of(l) <= 45.0:
			continue
		var spot := traffic.roads.place_on(l, 25.0)
		if spot[0].distance_squared_to(before) >= at.distance_squared_to(before):
			continue
		var door: Vector3 = spot[0] + spot[1] * 4.5 + spot[1].cross(Vector3.UP) * 2.0
		var free := true
		for q in parked:
			if q.distance_squared_to(door) < 5.0 * 5.0:
				free = false
				break
		if free:
			at = spot[0]
			way = spot[1]
			lane = l
	return [lane, at, way] if at.is_finite() else []


## Streets, bridges, stairs and landmarks all over Paris: the player jumps from one to the next.
func _test_paris_places() -> void:
	var game: Node = load("res://scenes/main.tscn").instantiate()
	game.args = {"car": "fiesta"}
	root.add_child(game)
	await frames(30)
	await _check_eastern_routes(game)
	await _check_southern_routes(game)
	await _check_northern_routes(game)
	await _check_montmartre(game)
	await _check_far_east(game)
	await _check_far_south(game)
	await _check_far_west(game)
	await _check_far_north(game)
	await _check_farther_east(game)
	await _check_farther_south(game)
	await _check_woods(game)
	await _check_monuments(game)
	await _check_under_bridges(game)
	await _check_passage(game)
	await _check_island(game)
	await _check_louvre_passages(game)
	await _check_arches(game)
	await _check_below_the_street(game)
	await _check_palaces(game)
	await _check_holodeck(game)
	await _check_one_of_a_kind(game)
	await _check_zoo_in_game(game)
	await _check_fire_stations(game)
	await _check_waiting_place(game)
	await _check_lights_in_a_row(game)
	await _check_etoile(game)
	await _check_whole_way(game)
	await _check_poster(game)
	await _check_run_over(game)
	await _check_metro(game)
	game.queue_free()
	await frames(2)


## One runs into the hoardings of ParisPosters and cannot slip behind them, and their posters hang there.
func _check_poster(game: Node) -> void:
	for h: Dictionary in ParisPosters.HOARDINGS:
		var line: Array = h["line"]
		var before := ParisPosters.on_face(h, 1, 1.0) * Vector3(0.0, 0.0, 3.0)
		await _visit(game, Vector2(before.x, before.z))
		var space := root.world_3d.direct_space_state
		var missed := []
		for f in line.size() - 1:
			var length := Vector2(line[f].x - line[f + 1].x, line[f].z - line[f + 1].z).length()
			var parts := maxi(ceili(length / 0.4), 2)
			for i in parts:
				var at := ParisPosters.on_face(h, f, length * (i + 0.5) / parts)
				for y: float in [0.3, 1.6, 3.0]:
					var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(at * Vector3(0.0, y, 0.6), at * Vector3(0.0, y, -0.2), Layers.WORLD))
					if hit.is_empty() or (at.affine_inverse() * (hit["position"] as Vector3)).length() > y + 0.03:
						missed.append([f, i, y])
		check(missed.is_empty(), "the hoarding at %s is solid all along (missed: %s)" % [h["name"], str(missed).left(120)])
		for poster: Array in h["posters"]:
			check(_pictures_in(game.chunks.chunks[City.chunk_of(line[1])]).has(poster[2]), "and its poster is there")


## Line 6 in the whole game: in through a door by the keys, on to the next station by the key for that, out again, and a jump across the city out of a train.
func _check_metro(game: Node) -> void:
	var trains: Trains = game.trains
	var ride: TrainRide = game.ride
	var line := trains.lines[0]
	var station := line.stations.find("Dupleix")
	var s := line.station_at[station]
	var side := signf(line.track(0))
	var stand := line.at(s + 1.9, side * 5.0)
	game.tod.hour = 8.0
	await _visit(game, Vector2(stand.x, stand.z))
	game.player.teleport(stand + Vector3.UP * (RailStation.LEVEL + 0.02))
	await frames(20)
	check(ride.hint().begins_with("Direction Nation"), "on the platform at Dupleix one reads: %s" % ride.hint())
	trains.skip(trains.next_at(line, station, 0)[1] + 3.0)
	await frames(3)
	var way := line.at(s + 1.9, 0.0) - stand
	game.rig.yaw = atan2(-way.x, -way.z)
	Input.action_press("move_forward")
	for i in 90:
		await physics_frame
		if ride.aboard() and absf(ride.at.x) < 0.4:
			break
	Input.action_release("move_forward")
	check(ride.aboard() and ride.train.line.next_station(0, ride.train.t) == station, "and walks into the train")
	if not ride.aboard():
		return
	await frames(10)
	check(game.spawn_vehicle("fiesta") == null and ride.aboard(), "no car can be had in there")
	await game.skip_ahead()
	var next := line.next_station(ride.train.direction, ride.train.t)
	var wait := line.stop(0, next).x - ride.train.t
	check(ride.aboard() and line.stations[next] == "La Motte-Picquet-Grenelle" and wait > 1.0 and wait < 5.0 and game.chunks.chunks.has(City.chunk_of(game.player.global_position)),
		"the key for it takes the train to %s, %.1f s before it stops" % [line.stations[next], wait])
	var off := 0.0
	while ride.train.open < 0.95:
		await physics_frame
		off = maxf(off, ride.frame.origin.distance_to(game.player.global_position))
	check(off < 8.0, "the player stays in it (%.1f m from the middle of the car)" % off)
	ride.at = Vector3(0.0, TrainRide.FLOOR, line.kind.doors[1] + 0.3)
	way = ride.frame.basis.x * Trains.door_side(ride.train, ride.car)
	game.rig.yaw = atan2(-way.x, -way.z)
	Input.action_press("move_forward")
	await frames(60)
	Input.action_release("move_forward")
	await frames(5)
	check(not ride.aboard() and game.player.grounded and ride.hint().begins_with("Direction Nation") and ride.platform.x == next, "one gets off there onto the platform")
	await _check_deep_stations(game)
	# A jump out of a train that runs.
	var train := trains.trains[0]
	trains.skip(line.stop(0, station).y + 12.0 - trains.clock)
	ride._board(train, 1, Trains.frame_of(train, 1), Vector3(0.0, TrainRide.FLOOR, 2.9))
	await frames(5)
	var was: bool = ride.aboard()
	await game.teleport(Vector2(-60.0, 40.0))
	check(was and not ride.aboard() and trains.ridden == null and game.player.is_physics_processing() and absf(game.player.global_position.y - City.ground_height(game.player.global_position.x, game.player.global_position.z)) < 0.5,
		"a jump takes one out of a train and onto the street")


## Where the platforms lie deeper than anybody falls (Game._check_falls), one gets out of a train onto them, and stays there.
func _check_deep_stations(game: Node) -> void:
	var trains: Trains = game.trains
	var ride: TrainRide = game.ride
	for one: Array in [["11", "Arts et Métiers"], ["12", "Concorde"]]:
		var line := RailLine.named(trains.lines, one[0])
		var station := line.stations.find(one[1])
		var above := line.at(line.station_at[station], 0.0)
		await _visit(game, Vector2(above.x, above.z))
		# From the platform, or the line may still be asleep: then the train stays where it was until Trains asks it, up to 40 ticks later, and whether there was time left to get out depended on the number of lines.
		game.player.teleport(line.at(line.station_at[station], line.track(0) * 1.25 + signf(line.track(0)) * 3.0) + Vector3.UP * (RailStation.LEVEL + 0.02))
		await frames(Trains.ASLEEP + 5)
		var train := trains.bring(line, 0, line.stop(0, station).x + 2.0)
		game.passengers.skipped()
		await frames(2)
		ride._board(train, 1, Trains.frame_of(train, 1), Vector3(0.0, TrainRide.FLOOR, line.kind.doors[1] + 0.3))
		await frames(5)
		var was: bool = ride.aboard()
		var way := ride.frame.basis.x * Trains.door_side(ride.train, ride.car)
		game.rig.yaw = atan2(-way.x, -way.z)
		# A train that was asleep opens its doors only when its turn comes (Trains.awake), up to half a second later.
		for i in 120:
			if not ride.aboard() or ride.train.open > 0.99:
				break
			await physics_frame
		Input.action_press("move_forward")
		for i in 120:
			if not ride.aboard():
				break
			await physics_frame
		Input.action_release("move_forward")
		await frames(10)
		var at: Vector3 = game.player.global_position
		check(was and not ride.aboard() and at.y < -6.0 and game.player.grounded and absf(at.y - above.y - RailStation.LEVEL) < 0.1, "one gets out of a train of line %s deep below %s and stays there (%s)" % [line.name, one[1], at])


## A telephone booth stops who drives slowly. Who drives fast takes it along and goes on, and it stands again once nobody can see it.
func _check_run_over(game: Node) -> void:
	var booths: PhoneBooths = game.booths
	var i := PhoneBooths.around(Vector3(PhoneBooths.FILM.x, 0.0, PhoneBooths.FILM.y), 0.05)[0]
	var at := PhoneBooths.stand_of(i)
	var beside := at * Vector3(-14.0, 0.0, -14.0)
	await _visit(game, Vector2(beside.x, beside.z))
	check(booths._drawn.has(i) and booths._solid.has(i), "the booth of the film is there")
	check(booths._hole.visible and booths._hole.global_position.distance_to(at.origin) < 0.01, "with the bullet hole in its pane")
	var traffic: TrafficManager = game.traffic
	var cars := traffic.target_count
	traffic.target_count = 0
	_clear_street(traffic, at.origin)
	var v := VehicleFactory.create("fiesta", VehicleFactory.default_color("fiesta"))
	game.add_child(v)
	traffic.keep_vehicle(v)
	for speed: float in [4.0, 15.0]:
		var start := at * Vector3(-5.0, 0.0, 7.5)
		var way := ((at.origin - start) * Vector3(1.0, 0.0, 1.0)).normalized()
		start.y = City.ground_height(start.x, start.z) + v.ride_height + 0.05
		v.place(start, way)
		v.handbrake = false
		v.sleeping = false
		v.linear_velocity = way * speed
		var before := 0.0
		var after := 0.0
		var top := 0.0
		var hit := -1
		for k in 150:
			await physics_frame
			if hit < 0 and booths.broken.has(i):
				hit = k
			if hit < 0:
				before = v.linear_velocity.length()
			else:
				top = maxf(top, booths._loose[booths.broken[i]]["body"].to_global(Vector3.UP * 1.2).y - at.origin.y)
				if k == hit + 15:
					after = v.linear_velocity.length()
		var past := (v.global_position - at.origin).dot(way)
		if speed < 5.0:
			check(hit < 0 and past < -1.5 and past > -4.0, "a car at walking pace stops at a telephone booth (%.1f m before it)" % -past)
			continue
		check(hit >= 0 and after > before * 0.7 and past > 5.0, "a car at %.0f m/s knocks it over and goes on at %.0f m/s (%.0f m)" % [before, after, past])
		if hit < 0:
			continue
		var wreck: RigidBody3D = booths._loose[booths.broken[i]]["body"]
		check(wreck.visible and wreck.global_position.distance_to(at.origin) > 3.0 and top < 4.0, "the booth tumbles along (%.0f m, up to %.1f m high)" % [wreck.global_position.distance_to(at.origin), top])
		check(not booths._solid.has(i) and not booths._drawn.has(i) and booths._feet.size() == 1 and not booths._hole.visible, "and leaves nothing but its foot")
		check(game.sounds.played.any(func(s: String) -> bool: return s.begins_with("shatter")), "its panes are heard to burst")
	traffic.cars.erase(v)
	v.queue_free()
	traffic.target_count = cars
	await _visit(game, Vector2(at.origin.x + 500.0, at.origin.z + 200.0))
	check(booths.broken.is_empty() and booths._feet.size() == 0, "once the player is far away it stands again")


## The posters that a chunk shows.
func _pictures_in(ch: CityChunk) -> PackedStringArray:
	var out := PackedStringArray()
	for b: Array in ch.detail.batches if ch.detail != null else []:
		var material := (b[0] as MultiMesh).mesh.surface_get_material(0) as ShaderMaterial
		if material != null and material.shader.resource_path.ends_with("poster.gdshader"):
			out.append((material.get_shader_parameter("picture") as Texture2D).resource_path)
	return out


## At a red light a driver stops short of the line where others would not get past, and drives on when it turns green. Boulevard Macdonald was jammed without that.
func _check_waiting_place(game: Node) -> void:
	await _visit(game, Vector2(3205, -4765))
	var traffic: ParisTraffic = game.traffic
	var r := traffic.roads
	var lane := -1
	for l in r.lanes_near(game.player.global_position, 60.0):
		if r.lane_back[l] > 5.0 and r.node_lights[r.arm_node[r.lane_to[l]]] == ParisRoads.LIGHTS and (lane < 0 or r.lane_back[l] < r.lane_back[lane]):
			lane = l
	check(lane >= 0, "a lane on Boulevard Macdonald ends in the way of others")
	if lane < 0:
		return
	var end := r.lane_points[r.lane_at[lane + 1] - 1]
	var n := r.arm_node[r.lane_to[lane]]
	var phase := r.arm_phase[r.lane_to[lane]]
	var cars := traffic.target_count
	traffic.target_count = 0
	_clear_street(traffic, end)
	for k in int(ParisRoads.CYCLE):
		if r.red_for(n, phase, traffic.time) >= 8.0:
			break
		traffic.time += 1.0
	var ai := traffic._new_driver("fiesta", VehicleFactory.default_color("fiesta")) as ParisDriver
	ai.start_on(traffic, lane, 0.0)
	traffic._put_on_road(ai)
	await frames(6 * 60)
	var short := Vector2(ai.pos.x - end.x, ai.pos.z - end.z).length() - ai.half_length
	check(absf(ai.speed) < 0.3 and absf(short - r.lane_back[lane] - ParisDriver.STOP_BEFORE) < 0.8, "a driver waits there %.1f m before the line, not at it (%.1f m)" % [r.lane_back[lane] + ParisDriver.STOP_BEFORE, short])
	var first := ai.pending[0]
	var eye := traffic.camera
	traffic.camera = null      # nobody looks
	check(ai._jammed == 0.0, "the wait at a red light does not count as a jam (%.1f s)" % ai._jammed)
	ai.wait_time = ParisDriver.IN_THE_WAY + 1.0      # whoever had waited for so long used to vanish as soon as they got green
	# Cars from further away would drive into the junction and stand in its way.
	var drives := func() -> bool:
		_clear_street(traffic, end, ai)
		return ai.gave_up or first.entered and ai.speed > 2.0
	var t: float = await _until(drives, 40.0)
	check(t < 40.0 and not ai.gave_up and traffic.drivers.has(ai), "and drives on when the light turns green (after %.0f s%s)" % [t, ", gave up: " + ai.give_up_reason if ai.gave_up else ""])
	# Behind a full way out it does: around a roundabout everybody can wait for each other.
	var stuck := traffic._new_driver("fiesta", VehicleFactory.default_color("fiesta")) as ParisDriver
	stuck.start_on(traffic, lane, r.length_of(lane) - r.lane_back[lane] - ParisDriver.STOP_BEFORE - stuck.half_length)
	traffic._put_on_road(stuck)
	stuck.speed = 0.0
	stuck.target_speed = 0.0
	var full := RoadUser.new()
	full.pos = traffic._way_out_dir(stuck.pending[0])[0]
	traffic._grid_update(full)
	while r.light(n, phase, traffic.time) != ParisRoads.GREEN:
		traffic.time += 1.0
	stuck._jammed = ParisDriver.IN_THE_WAY - 1.0
	t = await _until(func() -> bool: return not traffic.drivers.has(stuck), 4.0)
	check(t > 0.5 and t < 4.0 and stuck.give_up_reason == "in the way", "whoever can't go on although the light is green makes room in the end, if nobody looks (after %.1f s)" % t)
	traffic._grid_remove(full)
	traffic.camera = eye
	traffic.target_count = cars


## Behind some junctions the next light follows after 2 m, and nobody can stop in between. Who would find it red waits before the first one, although that is green. Where the two never fit,
## a driver asks for both junctions at once. The second place is where the game starts: cars drove past the red light into each other there until 2026-12-29.
func _check_lights_in_a_row(game: Node) -> void:
	var traffic: ParisTraffic = game.traffic
	var r := traffic.roads
	var cars := traffic.target_count
	for place: Array in [[Vector2(422, -1086), true], [Vector2(75, 137), false]]:
		var at: Vector2 = place[0]
		await _visit(game, at + Vector2(65, 65))
		var turn := -1
		var near := 15.0
		for l in r.lanes_near(Vector3(at.x, game.player.global_position.y, at.y), 60.0):
			var there := r.lane_points[r.lane_at[l]]
			var d := Vector2(there.x, there.z).distance_to(at)
			if r.lane_length[l] > 4.0 or d > near or r.lane_inner[l] == 1 or r.node_lights[r.arm_node[r.lane_to[l]]] != ParisRoads.LIGHTS or r.node_lights[r.arm_node[r.lane_from[l]]] != ParisRoads.LIGHTS:
				continue
			for t in r.turn_to.size():
				if r.turn_to[t] == l and r.in_step(t) == place[1] and r.length_of(r.turn_from[t]) > 40.0:
					turn = t
					near = d
		check(turn >= 0, "two lights follow each other closely (%s)" % City.paris.street_name(Vector3(at.x, 0.0, at.y)))
		if turn < 0:
			continue
		traffic.target_count = 0
		var from := r.turn_from[turn]
		var arms := [r.lane_to[from], r.lane_to[r.turn_to[turn]]]
		var shows := func(k: int, time: float) -> int: return r.light(r.arm_node[arms[k]], r.arm_phase[arms[k]], time)
		var end := r.lane_points[r.lane_at[from + 1] - 1]
		var both := 0
		var wrong: Array[String] = []
		var seconds := [0.0] if place[1] else [0.0, 23.0]
		if place[1]:
			# It gets to the first light after 3 s and to the second after 5.4 s. When is one green and the other red by then?
			while seconds[0] < ParisRoads.CYCLE and (shows.call(0, seconds[0] + 3.4) != ParisRoads.GREEN or shows.call(1, seconds[0] + 4.8) != ParisRoads.RED):
				seconds[0] += 0.5
			check(seconds[0] < ParisRoads.CYCLE, "the first stays green for longer than the second")
		for second: float in seconds:
			_clear_street(traffic, end)
			var ai: ParisDriver = null
			for attempt in 200:
				ai = traffic._new_driver("fiesta", VehicleFactory.default_color("fiesta")) as ParisDriver
				ai.start_on(traffic, from, r.length_of(from) - 30.0)
				if (ai.pending[0] as ParisDriver.Way).turn == turn:
					break
			traffic._put_on_road(ai)
			traffic.time = floorf(traffic.time / ParisRoads.CYCLE + 1.0) * ParisRoads.CYCLE + second
			var first := ai.pending[0]
			var last := ai.pending[1]
			var asked := [false]
			var through := func() -> bool:
				asked[0] = asked[0] or first.entered and last.granted and ai.pending[0] == first
				return last.entered
			var t: float = await _until(through, 60.0)
			both += int(asked[0])
			if t >= 60.0 or place[1] and shows.call(1, traffic.time) == ParisRoads.RED:
				wrong.append("%.1f s: %s" % [second, "never" if t >= 60.0 else "at red"])
		if place[1]:
			check(wrong.is_empty(), "a driver who would find the second one red waits before the first, and gets past both in the end (%s)" % [wrong])
		else:
			check(both == 2 and wrong.is_empty(), "a driver who always would asks for both junctions at once (%d of 2 times, %s)" % [both, wrong])
		_clear_street(traffic, end)
	traffic.target_count = cars


## The trucks stand in their bays, and one can drive them out through the open gate, which nobody blocks.
func _check_fire_stations(game: Node) -> void:
	var traffic: ParisTraffic = game.traffic
	var parking := traffic.parking
	var cars := traffic.target_count
	traffic.target_count = 0
	for station: Dictionary in FireStations.STATIONS:
		var trucks: Array = station.trucks
		var near: Vector3 = station.clear[0][0]
		await _visit(game, Vector2(near.x, near.z))
		parking.fill()
		var there: Array = traffic.roads.bays.keys().filter(func(i: int) -> bool: return parking._shown.has(i) and parking._kind[i] == traffic.roads.bays[i] and trucks.any(func(truck: Array) -> bool: return parking._ensure_place(i).origin.distance_to(truck[1]) < 1.0))
		check(there.size() == trucks.size() and there.size() > 0, "%s: %d trucks stand in the garage" % [station.name, there.size()])
		check(there.all(func(i: int) -> bool: return parking._ensure_place(i).basis.y.y > 0.998), "all of them level")
		for gate: Array in station.clear:
			check(parking._shown.all(func(i: int) -> bool: return traffic.roads.bays.has(i) or parking._ensure_place(i).origin.distance_to(gate[0]) >= gate[1] - 0.5), "nobody parks before the gate at %s" % gate[0])
		for truck: Array in trucks:
			var bad := _drive_out(game, truck, station.way)
			check(bad.is_empty(), "a %s gets out from the bay at %s (%s)" % [truck[0], truck[1], ", ".join(bad.slice(0, 3)) if bad else "nothing in its way"])
	traffic.target_count = cars


## Steers a truck along `way` like a driver, or 14 m straight out if there is none. Returns what goes wrong: places where it touches something, and steps in the ground.
func _drive_out(game: Node, truck: Array, way: Array) -> PackedStringArray:
	var bad := PackedStringArray()
	var space: PhysicsDirectSpaceState3D = game.player.get_world_3d().direct_space_state
	var spec: Dictionary = VehicleFactory.preset_of(truck[0])
	var box := BoxShape3D.new()
	box.size = Vector3(spec.width + 0.1, 1.6, spec.length + 0.1)
	var room := PhysicsShapeQueryParameters3D.new()
	room.shape = box
	room.collision_mask = Layers.WORLD
	# The ladder reaches further ahead than the cab, 3 m up: under the lintel of the gate, and clear of the house across the street.
	var above: PhysicsShapeQueryParameters3D = null
	if truck[0] == "berliet770":
		var ladder := BoxShape3D.new()
		ladder.size = Vector3(1.05, 0.65, 9.0)
		above = PhysicsShapeQueryParameters3D.new()
		above.shape = ladder
		above.collision_mask = Layers.WORLD
	var ahead: Vector2 = truck[2].normalized()
	var start := Vector2(truck[1].x, truck[1].z)
	var points: Array = [start, start + ahead * 8.0] + way if way else [start, start + ahead * 14.0]
	var line := Curve2D.new()
	for p: Vector2 in points:
		line.add_point(p)
	const STEP := 0.25
	var rear: Vector2 = start - ahead * spec.wheelbase * 0.5
	var before := City.ground_height(start.x, start.y)
	for n in int(line.get_baked_length() * 1.5 / STEP):
		var middle: Vector2 = rear + ahead * spec.wheelbase * 0.5
		var at := line.get_closest_offset(middle)
		if at > line.get_baked_length() - 0.5:
			return bad
		var goal := line.sample_baked(minf(at + 3.0, line.get_baked_length())) - rear
		# The circle through the rear axle that leads to the goal, no tighter than the front wheels allow.
		var bend := clampf(2.0 * ahead.cross(goal) / goal.length_squared(), -tan(deg_to_rad(spec.steer * 0.9)) / spec.wheelbase, tan(deg_to_rad(spec.steer * 0.9)) / spec.wheelbase)
		ahead = ahead.rotated(bend * STEP)
		rear += ahead * STEP
		var body: Vector2 = rear + ahead * (spec.wheelbase * 0.5 - spec.body_z)
		var ground := City.ground_height(body.x, body.y)
		if absf(ground - before) > 0.17:                # a curb is lower
			bad.append("a step of %.2f m at %s" % [ground - before, body])
		before = ground
		var p := Vector3(body.x, ground + 1.3, body.y)
		room.transform = Transform3D(Basis.IDENTITY, p).looking_at(p + Vector3(ahead.x, 0.0, ahead.y))
		if space.intersect_shape(room, 1):
			bad.append("too narrow at %s" % body)
		if above != null:
			above.transform = Transform3D(room.transform.basis, Vector3(body.x + ahead.x * 0.46, ground + 2.97, body.y + ahead.y * 0.46))
			if space.intersect_shape(above, 1):
				bad.append("the ladder touches something at %s" % body)
	bad.append("never arrives")
	return bad


## Around the Arc de Triomphe a junction follows every 30 m. Until 2026-12-28 cars only looked at the next one once they had left the last, too late to stop, and each kept a whole junction for itself until it was out.
func _check_etoile(game: Node) -> void:
	await _visit(game, Vector2(ETOILE.x, ETOILE.z + 100.0))
	var traffic: ParisTraffic = game.traffic
	var r := traffic.roads
	var cars := traffic.target_count
	traffic.target_count = 0
	_clear_street(traffic, ETOILE)
	_clear_street(traffic, ETOILE + Vector3(0.0, 0.0, 100.0))
	# All of them, however far away: this takes 10 s, and who comes along meanwhile holds the junction by right.
	for i in range(traffic.drivers.size() - 1, -1, -1):
		traffic._remove_driver(traffic.drivers[i], i)
	# Somebody comes in from an avenue, and the outer lane of the circle leads past there.
	var ring := _lanes_around(r)
	var comes := -1          # the turn from the avenue...
	var passes := -1         # ...and the one along the circle, which it crosses or joins
	for t in r.turn_from.size():
		if ring.has(r.turn_to[t]) and not ring.has(r.turn_from[t]):
			for i in range(r.against_at[t], r.against_at[t + 1]):
				var other := r.against[i]
				if ring.has(r.turn_from[other]) and r.turn_to[other] == r.turn_to[t] and r.turn_kind[other] == ParisRoads.STRAIGHT:
					comes = t
					passes = other
		if comes >= 0:
			break
	check(comes >= 0, "an avenue leads into the circle")
	if comes < 0:
		return
	var there := traffic._new_driver("fiesta", VehicleFactory.default_color("fiesta")) as ParisDriver
	while there.pending.is_empty() or there.pending[0].turn != comes:
		there = traffic._new_driver("fiesta", VehicleFactory.default_color("fiesta")) as ParisDriver
		there.start_on(traffic, r.turn_from[comes], 0.0)
	traffic.claim_inside(there.pending[0], there)
	there.pending[0].entered = true
	var stop := r.lane_points[r.lane_at[r.turn_from[passes] + 1] - 1]
	# One who goes around starts before the junction before that one.
	var before := -1
	for t in r.turn_from.size():
		if r.turn_to[t] == r.turn_from[passes] and ring.has(r.turn_from[t]) and r.turn_kind[t] == ParisRoads.STRAIGHT:
			before = r.turn_from[t]
	var ai := traffic._new_driver("fiesta", VehicleFactory.default_color("fiesta")) as ParisDriver
	while ai.pending.size() < 2 or ai.pending[0].arm_out != r.lane_from[r.turn_from[passes]] or ai.pending[1].turn != passes:
		ai = traffic._new_driver("fiesta", VehicleFactory.default_color("fiesta")) as ParisDriver
		ai.start_on(traffic, before, 0.0)
	traffic._put_on_road(ai)
	var next := ai.pending[1]
	for k in 8 * 60:
		traffic.claim_inside(there.pending[0], there)      # it takes its time
		await physics_frame
	var short := Vector2(ai.pos.x - stop.x, ai.pos.z - stop.z).length() - ai.half_length
	check(absf(ai.speed) < 0.3 and not next.entered and short > 0.0 and short < 3.0, "a driver on the circle stops for somebody at the next junction right behind the last (%.1f m before it)" % short)
	# As soon as the other one is past the place where their ways meet, the way is free, although the other is still on the junction.
	var meet := r.clear_of(comes, passes)
	var out := Vector3(meet.z, 0.0, meet.w)
	there.pos = Vector3(meet.x, there.pos.y, meet.y) + out * (there.half_length - 0.5)
	check(not traffic.request(next, ai), "nobody drives into a car that is still in the way")
	there.pos += out * 1.5
	# Both drive into the same lane. If somebody stands there so that only one more fits in, the second one would have to stop on the junction.
	var way_out := traffic._way_out_dir(next)
	var last := RoadUser.new()
	last.pos = way_out[0] + way_out[1] * 9.0
	traffic._grid_update(last)
	check(not traffic._exit_blocked(next, ai) and not traffic.request(next, ai), "nor onto a junction where the last place behind it is for somebody else")
	traffic._grid_remove(last)
	check(traffic.request(next, ai), "but right behind it, without waiting until it has left the junction")
	traffic.release(there.pending[0].key, there)
	var t: float = await _until(func() -> bool: return next.entered and ai.speed > 2.0, 10.0)
	check(t < 10.0, "and drives on (after %.1f s)" % t)
	traffic.target_count = cars


## Six junctions lie a few metres apart at the end of Rue Liard. Drivers who went from one to the next stood nose to nose in the middle until 2026-12-28: now they
## wait before the first until the whole way across is free.
func _check_whole_way(game: Node) -> void:
	await _visit(game, Vector2(-300, 3700))
	var traffic: ParisTraffic = game.traffic
	var r := traffic.roads
	var cars := traffic.target_count
	traffic.target_count = 0
	traffic.clear()                 # Nobody else may stand at the lights.
	var ai: ParisDriver
	var last := 0                   # Of the junctions the driver has to cross at once.
	for l in r.lanes_near(game.player.global_position, 90.0):
		if r.lane_inner[l] == 1 or r.length_of(l) < 25.0 or r.node_lights[r.arm_node[r.lane_to[l]]] != ParisRoads.LIGHTS \
				or not Array(r.turns[l]).any(func(t: int) -> bool: return r.lane_inner[r.turn_to[t]] == 1):
			continue
		for k in 8:
			var d := traffic._new_driver("fiesta", VehicleFactory.default_color("fiesta")) as ParisDriver
			d.start_on(traffic, l, r.length_of(l) - 12.0)
			while r.lane_inner[d.lane] == 1 and not d._ends:
				d._plan_segment()
			last = 0
			while last + 1 < d.pending.size() and d.pending[last + 1].inner:
				last += 1
			if last > 0 and r.turn_free[d.pending[last].turn] == 0:
				ai = d
				break
		if ai != null:
			break
	check(ai != null, "a lane near Rue Liard leads to junctions with no room in between")
	if ai == null:
		traffic.target_count = cars
		return
	traffic._put_on_road(ai)
	var way := ai.pending.slice(0, last + 1)
	var full := RoadUser.new()
	full.pos = traffic._way_out_dir(way[last])[0]
	traffic._grid_update(full)
	var turn_green := func() -> void:
		for k in int(ParisRoads.CYCLE) * 2:
			if r.light(way[0].key.x, r.arm_phase[way[0].arm_in], traffic.time) == ParisRoads.RED:
				break
			traffic.time += 1.0
		while r.light(way[0].key.x, r.arm_phase[way[0].arm_in], traffic.time) != ParisRoads.GREEN:
			traffic.time += 1.0
	turn_green.call()
	var t: float = await _until(func() -> bool: return absf(ai.speed) < 0.1 and ai._flat(ai.path[way[0].stop]) < ai.half_length + 2.0, 20.0)
	turn_green.call()
	var went: float = await _until(func() -> bool: return way[0].granted, 4.0)
	check(t < 20.0 and went == INF, "a driver with green waits before %d junctions in a row while the way out of the last is full (stood after %.1f s, set off after %.1f s)" % [way.size(), t, went])
	traffic._grid_remove(full)
	turn_green.call()
	var all := func() -> bool: return way.all(func(w: ParisDriver.Way) -> bool: return w.granted)
	t = await _until(func() -> bool: return way[0].granted or ai.gave_up, 20.0)
	check(t < 20.0 and all.call(), "and gets all of them at once when it is free (after %.1f s)" % t)
	var stood := [0]
	t = await _until(func() -> bool:
		var now: ParisDriver.Way = ai.pending[0]
		var for_people := now.entered and traffic.arm_blocked(now.arm_out, ai.path[now.leave], ai._bulk())
		stood[0] += int(way[0].entered and absf(ai.speed) < 0.3 and not for_people)
		return ai.gave_up or not ai.pending.has(way[last]), 60.0)
	check(t < 60.0 and not ai.gave_up and stood[0] < 60, "without a stop in the middle, unless for people (across after %.1f s, stood for %.1f s)" % [t, stood[0] / 60.0])
	var kept := 0
	for w: ParisDriver.Way in way:
		var c: TrafficManager.Crossing = traffic._crossings.get(w.key)
		if c != null:
			kept += int(c.holders.any(func(h: Array) -> bool: return h[0] == ai and h[1] == w))
	check(kept == 0, "and leaves them to the others (%d still held)" % kept)
	traffic.target_count = cars


## The animals come with the player, and the city elsewhere does without them (_check_zoo_animals looks at them more closely).
func _check_zoo_in_game(game: Node) -> void:
	await _visit(game, Vector2(5180.0, 2478.0))
	var until := Time.get_ticks_msec() + 60000         # the ticks run faster than the worker
	while not game.zoo.ready() and Time.get_ticks_msec() < until:
		await physics_frame
	check(game.zoo.ready(), "the zoo has its animals when the player walks around in it")
	# One cannot run through an elephant: it has a body when the player is next to it.
	for a: ZooAnimals.Animal in game.zoo.animals:
		if a.kind.name == "elephant":
			var side := Vector2(cos(a.yaw), -sin(a.yaw))
			if a.yard.room_at(a.at.x + side.x * 5.0, a.at.y + side.y * 5.0) < 0.5:
				side = -side
			var from := a.at + side * 5.0
			await _visit(game, from)
			game.rig.yaw = atan2(from.x - a.at.x, from.y - a.at.y)
			Input.action_press("move_forward")
			await frames(240)
			Input.action_release("move_forward")
			var p: Vector3 = game.player.global_position
			var way := Vector2(-sin(a.yaw), -cos(a.yaw)) * (a.kind.long - a.kind.wide)
			var gap := Geometry2D.get_closest_point_to_segment(Vector2(p.x, p.z), a.at - way, a.at + way).distance_to(Vector2(p.x, p.z))
			check(a.body >= 0 and gap > a.kind.wide * 0.9 and Vector2(p.x, p.z).distance_to(from) > 2.0, "somebody who runs into an elephant stops beside it (%.1f m from its middle)" % gap)
			break
	await _visit(game, Vector2(5395.0, 1500.0))
	check(not game.zoo.ready(), "and they are gone when the player is")


## The Mustang stands between the two loading bays. Follow its right turn all the way to rue Louis Girard.
func _check_canal_yard(game: Node, stands: Transform3D) -> void:
	var p := stands.origin
	check(Vector2(p.x, p.z).distance_to(Vector2(2430, -5383)) < 0.1 and -stands.basis.z.dot(Vector3.LEFT) > 0.999,
		"the Mustang faces the flats from its spot on the cobbles")
	var space: PhysicsDirectSpaceState3D = game.player.get_world_3d().direct_space_state
	var eye := Vector3(2431, 16.65, -5383)
	for end: Vector3 in [Vector3(2406, 16.65, -5383), Vector3(2426, 16.65, -5391), Vector3(2431, 16.65, -5372)]:
		check(not space.intersect_ray(PhysicsRayQueryParameters3D.create(eye, end, Layers.WORLD)).is_empty(),
			"solid wall of the yard towards %s" % end)
	check(space.intersect_ray(PhysicsRayQueryParameters3D.create(eye, Vector3(2431, 16.65, -5394), Layers.WORLD)).is_empty(),
		"one can walk through the open workshop door")
	var bad := _drive_out(game, ["mustang_marginal", p, Vector2.LEFT], [Vector2(2417, -5383), Vector2(2412, -5388),
		Vector2(2412, -5408), Vector2(2412, -5425)])
	check(bad.is_empty(), "the Mustang can turn right and leave the yard (%s)" % ", ".join(bad.slice(0, 3)))


## A car of ONE_OF_A_KIND stands at its address, clear of the lanes and of its neighbours, and does not come back once it is taken.
func _check_one_of_a_kind(game: Node) -> void:
	var parking: ParisParking = game.traffic.parking
	for one: Array in ParisParking.ONE_OF_A_KIND:
		var kind: String = one[0]
		var at: Vector3 = one[1]
		var beside := Vector2(at.x, at.z) + (Vector2(0, 3) if kind == "mustang_marginal" else Vector2.ZERO)
		await _visit(game, beside)
		parking.fill()
		var found := []
		for i: int in parking._shown:
			if parking._kind[i] == kind:
				found.append(i)
		check(found.size() == 1 and parking.one_of_a_kind.has(found[0]), "one %s is parked at its address (%d)" % [kind, found.size()])
		if found.size() != 1:
			continue
		var i: int = found[0]
		var stands: Transform3D = parking._ensure_place(i)
		var away := Vector2(stands.origin.x - at.x, stands.origin.z - at.z).length()
		check(away < ParisParking.AROUND, "%.0f m from its door, in %s" % [away, City.paris.street_name(stands.origin)])
		if one == ParisParking.ONE_OF_A_KIND[0]:
			var van := Vector2(stands.origin.x, stands.origin.z)
			check(van.distance_to(Vector2(-189.0, -2028.0)) < 6.0 and City.paris.street_name(stands.origin) == "Rue du Faubourg Montmartre"
					and ParisDistricts.at(stands.origin) == 9, "the SOS van parks outside 17 rue du Faubourg-Montmartre in the 9e")
		if kind == "mustang_marginal":
			_check_canal_yard(game, stands)
		var close := parking._shown.filter(func(k: int) -> bool: return k != i and (parking._ensure_place(k) as Transform3D).origin.distance_to(stands.origin) < 4.4)
		check(close.is_empty(), "with room before and behind it (%s)" % [close])
		await _visit(game, Vector2(stands.origin.x, stands.origin.z) + Vector2(stands.basis.x.x, stands.basis.x.z) * -2.0)
		await frames(30)
		check(parking._real.has(i) and parking._real[i].preset == kind, "close by it is a real car")
		if parking._real.has(i):
			if kind == "trafic_sos":
				var body := parking._copy_place(i)
				var gap := 0.0
				for wheel: Vector3 in parking._real[i].wheel_mounts:
					var contact := body * wheel
					gap = maxf(gap, absf(contact.y - City.ground_height(contact.x, contact.z)))
				check(gap < 0.03, "the SOS van rests on both sides of the curb (largest gap %.3f m)" % gap)
			parking._let_go(i, parking._real[i])
		await _visit(game, Vector2(at.x + 900.0, at.z))
		await _visit(game, Vector2(at.x, at.z))
		parking.fill()
		check(not parking._shown.any(func(k: int) -> bool: return parking._kind[k] == kind), "and once it is taken, no other stands there")


## What the bake wrote, all over the map, without the game. This grows with the city, and most of it is reading the chunks: do that only once.
## tests/trains_check.gd has all of it.
func _test_trains() -> void:
	await load("res://tests/trains_check.gd").run(self)


## tests/ride_check.gd has all of it.
func _test_riding(stations: bool) -> void:
	await load("res://tests/ride_check.gd").run(self, stations)


## The same for tests/passengers_check.gd.
func _test_passengers() -> void:
	await load("res://tests/passengers_check.gd").run(self)


## The main lines and the Gare de Lyon: tests/terminus_check.gd.
func _test_railway() -> void:
	await load("res://tests/terminus_check.gd").run(self)


## The car on the tracks and in the tunnels: tests/metro_drive.gd.
func _test_metro_drive() -> void:
	await load("res://tests/metro_drive.gd").run(self)


## The stations below the ground: tests/under_check.gd.
func _test_under(line: String) -> void:
	await load("res://tests/under_check.gd").run(self, line)


func _test_paris_map() -> void:
	check(ParisMap.is_current(), "the map is the one that belongs to this code (otherwise: python tools/map_files.py get)")
	var map := ParisMap.open()
	_check_lanes(map)
	_check_parking_places(map.roads)
	_check_lanes_apart(map.roads)
	_check_lane_ends(map.roads)
	_check_free_turns(map.roads)
	_check_stops(map.roads)
	_check_groups(map.roads)
	_check_meets(map.roads)
	_check_curbs_in_lanes(map)
	_check_bus_lanes(map)
	_check_right_turns(map.roads)
	_check_across(map)
	_check_clear_lanes(map)
	_check_paris_lights(map)
	_check_circles(map)
	_check_rond_point(map)
	_check_painted_lanes(map)
	_check_straight_lines(map)
	_check_ways_apart(map.roads)
	var paths := _paths_by_place(map)
	var edges := {}
	var parks := {"trees": 0, "afloat": 0, "in_way": 0, "rails": 0, "barred": []}
	var cafes := {"cafes": 0, "astray": []}
	var reach := {"masts": 0, "in": []}
	var barred := {}
	var marks := {"planks": 0, "wrong": []}
	var booths := {"seen": 0, "bare": 0, "off": [], "lanes": [], "fast": [], "walked": [], "things": [], "walls": []}
	var trains: GDScript = load("res://tests/trains_check.gd")
	var tunnels: Dictionary = trains.tunnels(map)
	var hanging := []
	PhoneBooths.open()
	for k: Vector2i in map._keys:
		var data := ParisMap.read_chunk(k)
		hanging.append_array(trains.hanging(map, k, data, tunnels))
		_look_at_bridge_ends(map, k, data, barred)
		_collect_edges(map, k, data, edges)
		_look_at_parks(map, k, data, paths, parks)
		_look_at_ring(map, k, data, reach)
		_look_at_cafes(k, data, cafes)
		_look_at_marks(map, k, data, marks)
		_look_at_booths(map, k, data, paths, booths)
	_check_bridge_ends(map, barred)
	_check_sheet_edges(map, edges)
	_check_parks(parks)
	_check_ring_closed(map, paths, reach)
	_check_cafes(map, paths, cafes)
	_check_edge(map, marks)
	_check_overview(map)
	_check_streets(map)
	_check_map_names(map)
	_check_hoardings(map, paths)
	_check_metro_stairs(map, paths)
	check(tunnels.size() > 15000 and hanging.is_empty(), "no house hangs down into the métro (%d: %s)" % [hanging.size(), hanging.slice(0, 8)])
	_check_booths(map, booths)
	_check_paths(map)
	_check_collapsed_walls()
	_check_map_fixes(map)
	await _check_ring(map)
	await _check_zoo(map)
	await _check_zoo_animals(map)
	map.close()


## People further away walk on the ground, too, where a path runs straight over uneven ground: they looked at its height at the ends only, and some floated 4 m up.
func _check_feet(world: Node) -> void:
	var peds := ParisPeds.new()
	peds.target_count = 300
	world.add_child(peds)
	var seen := 0
	var off := 0
	var worst := 0.0
	for spot: Vector3 in [Vector3(3250.0, 0.0, -2700.0), Vector3(-300.0, 0.0, -3700.0), Vector3(5600.0, 0.0, -1500.0)]:      # the Buttes-Chaumont, Montmartre, Bagnolet
		peds.clear()
		peds.focus = spot
		peds.prefill()
		for t in 600:
			peds._tick(1.0 / 60.0)
			if t % 60 < 59:
				continue
			for i in peds.state.size():
				if peds.state[i] == PedestrianManager.WALKING and not peds._view.is_near(i):
					var gap := absf(peds.pos[i].y - City.ground_height(peds.pos[i].x, peds.pos[i].z))
					seen += 1
					off += int(gap > 0.4)
					worst = maxf(worst, gap)
	check(seen > 3000 and off < seen / 200, "people further away walk on the ground (%d of %d times more than 40 cm off, %.1f m at most)" % [off, seen, worst])
	peds.free()


## Collapsed or buried buildings whose eaves lie at or below the ground must not erect invisible collision walls,
## yet their roof slab must stay solid in ParisChunks._hits() so walking across them never falls into a void.
func _check_collapsed_walls() -> void:
	var pf := ParisFacades.new()
	var walls := PackedFloat32Array([
		0.0, 10.0, 0.0, 10.0, 10.0, 0.0, 1.0, 0.0,
		10.0, 10.0, 0.0, 10.0, 10.0, 10.0, 1.0, 0.0,
		0.0, 10.0, 10.0, 10.0, 10.0, 10.0, 1.0, 1.0,
	])
	var homes := PackedFloat32Array([
		10.0, 9.5, 3.0, 0.0, 3.0, 0.0, 1.0, 0.0, 1.0, 1.0, 1.0, 0.0,  # buried/collapsed eave
		10.0, 15.0, 3.0, 1.0, 3.0, 0.0, 1.0, 0.0, 1.0, 1.0, 1.0, 0.0,  # normal 5 m wall
	])
	var squares: Array[PackedVector3Array] = [PackedVector3Array()]
	pf.solid(walls, homes, squares, 1, 200.0)
	var flat_all := pf.flat(walls, homes, false, PackedInt32Array(), true)
	var flat_verts: int = (flat_all[Mesh.ARRAY_VERTEX] as PackedVector3Array).size() if not flat_all.is_empty() else 0
	check(squares[0].size() == 6 and flat_verts == 4, "collapsed buildings emit no invisible collision wall or inverted facade (tris=%d, verts=%d)" % [squares[0].size() / 3, flat_verts])
	var chunk_d := {
		"v": PackedVector3Array([
			Vector3(1.0, 9.5, 1.0), Vector3(9.0, 9.5, 1.0), Vector3(9.0, 9.5, 9.0),     # CW-up roof over collapsed home 0
			Vector3(1.0, 15.0, 11.0), Vector3(9.0, 15.0, 11.0), Vector3(9.0, 15.0, 19.0), # CW-up roof over normal home 1
		]),
		"u": PackedVector2Array([Vector2(2, 0), Vector2(2, 0), Vector2(2, 0), Vector2(2, 0), Vector2(2, 0), Vector2(2, 0)]),
		"i": PackedInt32Array([0, 1, 2, 3, 4, 5]),
		"ground": 0,
		"hit": PackedVector3Array(),
		"walls": walls,
		"homes": homes,
	}
	var hit_cells := ParisChunks._hits(chunk_d)
	var total_tris := 0
	for cell in hit_cells:
		total_tris += cell.size() / 3
	# Expect 2 tris (normal home 1 wall) + 1 tri (collapsed home 0 roof floor) = 3 tris (normal home 1 roof skipped).
	check(total_tris == 3, "collapsed building roof becomes solid floor collision without adding normal roofs (tris=%d)" % total_tris)


## Regression checks for terrain craters, hilltop chasms, quay seams, and parked space seating fixed by tools/paris/map_fixes.py.
func _check_map_fixes(map: ParisMap) -> void:
	check(map.ground_height(-8968.0, 2628.0) > 1.0
			and map.ground_height(-6988.0, -3565.0) > 0.5
			and map.ground_height(-7090.0, -3565.0) > 0.5
			and map.ground_height(-428.2, -3893.8) > 55.0
			and map.ground_height(7991.2, 4127.8) > 30.0
			and map.ground_height(-4649.0, 520.0) > 0.0
			and map.ground_height(192.0, -252.0) > 7.5
			and map.ground_height(-745.9, -1484.5) > 5.0
			and map.ground_height(8786.0, 2693.0) > 25.0
			and map.ground_height(8722.0, 3235.0) > 26.0
			and absf(map.ground_height(-7511.5, -4591.0) - map.ground_height(-7508.0, -4591.0)) < 0.65,
		"repaired craters, hilltop chasms, Tremblay gap, Circulaire step, and Pompidou quay hold their ground height")
	var r := map.roads
	var bad_sp := 0
	for i in r.generated_spaces:
		var p := r.spaces[i]
		var gh := map.ground_height(p.x, p.z)
		if absf(p.y - gh) > 0.5 and gh - p.y < 2.5:
			bad_sp += 1
	var bad_bus := 0
	for idx in r.bus_spaces:
		if idx < 0 or idx >= r.generated_spaces:
			bad_bus += 1
	check(bad_sp == 0 and bad_bus == 0, "parked cars sit on the ground and bus-free indices stay in range (off=%d, bad_bus=%d)" % [bad_sp, bad_bus])


## Nobody walks up a wall: `tools/paris/walks.py` leads the footpaths around those of the finished ground. One path in 64 is looked at, sheet by sheet.
func _check_paths(map: ParisMap) -> void:
	var r := map.roads
	var by_sheet := {}
	for l in range(0, r.links.size(), 192):
		var at := Vector2i((r.walk[r.links[l]] / Vector2(1000.0, 800.0)).floor())
		if not by_sheet.has(at):
			by_sheet[at] = []
		by_sheet[at].append(l)
	var seen := 0
	var walls := []
	for at: Vector2i in by_sheet:
		for l: int in by_sheet[at]:
			seen += 1
			var a := r.walk[r.links[l]]
			var b := r.walk[r.links[l + 1]]
			var step := (b - a).normalized() * 0.25
			# How high the ground is every 25 cm, from one place before the path to one behind it: the last five.
			var q := a - step
			var h0 := 0.0
			var h1 := 0.0
			var h2 := 0.0
			var h3 := 0.0
			var h4 := 0.0
			for i in floori(a.distance_to(b) / 0.25) + 3:
				h0 = h1
				h1 = h2
				h2 = h3
				h3 = h4
				h4 = map.ground_height(q.x, q.y)
				q += step
				# A slope goes on rising, a wall does not.
				if i >= 4 and absf(h3 - h1) > 0.6 and absf(h4 - h0) < absf(h3 - h1) * 1.4:
					walls.append((q - step * 3.0).round())
					break
	check(seen > 10000 and walls.size() < 4, "nobody walks up a wall (%d of %d footpaths lead over one: %s)" % [walls.size(), seen, str(walls).left(200)])


## The hoardings of ParisPosters stand where a table says. After a bake the sidewalk may lie higher or lower there, or somebody may drive or walk through them.
func _check_hoardings(map: ParisMap, near: Dictionary) -> void:
	var r := map.roads
	for h: Dictionary in ParisPosters.HOARDINGS:
		var who: String = h["name"]
		var line: Array = h["line"]
		var off := 0.0
		var lanes := INF
		var turns := INF
		var walked := 0
		for f in line.size() - 1:
			var a: Vector3 = line[f]
			var b: Vector3 = line[f + 1]
			for i in 9:
				var p := a.lerp(b, i / 8.0)
				off = maxf(off, absf(map.ground_height(p.x, p.z) - p.y))
				walked += int(_on_path(map, near, Vector2(p.x, p.z), 0.6))
			for l in r.lanes_near(a, 20.0):
				lanes = minf(lanes, _gap_between(r.lane_points, r.lane_at[l], r.lane_at[l + 1], a, b))
			for t in r.turn_from.size():
				if r.turn_points[r.turn_at[t]].distance_squared_to(a) < 3600.0:
					turns = minf(turns, _gap_between(r.turn_points, r.turn_at[t], r.turn_at[t + 1], a, b))
		check(off < 0.03, "the hoarding at %s stands on the sidewalk (off by %.3f m)" % [who, off])
		check(lanes < 20.0 and lanes > 2.5 and turns > 2.5, "nobody drives into it (a lane at %.1f m, a turn at %.1f m)" % [lanes, turns])
		check(walked == 0, "and nobody walks into it (%d places)" % walked)
		var data := ParisMap.read_chunk(City.chunk_of(line[1]))
		var corner := Vector3(City.chunk_of(line[1]).x, 0.0, City.chunk_of(line[1]).y) * City.CHUNK
		for end: Vector3 in [line[0], line[-1]]:
			var gap := _wall_beside(data, end - corner)
			check(gap < 0.05, "its end touches a house (%.2f m)" % gap)
		for poster: Array in h["posters"]:
			var length := Vector2(line[poster[0]].x, line[poster[0]].z).distance_to(Vector2(line[poster[0] + 1].x, line[poster[0] + 1].z))
			var half := ParisPosters.PICTURE.x * 0.5 + ParisPosters.FRAME
			check(poster[1] > half and poster[1] < length - half and ParisPosters.FOOT + ParisPosters.PICTURE.y + ParisPosters.FRAME < ParisPosters.HEIGHT, "its poster fits on it")
			var picture := load(poster[2]) as Texture2D
			var size := picture.get_size() if picture != null else Vector2.ONE
			check(picture != null and absf(size.x / size.y / (ParisPosters.PICTURE.x / ParisPosters.PICTURE.y) - 1.0) < 0.01, "and its picture has the proportions of the frame (%d × %d)" % [size.x, size.y])


## The telephone booths of a chunk (tools/paris/phones.py). They were placed on the finished map: if that has changed since, some stand in the way or up in the air.
func _look_at_booths(map: ParisMap, k: Vector2i, data: Dictionary, near: Dictionary, found: Dictionary) -> void:
	var here := PackedInt32Array()
	for j in 2:
		for i in 2:
			here.append_array(PhoneBooths._cells.get(k * 2 + Vector2i(i, j), PackedInt32Array()))
	var trees: PackedFloat32Array = data["trees"]
	var things: PackedFloat32Array = data["things"]
	var origin := Vector3(k.x, 0.0, k.y) * City.CHUNK
	for b in here:
		var at := PhoneBooths.stand_of(b)
		var p := at.origin
		var q := Vector2(p.x, p.z)
		found["seen"] += 1
		var high := -INF
		var low := INF
		for corner: Vector2 in [Vector2(-0.5, -0.5), Vector2(0.5, -0.5), Vector2(-0.5, 0.5), Vector2(0.5, 0.5)]:
			var c := at * Vector3(corner.x, 0.0, corner.y)
			var h := map.ground_height(c.x, c.z) - p.y
			high = maxf(high, h)
			low = minf(low, h)
		if high > PhoneModel.BASE + 0.08 or low < -PhoneModel.DEEP + 0.02:
			found["off"].append([q.round(), snappedf(high, 0.01), snappedf(low, 0.01)])
		for l in map.roads.lanes_near(p, 3.0):
			var gap := _gap_between(map.roads.lane_points, map.roads.lane_at[l], map.roads.lane_at[l + 1], p, p + Vector3(0.01, 0.0, 0.0))
			if gap < 1.9:
				found["lanes"].append([q.round(), snappedf(gap, 0.01)])
				break
		# As beside_fast() in phones.py: nobody gets to the edge of the ring road, a slip road or a motorway on foot. A street above or below such a road is another matter.
		var beside: Array[float] = [INF, INF]
		var lanes := map.roads.lanes_near(p, 25.0)
		if Array(lanes).any(func(l: int) -> bool: return map.roads.lane_fast[l] > 0):
			for l in lanes:
				var kind := int(map.roads.lane_fast[l] > 0)
				for i in range(map.roads.lane_at[l], map.roads.lane_at[l + 1] - 1):
					var on := Geometry3D.get_closest_point_to_segment(p, map.roads.lane_points[i], map.roads.lane_points[i + 1])
					if absf(on.y - p.y) < 2.5:
						beside[kind] = minf(beside[kind], Vector2(on.x, on.z).distance_to(q))
			if beside[1] < minf(beside[0] - 1.0, 25.0):
				found["fast"].append([q.round(), snappedf(beside[1], 0.1)])
		if _on_path(map, near, q, 0.9):
			found["walked"].append(q.round())
		for t in range(0, trees.size(), ParisChunks.TREE):
			var trunk: Vector3 = ParisChunks.tree_at(trees, t, origin)["pos"]
			if Vector2(trunk.x, trunk.z).distance_to(q) < 1.0:
				found["things"].append(["tree", q.round()])
		for t in range(0, things.size(), ParisDetail.THING):
			var what: String = ParisDetail.KINDS[int(things[t])]
			if what in ["lantern", "mast", "candelabra", "signal", "bench", "morris", "kiosk", "books", "wallace"] and Vector2(things[t + 1] + origin.x, things[t + 3] + origin.z).distance_to(q) < 1.0:
				found["things"].append([what, q.round()])
	if not here.is_empty() and posmod(k.x + k.y, 7) == 0:      # this takes long
		for b in here:
			found["bare"] += 1
			var gap := _wall_beside(data, PhoneBooths.place_of(b) - origin)
			if gap < 0.9:
				found["walls"].append([PhoneBooths.place_of(b).round(), snappedf(gap, 0.01)])


func _check_booths(map: ParisMap, found: Dictionary) -> void:
	var n := PhoneBooths.count()
	check(n > 3000 and n < InstanceBatch.DENSE_LIMIT and found["seen"] == n, "%d telephone booths, all of them on the map (%d)" % [n, found["seen"]])
	check(found["off"].is_empty(), "their feet stand on the ground (wrong: %s)" % str(found["off"]).left(200))
	check(found["lanes"].is_empty(), "nobody drives into one (wrong: %s)" % str(found["lanes"]).left(200))
	check(found["fast"].is_empty(), "none stands beside the ring road, a slip road or a motorway, where nobody can walk (%d wrong: %s)" % [found["fast"].size(), str(found["fast"]).left(200)])
	check(found["walked"].is_empty(), "nobody walks into one (wrong: %s)" % str(found["walked"]).left(200))
	check(found["things"].is_empty(), "no tree, lamp or bench stands in one (wrong: %s)" % str(found["things"]).left(200))
	check(found["bare"] > 300 and found["walls"].is_empty(), "and none is in a house (%d looked at, wrong: %s)" % [found["bare"], str(found["walls"]).left(200)])
	var close := 0
	for i in n:
		close += int(PhoneBooths.around(PhoneBooths.place_of(i), 1.2).size() > 1)
	check(close == 0, "no two stand in each other (%d)" % close)
	var parked := 0
	for i in map.roads.spaces.size():
		var s := map.roads.spaces[i]
		for b in PhoneBooths.around(s, 1.3) if PhoneBooths._cells.has(PhoneBooths._cell(s.x, s.z)) else PackedInt32Array():
			parked += 1
	check(parked == 0, "and no car is parked in one (%d)" % parked)
	var walled := []
	for box in RailRoom.boxes(RailBed.lines()):
		var middle := box.from + box.way * box.long * 0.5
		for b in PhoneBooths.around(Vector3(middle.x, 0.0, middle.y), box.long * 0.5 + box.half + 1.0):
			var p := PhoneBooths.place_of(b)
			if box.has(p.x, p.z, PhoneModel.HALF):
				walled.append(p.round())
	check(walled.is_empty(), "none stands in a métro station or on its stairs (wrong: %s)" % str(walled))
	# Measured in "Le Père Noël est une ordure": between avenue Montaigne and its side lane, 3.7 m along from the corner of the hoarding and 10.55 m out from it.
	var film := PhoneBooths.around(Vector3(PhoneBooths.FILM.x, 0.0, PhoneBooths.FILM.y), 0.05)
	check(film.size() == 1, "the booth of the film stands on avenue Montaigne")
	if film.size() == 1:
		var at := PhoneBooths.stand_of(film[0])
		var line: Array = ParisPosters.HOARDINGS[0]["line"]
		var along: Vector3 = ((line[2] - line[1]) * Vector3(1.0, 0.0, 1.0)).normalized()
		var way: Vector3 = (at.origin - line[2]) * Vector3(1.0, 0.0, 1.0)
		check(absf(way.dot(along) - 3.7) < 0.1 and absf(way.cross(along).length() - 10.55) < 0.1, "in its place before the poster (%.2f m along, %.2f m out)" % [way.dot(along), way.cross(along).length()])
		check(absf(sin(PhoneBooths.places[film[0] * PhoneBooths.NUMBERS + 3] - 0.6556)) < 0.01, "and stands square to the avenue")


## How far it is from p to the nearest house of a chunk, seen from above.
func _wall_beside(data: Dictionary, p: Vector3) -> float:
	var f := ParisFacades.new()
	var best := INF
	for i in data["walls"].size() / ParisFacades.WALL:
		f.read(data["walls"], i, data["homes"])
		best = minf(best, Geometry2D.get_closest_point_to_segment(Vector2(p.x, p.z), Vector2(f.a.x, f.a.z), Vector2(f.b.x, f.b.z)).distance_to(Vector2(p.x, p.z)))
	return best


## The least distance, seen from above, between a line from a to b and the points `from` to `to` of a lane.
func _gap_between(points: PackedVector3Array, from: int, to: int, a: Vector3, b: Vector3) -> float:
	var best := INF
	for i in range(from, to - 1):
		var q := Geometry2D.get_closest_points_between_segments(Vector2(points[i].x, points[i].z), Vector2(points[i + 1].x, points[i + 1].z), Vector2(a.x, a.z), Vector2(b.x, b.z))
		best = minf(best, q[0].distance_to(q[1]))
	return best


## The pictures of the whole city (overview.bin) must show what the sheets show, or they were not made again with the map.
func _check_overview(map: ParisMap) -> void:
	var pictures := ParisMap.overview(map.size)
	var plan := pictures[0]
	var far := pictures[1]
	check(plan != null and plan.get_format() == Image.FORMAT_DXT1 and plan.has_mipmaps() and plan.get_data_size() < int(map.size.x * map.size.y / 5.0),
		"the picture for the minimap comes compressed, with its smaller versions (%.1f MB)" % (plan.get_data_size() / 1e6))
	plan.decompress()
	var sheets := map.sheets()
	var sheet := map._sheet_px
	var places := 0
	var off := 0.0
	var wrong := PackedStringArray()
	for i in range(0, sheets.size(), 11):
		var at := sheets[i]
		var d := ParisMap.read("sheet_%d_%d.bin" % [at.x, at.y])
		var real := Image.create_from_data(sheet.x / ParisMap.PLAN_SCALE, sheet.y / ParisMap.PLAN_SCALE, false, Image.FORMAT_RGB8, d["plan"])
		var street := Image.create_from_data(sheet.x, sheet.y, false, Image.FORMAT_RGH, d["street"])
		var bad := 0
		for y in range(10, sheet.y, 40):
			for x in range(10, sheet.x, 40):
				var m := at * sheet + Vector2i(x, y)
				var a := plan.get_pixelv(m / ParisMap.PLAN_SCALE)
				var b := real.get_pixel(x / ParisMap.PLAN_SCALE, y / ParisMap.PLAN_SCALE)
				var gap := absf(a.r - b.r) + absf(a.g - b.g) + absf(a.b - b.b)
				var mean := Vector2.ZERO
				var first := Vector2i(x, y) / ParisMap.FAR_SCALE * ParisMap.FAR_SCALE
				for k in 16:
					var c := street.get_pixelv(first + Vector2i(k % 4, k / 4))
					mean += Vector2(c.r, c.g) / 16.0
				var f := far.get_pixelv(m / ParisMap.FAR_SCALE)
				places += 1
				off += gap
				if gap > 0.5 or absf(f.r - mean.x) > 0.08 or absf(f.g - mean.y) > 0.01:
					bad += 1
		if bad > 0:
			wrong.append("%d places on sheet %d_%d" % [bad, at.x, at.y])
	check(wrong.is_empty() and off / places < 0.03, "and overview.bin shows the city of the sheets (%d places, colours off by %.1f of 765; %s)" % [places, 255.0 * off / places, ", ".join(wrong)])


## The planks that the bake puts at the edge of the map must be just the triangles that holodeck.bin says, or the game leaves out others.
func _look_at_marks(map: ParisMap, key: Vector2i, chunk: Dictionary, marks: Dictionary) -> void:
	if not map.edge.cuts.has(key):
		return
	var cut: Vector4i = map.edge.cuts[key]
	var v: PackedVector3Array = chunk["v"]
	var u: PackedVector2Array = chunk["u"]
	var index: PackedInt32Array = chunk["i"]
	var hit: PackedVector3Array = chunk["hit"]
	var facing := PackedInt32Array()
	for side in map.edge.sides_in[key]:
		facing.append(map.edge.facing[side])
	for t in range(maxi(cut.x - 1, 0), mini(cut.x + cut.y + 1, index.size() / 3)):
		var plank := true
		for k in 3:
			plank = plank and roundi(u[index[t * 3 + k]].y) == 3 and _on_the_marks(facing, v[index[t * 3 + k]])
		if plank != (t >= cut.x and t < cut.x + cut.y):
			marks["wrong"].append("triangle %d of %s" % [t, key])
	for t in range(maxi(cut.z - 1, 0), mini(cut.z + cut.w + 1, hit.size() / 3)):
		var wall := minf(minf(hit[t * 3].y, hit[t * 3 + 1].y), hit[t * 3 + 2].y) < -4.5
		for k in 3:
			wall = wall and _on_the_marks(facing, hit[t * 3 + k])
		if wall != (t >= cut.z and t < cut.z + cut.w):
			marks["wrong"].append("solid triangle %d of %s" % [t, key])
	marks["planks"] += cut.y


func _on_the_marks(facing: PackedInt32Array, p: Vector3) -> bool:
	for way in facing:
		if absf([p.x, City.CHUNK - p.x, p.z, City.CHUNK - p.z][way] - ParisEdge.MARK) < 0.05:
			return true
	return false


## Where the map is open, the floor of the holodeck goes on at the height of the ground, and a fence for the others runs all around.
func _check_edge(map: ParisMap, marks: Dictionary) -> void:
	var edge := map.edge
	var wrong: Array = marks["wrong"]
	check(marks["planks"] > 100000 and wrong.is_empty(), "the planks at the edge of the map can be left out (%d triangles%s)" % [marks["planks"], "" if wrong.is_empty() else ", %d wrong: %s; run tools/paris/holodeck.py" % [wrong.size(), wrong.slice(0, 5)]])
	var ring := {}
	for k: Vector2i in map._keys:
		for dz in range(-1, 2):
			for dx in range(-1, 2):
				if not map.has_chunk(k + Vector2i(dx, dz)):
					ring[k + Vector2i(dx, dz)] = true
	check(ring.size() == edge.squares.size() and ring.has_all(edge.squares.keys()), "the holodeck surrounds the map (%d squares)" % ring.size())
	var steps := PackedStringArray()
	var gaps := PackedStringArray()
	var open := 0
	for k: Vector2i in edge.sides_in:
		var sides: PackedInt32Array = edge.sides_in[k]
		for side in sides:
			var rim := edge.rim_of(side)
			var free := edge.open_of(side)
			for i in range(1, ParisEdge.SAMPLES - 1):
				if free[i] and free[i - 1] and free[i + 1]:
					var p := edge.place(side, i * ParisEdge.FINE, -0.3, false) + Vector3(k.x, 0.0, k.y) * City.CHUNK
					if rim[i] < ParisMap.river_level(p.x, p.z) + 0.2:      # a pond
						continue
					open += 1
					if absf(map.ground_height(p.x, p.z) - rim[i]) > 0.45:
						steps.append("%.0f, %.0f" % [p.x, p.z])
		var closed := PackedVector3Array()
		var fence := PackedVector3Array()
		edge.fences(k, closed, fence)
		var length := 0.0
		for i in range(0, fence.size(), 6):
			length += Vector2(fence[i].x, fence[i].z).distance_to(Vector2(fence[i + 2].x, fence[i + 2].z))
		if absf(length - sides.size() * City.CHUNK) > 0.1:
			gaps.append(str(k))
	# At La Défense the map ends across the bank of a boulevard: that slope is steeper than the floor can follow.
	check(open > 40000 and steps.size() < open / 350, "one steps out onto the holodeck's floor on the level (%d of %d places are not%s)" % [steps.size(), open, "" if steps.is_empty() else ", such as " + "; ".join(steps.slice(0, 5))])
	check(gaps.is_empty(), "a fence all around the map stops everybody but the player %s" % gaps)


## Four meters before and behind the ends of the bridges (from x, z, to x, z), where cars drive on and off.
const BRIDGE_ENDS: Array[Vector4] = [
	Vector4(534.5, 185.6, 542.1, 183.1), Vector4(-5068.6, 885.9, -5074.3, 880.3), Vector4(-249.4, -432.1, -247.6, -439.9), Vector4(-4725.5, 518.6, -4730.8, 512.6),
	Vector4(-967.7, -493.2, -969.6, -485.4), Vector4(1042.3, 457.5, 1050.0, 455.6), Vector4(-918.5, -611.2, -915.6, -618.7), Vector4(75.4, 138.2, 72.8, 145.7),
	Vector4(-76.4, 21.5, -71.9, 14.9), Vector4(826.3, 220.6, 824.3, 228.3), Vector4(181.2, 226.8, 185.6, 220.2), Vector4(222.1, -237.8, 219.3, -230.3),
	Vector4(86.6, 110.5, 83.5, 117.9), Vector4(868.8, 152.1, 872.6, 145.0), Vector4(368.1, -147.4, 373.1, -153.6), Vector4(51.8, -198.4, 54.0, -206.0),
	Vector4(186.7, -146.4, 183.9, -138.9), Vector4(953.1, 500.3, 960.1, 496.2), Vector4(-107.2, 65.4, -102.5, 58.9), Vector4(1475.2, -1818.4, 1482.1, -1822.4),
	Vector4(2767.2, -3910.6, 2772.2, -3904.4), Vector4(2723.8, -3969.6, 2728.1, -3962.8), Vector4(1544.0, 1011.5, 1537.8, 1016.6), Vector4(-6272.2, 2691.7, -6274.6, 2684.1),
	Vector4(-5244.3, 770.7, -5237.5, 775.0), Vector4(-4913.8, 339.7, -4909.0, 346.1), Vector4(-3233.9, -1102.4, -3232.8, -1094.4), Vector4(1460.0, -1813.7, 1455.5, -1807.2),
	Vector4(2181.2, 1780.0, 2175.2, 1785.3), Vector4(-2592.9, -1106.9, -2593.0, -1114.9), Vector4(403.7, 359.0, 406.8, 351.6), Vector4(-1951.1, -946.6, -1953.7, -939.0),
	Vector4(-1880.9, -1087.4, -1884.8, -1080.4), Vector4(-378.7, -207.0, -383.7, -200.7), Vector4(3099.4, 2900.9, 3093.6, 2906.3), Vector4(1480.1, -2551.2, 1485.5, -2545.4),
	Vector4(-5782.3, 1570.5, -5789.0, 1566.1), Vector4(653.2, 33.3, 658.2, 27.1), Vector4(598.3, 120.5, 602.7, 113.8), Vector4(1462.8, -2564.4, 1468.6, -2558.8),
	Vector4(1341.4, -2054.9, 1337.2, -2048.1), Vector4(330.1, -71.4, 333.6, -78.7), Vector4(-3987.4, -684.6, -3992.5, -690.7), Vector4(672.0, 478.4, 668.3, 485.5),
	Vector4(471.7, 202.0, 479.7, 202.5), Vector4(2491.8, 2471.3, 2485.6, 2476.4), Vector4(815.8, 563.5, 823.1, 560.3), Vector4(86.4, -289.5, 89.5, -296.8),
	Vector4(-4213.9, -72.9, -4209.2, -66.4), Vector4(2051.7, 1899.7, 2058.5, 1895.5), Vector4(-2356.8, -1115.8, -2357.5, -1107.8), Vector4(-2590.2, -957.4, -2590.1, -965.4),
	Vector4(1407.9, 1123.3, 1403.9, 1130.2), Vector4(2903.6, 3044.9, 2896.9, 3049.2), Vector4(-319.1, -308.6, -318.4, -316.6), Vector4(-3225.1, -962.2, -3224.2, -954.2),
	Vector4(-3889.6, -576.3, -3883.1, -571.6), Vector4(2630.7, 2361.7, 2636.9, 2356.7), Vector4(738.7, 373.9, 732.7, 379.1), Vector4(1355.8, -2066.4, 1359.2, -2073.7),
	Vector4(428.8, 302.0, 431.3, 294.4), Vector4(1120.8, 418.2, 1128.1, 415.0), Vector4(-2363.9, -976.0, -2363.2, -984.0), Vector4(-5614.3, 1693.3, -5607.0, 1696.5),
	Vector4(-343.6, -271.2, -347.0, -264.0), Vector4(1610.0, -2810.0, 1603.6, -2814.8), Vector4(1489.8, 845.6, 1484.9, 839.3), Vector4(1462.8, 813.2, 1457.3, 807.4),
	Vector4(1628.1, -2794.3, 1622.2, -2799.7), Vector4(-1186.1, -590.0, -1186.4, -582.0), Vector4(-1139.5, -690.0, -1135.6, -697.6), Vector4(-4330.3, -266.5, -4334.5, -273.3),
	Vector4(-4896.1, -5023.3, -4890.5, -5017.7), Vector4(-5741.7, -4465.1, -5736.5, -4459.0), Vector4(4721.1, -4516.0, 4719.5, -4508.1), Vector4(-5833.3, -4605.1, -5829.5, -4598.0),
	Vector4(4718.3, -4469.0, 4718.4, -4461.0), Vector4(-5114.5, -5331.1, -5112.7, -5323.3), Vector4(-5714.3, -4417.2, -5713.8, -4425.2), Vector4(-5914.2, -4730.2, -5918.0, -4737.3),
	Vector4(4087.3, -4606.9, 4084.7, -4599.4), Vector4(-4076.8, -5483.4, -4081.4, -5490.0), Vector4(2850.0, -4614.0, 2854.8, -4620.4), Vector4(2805.0, -4584.0, 2800.4, -4577.4),
	Vector4(4077.7, -4558.7, 4081.7, -4565.6), Vector4(3897.3, 3968.4, 3901.8, 3961.7), Vector4(3800.7, 3907.8, 3797.1, 3914.9), Vector4(3922.2, 3663.9, 3918.3, 3670.9),
	Vector4(4044.8, 3747.3, 4048.6, 3740.3), Vector4(-989.9, 4024.5, -983.8, 4029.7), Vector4(480.0, 3721.8, 488.0, 3721.9), Vector4(4762.5, 4472.2, 4754.5, 4471.8),
	Vector4(4621.2, 4470.0, 4613.8, 4473.1), Vector4(5391.6, 4259.0, 5392.4, 4267.0), Vector4(-1013.5, 4015.6, -1006.4, 4019.2), Vector4(5394.3, 4181.5, 5393.9, 4173.5),
	Vector4(434.0, 3721.8, 442.0, 3721.8), Vector4(-8389.8, -1398.6, -8382.5, -1395.3), Vector4(-8357.0, -1383.8, -8364.2, -1387.1),
	Vector4(-6778.0, -3703.5, -6786.0, -3709.0), Vector4(-6557.4, -3582.6, -6550.2, -3579.0), Vector4(-7452.9, -2621.9, -7447.1, -2616.4), Vector4(-7541.2, -2714.7, -7547.0, -2720.2),
	Vector4(-7391.6, -2561.8, -7398.4, -2566.1), Vector4(-7292.2, -2491.1, -7285.4, -2486.8), Vector4(-8610.4, -1498.3, -8617.8, -1501.4), Vector4(-8425.5, -1413.3, -8418.1, -1410.2),
	Vector4(-9075.7, 1365.4, -9083.6, 1364.4), Vector4(-8879.3, 1396.1, -8871.4, 1397.1), Vector4(-8601.0, 2748.6, -8593.0, 2748.0), Vector4(-8897.3, 2870.3, -8904.6, 2873.6),
	Vector4(-7165.9, 3221.3, -7168.6, 3213.7), Vector4(-7133.6, 3330.6, -7130.9, 3338.2), Vector4(-7069.9, 3507.1, -7072.4, 3499.5), Vector4(-7060.7, 3554.1, -7058.2, 3561.7),
	Vector4(8894.1, 3876.0, 8886.1, 3875.8), Vector4(9085.9, 3885.8, 9093.9, 3886.0),
]


## No curb runs across the roadway where a bridge meets the street. The survey has one at many of them: until 2026-12-26 the Ferrari got stuck at two.
func _check_bridge_ends(map: ParisMap, barred: Dictionary) -> void:
	var steps := []
	for w in BRIDGE_ENDS:
		var way := _along_bridge_end(map, w)
		for k in range(3, way.size()):
			if absf(way[k].y - way[k - 3].y) > 0.1:
				steps.append("%.2f m at (%.0f, %.0f)" % [way[k].y - way[k - 3].y, way[k].x, way[k].z])
				break
	check(steps.is_empty(), "no curb bars the way onto a bridge or off it (%d ends; %s)" % [BRIDGE_ENDS.size(), steps])
	check(barred.is_empty(), "and nothing thin stands across it (%s)" % [barred.keys()])


## The ground there, every 25 cm.
func _along_bridge_end(map: ParisMap, w: Vector4) -> PackedVector3Array:
	var from := Vector2(w.x, w.y)
	var to := Vector2(w.z, w.w)
	var out := PackedVector3Array()
	for k in int(from.distance_to(to) * 4.0) + 1:
		var at := from.move_toward(to, k * 0.25)
		out.append(Vector3(at.x, map.ground_height(at.x, at.y), at.y))
	return out


## The front of a curb without the curb, a few millimetres thick: the heights say nothing about it. Looks for upright faces of the ground 8 cm above it.
func _look_at_bridge_ends(map: ParisMap, key: Vector2i, chunk: Dictionary, barred: Dictionary) -> void:
	var o := Vector3(key.x, 0, key.y) * City.CHUNK
	var here := Rect2(o.x, o.z, City.CHUNK, City.CHUNK).grow(8.0)
	for w in BRIDGE_ENDS:
		if not here.has_point(Vector2(w.x, w.y)) and not here.has_point(Vector2(w.z, w.w)):
			continue
		var way := _along_bridge_end(map, w)
		for k in way.size():
			way[k] += Vector3.UP * 0.08 - o
		var box := AABB(way[0], Vector3.ZERO).expand(way[-1]).grow(0.3)
		var v: PackedVector3Array = chunk["v"]
		var index: PackedInt32Array = chunk["i"]
		for i in range(0, int(chunk["ground"]) * 3, 3):
			var a := v[index[i]]
			var b := v[index[i + 1]]
			var c := v[index[i + 2]]
			if not box.intersects(AABB(a, Vector3.ZERO).expand(b).expand(c).grow(0.01)) or absf((b - a).cross(c - a).normalized().y) > 0.3:
				continue
			for k in way.size() - 1:
				if Geometry3D.segment_intersects_triangle(way[k], way[k + 1], a, b, c) != null:
					barred["(%.0f, %.0f)" % [way[k].x + o.x, way[k].z + o.z]] = true


## The sheets of the map are worked out one by one. Measures the finished ground 5 mm to both sides of every edge between two of them, every
## 25 cm: nothing may stick up there. (Curbs that run almost along an edge would, 5 cm away.) Up to a meter counts as the end of a wall,
## up to two of a curb's height as a curb that ends on the edge (one sheet has its corner a hand's breadth further on).
## (The heights in map.bin say nothing about that: the bake gives both sheets the same row.)
func _check_sheet_edges(map: ParisMap, edges: Dictionary) -> void:
	const WALL := Vector2(-6522.0, 3200.0)                       # a retaining wall in the south-west stands right on the edge, and both sheets have it
	var corner := Vector2i(map.corner)
	var size := Vector2i(map.size)
	var sheet := map._sheet / 2                                  # m
	var places := 0
	var steps := PackedStringArray()
	for across in [0, 1]:                                       # edges at an x, then at a z
		var axis: int = across * 2
		for at in range(corner[across] + sheet[across], corner[across] + size[across], sheet[across]):
			for from in range(corner[1 - across], corner[1 - across] + size[1 - across], int(City.CHUNK)):
				var beyond := Vector2i(at, from) / int(City.CHUNK) if across == 0 else Vector2i(from, at) / int(City.CHUNK)
				if not map.has_chunk(beyond) or not map.has_chunk(beyond - (Vector2i(1, 0) if across == 0 else Vector2i(0, 1))):
					continue                             # the edge of the map
				var near: PackedVector3Array = edges.get(Vector3i(across, at, from), PackedVector3Array())
				var a := _ground_along(near, axis, at - 0.005, from)
				var b := _ground_along(near, axis, at + 0.005, from)
				var a2 := _ground_along(near, axis, at - 0.01, from)
				var b2 := _ground_along(near, axis, at + 0.01, from)
				var run := 0
				var high := 0.0
				for k in a.size() + 1:
					var step := 0.0
					if k < a.size() and not is_nan(a[k]) and not is_nan(b[k]):
						places += 1
						step = absf(a[k] - b[k])
						if step > 0.10 and not is_nan(a2[k]) and not is_nan(b2[k]):        # a bank or a wall that runs along the edge: carried on up to it
							step = minf(step, absf(2.0 * a[k] - a2[k] - 2.0 * b[k] + b2[k]))
					if step > 0.10:
						run += 1
						high = maxf(high, step)
					elif run > 0:
						var there := from + (k - run) * 0.25
						if run > (8 if high <= 0.15 else 4) and (Vector2(at, there) if across == 0 else Vector2(there, at)).distance_to(WALL) > 8.0:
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


## Jump to a place and wait for its ground to load. The clock counts too: without a window 3,000 frames pass in 14 s, and on a busy PC the ground can take longer.
func _visit(game: Node, at: Vector2) -> Vector3:
	var to := Vector3(at.x, City.ground_height(at.x, at.y), at.y)
	game.player.teleport(to)
	var n := 0
	var until := Time.get_ticks_msec() + 60000
	while (n < 3000 or Time.get_ticks_msec() < until) and (n < 60 or game.chunks.pending() > 0 or _settling(game, to)):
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
		if (r.walk[a][walk_axis] < edge) != (r.walk[b][walk_axis] < edge) and r.ways_at[a + 1] - r.ways_at[a] >= 2 and r.ways_at[b + 1] - r.ways_at[b] >= 2:
			paths += 1
	check(paths > 0, "%d footpaths cross the old edge and continue on both sides" % paths)
	var home: int = r.nearest(ParisMap.START_CAR)[0]
	for point in destinations:
		var at := Vector3(point.x, City.ground_height(point.x, point.y), point.y)
		var near := r.nearest(at)
		var beside := Array(range(r.lanes)).filter(func(l: int) -> bool: return r.lane_to[l] == r.lane_to[near[0]])          # one changes lanes
		check(near[2] < 6.0 and beside.any(func(l: int) -> bool: return _can_drive(r, home, l)) and beside.any(func(l: int) -> bool: return _can_drive(r, l, home)),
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
	for bridge: Array in [["Pont Alexandre III", -2360, -1046], ["Pont Neuf", -364, -236], ["Pont Neuf", -285, -376]]:
		check(City.paris.street_name(Vector3(bridge[1], 0, bridge[2])) == bridge[0], "the %s has its own name, not that of the quay below (%s)" % [bridge[0], City.paris.street_name(Vector3(bridge[1], 0, bridge[2]))])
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
	_check_routes(Vector3.AXIS_Z, -3200.0, [Vector2(-3918.3, -3715.6), Vector2(-2231, -3738), Vector2(-1354, -3247),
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
	barred = await _barred(game, [Vector4(1086.0, -3377.0, 1087.1, -3387.8), Vector4(1087.1, -3387.8, 1095.7, -3390.4),
			Vector4(1095.7, -3390.4, 1104.5, -3395.0), Vector4(1087.1, -3387.8, 1085.8, -3392.1),
			Vector4(1085.8, -3392.1, 1094.4, -3394.7), Vector4(1094.4, -3394.7, 1104.5, -3395.0)], 0.9)
	check(barred.is_empty(), "both drive-through lanes of the Total petrol station at 1 rue Pajol are open (barred at %s)" % [barred])
	await _check_landmark_fronts(game, [Vector4(-172.3, -3530, -173.82, -3551.94), Vector4(-971.3, -3297.18, -968.92, -3304.02),
			Vector4(-604.94, -3659.55, -607.76, -3665.20), Vector4(1089.0, -3395.0, 1089.0, -3399.5)])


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


## Passy, Auteuil, the Bois de Boulogne, Porte Maillot, Neuilly, Javel and Issy.
func _check_far_west(game: Node) -> void:
	_check_routes(Vector3.AXIS_X, -4400.0, [Vector2(-4902.1, -409.2), Vector2(-5554.6, 818.0), Vector2(-4639, -2559),
			Vector2(-5210.6, -3089.4), Vector2(-4987.4, 940.9), Vector2(-5581.1, 2323.3)])
	var barred := await _barred(game, [Vector4(-4911.0, 342.5, -4729.5, 517.0)], 2.5)
	barred.append_array(await _barred(game, [Vector4(-5240.0, 771.5, -5071.0, 882.5)], 2.5))
	barred.append_array(await _barred(game, [Vector4(-5786.5, 1569.5, -5610.0, 1694.0)], 2.5))
	check(barred.is_empty(), "Pont de Grenelle, Pont Mirabeau and Pont du Garigliano meet both banks (barred at %s)" % [barred])
	# From each bank to the middle: the underside of the bridge once stood 10 to 30 cm above the road at both ends.
	barred = await _barred(game, [Vector4(-4900.2, 352.9, -4820.2, 429.8), Vector4(-4756.0, 491.5, -4820.2, 429.8)], 5.0, 0.35, 0.10)
	check(barred.is_empty(), "Pont de Grenelle is clear at both landings (barred at %s)" % [barred])
	# Place de Brazzaville, Rue du Colonel Pierre-Avia, Rue du Sablonville and Rue Leblanc.
	barred = []
	for way in [Vector4(-4392.5, 326.5, -4342.0, 360.3), Vector4(-4655.4, 2573.9, -4641.4, 2561.9), Vector4(-4751.5, -2949.5, -4735.5, -2951.7), Vector4(-4820.5, 1750.0, -4806.0, 1769.0)]:
		barred.append_array(await _barred(game, [way], 1.0))
	check(barred.is_empty(), "streets lead between and under the houses (barred at %s)" % [barred])
	await _check_landmark_fronts(game, [Vector4(-4215, -790, -4231.3, -807.8), Vector4(-2350, -1318, -2379.1, -1322.5), Vector4(-2350, -1305, -2297.4, -1309.5),
			Vector4(-1440, -580, -1435.1, -586.1), Vector4(-3215, 95, -3117.1, 165.0), Vector4(-4870, 90, -4903.6, 123.6)])
	await _visit(game, Vector2(-5900, -1800))
	check(City.paris.floor_at(Vector3(-5900, 0, -1800)) == ParisMap.GRASS, "one walks on grass in the Bois de Boulogne")


## Courbevoie, Levallois, Clichy, Saint-Ouen, the northern gates, La Villette and Pantin.
func _check_far_north(game: Node) -> void:
	_check_routes(Vector3.AXIS_Z, -4000.0, [Vector2(-4181, -4368), Vector2(-2845, -5235), Vector2(-1166, -4900), Vector2(-52, -4228),
			Vector2(-83, -4956), Vector2(1117, -4914), Vector2(3045, -4940), Vector2(4542, -4364)])
	var barred := await _barred(game, [Vector4(-5908.6, -4741.2, -5823.6, -4604.0)], 2.5)
	barred.append_array(await _barred(game, [Vector4(-5743.0, -4465.0, -5712.0, -4413.0)], 2.5))
	barred.append_array(await _barred(game, [Vector4(-5112.0, -5328.0, -4888.0, -5015.0)], 1.5))
	check(barred.is_empty(), "Pont de Courbevoie, Pont Maréchal Juin and Pont de Levallois meet both banks (barred at %s)" % [barred])
	await _check_landmark_fronts(game, [Vector4(3140, -4438, 3157.2, -4437.1), Vector4(3130, -4440, 3130.0, -4497.9), Vector4(3450, -3860, 3446.3, -3865.2)])
	# The Seine lies lower beyond the dam at Suresnes.
	await _visit(game, Vector2(-5870, -4668))
	check(game._river.any(func(plane: MeshInstance3D) -> bool: return plane.visible and is_equal_approx(plane.position.y, -4.3)), "the Seine at Neuilly lies lower than in the city")


## The Porte des Lilas, Bagnolet, Montreuil, Charonne, the Nation, the Porte Dorée and the Bois de Vincennes.
func _check_farther_east(game: Node) -> void:
	_check_routes(Vector3.AXIS_X, 3600.0, [Vector2(4622, -2573), Vector2(3849, -1173), Vector2(5375, -1302), Vector2(4921, 75), Vector2(3722, 750),
			Vector2(5280, 1282), Vector2(4502, 2190), Vector2(3973, 2731)])
	await _check_landmark_fronts(game, [Vector4(4611, 2204.7, 4623.2, 2193.2), Vector4(3668, 735, 3668.0, 712.6)])
	await _visit(game, Vector2(5200, 2560))
	check(City.paris.floor_at(Vector3(5200, 0, 2560)) != ParisMap.STONE, "one walks on grass or gravel in the Bois de Vincennes")


## Issy, Vanves, Malakoff, Montrouge, Gentilly, Le Kremlin-Bicêtre, Ivry and Charenton, with the Cité universitaire and the Porte de Choisy.
func _check_farther_south(game: Node) -> void:
	_check_routes(Vector3.AXIS_Z, 3200.0, [Vector2(-5316, 3437), Vector2(-3285, 3735), Vector2(-1881, 3961), Vector2(-600, 3767),
			Vector2(776, 4711), Vector2(1499, 4130), Vector2(3252, 4442), Vector2(5114, 3877)])
	var barred := await _barred(game, [Vector4(3799.0, 3911.0, 3921.0, 3668.0)], 1.5)
	barred.append_array(await _barred(game, [Vector4(3899.5, 3965.0, 4047.0, 3744.0)], 1.5))
	check(barred.is_empty(), "the Pont de Conflans leads over the river, the quay and the motorway (barred at %s)" % [barred])
	barred = await _barred(game, [Vector4(4617.5, 4473.9, 4758.5, 4474.8)], 1.5)
	barred.append_array(await _barred(game, [Vector4(5392.3, 4263.0, 5390.4, 4127.0)], 1.5))
	check(barred.is_empty(), "so do the Pont d'Ivry and the Pont de Charenton over the Seine and the Marne (barred at %s)" % [barred])
	await _check_landmark_fronts(game, [Vector4(-596.9, 3896.3, -603.4, 3915.3), Vector4(-724.6, 4213.7, -729.1, 4231.0), Vector4(-665.5, 3636.0, -665.5, 3656.0),
			Vector4(3070.0, 3557.0, 3070.0, 3541.2)])
	await _visit(game, Vector2(-440, 3540))
	check(City.paris.floor_at(Vector3(-440, 0, 3540)) == ParisMap.GRASS, "one walks on grass in the Parc Montsouris")


## The Bois de Boulogne down to the Seine, with Longchamp, Roland-Garros and the Parc des Princes, and the Bois de Vincennes with its castle and its racecourse.
func _check_woods(game: Node) -> void:
	_check_routes(Vector3.AXIS_X, -6400.0, [Vector2(-7729, -1117), Vector2(-7738, -1890), Vector2(-6696, 1331), Vector2(-6983, -2490)])
	_check_routes(Vector3.AXIS_X, 5600.0, [Vector2(6495, 1133), Vector2(7300, 2383), Vector2(7728, 3089), Vector2(8547, 2919)])
	# The gates of the Château de Vincennes: over the moat, under the tower and into the court.
	var barred := await _barred(game, [Vector4(6637.9, 1146.3, 6629.3, 1211.7), Vector4(6730.8, 1369.7, 6680.2, 1363.0)], 1.0)
	check(barred.is_empty(), "one walks into the Château de Vincennes over its bridges (barred at %s)" % [barred])
	await _check_landmark_fronts(game, [Vector4(6573.7, 1367.4, 6517.5, 1360.5)])
	await _visit(game, Vector2(-7700, -500))
	check(City.paris.floor_at(Vector3(-7700, 0, -500)) == ParisMap.GRASS, "the course of Longchamp is grass")
	await _visit(game, Vector2(-7250, 690))
	var clay := City.paris.floor_at(Vector3(-7224, 0, 725))
	check(clay == ParisMap.GRAVEL, "the courts of Roland-Garros are clay")
	await _visit(game, Vector2(7540, 2700))
	check(City.paris.floor_at(Vector3(7540, 0, 2700)) != ParisMap.STONE, "one walks on grass or gravel around the Plaine Mortemart")


## Monuments and churches between the older pieces of the city, and the open pit of the Halles.
func _check_monuments(game: Node) -> void:
	await _check_landmark_fronts(game, [Vector4(420.0, -650.0, 443.1, -650.0), Vector4(538.9, -1698.1, 529.3, -1699.8), Vector4(-329.6, -1592.4, -327.1, -1598.9),
			Vector4(-1816.0, 1487.6, -1819.4, 1487.7), # Gare Montparnasse, from the station side of the telephone booths
			Vector4(-2870.0, 560.0, -2888.4, 551.8), Vector4(-3570.2, -1167.2, -3569.6, -1159.6), Vector4(1.7, -92.9, -12.0, -96.7),
			Vector4(700.9, 1355.9, 695.7, 1359.9), Vector4(-2074.6, -1803.6, -2081.5, -1801.7), Vector4(-1981.6, -2417.8, -1969.6, -2428.6), Vector4(-1057.6, -2544.7, -1055.2, -2545.5),
			Vector4(623.0, -149.8, 627.6, -144.0)])
	# The floor of the pit lies below the Seine, whose water is a plane under the whole city.
	await _visit(game, Vector2(145.0, -800.0))
	var floor_of_pit := Vector3(85.4, City.ground_height(85.4, -815.0), -815.0)
	game.player.teleport(floor_of_pit + Vector3.UP)
	await frames(60)
	check(floor_of_pit.y < -5.0 and absf(game.player.global_position.y - floor_of_pit.y) < 0.3, "one stands on the floor of the Halles, at %.1f m" % game.player.global_position.y)
	check(not _water_at(game, floor_of_pit) and _water_at(game, Vector3(0.0, 0.0, 200.0)), "the Seine's water leaves out the pit of the Halles, and nothing else")
	# Sunken quays and motorway tunnels in the western reaches are left dry too, without cutting into the Seine beside them.
	game._set_focus(Vector3(-8553.0, 0.0, 2854.0))
	check(not _water_at(game, Vector3(-8553.3, 0.0, 2853.9)) and not _water_at(game, Vector3(-8656.0, 0.0, 2642.0)) and _water_at(game, Vector3(-8630.0, 0.0, 2853.9)), "the sunken quays of Stalingrad and Le Gallo are dry while the Seine beside them stays wet")
	game._set_focus(Vector3(-7900.0, 0.0, 610.0))
	check(not _water_at(game, Vector3(-7900.0, 0.0, 610.0)), "the A13 tunnel in Boulogne stays dry")


## True if the water of the Seine lies above or below a place.
func _water_at(game: Node, at: Vector3) -> bool:
	for plane: MeshInstance3D in game._river:
		var from := plane.global_transform.affine_inverse() * (at + Vector3.UP * 100.0)
		var triangles := plane.mesh.get_faces()
		for i in range(0, triangles.size() if plane.visible else 0, 3):
			if Geometry3D.ray_intersects_triangle(from, Vector3.DOWN, triangles[i], triangles[i + 1], triangles[i + 2]) != null:
				return true
	return false


## The quays pass under the ends of the bridges, where the height to stand on is that of the bridge: there must be a road below, with room for a van.
func _check_under_bridges(game: Node) -> void:
	var r := City.paris.roads
	var groups: Array[PackedVector3Array] = []
	for kind in [[r.lane_at, r.lane_points, false], [r.turn_at, r.turn_points, true]]:
		for l in kind[0].size() - 1:
			if _is_fast(r, l, kind[2]):
				continue                         # _check_ring looks at those
			for i in range(kind[0][l], kind[0][l + 1] - 1):
				var a: Vector3 = kind[1][i]
				var b: Vector3 = kind[1][i + 1]
				for k in 3:
					var p := a.lerp(b, k / 3.0)
					if City.ground_height(p.x, p.z) - p.y < 3.0:
						continue
					var near := groups.filter(func(g: PackedVector3Array) -> bool: return g[0].distance_to(p) < 40.0)
					if near.is_empty():
						groups.append(PackedVector3Array([p]))
					else:
						near[0].append(p)
	var bad := PackedStringArray()
	var places := 0
	for group in groups:
		await _visit(game, Vector2(group[0].x, group[0].z))
		var space: PhysicsDirectSpaceState3D = game.get_world_3d().direct_space_state
		for p in group:
			places += 1
			var road := space.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * 1.5, p + Vector3.DOWN * 1.5, Layers.WORLD))
			if road.is_empty() or absf(road["position"].y - p.y) > 0.3:
				bad.append("no road at %s" % p)
			elif not space.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * 0.4, p + Vector3.UP * 2.6, Layers.WORLD)).is_empty():
				bad.append("no room at %s" % p)
	check(groups.size() >= 5 and bad.is_empty(), "the quays lead under %d bridges (%d places looked at%s)" % [groups.size(), places, "" if bad.is_empty() else ", %d wrong: %s" % [bad.size(), "; ".join(bad.slice(0, 5))]])


## The ways onto the Île aux Cygnes (tools/paris/island.py): the player walks from the alley up to both bridges and back, and down to the low terrace. Until 2027-01-01 the
## alley ended at a wall below either bridge. Somebody real has to walk, because the railings are solid in places where nobody sees them.
func _check_island(game: Node) -> void:
	# Each end has axes of its own there: a place, the direction along it, then points with how far along, how far to the side and how high.
	const ENDS := {
		"up to the Pont de Bir-Hakeim": [Vector2(-4285.065, -150.065), Vector2(0.8411, -0.5409),
				[Vector3(-6.25, 1.8, 4.03), Vector3(-1.2, 2.0, 4.03), Vector3(6.85, 4.0, 7.55), Vector3(9.4, 3.2, 7.55), Vector3(12.6, 1.4, 7.8), Vector3(12.6, 14.0, 7.8)]],
		"up to the Pont de Bir-Hakeim by the other flight": [Vector2(-4285.065, -150.065), Vector2(0.8411, -0.5409),
				[Vector3(-1.67, -4.65, 4.03), Vector3(-1.2, -2.2, 4.03), Vector3(6.85, -0.4, 7.55), Vector3(9.4, -0.2, 7.55), Vector3(12.6, 1.4, 7.8)]],
		"up to the Pont de Grenelle": [Vector2(-4795.0, 384.0), Vector2(-0.6945, 0.7195),
				[Vector3(-7.6, 11.8, 4.25), Vector3(-4.1, 12.5, 3.85), Vector3(-2.9, 12.3, 3.85), Vector3(-1.8, 10.5, 3.85), Vector3(-1.8, 2.9, 6.97), Vector3(0.6, 1.65, 6.97), Vector3(34.9, 1.65, 9.37), Vector3(36.08, 1.65, 9.5), Vector3(36.1, 9.0, 9.5)]],
		"down to the low terrace": [Vector2(-4795.0, 384.0), Vector2(-0.6945, 0.7195),
				[Vector3(-2.9, 12.3, 3.85), Vector3(4.1, 12.8, 3.85), Vector3(10.6, 12.8, 1.35), Vector3(22.6, 12.6, 1.35), Vector3(31.5, 12.0, 1.0)]],
		"down to the low terrace on the other side": [Vector2(-4795.0, 384.0), Vector2(-0.6945, 0.7195),
				[Vector3(-1.8, -9.6, 3.85), Vector3(-2.9, -11.6, 3.85), Vector3(3.9, -11.6, 3.85), Vector3(10.7, -11.6, 1.35), Vector3(22.6, -11.3, 1.35), Vector3(31.5, -10.0, 1.0)]],
	}
	var player: Player = game.player
	var roads: ParisRoads = City.paris.roads
	for name: String in ENDS:
		var o: Vector2 = ENDS[name][0]
		var u := (ENDS[name][1] as Vector2).normalized()
		var side := Vector2(u.y, -u.x)
		var way: Array[Vector3] = []
		for p: Vector3 in ENDS[name][2]:
			var at := o + u * p.x + side * p.y
			way.append(Vector3(at.x, p.z, at.y))
		await _visit(game, Vector2(way[0].x, way[0].z))
		var back := way.duplicate()
		back.reverse()
		for walk: Array[Vector3] in [way, back]:
			player.teleport(walk[0] + Vector3.UP * 0.3)
			await frames(20)
			var wrong := ""
			for i in range(1, walk.size()):
				var goal := walk[i]
				var until := 60 + int(walk[i - 1].distance_to(goal) / 4.0 * 60.0 * 1.3)
				while Vector2(goal.x - player.global_position.x, goal.z - player.global_position.z).length() > 0.25 and until > 0:
					player.guide = goal
					player.guide_speed = 4.0
					await physics_frame
					until -= 1
				if until == 0 or absf(player.global_position.y - goal.y) > 0.6:
					wrong = "%s on the way to %s" % [player.global_position, goal]
					break
			player.guide = Vector3.INF
			await physics_frame
			check(wrong.is_empty(), "one walks %s%s%s" % [name, " and back" if walk == back else "", "" if wrong.is_empty() else ": stuck at " + wrong])
		# The crowd walks there, too, at the right height.
		var at := (way[1] + way[2]) * 0.5
		var near := INF
		for i in range(0, roads.links.size(), 3):
			var a := roads.walk[roads.links[i]]
			var b := roads.walk[roads.links[i + 1]]
			var on := Geometry2D.get_closest_point_to_segment(Vector2(at.x, at.z), a, b)
			near = minf(near, on.distance_to(Vector2(at.x, at.z)))
		check(near < 0.5, "a footpath leads %s (%.1f m)" % [name, near])
		var off := 0.0
		for p in way:
			off = maxf(off, absf(City.ground_height(p.x, p.z) - p.y))
		check(off < 0.6, "the height to stand on is that of the stairs %s (%.2f m off)" % [name, off])


## The four vaulted ways into the square court of the Louvre: one can walk straight through, and nowhere between a front and its vault is there a gap to look out of (until 2026-12-30 the vaults
## began up to 2 m behind the walls). Seen from inside, as the player does: a wall that faces the other way counts as none.
func _check_louvre_passages(game: Node) -> void:
	# From the outer to the inner side of the walls, as `passages` in tools/paris/louvre_doors.py has them.
	const WAYS := {"river": [-558.03, -578.68, -548.59, -605.94], "street": [-501.26, -741.30, -508.87, -719.60], "east": [-450.53, -634.83, -472.48, -642.55], "west": [-607.83, -690.23, -585.39, -682.45]}
	const HALF := 1.95                                         # half of WIDE there
	const RISE := 2.05                                         # from the eye, 9 m up, to where the vault begins (SPRING)
	await _visit(game, Vector2(-520.0, -660.0))
	var space: PhysicsDirectSpaceState3D = game.get_world_3d().direct_space_state
	for key: String in WAYS:
		var w: Array = WAYS[key]
		var a := Vector3(w[0], 9.0, w[1])
		var b := Vector3(w[2], 9.0, w[3])
		var along := (b - a).normalized()
		var side := along.cross(Vector3.UP)
		# Nothing of a famous building is solid but the walls of its plan, so the physics knows no vault: ask the triangles that are drawn.
		var drawn: Array = []
		for n: int in game.around.landmarks_on(a, b):
			var d := ParisMap.read("landmark_%d.bin" % n)
			var v: PackedVector3Array = d["v"]
			var of: PackedInt32Array = d["i"]
			var faces := PackedVector3Array()
			faces.resize(of.size())
			for i in of.size():
				faces[i] = v[of[i]]
			var mesh := TriangleMesh.new()
			if mesh.create_from_faces(faces):
				drawn.append([mesh, d["origin"][0]])
		check(not drawn.is_empty(), "the Louvre is drawn at its passage in the %s" % key)
		var gaps := 0
		var first := ""
		for i in range(0, int(a.distance_to(b) / 0.2) + 1):
			var from := a + along * i * 0.2
			for k in 9:
				var turn := PI * (k + 0.1) / 8.2               # not right along the seam at the top
				var way := side * cos(turn) + Vector3.UP * sin(turn)
				# How far it is to the wall, or to the round vault above it. A gap mostly has another wall some way behind.
				var far := HALF / maxf(absf(cos(turn)), 0.01)
				if far * sin(turn) > RISE:
					far = RISE * sin(turn) + sqrt(HALF * HALF - pow(RISE * cos(turn), 2.0))
				var hit := false
				for one: Array in drawn:
					var found: Dictionary = one[0].intersect_ray(from - one[1], way)
					hit = hit or not found.is_empty() and (found["position"] as Vector3).distance_to(from - one[1]) < far + 0.3
				if not hit:
					gaps += 1
					if first.is_empty():
						first = "%s, %d° up" % [from, rad_to_deg(turn)]
		check(gaps == 0, "the Louvre's passage in the %s has walls and a vault from end to end (%d gaps%s)" % [key, gaps, "" if first.is_empty() else ", the first at " + first])
		var shut := 0
		for x: float in [-1.4, 0.0, 1.4]:
			for y: float in [-1.0, 0.0, 1.5]:
				var off := side * x + Vector3.UP * y
				shut += int(not space.intersect_ray(PhysicsRayQueryParameters3D.create(a - along * 4.0 + off, b + along * 4.0 + off, Layers.WORLD)).is_empty())
		check(shut == 0, "and nothing stands in it (%d of 9 rays stopped)" % shut)


## The Quai de la Gare leads through the left end of the Pont National, between two walls and under a flat ceiling (tools/paris/passages.py), and cars drive there both ways.
## On both sides of the bridge it ended at a painted black arch until 2026-12-29.
func _check_passage(game: Node) -> void:
	const START := Vector3(2887.5, 0.0, 3025.1)
	const ALONG := Vector3(0.583, 0.0, 0.813)
	const ACROSS := Vector3(0.813, 0.0, -0.583)
	const LENGTH := 39.0
	const WIDTH := 17.0
	const CEILING := 9.45
	await _visit(game, Vector2(2890.0, 3012.0))
	var space: PhysicsDirectSpaceState3D = game.get_world_3d().direct_space_state
	var hit := func(from: Vector3, to: Vector3) -> Vector3:
		var found := space.intersect_ray(PhysicsRayQueryParameters3D.create(from, to, Layers.WORLD))
		return Vector3.INF if found.is_empty() else found["position"]
	var shut := 0
	for side: float in [2.6, 5.5, 8.5, 11.0, 13.0]:
		for height: float in [4.4, 5.5, 7.0, 9.0]:
			var a := START + ACROSS * side - ALONG * 6.0 + Vector3.UP * height
			var b := a + ALONG * (LENGTH + (12.0 if side > 6.0 else 6.0))
			shut += int((hit.call(a, b) as Vector3).is_finite()) + int((hit.call(b, a) as Vector3).is_finite())
	check(shut == 0, "one can look through the passage under the Pont National (%d of 40 rays stopped)" % shut)
	var wrong := PackedStringArray()
	for i in range(1, 20):
		var p := START + ALONG * i * 2.0 + ACROSS * WIDTH / 2.0 + Vector3.UP * 7.0
		for way: Vector3 in [ACROSS * 9.5, -ACROSS * 9.5]:
			var wall: Vector3 = hit.call(p, p + way)
			if not wall.is_finite() or absf(wall.distance_to(p) - WIDTH / 2.0) > 0.4:
				wrong.append("no wall beside %s" % p)
		for side: float in [-7.8, -5.0, 0.0, 4.0, 7.2]:
			var q := p + ACROSS * side
			var road: Vector3 = hit.call(q, q + Vector3.DOWN * 5.0)
			if not road.is_finite() or absf(road.y - 4.0) > 0.35:
				wrong.append("no ground at %s" % q)
			var top: Vector3 = hit.call(q, q + Vector3.UP * 3.5)
			if not top.is_finite() or absf(top.y - CEILING) > 0.5:
				wrong.append("no ceiling at %s" % q)
	check(wrong.is_empty(), "it has a floor, two walls and a ceiling (wrong: %s)" % "; ".join(wrong.slice(0, 4)))
	var r := City.paris.roads
	var ways := [0, 0]
	for kind in [[r.lane_at, r.lane_points], [r.turn_at, r.turn_points]]:
		for l in kind[0].size() - 1:
			for i in range(kind[0][l], kind[0][l + 1] - 1):
				var a: Vector3 = kind[1][i] - START
				var b: Vector3 = kind[1][i + 1] - START
				var side := a.dot(ACROSS)
				if a.y < 6.0 and side > 0.0 and side < WIDTH and (a.dot(ALONG) < LENGTH / 2.0) != (b.dot(ALONG) < LENGTH / 2.0):
					ways[int(a.dot(ALONG) < LENGTH / 2.0)] += 1
	check(ways[0] > 0 and ways[1] > 0, "cars drive through it both ways (%d up the river, %d down)" % [ways[1], ways[0]])


## One can look through the arches of the Pont de la Concorde. The survey draws its railing piece by piece, and 78 walls hung from it down to the water until 2026-12-29.
func _check_arches(game: Node) -> void:
	await _visit(game, Vector2(-1924, -1023))
	var space: PhysicsDirectSpaceState3D = game.get_world_3d().direct_space_state
	var along := Vector3(0.444, 0, -0.896)
	var across := along.cross(Vector3.UP) * 35.0
	var open := 0
	for k in 60:
		var p := Vector3(-1924, 1.0, -1023) + along * (k - 30)
		open += int(space.intersect_ray(PhysicsRayQueryParameters3D.create(p - across, p + across, Layers.WORLD)).is_empty()
				and space.intersect_ray(PhysicsRayQueryParameters3D.create(p + across, p - across, Layers.WORLD)).is_empty())
	check(open >= 45, "one can look through the arches of the Pont de la Concorde (%d of 60 rays pass)" % open)


## Down the stairs of the métro to the closed gate, into the sunken court of the Mémorial de la Déportation, and through the gallery of the Billettes into its cloister.
func _check_below_the_street(game: Node) -> void:
	var left := ["Abbesses", "Porte Dauphine", "Tuileries"]
	for e: Dictionary in _metro_stairs():
		var named := left.find_custom(func(n: String) -> bool: return e["name"].begins_with(n))
		if named < 0:
			continue
		left.remove_at(named)
		var from: Vector2 = e["at"] - e["down"] * 2.5
		var street := City.ground_height(from.x, from.y)
		var end := await _climb(game, PackedVector2Array([from, e["at"] + e["down"] * (e["long"] - 0.4)]))
		check(end.y < street - 2.0 and end.y > street - 3.6, "one walks down the stairs of the métro at %s (%.1f m below the street)" % [e["name"], street - end.y])
	var lawn := await _climb(game, PackedVector2Array([Vector2(484.0, 290.4), Vector2(484.7, 292.7), Vector2(488.0, 301.3), Vector2(487.0, 308.0)]))
	check(lawn.distance_to(Vector3(487.0, lawn.y, 308.0)) < 1.5 and lawn.y < City.ground_height(484.0, 290.4) - 4.0, "one walks down into the court of the Mémorial de la Déportation (%s)" % lawn)
	var court := await _climb(game, PackedVector2Array([Vector2(678.8, -405.8), Vector2(683.4, -403.7), Vector2(689.8, -400.8)]))
	check(Vector2(court.x, court.z).distance_to(Vector2(689.8, -400.8)) < 1.5, "one walks into the cloister of the Billettes (%s)" % court)


## The entrances of the métro as their table has them: the middle of the first step, the way down, half their width and their length.
func _metro_stairs() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for line in FileAccess.get_file_as_string("res://tools/paris/metro_entrances.txt").split("\n", false):
		var q := line.split(";")
		if line.begins_with("#") or q.size() < 7:
			continue
		var a := deg_to_rad(q[3].to_float())
		out.append({"name": q[6], "at": Vector2(q[1].to_float() - 652000.0, 6861800.0 - q[2].to_float()), "down": Vector2(cos(a), -sin(a)), "half": q[4].to_float() * 0.5, "long": q[5].to_float()})
	return out


## Whether a line comes nearer than `room` to the stone around a staircase of the métro.
func _crosses(e: Dictionary, p: Vector2, q: Vector2, room: float) -> bool:
	var down: Vector2 = e["down"]
	var box := Rect2(-e["half"], 0.0, e["half"] * 2.0, e["long"]).grow(room)
	for k in ceili(p.distance_to(q) / 0.4) + 1:
		var c := p.move_toward(q, k * 0.4) - (e["at"] as Vector2)
		if box.has_point(Vector2(c.dot(down.orthogonal()), c.dot(down))):
			return true
	return false


## Nobody walks across the opening of the stairs, and nobody drives through their stone.
func _check_metro_stairs(map: ParisMap, near: Dictionary) -> void:
	var stairs := _metro_stairs()
	var walked := []
	var driven := []
	for e in stairs:
		var at: Vector2 = e["at"]
		var down: Vector2 = e["down"]
		for k in 8:
			if _on_path(map, near, at + down * lerpf(0.5, e["long"] - 0.4, k / 7.0), 0.4):
				walked.append([e["name"], at.round()])
				break
	# What is near a staircase, by squares of 16 m: there are a hundred thousand turns, and most of them are far from any.
	var cells := {}
	for i in stairs.size():
		var c := Vector2i((stairs[i]["at"] as Vector2 / 16.0).floor())
		for dy in range(-1, 2):
			for dx in range(-1, 2):
				cells.get_or_add(c + Vector2i(dx, dy), []).append(i)
	var hit := {}
	for way: Array in [[map.roads.lane_points, map.roads.lane_at], [map.roads.turn_points, map.roads.turn_at]]:
		var points: PackedVector3Array = way[0]
		var from: PackedInt32Array = way[1]
		for l in from.size() - 1:
			for i in range(from[l], from[l + 1] - 1):
				var p := Vector2(points[i].x, points[i].z)
				var q := Vector2(points[i + 1].x, points[i + 1].z)
				for k in ceili(p.distance_to(q) / 8.0) + 1:
					for e: int in cells.get(Vector2i((p.move_toward(q, k * 8.0) / 16.0).floor()), []):
						if not hit.has(e) and _crosses(stairs[e], p, q, 0.6):
							hit[e] = true
	for e: int in hit:
		driven.append([stairs[e]["name"], stairs[e]["at"].round()])
	check(stairs.size() > 550 and walked.is_empty(), "nobody walks across the %d stairs of the métro (wrong: %s)" % [stairs.size(), str(walked).left(300)])
	check(driven.is_empty(), "nobody drives through one (wrong: %s)" % str(driven).left(300))


## Beyond the end of a street the player gets into the holodeck, up to its wall, on foot and in a car. Nobody else does.
func _check_holodeck(game: Node) -> void:
	# The Avenue de Fontainebleau at Le Kremlin-Bicêtre: wide, level, and it leaves the map in the south.
	var x := 1134.0
	var edge := City.paris.corner.y + City.paris.size.y
	await _visit(game, Vector2(x - 57, edge - 300))
	check(game.holodeck.strength == 0.0, "300 m from the edge of the map the suburbs are whole")
	var end := await _climb(game, PackedVector2Array([Vector2(x - 1, edge - 12), Vector2(x + 2, edge + 4), Vector2(x + 2, edge + 40)]))
	check(Vector2(end.x, end.z).distance_to(Vector2(x + 2, edge + 40)) < 2.0 and absf(end.y - City.ground_height(end.x, end.z)) < 0.2, "one walks out of the map into the holodeck (%s)" % end)
	check(game.holodeck.strength == 1.0 and game.chunks.chunks.get(Vector2i(floori(x / 200), floori(edge / 200))) is HolodeckChunk and not game.around._falling.is_empty(), "the suburbs have made room for it")
	end = await _climb(game, PackedVector2Array([Vector2(x + 2, edge + 185), Vector2(x + 2, edge + 220)]))
	check(end.z > edge + 198.0 and end.z < edge + 200.0, "its wall is solid (%.1f m from the edge)" % (end.z - edge))

	var over := Vector3(x + 2, City.ground_height(x + 2, edge - 5), edge - 5)
	check(game.holodeck.strength_at(over + Vector3.UP * 5.0) == 1.0 and game.holodeck.strength_at(over + Vector3.UP * 60.0) == 0.0, "a flying car sees the suburbs again, not the roof of the hall")
	var start := await _visit(game, Vector2(x - 4, edge - 30))
	_clear_street(game.traffic, start)
	var v := VehicleFactory.create("renault5", Color.WHITE)
	game.add_child(v)
	var ways := PackedFloat32Array()
	var lifts := PackedFloat32Array()
	for driving in [false, true]:
		v.place(Vector3(x, City.ground_height(x, edge - 16) + v.ride_height, edge - 16), Vector3.BACK)
		if driving:
			game._enter_vehicle(v)
		v.linear_velocity = Vector3(0, 0, 14)
		var lift := 0.0
		for i in 150:
			if driving:
				Input.action_press("accelerate")
			await physics_frame
			lift = maxf(lift, absf(v.linear_velocity.y))
		Input.action_release("accelerate")
		ways.append(v.global_position.z)
		lifts.append(lift)
	check(ways[0] < edge and ways[0] > edge - 10.0, "a car without the player stops at the edge (%.1f m before it)" % (edge - ways[0]))
	check(ways[1] > edge + 15.0 and lifts[1] < 1.5, "the player's car drives over it without a jolt (%.0f m, up or down with %.1f m/s)" % [ways[1] - edge, lifts[1]])
	v.linear_velocity = Vector3.ZERO
	await frames(20)
	game._exit_vehicle()
	await frames(20)
	var p: Vector3 = game.player.global_position
	check(p.z > edge and absf(p.y - City.ground_height(p.x, p.z)) < 0.3 and v.collision_mask & Layers.EDGE, "one gets out of the car there (%s)" % p)


## However large the map is, only the ground near the player is in memory.
func _check_ground_in_memory(game: Node, map: ParisMap) -> void:
	var side := Vector2(map._sheet) * 0.5
	var sheets := map.sheets()
	var inside := {}                                     # a chunk of each: the map's outline cuts through many sheets
	for k: Vector2i in map.chunk_keys():
		inside[Vector2i((((Vector2(k) + Vector2(0.5, 0.5)) * City.CHUNK - map.corner) / side).floor())] = (Vector2(k) + Vector2(0.5, 0.5)) * City.CHUNK
	for at: Vector2 in inside.values():
		map.ground_height(at.x, at.y)
	var read := map._ground.size() - map._ground.count(PackedByteArray())
	await _visit(game, Vector2(-3500, -2075))      # far enough away to let go of everything around Notre-Dame as well
	await _visit(game, Vector2(106, 107))
	await frames(5)
	var there := 0
	for g in map._ground:
		there += int(not g.is_empty())
	check(there >= 1 and there <= 6 and sheets.size() > 40 and read == sheets.size(),
			"%d of %d sheets of the ground are in memory, after %d had been read" % [there, sheets.size(), read])
	var far: Vector2 = inside[sheets[-1]]
	check(map.ground_height(far.x, far.y) > -3.0 and map.floor_at(Vector3(far.x, 0, far.y)) <= ParisMap.GRASS, "the others are read when something asks for them")


## Lets the player run along a line. Returns where they end. The cars stay away: the line may end on a street, where one of
## them now and then pushed the player along with it.
func _climb(game: Node, way: PackedVector2Array) -> Vector3:
	await _visit(game, way[0])
	var tm: TrafficManager = game.traffic
	var cars := tm.target_count
	tm.target_count = 0
	for i in range(tm.drivers.size() - 1, -1, -1):
		tm._remove_driver(tm.drivers[i], i)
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
	tm.target_count = cars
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
			var top := Vector3(at.x, at.y if is_nan(last) else maxf(at.y, last), at.z)            # the deck of a footbridge lies above it
			var ray := PhysicsRayQueryParameters3D.create(top + Vector3.UP, at + Vector3.DOWN, Layers.WORLD)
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


## One can drive all around the Boulevard Périphérique: on viaducts, in tunnels and over bridges there is a road, with room above it and nothing across it.
const LAMPS := {"lantern": 4.6, "mast": 8.4, "wall_lamp": 4.9, "highway": 9.9}          ## How tall they are (m).


func _check_ring(map: ParisMap) -> void:
	var r := map.roads
	var long := 0.0
	var ends := PackedStringArray()
	for l in r.lanes:
		if not r.on_ring(l):
			continue
		long += r.lane_length[l]
		var end := r.lane_points[r.lane_at[l + 1] - 1]
		if not Array(r.turns[l]).any(func(t: int) -> bool: return r.on_ring(r.turn_to[t])):
			ends.append("(%.0f, %.0f)" % [end.x, end.z])
	# All the way around, in both directions, without leaving it.
	var around := [false, false]
	for l in r.lanes:
		if not r.on_ring(l):
			continue
		var a := r.lane_points[r.lane_at[l]]
		var b := r.lane_points[r.lane_at[l + 1] - 1]
		var way := int(Vector2(a.x, a.z).cross(Vector2(b.x, b.z)) > 0.0)
		if not around[way]:
			around[way] = _goes_around(r, l)
	check(around == [true, true], "one can drive all around on the ring road in both directions %s" % [around])
	check(long > 220000.0 and ends.is_empty(), "every lane of the ring road leads on around the city (%.0f km of lanes%s)" % [long / 1000.0, "" if ends.is_empty() else ", they end at " + ", ".join(ends)])
	var space := PhysicsServer3D.space_create()
	PhysicsServer3D.space_set_active(space, true)
	await physics_frame
	var Check := load("res://tests/ring_check.gd")
	var found: Dictionary = Check.look(map, space)
	var bad: PackedStringArray = Check.places(found["faults"])
	# Single rays along an edge are left at some 30 places, where nothing stops a car (tests/ring.gd). A real fault bars all three tracks.
	var barred := Array(bad).filter(func(b: String) -> bool: return b.contains(" x") and b.get_slice(" x", 1).to_int() > 3)
	check(found["off"] > 10000.0 and barred.is_empty() and bad.size() <= 40, "the ring road and its slip roads are free (%.0f km of lanes, %.0f of them off the ground, small faults at %d places%s)" % [
		found["length"] / 1000.0, found["off"] / 1000.0, bad.size(), "" if barred.is_empty() else ", barred: %s" % "; ".join(barred.slice(0, 6))])
	# Most are a joint between the open road and the floor of a tunnel. More than that throws a car into the air.
	var steps: PackedStringArray = Check.places(found["bumps"])
	var high := Array(found["bumps"]).filter(func(b: Array) -> bool: return b[0].get_slice(" ", 1).to_float() > 0.3)
	check(high.is_empty() and steps.size() <= 40, "no steps in the ring road or its slip roads (up to 25 cm at %d places%s)" % [
		steps.size(), "" if high.is_empty() else ", higher: %s" % "; ".join(high.slice(0, 6).map(func(b: Array) -> String: return "%s at %s" % b))])
	var open: PackedStringArray = Check.places(found["gaps"])
	check(open.size() <= 12, "a parapet or a wall runs along both sides of the ring road (missing at %d places: %s)" % [open.size(), "; ".join(open.slice(0, 8))])
	PhysicsServer3D.free_rid(space)
	CityChunk.free_shared()


## The zoo of Vincennes: one gets in and out through both gates, and out of every enclosure again.
func _check_zoo(map: ParisMap) -> void:
	var space := PhysicsServer3D.space_create()
	PhysicsServer3D.space_set_active(space, true)
	await physics_frame
	var found: Dictionary = load("res://tests/zoo_check.gd").look(map, space)
	check(found["gates"] == [true, true], "both gates of the zoo are open %s" % [found["gates"]])
	var locked: Array = found["locked"]
	check(found["reached"] > 120000 and locked.is_empty(), "one can walk to %d of %d places in the zoo, and back from all of them%s" % [found["reached"], found["places"], "" if locked.is_empty() else ", but not from %d: %s" % [locked.size(), locked.slice(0, 5)]])
	var off: Array = found["off"]
	check(off.size() < 100, "people and cars there stand on what one sees (%d places are off: %s)" % [off.size(), off.slice(0, 5)])
	var inside := 0
	for p in map.roads.lane_points:
		inside += int(Geometry2D.is_point_in_polygon(Vector2(p.x, p.z), load("res://tests/zoo_check.gd").FENCE))
	check(inside == 0, "and no lane leads through it (%d points)" % inside)
	PhysicsServer3D.free_rid(space)
	CityChunk.free_shared()


## The animals of the zoo: they come when somebody is near, stand on the ground of their enclosures, stay in there and out of each other's way, and are let go again.
func _check_zoo_animals(map: ParisMap) -> void:
	var zoo := ZooAnimals.new()
	root.add_child(zoo)
	zoo.focus = Vector3(6000.0, 24.0, 2550.0)
	await frames(20)
	check(not zoo.ready() and zoo._task < 0, "the animals of the zoo are not loaded for somebody who is far away")
	zoo.focus = Vector3(5230.0, 24.0, 2550.0)
	var until := Time.get_ticks_msec() + 60000         # the ticks run faster than the worker
	while not zoo.ready() and Time.get_ticks_msec() < until:
		await physics_frame
	check(zoo.ready() and zoo.animals.size() == 117 and zoo.kinds.size() == ZooAnimals.WAYS.size(), "%d animals of %d kinds live there" % [zoo.animals.size(), zoo.kinds.size()])
	if not zoo.ready():
		zoo.queue_free()
		return
	for k: ZooAnimals.Kind in zoo.kinds.values():
		var sizes: Array = k.made.meshes.map(func(m: ArrayMesh) -> int: return m.surface_get_array_index_len(0) / 3)
		check(sizes[0] <= 9000 and sizes[1] <= 2500 and sizes[2] <= 700, "%s: %d, %d and %d triangles" % [k.name, sizes[0], sizes[1], sizes[2]])
	var Check := load("res://tests/zoo_animals_check.gd")
	map.follow(zoo.focus)
	var gift := zoo.present.position if zoo.present != null else Vector3.INF
	check(zoo.present != null and absf(gift.y - map.ground_height(gift.x, gift.z)) < 0.03, "a present lies in the baboons' enclosure")
	for y in zoo.yards:
		if y.name == "horseshoe":
			check(y.room_at(gift.x, gift.z) < 0.1 and y.room_at(gift.x + 1.5, gift.z) > 0.8, "and they walk around it")
	# zoo.bin has heights of its own: they must be those of the finished ground. Flamingos wade, 28 cm above the bed of their pool: one doesn't see their feet through the water.
	var off := []
	var places := 0
	for y in zoo.yards:
		for c in y.open:
			var p := Vector2(y.x + (c % y.wide) * ZooAnimals.CELL, y.z + (c / y.wide) * ZooAnimals.CELL)
			if y.wet or y.animals.is_empty() or y.room_at(p.x, p.y) < 0.4:
				continue
			places += 1
			var over := y.high_at(p.x, p.y) - map.ground_height(p.x, p.y)
			if absf(over) > 0.2 and (y.animals[0].kind.name != "flamingo" or y.even_at(p, 1.0) and (over < 0.0 or over > 0.75)):
				off.append("%.2f m in %s at %s" % [over, y.name, p])
	check(places > 50000 and off.is_empty(), "they walk on the ground (%d places, %d are off: %s)" % [places, off.size(), off.slice(0, 4)])
	var found: Dictionary = Check.watch(zoo, 2.5)
	check(found["outside"].is_empty(), "nobody leaves the enclosure %s" % [found["outside"]])
	check(found["stuck"].is_empty(), "nobody walks for longer than 70 s %s" % [found["stuck"]])
	# Of two bodies with some room around them. In the water one dives below the other.
	var deepest: float = found["overlaps"].values().min() if not found["overlaps"].is_empty() else 0.0
	check(deepest > -0.7, "they keep out of each other's way %s" % [found["overlaps"]])
	check(found["moved"] > 70 and found["did"].get(ZooAnimals.LYING, 0) > 0, "%d of them went somewhere in two and a half minutes" % found["moved"])
	for kind: String in ["zebra", "oryx", "giraffe", "flamingo"]:
		var further: float = Check.scare(zoo, kind)
		check(further > 2.0, "%s: runs away from somebody who climbs in (%.1f m)" % [kind, further])
	var one: WeakRef = weakref(zoo.animals[0])
	var skin: WeakRef = weakref(zoo.animals[0].kind.made.material)
	zoo.set_physics_process(true)
	zoo.focus = Vector3(6000.0, 24.0, 2550.0)
	await frames(30)
	check(not zoo.ready() and zoo.kinds.is_empty() and one.get_ref() == null and skin.get_ref() == null and zoo.present == null, "and they are let go when nobody is near any more, with their pictures")
	zoo.queue_free()


## Nobody can walk onto the ring road, and no tree or lamp of the streets below reaches into it. near: from _paths_by_place.
func _check_ring_closed(map: ParisMap, near: Dictionary, reach: Dictionary) -> void:
	var r := map.roads
	var walked := {}
	for l in r.lanes:
		if not r.on_ring(l):
			continue
		for i in range(r.lane_at[l], r.lane_at[l + 1] - 1):
			var a := r.lane_points[i]
			var b := r.lane_points[i + 1]
			for k in ceili(a.distance_to(b) / 4.0):
				var p := a.move_toward(b, k * 4.0)
				var q := Vector2(p.x, p.z)
				for link: int in near.get(Vector2i((q / PLACE).floor()), {}):
					var c := Geometry2D.get_closest_point_to_segment(q, r.walk[r.links[link]], r.walk[r.links[link + 1]])
					# Below a viaduct there must be room for somebody and for the deck. Bridges are over tunnels here: whoever walks there is far above.
					var up := map.ground_height(c.x, c.y) - p.y
					if c.distance_to(q) < 2.2 and up > -3.0 and up < 2.2:
						walked["(%.0f, %.0f)" % [snappedf(c.x, 20.0), snappedf(c.y, 20.0)]] = true
	check(walked.is_empty(), "no footpath leads onto the ring road %s" % ", ".join(walked.keys().slice(0, 8)))
	check(reach["masts"] > 1500 and reach["in"].is_empty(), "no tree and no street lamp reaches into the ring road or its slip roads, which has %d masts of its own (%d do%s)" % [
		reach["masts"], reach["in"].size(), "" if reach["in"].is_empty() else ": " + "; ".join(reach["in"].slice(0, 8))])


## Trees and lamps of a chunk that stand in the lanes of the ring road, its slip roads or a motorway, or come up through them.
func _look_at_ring(map: ParisMap, k: Vector2i, data: Dictionary, found: Dictionary) -> void:
	var r := map.roads
	var origin := Vector3(k.x, 0.0, k.y) * City.CHUNK
	var tall := []                       # [what, foot, height]
	var trees: PackedFloat32Array = data["trees"]
	for i in range(0, trees.size(), ParisChunks.TREE):
		tall.append(["tree", ParisChunks.tree_at(trees, i, origin)["pos"], trees[i + 3]])
	var things: PackedFloat32Array = data["things"]
	for i in range(0, things.size(), ParisDetail.THING):
		var what: String = ParisDetail.KINDS[int(things[i])]
		found["masts"] += int(what == "highway")
		if LAMPS.has(what):
			tall.append([what, origin + Vector3(things[i + 1], things[i + 2], things[i + 3]), LAMPS[what]])
	for t: Array in tall:
		var p: Vector3 = t[1]
		for l in r.lanes_near(p, 12.0):
			if r.lane_fast[l] == 0:
				continue
			for i in range(r.lane_at[l], r.lane_at[l + 1] - 1):
				var a := r.lane_points[i]
				var b := r.lane_points[i + 1]
				var q := Geometry2D.get_closest_point_to_segment(Vector2(p.x, p.z), Vector2(a.x, a.z), Vector2(b.x, b.z))
				if q.distance_to(Vector2(p.x, p.z)) > 1.75:
					continue
				var y := lerpf(a.y, b.y, Vector2(a.x, a.z).distance_to(q) / maxf(Vector2(a.x, a.z).distance_to(Vector2(b.x, b.z)), 0.01))
				if p.y < y + 1.0 and p.y + t[2] > y - 1.0:
					found["in"].append("%s at (%.0f, %.0f)" % [t[0], p.x, p.z])
					break


## Whether the turns from a lane of the ring road lead back to it over the ring road alone.
func _goes_around(r: ParisRoads, start: int) -> bool:
	var seen := {}
	var todo: Array[int] = [start]
	while not todo.is_empty():
		for t in r.turns[todo.pop_back()]:
			var to := r.turn_to[t]
			if to == start:
				return true
			if r.on_ring(to) and not seen.has(to):
				seen[to] = true
				todo.append(to)
	return false


## True for a lane or a turn of the ring road, its slip roads and the motorways, which leave the ground.
func _is_fast(r: ParisRoads, l: int, turn: bool) -> bool:
	return (r.lane_fast[r.turn_from[l]] | r.lane_fast[r.turn_to[l]]) != 0 if turn else r.lane_fast[l] != 0


## Lights never give way to two streets at once, and every one belongs to a junction.
## No lane runs into a hole or a wall, also where a bridge meets its street.
func _check_lanes(map: ParisMap) -> void:
	const TILT := 0.8
	# A turn follows the edge of the footbridge of the Avre above it for a while: the height beside it is that of the bridge.
	const FOOTBRIDGE := [Vector2(-9060.3, 96.9), Vector2(-8818.6, 78.7)]
	# Where a lane drives askew into a passage below a street, the height beside it is already that of the street above.
	const OPENINGS := [Vector2(-7864, -3671), Vector2(-7356, -3739), Vector2(-7330, -3739), Vector2(-5640, 1736), Vector2(-5587, 1656)]
	# Passages longer than any bridge is wide, from end to end (underways.py): _check_clear_lanes looks at the road down there.
	const LONG := [[Vector2(-4635, -2830), Vector2(-4729, -2684)], [Vector2(-4729, -2684), Vector2(-4810, -2525)], [Vector2(-6042, 1391), Vector2(-5919, 1478)], [Vector2(2431, 1252), Vector2(2260, 1365)],
		[Vector2(-5968, -4734), Vector2(-5887, -4786)], [Vector2(-5944, -4729), Vector2(-5895, -4760)], [Vector2(-4904, -4981), Vector2(-4832, -5016)], [Vector2(-5731, -4381), Vector2(-5675, -4426)],
		[Vector2(-6828, -3677), Vector2(-6782, -3755)]]
	var r := map.roads
	var places := 0
	var bad := PackedStringArray()
	var tilted := {}
	for kind in [[r.lane_at, r.lane_points, false], [r.turn_at, r.turn_points, true]]:
		var at: PackedInt32Array = kind[0]
		var points: PackedVector3Array = kind[1]
		for l in at.size() - 1:
			if _is_fast(r, l, kind[2]):
				continue                         # The ring road runs on viaducts and through tunnels: _check_ring looks at it.
			var below := 0.0
			for i in range(at[l], at[l + 1] - 1):
				var a := points[i]
				var b := points[i + 1]
				var side := Vector2(a.z - b.z, b.x - a.x).normalized() * 0.8
				var n := maxi(int(a.distance_to(b) * 0.7), 1)
				places += n
				for k in n:
					var p := a.lerp(b, float(k) / n)
					var above := map.ground_height(p.x, p.z) - p.y
					# Below a bridge, for as long as one is wide: _check_under_bridges looks at the road there. The height rises to the deck within half a metre of its edge.
					var on := Vector2(b.x - a.x, b.z - a.z).normalized()
					if (below < 45.0 or above > 3.0 and LONG.any(func(s: Array) -> bool: return Geometry2D.get_closest_point_to_segment(Vector2(p.x, p.z), s[0], s[1]).distance_to(Vector2(p.x, p.z)) < 12.0)) and (above > 3.0 or above > -0.3 and maxf(map.ground_height(p.x + on.x, p.z + on.y), map.ground_height(p.x - on.x, p.z - on.y)) - p.y > 3.0):
						below += a.distance_to(b) / n
						continue
					below = 0.0
					if absf(above) > 0.8:
						bad.append("(%.0f, %.0f)" % [p.x, p.z])
					if absf(map.ground_height(p.x + side.x, p.z + side.y) - map.ground_height(p.x - side.x, p.z - side.y)) > TILT \
							and Geometry2D.get_closest_point_to_segment(Vector2(p.x, p.z), FOOTBRIDGE[0], FOOTBRIDGE[1]).distance_to(Vector2(p.x, p.z)) > 4.0 \
							and not OPENINGS.any(func(o: Vector2) -> bool: return o.distance_to(Vector2(p.x, p.z)) < 5.0):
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
	# Turns onto two slip roads took the height of the viaduct above them, and cars on rails jumped up 8 m and down again.
	bad.clear()
	var jump := func(a: Vector3, b: Vector3) -> void:
		if absf(b.y - a.y) > 2.0 + 0.3 * Vector2(b.x - a.x, b.z - a.z).length():
			bad.append("(%.0f, %.0f)" % [a.x, a.z])
	for t in r.turn_from.size():
		var first := r.turn_at[t]
		var last := r.turn_at[t + 1] - 1
		jump.call(r.lane_points[r.lane_at[r.turn_from[t] + 1] - 1], r.turn_points[first])
		jump.call(r.turn_points[last], r.lane_points[r.lane_at[r.turn_to[t]]])
		for i in range(first, last):
			if absf(r.turn_points[i + 1].y - r.turn_points[i].y) > 2.0:
				jump.call(r.turn_points[i], r.turn_points[i + 1])
	check(bad.is_empty(), "no turn jumps up or down%s" % ("" if bad.is_empty() else " (%d places: %s)" % [bad.size(), ", ".join(bad.slice(0, 6))]))


## Strips of sidewalk across a roadway: cars drove over two curbs at 2,400 places, where the survey draws what lies below a street, or where a crossing was raised since 1984.
func _check_curbs_in_lanes(map: ParisMap) -> void:
	const STEP := 0.25
	const EVERY := 16
	var r := map.roads
	var h := PackedFloat32Array()
	var m := 0.0
	var found := PackedStringArray()
	for l in range(0, r.lanes, EVERY):
		if r.lane_fast[l] != 0:
			continue
		h.clear()
		var at := PackedVector3Array()
		var left := 0.0
		for i in range(r.lane_at[l], r.lane_at[l + 1] - 1):
			var a := r.lane_points[i]
			var b := r.lane_points[i + 1]
			var long := Vector2(b.x - a.x, b.z - a.z).length()
			while left < long:
				var p := a.lerp(b, left / long)
				h.append(map.ground_height(p.x, p.z) if absf(map.ground_height(p.x, p.z) - p.y) < 1.2 else p.y)
				at.append(p)
				left += STEP
			left -= long
		m += h.size() * STEP
		# Level before it, level after it, and a step in between that stays.
		var k := 6
		while k < h.size() - 9:
			var before := (h[k] - h[k - 6]) / 6.0
			var after := (h[k + 8] - h[k + 3]) / 5.0
			if absf(h[k + 3] - h[k] - 1.5 * (before + after)) > 0.07 and absf(before) < 0.04 and absf(after) < 0.04:
				found.append("(%.0f, %.0f)" % [at[k].x, at[k].z])
				k += 12
			k += 1
	var share := found.size() / m * 1000.0
	check(share < 1.5, "a lane crosses a curb %.1f times in a kilometre (%d in %.0f km%s)" % [share, found.size(), m / 1000.0, "" if share < 1.5 else ": " + ", ".join(found.slice(0, 8))])


## Strips of granite, 0.3 to 0.75 m wide, that part today's bus lanes and cycle tracks from the cars (islands() in tools/paris/ground.py took them out: in 1984 there was a line of paint).
## The middle of some of them has to be roadway, as high as what lies 0.7 m away on all sides.
func _check_bus_lanes(map: ParisMap) -> void:
	const PLACES: Array[Vector2] = [
		Vector2(-2274.8, -545.5), Vector2(-1546.6, -743.1), Vector2(-2202.3, 711.1), Vector2(-2231.0, 630.2), Vector2(-502.3, -519.6), Vector2(-716.2, -564.0), Vector2(-547.4, -330.1),
		Vector2(-686.1, 156.8), Vector2(-481.8, 234.3), Vector2(-341.9, 287.5), Vector2(-986.9, 705.0), Vector2(-961.2, 2154.4), Vector2(-681.0, 1697.4), Vector2(-1247.9, 2095.0),
		Vector2(-534.0, 1703.5), Vector2(-124.8, 675.3), Vector2(144.8, 208.7), Vector2(-166.4, 33.9), Vector2(-64.7, 91.5),
	]
	const BESIDE := 0.7
	const STEP := 0.05
	var bad := {}
	for place in PLACES:
		var middle := Vector3(place.x, map.ground_height(place.x, place.y), place.y)
		var space := PhysicsServer3D.space_create()
		var chunks := _solid_around(map, middle, 2.0, space)
		var state := PhysicsServer3D.space_get_direct_state(space)
		var top := func(off: Vector3) -> float:
			var hit := state.intersect_ray(PhysicsRayQueryParameters3D.create(middle + off + Vector3.UP * 1.5, middle + off + Vector3.DOWN * 1.5, Layers.WORLD))
			return NAN if hit.is_empty() else float(hit["position"].y)
		var here: float = top.call(Vector3.ZERO)
		for k in 8:
			var off := Vector3.FORWARD.rotated(Vector3.UP, PI * k / 8.0) * BESIDE
			var over: float = absf(here - (float(top.call(off)) + float(top.call(-off))) / 2.0)
			if not over < STEP:                            # no ground at all counts as well
				bad[place] = maxf(bad.get(place, 0.0), over)
		for ch in chunks:
			ch.set_solid(false, space)
		PhysicsServer3D.free_rid(space)
	check(bad.is_empty(), "no island of today's bus lanes stands at %d places in the streets of 1984 (still there, and how high: %s)" % [PLACES.size(), bad])
	# The survey counts only the lanes left beside today's cycle tracks. Check the traffic lanes as well as the ground.
	const LANES := {Vector2(-568, -824): 4, Vector2(-2266, -680): 2}
	var roads := map.roads
	for at: Vector2 in LANES:
		var p := Vector3(at.x, map.ground_height(at.x, at.y), at.y)
		var arm := roads.lane_to[roads.nearest(p)[0]]
		check(roads.lane_to.count(arm) == LANES[at], "%d lanes across %s at %s" % [LANES[at], map.street_name(p), at])


## With the strips gone, the incoming lanes crossed the outgoing ones. At Pont Neuf cars stood for up to 129 seconds.
## On Rue de Maubeuge they went in a loop across oncoming traffic. Both turns should keep going south.
func _check_right_turns(r: ParisRoads) -> void:
	_check_right_turn(r, "Quai du Louvre onto Pont Neuf", Vector3(-267, 8, -455.5), Vector3(-254.4, 8.4, -444.2), 6.0)
	_check_right_turn(r, "Rue Choron onto Rue de Maubeuge", Vector3(-232, 11.6, -2533.75), Vector3(-232.67, 11.22, -2528.3), 4.0)


func _check_right_turn(r: ParisRoads, street: String, before: Vector3, after: Vector3, span: float) -> void:
	var a: int = r.nearest(before)[0]
	var b: int = r.nearest(after)[0]
	var clear := false
	for t in r.turns[a]:
		if r.turn_to[t] == b and r.turn_kind[t] == ParisRoads.RIGHT:
			var way := r.turn_points.slice(r.turn_at[t], r.turn_at[t + 1])
			clear = way[0].distance_to(way[-1]) > span
			for i in way.size() - 1:
				clear = clear and way[i + 1].z > way[i].z
	check(clear, "the right turn from %s rounds the corner without doubling back" % street)


## Under the viaducts of the ring road and beside some bridges the survey had walls and strips of sidewalk right across the street, where cars got stuck (tools/paris/across.py took them away).
## A car's nose and its roof line go along every lane and turn there, on three tracks and both ways.
func _check_across(map: ParisMap) -> void:
	const PLACES: Dictionary[String, Vector3] = {"the Rue du Général de Langle de Cary": Vector3(3424.0, 0.0, 2994.0), "the Porte de Saint-Ouen, to the south": Vector3(-1096.0, 0.0, -5158.0),
		"the Porte de Saint-Ouen, to the north": Vector3(-1128.0, 0.0, -5166.0), "the Porte de Clignancourt": Vector3(-717.0, 0.0, -5142.0), "the Canal Saint-Denis": Vector3(2811.0, 0.0, -4574.0),
		"the Canal de l'Ourcq": Vector3(4713.0, 0.0, -4507.0), "the Rue André Bréchet, to the east": Vector3(-1490.0, 0.0, -4952.0), "the Rue André Bréchet, to the west": Vector3(-1540.0, 0.0, -4952.0)}
	const AROUND := 30.0
	const TRACK := 0.8
	var r := map.roads
	var wrong := {}
	var rays := 0
	for place in PLACES:
		var middle := PLACES[place]
		middle.y = map.ground_height(middle.x, middle.z)
		var space := PhysicsServer3D.space_create()
		var chunks := _solid_around(map, middle, AROUND, space)
		var state := PhysicsServer3D.space_get_direct_state(space)
		var before := rays
		for way in _ways_around(r, middle, AROUND):
			for i in way.size() - 1:
				var side := (way[i + 1] - way[i]).cross(Vector3.UP).normalized() * TRACK
				if Vector2(way[i].x - middle.x, way[i].z - middle.z).length() > AROUND:
					continue
				for off: Vector3 in [-side + Vector3.UP * 0.3, Vector3.UP * 0.3, side + Vector3.UP * 0.3, Vector3.UP * 1.2]:
					rays += 1
					var a := way[i] + off
					var b := way[i + 1] + off
					var hit := state.intersect_ray(PhysicsRayQueryParameters3D.create(a, b, Layers.WORLD))
					if hit.is_empty():                      # walls are solid from one side only
						hit = state.intersect_ray(PhysicsRayQueryParameters3D.create(b, a, Layers.WORLD))
					if not hit.is_empty():
						wrong[place] = hit["position"].round()
		if rays - before < 100:
			wrong[place] = "hardly a lane there"
		for ch in chunks:
			ch.set_solid(false, space)
		PhysicsServer3D.free_rid(space)
	check(wrong.is_empty(), "nothing stands across the street at %d places where something did (%d rays, wrong: %s)" % [PLACES.size(), rays, wrong])


## The chunks around a place as something solid in a space of their own.
func _solid_around(map: ParisMap, middle: Vector3, reach: float, space: RID) -> Array[CityChunk]:
	var chunks: Array[CityChunk] = []
	var first := City.chunk_of(middle - Vector3(reach, 0.0, reach))
	var last := City.chunk_of(middle + Vector3(reach, 0.0, reach))
	for i in range(first.x, last.x + 1):
		for j in range(first.y, last.y + 1):
			if not map._keys.has(Vector2i(i, j)):
				continue
			var ch := CityChunk.new()
			ch.key = Vector2i(i, j)
			ch.origin = Vector3(i, 0.0, j) * City.CHUNK
			ch.hits = ParisChunks._hits(ParisMap.read_chunk(ch.key))
			ch.set_solid(true, space)
			chunks.append(ch)
	return chunks


## All lanes and turns of ordinary streets near a place, and some a little further away: a turn is only known through the lane it begins at.
func _ways_around(r: ParisRoads, middle: Vector3, reach: float) -> Array[PackedVector3Array]:
	var ways: Array[PackedVector3Array] = []
	for l in r.lanes_near(middle, reach + 25.0):
		if r.lane_fast[l] == 0:
			ways.append(r.lane_points.slice(r.lane_at[l], r.lane_at[l + 1]))
		for t: int in r.turns[l]:
			if r.lane_fast[l] == 0 or r.lane_fast[r.turn_to[t]] == 0:
				ways.append(r.turn_points.slice(r.turn_at[t], r.turn_at[t + 1]))
	return ways


## Lanes led through houses, parapets and piers (tools/paris/clear_lanes.py leads them around those now), and the ground jumped by up to 1.4 m in the middle of a street, mostly at the end of a
## bridge (RAMPS in across.py). A car goes along every way there: nothing in front of it, and no step below its wheels.
func _check_clear_lanes(map: ParisMap) -> void:
	const PLACES: Array[Vector3] = [
		Vector3(-8527, 2, -866), Vector3(-7325, 11, 652), Vector3(-6584, 12, 791), Vector3(-6295, 6, 2130), Vector3(-6209, 23, -484), Vector3(-5627, 7, 2045), Vector3(-5593, 3, 2122),
		Vector3(-5566, 4, 2117), Vector3(-5472, 10, 2056), Vector3(-5445, 3, 1492), Vector3(-5282, 19, -1864), Vector3(-5240, 1, 788), Vector3(-5225, 1, 766), Vector3(-5043, 0, -5209),
		Vector3(-4843, 11, -2588), Vector3(-4748, 9, -2847), Vector3(-4700, 10, -2848), Vector3(-4345, 0, -258), Vector3(-4139, 7, -3529), Vector3(-3983, 6, -3681),
		Vector3(-3915, 30, 3011), Vector3(-3401, 33, 3183), Vector3(-3336, 9, 1422), Vector3(-3300, 32, 3220), Vector3(-2599, 34, 2928), Vector3(-2594, 3, -4664),
		Vector3(-2570, 8, 1022), Vector3(-1644, 45, 3794), Vector3(-1608, 16, -4951), Vector3(-1519, 26, -3081), Vector3(-1459, 45, 3859), Vector3(-1351, 10, -5116),
		Vector3(-1221, 49, 3890), Vector3(-1135, 6, -742), Vector3(-860, 31, -4302), Vector3(-406, 43, 4472), Vector3(-174, 35, 4262), Vector3(-109, 16, -5207), Vector3(-99, 17, 3525),
		Vector3(-89, 16, -5218), Vector3(-60, 16, -5208), Vector3(-20, 5, -230), Vector3(242, 12, 1950), Vector3(392, 17, 4253), Vector3(440, 8, -401), Vector3(452, 28, 4687),
		Vector3(465, 28, 4687), Vector3(473, 28, 4679), Vector3(481, 29, 4679), Vector3(500, 14, -5184), Vector3(537, 13, 4107), Vector3(628, 7, -601), Vector3(666, 7, -659),
		Vector3(746, 23, 4345), Vector3(933, 32, 4297), Vector3(1939, 17, -5173), Vector3(2507, 7, 2190), Vector3(2717, 34, -1793), Vector3(2757, 7, 2482), Vector3(2811, 8, 3358), Vector3(3789, 4, 3897),
		Vector3(3813, 4, 3909), Vector3(3896, 4, 3951), Vector3(3901, 10, 3971), Vector3(3924, 11, 3666), Vector3(3926, 5, 3684), Vector3(4041, 12, 3752), Vector3(4107, 61, -2782),
		Vector3(4116, 63, -2748), Vector3(4198, 18, 3562), Vector3(4566, 6, 4485), Vector3(4622, 4, 4487), Vector3(4624, 4, 4460), Vector3(4813, 6, 4050), Vector3(4826, 56, -1162),
		Vector3(4857, 57, -1217), Vector3(4883, 53, -1093), Vector3(4920, 59, -1306), Vector3(4939, 50, -1040), Vector3(4993, 46, -1110), Vector3(4994, 47, -1022),
		Vector3(5018, 23, 1217), Vector3(5035, 32, 36), Vector3(5088, 50, -1046), Vector3(5571, 60, -870), Vector3(7989, 35, 4138), Vector3(8518, 27, 4031), Vector3(8548, 29, 3210), Vector3(8720, 27, 3235),
		# The two ways into the southbound lanes at the Porte de la Villette (side_lanes.py).
		Vector3(3057, 17, -5088), Vector3(3090, 17, -4990),
		# Streets below the boulevard around La Défense and at Joinville, both ends of each (THROUGH in outer_bridges.py): dark arches with a slope before them until 2027-01-01.
		Vector3(-8110, 38, -3857), Vector3(-8098, 38, -3864), Vector3(-8102, 38, -3813), Vector3(-8090, 38, -3819), Vector3(-7872, 28, -3676),
		Vector3(-7888, 28, -3694), Vector3(-7737, 20, -3698), Vector3(-7745, 20, -3679), Vector3(-7748, 20, -3659), Vector3(-7458, 5, -3727), Vector3(-7446, 4, -3712), Vector3(-7357, 2, -3709),
		Vector3(-7359, 1, -3722), Vector3(-7362, 1, -3738), Vector3(-7340, 0, -3736), Vector3(-7320, 0, -3746), Vector3(-7366, 2, -3772), Vector3(8688, 18, 3908), Vector3(8669, 18, 3917),
		# The other streets that ended in a painted arch until then (PLACES in underways.py), both ends of each.
		Vector3(210, 7, 1953), Vector3(222, 7, 1913), Vector3(73, 9, 1927), Vector3(85, 8, 1888), Vector3(2149, 8, 2740), Vector3(2159, 8, 2759), Vector3(2260, 5, 1365), Vector3(2431, 5, 1252),
		Vector3(-6041, 5, 1392), Vector3(-5920, 5, 1477), Vector3(-5587, 3, 1656), Vector3(-5571, 3, 1639), Vector3(-5648, 4, 1766), Vector3(-5639, 4, 1739),
		Vector3(-4904, -3, -4981), Vector3(-4832, -3, -5016), Vector3(-5968, 1, -4734), Vector3(-5887, 1, -4786), Vector3(-5944, 0, -4729), Vector3(-5895, 0, -4760),
		Vector3(-5731, -2, -4381), Vector3(-5675, -2, -4426), Vector3(4796, 43, -3396), Vector3(4811, 44, -3402), Vector3(-6828, 1, -3677), Vector3(-6782, 1, -3755),
		Vector3(-4810, 7, -2525), Vector3(-4635, 3, -2830),
		# Halfway through the long ones.
		Vector3(-4661, 4, -2798), Vector3(-4684, 4, -2767), Vector3(-4706, 4, -2727), Vector3(-4729, 5, -2684), Vector3(-4750, 6, -2643), Vector3(-4770, 6, -2603), Vector3(-4791, 7, -2562),
		Vector3(-5950, 5, 1456), Vector3(-5980, 5, 1434), Vector3(-6011, 5, 1413), Vector3(2402, 5, 1270), Vector3(2367, 5, 1294), Vector3(2331, 5, 1317), Vector3(2296, 5, 1341),
		Vector3(-5928, 1, -4762), Vector3(-5920, 0, -4745), Vector3(-4867, -3, -4999), Vector3(-5703, -2, -4403), Vector3(-6809, 1, -3718)
	]
	const AROUND := 9.0
	const TRACK := 0.7
	const STEP := 0.24
	var bad := {}
	var rays := 0
	for middle in PLACES:
		var space := PhysicsServer3D.space_create()
		var chunks := _solid_around(map, middle, AROUND, space)
		var state := PhysicsServer3D.space_get_direct_state(space)
		var before := rays
		for way in _ways_around(map.roads, middle, AROUND):
			for i in way.size() - 1:
				var a := way[i]
				var b := way[i + 1]
				if a.distance_to(b) < 0.05 or Geometry3D.get_closest_point_to_segment(middle, a, b).distance_to(middle) > AROUND:
					continue
				var side := (b - a).cross(Vector3.UP).normalized() * TRACK
				var pieces := maxi(1, ceili(a.distance_to(b) / 0.4))
				for k in range(-1, 2):
					var hit := state.intersect_ray(PhysicsRayQueryParameters3D.create(a + side * k + Vector3.UP * 0.45, b + side * k + Vector3.UP * 0.45, Layers.WORLD))
					if not hit.is_empty():
						bad[middle] = "a wall at %s" % hit["position"].snappedf(0.1)
					var last := NAN
					for n in pieces + 1:
						var p := a.lerp(b, float(n) / pieces) + side * k
						if p.distance_to(middle) > AROUND + 1.0:
							last = NAN
							continue
						hit = state.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * 0.9, p + Vector3.DOWN * 1.6, Layers.WORLD))
						rays += 1
						var y: float = NAN if hit.is_empty() else hit["position"].y
						if absf(y - last - (b.y - a.y) / pieces) > STEP:
							bad[middle] = "a step of %.2f m at %s" % [y - last, p.snappedf(0.1)]
						last = y
		if rays - before < 50:
			bad[middle] = "hardly a lane there"
		for ch in chunks:
			ch.set_solid(false, space)
		PhysicsServer3D.free_rid(space)
	check(bad.is_empty(), "no lane leads through a wall or over a step at %d places where one did (%d rays, wrong: %s)" % [PLACES.size(), rays, bad])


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


## The register draws many a boulevard as two streets on one roadway. When each took all of it, cars met head on along 8 km of the city.
func _check_lanes_apart(r: ParisRoads) -> void:
	const STEP := 8.0
	const CELL := 5.0
	var first := {}                      # square -> the last place put there, `after` -> the one before it
	var after := PackedInt32Array()
	var at := PackedVector3Array()
	var way := PackedVector2Array()
	var of := PackedInt32Array()
	var met := 0
	var where := {}
	for l in r.lanes:
		var along := STEP
		var from := r.lane_at[l]
		for i in range(from, r.lane_at[l + 1] - 1):
			var a := r.lane_points[i]
			var b := r.lane_points[i + 1]
			var long := a.distance_to(b)
			var d := Vector2(b.x - a.x, b.z - a.z).normalized()
			while along < long:
				var p := a.lerp(b, along / long)
				var c := Vector2i(floori(p.x / CELL), floori(p.z / CELL))
				for z in range(c.y - 1, c.y + 2):
					for x in range(c.x - 1, c.x + 2):
						var k: int = first.get(Vector2i(x, z), -1)
						while k >= 0:
							var to := Vector2(at[k].x - p.x, at[k].z - p.z)
							if of[k] != l and way[k].dot(d) < -0.93 and absf(to.cross(d)) < 1.6 and absf(to.dot(d)) <= STEP * 0.5 and absf(at[k].y - p.y) < 2.5:
								met += 1
								where["(%.0f, %.0f)" % [p.x, p.z]] = true
							k = after[k]
				after.append(first.get(c, -1))
				first[c] = at.size()
				at.append(p)
				way.append(d)
				of.append(l)
				along += STEP
			along -= long
	check(met * STEP < 0.00016 * at.size() * STEP, "lanes of opposite directions lie side by side, not inside each other (%.0f m of %.0f km do%s)" % [met * STEP, at.size() * STEP / 1000.0, "" if met == 0 else ", as at " + ", ".join(where.keys().slice(0, 4))])


## The register draws both roadways of a divided street into one point. Until 2026-12-28 the lanes that lead away passed less than 1 m from the ends of those that arrive at 360 junctions:
## a car that waited there held up everybody else.
func _check_lane_ends(r: ParisRoads) -> void:
	var into := {}                       # junction -> places of those who wait: the last 5 m of its lanes
	for l in r.lanes:
		var n := r.arm_node[r.lane_to[l]]
		if r.node_lights[n] == ParisRoads.FREE:
			continue
		if not into.has(n):
			into[n] = PackedVector3Array()
		for back in range(0, 6):
			into[n].append(r.place_on(l, maxf(r.length_of(l) - back, 0.0))[0])
	var tight := {}
	for l in r.lanes:
		var n := r.arm_node[r.lane_from[l]]
		if not into.has(n):
			continue
		for along in range(0, mini(int(r.length_of(l)), 8), 2):
			var p: Vector3 = r.place_on(l, along)[0]
			for q: Vector3 in into[n]:
				if Vector2(p.x - q.x, p.z - q.z).length_squared() < 1.6 * 1.6:
					tight[n] = "(%.0f, %.0f)" % [q.x, q.z]
	check(tight.size() < r.lanes * 0.0036, "whoever leaves a junction gets past those who wait for it (not at %d: %s)" % [tight.size(), ", ".join(tight.values().slice(0, 5))])


const ETOILE := Vector3(-3707.0, 0.0, -2180.6)      ## The Arc de Triomphe: the middle of the circle.
## The large roundabouts of tools/paris/circles.py: both ends of the line they lie around, how far from it the roadway begins and ends, and how many junctions there are.
const CIRCLES := {
	"the Arc de Triomphe": [Vector2(-3707.0, -2180.6), Vector2(-3707.0, -2180.6), 46.0, 82.0, 12],
	"the Place de la Concorde": [Vector2(-1775.7, -1299.5), Vector2(-1828.6, -1188.4), 17.5, 55.5, 10],
	"the Place de la Nation": [Vector2(3668.5, 703.9), Vector2(3668.5, 703.9), 60.0, 74.0, 10],
	"the Porte Maillot": [Vector2(-4639.0, -2644.0), Vector2(-4639.0, -2644.0), 77.0, 93.0, 6],
	"the Porte de Montreuil": [Vector2(4987.8, 82.8), Vector2(4987.8, 82.8), 51.5, 75.0, 10],
	"the Porte Dauphine": [Vector2(-5187.3, -1956.1), Vector2(-5187.3, -1956.1), 51.5, 69.0, 7],
	"the Place du Maréchal Juin": [Vector2(-3530.8, -3420.6), Vector2(-3530.8, -3420.6), 39.5, 56.0, 10],
}
## Streets whose lanes had been left out: a place in the middle of the roadway, and how many lanes there are side by side, in both directions together.
const PAINTED := {
	"Rue Scribe": [Vector2(-1130, -1849), 4],
	"Rue Auber": [Vector2(-1051, -1893), 4],
	"the Place de l'Opéra": [Vector2(-959, -1793), 4],
	"the Place de la République": [Vector2(1261, -1459), 4],
	"the Place de la République's far side": [Vector2(1345, -1424), 3],
	"the Place de la Bastille": [Vector2(1731, 234), 4],
	"the Place Jacques Rueff": [Vector2(-3498, -193), 4],
	"the Place François Ier": [Vector2(-2787, -1318), 4],
	"Rue Jean Goujon": [Vector2(-2956, -1263), 2],
	"Rue Bayard": [Vector2(-2776, -1245), 2],
	"Rue Bargue": [Vector2(-2734, 1807), 2],
	"Rue Platon": [Vector2(-2625, 1840), 2],
	"Rue des Martyrs": [Vector2(-423, -3205), 2],
	"Rue Yvonne Le Tac": [Vector2(-358, -3299), 1],
}
const ROND_POINT := Vector2(-2606.4, -1638.6)       ## Des Champs-Élysées: a crossing, not a roundabout.


## How far a place is from the line in the middle of a circle.
func _from_middle(p: Vector3, circle: Array) -> float:
	var q := Vector2(p.x, p.z)
	var a: Vector2 = circle[0]
	return q.distance_to(a if a == circle[1] else Geometry2D.get_closest_point_to_segment(q, a, circle[1]))


## The lanes that lead around a circle.
func _lanes_around(r: ParisRoads, circle: Array = CIRCLES["the Arc de Triomphe"]) -> Dictionary:
	var ring := {}
	var middle: Vector2 = (circle[0] + circle[1]) / 2.0
	var reach: float = circle[3] + (circle[0] as Vector2).distance_to(circle[1]) / 2.0
	for l in r.lanes:
		var a := r.lane_points[r.lane_at[l]]
		if absf(a.x - middle.x) > reach or absf(a.z - middle.y) > reach:
			continue
		var b := r.lane_points[r.lane_at[l + 1] - 1]
		if absf(_from_middle(a, circle) - _from_middle(b, circle)) > minf(6.0, a.distance_to(b) * 0.5):
			continue
		var inside := true
		for k in range(r.lane_at[l], r.lane_at[l + 1]):
			var far := _from_middle(r.lane_points[k], circle)
			inside = inside and far > circle[2] and far < circle[3]
		if inside:
			ring[l] = true
	return ring


## Three lanes lead around every large roundabout (tools/paris/circles.py). roads.py connects the streets with the outer lane only. The others led nowhere and were left out: twelve avenues shared a single one.
func _check_circles(map: ParisMap) -> void:
	var r := map.roads
	var walked := {}
	for i in range(2, r.links.size(), 3):
		walked[r.links[i]] = true
	for name: String in CIRCLES:
		var circle: Array = CIRCLES[name]
		var ring := _lanes_around(r, circle)
		var nodes := {}
		var crossed := 0
		for l: int in ring:
			nodes[r.arm_node[r.lane_to[l]]] = true
			crossed += int(walked.has(r.lane_to[l])) + int(walked.has(r.lane_from[l]))
		check(ring.size() == 3 * circle[4] and nodes.size() == circle[4], "three lanes lead around %s, past %d junctions (%d lanes, %d junctions)" % [name, circle[4], ring.size(), nodes.size()])
		var parked := 0
		for p in r.spaces:
			var far := _from_middle(p, circle)
			parked += int(far > circle[2] + 2.5 and far < circle[3] - 2.5)
		check(parked == 0 and crossed == 0, "nobody parks in the middle of the roadway (%d do), and nobody walks across (%d)" % [parked, crossed])
		# From every avenue one gets to every other, without leaving the circle in between.
		var ways_in := {}
		var ways_out := {}
		for t in r.turn_from.size():
			var from_ring := ring.has(r.turn_from[t])
			if ring.has(r.turn_to[t]) == from_ring:
				continue
			if from_ring:
				ways_out[r.turn_to[t]] = r.lane_from[r.turn_to[t]]
			else:
				ways_in[r.turn_from[t]] = true
		var avenues := {}
		for arm: int in ways_out.values():
			avenues[arm] = true
		var cut_off := 0
		for l: int in ways_in:
			var seen := {l: true}
			var reached := {}
			var todo: Array[int] = [l]
			while not todo.is_empty():
				for t in r.turns[todo.pop_back()]:
					var to := r.turn_to[t]
					if ways_out.has(to):
						reached[ways_out[to]] = true
					elif ring.has(to) and not seen.has(to):
						seen[to] = true
						todo.append(to)
			cut_off += avenues.size() - reached.size()
		check(ways_in.size() >= 5 and avenues.size() >= 3 and cut_off == 0, "from each of %d lanes that lead in one gets to each of the %d streets that lead away (%d ways missing)" % [ways_in.size(), avenues.size(), cut_off])


## Every painted lane has traffic (tools/paris/side_lanes.py). Where a street ends and one can only turn, roads.py had left out the lanes in the middle, and with them whole streets that led nowhere else.
func _check_painted_lanes(map: ParisMap) -> void:
	var r := map.roads
	var home: int = r.nearest(ParisMap.START_CAR)[0]
	# Into some streets nobody turns, such as Rue Scribe behind the Place Diaghilev, which is no roadway today: there cars only appear, out of sight.
	var entered := {}
	for l in r.turn_to:
		entered[r.lane_from[l]] = true
	var starts: Array[int] = [home]
	for l in r.lanes:
		if not entered.has(r.lane_from[l]):
			starts.append(l)
	var there := _driven_from(r, starts, r.turn_from, r.turn_to)
	var back := _driven_from(r, [home], r.turn_to, r.turn_from)
	for name: String in PAINTED:
		var at: Vector2 = PAINTED[name][0]
		var lanes := {}
		var way := Vector3.ZERO
		for l in r.lanes_near(Vector3(at.x, map.ground_height(at.x, at.y), at.y), 12.0):
			for i in range(r.lane_at[l], r.lane_at[l + 1] - 1):
				var a := r.lane_points[i]
				var b := r.lane_points[i + 1]
				if Geometry2D.get_closest_point_to_segment(at, Vector2(a.x, a.z), Vector2(b.x, b.z)).distance_to(at) > 8.0:
					continue
				way = a.direction_to(b) if way == Vector3.ZERO else way
				if absf(way.dot(a.direction_to(b))) > 0.9:
					lanes[l] = there[l] and back[l]
		check(lanes.size() == PAINTED[name][1] and lanes.values().all(func(ok: bool) -> bool: return ok),
				"traffic gets to all %d lanes of %s and on from there (%d lanes, %d of them cut off)" % [PAINTED[name][1], name, lanes.size(), lanes.values().count(false)])


## Where the white lines swung out and back beside today's islands, bus lanes and bays, by 0.75 m and more (tools/paris/straight.py leads them straight on).
const STRAIGHT: Array[Vector2] = [
	Vector2(-2233.0, 3355.0), Vector2(-5893.0, -32.0), Vector2(1818.0, -2362.0), Vector2(-2980.0, -3447.0), Vector2(-3095.0, 3042.0), Vector2(610.0, -872.0),
	Vector2(-1833.0, 1865.0), Vector2(1247.0, -3807.0), Vector2(2312.0, -542.0), Vector2(576.0, 3720.0), Vector2(446.0, -4886.0), Vector2(-458.0, -4820.0),
	Vector2(-4005.0, 98.0), Vector2(832.0, 2266.0), Vector2(-201.0, 1396.0), Vector2(-1437.0, 2859.0),
]


## A line that swings out and back turns more than its street does. The paint has to go along with the lanes: beside them, and in the same direction.
func _check_straight_lines(map: ParisMap) -> void:
	const REACH := 25.0
	const STEP := 4.0
	var r := map.roads
	var bad := {}
	var lines := 0
	var dashes := 0
	for at in STRAIGHT:
		var lanes: Array[PackedVector2Array] = []
		for l in r.lanes_near(Vector3(at.x, map.ground_height(at.x, at.y), at.y), 60.0):
			var way := PackedVector2Array()
			for p in r.lane_points.slice(r.lane_at[l], r.lane_at[l + 1]):
				# One point every STEP: a piece of a few decimetres says little about which way a lane goes.
				while not way.is_empty() and way[-1].distance_to(Vector2(p.x, p.z)) >= STEP:
					way.append(way[-1].move_toward(Vector2(p.x, p.z), STEP))
				if way.is_empty():
					way.append(Vector2(p.x, p.z))
			if r.lane_fast[l] == 0 and way.size() > 1 and _from_line(at, way)[0] < REACH + 5.0:
				lanes.append(way)
		var most := 0.0
		for way in lanes:
			if _from_line(at, way)[0] > 8.0:
				continue
			lines += 1
			var turned := 0.0
			var ahead := 0.0
			for i in range(1, way.size() - 1):
				if way[i - 1].distance_to(at) < REACH and way[i].distance_to(at) < REACH and way[i + 1].distance_to(at) < REACH:
					var turn := way[i - 1].direction_to(way[i]).angle_to(way[i].direction_to(way[i + 1]))
					turned += absf(turn)
					ahead += turn
			most = maxf(most, turned - absf(ahead))
		if most > 0.05:
			bad[at] = "swings out and back by %.1f degrees" % rad_to_deg(most)
		var seen := 0
		for i in range(floori((at.x - REACH) / City.CHUNK), floori((at.x + REACH) / City.CHUNK) + 1):
			for j in range(floori((at.y - REACH) / City.CHUNK), floori((at.y + REACH) / City.CHUNK) + 1):
				for dash: PackedVector2Array in _dashes_of(Vector2i(i, j)):
					var middle := (dash[0] + dash[1]) / 2.0
					if middle.distance_to(at) > REACH - 5.0:
						continue
					var nearest := [INF, Vector2.ZERO]
					for way in lanes:
						var found := _from_line(middle, way)
						if found[0] < nearest[0]:
							nearest = found
					if nearest[0] > 3.0:
						continue
					seen += 1
					var askew := rad_to_deg(acos(minf(absf(dash[0].direction_to(dash[1]).dot(nearest[1])), 1.0)))
					if nearest[0] < 1.0 or askew > 4.0:
						bad[at] = "a dash %.1f m from the middle of a lane, %.1f degrees askew" % [nearest[0], askew]
		dashes += seen
		if seen < 3:
			bad[at] = "hardly any paint there"
	check(bad.is_empty() and lines >= STRAIGHT.size(), "lanes and white lines run straight at %d places where they swung out and back (%d lanes, %d dashes, wrong: %s)" % [STRAIGHT.size(), lines, dashes, bad])


## How far a place is from a line, and which way that leads there.
func _from_line(p: Vector2, way: PackedVector2Array) -> Array:
	var best := [INF, Vector2.ZERO]
	for i in way.size() - 1:
		var far := Geometry2D.get_closest_point_to_segment(p, way[i], way[i + 1]).distance_to(p)
		if far < best[0]:
			best = [far, way[i].direction_to(way[i + 1])]
	return best


## The dashes between the lanes of a chunk: both ends of each. Paint lies there in strokes of two triangles, after the ground.
func _dashes_of(key: Vector2i) -> Array[PackedVector2Array]:
	const PAINT := Vector2(6.0, 9.0)
	var d := ParisMap.read_chunk(key)
	var v: PackedVector3Array = d["v"]
	var u: PackedVector2Array = d["u"]
	var index: PackedInt32Array = d["i"]
	var o := Vector2(key) * City.CHUNK
	var out: Array[PackedVector2Array] = []
	var t := int(d["ground"]) * 3
	while t < index.size():
		if not u[index[t]].is_equal_approx(PAINT):
			t += 3
			continue
		var c := PackedVector2Array()
		for k: int in [index[t], index[t + 1], index[t + 2], index[t + 3]]:
			c.append(o + Vector2(v[k].x, v[k].z))
		t += 6
		var long := c[1].distance_to(c[2])
		var wide := c[0].distance_to(c[1])
		if absf(long - 3.05) < 0.25 and wide < 0.146:
			out.append(PackedVector2Array([(c[0] + c[1]) / 2.0, (c[2] + c[3]) / 2.0]))
	return out


## Which lanes one gets to from some, by the turns that lead from the lanes `from` to the lanes `to`.
func _driven_from(r: ParisRoads, starts: Array[int], from: PackedInt32Array, to: PackedInt32Array) -> PackedByteArray:
	var on := {}
	for t in from.size():
		if not on.has(from[t]):
			on[from[t]] = []
		on[from[t]].append(to[t])
	var seen := PackedByteArray()
	seen.resize(r.lanes)
	for l in starts:
		seen[l] = 1
	var todo := starts.duplicate()
	while not todo.is_empty():
		for l: int in on.get(todo.pop_back(), []):
			if not seen[l]:
				seen[l] = 1
				todo.append(l)
	return seen


## The Champs-Élysées lead straight across the Rond-Point. It was six junctions, with lanes too short for a car in between.
func _check_rond_point(map: ParisMap) -> void:
	var r := map.roads
	var nodes := {}
	var ahead := {}
	for t in r.turn_from.size():
		var n := r.arm_node[r.lane_to[r.turn_from[t]]]
		if Vector2(r.node[n].x, r.node[n].z).distance_to(ROND_POINT) > 30.0:
			continue
		nodes[n] = true
		if r.turn_kind[t] == ParisRoads.STRAIGHT:
			var a := r.turn_points[r.turn_at[t]]
			var b := r.turn_points[r.turn_at[t + 1] - 1]
			if absf(b.x - a.x) > 25.0:
				ahead[r.turn_from[t]] = true
	var posts := 0
	for i in range(0, map.signals.size(), ParisSignals.CELL):
		posts += int(nodes.has(int(map.signals[i + 4])))
	check(nodes.size() == 1 and ahead.size() >= 5, "the Rond-Point des Champs-Élysées is one junction (%d), and the avenue goes straight across it (%d lanes)" % [nodes.size(), ahead.size()])
	check(posts >= 3, "with lights (%d)" % posts)


## Drivers go on over a joint where nobody crosses without looking whether the way out is free (ParisTraffic._exit_blocked). Then nobody may count on them to keep it free.
func _check_free_turns(r: ParisRoads) -> void:
	var wrong := {}
	for t in r.turn_from.size():
		for i in range(r.against_at[t], r.against_at[t + 1]):
			if r.turn_free[r.against[i]] != 0:
				wrong[r.against[i]] = true
	var crossed := {}
	for i in range(2, r.links.size(), 3):
		crossed[r.links[i]] = true
	for t in r.turn_from.size():
		if r.turn_free[t] != 0 and (crossed.has(r.lane_to[r.turn_from[t]]) or crossed.has(r.lane_from[r.turn_to[t]])):
			wrong[t] = true
	check(r.turn_free.count(1) > 5000 and wrong.is_empty(), "cars go on over %d joints where nobody else drives or walks (wrong at %d)" % [r.turn_free.count(1), wrong.size()])


## At some 600 junctions a lane ends in the way of cars from another street. Whoever waited there blocked them, and they the way out: `lane_back` keeps the car clear of them.
func _check_stops(r: ParisRoads) -> void:
	var ends := {}                       # junction -> the lanes that lead there
	var noses := PackedVector3Array()    # lane -> the front bumper of a car that waits there
	noses.resize(r.lanes)
	var short := PackedByteArray()       # A car that waits there has its tail in the junction behind already: nothing helps.
	short.resize(r.lanes)
	for l in r.lanes:
		var n := r.arm_node[r.lane_to[l]]
		if not ends.has(n):
			ends[n] = PackedInt32Array()
		ends[n].append(l)
		noses[l] = r.place_on(l, maxf(r.length_of(l) - ParisDriver.STOP_BEFORE - r.lane_back[l], 0.0))[0]
		short[l] = int(r.length_of(l) - r.lane_back[l] < 5.5)
	var bad := {}
	var no_room := {}
	for l in r.lanes:
		var others: PackedInt32Array = ends[r.arm_node[r.lane_to[l]]]
		if others.size() < 2 or r.node_lights[r.arm_node[r.lane_to[l]]] == ParisRoads.FREE:
			continue
		for t in r.turns[l]:
			for m in others:
				if r.lane_to[m] == r.lane_to[l] or bad.has(m) or no_room.has(m):
					continue
				var q := Vector2(noses[m].x, noses[m].z)
				for k in range(r.turn_at[t] + 1, r.turn_at[t + 1]):
					var a := r.turn_points[k - 1]
					var b := r.turn_points[k]
					if Geometry2D.get_closest_point_to_segment(q, Vector2(a.x, a.z), Vector2(b.x, b.z)).distance_to(q) < 1.0 and absf(a.y - noses[m].y) < 2.0:
						(no_room if short[m] == 1 else bad)[m] = "(%.0f, %.0f)" % [q.x, q.y]
						break
	check(bad.size() <= 20 and no_room.size() < r.lanes * 0.0052, "whoever waits at a junction is not in the way of the others there (of %d lanes, %d are too short for it, and on %d a car is in the way wherever it waits%s)"
		% [r.lanes, no_room.size(), bad.size(), "" if bad.is_empty() else ": " + ", ".join(bad.values().slice(0, 6))])
	# The lanes that begin or end at the same junction can lead through there, too: on the Place de Dublin whoever came from the Rue de Turin drove into those who waited in the Rue de Léningrad.
	var begin := {}
	for l in r.lanes:
		var n := r.arm_node[r.lane_from[l]]
		if not begin.has(n):
			begin[n] = PackedInt32Array()
		begin[n].append(l)
	# But the short pieces keep room for a second car, or it would stand on the junction behind.
	var crossed := {}
	for m in r.lanes:
		var n := r.arm_node[r.lane_to[m]]
		if r.length_of(m) - r.lane_back[m] < 11.4 or r.node_lights[n] == ParisRoads.FREE or r.turns[m].is_empty():
			continue
		var q := Vector2(noses[m].x, noses[m].z)
		for out in 2:
			for o: int in (begin.get(n, PackedInt32Array()) if out else ends[n]):
				if o == m or r.lane_to[o] == r.lane_to[m] or out and r.lane_from[o] == r.lane_to[m]:
					continue
				# The first or the last 20 m of it.
				var far := 0.0
				var k := r.lane_at[o] + 1 if out else r.lane_at[o + 1] - 1
				while k > r.lane_at[o] and k < r.lane_at[o + 1] and far < 20.0:
					var a := r.lane_points[k - 1]
					var b := r.lane_points[k]
					if Geometry2D.get_closest_point_to_segment(q, Vector2(a.x, a.z), Vector2(b.x, b.z)).distance_to(q) < 1.0 and absf(a.y - noses[m].y) < 2.0:
						crossed[m] = "(%.0f, %.0f)" % [q.x, q.y]
					far += a.distance_to(b)
					k += 1 if out else -1
	check(crossed.size() <= r.lanes * 0.0006, "nor of those on the lanes that lead there and away (%d in the way%s)" % [crossed.size(), "" if crossed.is_empty() else ": " + ", ".join(crossed.values().slice(0, 6))])


## Drivers wait for whoever is on a turn that gets in their way. Two turns that pass well clear of each other must not count as such, or junctions let one car through at a time.
func _check_ways_apart(r: ParisRoads) -> void:
	var pairs := 0
	var clear := PackedStringArray()
	for t in r.turn_from.size():
		var way := r.turn_points.slice(r.turn_at[t], r.turn_at[t + 1])
		for i in range(r.against_at[t], r.against_at[t + 1]):
			var u := r.against[i]
			if u < t:
				continue
			pairs += 1
			if r.turn_to[u] != r.turn_to[t] and not _ways_meet(way, r.turn_points.slice(r.turn_at[u], r.turn_at[u + 1])):
				clear.append("(%.0f, %.0f)" % [way[0].x, way[0].z])
	check(pairs > 50000 and clear.size() < 25, "nobody waits for a car that passes well clear (of %d pairs of turns %d lie more than 3 m apart: %s)" % [pairs, clear.size(), ", ".join(clear.slice(0, 5))])


## Whether two ways come closer than 3 m, seen from above, by the places they are drawn through.
func _ways_meet(one: PackedVector3Array, other: PackedVector3Array) -> bool:
	for p in one:
		for q in other:
			var d := q - p
			if d.x * d.x + d.z * d.z < 9.0:
				return true
	return false


## Where two ways of the ring road and its slip roads run together (tools/paris/merges.py), those on both must know of it, and mean the same place.
func _check_meets(r: ParisRoads) -> void:
	var count := 0
	var wrong := {}
	for way: int in r.meets:
		for m: ParisRoads.Meet in r.meets[way]:
			count += 1
			var a := _place_on_way(r, way, m.at)
			var b := _place_on_way(r, m.other, m.there)
			var back: Array = (r.meets.get(m.other, []) as Array).filter(func(o: ParisRoads.Meet) -> bool: return o.other == way)
			if Vector2(a.x - b.x, a.z - b.z).length() > 2.5 or absf(a.y - b.y) > 2.0 or m.till < m.at or back.size() != 1 or back[0].at != m.there or back[0].first != -m.first:
				wrong[way] = "(%.0f, %.0f)" % [a.x, a.z]
	# Every two turns that end in the same lane: either they meet, or the car on one of them has met those from the other lane before.
	var into := {}
	for t in r.turn_from.size():
		if r.lane_fast[r.turn_from[t]] > 0 and r.lane_fast[r.turn_to[t]] > 0 and r.node_lights[r.arm_node[r.lane_to[r.turn_from[t]]]] == ParisRoads.FREE:
			if not into.has(r.turn_to[t]):
				into[r.turn_to[t]] = []
			into[r.turn_to[t]].append(t)
	var meet := func(a: int, b: int) -> bool: return (r.meets.get(a, []) as Array).any(func(m: ParisRoads.Meet) -> bool: return m.other == b)
	var pairs := 0
	var missed := {}
	for those: Array in into.values():
		for i in those.size():
			for k in i:
				var a: int = those[i]
				var b: int = those[k]
				if r.turn_from[a] == r.turn_from[b]:
					continue
				pairs += 1
				if not (meet.call(r.lanes + a, r.lanes + b) or meet.call(r.lanes + a, r.turn_from[b]) or meet.call(r.lanes + b, r.turn_from[a]) or meet.call(r.turn_from[a], r.turn_from[b])):
					var p := r.lane_points[r.lane_at[r.turn_to[a]]]
					missed[a] = "(%.0f, %.0f)" % [p.x, p.z]
	check(count > 400 and wrong.is_empty(), "at %d places of the ring road and its slip roads two ways run together, and both sides know where (wrong at %d: %s)" % [count / 2, wrong.size(), ", ".join(wrong.values().slice(0, 5))])
	check(pairs > 150 and missed.is_empty(), "all %d lanes that run into another there are among them (not at %d: %s)" % [pairs, missed.size(), ", ".join(missed.values().slice(0, 5))])


## The place `along` meters from the start of a lane, or of a turn (the number of lanes + its own).
func _place_on_way(r: ParisRoads, way: int, along: float) -> Vector3:
	if way < r.lanes:
		return r.place_on(way, along)[0]
	var t := way - r.lanes
	for i in range(r.turn_at[t] + 1, r.turn_at[t + 1]):
		var a := r.turn_points[i - 1]
		var b := r.turn_points[i]
		var long := Vector2(b.x - a.x, b.z - a.z).length()
		if long >= along:
			return a.lerp(b, along / long)
		along -= long
	return r.turn_points[r.turn_at[t + 1] - 1]


## Two cars come to such a place at the same moment. One must let the other go first, and neither may touch the other or stay behind. Until 2026-12-30 those who joined drove into those already there.
func _check_zip(tr: ParisTraffic) -> void:
	var r := tr.roads
	var lights := r.node_lights.duplicate()
	r.node_lights.fill(ParisRoads.FREE)      # no waiting for a green light at the end of a motorway
	var count := tr.target_count
	tr.clear()
	tr.rng.seed = 5
	var runs := 0
	var touched := {}
	var late := {}
	var ways := r.meets.keys()
	ways.sort()
	for way: int in ways:
		for m: ParisRoads.Meet in r.meets[way]:
			if way > m.other or (way + m.other) % 2 == 0:      # every other one will do
				continue
			var a := _on_the_way_to(tr, way, m.at, 45.0)
			var b := _on_the_way_to(tr, m.other, m.there, 45.0 + 3.0 * (runs % 3))
			# Where both come along the same lane, they are one behind the other from the start.
			# They start at the speed of their road: right behind a slower one nobody could brake in time.
			var behind := a != null and b != null and a.fwd.dot(b.fwd) > 0.95 and absf((b.pos - a.pos).cross(a.fwd).y) < 1.0 and absf(a.speed - b.speed) > 4.0 and a.pos.distance_to(b.pos) < 15.0
			if a != null and b != null and not behind and not TrafficManager._boxes_overlap(a.pos, a.fwd, a.half_length + 2.0, a.half_width, b.pos, b.fwd, b.half_length + 2.0, b.half_width):
				runs += 1
				var p := _place_on_way(r, way, m.at)
				var done := false
				for k in 60 * 20:
					tr.time += 1.0 / 60.0
					for ai: ParisDriver in [a, b]:
						if (k + ai.id) % 6 == 0:
							ai.think(0.1)
						ai.roll(1.0 / 60.0)
						tr._grid_update(ai)
					if TrafficManager._boxes_overlap(a.pos, a.fwd, a.half_length - 0.2, a.half_width - 0.15, b.pos, b.fwd, b.half_length - 0.2, b.half_width - 0.15):
						touched[way] = "(%.0f, %.0f)" % [p.x, p.z]
					done = a.gone or b.gone or not a._stretches.any(func(s: ParisDriver.Stretch) -> bool: return s.way == way) and not b._stretches.any(func(s: ParisDriver.Stretch) -> bool: return s.way == m.other)
					if done:
						break
				if not done:
					late[way] = "(%.0f, %.0f)" % [p.x, p.z]
			for ai: ParisDriver in [a, b]:
				if ai != null:
					ai.release_junctions()
					tr._grid_remove(ai)
	check(runs > 100 and touched.is_empty(), "where two ways of the ring road run together, cars fall in one behind the other (%d times, they touched %d times: %s)" % [runs, touched.size(), ", ".join(touched.values().slice(0, 5))])
	check(late.is_empty() and tr.coming.is_empty(), "and both get past (not at %d: %s)" % [late.size(), ", ".join(late.values().slice(0, 5))])
	r.node_lights = lights
	# A car that has just turned up and still had to get going was hit from behind by those who do 70 km/h there.
	tr.focus = Vector3(2153.0, 0.0, -5067.0)
	tr.target_count = 60
	tr.prefill()
	var there := 0
	var slow := 0
	for d: ParisDriver in tr.drivers:
		var lane: int = r.turn_from[(d.pending[0] as ParisDriver.Way).turn] if not d.pending.is_empty() else d.lane
		var arm := r.lane_to[lane]
		var node := r.arm_node[arm]
		var red := r.node_lights[node] == ParisRoads.LIGHTS and r.light(node, r.arm_phase[arm], tr.time) == ParisRoads.RED      # whoever comes to one starts slower, on purpose
		# How far a driver looks ahead depends on the speed: asked at the lower one, it no longer saw the car it had slowed down for.
		var speed := d.speed
		d.speed = minf(d.cruise, d._speed_limit_ahead())
		if r.lane_fast[lane] > 0 and not red and tr.gap_ahead_driver(d) == INF:
			there += 1
			slow += int(speed < d.speed - 0.1)
		d.speed = speed
	check(there > 10 and slow == 0, "new cars on the ring road are up to speed from the start (%d of %d are not)" % [slow, there])
	tr.clear()
	tr.target_count = count


## A driver `back` meters before the place `at` on a way of the ring road, who will go there. Null if there is none.
func _on_the_way_to(tr: ParisTraffic, way: int, at: float, back: float) -> ParisDriver:
	var r := tr.roads
	var lane := way if way < r.lanes else r.turn_from[way - r.lanes]
	var along := at - back + (0.0 if way < r.lanes else r.length_of(lane))
	while along < 0.0:
		var before := -1
		for l in r.lanes_near(r.lane_points[r.lane_at[lane]], 120.0):
			for t in r.turns[l]:
				if r.turn_to[t] == lane and r.lane_fast[l] > 0 and r.turn_kind[t] != ParisRoads.BACK:
					before = t
		if before < 0:
			along = 0.0
			break
		for i in range(r.turn_at[before] + 1, r.turn_at[before + 1]):
			along += r.turn_points[i].distance_to(r.turn_points[i - 1])
		lane = r.turn_from[before]
		along += r.length_of(lane)
	for i in 60:      # They choose their way at random.
		var ai := tr._new_driver("fiesta", Color.WHITE) as ParisDriver
		ai.start_on(tr, lane, minf(along, r.length_of(lane) - 0.5))
		while ai.pending.size() < 6 and not ai._ends:
			ai._plan_segment()
		if ai._stretches.any(func(s: ParisDriver.Stretch) -> bool: return s.way == way):
			ai.speed = minf(ai._speed_limit_ahead(), 20.0)
			ai.target_speed = ai.speed
			tr._grid_update(ai)
			return ai
	return null


## Where cars could lock each other up between two junctions (tools/paris/groups.py), a driver must know who passes at the others.
func _check_groups(r: ParisRoads) -> void:
	var wrong := 0
	var into := {}                       # junction -> the turns that begin there
	for t in r.turn_from.size():
		var n := r.arm_node[r.lane_to[r.turn_from[t]]]
		if not into.has(n):
			into[n] = PackedInt32Array()
		into[n].append(t)
	var missed := {}
	for l in r.lanes:
		if r.lane_inner[l] == 0:
			continue
		var a := r.arm_node[r.lane_from[l]]
		var b := r.arm_node[r.lane_to[l]]
		wrong += int(a == b or r.length_of(l) > 7.1 or r.lane_fast[l] != 0)
		for t: int in into.get(a, []):
			var those: PackedInt32Array = r.turn_beside.get(t, PackedInt32Array())
			for u: int in into.get(b, []):
				if r.turn_to[t] != r.turn_from[u] and r.turn_to[u] != r.turn_from[t] and not those.has(u) and _turns_cross(r, t, u):
					missed[t] = "(%.0f, %.0f)" % [r.node[a].x, r.node[a].z]
	check(r.lane_inner.count(1) > 300 and wrong == 0, "on %d pieces of street between two junctions cars could lock each other up (%d of them are long enough to wait there)" % [r.lane_inner.count(1), wrong])
	var some := func(at: Vector3) -> int: return Array(r.lanes_near(at, 60.0)).filter(func(l: int) -> bool: return r.lane_inner[l] == 1).size()
	check(some.call(Vector3(-265.0, 0.0, 3680.0)) > 0 and some.call(Vector3(4770.0, 0.0, 2300.0)) == 0, "by the Parc Montsouris, but not on Avenue Daumesnil, where asking for the whole way let fewer cars through")
	check(r.turn_beside.size() > 300 and missed.is_empty(), "drivers there know the ways across the next junction that cross theirs (not at %d: %s)" % [missed.size(), ", ".join(missed.values().slice(0, 5))])


## Do two turns cross at the same height?
func _turns_cross(r: ParisRoads, t: int, u: int) -> bool:
	for i in range(r.turn_at[t] + 1, r.turn_at[t + 1]):
		var a := r.turn_points[i - 1]
		var b := r.turn_points[i]
		for k in range(r.turn_at[u] + 1, r.turn_at[u + 1]):
			var c := r.turn_points[k - 1]
			var d := r.turn_points[k]
			if absf(a.y - c.y) < 2.0 and Geometry2D.segment_intersects_segment(Vector2(a.x, a.z), Vector2(b.x, b.z), Vector2(c.x, c.z), Vector2(d.x, d.z)) != null:
				return true
	return false


func _check_paris_lights(map: ParisMap) -> void:
	var r := map.roads
	var both := 0
	var lit := 0
	var around := 0
	for n in r.node.size():
		if r.node_lights[n] != ParisRoads.LIGHTS:
			continue
		lit += 1
		if r.node_first[n] == int(ParisRoads.CYCLE):
			around += 1      # Whoever is on a circle has no light, only those who come to it.
			continue
		for t in range(0, 46):
			if r.light(n, 0, t) != ParisRoads.RED and r.light(n, 1, t) != ParisRoads.RED:
				both += 1
	var free := {}
	for name: String in CIRCLES:
		for l: int in _lanes_around(r, CIRCLES[name]):
			free[r.arm_node[r.lane_to[l]]] = r.node_lights[r.arm_node[r.lane_to[l]]] == ParisRoads.LIGHTS
	check(lit > 1000 and both == 0 and around == free.values().count(true), "traffic lights let one street go at a time, but for the %d around the large roundabouts" % around)
	# Every street that cars come from gets its green, and people the time to cross while it is red.
	var stuck := 0
	var hasty := 0
	var crossed := {}
	for i in range(2, r.links.size(), 3):
		if r.links[i] >= 0 and r.node_lights[r.arm_node[r.links[i]]] == ParisRoads.LIGHTS:
			crossed[r.links[i]] = true
	for l in r.lanes:
		var arm := r.lane_to[l]
		var n := r.arm_node[arm]
		if r.node_lights[n] == ParisRoads.LIGHTS and (r.node_first[n] if r.arm_phase[arm] == 0 else r.node_second[n]) < 9:
			stuck += 1
	for arm: int in crossed:
		var longest := 0.0
		for t in range(0, 46):
			longest = maxf(longest, r.red_for(r.arm_node[arm], r.arm_phase[arm], t))
		hasty += int(longest < r.arm_a[arm].distance_to(r.arm_b[arm]) / 1.3 + 3.0)
	check(stuck == 0, "every lane that ends at a light gets green (%d don't)" % stuck)
	check(hasty == 0, "people have the time to cross at %d crosswalks with lights (not at %d)" % [crossed.size(), hasty])
	# Two streets that cross each other straight on have green together only where five or more meet, and no other way is better.
	var crossing := {}
	for t in r.turn_from.size():
		var arm := r.lane_to[r.turn_from[t]]
		if r.turn_kind[t] != ParisRoads.STRAIGHT or r.node_lights[r.arm_node[arm]] != ParisRoads.LIGHTS:
			continue
		var along := (r.arm_b[arm] - r.arm_a[arm]).normalized()
		for i in range(r.against_at[t], r.against_at[t + 1]):
			var other := r.against[i]
			var from := r.lane_to[r.turn_from[other]]
			if r.turn_kind[other] == ParisRoads.STRAIGHT and r.arm_phase[from] == r.arm_phase[arm] and r.turn_to[other] != r.turn_to[t] and along.cross((r.arm_b[from] - r.arm_a[from]).normalized()).length() > 0.64:
				crossing[r.arm_node[arm]] = true
	check(crossing.size() < lit * 0.0075, "two streets that cross have green together at %d of %d junctions" % [crossing.size(), lit])
	# Where there is little room between two lights, those who leave the first one find the second one green.
	var arrive := 0
	var pass_on := 0
	for t in r.turn_from.size():
		var a := r.lane_to[r.turn_from[t]]
		var between := r.turn_to[t]
		var b := r.lane_to[between]
		var n := r.arm_node[a]
		var m := r.arm_node[b]
		if r.turn_kind[t] != ParisRoads.STRAIGHT or r.length_of(between) > 30.0 or n == m or r.node_lights[n] != ParisRoads.LIGHTS or r.node_lights[m] != ParisRoads.LIGHTS:
			continue
		var takes := 2.0 + r.length_of(between) / r.lane_speed[between]
		for s in range(0, 46):
			if r.light(n, r.arm_phase[a], s) == ParisRoads.GREEN:
				arrive += 1
				pass_on += int(r.light(m, r.arm_phase[b], s + takes) == ParisRoads.GREEN)
	check(arrive > 1000 and pass_on > arrive * 0.65, "whoever leaves a light and has less than 30 m to the next one finds it green in %.0f%% of all cases" % (100.0 * pass_on / arrive))
	var astray := 0
	var lying := PackedStringArray()
	var lanes_in := {}
	for l in r.lanes:
		lanes_in[r.lane_to[l]] = true
	var arms := {}
	for a in r.arm_node.size():
		if not arms.has(r.arm_node[a]):
			arms[r.arm_node[a]] = PackedInt32Array()
		arms[r.arm_node[a]].append(a)
	for i in range(0, map.signals.size(), ParisSignals.CELL):
		var at := Vector3(map.signals[i], 0.0, map.signals[i + 2])
		var n := int(map.signals[i + 4])
		# street_things.py puts a light 2.4 m back and less than 4 m to the side of a crossing.
		# At (2712, 3210) this is 60 m from the centre of the junction.
		var to_crossing := INF
		var nearest := INF
		var phase := -1
		for a: int in arms.get(n, PackedInt32Array()):      # its own street is the one along which it looks
			var across := r.arm_a[a] - r.arm_b[a]
			var turned := 50.0 * (1.0 - sin(atan2(-across.z, across.x) - map.signals[i + 3]))
			for end: Vector3 in [r.arm_a[a], r.arm_b[a]]:
				var d := Vector2(at.x - end.x, at.z - end.z).length() + turned
				to_crossing = minf(to_crossing, d)
				if a in lanes_in and d < nearest:
					nearest = d
					phase = r.arm_phase[a]
		if to_crossing > 5.0:
			astray += 1
		if phase >= 0 and phase != r.signals[i / ParisSignals.CELL]:        # at the edge of the map a few junctions have lights but no traffic
			lying.append("(%.0f, %.0f)" % [at.x, at.z])
	check(map.signals.size() > 1000 and astray == 0, "%d lights stand at their junctions" % (map.signals.size() / ParisSignals.CELL))
	check(lying.is_empty(), "and show what holds for their street (%d don't%s)" % [lying.size(), "" if lying.is_empty() else ": " + ", ".join(lying)])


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
			# One on a bridge is in nobody's way below it.
			if Geometry2D.segment_intersects_segment(a, b, map.roads.walk[links[l]], map.roads.walk[links[l + 1]]) != null and r[i + 1] - map.ground_height(a.x, a.y) < 2.5:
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
	game.args = {"city": "invented", "car": "fiesta"}
	root.add_child(game)
	game.at_once = true
	await frames(60)
	var p: Player = game.player
	var body := p.visual as Person
	var crowd: CrowdView = game.peds._view
	check(crowd._near.size() > 0 and crowd._near.size() <= CrowdView.SKELETONS,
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
	_check_wardrobe()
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
	check(not game.hud.visible and not menu.main.is_visible_in_tree(), "the HUD and the menu stay out of the way")
	var screen := root.get_visible_rect().size
	var margin := Vector2(CityMap.BESIDE, CityMap.ABOVE)
	check(city_map.get_global_rect().is_equal_approx(Rect2(margin, screen - margin - Vector2(CityMap.BESIDE, CityMap.BELOW))), "the map leaves room for the margin of the sheet")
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
	var corner := area.position + Vector2(1.0, 1.0)
	check(city_map.square_of(corner) == "A 1" and city_map.square_of(corner + Vector2(CityMap.SQUARE * 2.0, CityMap.SQUARE * 8.0)) == "J 3", "the squares count from the north-west, without the letter I")
	await _tap(KEY_T)
	await frames(10)
	check(_snapshot(game) == before, "the city stands still and T cannot change the time")
	await _tap(close_key)
	check(not paused and not menu.visible and game.hud.visible and _snapshot(game) != before,
			"%s returns straight to the moving game with its HUD" % OS.get_keycode_string(close_key))


## C goes from near to medium to far, and nothing else changes the distance. The car stands still.
func _check_camera_distance(rig: CameraRig) -> void:
	var length := func() -> int: return roundi(rig.arm.spring_length * 10.0)
	Settings.camera_distance = 1
	await frames(180)
	var seen: Array[int] = [length.call()]
	var saved: Array[int] = []
	for i in 3:
		await _tap(KEY_C)
		await frames(180)
		seen.append(length.call())
		Settings.camera_distance = -1
		Settings.load_saved()
		saved.append(Settings.camera_distance)
	var near := roundi(CameraRig.whole(rig.target) * 10.0)
	check(near > 45 and near < 55 and seen == [68, 100, near, 68] and saved == [2, 0, 1], "C goes from medium to far, near and back, and each is saved (%s dm)" % [seen])
	var v := rig.target as Vehicle
	await _tap(KEY_C)
	await _tap(KEY_X)
	await frames(240)
	rig.follow(v, true)
	await frames(60)
	check(length.call() == 100, "it stays far after X, and in the next car")
	rig.vehicle_mode = false
	await _tap(KEY_C)
	check(Settings.camera_distance == 2, "on foot C does nothing")
	rig.vehicle_mode = true
	Settings.camera_distance = 1
	Settings.save()


## The pause menu, through real key events, while everything is moving.
func _check_pause(game: Node) -> void:
	var menu: PauseMenu = game.pause_menu
	await _tap(KEY_ESCAPE)
	check(menu.visible and paused, "Esc opens the pause menu")
	await _tap(KEY_M)
	check(menu.main.has_focus() and menu.main.chosen() == "Reprendre" and not menu.city_map.is_visible_in_tree(), "M leaves the pause menu alone")
	check(menu.main.read(13).strip_edges() == "1  Reprendre" and menu.main.read(23).contains("ENVOI") and menu.main.read(11).ends_with(game.hud.time), "the Minitel shows its page")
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
	check(not menu.visible and not paused, "Enter goes on with the game")
	await _tap(KEY_ESCAPE)
	await _tap(KEY_AMPERSAND, KEY_1)
	await _tap(0xE9 as Key, KEY_2)
	check(menu.main.chosen() == "Plan et itinéraire" and not menu.city_map.visible, "a number chooses its line, on a French keyboard too, and does nothing yet")
	await _tap(KEY_ENTER)
	check(paused and menu.city_map.is_visible_in_tree() and not menu.main.visible, "Enter opens the map from there")
	await _tap(KEY_M)
	check(not paused and not menu.visible and game.hud.visible, "and M leads back to the game")

	# With a gamepad: the stick moves once per push, and A acts when it is let go, or the player would jump with it.
	await _tap(KEY_ESCAPE)
	var lines: Array[int] = []
	for push: float in [0.8, 1.0, 0.0, 1.0, 0.0, -1.0, -0.9, 0.0, -1.0, 0.0]:
		var stick := InputEventJoypadMotion.new()
		stick.axis = JOY_AXIS_LEFT_Y
		stick.axis_value = push
		Input.parse_input_event(stick)
		await process_frame
		await process_frame
		lines.append(menu.main.at)
	check(lines == [1, 1, 1, 2, 2, 1, 1, 1, 0, 0], "a push of the stick goes one line on %s" % [lines])
	var a := InputEventJoypadButton.new()
	a.button_index = JOY_BUTTON_A
	a.pressed = true
	Input.parse_input_event(a)
	await process_frame
	await process_frame
	var waits := paused
	a = a.duplicate()
	a.pressed = false
	Input.parse_input_event(a)
	await process_frame
	await process_frame
	check(waits and not paused and not menu.visible, "A chooses when it is let go")
	# The mouse may lie above a line when the menu comes. It chooses once it moves.
	await _tap(KEY_ESCAPE)
	var chosen: Array[int] = []
	for y: float in [0.5, 0.5, 0.7]:
		var move := InputEventMouseMotion.new()
		move.position = menu.main._glass.position + (Minitel.MARGIN + Vector2(12.0, 17.0 + y) * Minitel.DOTS) * Minitel.DOT
		menu.main._gui_input(move)
		chosen.append(menu.main.at)
	check(chosen == [0, 0, 2], "a mouse at rest chooses nothing, a moving one does %s" % [chosen])
	await _tap(KEY_ESCAPE)

	# Settings, with the keyboard alone.
	Settings.auto_center = false
	await _tap(KEY_ESCAPE)
	await _tap(KEY_DOWN)
	await _tap(KEY_DOWN)
	await _tap(KEY_ENTER)
	var page := menu.settings
	check(page.is_visible_in_tree() and not menu.main.visible and page.has_focus() and page.chosen() == "Recentrage automatique", "Down and Enter open the settings, on the first one")
	await _tap(KEY_M)
	check(page.at == 0 and page.is_visible_in_tree() and not menu.city_map.is_visible_in_tree(), "M leaves settings alone")
	await _tap(KEY_ENTER)
	var changed := Settings.auto_center and page.read(5).ends_with(" oui")
	Settings.auto_center = false
	Settings.load_saved()
	check(changed and Settings.auto_center, "Enter switches auto-center on, and it is saved")
	await _tap(KEY_ENTER)
	Settings.load_saved()
	check(not Settings.auto_center and page.read(5).ends_with(" non"), "and off again")
	await _tap(KEY_DOWN)
	check(page.chosen() == "Distance au volant", "Down goes to the distance of the camera")
	var picked: Array[int] = []
	for key: Key in [KEY_ENTER, KEY_RIGHT, KEY_LEFT, KEY_LEFT]:
		await _tap(key)
		Settings.camera_distance = -1
		Settings.load_saved()
		picked.append(Settings.camera_distance)
	check(picked == [2, 0, 2, 1] and page.chosen() == "Distance au volant" and page.read(6).ends_with("< moyenne >"), "Enter, Left and Right go through near, medium and far, saved each time %s" % [picked])
	await _tap(KEY_3)
	var loud := AudioServer.get_bus_volume_db(0)
	await _tap(KEY_LEFT)
	var softer := Settings.volume
	Settings.volume = 80
	Settings.load_saved()
	check(page.chosen() == "Volume" and softer == 75 and Settings.volume == 75 and AudioServer.get_bus_volume_db(0) < loud, "Left turns the volume down, and it is saved")
	await _tap(KEY_ENTER)
	check(Settings.volume == 75, "Enter leaves it alone")
	var cell := func(column: int, row: int) -> Vector2: return page._glass.position + (Minitel.MARGIN + (Vector2(column, row) + Vector2(0.5, 0.5)) * Minitel.DOTS) * Minitel.DOT
	check(page.cell_at(cell.call(12, 9)) == Vector2i(12, 9), "the mouse finds its character")
	await _mouse_click(page, cell.call(MinitelMenu._bar_from() + 9, 9), MOUSE_BUTTON_LEFT)
	var half := Settings.volume
	await _mouse_drag(page, cell.call(MinitelMenu._bar_from() + 9, 9), cell.call(MinitelMenu._bar_from() + 15, 9))
	check(half == 50 and Settings.volume == 80, "so does a click on the bar, or pulling it (%d, %d)" % [half, Settings.volume])
	await _mouse_click(page, cell.call(8, 12), MOUSE_BUTTON_LEFT)
	Settings.flying = not Settings.flying
	Settings.load_saved()
	var grounded := not Settings.flying and page.chosen() == "Voitures volantes"
	await _tap(KEY_ENTER)
	check(grounded and Settings.flying, "a click switches flying off, and Enter on again")
	await _tap(KEY_UP)
	await _tap(KEY_UP)
	await _tap(KEY_UP)
	await _tap(KEY_UP)
	check(page.chosen() == "Captures annotées", "Up goes from the first setting to the last (%s)" % page.chosen())
	await _tap(KEY_ESCAPE)
	check(menu.visible and not page.visible and menu.main.has_focus() and menu.main.chosen() == "Réglages", "Esc goes back to the pause menu")
	await _tap(KEY_ENTER)
	await _mouse_click(page, cell.call(34, 24), MOUSE_BUTTON_LEFT)
	check(menu.main.is_visible_in_tree() and not page.visible, "and so does a click on Sommaire")
	await _tap(KEY_ESCAPE)
	check(not menu.visible and not paused, "and Esc again to the game")
	_check_pages([menu.main, page])
	_check_ticket()
	var broken := FileAccess.open(Settings.path, FileAccess.WRITE)
	broken.store_string("[camera]\nauto_center=\"maybe\"\ncamera_distance=7\n")
	broken.close()
	Settings.load_saved()
	check(not Settings.auto_center and Settings.camera_distance == 2, "nonsense in the settings file is ignored, or brought within its limits")
	Settings.camera_distance = 1


## Whether everything on the pages of the Minitel has room there, and can be written with its characters.
func _check_pages(pages: Array) -> void:
	var wrong := []
	var used := ""
	for page: MinitelMenu in pages:
		for l in page._lines:
			var right: String = l["shows"].call() if (l["shows"] as Callable).is_valid() else ""
			if (MinitelMenu.FROM + 4 + String(l["name"]).length() + 1 + right.length() + (MinitelMenu.BAR + 2 if l.has("gauge") else 0)) > MinitelMenu.TO - 1:
				wrong.append(l["name"])
			if Minitel.in_rows(l["help"], MinitelMenu.TO - MinitelMenu.FROM - 1).size() > MinitelMenu.HELP_ROWS or not l["help"].is_empty() and l["row"] >= MinitelMenu.HELP - 1:
				wrong.append(l["help"])
			used += l["name"] + l["help"] + right
	check(wrong.is_empty(), "every setting and its explanation has room on the page %s" % [wrong])
	for kind: String in VehicleFactory.KINDS:
		used += Commands.label_of(kind)
	var absent := _not_on_minitel(used)
	check(absent.is_empty(), "the Minitel has every character of its pages and of the vehicles %s" % [absent])


## The métro ticket of the loading screen: what the game lays on it goes where tools/ticket.py left room, and the engine shows the same picture before.
func _check_ticket() -> void:
	var picture: Image = (load(MetroTicket.FILE) as Texture2D).get_image()
	var middle := (MetroTicket.SCREEN - MetroTicket.PICTURE / MetroTicket.DETAIL) * 0.5
	var there := func(p: Vector2) -> Color:      # a place on the ticket with its back up, from its middle
		var px := (Transform2D(deg_to_rad(-MetroTicket.TURNED), MetroTicket.MIDDLE) * p - middle) * MetroTicket.DETAIL
		return picture.get_pixelv(Vector2i(px))
	var half := MetroTicket.SIZE * 0.5
	var wrong := []
	for corner: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(-1, 1), Vector2(1, 1)]:
		var on: Color = there.call(corner * (half - Vector2.ONE * 8.0))
		if on.a < 0.99 or on.r < 0.7 or on.b > on.r * 0.6:
			wrong.append("no yellow card in the corner %s: %s" % [corner, on])
		if corner != Vector2(-1, -1) and (there.call(corner * (half + Vector2.ONE * 4.0)) as Color).r > 0.3:      # there lies the other one
			wrong.append("still card beyond the corner %s" % corner)
	# The card is less blue where the stripe will be.
	var top := (MetroTicket.AT_STRIPE - 0.5) * MetroTicket.SIZE.y
	var deep := MetroTicket.STRIPE.size.y / MetroTicket.DETAIL
	for row: Array in [[top - 4.0, false], [top + 4.0, true], [top + deep - 4.0, true], [top + deep + 4.0, false]]:
		var sum := Color(0, 0, 0)
		for i in 60:
			sum += there.call(Vector2((i / 59.0 - 0.5) * (MetroTicket.SIZE.x - 30.0), row[0]))
		if (sum.b < sum.r * 0.34) != row[1]:
			wrong.append("the stripe's place ends elsewhere: %.1f" % row[0])
	if absf(MetroTicket.STRIPE.size.x / MetroTicket.DETAIL - MetroTicket.SIZE.x) > 1.0:
		wrong.append("the stripe is not as long as the ticket")
	for part: Rect2 in [MetroTicket.STRIPE, MetroTicket.BARS, MetroTicket.DOT]:
		var box := Rect2i(part)
		var used := picture.get_region(box.grow(3)).get_used_rect()
		if used.position.x < 3 or used.position.y < 3 or used.end.x > box.size.x + 3 or used.end.y > box.size.y + 3 or used.size.x < box.size.x * 0.8:
			wrong.append("%s is not what lies in %s" % [part, used])
	if absf(picture.get_pixelv(Vector2i(MetroTicket.STRIPE.position) + Vector2i(5, 5)).get_luminance() - MetroTicket.BROWN.get_luminance()) > 0.1:
		wrong.append("the stripe has another colour")
	check(wrong.is_empty(), "the ticket lies where the script draws on it, or run tools/ticket.py and copy its numbers %s" % [wrong])
	var boot: Image = (load(ProjectSettings.get_setting("application/boot_splash/image")) as Texture2D).get_image()
	var zoom := boot.get_width() / MetroTicket.SCREEN.x
	var off := 0.0
	for y in range(10, boot.get_height(), 20):
		for x in range(10, boot.get_width(), 20):
			var px := Vector2i((Vector2(x + 0.5, y + 0.5) / zoom - middle) * MetroTicket.DETAIL)
			var c := picture.get_pixelv(px) if Rect2i(Vector2i.ZERO, Vector2i(MetroTicket.PICTURE)).has_point(px) else Color(0, 0, 0, 0)
			off += absf(c.r * c.a - boot.get_pixel(x, y).r)
	off /= (boot.get_width() / 20) * (boot.get_height() / 20)
	check(off < 0.02 and is_equal_approx(boot.get_height() / zoom, MetroTicket.SCREEN.y) and ProjectSettings.get_setting("application/boot_splash/bg_color") == Color.BLACK,
		"the engine shows the same ticket before the first script runs (%.4f off)" % off)


## The characters of a text that tools/minitel.py has not drawn.
func _not_on_minitel(text: String) -> Array:
	var used := {}
	for c in text:
		used[c] = true
	var letters := Minitel.FONT.get_image()
	return used.keys().filter(func(c: String) -> bool:
		var code := Minitel.code_of(c)
		return c not in " \n?" and (code == 0x3F or _is_dark(letters.get_region(Rect2i(code % 16 * 8, code / 16 * 10, 8, 10)))))


func _is_dark(picture: Image) -> bool:
	for y in picture.get_height():
		for x in picture.get_width():
			if picture.get_pixel(x, y).r > 0.5:
				return false
	return true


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
		var siren_title := "horn_" + String(preset.get("siren", preset.get("horn", samples)))
		for req: String in [horn_title, siren_title, door_title, starter_title]:
			if not Sound._files.has(req):
				bad.append(req)
	for title: String in ["roll", "wind", "skid", "scrape", "reverse",
			"horn_rolltop", "horn_small", "horn_coupe", "horn_german", "horn_italian", "horn_van", "horn_landau", "horn_firemen"]:
		if Sound.file(title).loop_mode != AudioStreamWAV.LOOP_FORWARD or _seam(Sound.file(title)) > 1.0:
			bad.append(title)
	for title: String in ["pop", "shift"]:
		if Sound.count(title) < 2:
			bad.append(title)
	check(bad.is_empty(), "every loop runs into its start without a click, in whole turns of the engine %s" % [bad])

	for kind: String in VehicleFactory.PRESETS:
		_check_gears(kind)
	_check_start()
	_check_spin_revs()
	_check_tire_sounds()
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


## Whoever starts with some gas makes the engine roar once, then it idles like any other.
func _check_start() -> void:
	var highest := {}
	var settled := true
	for kind: String in ["targa", "coupe"]:
		var d := Drivetrain.new(VehicleFactory.PRESETS[kind])
		d.start()
		highest[kind] = 0.0
		for i in 60 * 3:
			d.step(1.0 / 60.0, 0.0, 0.0)
			highest[kind] = maxf(highest[kind], d.rpm / d.idle)
		settled = settled and d.rpm < d.idle * 1.05 and d.effort < 0.05 and d.gear == 1
	check(settled and highest["targa"] > 2.4 and highest["coupe"] < 1.8, "the Ferrari roars when it catches (%.1f times its idle), the coupé does not, and both settle down" % highest["targa"])


## Identical road speeds must yield the same shifts and cuts in power, even with the tires spinning.
func _check_spin_revs() -> void:
	var p := VehicleFactory.preset_of("targa")
	var normal := Drivetrain.new(p)
	var spin := Drivetrain.new(p)
	var same := true
	var lift := 0.0
	for i in 480:
		var speed := clampf((i - 30) * 0.15, 0.0, 50.0)
		normal.step(1.0 / 60.0, speed, 1.0)
		spin.step(1.0 / 60.0, speed, 1.0, false, false, 4.0 if i < 390 else 0.0)
		same = same and normal.gear == spin.gear and normal.shifted == spin.shifted and normal.pull == spin.pull
		if i == 29:
			lift = spin.rpm - normal.rpm
	check(lift > 500.0 and absf(spin.rpm - normal.rpm) < 1.0, "wheelspin lifts the Ferrari above clutch revs by %.0f rpm and dies away" % lift)
	check(same and spin.gear > 1, "wheelspin leaves every gear change and cut in power at the same tick")


## Compare the three sounds at the same speed, amount of slip and distance from the listener.
func _check_tire_sounds() -> void:
	var v := VehicleFactory.create("golf1", Color.WHITE)
	v.occupied = true
	v.tires = Vehicle.TireFeedback.new()
	var voice := CarVoice.new(true)
	world.add_child(voice)
	voice.take(v.preset, null, v, 0.0)      # first gear throughout, no downshift during a sample
	var pitch := PackedFloat32Array()
	var revs := PackedFloat32Array()
	for kind in 3:
		v.tires.brake = 8.0 if kind == 0 else 0.0
		v.tires.corner = 8.0 if kind == 1 else 0.0
		v.tires.power = 8.0 if kind == 2 else 0.0
		for i in 45:
			voice.play(1.0 / 60.0, 8.0, 1.0, false, false, 0.6, 1.0)
		pitch.append(voice._skid.pitch_scale)
		revs.append(voice.drivetrain.rpm)
	check(voice._skid.playing and pitch[0] < pitch[1] * 0.9 and pitch[2] > pitch[1] * 1.1,
		"braking sounds lower and spinning higher than sliding sideways (%.2f, %.2f, %.2f)" % [pitch[0], pitch[1], pitch[2]])
	check(absf(revs[0] - revs[1]) < 10.0 and revs[2] > revs[1] + 500.0, "only driving slip lifts the revs heard by the player (%.0f, %.0f, %.0f)" % [revs[0], revs[1], revs[2]])
	voice.play(1.0 / 60.0, 8.0, 1.0, false, true, 0.0, 1.0)
	check(not voice._skid.playing, "the squeal stops on leaving the ground")
	voice.drop()
	voice.queue_free()
	v.free()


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
	await _check_wary_drivers(tm)


## Drivers get out of the way when the player comes at them in their lane, and stay calm when the player keeps to the next one.
func _check_wary_drivers(tm: TrafficManager) -> void:
	tm.target_count = 0
	tm.focus = DOWNTOWN
	var v := VehicleFactory.create("landau", Color.WHITE)
	world.add_child(v)
	v.freeze = true
	tm.keep_vehicle(v)
	tm.player_vehicle = v
	var crashed := 0
	var alarmed := 0
	var off := 0
	var calm := 0
	const TRIES := 10
	for round in TRIES * 2:
		for k in range(tm.drivers.size() - 1, -1, -1):
			tm._remove_driver(tm.drivers[k], k)
		var against := round < TRIES
		var from := Vector2i(floori(DOWNTOWN.x / City.BLOCK), floori(DOWNTOWN.z / City.BLOCK))
		var ai := tm.spawn_car(from, Vector2i(1, 0), round % 2 if against else 0, 14.0, "fiesta")
		tm.focus = ai.pos + ai.fwd * 20.0
		v.place(Vector3(0.0, -50.0, 0.0), Vector3.RIGHT)
		await frames(40)      # until it has a body and drives
		var way := -ai.fwd
		var start := ai.pos + ai.fwd * 52.0 + (Vector3.ZERO if against else -City.right3(Vector2i(1, 0)) * City.LANE_W)
		start.y = v.ride_height + 0.1
		v.place(start, way)
		var feared := false
		for tick in 60 * 5:
			v.global_position = start + way * (tick / 60.0 * 14.0)
			v.linear_velocity = way * 14.0
			await physics_frame
			feared = feared or ai.alarm > 0.0
			if TrafficManager._boxes_overlap(ai.pos, ai.fwd, ai.half_length, ai.half_width, v.global_position, way, v.half_extents.z, v.half_extents.x):
				crashed += 1
				break
		if against:
			alarmed += int(feared)
			off += int(ai.vehicle != null and ai.distance_to_path() > 0.8)
		else:
			calm += int(not feared)
	check(alarmed == TRIES, "drivers see the player coming at them (%d of %d)" % [alarmed, TRIES])
	check(crashed <= 2, "and get out of the way (%d crashes)" % crashed)
	check(off <= 1, "then they go back to their lane (%d did not)" % off)
	check(calm == TRIES, "who keeps to the next lane worries nobody (%d of %d calm)" % [calm, TRIES])
	tm.player_vehicle = null
	tm.unkeep_vehicle(v)
	tm.cars.erase(v)
	tm._forget_obstacle(v)
	v.queue_free()
	await _check_give_way(tm)


## With a siren behind them, drivers pull over, let it pass and return to their lane, and those from a side street wait. Without it they drive on.
func _check_give_way(tm: TrafficManager) -> void:
	var v := VehicleFactory.create("jn90", VehicleFactory.default_color("jn90"))
	world.add_child(v)
	v.freeze = true
	tm.keep_vehicle(v)
	tm.player_vehicle = v
	var east := Vector2i(1, 0)
	var from := Vector2i(floori(DOWNTOWN.x / City.BLOCK), floori(DOWNTOWN.z / City.BLOCK))
	var hit := 0
	var slowed := 0
	var back := 0
	var minded := 0
	for round in 6:
		for k in range(tm.drivers.size() - 1, -1, -1):
			tm._remove_driver(tm.drivers[k], k)
		var on_call := round < 4
		var lane := round % 2
		tm.focus = City.intersection_pos(from) + Vector3(20.0, 0.0, 5.0)
		v.on_call = on_call
		v.linear_velocity = Vector3.ZERO
		v.place(Vector3(0.0, -50.0, 0.0), Vector3.RIGHT)
		var ai := tm.spawn_car(from, east, lane, 14.0, "fiesta")
		await frames(40)      # until it has a body and drives
		# In the inner lane, or on the line between the two: whoever stays in the outer one is in the way too.
		var start := Vector3(ai.pos.x - 38.0, v.ride_height + 0.1, City.intersection_pos(from).z + (City.lane_offset(0) if lane == 0 else City.LANE_W))
		v.place(start, Vector3.RIGHT)
		var struck := false
		var slowest := INF
		var most := 0.0
		for tick in 60 * (10 if on_call else 3):
			v.global_position = start + Vector3.RIGHT * (tick / 60.0 * 15.0)
			v.linear_velocity = Vector3.RIGHT * 15.0
			await physics_frame
			if v.global_position.x < ai.pos.x:
				slowest = minf(slowest, ai.speed)
			most = maxf(most, absf(ai._aside))
			if on_call and TrafficManager._boxes_overlap(ai.pos, ai.fwd, ai.half_length, ai.half_width, v.global_position, Vector3.RIGHT, v.half_extents.z, v.half_extents.x):
				struck = true
			if on_call and v.global_position.x > ai.pos.x + 12.0 and ai.speed > 3.0 and absf(ai._aside) < 0.5:
				break
		if on_call:
			hit += int(struck)
			slowed += int(slowest < 5.5)      # a fast one is still on the way down to AIDriver.PULL_OVER when it goes by
			back += int(ai.speed > 3.0 and absf(ai._aside) < 0.5)
		else:
			minded += int(most > 0.0)
	check(hit == 0 and slowed == 4, "with a siren behind them, drivers pull over and let it by (%d of 4 slow down, %d are in its way)" % [slowed, hit])
	check(back == 4 and minded == 0, "then they return to their lane (%d), and without the siren nobody minds (%d do)" % [back, minded])

	# A driver from the side comes to the junction just before the truck.
	var results := []
	for on_call: bool in [true, false]:
		for k in range(tm.drivers.size() - 1, -1, -1):
			tm._remove_driver(tm.drivers[k], k)
		var middle := City.intersection_pos(from)
		tm.focus = middle
		v.on_call = on_call
		v.linear_velocity = Vector3.RIGHT * 10.0
		v.place(middle + Vector3(-60.0, v.ride_height + 0.1, City.lane_offset(0)), Vector3.RIGHT)
		var ai := tm.spawn_car(from - Vector2i(0, 1), Vector2i(0, 1), 0, 55.0, "fiesta")
		var first := false
		var after := false
		for tick in 60 * 14:
			v.global_position = middle + Vector3(-60.0 + tick / 60.0 * 10.0, v.ride_height + 0.1, City.lane_offset(0))
			v.linear_velocity = Vector3.RIGHT * 10.0
			await physics_frame
			var inside := (ai.pos - middle).z > -City.ROAD_HALF + 1.0
			if inside and v.global_position.x < middle.x + 8.0:
				first = true
			after = after or inside
			if inside:
				break
		results.append([first, after])
	check(results[0] == [false, true] and results[1][0], "at a junction they wait until it is through, and only for the siren (%s)" % [results])
	tm.player_vehicle = null
	tm.unkeep_vehicle(v)
	tm.cars.erase(v)
	tm._forget_obstacle(v)
	v.queue_free()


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

	await _check_wary(pm, tm)

	# A car on the sidewalk scares people away and knocks down the one it hits.
	tm.target_count = 0
	var victim := -1
	for i in pm.state.size():
		if pm.state[i] == PedestrianManager.WALKING and pm._crossing[i] == 0 and pm.left[i] > 25.0 \
				and City.block_zone(pm._block[i]) == City.Zone.DOWNTOWN \
				and pm.pos[i].distance_to(pm.focus) < pm.despawn_distance - 50.0 \
				and _room_to_hit(pm.pos[i], pm.step[i]):   # no street trees there, and not so far out that the blow throws them out of the crowd
			victim = i
			break
	var v := VehicleFactory.create("landau", Color.WHITE)
	world.add_child(v)
	tm.keep_vehicle(v)
	pm.player_vehicle = v
	tm.focus = pm.pos[victim]
	v.place(pm.pos[victim] - pm.step[victim] * 6.0 + Vector3.UP * v.ride_height, pm.step[victim])
	v.linear_velocity = pm.step[victim] * 15.0
	await frames(44)      # 0.3 s to impact: too late to jump
	check(pm.state[victim] == PedestrianManager.DOWN, "someone hit at speed is knocked down")
	await frames(120)
	check(pm.pos[victim].y > -0.5 and pm.pos[victim].y < 4.0, "and ends up on the ground (y %.2f)" % pm.pos[victim].y)


## Someone near who walks undisturbed: across a street with 6 to 10 m to go, or on a sidewalk with a long way ahead.
func _someone(pm: PedestrianManager, crossing: bool, first: int) -> int:
	var n := pm.state.size()
	for k in n:
		var i := (k + first) % n
		if pm.state[i] != PedestrianManager.WALKING or pm._aside[i] != 0 or pm._pause[i] > 0.0 or pm.flee[i] > 0.0 \
				or pm.pos[i].distance_to(pm.focus) > pm.despawn_distance - 60.0:
			continue
		if pm.left[i] > 6.0 and pm.left[i] < 10.0 and pm._crossing[i] == 1 if crossing else pm._crossing[i] == 0 and pm.left[i] > 40.0:
			return i
	return -1


## People keep out of the way of the player's car. It is moved by hand here, so that it can't miss.
func _check_wary(pm: PedestrianManager, tm: TrafficManager) -> void:
	tm.target_count = 0
	for k in range(tm.drivers.size() - 1, -1, -1):
		tm._remove_driver(tm.drivers[k], k)
	var v := VehicleFactory.create("landau", Color.WHITE)
	world.add_child(v)
	tm.keep_vehicle(v)
	pm.player_vehicle = v
	var tried := {"curb": 0, "road": 0, "sidewalk": 0}
	var hit := {"curb": 0, "road": 0, "sidewalk": 0}
	var stepped := 0
	var lost := 0
	for kind: String in tried:
		for round in 12:
			var who := -1
			for wait in 20:      # there is not always someone on a crosswalk
				who = _someone(pm, kind == "road", round * 19)
				if who >= 0:
					break
				await frames(30)
			if who < 0:
				continue
			var way := pm.step[who]
			var from := pm.pos[who] - way * 32.0
			if kind == "road":
				way = way.cross(Vector3.UP)
				from = pm.pos[who] + pm.step[who] * 1.0 - way * 32.0
			elif kind == "curb":      # at a corner, about to cross the street in front of the car
				pm._corner[who] = 0
				pm.pos[who] = pm._corner_pos(who, 0) + Vector3.UP * City.CURB_H
				way = Vector3.RIGHT
				from = pm._corner_pos(who, 0) + Vector3(-32.0, 0.0, -pm._inset[who] - 3.0)
				pm.left[who] = 0.0
				pm.step[who] = Vector3.FORWARD
			tried[kind] += 1
			from.y = v.ride_height + 0.1
			v.freeze = true
			v.place(from, way)
			var before := pm._crossing[who]
			for tick in 180:
				v.global_position = from + way * (tick / 60.0 * 15.0)
				v.linear_velocity = way * 15.0
				await physics_frame
				if pm.state[who] != PedestrianManager.WALKING:
					hit[kind] += 1
					break
				if kind == "curb" and tick < 100 and before == 0 and pm._crossing[who] == 1 and absf(pm.step[who].z) > 0.5:
					stepped += 1
					before = 1
			v.place(Vector3(0.0, -50.0, 0.0), way)
			await frames(300)
			if pm.state[who] == PedestrianManager.WALKING and pm._crossing[who] == 0 and pm._aside[who] == 0 \
					and City.ground_height(pm.pos[who].x, pm.pos[who].z) < 0.1:
				lost += 1
	print("    a car at 15 m/s: tried %s, hit %s" % [tried, hit])
	check(tried["road"] >= 6 and hit["road"] <= tried["road"] / 4, "who crosses the street gets out of the way (%d of %d hit)" % [hit["road"], tried["road"]])
	check(tried["sidewalk"] >= 6 and hit["sidewalk"] <= tried["sidewalk"] / 4, "and so does who walks where a car comes along the sidewalk (%d of %d hit)" % [hit["sidewalk"], tried["sidewalk"]])
	check(tried["curb"] >= 6 and stepped == 0 and hit["curb"] <= 1, "nobody steps off the curb before it (%d of %d)" % [stepped, tried["curb"]])
	check(lost == 0, "afterwards everyone is back on the sidewalk (%d are not)" % lost)

	# Someone who just drives along the road frightens nobody. This car knows no red lights, so who crosses right before it has a reason to run and
	# doesn't count: with them it was 0 to 5, as chance would have it (2026-12-30).
	var ran := [0]
	var count := func(p: Vector3, _woman: bool, _hit: bool) -> void:
		if absf(p.x - v.global_position.x) > 1.9:
			ran[0] += 1
	pm.startled.connect(count)
	var start := Vector3(City.BLOCK * floorf(DOWNTOWN.x / City.BLOCK) + City.LANE_W * 0.5, v.ride_height + 0.1, DOWNTOWN.z + 120.0)
	for tick in 60 * 18:
		v.global_position = start + Vector3.FORWARD * (tick / 60.0 * 13.0)
		v.linear_velocity = Vector3.FORWARD * 13.0
		await physics_frame
	pm.startled.disconnect(count)
	check(ran[0] <= 3, "a car that keeps to its lane frightens hardly anyone (%d)" % ran[0])
	pm.player_vehicle = null
	tm.unkeep_vehicle(v)
	tm.cars.erase(v)
	v.queue_free()


## True when nothing stands in the way of a car that starts 6 m behind someone: a post at the corner stopped it, one time in fifty.
func _room_to_hit(p: Vector3, way: Vector3) -> bool:
	var query := PhysicsShapeQueryParameters3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(2.4, 1.0, 14.0)
	query.shape = box
	query.transform = Transform3D(Basis.looking_at(way), p - way * 2.0 + Vector3.UP * 0.8)
	query.collision_mask = Layers.WORLD | Layers.VEHICLES
	return world.get_world_3d().direct_space_state.intersect_shape(query, 1).is_empty()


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


## Can one look through a wheel along its axle? At 45 places on each side some face must look back. Four wheels had been left open on the inner side, and ten more between the tire and the disc behind it: a ring 3 cm wide that a dozen places all missed.
func _is_open(wheel: Mesh) -> bool:
	var r := wheel.get_aabb().size.y * 0.5
	var left := [PackedVector2Array(), PackedVector2Array()]  # the places not covered yet, from the inner and from the outer side
	for i in 45:
		var at := Vector2.from_angle(i * 1.9 + 0.4) * r * PackedFloat32Array([0.12, 0.3, 0.45, 0.55, 0.62, 0.67, 0.72, 0.8, 0.9])[i % 9]
		left[0].append(at)
		left[1].append(at)
	for s in wheel.get_surface_count():
		var arrays := wheel.surface_get_arrays(s)
		var v: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var idx: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		for t in range(0, idx.size(), 3):
			var a := v[idx[t]]
			var b := v[idx[t + 1]]
			var c := v[idx[t + 2]]
			var looks := (b - a).cross(c - a).x  # triangles that one sees run clockwise in Godot
			if looks == 0.0:
				continue
			var places: PackedVector2Array = left[1 if looks < 0.0 else 0]
			for k in range(places.size() - 1, -1, -1):
				if Geometry2D.point_is_inside_triangle(places[k], Vector2(a.y, a.z), Vector2(b.y, b.z), Vector2(c.y, c.z)):
					places.remove_at(k)
			left[1 if looks < 0.0 else 0] = places
	return not left[0].is_empty() or not left[1].is_empty()


## Surface of the parts `ids` (see carkit.py) of a car's opaque mesh, in square metres, without the flutes that are only drawn close by, or (`close`) of those alone.
func _part_area(mesh: Mesh, ids: Array[int], close := false) -> float:
	var a := mesh.surface_get_arrays(0)
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var uv: PackedVector2Array = a[Mesh.ARRAY_TEX_UV]
	var idx: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	var area := 0.0
	for k in range(0, idx.size(), 3):
		if int(uv[idx[k]].x + 0.5) in ids and (int(uv[idx[k]].y + 0.5) == VehicleFactory.CLOSE) == close:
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


## At how many places around a rear wheel one looks at a seat, with the wheel taken off: from beside the car, from a little above, and past the tire at the
## front and the back wall of the well.
func _seats_in_wells(body: Mesh, p: Dictionary) -> int:
	var hub := Vector3(float(p.get("track_rear", p["track"])) * 0.5, float(p.get("wheel_r_rear", p["wheel_r"])), float(p["wheelbase"]) * 0.5)
	var a := body.surface_get_arrays(0)
	var uv: PackedVector2Array = a[Mesh.ARRAY_TEX_UV]
	var idx: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	var car := body.generate_triangle_mesh()
	var ways: Array[Vector3] = [Vector3(0.6, 0.0, 0.0), Vector3(0.6, 0.15, 0.0), Vector3(0.6, 0.0, 0.35), Vector3(0.6, 0.0, -0.35)]
	var found := 0
	for r: float in [hub.y + 0.07, hub.y + 0.04, hub.y, hub.y - 0.08]:
		for i in 19:
			var at := hub + Vector3(0.0, sin(i * PI / 18.0), cos(i * PI / 18.0)) * r
			for w in 4 if r >= hub.y else 2:      # at a slant, the tire hides whatever lies further in
				var hit := car.intersect_segment(at + ways[w], at - ways[w])
				if not hit.is_empty() and int(uv[idx[int(hit["face_index"]) * 3]].x + 0.5) in [9, 14, 40]:      # SEAT, VINYL and CREAM in carkit.py
					found += 1
	return found


## The sticker of the yearly car tax lies on the windscreen of whoever paid for it, and of the taxis, who had a free one (Vignette).
func _check_vignettes() -> void:
	const NONE: Array[String] = ["sc10", "pr180", "landau", "renault12_police", "renault4_ptt", "jn90", "berliet770"]      # as in tools/vignette.py
	const AREA := 0.055 * 0.064 * 0.75
	var wrong := []
	var series := {}
	for kind: String in VehicleFactory.KINDS:
		var p := VehicleFactory.preset_of(kind)
		var model: String = p["model"]
		var glass := Look.car_mesh(model, "glass")
		var on_mid := _part_area(VehicleFactory.mid_mesh(kind), [Vignette.PART])
		if model in NONE or not Vignette.wears(model):
			if not model in NONE or Vignette.wears(model) or glass.get_surface_count() != 1 or on_mid > 0.0:
				wrong.append("%s: %s" % [model, "should have none" if model in NONE else "has no place for one: run tools/vignette.py"])
			continue
		var place: Dictionary = VignettePlaces.PLACES[model]
		series[VignettePlaces.LETTERS[place["cell"]]] = true
		if (VignettePlaces.LETTERS[place["cell"]] == "G") != model.ends_with("_taxi"):
			wrong.append("%s: taxis have the free one, and nobody else" % model)
		if glass.get_surface_count() != 2 or absf(on_mid - 2.0 * AREA) > 0.1 * AREA:
			wrong.append("%s: %d surfaces close by, %.1f cm2 from 16 m on" % [model, glass.get_surface_count(), on_mid * 1e4])
			continue
		# Its front: the first seven points, the middle and the corners from the top on.
		var arrays := glass.surface_get_arrays(1)
		var at: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var out: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
		var across := at[2] - at[6]
		if absf(at[1].distance_to(at[4]) - 0.064) > 0.002 or absf(across.length() - 0.055) > 0.002 or absf(across.y) > 0.003 or at[1].y < at[4].y:
			wrong.append("%s: bent or askew" % model)
		if at[0].x * (p["seat"] as Vector3).x >= 0.0:
			wrong.append("%s: before the driver" % model)
		# On the pane, with nothing in front of it.
		var pane := ArrayMesh.new()
		pane.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, glass.surface_get_arrays(0))
		var panes := pane.generate_triangle_mesh()
		var body := Look.car_mesh(model, "body").generate_triangle_mesh()
		for i in 7:
			var spot := at[i].lerp(at[0], 0.03)
			var hit := panes.intersect_segment(spot + out[i] * 0.02, spot - out[i] * 0.02)
			var gap: float = (spot - hit["position"]).dot(out[i]) if not hit.is_empty() else INF
			if gap < 0.0002 or gap > 0.005:
				wrong.append("%s: %.1f mm before the pane" % [model, gap * 1000.0])
				break
			if not body.intersect_segment(spot + out[i] * 0.1, spot - out[i] * 0.002).is_empty():
				wrong.append("%s: something of the body hides it" % model)
				break
	check(wrong.is_empty(), "the tax sticker lies on the windscreen, before the passenger (%s)" % [wrong])
	check(series.size() >= 10, "cars wear it in %d series" % series.size())
	# Its number, its picture and the paper around it: the same in the tool, in the script and in the shader.
	var tool := FileAccess.get_file_as_string("res://tools/vignette.py")
	var shader := FileAccess.get_file_as_string("res://shaders/car.gdshaderinc")
	check(tool.contains("RIM = %d / 255" % roundi(Vignette.RIM * 255.0)) and tool.contains('LETTERS = "%s"' % VignettePlaces.LETTERS)
			and VignettePlaces.BACK == VignettePlaces.LETTERS.length() and shader.contains("id == %d" % Vignette.PART) and shader.contains("int cell = int(UV.y + 0.5) - %d;" % Vignette.MARK)
			and tool.contains("CELLS = 4 ") and shader.contains("vec2(float(cell % 4), float(cell / 4)) + COLOR.rg) * 0.25"), "tool, script and shader agree on the sticker's picture")
	# The door before it takes a copy of all windows along when it opens, but not the sticker.
	var v := VehicleFactory.create("renault5", VehicleFactory.default_color("renault5"))
	world.add_child(v)
	v.freeze = true
	var door := CarDoor.on(v, 1)
	await process_frame
	var copies := door.find_children("*", "MeshInstance3D", true, false).filter(func(m: MeshInstance3D) -> bool: return m.mesh == Look.car_mesh("renault5", "glass"))
	var stays := copies.size() == 1
	for m: MeshInstance3D in copies:
		stays = stays and m.get_surface_override_material(1) == Look.open_car_materials("renault5")[0]
	check(stays, "an open door leaves the tax sticker on the windscreen")
	v.queue_free()


## Automated performance & asset budget guardrails (see CLAUDE.md).
func _test_budgets() -> void:
	# 1. Vehicle model LODs, wheel budgets, instanced detail batches, and pool size.
	VehicleFactory.prepare_details()
	var seen_models := {}
	var bad_far := []
	var bad_tiny := []
	var bad_wheel := []
	var open_wheel := []
	var bad_detail := []
	var bad_origin := []
	var bad_shape := []
	var bad_badges := []
	var bad_lamps := []
	var bad_seats := []
	var bad_distant := []
	for kind: String in VehicleFactory.PRESETS:
		check(kind in VehicleFactory.KINDS and not VehicleFactory.PALETTES.get(kind, []).is_empty(),
				"%s has paint colours and is available as a starter and in traffic" % kind)
	for kind: String in Array(VehicleFactory.KINDS) + VehicleFactory.REARS.keys():
		var hangs := VehicleFactory.REARS.has(kind)      # the rear part of an articulated bus: a model of its own
		var pool: int = TrafficManager.POOL.get(kind, 0)
		check(hangs or CarDistribution.CATALOG.has(kind) and pool >= 1 and pool <= 3, "%s has a place in the distribution and 1-3 pooled cars" % kind)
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
		for rear in [false, true]:
			if (not rear or Look.has_car_mesh(model, "wheel_rear")) and _is_open(VehicleFactory.wheel_mesh(model, rear)):
				open_wheel.append(model)
		if mid_m.get_surface_count() != 2 or det_m != mid_m or det_t < 4000 or det_t > 25000:
			bad_detail.append("%s(mid=%d,det=%d,same=%s,tris=%d)" % [model, mid_m.get_surface_count(), det_m.get_surface_count(), det_m == mid_m, det_t])
		# The simplified car keeps its lamps and its outline (a W123 without a face stood at the curb for a while).
		var body := Look.car_mesh(model, "body")
		var lamps := _part_area(mid_m, VehicleFactory.LAMP_PARTS) / (_part_area(body, VehicleFactory.LAMP_PARTS)
				+ 4.0 * _part_area(Look.car_mesh(model, "wheel"), VehicleFactory.LAMP_PARTS))
		# Under fine flutes, which are left out from 16 m on, lies a smooth sheet of the same lamp.
		for id: int in VehicleFactory.LAMP_PARTS:
			if _part_area(body, [id], true) > _part_area(body, [id]) * 1.05:
				bad_shape.append("%s(only flutes in part %d)" % [model, id])
		var whole := body.get_aabb()
		if Look.has_car_mesh(model, "joint"):
			whole = whole.merge(Look.car_mesh(model, "joint").get_aabb())
		var off := (mid_m.get_aabb().size - whole.size).abs()
		if lamps < 0.85 or off.x > 0.03 or off.z > 0.03:
			bad_shape.append("%s(lamps %d%%, width off by %.2f m, length by %.2f m)" % [model, lamps * 100, off.x, off.z])
		# Its maker's emblem stays on; the lettering, a pixel high from there, doesn't. (The Saab only has lettering.)
		var emblems := _badge_area(body, 1)
		var letters := _badge_area(body, 2)
		if not hangs and emblems + letters < 0.0005 or _badge_area(mid_m, 1) < emblems * 0.6 or _badge_area(mid_m, 2) > 0.0:
			bad_badges.append("%s(emblems %.1f cm2, %.1f simplified, letters %.1f cm2)" % [model, emblems * 1e4, _badge_area(mid_m, 1) * 1e4, letters * 1e4])
		# The red coachline of the Lauréate was made of tail lamp, and shone along the whole car with the brakes.
		if _false_lamp_area(body) + _false_lamp_area(mid_m) + _false_lamp_area(fm) > 0.0:
			bad_lamps.append("%s(%.1f cm2)" % [model, _false_lamp_area(body) * 1e4])
		# The bench of 30 cars stood in the rear wheel wells until 2026-12-28: seen from the side it filled a part of the arch.
		if not hangs and _seats_in_wells(body, VehicleFactory.preset_of(kind)) > 0:
			bad_seats.append(model)
		if det_m.get_aabb().position.y < -0.05 or fm.get_aabb().position.y < -0.05:
			bad_origin.append("%s(det=%.2f,far=%.2f)" % [model, det_m.get_aabb().position.y, fm.get_aabb().position.y])
	check(bad_shape.is_empty(), "simplified cars at 16-68 m keep their lamps and their outline (%s)" % [bad_shape])
	check(bad_badges.is_empty(), "every car wears its maker's badges, and keeps the emblems at 16-68 m (%s)" % [bad_badges])
	check(bad_seats.is_empty(), "no seat stands in a wheel well (%s)" % [bad_seats])
	check(bad_lamps.is_empty(), "nothing but the rear lamps shines with the rear lamps (%s)" % [bad_lamps])
	check(bad_far.is_empty(), "all %d car models keep 'far' <= 3000 tris (%s)" % [seen_models.size(), bad_far])
	check(bad_tiny.is_empty(), "all %d car models include 'tiny' <= 1800 tris (%s)" % [seen_models.size(), bad_tiny])
	check(bad_wheel.is_empty(), "all %d car models keep 'wheel' <= 2800 tris (%s)" % [seen_models.size(), bad_wheel])
	check(open_wheel.is_empty(), "nobody can look through a wheel, not even from below the car (%s)" % [open_wheel])
	check(bad_detail.is_empty(), "all %d car models build simplified instanced detail LODs <= 25000 tris (%s)" % [seen_models.size(), bad_detail])
	check(bad_origin.is_empty(), "instanced car LODs stay unlifted at road y=0 to match Vehicle shader (%s)" % [bad_origin])
	check(bad_distant.is_empty(), "far and distant traffic car meshes carry no car_ground decal (%s)" % [bad_distant])
	await _check_vignettes()
	# Traffic treats whatever is longer than a car as a bus: it keeps to the streets where one fits. ParisTraffic lets the ladder truck start there only.
	var too_long := Array(VehicleFactory.KINDS).filter(func(k: String) -> bool:
		return (float(VehicleFactory.preset_of(k)["length"]) * 0.5 > RoadUser.CAR_HALF) != (CarDistribution.CATALOG[k]["tier"] == "bus" or k == "berliet770"))
	check(too_long.is_empty(), "the buses and the ladder truck, and nothing else, are longer than traffic lets a car be (%s)" % [too_long])
	var pool_total := 0
	for n: int in TrafficManager.POOL.values():
		pool_total += n
	check(pool_total <= VehicleFactory.KINDS.size(),      # one of each: 0.3 ms at the start
			"TrafficManager.POOL stays lean at startup (%d pooled cars)" % pool_total)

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

	# The telephone booths: some sixty of them are in sight.
	PhoneModel.prepare()
	var tris := func(m: ArrayMesh) -> int: return m.surface_get_array_index_len(0) / 3
	var booth: Array = [PhoneModel.whole, PhoneModel.phones[0], PhoneModel.phones[1], PhoneModel.glass, PhoneModel.far].map(tris)
	check(booth[0] <= 700 and booth[1] <= 600 and booth[2] <= 600 and booth[3] <= 20 and booth[4] <= 160, "a telephone booth is light: cabin, telephones, panes and the one for afar have %s triangles" % [booth])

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
	check(map.roads.ways_at.size() == map.roads.walk.size() + 1 and map.roads._link_grid != null and map.roads._link_grid.items.size() > 0,
		"ParisRoads stores walk graph and link index in flat CSR arrays")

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
	check(tr._batches.size() == seen_models.size() * 4 + 1 and tr.car_grounds != null,
		"every car model shares four MultiMesh batches plus one unified car_ground batch (%d batches for %d models)" % [tr._batches.size(), seen_models.size()])
	var detail_cars := 0
	for k in seen_models.keys():
		if not VehicleFactory.REARS.has(k):
			detail_cars += tr.fleet_of(k).detail.size()
	check(ParisParking.NEAR <= 16.0 and detail_cars > 5 and tr.car_grounds.size() == detail_cars,
		"parked cars use instanced high-detail LODs up to %.0f m with synced unified car_grounds (%d detail, %d grounds)" % [TrafficManager.DETAIL_RANGE, detail_cars, tr.car_grounds.size()])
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
		var pa: Transform3D = tr.parking._place[ia]
		var pra := VehicleFactory.preset_of(tr.parking._kind[ia])
		var pos_a := pa.origin + pa.basis.z * float(pra.get("body_z", 0.0))
		for b in range(a + 1, shown.size()):
			var ib := shown[b]
			var pb: Transform3D = tr.parking._place[ib]
			if pos_a.distance_squared_to(pb.origin) > 49.0:
				continue
			var prb := VehicleFactory.preset_of(tr.parking._kind[ib])
			var pos_b := pb.origin + pb.basis.z * float(prb.get("body_z", 0.0))
			if TrafficManager._boxes_overlap(pos_a, -pa.basis.z, float(pra["length"]) * 0.5, float(pra["width"]) * 0.5,
					pos_b, -pb.basis.z, float(prb["length"]) * 0.5, float(prb["width"]) * 0.5):
				parked_overlaps += 1
	check(shown.size() > 100 and parked_overlaps == 0,
		"Place Vendôme parked cars have zero overlapping footprints (%d shown, %d overlaps)" % [shown.size(), parked_overlaps])
	tr.focus = Vector3(4500.0, 0.0, 2200.0)
	tr.parking.fill()
	check(tr.parking._lane_blocks.size() < 200 and tr.parking._occ.size() < 200,
		"ParisParking evicts distant occupancy and lane caches on jumps (%d lane cells, %d occ cells)" % [tr.parking._lane_blocks.size(), tr.parking._occ.size()])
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
	_check_zip(tr)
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
	await frames(180)      # a soft car takes over 2 s to stop bouncing
	check(hill_car.sleeping and hill_car.linear_velocity.length() < 0.05,
		"parked handbrake holds a heavy car asleep on an 18 deg hill (v=%.2f, sleep=%s)" % [hill_car.linear_velocity.length(), hill_car.sleeping])
	hill_car.queue_free()
	ramp.queue_free()

	var ch := ParisChunks.build(City.chunk_of(ParisMap.START))
	check(ch.occluder == null and not ch.occluder_indices.is_empty(), "Paris workers prepare wall geometry without registering occluders")
	ch.show(world.get_world_3d().scenario)
	check(ch.occluder != null and ch.occluder.get_rid().is_valid(), "showing a Paris chunk registers its building-wall occluder")
	ch.dispose()

	ParisDetail.make_modules()
	var nd_det := ParisDetail.build(City.chunk_of(ParisMap.START))
	var nd_batches := nd_det.batches.size() + nd_det.plate_batches.size()
	check(nd_batches > 10 and nd_batches <= 80, "ParisDetail merges static modules & 2x2 tree cells (%d batches at Notre-Dame)" % nd_batches)

	# InstanceBatch physics interpolation must keep _prev decoupled from _buf across flush() + move_pos().
	var ib_test := InstanceBatch.new(BoxMesh.new(), "InterpCheck", false, 4)
	ib_test.add(0, Transform3D(Basis.IDENTITY, Vector3(1.0, 0.0, 2.0)), Color.WHITE)
	ib_test.flush()
	ib_test.move_pos(0, Vector3(5.0, 0.0, 6.0))
	check(is_equal_approx(ib_test._prev[3], 1.0) and is_equal_approx(ib_test._buf[3], 5.0),
		"InstanceBatch keeps _prev decoupled from _buf for physics interpolation (prev=%.1f, buf=%.1f)" % [ib_test._prev[3], ib_test._buf[3]])
	var ib_shown := ib_test.node.visible
	ib_test.remove(0)
	check(ib_shown and not ib_test.node.visible, "an empty batch is hidden, so that it takes no draw call")
	ib_test.node.free()

	_check_feet(world)
	# Pedestrian spatial hash matches brute-force scan across both positive and negative world coordinates.
	var pm_grid := ParisPeds.new()
	pm_grid.target_count = 120
	world.add_child(pm_grid)
	var grid_ok := true
	for spot: Vector3 in [ParisMap.START, Vector3(-1140.0, 0.0, -1473.0)]:
		pm_grid.clear()
		pm_grid.focus = spot
		pm_grid.prefill()
		if not pm_grid._view._models[0].close.mm.custom_aabb.has_point(spot) or pm_grid._view._models[0].close.mm.custom_aabb.size.y < 80.0:
			grid_ok = false
		for t in 15:
			pm_grid._tick(1.0 / 60.0)
		var near_g := pm_grid.peds_near(spot, 60.0)
		var near_set := {}
		for idx in near_g:
			near_set[idx] = true
		var brute := 0
		for i in pm_grid.state.size():
			if pm_grid.state[i] == PedestrianManager.WALKING:
				var p := pm_grid.pos[i]
				var dx := p.x - spot.x
				var dz := p.z - spot.z
				if dx * dx + dz * dz <= 3600.0:
					brute += 1
					if not near_set.has(i):
						grid_ok = false
		if near_g.size() != brute:
			grid_ok = false
		for i in pm_grid.state.size():
			if pm_grid.state[i] == PedestrianManager.WALKING:
				var ev := pm_grid._stride[i]
				if pm_grid._sb_bucket[i] != (ev - 1) + (i & (ev - 1)):
					grid_ok = false
			elif pm_grid._sb_bucket[i] != PedestrianManager.NO_BUCKET:
				grid_ok = false
	pm_grid.clear()
	var buckets_empty := true
	for h in pm_grid._sb_head:
		if h != -1:
			buckets_empty = false
	check(grid_ok and pm_grid._ped_head.is_empty() and buckets_empty,
		"PedestrianManager O(local) spatial hash and stride buckets match brute-force scan at +/- coordinates and clear cleanly")
	pm_grid.queue_free()

	# Zero-allocation Minimap Liang-Barsky clip matches expected clipped endpoints.
	var mm_clip := Minimap.new()
	var clip_rect := Rect2(0.0, 0.0, 100.0, 100.0)
	var hit_in := mm_clip._clip_seg(Vector2(-50.0, 50.0), Vector2(150.0, 50.0), clip_rect)
	var a_ok := mm_clip._clip_a.is_equal_approx(Vector2(0.0, 50.0)) and mm_clip._clip_b.is_equal_approx(Vector2(100.0, 50.0))
	var hit_out := mm_clip._clip_seg(Vector2(-50.0, -10.0), Vector2(150.0, -10.0), clip_rect)
	check(hit_in and a_ok and not hit_out, "Minimap._clip_seg clips segments cleanly without array allocations")
	mm_clip.free()

	var cg_test := CafeGuests.new()
	world.add_child(cg_test)
	check(cg_test._models[0].close._interpolated and cg_test._models[0].distant._interpolated,
		"CafeGuests keeps MultiMesh physics interpolation enabled in sync with Person skeletons")
	cg_test.queue_free()

	var around := ParisAround.new()
	world.add_child(around)
	around.start()
	around.finish(light)
	var dup_sheet_specks := 0
	for i in around._n_sheets:
		dup_sheet_specks += around._parts[i].specks.size()
	check(dup_sheet_specks == 0 and around._woods.size() > 0 and around._woods.size() < 200,
		"ParisAround streams far-sheet trees once without duplicate specks (%d MultiMeshes)" % around._woods.size())
	check(around._landmarks.size() < map.landmarks, "far-only landmark LODs skip shadow tracking (%d of %d tracked)" % [around._landmarks.size(), map.landmarks])
	check(light._pictures.size() > 40 and light._pictures.size() < 600,
		"CityLight streams only nearby chunk pictures (%d of %d)" % [light._pictures.size(), map.chunk_keys().size()])
	check(around.loaded_landmark_count() > 100 and around.loaded_landmark_count() < map.landmarks - 100,
		"ParisAround streams local/mid landmark LODs (%d of %d resident)" % [around.loaded_landmark_count(), map.landmarks])
	var eiffel := Vector3(-3762.0, 0.0, -456.0)
	around.sync_now(eiffel)
	check(light._pictures.has(City.chunk_of(eiffel)) and light._pictures.size() < 600,
		"ParisAround.sync_now swaps CityLight pictures cleanly on jumps (%d pictures)" % light._pictures.size())

	# Toroidal street clipmap bounds: never expose stale slots mid-stream.
	var slots: Array[Vector2i] = []
	slots.resize(9)
	slots.fill(ParisMap.NOWHERE)
	for sy in range(4, 7):
		for sx in range(4, 7):
			slots[posmod(sy, 3) * 3 + posmod(sx, 3)] = Vector2i(sx, sy)
	var full_clip := ParisMap.compute_street_clip(Vector2i(5, 5), slots, 3, 3, 12, 11, Vector2.ZERO, Vector2i(1000, 800))
	slots[posmod(4, 3) * 3 + posmod(7, 3)] = Vector2i(7, 4)
	var mid_clip := ParisMap.compute_street_clip(Vector2i(6, 5), slots, 3, 3, 12, 11, Vector2.ZERO, Vector2i(1000, 800))
	slots[posmod(5, 3) * 3 + posmod(7, 3)] = Vector2i(7, 5)
	slots[posmod(6, 3) * 3 + posmod(7, 3)] = Vector2i(7, 6)
	var done_clip := ParisMap.compute_street_clip(Vector2i(6, 5), slots, 3, 3, 12, 11, Vector2.ZERO, Vector2i(1000, 800))
	check(full_clip == Vector4(4000, 3200, 7000, 5600) and mid_clip == Vector4(5000, 3200, 7000, 5600) and done_clip == Vector4(5000, 3200, 8000, 5600),
		"toroidal street clipmap shrinks safely during partial column updates (%s -> %s -> %s)" % [full_clip, mid_clip, done_clip])

	# ParisPlates LRU eviction and ref-counting.
	ParisPlates.close()
	ParisPlates.prepare()
	for pid in 10:
		ParisPlates.acquire(pid)
	for pid in 10:
		ParisPlates.release(pid)
	var held_slots := {}
	for pid in range(100, 360):
		var slot := ParisPlates.acquire(pid)
		if pid < 350:
			ParisPlates.release(pid)
		else:
			held_slots[pid] = slot
	var same_slots := true
	for pid: int in held_slots:
		if ParisPlates.acquire(pid) != held_slots[pid]:
			same_slots = false
		ParisPlates.release(pid)
	var plates_cached := ParisPlates.cached_count()
	var plates_active := ParisPlates.active_count()
	for pid: int in held_slots:
		ParisPlates.release(pid)
	var plates_zero := ParisPlates.active_count()
	ParisPlates.close()
	check(same_slots and plates_cached == ParisPlates.SLOTS and plates_active == 10 and plates_zero == 0,
		"ParisPlates LRU caps atlas at %d slots without evicting active refs (cached=%d, active=%d->%d)" % [ParisPlates.SLOTS, plates_cached, plates_active, plates_zero])

	map.close()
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
	var car_shader := FileAccess.get_file_as_string("res://shaders/car.gdshaderinc")
	check(car_shader.contains("lights_on = driven * (chosen < 0.5 ? night : 2.0 - chosen)"),
		"car.gdshader gates headlamp/taillamp emission on lights_on")
	# The shader reads the switch out of the same number, whatever else is in there.
	var read := []
	v.occupied = true
	for way: int in [Vehicle.Lamps.AUTO, Vehicle.Lamps.ON, Vehicle.Lamps.OFF]:
		v.lamp_switch = way as Vehicle.Lamps
		for more: float in [0.0, Vehicle.HIRED, Vehicle.ON_CALL, Vehicle.LIFTED * Vehicle.RISE_STEPS]:
			for brakes: bool in [false, true]:
				v.braking = brakes
				v.refresh_lights()
				var a: float = (v.body_mesh.get_instance_shader_parameter("look") as Vector4).w + more
				a -= floorf(a * 0.125 + 0.001) * 8.0
				a -= 4.0 if a >= 3.5 else 0.0
				a -= 2.0 if a >= 1.5 else 0.0
				if roundi(fposmod(a * 2.0, 1.0) * 8.0) != way or (a >= 0.75) != brakes or a < 0.25:
					read.append([way, more, brakes])
	check(read.is_empty(), "the shader can tell how the player has switched the lamps, with a passenger, beacons and lamps that rise too (%s)" % [read])
	v.lamp_switch = Vehicle.Lamps.OFF
	v.occupied = false
	v.braking = false
	v.refresh_lights()
	check((v.body_mesh.get_instance_shader_parameter("look") as Vector4).w == 0.0, "parked it hears nothing of the switch")
	var number := RegEx.create_from_string("RISE_AT = vec2\\(([\\d.]+), ([\\d.]+)\\)").search(car_shader)
	check(car_shader.contains("RISE_STEPS = %d.0;" % Vehicle.RISE_STEPS) and number != null
			and number.get_string(1).to_float() < Vehicle.LAMPS_UP and number.get_string(2).to_float() > Vehicle.LAMPS_UP,
		"the shader raises the headlamps in as many steps as Vehicle, and those of traffic on rails at the same hour")
	var beam: Color = load("res://scripts/game.gd").HEADLIGHTS
	check(car_shader.contains("paint = YELLOW * ") and beam.b < 0.6 * beam.r,
		"headlamps are yellow, as in all of France until 1993, and so is the light of the player's car")

	# 3. HUD banners for vehicle name and arrondissement.
	var hud := Hud.new()
	world.add_child(hud)
	await frames(2)
	hud.show_vehicle(VehicleFactory.display_name("fiesta"))
	hud._process(0.3)
	check(hud.vehicle_label.visible and hud.vehicle_label.text == "Ford Fiesta 1.1 L" and hud.vehicle_label.modulate.a > 0.9 and hud.vehicle_label.size.y < 34.0,
		"vehicle HUD banner shows make + model on entry")
	hud._process(4.0)
	check(not hud.vehicle_label.visible, "vehicle HUD banner fades out automatically")
	hud.show_district(ParisDistricts.subtitle(8), ParisDistricts.title(8))
	hud._process(0.4)
	check(hud.district_label.visible and hud.district_label.text == "8e arrondissement · Élysée" and hud.district_label.size.y < 40.0,
		"district HUD banner shows arrondissement and official name")
	hud._process(4.5)
	check(not hud.district_label.visible, "district HUD banner fades out automatically")
	hud.show_place("Rue Lepic", 18)
	var above := hud.direction.offset_bottom
	check(hud.plate.visible and hud.plate.street == "Rue Lepic" and hud.plate.arrondissement == "18e" and hud.place == "Rue Lepic · 18e", "the plate names the street and its arrondissement")
	hud.show_place("Rue de Paris", 0)
	check(hud.plate.visible and hud.plate.arrondissement.is_empty() and hud.place == "Rue de Paris", "in the suburbs it names the street alone")
	hud.show_place("", 0)
	check(not hud.plate.visible and hud.direction.offset_bottom > above, "without a street there is no plate, and the direction sign hangs lower")
	hud.show_prompt("F : monter")
	hud.tell("Pas de place ici")
	check(hud.prompt_label.visible and hud.prompt_label.text == "Pas de place ici", "a message takes the place of what a key does")
	hud._process(3.0)
	check(hud.prompt_label.text == "F : monter", "and gives it back")
	hud.show_prompt("")
	check(not hud.prompt_label.visible, "nothing to say, no text")
	var its_place := hud.clock.get_rect()
	hud.show_time("22:48")
	await frames(1)
	check(hud.clock.text == "22 h 48" and hud.time == "22:48", "the time as one writes it in France")
	hud.show_time("09:05")
	await frames(1)
	check(hud.clock.text == "9 h 05" and hud.clock.get_rect() == its_place, "and it keeps its place, whatever it says")
	var cramped := []
	for kind: String in VehicleFactory.PRESETS:
		var fastest: float = VehicleFactory.PRESETS[kind]["top"] * 3.6
		hud.dial.fit_to(fastest)
		if fastest > hud.dial.top or (fastest < hud.dial.top * 0.6 and hud.dial.top > Speedometer.SCALES[0]) or hud.dial.top % hud.dial._between() != 0:
			cramped.append("%s: %d of %d" % [kind, fastest, hud.dial.top])
	check(cramped.is_empty(), "the scale of the speedometer fits every vehicle %s" % [cramped])
	hud.dial.fit_to(130.0)
	hud.dial.show_speed(70.0, 10.0)
	check(is_equal_approx(hud.dial._needle.rotation, 0.0) and not hud.dial._height.visible, "at half of its scale the needle points straight up")
	hud.dial.show_speed(400.0, 10.0)
	check(hud.dial._needle.rotation < Speedometer.SWEEP * 0.53, "and it stops at the end of the scale")
	hud.dial.fit_to(190.0)      # its scale ends at 200
	hud.dial.show_set(100.0)
	var marked := hud.dial._mark.visible and is_equal_approx(hud.dial._mark.rotation, 0.0)
	hud.dial.show_set(-1.0)
	check(marked and not hud.dial._mark.visible, "a mark at the rim shows the speed that is set in the air, and only there")
	hud.dial.show_height(25)
	check(hud.dial._height.visible and hud.dial._height.text == "25 m", "in the air the dial shows the height")
	var way := GpsRouter.new()
	way.active = true
	way.destination_name = "Place Blanche"
	way.next_turn_kind = GpsRouter.Turn.LEFT
	way.next_turn_street = "Rue Lepic"
	way.next_turn_dist = 900.0
	way.remaining_distance = 1500.0
	hud.update_gps(way)
	check(hud.direction.visible and not hud.direction.points and hud.direction.secondary == "Rue Lepic" and hud.direction.place == "Place Blanche"
		and hud.direction.total == "1,5 km", "a square board announces a turn that is still far away")
	way.next_turn_dist = 120.0
	hud.update_gps(way)
	check(hud.direction.points, "near the junction the sign itself points the way")
	check(DirectionSign.shortened("Avenue du Maréchal Foch") == "Av. du Mal Foch", "what is too long for a sign is shortened as on the road")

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
		var rare := ParisParking.ONE_OF_A_KIND.any(func(one: Array) -> bool: return one[0] == kind)
		if not CarDistribution.CATALOG.has(kind) or (CarDistribution.base_weight(kind) <= 0.0) != rare:
			uncataloged.append(kind)
	check(uncataloged.is_empty(), "every vehicle kind is cataloged in CarDistribution (%s)" % [uncataloged])
	var hist := CarDistribution.shares_for("historic", "traffic")
	check(float(hist["renault5"]) > float(hist["v8gt"]) * 5.0 and float(hist["rolltop"]) > float(hist["coupe"]) * 2.5,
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
	var starters := {}
	const STARTS := 20000
	for i in STARTS:
		var kind := CarDistribution.pick_starter(rg, ParisMap.START_CAR)
		starters[kind] = int(starters.get(kind, 0)) + 1
	check(not CarDistribution.AT_WORK.any(func(kind: String) -> bool: return starters.has(kind))
			and not starters.has("landau") and starters.size() == VehicleFactory.KINDS.size() - CarDistribution.AT_WORK.size() - 1,
		"the game can start with every car but those at work and the Lincoln (%d kinds)" % starters.size())
	for place: Array in [["affluent", "traffic"], ["historic", "traffic"], ["popular", "traffic"], ["affluent", "parking"], ["historic", "parking"], ["popular", "parking"]]:
		var shares := CarDistribution.shares_for(place[0], place[1])
		for kind: String in OPEN_CARS:
			check(shares[kind] > 0.0 and is_equal_approx(shares[kind], shares[OPEN_CARS[kind]]), "the %s is as common without its roof as with it (%s, %s)" % [kind, place[0], place[1]])
		var lincoln: float = shares["landau"]
		check(lincoln > 0.001 and lincoln < 0.004 if place[0] == "affluent" else lincoln == 0.0,
			"of 1,000 cars %.1f are Lincolns (%s, %s)" % [lincoln * 1000.0, place[0], place[1]])
	for profile: String in ["affluent", "historic", "popular"]:
		var moving := 0.0
		var parked := 0.0
		for kind: String in ["peugeot504_taxi", "peugeot505_taxi", "w123_taxi", "talbot1510_taxi"]:
			moving += CarDistribution.shares_for(profile, "traffic")[kind]
			parked += CarDistribution.shares_for(profile, "parking")[kind]
		check(moving > 0.02 and moving < 0.08 and parked == 0.0, "%.1f%% of the traffic are taxis, and none is parked (%s)" % [moving * 100.0, profile])
	for kind: String in OPEN_CARS:
		var closed: Dictionary = VehicleFactory.PRESETS[kind].duplicate()
		closed["model"] = OPEN_CARS[kind]
		check(closed == VehicleFactory.PRESETS[OPEN_CARS[kind]] and VehicleFactory.PALETTES[kind] == VehicleFactory.PALETTES[OPEN_CARS[kind]],
				"the %s drives and sounds the same without its roof, and wears the same paints" % kind)
	check(starters["rolltop"] > starters["coupe"] * 2 and starters["renault4"] > starters["targa"] * 5,
		"and more often with a common car than with a rare one (2CV %d, Renault 17 %d, Ferrari %d / %d)" % [
		starters["rolltop"], starters["coupe"], starters["targa"], STARTS])
	check(aff_upscale > pop_upscale * 4, "luxury/executive/sports cars spawn far more often in affluent 8e (%d vs %d / %d)" % [aff_upscale, pop_upscale, SAMPLES])
	check(pop_util > aff_util * 2, "utility vans spawn far more often in popular 10e (%d vs %d / %d)" % [pop_util, aff_util, SAMPLES])
	_check_who_walks_where(rg)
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


## The people of a quarter: by class, by what the quarter is for, and by where their families come from (docs/PEOPLE_DISTRIBUTION.md).
func _check_who_walks_where(rg: RandomNumberGenerator) -> void:
	var off := PackedStringArray()
	for profile: String in PeopleDistribution.PROFILES:
		var spec: Dictionary = PeopleDistribution.PROFILES[profile]
		var shares := PeopleDistribution.shares(profile)
		var total := 0.0
		var by := {}
		for look in shares.size():
			total += shares[look]
			by[Wardrobe.origin_of(look)] = by.get(Wardrobe.origin_of(look), 0.0) + shares[look] * 100.0
		if absf(total - 1.0) > 0.001 or shares[Wardrobe.PLAYER] != 0.0:
			off.append("%s adds up to %.3f" % [profile, total])
		for origin: String in spec["origins"]:
			if absf(by[origin] - spec["origins"][origin]) > 0.01:
				off.append("%s: %.1f%% %s" % [profile, by[origin], origin])
	check(off.is_empty(), "every profile adds up, with the origins of its table (wrong: %s)" % off)

	var places := {"Tour Eiffel": "sights", "Notre-Dame": "sights", "Sacré-Cœur": "sights", "Louvre": "sights", "Panthéon": "students", "Passy": "bourgeois",
		"Auteuil": "bourgeois", "Parc Monceau": "bourgeois", "Opéra Garnier": "business", "Saint-Lazare": "business", "Belleville": "belleville",
		"La Chapelle": "goutte_dor", "Saint-Eustache": "halles", "Buttes-Chaumont": "popular", "Vaugirard": "middle"}
	var elsewhere := PackedStringArray()
	for title: String in places:
		var at: Vector2 = CityMap.PLACES[title]
		if PeopleDistribution.profile_at(at.x, at.y) != places[title]:
			elsewhere.append("%s: %s" % [title, PeopleDistribution.profile_at(at.x, at.y)])
	check(elsewhere.is_empty(), "%d places have the people they are known for (wrong: %s)" % [places.size(), elsewhere])

	# The whole city against the census of 1982. Residents of each arrondissement, in thousands.
	const RESIDENTS := [0, 19, 21, 36, 34, 62, 49, 67, 52, 64, 87, 147, 138, 171, 138, 226, 179, 170, 187, 163, 172]
	var found := {}
	var sum := 0.0
	for number in range(1, 21):
		var box: Rect2 = ParisDistricts.BOUNDS[number]
		var here := {}
		var n := 0
		while n < 400:
			var x := rg.randf_range(box.position.x, box.end.x)
			var z := rg.randf_range(box.position.y, box.end.y)
			if ParisDistricts.fast_at_xz(x, z) == number:
				var look := PeopleDistribution.pick(x, z, rg.randf(), rg.randf())
				here[Wardrobe.origin_of(look)] = here.get(Wardrobe.origin_of(look), 0) + 1
				n += 1
		for origin: String in here:
			found[origin] = found.get(origin, 0.0) + here[origin] / 400.0 * RESIDENTS[number]
		sum += RESIDENTS[number]
	var parts := Wardrobe.ORIGINS.map(func(o: String) -> float: return found[o] / sum * 100.0)
	check(parts[1] > 3.5 and parts[1] < 8.0 and parts[2] > 1.8 and parts[2] < 5.0 and parts[3] > 1.0 and parts[3] < 4.0,
		"of 100 people in the whole city, %.1f have roots in Europe, %.1f in the Maghreb, %.1f in Africa or the Antilles, %.1f in Asia" % parts)

	# What one sees of it.
	var count := func(title: String, kind: String) -> int:
		var at: Vector2 = CityMap.PLACES[title]
		var hits := 0
		for i in 1000:
			hits += int(Wardrobe.kind_of(PeopleDistribution.pick(at.x, at.y, rg.randf(), rg.randf())) == kind)
		return hits
	var rich := [count.call("Passy", "chic"), count.call("Buttes-Chaumont", "chic")]
	var work := [count.call("Passy", "worker"), count.call("Buttes-Chaumont", "worker")]
	var away := [count.call("Tour Eiffel", "tourist"), count.call("Buttes-Chaumont", "tourist")]
	check(rich[0] > 300 and rich[1] < 40 and work[1] > work[0] * 3 and away[0] > 400 and away[1] == 0,
		"of 1,000 people in Passy and at the Buttes-Chaumont %s are chic and %s workers; tourists at the Eiffel Tower and there: %s" % [rich, work, away])
	check(PeopleDistribution.profile_of_car("corniche") == "wealthy_driver" and PeopleDistribution.profile_of_car("j7") == "van_driver",
		"whoever drives a Rolls-Royce or a van is dressed for it")


## Every street of the list lies where the map has it, or streets.bin is older than the map.
func _check_streets(map: ParisMap) -> void:
	City.paris = map
	var astray := []
	var labels := {}
	for i in range(ParisPlaces.first_street(), ParisPlaces.count()):
		labels[ParisPlaces.label(i)] = true
		var p := ParisPlaces.at(i)
		var here := map.street_name(Vector3(p.x, 0.0, p.y))
		# "All" and "Pl" are written out in the list. Beside the ring road the place may lie under its lanes.
		if here != ParisMap.RING_ROAD and here.get_slice(" ", 1).to_lower() != ParisPlaces.name(i).get_slice(" ", 1).to_lower():
			astray.append("%s: %s" % [ParisPlaces.label(i), here])
	var streets := ParisPlaces.count() - ParisPlaces.first_street()
	check(astray.is_empty(), "the list of the GPS has %d streets where the map has them, or run tools/paris/street_list.py %s" % [streets, astray.slice(0, 5)])
	check(labels.size() == streets and streets > map._streets.size(), "and each says which one it is, if there are several of that name")
	var known := {}
	for i in range(ParisPlaces.first_street(), ParisPlaces.count()):
		known[ParisPlaces.name(i).to_lower()] = true
	var lost := Array(map._streets).filter(func(s: String) -> bool: return not known.has(s.to_lower()))
	check(lost.size() < map._streets.size() * 0.01, "%d of %d names are not in it: too small, short forms or beyond the edge" % [lost.size(), map._streets.size()])
	City.paris = null


## The names on the big map stand on their streets, or labels.bin is older than the map. None covers another, whatever one looks at.
func _check_map_names(map: ParisMap) -> void:
	City.paris = map
	var places := CityMap.PLACES.merged(CityMap.LOCAL_PLACES)
	var names := MapNames.new(places)
	var unknown := {}
	var famous := "".join(PackedStringArray(Monuments.LIST.map(func(m: Array) -> String: return m[0])))
	for c in "".join(names._names) + "".join(PackedStringArray(places.keys())) + famous:
		if not (Paper.TEXT.has_char(c.unicode_at(0)) and Paper.BOLD.has_char(c.unicode_at(0)) and Enamel.PLACE.has_char(c.unicode_at(0))
				and Enamel.PLATE.has_char(c.to_upper().unicode_at(0))):
			unknown[c] = true
	check(unknown.is_empty(), "the letters of the map, the signs and the plates have every character of its names %s" % [unknown.keys()])
	var cut := []
	var listed := ""
	for i in ParisPlaces.count():
		listed += ParisPlaces.label(i)
		# In the directory a name has two rows, and in the first one stands where the street is and how far.
		var where := CommandLine.beside(ParisPlaces.name(i), ParisPlaces.label(i).trim_prefix(ParisPlaces.name(i)).trim_prefix(" (").trim_suffix(")").replace(", ", " "))
		var rows := CommandLine.in_two(ParisPlaces.name(i), CommandLine.TO - CommandLine.FROM - 3 - 8 - where.length())
		if rows[-1].length() > CommandLine.TO - CommandLine.FROM - 4 or not ParisPlaces.name(i).begins_with(rows[0] + ("" if rows.size() == 1 else " ")):
			cut.append(ParisPlaces.label(i))
	check(_not_on_minitel(listed).is_empty() and cut.is_empty(), "the directory has every character of %d places, and room for their names %s %s" % [ParisPlaces.count(), _not_on_minitel(listed), cut])
	var stamped := PackedStringArray(places.keys()) + PackedStringArray(map._streets)
	var small := Array(stamped).filter(func(s: String) -> bool: return MetroTicket.dot_of(MetroTicket.rows_of(s)) < 2.6)
	var lacking := _not_on_minitel("".join(Array(stamped).map(func(s: String) -> String: return "".join(MetroTicket.rows_of(s)))))
	check(small.is_empty() and lacking.is_empty(), "each of them can be stamped on the métro ticket, large enough to read %s %s" % [small, lacking])
	var tiny := []
	for street in map._streets:
		var rows := Enamel.in_rows(street.to_upper(), StreetPlate.SIZE.x - 26.0, StreetPlate.ONE_ROW, StreetPlate.ONE_ROW_LEAST, StreetPlate.TWO_ROWS)
		if int(rows[-1]) < 12:
			tiny.append("%s (%s)" % [street, rows[-1]])
	check(tiny.is_empty(), "the name of every street can be read on the plate above the minimap %s" % [tiny])
	var astray := []
	var known := {}
	for i in names._at.size():
		var title := names._names[names._name[i]]
		known[title.to_lower()] = true
		if title == "La Seine":
			continue
		# Its middle may lie on a crossing.
		var on := false
		for part: float in [0.0, 0.15, -0.15, 0.3, -0.3]:
			var p := names._at[i] + Vector2.from_angle(names._angle[i]) * names._room[i] * part
			if title == ParisMap.RING_ROAD:
				on = _by_the_ring(map.roads, p)
			else:
				on = map.street_name(Vector3(p.x, 0.0, p.y)).get_slice(" ", 1).to_lower() == title.get_slice(" ", 1).to_lower()
			if on:
				break
		if not on:
			astray.append("%s at %s" % [title, names._at[i]])
	var lost := Array(map._streets).filter(func(s: String) -> bool: return not known.has(s.to_lower()))
	check(astray.size() < names._at.size() * 0.01 and lost.size() < map._streets.size() * 0.01, "%d of %d names on the map stand beside their street, %d of %d streets have none, or run tools/paris/map_names.py %s"
		% [astray.size(), names._at.size(), lost.size(), map._streets.size(), astray.slice(0, 5)])

	var size := Vector2(1440, 810)
	var over := []
	var gone := []
	var most := 0
	var seen := {}
	for view: Array in [[0.11, "Notre-Dame"], [0.22, "Notre-Dame"], [0.31, "Pigalle"], [0.35, "Concorde"], [0.45, "Bastille"], [0.6, "Clichy"], [0.8, "Porte de Bagnolet"], [1.1, "Orsay"], [2.0, "Panthéon"]]:
		var scale: float = view[0]
		var center: Vector2 = places[view[1]]
		names.clear(center, scale, size)
		names.choose(center, scale, size)
		most = maxi(most, names.shown.size())
		var boxes: Array[PackedVector2Array] = []
		var before := {}
		for k in names.shown.size():
			var box := names.box(k)
			for p in box:
				if not Rect2(Vector2.ZERO, size).has_point(p):
					over.append("%s beyond the edge at %.2f" % [names.title(k), scale])
			for other in boxes.size():
				if not Geometry2D.intersect_polygons(box, boxes[other]).is_empty() or names.title(k) == names.title(other) and names.shown_at[k].distance_to(names.shown_at[other]) < 400.0:
					over.append("%s, %s at %.2f" % [names.title(k), names.title(other), scale])
			boxes.append(box)
			seen[names.title(k)] = scale
			if Rect2(Vector2.ZERO, size).grow(-250.0).has_point(names.shown_at[k]):
				before[names.shown[k]] = names.title(k)
		# Whoever drags the map a little sees the same names again.
		var moved := center + Vector2(23.0, 11.0) / scale
		names.clear(moved, scale, size)
		names.choose(moved, scale, size)
		for i: int in before:
			if not i in names.shown:
				gone.append("%s at %.2f" % [before[i], scale])
		names.clear(center, scale, size)
		names.take(Rect2(Vector2.ZERO, size))
		names.choose(center, scale, size)
		if not names.shown.is_empty():
			over.append("a name where nothing may stand")
	check(over.is_empty() and most > 50 and most < 150, "up to %d names of streets fit on the big map. None covers another or stands there twice %s" % [most, over.slice(0, 5)])
	check(gone.size() < 8, "%d of them give way when one drags it a little %s" % [gone.size(), gone.slice(0, 5)])
	var wanted := ["La Seine", ParisMap.RING_ROAD, "Boulevard Saint-Germain", "Rue de Rivoli", "Avenue des Champs Élysées", "Boulevard de Clichy", "Rue Monge"].filter(func(t: String) -> bool: return not seen.has(t))
	check(wanted.is_empty() and not seen.has("Place de la Bastille"), "the large streets have their names, and a square does without if a landmark says it %s" % [wanted])
	City.paris = null


## Whether a lane of the ring road passes within its width of p, above or below.
func _by_the_ring(roads: ParisRoads, p: Vector2) -> bool:
	for l in roads.lanes_near(Vector3(p.x, 0.0, p.y), 40.0):
		if roads.on_ring(l):
			for k in range(roads.lane_at[l], roads.lane_at[l + 1] - 1):
				var a := roads.lane_points[k]
				var b := roads.lane_points[k + 1]
				if Geometry2D.get_closest_point_to_segment(p, Vector2(a.x, a.z), Vector2(b.x, b.z)).distance_to(p) < 20.0:
					return true
	return false


## A few letters find a place, however one writes it, and a road leads there.
func _check_places(gps: GpsRouter) -> void:
	var expected := {"louvre": "Louvre", "eiffel": "Tour Eiffel", "eiffel tower": "Tour Eiffel", "SACRE COEUR": "Sacré-Cœur", "gare du nord": "Gare du Nord", "etoile": "Arc de Triomphe",
		"rivoli": "Rue de Rivoli (1er, 4e)", "rue de rivoli": "Rue de Rivoli (1er, 4e)", "12 rue de rivoli": "Rue de Rivoli (1er, 4e)", "bd st germain": "Boulevard Saint-Germain (5e, 6e, 7e)",
		"champs elysees": "Avenue des Champs Élysées (8e)", "rue de l'opéra": "Avenue de l'Opéra (1er, 2e)", "faubourg st honore": "Rue du Faubourg Saint-Honoré (8e)",
		"victor hugo 16e": "Avenue Victor Hugo (16e)", "victor hugo montrouge": "Rue Victor Hugo (Montrouge)", "clichy": "Clichy", "periph": "Boulevard Périphérique", "place d'italie": "Place d’Italie",
		"notre dame": "Notre-Dame", "st sulpice": "Église Saint-Sulpice (6e)", "st germain pantin": "Église Saint-Germain (Pantin)", "pompidou": "Centre Pompidou (4e)", "picasso": "Hôtel Salé (3e)", "mairie 5": "Mairie du 5e (5e)",
		"mairie du 11e": "Mairie du 11e (11e)", "moulin rouge": "Moulin-Rouge (18e)", "senat": "Palais du Luxembourg (6e)", "pompiers montmartre": "Caserne de Montmartre (18e)", "piaf": "Tombe d’Édith Piaf (20e)",
		"danton": "Rue Danton (6e)", "sorbonne": "Sorbonne (5e)", "statue danton": "Statue de Danton (6e)", "gare montparnasse": "Gare Montparnasse (15e)", "pont neuf": "Pont Neuf (1er, 6e)", "lafayette": "Galeries Lafayette (9e)"}
	var wrong := {}
	for typed: String in expected:
		var found := ParisPlaces.find(typed)
		if found.is_empty() or ParisPlaces.label(found[0]) != expected[typed]:
			wrong[typed] = Array(found).slice(0, 3).map(func(i: int) -> String: return ParisPlaces.label(i))
	check(wrong.is_empty(), "a few letters find a place or a street %s" % wrong)
	check(ParisPlaces.find("xyzzy").is_empty() and ParisPlaces.find("rue").size() == ParisPlaces.MOST and ParisPlaces.find("").size() == ParisPlaces.ring(), "nothing, very much and all names on the map")
	var t0 := Time.get_ticks_usec()
	for typed: String in ["r", "ru", "rue", "rue d", "rue de"]:
		ParisPlaces.find(typed)
	var ms := (Time.get_ticks_usec() - t0) / 5000.0
	check(ms < 40.0, "a letter takes %.1f ms" % ms)
	var lost := []
	var no_road := []
	var famous := range(ParisPlaces.ring() + 1, ParisPlaces.first_street())
	var labels := {}
	for i in ParisPlaces.count():
		labels[ParisPlaces.label(i)] = true
	check(famous.size() == Monuments.LIST.size() and famous.size() > 700 and labels.size() == ParisPlaces.count(), "%d famous buildings can be found, and no two places are called the same" % famous.size())
	for i: int in famous:
		var again := ParisPlaces.find(ParisPlaces.label(i), 1)
		if again.is_empty() or again[0] != i:
			lost.append(ParisPlaces.label(i))
	for i: int in range(ParisPlaces.first_street(), ParisPlaces.count(), 151) + range(famous[0], famous[-1], 23):
		var again := ParisPlaces.find(ParisPlaces.label(i))
		if again.is_empty() or again[0] != i:
			lost.append(ParisPlaces.label(i))
		var to := ParisPlaces.at(i)
		if not gps.set_destination(ParisMap.START, Vector2.LEFT, to, "", true) or gps.points[-1].distance_to(to) > 450.0:
			no_road.append(ParisPlaces.label(i))
	check(lost.is_empty(), "a completed line finds its own place first %s" % [lost])
	check(no_road.is_empty(), "a road leads to every one of them %s" % [no_road])
	var here := Vector2(-3700.0, -2200.0)
	var ring := ParisPlaces.at(ParisPlaces.ring(), here)
	check(City.paris.roads.on_ring(City.paris.roads.nearest(Vector3(ring.x, 0.0, ring.y))[0]) and ring.distance_to(here) < 2500.0, "the ring road is reached at its nearest point (%.0f m)" % ring.distance_to(here))


## GPS routing in the invented city and in 1984 Paris, plus CityMap & HUD integration.
func _test_gps() -> void:
	# 1. Formatting and invented-city street naming helpers.
	check(GpsRouter.format_distance(12.0) == "12 m" and GpsRouter.format_distance(47.0) == "45 m"
			and GpsRouter.format_distance(324.0) == "320 m" and GpsRouter.format_distance(4240.0) == "4,2 km",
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
	_check_places(gps)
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
	game.args = {"city": "invented", "car": "fiesta"}
	root.add_child(game)
	await frames(20)
	var menu: PauseMenu = game.pause_menu
	var cmap: CityMap = menu.city_map
	check(not game.gps.active and not game.hud.direction.visible, "GPS starts inactive with card hidden")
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
	check(game.hud.direction.visible and game.hud.minimap.gps == game.gps,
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
	check(not game.gps.active and game.hud.direction.visible and game.hud.direction.arrived,
		"arriving at the destination shows the arrival toast on the HUD")
	game.hud.direction.step(4.0)
	check(not game.hud.direction.visible, "and the arrival toast fades out automatically")
	game.queue_free()
	await frames(2)

	# 5. End-to-end Paris CLI --gps and landmark snapping/toggling on CityMap.
	var pgame: Node = load("res://scenes/main.tscn").instantiate()
	pgame.args = {"gps": "Tour Eiffel", "cars": "0", "peds": "0"}
	root.add_child(pgame)
	await frames(15)
	check(pgame.gps.active and pgame.gps.destination_name == "Tour Eiffel" and pgame.hud.direction.visible,
		"--gps='Tour Eiffel' starts Paris with an active route and turn-by-turn HUD")
	check(pgame.tod.clock_text().begins_with("06:0"), "without --hour, the day starts at six (%s)" % pgame.tod.clock_text())
	var own: Vehicle = pgame.last_vehicle
	var off := (own.global_position - ParisMap.START_CAR) * Vector3(1.0, 0.0, 1.0)
	check(own.preset not in CarDistribution.AT_WORK and off.length() < 2.0,
		"without --car, any car but a bus, the postal van or the police car stands at the start (%s)" % own.preset)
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
	await _check_teleport(pgame)
	pgame.queue_free()
	await frames(2)


## Shift and a click on the map, or R, take the player there. Then the flights that only Paris has: under a bridge, and into the river.
func _check_teleport(game: Node) -> void:
	var cmap: CityMap = game.pause_menu.city_map
	var p: Player = game.player
	var arrive := func() -> void:
		var n := 0
		while game._jumping and n < 600:
			await process_frame
			n += 1
		await frames(60)
	var off := func(at: Vector3, place: String) -> float: return Vector2(at.x, at.z).distance_to(CityMap.PLACES[place])
	var ticket: MetroTicket = game.ticket
	check(not ticket.shown and ticket.stamped.is_empty(), "a game that a test makes shows no ticket")
	await _tap(KEY_M)
	var way: float = game._here().distance_to(CityMap.PLACES["Louvre"])
	var clock: String = game.tod.clock_text()
	await _mouse_click(cmap, cmap._project(CityMap.PLACES["Louvre"]), MOUSE_BUTTON_LEFT, true)
	check(game._jumping and ticket.shown, "Shift and a click on the map start the jump, behind a métro ticket")
	var expected := PackedStringArray([clock, "Louvre", "1er ARRT   " + ("%d M" % (roundi(way / 10.0) * 10) if way < 995.0 else ("%.1f KM" % (way / 1000.0)).replace(".", ","))])
	check(ticket.stamped == expected, "with the time, the place and the way there: %s, and not %s" % [ticket.stamped, expected])
	await arrive.call()
	check(not paused and not game.pause_menu.visible and not game.gps.active, "then the game goes on, without a GPS route")
	check(not ticket.shown and ticket.filled == 1.0 and ticket._picture == null and MetroTicket.filling == null and not root.disable_3d,
		"the ticket is cancelled and gone, and so is its picture")
	check(off.call(p.global_position, "Louvre") < 150.0 and p.grounded and game.chunks.is_loaded_at(p.global_position)
			and absf(p.global_position.y - City.ground_height(p.global_position.x, p.global_position.z)) < 0.3,
		"the player stands at the Louvre (%.0f m from its middle)" % off.call(p.global_position, "Louvre"))
	var eye: Vector3 = game.rig.camera.global_position
	check(eye.distance_to(p.global_position) < 7.0, "and so does the camera")

	game._enter_vehicle(game.last_vehicle)
	var v: Vehicle = game.vehicle
	game._toggle_flight()
	game.teleport(CityMap.PLACES["Bastille"])
	await arrive.call()
	check(off.call(v.global_position, "Bastille") < 100.0 and v.grounded_wheels == 4 and v.flight == null and v.global_basis.y.y > 0.95,
		"whoever drives arrives with the car, on a street (%.0f m away)" % off.call(v.global_position, "Bastille"))
	check(game.rig.camera.global_position.distance_to(v.global_position) < 12.0, "with the camera behind it")
	var before := v.global_position
	await _tap(KEY_M)
	await _tap(KEY_R)
	await arrive.call()
	check(v.global_position.distance_to(before) > 50.0 and v.grounded_wheels >= 3, "R goes to a random place (%s)" % City.paris.street_name(v.global_position))
	Settings.teleporting = false
	before = v.global_position
	await _tap(KEY_M)
	await _mouse_click(cmap, cmap._project(CityMap.PLACES["Louvre"]), MOUSE_BUTTON_LEFT, true)
	await _tap(KEY_R)
	check(paused and not game._jumping and game.gps.active, "with the setting off, Shift and a click only set the GPS")
	Settings.teleporting = true
	game.gps.clear()
	await _tap(KEY_M)

	# Down the river, through the middle arch of the bridge's long arm. Until 2026-12-30 this led through the ground of the island 150 m away,
	# where the walls of the Palais de Justice caught a car now and then: so look for the deck above it as well.
	var arch := Vector3(-286.2, 2.5, -372.8)
	var downstream := Vector3(-0.878, 0.0, -0.478).normalized()
	game.teleport(Vector2(arch.x, arch.z))
	await arrive.call()
	game._toggle_flight()
	v.flight.lever = Flight.NOTCHES.find(100.0)
	v.place(arch - downstream * 60.0, downstream)
	var lowest := INF
	var highest := -INF
	var below := 0
	var astray := 0.0
	for i in 330:
		await physics_frame
		var at := v.global_position
		lowest = minf(lowest, at.y)
		highest = maxf(highest, at.y)
		below += int(City.ground_height(at.x, at.z) > 7.0)
		astray = maxf(astray, absf((at - arch).cross(downstream).y))
	var past := (v.global_position - arch).dot(downstream)
	check(lowest > 1.5 and highest < 3.5 and below > 30 and past > 40.0 and astray < 0.3,
		"a car can fly under the Pont Neuf (%s: %.1f to %.1f m high, %d ticks below the deck, %.0f m past it, at most %.2f m off its line)" % [v.preset, lowest, highest, below, past, astray])
	game._toggle_flight()
	var wet := false
	for i in 360:
		await physics_frame
		wet = wet or v.global_position.y < -2.0
	check(wet and v.grounded_wheels == 4 and v.global_position.y > 2.0, "dropped into the Seine, it is put back on a street")


## Turns the mouse wheel by so many clicks: up, or down if negative.
func _scroll(clicks: int) -> void:
	for i in absi(clicks):
		for down in [true, false]:
			var ev := InputEventMouseButton.new()
			ev.button_index = MOUSE_BUTTON_WHEEL_UP if clicks > 0 else MOUSE_BUTTON_WHEEL_DOWN
			ev.pressed = down
			Input.parse_input_event(ev)
	await frames(2)


## Holds a key down for so many ticks.
func _hold(key: Key, ticks: int) -> void:
	for down in [true, false]:
		var ev := InputEventKey.new()
		ev.physical_keycode = key
		ev.keycode = key
		ev.pressed = down
		Input.parse_input_event(ev)
		await frames(ticks if down else 1)


func _mouse_click(ctrl: Control, local_pos: Vector2, button: MouseButton, shift := false) -> void:
	for down in [true, false]:
		var ev := InputEventMouseButton.new()
		ev.shift_pressed = shift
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


# --- Doors -------------------------------------------------------------------------------------------------------

## People get into every car and out of it by its doors, and the player does so in the game.
func _test_doors() -> void:
	_add_ground()
	var kinds := []
	for kind: String in VehicleFactory.KINDS:
		if CarDoor.has_doors(kind):
			kinds.append(kind)
	check(kinds.size() == VehicleFactory.KINDS.size(), "all vehicles have doors (%d of %d)" % [kinds.size(), VehicleFactory.KINDS.size()])
	var wrong := []
	for kind: String in kinds:
		var shape: Dictionary = DoorShapes.SHAPES[VehicleFactory.preset_of(kind).get("model", kind)]
		var line: Array = shape["line"]
		if line.size() < 8 or line.size() > 80 or shape["edge"].size() != line.size() / 2:
			wrong.append("%s (%d points)" % [kind, line.size() / 2])
	check(wrong.is_empty(), "every door has an outline of 4 to 40 points %s" % [wrong])
	await _check_acts(kinds)
	await _check_boarding()


## Everybody at once, each with a car of their own: in by both doors, and out again.
func _check_acts(kinds: Array) -> void:
	var cars := []
	for i in kinds.size():
		var v := VehicleFactory.create(kinds[i], VehicleFactory.default_color(kinds[i]))
		world.add_child(v)
		v.place(Vector3((i % 8) * 20.0, v.ride_height, (i / 8) * 20.0), Vector3(0.6, 0.0, 1.0))
		cars.append(v)
	await frames(60)
	for side: int in [-1, 1]:
		for entering: bool in [true, false]:
			var acts := []
			var said := {}
			for v: Vehicle in cars:
				if not side in CarDoor.sides(v.preset):
					continue
				var who := Person.create(["man_jacket", "woman_suit", "man_old"][acts.size() % 3])
				if entering:
					world.add_child(who)
					var at := BoardingAct.stand_at(v, side)
					who.global_transform = v.body_mesh.global_transform * Transform3D(Basis(Vector3.UP, side * 1.2), Vector3(side * (at.x + 0.15), 0.0, at.y + 0.15))
				var act := BoardingAct.enter(who, v, side) if entering else BoardingAct.leave(who, v, side)
				for what: String in ["seated", "outside", "finished", "opened", "shut"]:
					act.connect(what, func() -> void: said[[v, what]] = act.time)
				acts.append(act)
			var stretched := {}
			var most := 0.0
			var last := {}
			var jerk := {}
			for n in 200:
				await physics_frame
				for act: BoardingAct in acts:
					var p := act._puppet
					var hips := p.place(p.pelvis).origin
					var head := p.place(p.head).origin
					if not hips.is_finite() or hips.distance_to(head) > 0.75 or hips.distance_to(head) < 0.25:
						stretched[act.vehicle.preset] = hips.distance_to(head)
					if last.has(act) and head.distance_to(last[act]) > 0.12:
						jerk[act.vehicle.preset] = "%.2f" % head.distance_to(last[act])
					last[act] = head
				for v: Vehicle in cars:
					if v.door != null:
						most = maxf(most, v.door.openness)
			var late := []
			var off := []
			for act: BoardingAct in acts:
				var kind: String = act.vehicle.preset
				var names := ["opened", "seated" if entering else "outside", "finished"]
				if entering or CarDoor.sides(kind).size() > 1:
					names.append("shut")      # that of a bus shuts by itself, once everybody is off
				for what: String in names:
					if not said.has([act.vehicle, what]):
						late.append("%s: %s" % [kind, what])
				var seat: Vector3 = VehicleFactory.preset_of(kind)["seat"]
				var p := act._puppet
				var hips := BoardingAct._to_skeleton(p.place(p.pelvis).origin)
				var far := hips.distance_to(seat) if entering else absf(hips.y - BoardingAct.HIP)
				if far > 0.08:
					off.append("%s: %.2f" % [kind, far])
				var who := act.release()
				who.queue_free()
			var way := "%s by the %s door" % ["in" if entering else "out", "left" if side < 0 else "right"]
			check(late.is_empty(), "%s: everybody gets to the end %s" % [way, late])
			check(off.is_empty(), "%s: they end %s %s" % [way, "on the seat" if entering else "on their feet", off])
			check(stretched.is_empty() and most > 0.8, "%s: nobody is torn apart, and the doors open (%.2f) %s" % [way, most, stretched])
			check(jerk.is_empty(), "%s: they duck without a jerk %s" % [way, jerk])
			await frames(2)
	for v: Vehicle in cars:
		v.queue_free()
	await frames(2)


## Where the hips really are, in the frame of the car.
func _hips_beside(act: BoardingAct) -> Vector3:
	var skel: Skeleton3D = act.person.find_children("*", "Skeleton3D", true, false)[0]
	return act.vehicle.global_transform.affine_inverse() * (skel.global_transform * skel.get_bone_global_pose(act._puppet.pelvis).origin)


## Waits until `done` says so, for `secs` at most. Returns how long it took (s), or INF.
func _until(done: Callable, secs: float) -> float:
	for i in int(secs * 60.0):
		if done.call():
			return i / 60.0
		await physics_frame
	return INF


## Follows the player as they are drawn, picture by picture, until the act is over and for half a second more. Returns how long it took (s),
## the longest jump of hips or head from one picture to the next (m), and in how many pictures the player was missing or there twice.
func _watch_boarding(game: Node, v: Vehicle, secs: float) -> Array:
	var who: Person = game.player.visual
	var skel: Skeleton3D = who.find_children("*", "Skeleton3D", true, false)[0]
	var bones: Array[int] = [skel.find_bone("pelvis"), skel.find_bone("head")]
	var last: Array[Vector3] = [Vector3.INF, Vector3.INF]
	var over := INF
	var jump := 0.0
	var wrong := 0
	var n := 0
	while n < secs * 60.0 and n / 60.0 < over + 0.5:
		await process_frame
		n += 1
		if over == INF and not game.boarding.busy():
			over = n / 60.0
		var here := who.is_inside_tree() and who.is_visible_in_tree()
		if here == v.occupant.visible:
			wrong += 1
		for k in 2:
			var at := skel.get_global_transform_interpolated() * skel.get_bone_global_pose(bones[k]).origin if here else Vector3.INF
			if here and last[k].is_finite():
				jump = maxf(jump, at.distance_to(last[k]))
			last[k] = at
	return [over, jump, wrong]


func _hips_drawn(who: Person) -> Vector3:
	var skel: Skeleton3D = who.find_children("*", "Skeleton3D", true, false)[0]
	return skel.get_global_transform_interpolated() * skel.get_bone_global_pose(skel.find_bone("pelvis")).origin


## Nobody else drives or stands where the player will be, beside the driver's door: they would take that car, or be run over.
func _is_alone(game: Node, c: Vehicle) -> bool:
	var beside := c.global_transform * Vector3(-1.7, 0.0, 0.6)
	for ai: AIDriver in game.traffic.drivers:
		if ai.vehicle != c and ai.pos.distance_to(beside) < 6.0:
			return false
	return game.traffic.parking.nearest(beside + Vector3.UP * 0.9, 3.0) == null


## Up the step of a bus, past the driver if there is one, and out again. One gets in at the front on the right, whichever side one comes from.
func _check_bus_door(game: Node, kind: String, driven: bool) -> void:
	var traffic: ParisTraffic = game.traffic
	var p: Player = game.player
	var by: Boarding = game.boarding
	var place := _place_for_a_bus(traffic, p.global_position)
	check(not place.is_empty(), "there is room for a bus (%s)" % kind)
	if place.is_empty():
		return
	var at: Vector3 = place[1]
	var way: Vector3 = place[2]
	p.teleport(at + way.cross(Vector3.UP) * 6.0 + Vector3.UP * 0.5)
	await frames(10)
	_clear_street(traffic, at)
	var v: Vehicle
	if driven:
		var ai := traffic._new_driver(kind, VehicleFactory.default_color(kind)) as ParisDriver
		ai.start_on(traffic, place[0], 25.0)
		traffic._put_on_road(ai)
		await _until(func() -> bool: return ai.vehicle != null, 3.0)
		v = ai.vehicle
		check(v != null, "a %s with a driver comes along" % kind)
		if v == null:
			return
		p.teleport(v.global_transform * Vector3(2.0, 0.0, -3.0))
	else:
		v = traffic._acquire_vehicle(traffic.fleet_of(kind), VehicleFactory.default_color(kind))
		v.place(at + Vector3.UP * v.ride_height, Vector3(way.x, 0.0, way.z).normalized())
		await frames(5)
		p.teleport(v.global_transform * Vector3(-1.9, 0.0, -2.0))
	await frames(3)
	game._toggle_vehicle()
	check(by.vehicle == v and by.side == 1, "the player heads for the front door of the bus (%s)" % [by.vehicle.preset if by.vehicle != null else "none"])
	var seen := {"thrown": false}
	var t: float = await _until(func() -> bool:
		if by._driver != null:
			seen["thrown"] = true
		return game.vehicle == v and not by.busy(), 16.0)
	check(t < 13.0 and seen["thrown"] == driven and v.controller == null, "%s, and is at the wheel (%.1f s)" % ["waits for the driver to get out" if driven else "walks around it", t])
	check(v.door == null and not p.is_inside_tree(), "with the door shut")
	await frames(30)
	_clear_street(traffic, v.global_position)      # or somebody who passes the bus on the right runs the player over
	game._toggle_vehicle()
	check(by.state == Boarding.LEAVING, "gets up again")
	t = await _until(func() -> bool: return not by.busy(), 6.0)
	await frames(60)
	var out := v.global_transform.affine_inverse() * p.global_position
	check(t < 3.5 and out.x > v.half_extents.x and out.z < -3.0 and p.grounded and v.door == null, "and steps down at the front, and the door shuts (%.1f s, %.1f, %.1f)" % [t, out.x, out.z])
	traffic._release_vehicle(v)
	await frames(5)


## The player in the game: around the car to the door, in, out, away again, and somebody else's car.
func _check_boarding() -> void:
	var game: Node = load("res://scenes/main.tscn").instantiate()
	game.args = {"car": "golf1"}
	root.add_child(game)
	await frames(30)
	var p: Player = game.player
	var v: Vehicle = game.last_vehicle
	var by: Boarding = game.boarding
	var shown := v.occupant.mesh
	# From the sidewalk, on the wrong side of the car.
	p.teleport(v.global_transform * Vector3(1.9, 0.0, 0.3) + Vector3.UP * 0.2)
	await frames(20)
	game._toggle_vehicle()
	check(by.state == Boarding.WALKING and game.vehicle == null, "the player sets out for the door")
	var inside := false
	var t := 0.0
	while by.state == Boarding.WALKING and t < 8.0:
		await physics_frame
		t += 1.0 / 60.0
		var at := v.global_transform.affine_inverse() * p.global_position
		inside = inside or (absf(at.x) < v.half_extents.x and absf(at.z) < v.half_extents.z)
	check(by.state == Boarding.ENTERING and not inside and t < 4.5, "around the car, not through it (%.1f s)" % t)
	await frames(12)
	var stands := _hips_beside(by.act)
	check(stands.x < -v.half_extents.x and stands.x > -v.half_extents.x - 0.8, "stands at the door (%.1f, %.1f)" % [stands.x, stands.z])
	var seated: float = await _until(func() -> bool: return game.vehicle == v, 4.0)
	check(seated < 2.0 and not p.is_inside_tree() and not v.occupant.visible, "and is at the wheel %.1f s later" % seated)
	t = await _until(func() -> bool: return not by.busy(), 3.0)
	await frames(2)
	check(t < 1.0 and v.occupant.visible and v.occupant.mesh == Look.seated_mesh(Wardrobe.model_of(Wardrobe.PLAYER)) and v.door == null and p.visual.get_parent() == p,
		"the door is shut, and the player sits there as themselves")
	game._toggle_vehicle()
	check(game.vehicle == null and p.is_inside_tree() and by.state == Boarding.LEAVING and not v.occupied, "getting out ends the ride at once")
	var seen := await _watch_boarding(game, v, 4.0)
	t = seen[0]
	check(seen[1] < 0.15 and seen[2] == 0, "in one piece all the way: no jump longer than %.2f m, missing or there twice in %d pictures" % [seen[1], seen[2]])
	var out := v.global_transform.affine_inverse() * p.global_position
	check(t < 2.2 and out.x < -v.half_extents.x and p.grounded and p.visual.is_visible_in_tree() and v.door == null and not v.occupant.visible
		and v.occupant.mesh == shown, "and the player stands beside the car (%.1f s, %.1f m)" % [t, out.x])
	# Impatient: off as soon as both feet are on the ground, and the door falls shut by itself.
	game._toggle_vehicle()
	await _until(func() -> bool: return by.act != null and by.act.time > 0.2, 8.0)
	stands = _hips_beside(by.act)
	check(stands.x < -v.half_extents.x, "gets in again on the same side (%.1f, %.1f)" % [stands.x, stands.z])
	seen = await _watch_boarding(game, v, 8.0)
	check(game.vehicle == v and seen[1] < 0.15 and seen[2] == 0, "in without a jump too (%.2f m, %d pictures)" % [seen[1], seen[2]])
	game._toggle_vehicle()
	await frames(20)
	Input.action_press("move_back")
	t = await _until(func() -> bool: return by.act.is_outside or not by.busy(), 4.0)
	check(t < 1.1 and v.door != null, "whoever is in a hurry walks off before the door is shut (%.1f s)" % t)
	seen = await _watch_boarding(game, v, 2.0)
	check(seen[0] < 0.1 and seen[1] < 0.15 and seen[2] == 0, "and doesn't jump either (%.2f m, %d pictures)" % [seen[1], seen[2]])
	await frames(20)
	Input.action_release("move_back")
	check(v.door == null, "and it falls shut")
	# A change of mind on the way.
	p.teleport(v.global_transform * Vector3(1.9, 0.0, 0.3) + Vector3.UP * 0.2)
	await frames(10)
	game._toggle_vehicle()
	await frames(20)
	Input.action_press("move_back")
	await frames(3)
	Input.action_release("move_back")
	check(not by.busy() and p.guide.x == INF, "any step elsewhere calls it off")
	# A wall along the driver's side.
	var wall := StaticBody3D.new()
	wall.collision_layer = Layers.WORLD
	var cs := CollisionShape3D.new()
	cs.shape = BoxShape3D.new()
	cs.shape.size = Vector3(0.2, 3.0, 12.0)
	wall.add_child(cs)
	game.add_child(wall)
	wall.global_transform = v.global_transform * Transform3D(Basis.IDENTITY, Vector3(-v.half_extents.x - 0.35, 0.0, 0.0))
	await frames(20)
	game._toggle_vehicle()
	t = await _until(func() -> bool: return game.vehicle == v and not by.busy(), 10.0)
	check(t < 6.0 and by.side == 1, "beside a wall, the player takes the other door and slides over (%.1f s)" % t)
	game._toggle_vehicle()
	t = await _until(func() -> bool: return not by.busy(), 5.0)
	await frames(10)
	out = v.global_transform.affine_inverse() * p.global_position
	check(t < 3.5 and out.x > v.half_extents.x and p.grounded, "and gets out on that side (%.1f s)" % t)
	wall.queue_free()
	# A car with a driver, and one that stands parked.
	var taken: Vehicle = null
	for i in 60 * 20:
		await physics_frame
		for ai: AIDriver in game.traffic.drivers:
			var c := ai.vehicle
			if c != null and not ai.gave_up and CarDoor.has_doors(c.preset) and c.is_visible_in_tree() and CarDoor.room(c, -1) >= 1.0 and c.global_position.y < City.ground_height(c.global_position.x, c.global_position.z) + 1.0 and _is_alone(game, c):
				taken = c
				break
		if taken != null:
			break
	check(taken != null, "there is traffic nearby")
	if taken != null:
		var look := taken.driver_look
		var beside := taken.global_transform * Vector3(-1.7, 0.0, 0.6)
		p.teleport(Vector3(beside.x, City.ground_height(beside.x, beside.z) + 0.05, beside.z))
		p.velocity = taken.linear_velocity
		await frames(2)
		game._toggle_vehicle()
		check(by.vehicle == taken and taken.controller.halted, "the driver of a %s stops (the player heads for %s, %s)" % [taken.preset, by.vehicle.preset if by.vehicle != null else "none", "stunned" if p.stun > 0.0 else "on their feet"])
		var last := {"thrown": false, "at": Vector3.INF, "jump": 0.0}
		t = await _until(func() -> bool:
			if by._driver != null:
				last["thrown"] = true
				last["at"] = _hips_drawn(by._driver.person)
			elif last["at"].is_finite():      # the crowd has them now
				last["jump"] = INF
				for i: int in game.peds.peds_near(taken.global_position, 14.0):
					if game.peds._view.look_of(i) == look:
						var here: Vector3 = _hips_drawn(game.peds._view._near[i]) if game.peds.is_near(i) else game.peds.pos[i] + Vector3.UP * (last["at"].y - game.peds.pos[i].y)
						last["jump"] = minf(last["jump"], here.distance_to(last["at"]))
				last["at"] = Vector3.INF
			return game.vehicle == taken and not by.busy(), 14.0)
		check(t < 12.0 and last["thrown"] and taken.controller == null, "is pulled out, and the player drives (%.1f s)" % t)
		check(last["jump"] < 0.3, "joins the crowd without a jump (%.2f m)" % last["jump"])
		var ran := -1
		for i: int in game.peds.peds_near(taken.global_position, 14.0):
			if game.peds._view.look_of(i) == look:
				ran = i
		check(ran >= 0, "the driver is one of the people in the street now")
		if ran >= 0:
			t = await _until(func() -> bool: return game.peds.state[ran] != PedestrianManager.WALKING or game.peds._aside[ran] == 0, 25.0)
			check(t < 25.0, "and walks off along the sidewalk (after %.1f s)" % t)
		game._toggle_vehicle()
		await _until(func() -> bool: return not by.busy(), 5.0)
	await _check_bus_door(game, "sc10", true)
	await _check_bus_door(game, "pr180", false)
	game.queue_free()
	await frames(2)


## The drive against the clock from the Porte Dauphine to the Sacré-Cœur (RendezVous), which nothing in the game announces.
func _test_rendezvous() -> void:
	var game: Node = load("res://scenes/main.tscn").instantiate()
	game.args = {"hour": "5.5", "cars": "50", "peds": "30", "at": "-5534,-1589"}
	root.add_child(game)
	await frames(20)
	var r: RendezVous = game.rendezvous
	var p: Player = game.player
	var tod: TimeOfDay = game.tod
	tod.minutes_per_second = 0.0
	var first: Vehicle = game.last_vehicle      # it stands right before the door of the Ferrari to be
	first.place(FilmRoute.CARS[1][2] - FilmRoute.FACING * 36.0 + Vector3.UP * (first.ride_height + 0.6), FilmRoute.FACING)
	_check_film_route()
	_check_ring_roof(game)
	check(r.waiting.is_empty(), "at half past five there is nothing in the tunnel")

	# Somebody waits there and never looks away.
	p.teleport(FilmRoute.CARS[1][2] - FilmRoute.FACING * 15.0 + Vector3.UP * 0.1)
	game.rig.yaw = atan2(-FilmRoute.FACING.x, -FilmRoute.FACING.z)
	game.rig.snap()
	await frames(20)
	check(r._in_view(), "one sees the place from 15 m behind it")
	tod.minutes_per_second = 1.0
	tod.hour = 5.76
	await frames(60)
	check(r.waiting.is_empty(), "the cars don't appear at once under somebody's eyes")
	await frames(int(RendezVous.PATIENCE * 60.0))
	check(r.waiting.size() == 2, "but whoever waits there for a quarter to six gets them")
	check(tod.minutes_per_second == RendezVous.NEAR_TIME, "and around there the clock goes slowly (%.2f)" % tod.minutes_per_second)
	tod.hour = 7.0
	await frames(12)
	check(tod.minutes_per_second == 1.0, "until seven")
	tod.minutes_per_second = 0.0
	tod.hour = 5.76
	r.look_after_cars(true)
	var kinds := r.waiting.map(func(v: Vehicle) -> String: return v.preset)
	check(kinds == ["f275", "w116"], "from a quarter to six a Ferrari and a Mercedes wait there %s" % [kinds])
	if kinds.size() < 2:
		return
	var ferrari := r.waiting[0]
	var mercedes := r.waiting[1]
	await frames(40)
	var stands := true
	var how := ""
	for i in 2:
		var v := r.waiting[i]
		var off: Vector3 = v.global_position - FilmRoute.CARS[i][2] - Vector3.UP * v.ride_height
		if v.grounded_wheels != 4 or off.length() >= 0.15 or v.global_basis.y.y <= 0.99:
			stands = false
			how += "; %s: %d wheels on the ground, %s m off, up %.3f" % [v.preset, v.grounded_wheels, off, v.global_basis.y.y]
			for c: Node3D in game.traffic.cars:
				if c != v and c.global_position.distance_to(v.global_position) < 12.0:
					how += ", %s %s m away at %.1f m/s" % [c.preset, c.global_position - v.global_position, c.linear_velocity.length()]
	check(stands, "both stand on the road, and not on the street above" + how)
	var lane: Array = City.paris.roads.nearest(FilmRoute.CARS[0][2])
	check(lane[2] > 1.75 and lane[2] < 2.7, "the traffic passes them (its lane is %.2f m away)" % lane[2])

	# Seven o'clock.
	tod.hour = 7.0
	await frames(12)
	check(r.waiting.is_empty() and ferrari.is_visible_in_tree(), "at seven they are ordinary cars, and nobody takes them away under the player's eyes")
	game._enter_vehicle(ferrari)
	await frames(3)
	check(r.car == null and not game.hud.countdown.visible and not game.gps.active, "who takes the wheel now just drives")
	game._exit_vehicle()
	ferrari.place(FilmRoute.CARS[0][2] + Vector3.UP * ferrari.ride_height, FilmRoute.FACING)
	tod.hour = 6.0
	r.look_after_cars(true)
	check(r.waiting.size() == 2 and r.waiting.has(ferrari) and r.waiting.has(mercedes), "the next morning they are the same two")

	# At one minute to seven, by the door.
	tod.hour = 6.98
	p.teleport(ferrari.global_transform * Vector3(-1.75, -ferrari.ride_height + 0.05, 0.3))
	for ai: AIDriver in game.traffic.drivers.duplicate():      # or somebody runs the player over in the tunnel
		if ai.pos.distance_to(p.global_position) < 120.0:
			game.traffic._remove_driver(ai, game.traffic.drivers.find(ai))
	game.traffic.target_count = 0
	await frames(3)
	game._toggle_vehicle()
	await _until(func() -> bool: return game.boarding.acting(), 4.0)
	tod.hour = 7.01
	await _until(func() -> bool: return game.vehicle != null, 4.0)
	await frames(2)
	check(r.car == ferrari, "the door was opened before seven: that counts")
	check(game.gps.active and game.gps.fixed and game.gps.destination_name == "Sacré-Cœur" and game.gps.next_turn_street != "" and game.gps.total_distance > 10200.0,
		"the GPS leads to the Sacré-Cœur (%s, %s)" % [game.gps.next_turn_street, GpsRouter.format_distance(game.gps.remaining_distance)])
	check(game.hud.countdown.visible and game.hud.countdown.text == "10:00" and tod.minutes_per_second < 0.02, "ten minutes are left, and the clock keeps real time (%s)" % game.hud.countdown.text)

	# Another destination, another car, a jump: it is over, and nobody says a word.
	game.guide_to(Vector2(0.0, 0.0), "Ailleurs")
	await frames(2)
	check(r.car == null and not game.hud.countdown.visible and game.gps.destination_name == "Ailleurs" and tod.minutes_per_second == 0.0, "whoever sets another destination has given up")
	game.gps.clear()
	r._start(ferrari)
	await frames(2)
	game.vehicle.fly(true)
	await frames(2)
	check(r.car == null and not game.gps.active, "so has whoever flies")
	game.vehicle.fly(false)

	# Gates count in their order only. The car is put there without the city around it.
	r._start(ferrari)
	ferrari.freeze = true
	ferrari.global_position = Vector3(r._gates[2].x, 20.0, r._gates[2].y)
	await frames(2)
	check(r.gate == 0, "no short cut counts")
	for i in 3:
		ferrari.global_position = Vector3(r._gates[i].x, 20.0, r._gates[i].y)
		await frames(2)
	check(r.gate == 3 and r.car == ferrari, "but one gate after the other does (%d)" % r.gate)
	check(game.gps._sync_progress(r._gates[2], false) < FilmRoute.GATES[3][0] and game.gps.off_route_distance < 1.0, "the GPS knows where on the way that is")

	# In time. The rest of the way is left out.
	var up := FilmRoute.STOP
	ferrari.global_position = up + Vector3.UP * 3.0
	game._set_focus(up)
	game.chunks.load_now()
	City.paris.sync_street(up)
	r.gate = r._gates.size() - 1
	r._aim()
	ferrari.freeze = false
	ferrari.place(up + Vector3.UP * (ferrari.ride_height + 0.05), Vector3.LEFT)
	await frames(30)
	check(r.car == ferrari and r.her == null, "whoever left out a gate has not arrived")
	Settings.best_rendezvous = 477
	r.gate = r._gates.size()
	r.time = 420.6
	await frames(2)
	check(r.car == null and r.her != null and not game.hud.countdown.visible and Settings.best_rendezvous == 420, "in time: she comes, and the time is kept")
	check(game.hud.district_label.text == "7 min 00 s : nouveau record", "\"%s\"" % game.hud.district_label.text)
	if r.her == null:
		return
	var her := r.her
	check(her.global_position.y < up.y - 5.0, "from the foot of the stairs (%.1f m below)" % (up.y - her.global_position.y))
	var steepest := 0.0
	var before := her.global_position
	var t := 0.0
	while not her.arrived() and t < 25.0:
		await physics_frame
		t += 1.0 / 60.0
		steepest = maxf(steepest, absf(her.global_position.y - before.y) * 60.0)
		before = her.global_position
	check(t < 18.0 and steepest < 2.0 and absf(her.global_position.y - up.y) < 1.0, "she walks up in %.0f s" % t)
	game.at_once = true
	game._toggle_vehicle()
	await frames(3)
	p.teleport(Vector3(up.x + 0.3, City.ground_height(up.x + 0.3, up.z - 2.4), up.z - 2.4))      # the car stands between them
	var nearest := [INF]
	t = await _until(func() -> bool:
		nearest[0] = minf(nearest[0], ferrari.distance_to_body(her.global_position + Vector3.UP * 0.5))
		return r.can_embrace() and her.speed == 0.0, 12.0)
	await frames(8)
	check(nearest[0] > 0.15 and nearest[0] < 1.2, "she walks around the car, %.2f m from it" % nearest[0])
	check(t < 9.0 and game.hud._prompt.ends_with("la prendre dans vos bras"), "she comes to the player on foot (%.1f s), and the key says what it does" % t)
	await _tap(KEY_F)
	check(r.embrace != null and not game.city_sounds._strokes.is_empty(), "they embrace, and a bell rings")
	await _tap(KEY_F)
	check(r.embrace != null and game.vehicle == null and not game.hud._prompt.contains("monter"), "the key does nothing meanwhile, and no sign says otherwise")
	if r.embrace == null:
		return
	await _watch_embrace(game, r)
	var apart := her.global_position.distance_to(p.global_position)
	check(p.visual.get_parent() == p and her.person.get_parent() == her and apart > 0.6 and apart < 1.3 and game.vehicle == null, "then both stand on their own feet, %.2f m apart" % apart)
	check(game.traffic.target_count == 0 and tod.minutes_per_second == 0.0, "and the city goes on as before")
	var from := p.global_position
	Input.action_press("move_back")
	await frames(40)
	Input.action_release("move_back")
	check(p.global_position.distance_to(from) > 0.5, "the player can walk off")

	# Too late.
	r.finish_now()
	check(r.her == null, "she is gone after a jump")
	game._enter_vehicle(ferrari)
	r._start(ferrari)
	r.gate = r._gates.size()
	r.time = RendezVous.LIMIT + 0.5
	await frames(1)
	check(r.her == null and r.car == null and game.hud.district_label.text.begins_with("Trop tard") and Settings.best_rendezvous == 420, "too late: nobody comes")
	game.queue_free()
	await frames(2)


## The way itself: every gate is on it, no two are far apart, and it follows streets.
func _check_film_route() -> void:
	var line := FilmRoute.points()
	var length := 0.0
	var sharpest := 0.0
	for i in line.size() - 1:
		length += line[i].distance_to(line[i + 1])
		if i > 0:
			sharpest = maxf(sharpest, absf((line[i] - line[i - 1]).angle_to(line[i + 1] - line[i])))
	check(absf(length - 10421.0) < 60.0 and sharpest < 1.2, "the way of the film is %.1f km long, without a kink (%.0f°)" % [length / 1000.0, rad_to_deg(sharpest)])
	var widest := 0.0
	var last: float = FilmRoute.GATES[0][0]      # before the first one there is no other way
	for g: Array in FilmRoute.GATES:
		widest = maxf(widest, float(g[0]) - last)
		last = g[0]
	check(widest < 340.0 and last > length - 200.0, "a gate every %.0f m at most, and one near the end" % widest)
	var off := []
	for i in range(1, 993):      # to Rue Norvins: the hilltop has no lanes
		var at := FilmRoute.place(line, i * 10.0)
		var here := Vector3(at.x, City.ground_height(at.x, at.y), at.y)
		var d: float = City.paris.roads.nearest(here)[2]
		if d > 12.0:
			off.append([i * 10, snappedf(d, 0.1)])
	check(off.size() < 35 and off.all(func(o: Array) -> bool: return o[1] < 30.0), "it follows the lanes, but for the junctions (%d places without one: %s)" % [off.size(), off])


## The roof before the exit to the Porte Dauphine (RingRoof), which isn't in the baked map: it must still fit between the footbridges and the walls.
func _check_ring_roof(game: Node) -> void:
	var space := (game as Node3D).get_world_3d().direct_space_state
	var hit := func(a: Vector3, b: Vector3) -> Dictionary: return space.intersect_ray(PhysicsRayQueryParameters3D.create(a, b, Layers.WORLD))
	var lowest := INF
	var open := []
	var barred := []
	var lanes := {}
	var s: float = RingRoof.SECTIONS[0].x + 2.0
	while s < RingRoof.SECTIONS[-1].x - 1.0:
		var at := RingRoof.section(s)
		for k in 5:
			var o := lerpf(at.y + 0.6, at.z - 4.2, k / 4.0)
			var p := RingRoof.place(s, o, RingRoof.top(s, o) - 3.5)
			var up: Dictionary = hit.call(p, p + Vector3.UP * 3.4)
			var down: Dictionary = hit.call(p, p + Vector3.DOWN * 6.0)
			if up.is_empty() or down.is_empty():
				open.append([roundi(s), k])
				continue
			lowest = minf(lowest, up["position"].y - down["position"].y)
			var lane: Array = City.paris.roads.nearest(down["position"])
			if lane[2] < 1.0:
				lanes[lane[0]] = true
			var ahead: Dictionary = hit.call(down["position"] + Vector3.UP * 1.2, down["position"] + Vector3.UP * 1.2 + RingRoof.AHEAD * 4.0)
			if not ahead.is_empty():
				barred.append([roundi(s), k])
		s += 4.0
	check(open.is_empty() and lowest > 4.3, "the roof over the ring road is closed, with %.1f m of room below (open at %s)" % [lowest, open])
	var wide := []
	for i in 30:
		var along: float = 40.0 + i
		var q := RingRoof.place(along, 11.0, City.ground_height(RingRoof.place(along, 11.0, 0.0).x, RingRoof.place(along, 11.0, 0.0).z) + 0.5)
		var beside: Dictionary = hit.call(q, q + RingRoof.ASIDE * 9.0)
		if beside.is_empty() or beside["position"].distance_to(q) > 3.7:
			wide.append(roundi(along))
	check(wide.is_empty(), "the parapet beside the shoulder has no gap (%s)" % [wide])
	check(barred.is_empty() and lanes.size() >= 4, "all lanes lead through below it (%d, barred at %s)" % [lanes.size(), barred])
	# From the park one gets onto it and doesn't fall through. A footbridge covers each end.
	var gaps := []
	for i in 40:
		var m := RingRoof.section(lerpf(RingRoof.SECTIONS[0].x, RingRoof.SECTIONS[-1].x, i / 39.0))
		var o := (m.y + m.z) * 0.5
		var on: Dictionary = hit.call(RingRoof.place(m.x, o, 26.0), RingRoof.place(m.x, o, 5.0))
		if on.is_empty() or on["position"].y < RingRoof.top(m.x, o) - 0.02 or on["position"].y > RingRoof.top(m.x, o) + 1.2:
			gaps.append([roundi(m.x), snappedf(on["position"].y - RingRoof.top(m.x, o), 0.01) if not on.is_empty() else -99.0])
	check(gaps.is_empty(), "one can stand on it from one footbridge to the other (%s)" % [gaps])


## Nobody is gone, there twice or somewhere else for a single picture, and the hands reach.
func _watch_embrace(game: Node, r: RendezVous) -> void:
	var people: Array[Person] = [game.player.visual, r.her.person]
	var last := [Vector3.INF, Vector3.INF]
	var jump := 0.0
	var close := INF
	var t := 0.0
	while r.embrace != null and t < 12.0:
		await process_frame
		t += 1.0 / 60.0
		var hips := []
		for i in 2:
			var at := _hips_drawn(people[i]) if people[i].is_inside_tree() else Vector3.INF
			jump = maxf(jump, at.distance_to(last[i]) if last[i].is_finite() else 0.0)
			last[i] = at
			hips.append(at)
		close = minf(close, hips[0].distance_to(hips[1]))
	await frames(3)
	for i in 2:
		jump = maxf(jump, _hips_drawn(people[i]).distance_to(last[i]))
	check(t > 6.0 and t < 9.0 and jump < 0.08 and close > 0.25 and close < 0.45, "for %.1f s, without a jump (%.2f m at most between two pictures, hips %.2f m apart)" % [t, jump, close])
