extends RefCounted
## The checks of riding a train, for the groups "stations" and "riding" of test_all.gd (`t`): the way up to the platforms and down again, getting in and out, and that nobody ends up in a wall, below a train or
## locked in, whatever they do.

const DT := 1.0 / 60.0


## What TrainRide asks of the game.
class Stub extends Node:
	class Told:
		var said := PackedStringArray()
		func tell(what: String) -> void:
			said.append(what)
	class Hours:
		var night := 0.0
	var hud := Told.new()
	var tod := Hours.new()
	var asked := 0
	func skip_ahead() -> void:
		asked += 1


## Somebody on their way from point to point.
class Walker:
	var player: Player
	var title := ""
	var points: Array[Vector3] = []
	var next := 0
	var since := 0.0
	var given_up := false


## The stations themselves, or the trains there.
static func run(t: SceneTree, stations: bool) -> void:
	var map := ParisMap.open()
	City.paris = map
	for line in map.rails:
		var body := await _build(t, line)
		if stations:
			await _stairs(t, line, body.get_meta("things"))
			await _climb(t, line)
		else:
			await _ride(t, line)
		body.queue_free()
		await t.frames(2)
	map.close()
	City.paris = null


## All that is solid around the stations.
static func _build(t: SceneTree, line: RailLine) -> StaticBody3D:
	var keys := {}
	for i in line.stations.size():
		for x in range(-90, 91, 10):
			var s := line.station_at[i] + x
			# Beside a station below ground, too, if the tracks come out into the open there (Saint-Marcel).
			if line.station_open[i] == 1 or line.open_at(s) >= 0:
				for off: float in [-14.0, 14.0]:
					keys[City.chunk_of(line.at(s, off))] = true
	var body := StaticBody3D.new()
	body.collision_layer = Layers.WORLD
	var things := PackedVector3Array()     # trees, lamps, benches: where they are, and how far one keeps off them
	for key: Vector2i in keys:
		var d := ParisMap.read_chunk(key)
		if d.is_empty():
			continue
		RingRoof.stand_in(key, d)
		RailBed.stand_in(key, d)
		var v: PackedVector3Array = d["v"]
		var index: PackedInt32Array = d["i"]
		var faces := PackedVector3Array()
		for i in int(d["ground"]) * 3:
			faces.append(v[index[i]])
		faces.append_array(d["hit"])
		var corner := Vector2(key) * City.CHUNK
		var rows: PackedFloat32Array = d["trees"]
		for i in range(0, rows.size(), ParisChunks.TREE):
			things.append(Vector3(corner.x + rows[i], corner.y + rows[i + 2], 0.7))
		rows = d["things"]
		for i in range(0, rows.size(), ParisDetail.THING):
			things.append(Vector3(corner.x + rows[i + 1], corner.y + rows[i + 3], 0.95 if ParisDetail.KINDS[int(rows[i])] in ["morris", "wallace", "kiosk"] else 0.7))
		var shape := ConcavePolygonShape3D.new()
		shape.set_faces(faces)
		var cs := CollisionShape3D.new()
		cs.shape = shape
		cs.position = Vector3(key.x, 0.0, key.y) * City.CHUNK
		body.add_child(cs)
	t.world.add_child(body)
	body.set_meta("things", things)
	await t.frames(2)
	return body


## The way from the street to the middle of a platform (`side` 1: the one on the left of the line).
static func way_up(line: RailLine, station: int, side: float) -> Array[Vector3]:
	var out: Array[Vector3] = []
	out.assign(Array(RailStation.way_up(line, station, side)))
	out.append(line.at(line.station_at[station], side * 5.2) + Vector3.UP * RailStation.LEVEL)
	return out


static func _somebody(t: SceneTree, at: Vector3) -> Player:
	var player := Player.new()
	t.world.add_child(player)
	player.collision_layer = 0             # they walk through each other
	player.teleport(at)
	return player


## Somebody runs up to every platform, and somebody else down from it.
static func _stairs(t: SceneTree, line: RailLine, things: PackedVector3Array) -> void:
	var space: PhysicsDirectSpaceState3D = t.world.get_world_3d().direct_space_state
	var all: Array[Walker] = []
	var close := []
	for i in line.stations.size():
		if line.station_open[i] != 1:
			continue                       # those below ground: tests/under_check.gd
		for side: float in [-1.0, 1.0]:
			var up := way_up(line, i, side)
			# The street is where it is, and so is the way that people take there from the stairs.
			var ahead := RailStation.street(line, i, side)
			for k in range(ahead.size() - 1, -1, -1):
				up.push_front(ahead[k])
				for one in things:
					var p := Vector2(one.x, one.y)
					var off := Geometry2D.get_closest_point_to_segment(p, Vector2(up[0].x, up[0].z), Vector2(up[1].x, up[1].z)).distance_to(p)
					if off < one.z:
						close.append("%s %d: %.1f m from point %d" % [line.stations[i], side, off, k])
			for k in range(ahead.size(), -1, -1):
				if k < ahead.size():
					up[k].y = up[k + 1].y
				var ray := PhysicsRayQueryParameters3D.create(up[k] + Vector3.UP * 1.2, up[k] + Vector3.DOWN * 4.0, Layers.WORLD)
				var hit := space.intersect_ray(ray)
				if not hit.is_empty():
					up[k] = hit.position
			for back in 2:
				var w := Walker.new()
				w.points = up.duplicate()
				if back == 1:
					w.points.reverse()
				w.title = "%s %s %s" % [line.stations[i], "left" if side > 0.0 else "right", "down" if back == 1 else "up"]
				w.player = _somebody(t, w.points[0] + Vector3.UP * 0.02)
				w.player.guide_speed = w.player.run_speed
				w.next = 1
				all.append(w)
	var lost := []
	var steep := 0.0
	for tick in 60 * 60:
		var on_way := 0
		for w in all:
			if w.given_up or w.next >= w.points.size():
				continue
			on_way += 1
			var to := w.points[w.next]
			var p := w.player.global_position
			w.player.guide = to
			w.since += DT
			if Vector2(p.x - to.x, p.z - to.z).length() < 0.25:
				if absf(p.y - to.y) > (1.0 if w.next == 0 or w.next == w.points.size() - 1 else 0.3):
					lost.append("%s: %.1f m off at point %d" % [w.title, p.y - to.y, w.next])
					w.given_up = true
				w.next += 1
				w.since = 0.0
			elif w.since > 14.0 or p.y < to.y - 14.0:
				lost.append("%s: stuck before point %d, %.1f m away, %.1f too high, at %s" % [w.title, w.next, Vector2(p.x - to.x, p.z - to.z).length(), p.y - to.y, p])
				w.given_up = true
		if on_way == 0:
			break
		await t.physics_frame
	for w in all:
		w.player.queue_free()
	t.check(close.is_empty(), "nothing stands on the ways to the street %s" % [close])
	t.check(all.size() == _outdoors(line) * 4 and lost.is_empty(), "one gets from the street to every platform of line %s and back (%d ways) %s" % [line.name, all.size(), lost])


## How many stations of a line lie in the open air.
static func _outdoors(line: RailLine) -> int:
	return Array(line.station_open).count(1)


## Whoever is on the tracks gets back onto either platform by a jump. The platforms are closed everywhere else: no way through a wall.
static func _climb(t: SceneTree, line: RailLine) -> void:
	var all: Array[Walker] = []
	for i in line.stations.size():
		if line.station_open[i] != 1:
			continue                       # those below ground: tests/under_check.gd
		for side: float in [-1.0, 1.0]:
			var w := Walker.new()
			w.title = "%s %s" % [line.stations[i], "left" if side > 0.0 else "right"]
			var s := line.station_at[i] + 12.0
			w.player = _somebody(t, line.at(s, side * 1.5) + Vector3.UP * 0.4)
			var way := line.at(s, side * 5.0) - line.at(s, side * 1.5)
			w.player.camera_yaw = atan2(-way.x, -way.z)
			w.points = [line.at(s, 0.0), way.normalized()]
			all.append(w)
	await t.frames(20)
	Input.action_press("move_forward")
	await t.frames(20)
	for k in 3:
		Input.action_press("jump")
		await t.frames(4)
		Input.action_release("jump")
		await t.frames(50)
	await t.frames(120)
	Input.action_release("move_forward")
	var below := []
	var through := []
	for w in all:
		var off := w.player.global_position - w.points[0]
		if absf(off.y - RailStation.LEVEL) > 0.15:
			below.append("%s (%.1f)" % [w.title, off.y])
		if off.dot(w.points[1]) > RailStation.INSIDE - 0.25:
			through.append(w.title)
		w.player.queue_free()
	t.check(all.size() == _outdoors(line) * 2 and below.is_empty(), "from the tracks one jumps back onto every platform %s" % [below])
	t.check(through.is_empty(), "and its wall holds whoever runs against it %s" % [through])


static func _press(rng: RandomNumberGenerator) -> void:
	for a: String in ["move_forward", "move_back", "move_left", "move_right", "sprint"]:
		if rng.randf() < 0.45:
			Input.action_press(a)
		else:
			Input.action_release(a)


static func _let_go() -> void:
	for a: String in ["move_forward", "move_back", "move_left", "move_right", "sprint"]:
		Input.action_release(a)


static func _ride(t: SceneTree, line: RailLine) -> void:
	Sound.prepare()
	var camera := Camera3D.new()
	t.world.add_child(camera)
	var trains := Trains.new()
	trains.set_physics_process(false)
	trains.hour = 8.0
	t.world.add_child(trains)
	var game := Stub.new()
	t.world.add_child(game)
	var player := _somebody(t, Vector3.ZERO)
	player.set_physics_process(true)
	var rig := CameraRig.new()
	t.world.add_child(rig)
	rig.target = player
	rig.set_physics_process(false)
	rig.set_process(false)
	var ride := TrainRide.new()
	ride.game = game
	ride.trains = trains
	ride.rig = rig
	ride.player = player
	t.world.add_child(ride)
	ride.set_physics_process(false)
	var rng := RandomNumberGenerator.new()
	rng.seed = 6
	var w := Crew.new()
	w.trains = trains
	w.ride = ride
	w.player = player
	w.rig = rig
	w.line = line
	# The engine must not give the player ticks of its own beside ours.
	t.paused = true
	# Line 6 stands for the others: there are only its trains, or only those of the other line.
	trains.trains.assign(trains.trains.filter(func(train: Trains.Train) -> bool: return train.line == line))
	trains.wake_up()
	if line.name == "6":
		_inside(t, w, rng, game)
	# One train is enough for the rest, and quicker, or one to each end of a line that parts.
	trains.trains.assign(trains.trains.filter(func(train: Trains.Train) -> bool: return train.slot == 0 or train.slot == 4 and line.parts()))
	trains.wake_up()
	for title: String in {"6": ["Dupleix", "Edgar Quinet", "Bercy"], "2": ["Stalingrad", "Blanche"], "5": ["Gare d'Orléans-Austerlitz", "Quai de la Rapée", "Laumière"], "3": ["Opéra", "Gallieni"], "3bis": ["Pelleport"], "9": ["Pont de Sèvres", "Rue Montmartre", "Mairie de Montreuil"], "12": ["Abbesses"], "7bis": ["Botzaris", "Danube"], "8": ["Concorde", "Porte de Charenton"], "7": ["Porte de la Villette", "Maison Blanche"], "13": ["Malakoff-Rue Étienne Dolet", "Liège", "Miromesnil"], "11": ["Télégraphe", "République", "Mairie des Lilas"], "4": ["Gare de l'Est", "Cité", "Porte d'Orléans"], "1": ["Bastille", "Louvre", "Château de Vincennes"], "10": ["Mirabeau", "Michel-Ange-Molitor", "Porte d'Auteuil", "Boulogne-Pont de Saint-Cloud", "Gare d'Orléans-Austerlitz"]}[line.name]:
		_at_the_doors(t, w, title)
	_round_the_end(t, w, game)
	await t.process_frame                  # what the tunnel has put away is freed at the end of a picture only, and all of this happens in one: an old wall stood in the way
	_on_the_tracks(t, w)
	t.paused = false
	_let_go()
	ride.finish_now()
	Sound.in_train(0.0, 0.0)
	for n: Node in [ride, rig, player, trains, game, camera]:
		n.queue_free()
	await t.frames(3)


## All that has a tick, one after the other as in the game.
class Crew:
	var trains: Trains
	var ride: TrainRide
	var player: Player
	var rig: CameraRig
	var line: RailLine
	var real := false                     ## Whether a tick takes as long as in the game while the workers build a tunnel: otherwise a train runs away from them here.

	func tick() -> void:
		var until := Time.get_ticks_usec() + 16600
		trains.focus = player.global_position
		if player.is_physics_processing():
			player.camera_yaw = rig.yaw
			player._physics_process(DT)
		trains.step(DT)
		ride._physics_process(DT)
		if real and not trains.tunnel._at_work.is_empty():
			OS.delay_usec(maxi(until - Time.get_ticks_usec(), 0))

	var first: Trains.Train

	## Turns the clock so that the train `first` is at a moment of a ride.
	func bring(t: float, on: int) -> void:
		first = trains.bring(line, on, t)

	func look(way: Vector3) -> void:
		rig.yaw = atan2(-way.x, -way.z)

	## How deep the player stands in one of the trains, though not aboard (m).
	func inside() -> float:
		var deep := 0.0
		if ride.aboard():
			return 0.0
		for x in trains.trains:
			if x.piece < 0 or not x.in_service or x.distance > 60.0:
				continue
			for c in x.line.cars:
				var p := Trains.frame_of(x, c).affine_inverse() * player.global_position
				if absf(p.z) < x.line.kind.end and p.y > -0.8 and p.y < 3.0:
					deep = maxf(deep, x.line.kind.skin - absf(p.x))
		return deep


## A train comes in, stands and leaves, while people push against it everywhere. Only an open door lets them in.
static func _at_the_doors(t: SceneTree, w: Crew, title: String) -> void:
	var line := w.line
	var station := line.stations.find(title)
	var s := line.station_at[station]
	var deepest := 0.0
	var wrong := []
	var got_in := 0
	var tries := 0
	for direction in 2:
		if not line.serves(direction, station):
			continue
		var side := signf(line.track(direction))
		var on := line.ride_to(direction, station)
		var stop := line.stop(on, station)
		for k in 14:
			tries += 1
			w.ride.finish_now()
			w.bring(stop.x - 3.0, on)
			# Never the same places beside two cars. The doors of the articulated train are 3.35 m apart everywhere: with the step of the others, all of them walked against the wall beside one.
			var place := s - 24.0 + k * (3.37 if line.kind.strung.is_empty() else 3.8)
			w.player.teleport(line.at(place, side * 4.4) + Vector3.UP * (RailStation.LEVEL + 0.02))
			w.look(line.at(place, 0.0) - line.at(place, side * 4.4))
			Input.action_press("move_forward")
			var in_at := -1.0
			for i in roundi((stop.y - stop.x + 6.0) / DT):
				# Not where the train is not yet: they would jump onto the tracks.
				if i == 0 or w.trains.next_at(line, station, direction)[1] > 1.5:
					Input.action_release("move_forward")
				else:
					Input.action_press("move_forward")
				w.tick()
				deepest = maxf(deepest, w.inside())
				if w.ride.aboard() and in_at < 0.0:
					in_at = i * DT
					got_in += 1
					var z := w.ride.at.z
					if w.ride.train.open < 0.6 or absf(z - line.kind.nearest_door(z)) > line.kind.door_half or w.ride.train.speed > 0.05 or w.ride.train.direction != direction:
						wrong.append("%.0f, way %d" % [place, direction])
					break
	_let_go()
	t.check(got_in * 28 >= tries * 5 and got_in < tries and wrong.is_empty(), "%s: whoever walks into a train gets in by an open door only (%d of %d) %s" % [title, got_in, tries, wrong])
	t.check(deepest < 0.12, "everywhere else its side holds them, moving or not (%.2f m deep)" % deepest)


## Somebody runs about in a train for some minutes without looking where. They stay in it, never leap, and get out by a door in a station only.
static func _inside(t: SceneTree, w: Crew, rng: RandomNumberGenerator, game: Stub) -> void:
	var line := w.line
	var leap := 0.0
	var in_things := 0
	var out := 0
	var wrong := []
	var sat := 0
	var times := PackedInt32Array()
	var next := 0.0
	var first := line.stations.find("Bir-Hakeim")
	for c in line.cars:
		w.ride.finish_now()
		w.bring(line.stop(0, first).x + 6.0, 0)
		var train := w.first
		w.trains.step(DT)
		w.player.teleport(Trains.frame_of(train, c) * Vector3(0.0, TrainRide.FLOOR, 2.9))
		w.ride._board(train, c, Trains.frame_of(train, c), Vector3(0.0, TrainRide.FLOOR, 2.9))
		game.hud.said.clear()
		var time := 0.0
		while time < 100.0:
			time += DT
			if time > next:
				next = time + rng.randf_range(0.2, 2.2)
				_press(rng)
				w.rig.yaw = rng.randf() * TAU
				if rng.randf() < 0.12:
					w.ride.use()
			var was := w.ride.at
			var turned := w.ride.changed
			var began := Time.get_ticks_usec()
			w.tick()
			times.append(Time.get_ticks_usec() - began)
			if not w.ride.aboard():
				out += 1
				var station := line.next_station(train.ride, train.t)
				var off := absf(train.line.station_at[station] - train.s)
				if train.speed > 0.05 or off > 1.0 or line.station_open[station] == 0:
					wrong.append("%s, %.1f m/s, %.0f m off" % [line.stations[station], train.speed, off])
				w.ride._board(train, c, Trains.frame_of(train, c), Vector3(0.0, TrainRide.FLOOR, 2.9))
				continue
			if w.ride.seat != Vector3.INF or w.ride.rises != Vector3.INF:
				sat += 1
				leap = maxf(leap, w.ride.at.distance_to(was) - 0.05)      # onto the bench one slides a little faster
			elif turned == w.ride.changed:
				leap = maxf(leap, w.ride.at.distance_to(was))
				var at := w.ride.at
				var model := line.models[c]
				if absf(at.x) > TrainRide.WALL - TrainRide.BODY + 0.01 and absf(at.z - line.kind.nearest_door(at.z)) > line.kind.door_half:
					in_things += 1
				if at.z < -line.kind.front_of(model) or at.z > line.kind.end:
					in_things += 1
				if line.kind.in_lounge(at.z) and absf(at.x) > line.kind.lounge.position.x - 0.1:
					in_things += 1
				for middle in line.kind.panes:
					if line.kind.has_bench(model, middle) and absf(at.z - middle) < 0.75 and absf(at.x) > 0.3:
						in_things += 1
		if c == 0:
			t.check(game.hud.said.size() >= 1 and game.hud.said[0].begins_with("Prochaine station"), "one is told where the train goes: %s" % [game.hud.said])
	_let_go()
	times.sort()
	t.check(in_things == 0 and leap < 0.4, "in a train one runs into walls and benches (%d ticks in them), and never leaps (%.2f m in a tick)" % [in_things, leap])
	t.check(out > 0 and wrong.is_empty(), "and gets out only in a station (%d times) %s" % [out, wrong])
	t.check(sat > 60, "and sits down now and then (%.0f s)" % (sat * DT))
	t.check(times[times.size() / 2] < 2500, "a tick of the ride takes %.2f ms, and %.2f in the slowest of a hundred" % [times[times.size() / 2] / 1000.0, times[times.size() * 99 / 100] / 1000.0])


## At the last station the train goes back. Whoever is in it stays at the same place in the city, or nearly, and can get off again somewhere.
static func _round_the_end(t: SceneTree, w: Crew, game: Stub) -> void:
	var line := w.line
	for on in line.rides.size():
		if on == 0 and line.has_ring():
			_around_the_ring(t, w, game)
			continue
		if line.has_limb():
			_over_the_fork(t, w, on, line.fork)
		if line.eye > 0.0:
			# The way back has a place of its own where both tunnels are one again.
			_over_the_fork(t, w, on, line.limb_end - line.limb.y if on == 1 else line.eye)
		for c: int in ([0, 1, 2, 4] if line.cars == 5 else range(line.cars)):
			w.ride.finish_now()
			w.bring(line.rides[on] - 2.0, on)
			var train := w.first
			w.trains.step(DT)
			w.ride._board(train, c, Trains.frame_of(train, c), Vector3(0.1, TrainRide.FLOOR, 2.9))
			game.asked = 0
			var asked_at := Vector3.ZERO
			for i in 60 * 6:
				w.tick()
				if game.asked == 1 and asked_at == Vector3.ZERO:
					asked_at = w.player.global_position
			var next := w.ride.next_stop()
			var there: bool = game.asked > 0 and not next.is_empty() and line.station_open[next["station"]] != 0
			if there:
				w.trains.skip(next["wait"] - 4.0)
				w.ride.catch_up()
				for i in 60 * 8:
					w.tick()
				there = w.ride.train.ride == next["ride"] and line.next_station(w.ride.train.ride, w.ride.train.t) == next["station"] and w.ride.train.open > 0.9
				there = there and w.ride.aboard() and absf(w.ride.at.x) < TrainRide.WALL and w.player.global_position.distance_to(line.at(line.station_at[next["station"]], 0.0)) < 42.0
			t.check(there, "from the last station, way %d, car %d, one gets to %s with open doors" % [on, c, line.stations[next.get("station", 0)]])


## place: how far along the tracks part (m). Where a line parts, a train to its other end goes over to the places on that way from one tick to the next. Whoever is in it notices nothing, whichever way it goes, and the tunnel ahead is there.
static func _over_the_fork(t: SceneTree, w: Crew, on: int, place: float) -> void:
	var line := w.line
	var way := 1.0 if on % 2 == 0 else -1.0
	var back := line.eye > 0.0 and on == 1
	var from := 0.0
	while (line.counted(line.where(on, from), back) - place) * way < -120.0:
		from += 0.5
	w.ride.finish_now()
	w.player.velocity = Vector3.ZERO
	w.real = true
	w.bring(from, on)
	var train := w.first
	w.trains.step(DT)
	w.ride._board(train, 1, Trains.frame_of(train, 1), Vector3(0.1, TrainRide.FLOOR, 2.9))
	w.tick()
	var last := w.player.global_position
	var step := Vector2(INF, 0.0)
	var room := INF
	var tunnel := w.trains.tunnel
	# Nobody appears in there like this in the game: the train waits until the tunnel around it is built.
	for i in 3000:
		tunnel.step()
		if minf(tunnel.by - tunnel.below.x, tunnel.below.y - tunnel.by) > 90.0:
			break
		OS.delay_msec(1)
	while (line.counted(train.s, back) - place) * way < 90.0 and train.t > 0.0:
		w.tick()
		var went := w.player.global_position.distance_to(last) / DT - train.speed
		last = w.player.global_position
		step = Vector2(minf(step.x, went), maxf(step.y, went))
		room = minf(room, minf(tunnel.by - tunnel.below.x, tunnel.below.y - tunnel.by))
	t.check(w.ride.aboard() and step.x > -0.8 and step.y < 0.8 and room > 45.0 and tunnel.on_limb == (on > 1 or back) and absf(tunnel.by - line.counted(train.s, back)) < 0.01,
		"over the fork at %.0f, way %d: the player goes %.1f to %.1f m/s faster than the train, and the tunnel is there at least %.0f m before and behind it" % [place, on, step.x, step.y, room])
	w.real = false


## Where a ring comes back, the train counts its way from the other end from one tick to the next. Whoever is in it notices nothing.
static func _around_the_ring(t: SceneTree, w: Crew, game: Stub) -> void:
	var line := w.line
	for c in line.cars:
		w.ride.finish_now()
		w.player.velocity = Vector3.ZERO     # that of the train before
		w.real = true
		w.bring(line.rides[0] - 4.0, 0)
		var train := w.first
		w.trains.step(DT)
		w.ride._board(train, c, Trains.frame_of(train, c), Vector3(0.1, TrainRide.FLOOR, 2.9))
		w.tick()
		game.asked = 0
		game.hud.said.clear()
		var last := w.player.global_position
		var step := Vector2(INF, 0.0)
		while train.direction == 0 or train.t < 4.0:
			w.tick()
			var went := w.player.global_position.distance_to(last) / DT - train.speed
			last = w.player.global_position
			step = Vector2(minf(step.x, went), maxf(step.y, went))
		var next := w.ride.next_stop()
		t.check(w.ride.aboard() and w.ride.car == c and game.asked == 0 and step.x > -0.8 and step.y < 0.8 and line.stations[next["station"]] == "Botzaris" and next["direction"] == 1 and not " ".join(game.hud.said).contains("erminus"),
			"around the ring in car %d: next is %s, and the player goes %.1f to %.1f m/s faster than the train %s" % [c, line.stations[next["station"]], step.x, step.y, game.hud.said])
		var tunnel := w.trains.tunnel
		t.check(tunnel.below.x < tunnel.by - 60.0 and tunnel.below.y > tunnel.by + 60.0, "and the tunnel is there from %.0f m before the train to %.0f m behind it" % [tunnel.below.y - tunnel.by, tunnel.by - tunnel.below.x])
	w.real = false


## Somebody on the tracks when a train comes: thrown aside or pushed ahead, but never in it for good, and on their feet afterwards with room around them.
static func _on_the_tracks(t: SceneTree, w: Crew) -> void:
	var line := w.line
	var space: PhysicsDirectSpaceState3D = t.world.get_world_3d().direct_space_state
	var free := PhysicsShapeQueryParameters3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.28
	capsule.height = 1.2
	free.shape = capsule
	free.collision_mask = Layers.WORLD
	var bad := []
	var looked := 0
	var done := 0
	var hit := 0
	var longest := 0.0
	for i in line.stations.size():
		if line.station_open[i] == 0:
			continue
		for direction in 2:
			if not line.serves(direction, i):
				continue
			for off: float in [-30.0, 12.0, 52.0, line.train_long * 0.5 - 0.6]:       # the last is right before its nose where it stops: there it is slow and throws nobody over
				for beside: float in [-0.7, 0.0, 0.7]:
					if (looked + i) % 4 != 0:
						looked += 1
						continue           # a quarter of them will do
					looked += 1
					var s := line.station_at[i] + off * (1.0 if direction == 0 else -1.0)
					if line.station_open[i] == 1 and not line.is_open(s):
						continue
					done += 1
					w.ride.finish_now()
					var on_ := line.ride_to(direction, i)
					var stop := line.stop(on_, i)
					w.bring(stop.x - 9.0 if off < 40.0 else stop.y, on_)
					w.player.stun = 0.0
					w.player.teleport(line.at(s, line.track(direction) + beside) + Vector3.UP * 0.15)
					var deep := 0.0
					var was_hit := false
					for k in 60 * 13:
						w.tick()
						was_hit = was_hit or w.player.stun > 0.0
						deep = deep + DT if w.inside() > 0.15 else 0.0
						longest = maxf(longest, deep)
					hit += int(was_hit)
					var p := w.player.global_position
					var on := p - line.at(s, 0.0)
					free.transform = Transform3D(Basis.IDENTITY, p + Vector3.UP * 1.1)
					if on.y < -1.5 or on.y > 2.0 or not space.intersect_shape(free, 1).is_empty() or w.inside() > 0.15 or not w.player.grounded or w.ride.aboard():
						bad.append("%s %+.0f way %d beside %.1f: at %s" % [line.stations[i], off, direction, beside, on])
	t.check(hit > done * 2 / 3 and bad.is_empty() and longest < 0.5, "nobody on the tracks is stuck after a train has come (%d places, %d thrown over, %.1f s in it at most) %s" % [done, hit, longest, bad.slice(0, 8)])
