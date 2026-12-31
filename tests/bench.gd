extends SceneTree
## Frame-time benchmark. Renders the real game uncapped and reports percentiles.
## Run it alone: anything else using the CPU or GPU skews the numbers. See bench.cmd.
##
## Options (after `--`):
##   --bench=drive   the AI drives the player's car downtown (needs --demo, which bench.cmd adds)
##   --bench=rush    fly along a street at 200 km/h, to stress streaming
##   --bench=crowd   like drive, with many more cars and pedestrians
##   --bench=metro   stand on the platform of Dupleix in the rush hour, while trains come and go (without --demo)
##   --bench=ride    in a full train, from Dupleix to Pasteur (the same)
##   --bench=stairs  stand in the street before the stairs of a station below the ground, which is there meanwhile (the same)
##   --bench=descent run there from 45 m away when the warmup is over, and down to the platform; the station is built on the way (the same)
##                   --station=Raspail   another station for these four, the first letters will do; in one below the ground, metro and ride are below the ground, too
##   --bench=fly     the player's car flies in a wide circle over the centre, --height=150 m up, at --kmh=100 (one of Flight.NOTCHES)
##   --secs=20 --warmup=9 --cars=200 --peds=1000   (a shorter warmup catches the hitches Windows causes
##                   by flashing the taskbar button of a window that opens without focus)
##   --vsync         play as the player sees it, and count dropped frames
##   --still-sun     stop the clock, to see what the moving sun costs
##   --picture=C:/some/folder/name.png   save the last frame, to see whether it measured what one thinks
##   --budget=13.3   frames slower than this many ms are counted as slow
##   --without=sdfgi,ssao,glow,soft,shadow   switch parts of the lighting off, to see what they cost; passengers: nobody in the métro; stations: none is built below the ground

var game: Node
var args := {}
var frame_ms := PackedFloat32Array()
var startup_ms := PackedFloat32Array()
var gpu_ms := PackedFloat32Array()
var render_cpu_ms := PackedFloat32Array()
var tick_ms := PackedFloat32Array()     ## One whole physics tick (scripts + engine).
var script_ms := PackedFloat32Array()   ## The script part of a tick.
var scene_ms := PackedFloat32Array()    ## _process callbacks of a frame.
var tick_start := 0
var frame_start := 0
var frame_ticks := 0
var frame_tick_ms := 0.0
var elapsed := 0.0
var last_us := 0
var rush_car: Node3D
var rush_way := Vector3.RIGHT
var descent := PackedVector3Array()    ## What is left of the way down,
var stuck := 0                         ## and for how many ticks they have been on this piece of it.
var arrived := ""                      ## Said at the end: writing it down at that moment can stop the game, if the disk is busy.
var measuring := false
var slow_log: Array = []               ## [ms, where the time went]; the worst are printed.
var pipelines := 0                     ## Pipelines (shader variants) the driver has built so far.
var slow_at := PackedStringArray()     ## When slow frames came: an even rhythm points outside the game.


## Runs after every other node, to time the script part of ticks and frames.
class EndMarker extends Node:
	var bench: Object

	func _ready() -> void:
		process_priority = 1 << 20
		process_physics_priority = 1 << 20

	func _physics_process(_delta: float) -> void:
		bench.scripts_done()

	func _process(_delta: float) -> void:
		bench.scene_done()


func scripts_done() -> void:
	if measuring:
		script_ms.append((Time.get_ticks_usec() - tick_start) * 0.001)


func scene_done() -> void:
	if measuring:
		scene_ms.append((Time.get_ticks_usec() - frame_start) * 0.001)


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		var kv := a.trim_prefix("--").split("=", true, 1)
		args[kv[0]] = kv[1] if kv.size() > 1 else "true"
	_start.call_deferred()


func _without(parts: PackedStringArray) -> void:
	for p in parts:
		match p:
			"soft":
				game.tod.sun.light_angular_distance = 0.0
			"shadow":
				game.tod.sun.shadow_enabled = false
			"passengers":
				game.passengers.player = null
			"stations":
				game.trains.tunnel._pieces.clear()
			_:
				game.tod.env.set(p + "_enabled", false)


func _start() -> void:
	if root.get_node_or_null("Controls") == null:
		var c: Node = load("res://scripts/autoload/controls.gd").new()
		c.name = "Controls"
		root.add_child(c)
	if not args.has("vsync"):
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(), true)
	AudioServer.set_bus_mute.call_deferred(0, true)      # the sounds are mixed, but nobody has to listen
	_without.call_deferred(String(args.get("without", "")).replace("stations", "").split(",", false))
	seed(1)
	var t0 := Time.get_ticks_usec()
	game = load("res://scenes/main.tscn").instantiate()
	game.args = {"car": "fiesta", "hour": "14.9"}      # always the same, or two runs can't be compared; --car and --hour still count
	var mode: String = args.get("bench", "drive")
	if mode in ["metro", "ride", "stairs", "descent"]:
		game.args["hour"] = "8.2"
		game.args["at"] = "-3857,413"
		if args.has("station") or mode in ["stairs", "descent"]:
			var line: RailLine = RailLine.read_all()[0]
			var there := line.at(line.station_at[_find_station(line, "Raspail")], 0.0)
			game.args["at"] = "%f,%f" % [there.x, there.z]
	root.add_child(game)
	print("load: %.0f ms" % ((Time.get_ticks_usec() - t0) * 0.001))
	if "stations" in String(args.get("without", "")):
		_without(["stations"])      # before anybody stands at the stairs
	if args.has("still-sun"):
		game.tod.minutes_per_second = 0.0
	if mode == "crowd":
		game.traffic.target_count = int(args.get("cars", "200"))
		game.peds.target_count = int(args.get("peds", "1000"))
	elif mode == "rush":
		var car: RigidBody3D = game.last_vehicle
		game._enter_vehicle(car)
		car.freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC
		car.freeze = true
		car.collision_layer = 0
		car.collision_mask = 0
		car.global_transform = Transform3D(Basis.looking_at(Vector3.RIGHT, Vector3.UP), Vector3(-1500.0, 0.6, -498.0))
		if args.get("city", "paris") == "paris":
			# Over the roofs, from corner to corner.
			rush_way = Vector3(1.0, 0.0, 0.85).normalized()
			car.global_transform = Transform3D(Basis.looking_at(rush_way, Vector3.UP), Vector3(-1350.0, 34.0, -1100.0))
		car.reset_physics_interpolation()
		game._set_focus(car.global_position)
		game.chunks.load_now()
		game.rig.snap()
		rush_car = car
	elif mode == "fly":
		var car: Vehicle = game.last_vehicle
		game._enter_vehicle(car)
		car.fly(true)
		car.flight.lever = Flight.NOTCHES.find(float(args.get("kmh", "100")))
		car.place(Vector3(0.0, float(args.get("height", "150")), 400.0), Vector3.LEFT)
		game._set_focus(car.global_position)
		game.chunks.load_now()
		game.rig.snap()
		Input.action_press("steer_right", 0.3)      # beyond the dead zone of a stick
	elif mode in ["metro", "ride"]:
		var trains: Trains = game.trains
		var line: RailLine = trains.lines[0]
		var station := _find_station(line, "Dupleix")
		var way := line.at(line.station_at[station] + 1.0, 0.0) - line.at(line.station_at[station], 0.0)
		game.player.teleport(line.at(line.station_at[station] - 15.0, signf(line.track(0)) * 5.0) + Vector3.UP * (RailStation.LEVEL + 0.02))
		if line.station_open[station] == 2:
			trains.tunnel.inside = true
			trains.tunnel._on_line = true
			trains.tunnel.build_now(line, line.station_at[station] - 15.0)
		game.rig.yaw = atan2(-way.x, -way.z)
		game.rig.pitch = -0.1
		trains.skip(line.stop(0, station).x + (3.0 if mode == "ride" else -12.0) - fposmod(trains.clock, 1.0e9))
		game.passengers.skipped()
		if mode == "ride":
			game.ride._board(trains.trains[0], 2, Trains.frame_of(trains.trains[0], 2), Vector3(0.0, TrainRide.FLOOR, 1.4))
	elif mode in ["stairs", "descent"]:
		var line: RailLine = game.trains.lines[0]
		var station := _find_station(line, "Raspail")
		descent = UnderStation.way_up(line, station, 1.0)
		if mode == "descent":
			var there := _footpath(descent[0])
			there.append_array(UnderStation.street(line, station))
			there.append_array(descent)
			descent = there
			var long := 0.0
			for k in descent.size() - 1:
				long += Vector2(descent[k + 1].x - descent[k].x, descent[k + 1].z - descent[k].z).length()
			print("the way is %.0f m long, %.0f s at a run" % [long, long / game.player.run_speed])
		var before := descent[0]
		before.y = City.ground_height(before.x, before.z)
		game.player.teleport(before)
		game.rig.yaw = atan2(descent[0].x - descent[1].x, descent[0].z - descent[1].z)
		game.rig.pitch = -0.12
		game.trains.skip(line.stop(0, station).x - 12.0 - game.trains.clock)
		game.passengers.skipped()
		game.player.guide_speed = game.player.run_speed
	var marker := EndMarker.new()
	marker.bench = self
	root.add_child(marker)
	last_us = Time.get_ticks_usec()
	physics_frame.connect(_on_physics)
	process_frame.connect(_on_frame)


## The station that --station= names, by its first letters.
func _find_station(line: RailLine, usual: String) -> int:
	for i in line.stations.size():
		if line.stations[i].begins_with(args.get("station", usual)):
			return i
	printerr("There is no station ", args["station"])
	quit(1)
	return 0


## The way along the footpaths to the stairs of a station, from where nothing of it is there yet.
func _footpath(stairs: Vector3) -> PackedVector3Array:
	var roads := City.paris.roads
	var ends: Array[int] = [roads.walk_node(stairs, UnderStation.FOOTPATH)]
	var came := {ends[0]: -1}
	var out := PackedVector3Array()
	while not ends.is_empty():
		var at: int = ends.pop_front()
		if roads.walk[at].distance_to(Vector2(stairs.x, stairs.z)) > 45.0:
			while at >= 0:
				out.append(Vector3(roads.walk[at].x, 0.0, roads.walk[at].y))
				at = came[at]
			return out
		for k in range(roads.ways_at[at], roads.ways_at[at + 1]):
			if roads.ways_arm[k] < 0 and not came.has(roads.ways_to[k]):      # across no street
				came[roads.ways_to[k]] = at
				ends.append(roads.ways_to[k])
	printerr("No footpath leads to these stairs.")
	return out


func _run_down() -> void:
	if not measuring or descent.is_empty():
		return
	var player: Player = game.player
	while not descent.is_empty() and Vector2(player.global_position.x - descent[0].x, player.global_position.z - descent[0].z).length() < 0.3:
		descent.remove_at(0)
		stuck = 0
	if descent.is_empty():
		player.guide = Vector3.INF
		arrived = "on the platform at %.1f s, inside: %s" % [elapsed, game.trains.tunnel.inside]
		return
	stuck += 1
	if stuck == 1200:
		printerr("Stuck on the way down, at %s, wants %s." % [player.global_position, descent[0]])
	player.guide = descent[0]
	var way := descent[0] - player.global_position
	game.rig.yaw = lerp_angle(game.rig.yaw, atan2(-way.x, -way.z), 0.1)


func _tick_ended() -> void:
	if tick_start > 0 and measuring:
		tick_ms.append((Time.get_ticks_usec() - tick_start) * 0.001)
		frame_ticks += 1
		frame_tick_ms += tick_ms[tick_ms.size() - 1]
	tick_start = 0


func _count_pipelines() -> int:
	var n := 0
	for what: Performance.Monitor in [Performance.PIPELINE_COMPILATIONS_CANVAS, Performance.PIPELINE_COMPILATIONS_MESH,
			Performance.PIPELINE_COMPILATIONS_SURFACE, Performance.PIPELINE_COMPILATIONS_DRAW]:
		n += int(Performance.get_monitor(what))
	return n


func _on_physics() -> void:
	_tick_ended()
	tick_start = Time.get_ticks_usec()
	if args.get("bench", "") == "descent":
		_run_down()
	if rush_car != null:
		rush_car.global_position += rush_way * 56.0 / 60.0


func _on_frame() -> void:
	_tick_ended()
	var now := Time.get_ticks_usec()
	frame_start = now
	var ms := (now - last_us) * 0.001
	last_us = now
	elapsed += ms * 0.001
	var built := _count_pipelines() - pipelines
	pipelines += built
	var warmup := float(args.get("warmup", "9"))
	if elapsed < warmup:
		startup_ms.append(ms)
		return
	measuring = true
	frame_ms.append(ms)
	var rid := root.get_viewport_rid()
	gpu_ms.append(RenderingServer.viewport_get_measured_render_time_gpu(rid))
	render_cpu_ms.append(RenderingServer.viewport_get_measured_render_time_cpu(rid) + RenderingServer.get_frame_setup_time_cpu())
	var is_slow := ms > float(args.get("budget", "13.3"))
	if is_slow and slow_at.size() < 80:
		slow_at.append("%.2f" % elapsed)
	if is_slow:
		# Where the frame went: ticks and _process callbacks are scripts; the rest is the engine and the driver.
		slow_log.append([ms, "  slow: t=%.2fs %.1f ms | %d ticks %.1f | scene %.1f | render cpu %.1f | gpu %.1f | chunks %.1f (%d queued) | cars %.1f | peds %.1f | %d pipelines built" % [
			elapsed, ms, frame_ticks, frame_tick_ms, scene_ms[scene_ms.size() - 1] if not scene_ms.is_empty() else 0.0,
			render_cpu_ms[render_cpu_ms.size() - 1], gpu_ms[gpu_ms.size() - 1], game.chunks.last_ms, game.chunks.pending(),
			game.traffic.last_ms, game.peds.last_ms, built]])
	frame_ticks = 0
	frame_tick_ms = 0.0
	if elapsed >= warmup + float(args.get("secs", "20")):
		_report()
		if args.has("picture"):
			root.get_texture().get_image().save_png(args["picture"])
		quit()


func _stats(label: String, data: PackedFloat32Array) -> String:
	var s := data.duplicate()
	s.sort()
	var sum := 0.0
	for v in s:
		sum += v
	var n := s.size()
	return "%-12s avg %6.2f  p50 %6.2f  p95 %6.2f  p99 %6.2f  max %6.2f" % [
		label, sum / n, s[n / 2], s[int(n * 0.95)], s[int(n * 0.99)], s[n - 1]]


func _report() -> void:
	var budget := float(args.get("budget", "13.3"))
	var slow := 0
	var total := 0.0
	for v in frame_ms:
		total += v
		if v > budget:
			slow += 1
	var slow_start := 0
	var worst_start := 0.0
	for i in range(5, startup_ms.size()):
		worst_start = maxf(worst_start, startup_ms[i])
		if startup_ms[i] > budget:
			slow_start += 1
	print("=== %s @ %s, %d frames, %.0f fps ===" % [args.get("bench", "drive"), root.size, frame_ms.size(), frame_ms.size() / (total * 0.001)])
	if not arrived.is_empty():
		print(arrived)
	if args.has("vsync"):
		var period := 1000.0 / DisplayServer.screen_get_refresh_rate()
		var dropped := 0
		for v in frame_ms:
			dropped += maxi(roundi(v / period) - 1, 0)
		print("vsync at %.0f Hz: %d of %d frames dropped" % [1000.0 / period, dropped, frame_ms.size() + dropped])
	print(_stats("frame ms", frame_ms))
	print(_stats("gpu ms", gpu_ms))
	print(_stats("render cpu", render_cpu_ms))
	print(_stats("tick", tick_ms))
	print(_stats("tick scripts", script_ms))
	print(_stats("scene", scene_ms))
	print("over %.1f ms: %d frames (startup: %d, worst %.0f ms)" % [budget, slow, slow_start, worst_start])
	print("cars %d (%d physics)  peds %d  chunks %d  nodes %d  draw calls %d  primitives %d" % [
		game.traffic.drivers.size() if "drivers" in game.traffic else game.traffic.cars.size(), game.traffic.cars.size(),
		game.peds.alive if "alive" in game.peds else game.peds.peds.size(), game.chunks.chunks.size(),
		Performance.get_monitor(Performance.OBJECT_NODE_COUNT),
		Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
		Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)])
	print("memory: static %.0f MB, video %.0f MB" % [
		Performance.get_monitor(Performance.MEMORY_STATIC) / 1048576.0,
		Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0])
	slow_log.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])
	for s: Array in slow_log.slice(0, 12):
		print(s[1])
	if not slow_at.is_empty():
		print("slow at (s): ", " ".join(slow_at))
