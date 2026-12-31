extends SceneTree
## Walks from the street down into a station below the ground, by itself, and takes pictures on the way: in the street, on the stairs, before the gates, on the platform. The console says what the game thinks of each place.
##   tools\godot\Godot_v4.8-stable_win64_console.exe --path . --audio-driver Dummy --screen 0 --resolution 160x90 -s res://tests/under.gd -- --station="Edgar Quinet" --out=C:/some/folder --hour=15
## The game draws into a picture of its own (`--size=1600x900`), so that the window can be tiny. `--stairs=1` takes the second stairs in the street, `--line=2` another line, `--side=-1` the other platform.
## Views of one's own: `--own=name:x,y,z>x,y,z;...`, from where and towards what, in the axes of UnderStation.pen (metres from the middle of the station towards its hall, up from the rails, to the left).
## `--train` brings a train to the platform for them, of `--direction=1` and `--before=8` seconds before it arrives. `--film=10` takes so many pictures of the first view, `--every=4` seconds apart. `--every=3` takes a picture each so many seconds of the walk.

var game: Node
var vp: SubViewport
var args := {"station": "Edgar Quinet", "out": "user://under", "hour": "15", "stairs": "0", "side": "1", "every": "4", "size": "1600x900", "peds": "60", "cars": "40"}
var line: RailLine
var _n := 0


func _initialize() -> void:
	create_timer(float(args.get("limit", "170"))).timeout.connect(func() -> void: print("TOO SLOW"); quit())
	_run.call_deferred()


func _run() -> void:
	for a in OS.get_cmdline_user_args():
		var kv := a.trim_prefix("--").split("=", true, 1)
		args[kv[0]] = kv[1] if kv.size() > 1 else "1"
	DirAccess.make_dir_recursive_absolute(args["out"])
	root.set_flag(Window.FLAG_NO_FOCUS, true)
	var lines := RailLine.read_all()
	UnderStation.open_all(lines)
	line = RailLine.named(lines, args.get("line", "6"))
	var station := line.stations.find(args["station"])
	var way := UnderStation.way_up(line, station, float(args["side"]), int(args["stairs"]))
	vp = SubViewport.new()
	vp.size = Vector2i(int(String(args["size"]).get_slice("x", 0)), int(String(args["size"]).get_slice("x", 1)))
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	vp.msaa_3d = Viewport.MSAA_2X
	root.add_child(vp)
	game = load("res://scenes/main.tscn").instantiate()
	var before := way[0] * 2.0 - way[1]
	game.args = {"hour": args["hour"], "at": "%f,%f" % [before.x, before.z], "cars": args["cars"], "peds": args["peds"], "shots": "x", "shot-times": "9999"}
	vp.add_child(game)
	await create_timer(0.5).timeout
	while game.chunks.is_coming_at(before) or game.ticket.shown:
		await process_frame
	game.hud.toggle_help()
	line = RailLine.named(game.trains.lines, line.name)
	var player: Player = game.player
	before.y = City.ground_height(before.x, before.z)
	player.teleport(before)
	_look(way[1] - way[0])
	await create_timer(1.5).timeout
	await _shot("street")
	if args.has("own"):
		await _own(station)
	else:
		await _walk(way, player)
	game.queue_free()
	await process_frame
	quit()


func _walk(way: PackedVector3Array, player: Player) -> void:
	player.guide_speed = player.run_speed if not args.has("walk") else player.walk_speed
	var since := 0.0
	var last := Time.get_ticks_msec()
	for k in way.size():
		var stuck := 0.0
		while Vector2(player.global_position.x - way[k].x, player.global_position.z - way[k].z).length() > 0.3:
			player.guide = way[k]
			_look(way[k] - player.global_position)
			await physics_frame
			var now := Time.get_ticks_msec()
			since += (now - last) * 0.001
			stuck += (now - last) * 0.001
			last = now
			if since > float(args["every"]):
				since = 0.0
				await _shot("walk")
				last = Time.get_ticks_msec()
			if stuck > 30.0:
				print("STUCK before point %d, at %s, wants %s" % [k, player.global_position, way[k]])
				await _shot("stuck")
				return
		if absf(player.global_position.y - way[k].y) > 0.35:
			print("%.2f m off at point %d" % [player.global_position.y - way[k].y, k])
	player.guide = Vector3.INF
	await create_timer(float(args.get("wait", "3"))).timeout
	await _shot("platform")


func _own(station: int) -> void:
	var pen := UnderStation.pen(line, station, Vector3.ZERO)
	game.player.teleport(pen.at(float(args.get("stand", "26")), RailStation.LEVEL, 5.4))
	game.trains.tunnel.inside = true
	game.trains.tunnel.build_now(line, line.station_at[station])
	if args.has("train"):
		var direction := int(args.get("direction", "0"))
		game.trains.skip(line.stop(direction, station).x + direction * (line.ride + line.turn) - float(args.get("before", "1")) - game.trains.clock)
		game.passengers.skipped()
	await create_timer(float(args.get("wait", "3"))).timeout
	for one in String(args["own"]).split(";"):
		var e := one.get_slice(":", 1).get_slice(">", 0).split_floats(",")
		var l := one.get_slice(">", 1).split_floats(",")
		var eye := pen.at(e[0], e[1], e[2])
		var to := (pen.at(l[0], l[1], l[2]) - eye).normalized()
		game.rig.fix("%f,%f,%f,%f,%f,%f" % [eye.x, eye.y, eye.z, rad_to_deg(atan2(-to.x, -to.z)), rad_to_deg(asin(to.y)), 70.0])
		await create_timer(0.5).timeout
		for k in int(args.get("film", "1")):
			await _shot(one.get_slice(":", 0))
			if args.has("film"):
				await create_timer(float(args["every"])).timeout
	game.rig.fix("")


func _look(way: Vector3) -> void:
	game.rig.yaw = lerp_angle(game.rig.yaw, atan2(-way.x, -way.z), 0.1)
	game.rig.pitch = -0.12


func _shot(what: String) -> void:
	await RenderingServer.frame_post_draw
	var file := "%s/%02d_%s.png" % [args["out"], _n, what]
	_n += 1
	vp.get_texture().get_image().save_png(file)
	var player: Player = game.player
	var tunnel: RailTunnel = game.trains.tunnel
	var at := line.beside(player.global_position, line.station_at[line.stations.find(args["station"])])
	print("%s  at %.1f along, %.1f left, %.2f above the rails; inside %s, dark %.2f, grounded %s, people %s, %s" % [file.get_file(), at.x - line.station_at[line.stations.find(args["station"])], at.y,
			player.global_position.y - line.at(at.x, 0.0).y, tunnel.inside, tunnel.dark, player.grounded, game.passengers.count(), game.hud.place])
