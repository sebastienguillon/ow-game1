extends SceneTree
## The player's car on the tracks of the métro: into a tunnel, through it and out again, before a train, and left down there. test_all.gd calls `run` (group metro_drive). On its own it drives along a line and takes pictures:
##   godot --path . -s tests/metro_drive.gd -- --line=6 --from=2310 --to=2000 --pace=14 --pictures=/some/folder --every=2 [--car=renault20] [--off=0] [--hour=14]

const LOOKS_AHEAD := 9.0


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var c: Node = load("res://scripts/autoload/controls.gd").new()
	c.name = "Controls"
	if root.get_node_or_null("Controls") == null:
		root.add_child(c)
	Settings.path = "user://metro_drive_%d.cfg" % OS.get_process_id()
	var opt := {"line": "6", "from": "2310", "to": "2000", "pace": "14", "car": "renault20", "every": "2", "hour": "14", "off": ""}
	for a in OS.get_cmdline_user_args():
		var kv := a.trim_prefix("--").split("=")
		if kv.size() == 2:
			opt[kv[0]] = kv[1]
	var game: Node = load("res://scenes/main.tscn").instantiate()
	game.args = {"car": opt["car"], "hour": opt["hour"], "cars": "20", "peds": "20"}
	root.add_child(game)
	game.at_once = true
	for i in 30:
		await physics_frame
	var line := RailLine.named(game.trains.lines, opt["line"])
	var v := await board(self, game, opt["car"])
	var from := float(opt["from"])
	var to := float(opt["to"])
	var off: float = line.track(0 if to > from else 1) if (opt["off"] as String).is_empty() else float(opt["off"])
	await bring(self, game, line, from, off, signf(to - from))
	var out := await drive(self, game, line, to, off, float(opt["pace"]), false, opt.get("pictures", ""), float(opt["every"]))
	print("from %.0f to %.1f: %s" % [from, line.beside(v.global_position, to).x, out])
	DirAccess.remove_absolute(Settings.path)
	quit()


## A car with the player in it.
static func board(t: SceneTree, game: Node, kind: String) -> Vehicle:
	if game.vehicle == null:
		var v: Vehicle = game.spawn_vehicle(kind)
		await t.physics_frame
		game._enter_vehicle(v)
	return game.vehicle


## It stands on the tracks at a place along a line, with the city around it.
static func bring(t: SceneTree, game: Node, line: RailLine, s: float, off: float, way: float) -> void:
	var v: Vehicle = game.vehicle
	var at := line.at(s, off)
	var tunnel: RailTunnel = game.trains.tunnel
	if tunnel.inside and tunnel.line == line and line.open_at(s) < 0:      # from one place in a tunnel to another
		tunnel.s = s
		tunnel._be_there()
	elif v.global_position.distance_to(at) > 120.0:
		await game.teleport(Vector2(at.x, at.z))
		v = game.vehicle
	v.place(at + Vector3.UP * (v.ride_height + 0.1), line.at(s + way, off) - line.at(s - way, off))
	v.linear_velocity = Vector3.ZERO
	v.angular_velocity = Vector3.ZERO
	for i in 20:
		await t.physics_frame


## Drives along the line to `to` as the player does, with the keys, `alone` if no train may come. Gives what happened on the way.
static func drive(t: SceneTree, game: Node, line: RailLine, to: float, off: float, pace: float, alone := false, shots := "", every := 2.0) -> Dictionary:
	var v: Vehicle = game.vehicle
	var at := line.beside(v.global_position, line.beside(v.global_position, to).x)
	# From afar `beside` doesn't find the place at once.
	for i in 12:
		at = line.beside(v.global_position, at.x)
	var way := signf(to - at.x)
	var out := {"came": false, "aside": 0.0, "low": INF, "high": -INF, "hit": 0.0, "stood": 0.0, "dark": 0.0, "people": 0, "street": 0}
	var limit := int((absf(to - at.x) / pace * 1.6 + 15.0) * 60.0)
	var still := 0
	var next := 0.0
	var speed := v.linear_velocity.length()
	for i in limit:
		at = line.beside(v.global_position, at.x)
		if (to - at.x) * way < 0.0:
			out["came"] = true
			break
		var target := line.at(at.x + way * LOOKS_AHEAD, off)
		var local := v.global_transform.affine_inverse() * target
		var steer := clampf(atan2(local.x, -local.z) * 2.2, -1.0, 1.0)
		_press("steer_left", -steer)
		_press("steer_right", steer)
		_press("accelerate", clampf((pace - v.forward_speed) * 0.5, 0.0, 1.0))
		_press("brake", clampf((v.forward_speed - pace - 1.5) * 0.5, 0.0, 1.0))
		await t.physics_frame
		if alone:
			_quiet(game.trains)
		var y := v.global_position.y - v.ride_height - line.at(at.x, 0.0).y
		out["aside"] = maxf(out["aside"], absf(at.y - off))
		out["low"] = minf(out["low"], y)
		out["high"] = maxf(out["high"], y)
		var now := v.linear_velocity.length()
		if speed - now > maxf(1.5, out["hit"]):
			out["hit"] = speed - now
			out["hit at"] = at.snappedf(0.1)
		speed = now
		still = still + 1 if now < 0.3 else 0
		out["stood"] = maxf(out["stood"], still / 60.0)
		out["dark"] = maxf(out["dark"], game.trains.tunnel.dark)
		out["people"] = maxi(out["people"], game.passengers.count().x + game.passengers.count().y)
		if absf(y) > 6.0:
			out["street"] += 1
		if still > 300:
			break
		if not shots.is_empty() and i / 60.0 >= next:
			next += every
			await t.process_frame
			await t.process_frame
			t.root.get_texture().get_image().save_png("%s/drive_%s_%06.0f.png" % [shots, line.name, at.x])
	for action: String in ["steer_left", "steer_right", "accelerate", "brake"]:
		Input.action_release(action)
	return out


static func _press(action: String, much: float) -> void:
	if much > 0.01:
		Input.action_press(action, much)
	else:
		Input.action_release(action)


static func run(t: SceneTree) -> void:
	var game: Node = load("res://scenes/main.tscn").instantiate()
	game.args = {"car": "fiesta", "hour": "14", "cars": "0", "peds": "0"}
	t.root.add_child(game)
	game.at_once = true
	await t.frames(30)
	var trains: Trains = game.trains
	var tunnel := trains.tunnel
	trains.clock = 0.0
	var v := await board(t, game, "renault20")
	t.check(v != null and v.collision_mask & Layers.TRAINS != 0, "somebody sits in a car")
	var six := RailLine.named(trains.lines, "6")
	_quiet(trains)
	# Where the owner asked why one can't drive through (2027-01-01): Passy.
	var off := six.track(1)
	await bring(t, game, six, 2312.0, off, -1.0)
	t.check(tunnel.line == six and not tunnel.inside and tunnel.below.x < 2312.0 - 60.0 and _open(tunnel, six, 2272.0), "before the mouth at Passy the tunnel is built, and it opens (%s)" % tunnel.below)
	var got := await drive(t, game, six, 1750.0, off, 15.0, true)
	t.check(got["came"] and got["low"] > -0.35 and got["high"] < 0.5 and got["hit"] < 2.0 and got["aside"] < 0.8, "one drives into it there, and on through the station below the Trocadéro (%s)" % got)
	t.check(tunnel.inside and v.below and v.lamps_lit() and v.global_position.distance_to(six.at(1750.0, off)) < 3.0 and AudioServer.get_bus_index(Sound.TRAINS) >= 0 and game.sounds._horn.bus == Sound.TRAINS,
		"down there its lamps are on, and one hears it")
	t.check(got["people"] > 3, "on the platforms there are people (%d)" % got["people"])
	await _leave(t, game, six)
	await _before_a_train(t, game, six)
	# Right through between two mouths, in one go. Not faster: the bend at the Place d'Italie has a radius of some 80 m, and at 86 km/h the car slid out of it against the platform.
	var best := [INF, null, 0]
	for line in trains.lines:
		for k in line.open_air.size() - 1:
			var far: float = line.open_air[k + 1].x - line.open_air[k].y
			if far > 300.0 and far < best[0]:
				best = [far, line, k]
	var line: RailLine = best[1]
	var from := line.open_air[int(best[2])].y
	var to := line.open_air[int(best[2]) + 1].x
	off = line.track(0)
	_quiet(trains)
	await bring(t, game, line, from - 45.0, off, 1.0)
	got = await drive(t, game, line, to + 45.0, off, 16.5, true)
	t.check(got["came"] and got["dark"] == 1.0 and got["low"] > -0.45 and got["high"] < 0.9 and got["hit"] < 2.0 and got["aside"] < 1.0, "one drives right through a tunnel of line %s at 60 km/h, %.0f m from mouth to mouth (%s)" % [line.name, best[0], got])
	t.check(not tunnel.inside and not v.below and game.sounds._horn.bus == Sound.WORLD, "and comes out of it into the daylight")
	t.check(game.passengers.sides.is_empty() and game.passengers.count().x == 0, "where nobody of those down there is left")
	await _out(t, game)
	game.queue_free()
	await t.frames(3)


## No train is there. Others come in the next ticks.
static func _quiet(trains: Trains) -> void:
	for train in trains.trains:
		train.in_service = false


static func _open(tunnel: RailTunnel, line: RailLine, at: float) -> bool:
	for i in tunnel._cap_at.size():
		if tunnel.trains.lines[int(tunnel._cap_at[i].x)] == line and absf(tunnel._cap_at[i].y - at) < 1.0:
			return not tunnel._caps[i].visible and tunnel._gates[i].collision_layer == 0
	return false


## The player gets out in the tunnel, goes up to the street and comes back: the car stands where it was. Then they drive on.
static func _leave(t: SceneTree, game: Node, line: RailLine) -> void:
	var tunnel: RailTunnel = game.trains.tunnel
	var v: Vehicle = game.vehicle
	for i in 600:
		_press("handbrake", 1.0)
		_press("brake", 1.0 if v.forward_speed > 2.0 else 0.0)
		await t.physics_frame
		if v.linear_velocity.length() < 0.05:
			break
	_press("handbrake", 0.0)
	var place := v.global_position
	var s := line.beside(place, 1750.0).x
	game._exit_vehicle()
	await t.frames(30)
	var p: Player = game.player
	t.check(p.grounded and tunnel.inside and absf(p.global_position.y - line.at(s, 0.0).y) < 0.5, "who gets out in the tunnel stands beside the car (%s)" % (p.global_position - place))
	# Up to the stairs of another station, and back down here.
	var away: UnderStation.Layout = null
	for layout: UnderStation.Layout in UnderStation.all(line):
		if absf(line.station_at[layout.station] - s) > 900.0:
			away = layout
			break
	var top := away.doors[0].top - away.doors[0].down * 3.0
	p.teleport(Vector3(top.x, City.ground_height(top.x, top.z), top.z))
	await t.frames(40)
	t.check(v.stored and not v.visible and v.process_mode == Node.PROCESS_MODE_DISABLED and v.global_position.distance_to(place) < 0.3, "with nobody down there it is put away with the tunnel")
	await t.frames(60)
	# Into the nearest station, and along the tracks.
	var near := tunnel._nearest(line, s)
	p.teleport(line.at(line.station_at[near.station], 0.0) + Vector3.UP * 0.1)
	for i in 1200:                          # the workers build the tunnel again
		await t.physics_frame
		if i > 60 and not v.stored:
			break
	await t.frames(60)
	t.check(tunnel.inside and not v.stored and v.visible and v.global_position.distance_to(place) < 0.3, "and it stands there again once they are back (%.2f m away)" % v.global_position.distance_to(place))
	p.teleport(v.global_transform * Vector3(-v.half_extents.x - 0.7, -v.ride_height + 0.05, 0.0))
	await t.frames(20)
	t.check(game.nearest_vehicle(3.0) == v, "where they can get in")
	game._enter_vehicle(v)
	await t.frames(5)


## A train runs into the car from behind, and into one that stands in its way. It goes on, and the car stays in the tunnel, in one piece.
static func _before_a_train(t: SceneTree, game: Node, line: RailLine) -> void:
	var trains: Trains = game.trains
	var tunnel := trains.tunnel
	var v: Vehicle = game.vehicle
	for stands: bool in [false, true]:
		var off := line.track(1)
		await bring(t, game, line, 1900.0, off, -1.0 if not stands else 1.0)
		v.handbrake = false
		# The one that will be here in a few seconds.
		var ride := 1
		var time := 0.0
		while line.where(ride, time) > 1900.0 + 90.0:
			time += 0.1
		var train := trains.bring(line, ride, time)
		train.in_service = true
		await t.frames(3)
		var was := v.global_position
		var fastest := 0.0
		var wild := 0.0
		var deep := 0
		var passed := false
		var blind := 0
		for i in 1500:
			await t.physics_frame
			blind += int(_looks_out_of(game, train))
			fastest = maxf(fastest, v.linear_velocity.length())
			wild = maxf(wild, absf(v.linear_velocity.y))
			var at := line.beside(v.global_position, line.beside(v.global_position, 1900.0).x)
			if absf(at.y) > RailTunnel.FAR or absf(v.global_position.y - line.at(at.x, 0.0).y) > 5.0:
				deep += 1
			if train.s < at.x - 0.5 * line.train_long - 5.0:
				passed = true
				break
			if i > 600 and v.linear_velocity.length() > 2.0 and v.global_position.distance_to(was) > 250.0:
				break
		var gone := v.global_position.distance_to(was)
		t.check(gone > 1.0 and deep == 0 and tunnel.inside, "a train pushes a car that %s out of its way or along (%.0f m, up to %.0f m/s, %.1f m/s up or down, passed: %s, ticks outside: %d)" % ["stands across from it" if stands else "it catches up with", gone, fastest, wild, passed, deep])
		t.check(blind < 10, "and the camera stays outside of it (%d ticks in it)" % blind)
		_quiet(trains)
		await t.frames(30)
		t.check((game.get_node("TrainBodies") as TrainBodies)._bodies.all(func(b: TrainBodies.Body) -> bool: return b.train == null and b.node.collision_layer == 0), "and nothing of it is left behind")


## Whether the camera is in a train that is an obstacle. While a train runs through a car that it has caught, the point the camera turns around is in it, too: nothing helps then.
static func _looks_out_of(game: Node, train: Trains.Train) -> bool:
	for b: TrainBodies.Body in (game.get_node("TrainBodies") as TrainBodies)._bodies:
		if b.train == train and b.node.collision_layer != 0:
			var box := train.line.kind.box(train.line.models[b.car])
			var back := Trains.frame_of(train, b.car).affine_inverse()
			if box.grow(-0.25).has_point(back * game.rig.camera.global_position) and not box.grow(0.1).has_point(back * game.rig.global_position):
				return true
	return false


## On foot, one can walk in from outside, too. And a flying car is no business of the tunnels.
static func _out(t: SceneTree, game: Node) -> void:
	var trains: Trains = game.trains
	var line := RailLine.named(trains.lines, "6")
	var v: Vehicle = game.vehicle
	await bring(t, game, line, 2305.0, 0.0, -1.0)
	game._exit_vehicle()
	await t.frames(10)
	var p: Player = game.player
	var ahead := line.at(2285.0, 0.0) - line.at(2290.0, 0.0)
	p.teleport(line.at(2290.0, 0.0) + Vector3.UP * 0.1)
	game.rig.yaw = atan2(-ahead.x, -ahead.z)
	Input.action_press("move_forward")
	Input.action_press("sprint")
	await t.frames(420)
	Input.action_release("move_forward")
	Input.action_release("sprint")
	var at := line.beside(p.global_position, 2270.0)
	t.check(at.x < 2268.0 and trains.tunnel.inside and p.grounded and absf(p.global_position.y - line.at(at.x, 0.0).y) < 0.4, "on foot, too, one gets into the tunnel from outside (%.0f m behind its mouth)" % (2294.0 - at.x))
