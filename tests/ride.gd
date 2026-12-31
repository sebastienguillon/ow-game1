extends SceneTree
## Rides line 6 from one station to the next as a player would, by the keys: in by the door, all three views, a seat, and out again. Pictures of every step, and what happened in the console.
##   tools\godot\Godot_v4.8-stable_win64_console.exe --path . --audio-driver Dummy --screen 0 --resolution 1600x900 -s res://tests/ride.gd -- --station=Cambronne --out=C:/some/folder --hour=15
## `--direction=1` goes towards Étoile. `--stops=3` rides on for so many stations. `--skip` uses the key for that instead of waiting.
## `--line=2` rides on another line than the 6. `--size=1600x900` draws the game into a picture of its own, so that the window can be tiny. Whoever starts below ground (Edgar Quinet) stands on the platform at once.
## `--watch=eyes:20:90:-5;shoulder:31:0:-10` only looks out at such moments: the view, seconds after the train has left, and where to look (degrees from the way it goes, to the right; up).

var game: Node
var args := {"station": "Cambronne", "out": "user://ride", "hour": "15", "direction": "0", "stops": "1"}
var picture: Viewport
var _n := 0


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	for a in OS.get_cmdline_user_args():
		var kv := a.trim_prefix("--").split("=")
		args[kv[0]] = kv[1] if kv.size() > 1 else "1"
	DirAccess.make_dir_recursive_absolute(args["out"])
	var line := RailLine.named(RailLine.read_all(), args.get("line", "6"))
	var station := line.stations.find(args["station"])
	var direction := int(args["direction"])
	var side := signf(line.track(direction))
	var s := line.station_at[station]
	var stand := line.at(s + 1.0, side * 5.4)
	game = load("res://scenes/main.tscn").instantiate()
	game.args = {"hour": args["hour"], "at": "%f,%f" % [stand.x, stand.z], "cars": "60", "peds": "60", "shots": "x", "shot-times": "9999"}
	picture = root
	if args.has("size"):
		var vp := SubViewport.new()
		vp.size = Vector2i(int(String(args["size"]).get_slice("x", 0)), int(String(args["size"]).get_slice("x", 1)))
		vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		vp.msaa_3d = Viewport.MSAA_2X
		root.set_flag(Window.FLAG_NO_FOCUS, true)
		root.add_child(vp)
		picture = vp
	picture.add_child(game)
	await create_timer(0.5).timeout
	while game.chunks.is_coming_at(stand) or game.ticket.shown:
		await process_frame
	game.hud.toggle_help()
	game.player.teleport(stand + Vector3.UP * (RailStation.LEVEL + 0.02))
	var ride: TrainRide = game.ride
	var trains: Trains = game.trains
	line = RailLine.named(trains.lines, line.name)
	trains.skip(line.stop(direction, station).x - 5.0 - fposmod(trains.clock, 1.0e9))
	_look_at(line.at(s, side * 2.0) - line.at(s, side * 5.4), -0.15)
	await _wait(3.0)
	await _shot("coming")
	await _wait(4.0)
	print("hint: ", ride.hint(), "   platform ", ride.platform)
	# To the nearest door, and in.
	var best := Vector3.INF
	for t in trains.trains:
		if t.piece < 0 or t.distance > 60.0:
			continue
		for c in Trains.CARS:
			for z in TrainRide.DOORS:
				var p := Trains.frame_of(t, c) * Vector3(Trains.door_side(t, c) * 1.9, 0.9, z)
				if p.distance_to(game.player.global_position) < best.distance_to(game.player.global_position):
					best = p
	await _walk_to(best, 6.0)
	await _shot("door")
	var over := line.at(line.where(direction, line.stop(direction, station).x), line.track(direction))
	var inwards := line.at(s, line.track(direction)) - line.at(s, side * 5.4)
	_look_at(inwards, -0.12)
	Input.action_press("move_forward")
	for i in 90:
		await physics_frame
		if ride.aboard() and absf(ride.at.x) < 0.3:
			break
	Input.action_release("move_forward")
	print("aboard: ", ride.aboard(), "  car ", ride.car, "  at ", ride.at, "  middle of the train ", over)
	if not ride.aboard():
		await _shot("not_aboard")
		_end()
		return
	await _wait(1.5)
	await _shot("inside")
	print("hint: ", ride.hint())
	if args.has("watch"):
		await _watch(ride, trains, line.stop(direction, station).y)
		_end()
		return
	var from := trains.clock
	while ride.train.speed < 5.0:
		await physics_frame
	_look_at(ride.frame.basis.x * signf(randf() - 0.5) + ride.frame.basis.z * 0.6, -0.1)
	await _wait(3.0)
	await _shot("shoulder")
	_key("camera_distance")
	await _wait(1.0)
	_look_at(ride.frame.basis.x - ride.frame.basis.z * 0.5, -0.08)
	await _wait(0.3)
	await _shot("eyes")
	_key("camera_distance")
	await _wait(1.0)
	await _shot("outside")
	_key("camera_distance")
	await _wait(0.5)
	# A seat.
	ride.at = Vector3(TrainRide.AISLE, TrainRide.FLOOR, TrainRide.PANES[1] + 0.35)
	await _wait(0.4)
	print("hint: ", ride.hint())
	_key("interact")
	await _wait(1.5)
	_look_at(ride.frame.basis.x * 0.6 - ride.frame.basis.z, -0.25)
	await _wait(1.0)
	await _shot("sits")
	print("sits at ", ride.at, "  head ", ride.at.y + 1.3)
	_key("interact")
	await _wait(0.5)
	var worst := 0.0
	for n in int(args["stops"]):
		if args.has("skip"):
			_key("skip_ahead")
			await _wait(0.5)
			while game.ticket.shown:
				await process_frame
		var next: Dictionary = ride.next_stop()
		var last := ride.frame.origin
		while ride.train.t < line.stop(ride.train.direction, next["station"] if not args.has("skip") else ride.train.line.next_station(ride.train.direction, ride.train.t)).x + 0.2:
			await physics_frame
			worst = maxf(worst, ride.frame.origin.distance_to(last))
			last = ride.frame.origin
		await _wait(2.5)
		print("arrived after %.1f s at " % (trains.clock - from), line.stations[line.next_station(ride.train.direction, ride.train.t)], "  open ", ride.train.open, "  fastest %.2f m in a tick" % worst)
		if n + 1 < int(args["stops"]):
			while ride.train.speed < 3.0:
				await physics_frame
	# Out by the nearest door.
	var out := Trains.door_side(ride.train, ride.car)
	var z := TrainRide._nearest_door(ride.at.z)
	ride.at = Vector3(0.0, TrainRide.FLOOR, z + 0.3)
	_look_at(ride.frame.basis.x * out, -0.12)
	await _wait(0.4)
	await _shot("arrived")
	Input.action_press("move_forward")
	for i in 90:
		await physics_frame
	Input.action_release("move_forward")
	print("out: ", not ride.aboard(), "  grounded ", game.player.grounded, "  at ", game.player.global_position, "  hint ", ride.hint())
	await _wait(1.0)
	await _shot("out")
	await _wait(9.0)
	await _shot("leaves")
	_end()


func _watch(ride: TrainRide, trains: Trains, leaves: float) -> void:
	for one in String(args["watch"]).split(";"):
		var w := one.split(":")
		ride.view = ["shoulder", "eyes", "outside"].find(w[0])
		trains.skip(leaves + float(w[1]) - 0.5 - ride.train.t)
		ride.catch_up()
		await _wait(0.5)
		var ahead := ride.train.line.at(ride.train.s + (1.0 if ride.train.direction == 0 else -1.0), 0.0) - ride.train.line.at(ride.train.s, 0.0)
		_look_at(ahead.rotated(Vector3.UP, -deg_to_rad(float(w[2]))), deg_to_rad(float(w[3])))
		await _wait(0.1)
		await _shot("%s_%s" % [w[0], w[1]])
		print(one, "  s ", ride.train.s, "  dark ", trains.tunnel.dark, "  ", ride.frame.origin)


func _end() -> void:
	game.queue_free()
	await process_frame
	quit()


func _wait(seconds: float) -> void:
	for i in roundi(seconds * 60.0):
		await physics_frame


func _key(action: String) -> void:
	for down: bool in [true, false]:
		var e := InputEventAction.new()
		e.action = action
		e.pressed = down
		Input.parse_input_event(e)
		if picture != root:
			picture.push_input(e)
	Input.flush_buffered_events()


func _look_at(way: Vector3, pitch: float) -> void:
	game.rig.yaw = atan2(-way.x, -way.z)
	game.rig.pitch = pitch


func _walk_to(p: Vector3, seconds: float) -> void:
	for i in roundi(seconds * 60.0):
		var off: Vector3 = p - game.player.global_position
		off.y = 0.0
		if off.length() < 0.12:
			break
		_look_at(off, -0.12)
		Input.action_press("move_forward")
		await physics_frame
	Input.action_release("move_forward")
	await _wait(0.2)


func _shot(title: String) -> void:
	await process_frame
	await process_frame
	if DisplayServer.get_name() == "headless":
		return
	_n += 1
	picture.get_texture().get_image().save_png("%s/%02d_%s.png" % [args["out"], _n, title])
