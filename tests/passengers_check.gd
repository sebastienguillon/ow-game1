extends RefCounted
## The checks of the people who take the métro, for the group "passengers" of test_all.gd (`t`): they sit in the cars and not in the walls, come and go at the stations by the stairs and the open doors, never appear or
## jump before the player's eyes, and all skeletons are back in the store at the end.

const DT := 1.0 / 60.0


## All that has a tick, one after the other as in the game.
class Crew:
	var trains: Trains
	var ride: TrainRide
	var player: Player
	var people: Passengers
	var peds: PedestrianManager
	var line: RailLine
	var took := PackedFloat32Array()      # ms per tick

	func tick() -> void:
		trains.focus = player.global_position
		peds.focus = player.global_position
		trains.step(DT)
		ride._physics_process(DT)
		people.step(DT)
		took.append(people.last_ms)

	var first: Trains.Train

	## Turns the clock so that the train `first` is at a moment of a ride.
	func bring(at: float, on: int) -> void:
		first = trains.bring(line, on, at)
		if ride.aboard():
			ride.catch_up()
		people.skipped()

	func in_state(state: int) -> int:
		var n := 0
		for s in people._all:
			n += 1 if s.state == state else 0
		return n


static func run(t: SceneTree) -> void:
	var map := ParisMap.open()
	City.paris = map
	Sound.prepare()
	var began := Time.get_ticks_msec()
	var peds := ParisPeds.new()
	peds.target_count = 60
	t.world.add_child(peds)
	var guests := CafeGuests.new()
	t.world.add_child(guests)
	var trains := Trains.new()
	trains.hour = 8.0
	t.world.add_child(trains)
	var game: Node = load("res://tests/ride_check.gd").Stub.new()
	t.world.add_child(game)
	var player := Player.new()
	t.world.add_child(player)
	player.set_physics_process(false)
	var rig := CameraRig.new()
	t.world.add_child(rig)
	rig.target = player
	var ride := TrainRide.new()
	ride.game = game
	ride.trains = trains
	ride.rig = rig
	ride.player = player
	t.world.add_child(ride)
	var people := Passengers.new(trains, peds, guests)
	people.ride = ride
	people.player = player
	people.camera = rig.camera
	ride.passengers = people
	t.world.add_child(people)
	t.paused = true                        # the ticks are ours
	var w := Crew.new()
	w.trains = trains
	w.ride = ride
	w.player = player
	w.people = people
	w.peds = peds
	w.line = trains.lines[0]
	var free := _free_skeletons(people)
	print("       ready after %.1f s" % ((Time.get_ticks_msec() - began) * 0.001))
	_loads(t, w)
	_rush_hour(t, w)
	_full_car(t, w)
	_ends(t, w)
	for line in trains.lines:
		w.line = line
		_ways(t, w)
	# Far away nothing of it is left.
	ride.finish_now()
	player.global_position = Vector3(0.0, 40.0, -3000.0)
	for i in 100:
		w.tick()
	t.check(people.count() == Vector3i.ZERO and people.sides.is_empty() and people.looked_at == null, "far from the line there is nobody (%s)" % people.count())
	t.check(_free_skeletons(people) == free, "and every skeleton is back in the store (%d of %d)" % [_free_skeletons(people), free])
	t.paused = false
	Sound.in_train(0.0, 0.0)
	for n: Node in [people, ride, rig, player, trains, game, guests, peds]:
		n.queue_free()
	await t.frames(3)
	map.close()
	City.paris = null


static func _free_skeletons(people: Passengers) -> int:
	var n := 0
	for k in Person.PEOPLE.size():
		n += people.view.idle_of(k).size() + people.guests.models()[k].idle.size()
	return n


## The meshes of those in the cars that pass by.
static func _loads(t: SceneTree, w: Crew) -> void:
	var from := Time.get_ticks_msec()
	WorkerThreadPool.wait_for_task_completion(w.people._task)
	w.people._ask_loads(w.people._loads.size())           # those of the white trains too
	WorkerThreadPool.wait_for_task_completion(w.people._task)
	w.people._task = -1
	var out := []
	var most := 0
	var seats := {}
	for l in w.people._loads:
		var v: PackedVector3Array = l.arrays[Mesh.ARRAY_VERTEX]
		most = maxi(most, (l.arrays[Mesh.ARRAY_INDEX] as PackedInt32Array).size() / 3)
		var box := AABB(v[0], Vector3.ZERO)
		for p in v:
			box = box.expand(p)
		# An elbow on the sofa goes into the end of a white car, which is 0.3 m thick.
		# In the articulated train the last bench leans against the wall behind the driver, 5.62 m from the middle, and nobody can walk as far as that.
		var end: float = l.kind.end + (0.12 if l.kind.lounge.has_area() else 0.0)
		if box.position.x < -1.17 or box.end.x > 1.17 or box.position.y < TrainRide.FLOOR - 0.06 or box.end.y > 3.32 or box.position.z < -maxf(end, l.kind.cab + 0.1 if l.kind.strung.size() > 0 else 0.0) or box.end.z > end:
			out.append(box)
		if box.end.y < 2.3:
			out.append("too low: %.2f" % box.end.y)
		for k in l.seats:
			seats[k] = true
	t.check(w.people._loads.size() == 9 * TrainKind.LAYOUTS and out.is_empty(), "those in the cars are inside of them (wrong: %s)" % [out])
	t.check(most < 14000, "a full car has %d triangles of people at most" % most)
	t.check((Time.get_ticks_msec() - from) < 8000, "they are put together in %.1f s more on a worker" % ((Time.get_ticks_msec() - from) * 0.001))
	for i in w.people._loads.size() + 2:
		w.people._show_loads()


## Three trains, with the player on the platform.
static func _rush_hour(t: SceneTree, w: Crew) -> void:
	var line := w.line
	var station := line.stations.find("Dupleix")
	var s := line.station_at[station]
	var side := signf(line.track(0))
	w.player.global_position = line.at(s + 8.0, side * 5.2) + Vector3.UP * RailStation.LEVEL
	w.bring(line.stop(0, station).x - 30.0, 0)
	w.took.clear()
	var people := w.people
	var before := {}                       # of everybody: state and place in the last tick
	var steps := 0.0
	var fast := []
	var fell := []
	var in_way := 0.0
	var seen := {"in": 0, "out": 0, "up": 0, "waiting": 0, "street": 0}
	var level := line.at(s, 0.0).y + RailStation.LEVEL
	for i in roundi(130.0 / DT):
		w.tick()
		seen["waiting"] = maxi(seen["waiting"], w.in_state(Passengers.WAITS))
		for x in people._all:
			if x.state == Passengers.AWAY:
				if before.has(x.n) and before[x.n][0] == Passengers.GETS_OUT:
					seen["street"] += 1
				before.erase(x.n)
				continue
			var was: Variant = before.get(x.n)
			if was != null:
				if was[0] != x.state:
					if x.state == Passengers.ABOARD and was[0] == Passengers.GETS_IN:
						seen["in"] += 1
					elif x.state == Passengers.GETS_OUT:
						seen["out"] += 1
					elif was[0] == Passengers.GOES:
						seen["up"] += 1
				if not x.state in [Passengers.ABOARD, Passengers.MOVES] and not was[0] in [Passengers.ABOARD, Passengers.MOVES]:
					var far: float = x.pos.distance_to(was[1])
					steps = maxf(steps, far)
					if far > 0.09 and fast.size() < 6:
						fast.append([x.state, was[0], "%.2f" % far, x.pos])
			before[x.n] = [x.state, x.pos]
			if x.state == Passengers.WAITS:
				# On the platform, behind its edge.
				var z := absf((x.pos - line.at(_along(line, s, x.pos), 0.0)).dot(_left(line, _along(line, s, x.pos))))
				if absf(x.pos.y - level) > 0.6 or z < RailStation.EDGE + 0.25 or z > RailStation.INSIDE - 0.1:
					if fell.size() < 6:
						fell.append(["%.2f" % z, "%.2f" % (x.pos.y - level)])
				in_way += DT if x.pos.distance_to(w.player.global_position) < 0.35 else 0.0
			elif x.state == Passengers.GETS_IN and absf(x.pos.y - x.side.middle.y - RailStation.LEVEL) > 1.1 and fell.size() < 6:
				fell.append("getting in, %.2f" % (x.pos.y - x.side.middle.y - RailStation.LEVEL))
	t.check(seen["waiting"] >= 6, "in the rush hour up to %d people wait at Dupleix" % seen["waiting"])
	t.check(seen["up"] >= 5 and seen["in"] >= 6 and seen["out"] >= 6 and seen["street"] >= 1, "within 130 s %d come up the stairs, %d get in, %d get out, and %d have gone their way below the viaduct" % [seen["up"], seen["in"], seen["out"], seen["street"]])
	t.check(fell.is_empty(), "who waits stands on the platform, and gets in from there (wrong: %s)" % [fell])
	t.check(fast.is_empty(), "nobody jumps (%.3f m in a tick at most; wrong: %s)" % [steps, fast])
	t.check(in_way < 1.0, "nor stands in the player (%.1f s)" % in_way)
	# The slowest ones belong to other programs, and to the tests beside this one: 1.9 ms on a quiet PC, 6 on a busy one.
	w.took.sort()
	var usual := w.took[w.took.size() / 2]
	var slow := w.took[int(w.took.size() * 0.99)]
	t.check(usual < 1.2, "a tick takes %.2f ms, and one in a hundred more than %.1f" % [usual, slow])


static func _along(line: RailLine, s: float, p: Vector3) -> float:
	for k in 4:
		var way := (line.at(s + 1.0, 0.0) - line.at(s - 1.0, 0.0)).normalized()
		s += (p - line.at(s, 0.0)).dot(way)
	return s


static func _left(line: RailLine, s: float) -> Vector3:
	return (line.at(s, 1.0) - line.at(s, 0.0)).normalized()


## The player in a car, over three stations and the tunnel behind them.
static func _full_car(t: SceneTree, w: Crew) -> void:
	var line := w.line
	var people := w.people
	var station := line.stations.find("Bir-Hakeim")
	w.bring(line.stop(0, station).x + 3.0, 0)
	var train := w.first
	w.ride._board(train, 2, Trains.frame_of(train, 2), Vector3(0.0, TrainRide.FLOOR, 1.4))
	for i in 14:
		w.tick()
	t.check(people.looked_at == train and people.looked_car == 2, "the people in the player's car are there one by one")
	var first := people.count()
	var seats := {}
	var laps := 0
	for q in people._sitters:
		if q.seat >= 0:
			laps += 1 if seats.has(q.seat) else 0
			seats[q.seat] = true
	t.check(laps == 0, "nobody sits on somebody's lap")
	# Nobody's head fills the picture.
	var stood := people.camera.global_position
	people.camera.global_position = Trains.frame_of(train, 2) * Vector3(0.0, 1.6, 1.4)
	people._give_skeletons()
	var there: Array[Person] = []
	for p: Person in people.view.near():
		there.append(p)
	for q in people._sitters:
		if q.person != null:
			there.append(q.person)
	var blocked := 0
	var gone := 0
	for p in there:
		people.clear_lens(p.global_position + Vector3(0.3, 1.5, 0.3))
		blocked += 1 if p._body.visible else 0
	people.clear_lens(Vector3(0.0, 90.0, 0.0))
	for p in there:
		gone += 0 if p._body.visible else 1
	t.check(there.size() > 3 and blocked == 0 and gone == 0, "whoever stands right before the camera is not drawn, and is there again afterwards (%d people, %d in the way, %d stay away)" % [there.size(), blocked, gone])
	people.camera.global_position = stood
	# One seat after the other, as the player would try them.
	var free := 0
	var wrong := 0
	for k in line.kind.seats.size():
		var o := Passengers.seat_of(line.kind, k).origin
		w.ride.at = Vector3(signf(o.x) * TrainRide.AISLE, TrainRide.FLOOR, o.z)
		var got := w.ride.free_seat()
		if got != Vector3.INF:
			free += 1
			wrong += 1 if people.is_taken(train, 2, got) else 0
	t.check(free > 0 and wrong == 0, "the player is offered free seats only (%d taken)" % seats.size())
	w.ride.at = Vector3(0.0, TrainRide.FLOOR, 1.4)
	var outside := []
	var rose := 0
	var sat := 0
	var came := 0
	var left := 0
	var jumps := []
	var before := {}
	var asked := {}
	var leaves := line.stop(0, line.stations.find("Cambronne")).y + 4.0
	while train.t < leaves:
		# Between the stations, where nothing happens, the clock goes on at once.
		var next := line.next_station(0, train.t)
		if line.stop(0, next).x - train.t > 14.0 and train.t - line.stop(0, next - 1).y > 6.0 and w.in_state(Passengers.MOVES) == 0:
			w.trains.skip(line.stop(0, next).x - train.t - 12.0)
			w.ride.catch_up()
			people.skipped()
			before.clear()
		for side in people.sides:
			if side.train == train and side.soon < 5.0 and side.soon > 0.5 and not asked.has(side.station):
				# At each station one waits at a door of the player's car where there is room, whoever else does.
				asked[side.station] = 0
				var full := {}
				for x in people._all:
					if x.train == train and x.car == 2 and x.place >= 0 and x.state in [Passengers.ABOARD, Passengers.MOVES] and x.gets_off != side.station:
						full[x.place] = true
				for d in 4:
					if asked[side.station] == 0 and not (full.has(d * 4 + 2) and full.has(d * 4 + 3)):
						asked[side.station] = 1
						var x := people._new()
						x.side = side
						x.pos = side.doors[2 * 4 + d] * Vector3(0.9, 0.0, 0.9)
						people._show(x, 0.0, true)
		var was_seated := {}
		for q in people._sitters:
			was_seated[q] = true
		w.tick()
		for q in people._sitters:
			sat += 1 if q.seat >= 0 and not was_seated.has(q) else 0
		for x in people._all:
			if x.state in [Passengers.ABOARD, Passengers.MOVES] and x.train == train and x.car == 2:
				if absf(x.at.x) > 1.0 or absf(x.at.z) > 6.8 or absf(x.at.y - TrainRide.FLOOR) > 0.05:
					if outside.size() < 6:
						outside.append(x.at)
				var was: Variant = before.get(x.n)
				if was != null and was[0] in [Passengers.ABOARD, Passengers.MOVES]:
					rose += 1 if x.state == Passengers.MOVES and was[0] == Passengers.ABOARD and x.seat < 0 else 0
					if (was[1] as Vector3).distance_to(x.at) > 0.05 and jumps.size() < 6:
						jumps.append([x.state, was[0], was[1], x.at])
				elif was != null and was[0] == Passengers.GETS_IN:
					came += 1
				elif was == null and x.state == Passengers.MOVES:
					rose += 1
				before[x.n] = [x.state, x.at]
			else:
				if x.state == Passengers.GETS_OUT and before.has(x.n) and before[x.n][0] in [Passengers.ABOARD, Passengers.MOVES] and x.train == train and x.car == 2:
					left += 1
				if x.state == Passengers.AWAY:
					before.erase(x.n)
				else:
					before[x.n] = [x.state, x.at]
	var asks := 0
	for k in asked.values():
		asks += k
	t.check(outside.is_empty(), "everybody stays in the car (wrong: %s)" % [outside])
	t.check(jumps.is_empty(), "and nobody jumps in it (wrong: %s)" % [jumps])
	t.check(rose >= 2 and left >= 3 and came >= asks and asked.size() == 3, "over three stations %d get up, %d leave, %d get in (%d had to), and %d of them sit down (first %s, then %s)" % [rose, left, came, asks, sat, first, people.count()])
	w.bring(line.stop(0, line.stations.find("Pasteur")).y + 25.0, 0)
	for i in 14:
		w.tick()
	t.check(w.trains.tunnel.dark > 0.9 and people.count().y > 8 and people._shown.size() == 4, "they are there in the tunnel, too, and those in the other cars (%s)" % people.count())
	w.ride.finish_now()


## The way from the doors to the street and back, on both sides of every station: clear of the cars there, and to its end.
static func _ways(t: SceneTree, w: Crew) -> void:
	var line := w.line
	var people := w.people
	var roads := City.paris.roads
	var wrong := []
	var joined := 0
	var ways := 0
	var longest := 0.0
	var sways := 0.0                       # how far above or below their path anybody walks (m)
	var swayed := ""
	w.player.global_position = Vector3(0.0, 40.0, -3000.0)
	w.peds.clear()
	for i in line.stations.size():
		if line.station_open[i] == 0:
			continue
		w.peds.clear()                     # or there is no room for more of them after sixty
		for direction in 2:
			if not line.serves(direction, i):
				continue
			var side := people._open(line, i, direction)
			side.soon = 10.0              # nobody sits down on a bench
			var all := side.ups
			for up_: Passengers.Up in all:
				ways += 1
				side.ups = [up_]
				var title := "%s %d by stairs %d" % [line.stations[i], direction, all.find(up_)]
				var last := up_.points[0]
				for k in up_.street + 1:
					var p := up_.points[k]
					if absf(p.y - last.y) > 0.9:
						wrong.append("%s: a step of %.1f m" % [title, p.y - last.y])
					last = p
					if up_.node >= 0 and k == 0:
						continue              # the end of a crosswalk lies at the curb
					for l in roads.lanes_near(p, 12.0):
						for n in range(roads.lane_at[l], roads.lane_at[l + 1] - 1):
							if Geometry3D.get_closest_point_to_segment(p, roads.lane_points[n], roads.lane_points[n + 1]).distance_to(p) < 2.0:
								wrong.append("%s: point %d lies in a lane" % [title, k])
								break
				if up_.node < 0 and not up_.fades and line.stations[i] != "Passy":
					wrong.append("%s ends nowhere" % title)
				# One gets out, and another comes.
				var train := Trains.Train.new()
				train.line = line
				train.direction = direction
				train.s = line.station_at[i]
				train.open = 1.0
				var out := people._new()
				out.train = train
				out.car = 1
				out.at = Passengers.stand_of(line.kind, 6, Trains.door_side(train, 1))
				people._get_out(out, side)
				# Whoever leaves a station below ground is dropped where nobody sees it: here somebody looks.
				var from := w.player.global_position
				people._comes_up(side)
				var up: Passengers.Someone = null
				for x in people._all:
					up = x if x.state == Passengers.GOES else up
				up.far = ways % 2 == 0        # who is far from the player looks where they go more seldom
				if side.below:
					up.path = up_.points.duplicate()
					up.path.append(people._spot(side))
					up.pos = up.path[0]
					up.leg = 1
				var alive := w.peds.alive
				var ticks := 0
				while ticks < 280 * 60 and (out.state == Passengers.GETS_OUT or up.state == Passengers.GOES):
					ticks += 1
					people._tick += 1
					for x: Passengers.Someone in [out, up]:
						if x.state in [Passengers.GETS_OUT, Passengers.GOES]:
							w.peds.focus = x.pos
							if side.below:
								w.player.global_position = x.pos + Vector3(0.0, 0.0, 6.0)
							people._go_on(x, DT, w.player.global_position)
					if up.state == Passengers.GOES:
						var a := up.path[up.leg - 1]
						var b := up.path[up.leg]
						var flat := Vector2(b.x - a.x, b.z - a.z)
						var share := clampf(Vector2(up.pos.x - a.x, up.pos.z - a.z).dot(flat) / maxf(flat.length_squared(), 0.0001), 0.0, 1.0)
						var sway := absf(up.pos.y - lerpf(a.y, b.y, share))
						if sway > sways:
							sways = sway
							swayed = "%s at %s" % [title, up.pos.snapped(Vector3.ONE * 0.1)]
				w.player.global_position = from
				longest = maxf(longest, ticks * DT)
				if up.state != Passengers.WAITS or absf(up.pos.y - side.middle.y - RailStation.LEVEL) > 0.5:
					wrong.append("%s: nobody gets to the platform (%d)" % [title, up.state])
				elif absf(up.pos.y - up.path[-1].y) > 0.02:
					wrong.append("%s: somebody waits %.2f m above the platform" % [title, up.pos.y - up.path[-1].y])
				if out.state != Passengers.AWAY or w.peds.alive != alive + (0 if up_.fades else 1):
					wrong.append("%s: nobody gets to the street (%d, %d more there)" % [title, out.state, w.peds.alive - alive])
				joined += w.peds.alive - alive
				for x: Passengers.Someone in [out, up]:
					if x.state != Passengers.AWAY:
						people._drop(x)
	w.peds.clear()
	t.check(joined >= mini(12, line.stations.size()) and wrong.is_empty(), "line " + line.name + ": from every train one gets to the street, and from there to every platform, in %.0f s at most; on %d of %d ways the crowd takes them over (wrong: %s)" % [longest, joined, ways, wrong.slice(0, 12)])
	t.check(sways < 0.12, "nobody walks above the steps or sinks into them (at most %.2f m off, %s)" % [sways, swayed])


## Around a ring nobody notices that the train goes the other way now: everybody stays, and nobody jumps.
static func _around(t: SceneTree, w: Crew) -> void:
	var line := w.line
	var people := w.people
	w.ride.finish_now()
	w.player.global_position = line.at(line.ring.x, 0.0)
	w.bring(line.rides[0] - 6.0, 0)
	var train := w.first
	w.ride._board(train, 1, Trains.frame_of(train, 1), Vector3(0.0, TrainRide.FLOOR, 1.4))
	for i in 60:
		w.tick()
	var there := people.count().y
	var loads := people._shown.size()
	var longest := 0.0
	var before := {}
	var least := there
	while train.direction == 0 or train.t < 5.0:
		w.tick()
		least = mini(least, people.count().y)
		for x in people._all:
			if x.train != train or x.state == Passengers.AWAY:
				before.erase(x.n)
			else:
				if before.has(x.n):
					longest = maxf(longest, (before[x.n] as Vector3).distance_to(x.pos) - train.speed / 60.0)
				before[x.n] = x.pos
	t.check(there >= 5 and least == there and people._shown.size() == loads and loads == line.cars - 1 and longest < 0.06, "line %s: around the ring all %d stay in the player's car, and those in the %d others (%.2f m in a tick)" % [line.name, there, loads, longest])
	w.ride.finish_now()


## At both ends of the line: everybody gets out at the last station, nobody waits there, the train rolls out of sight before it stops, and comes back empty to the other platform, where others get in.
static func _ends(t: SceneTree, w: Crew) -> void:
	var line := w.line
	var people := w.people
	for on in mini(line.rides.size(), 3):
		var direction := on % 2
		var last := line.lasts[on]
		if last < 0:
			if line.has_ring():
				_around(t, w)
			continue
		var stop := line.stop(on, last)
		w.ride.finish_now()
		w.player.global_position = line.at(line.station_at[last], line.track(direction) * 2.4) + Vector3.UP * RailStation.LEVEL
		w.bring(line.last_but_one[on] + 5.0, on)
		var train := w.first
		w.ride._board(train, 2, Trains.frame_of(train, 2), Vector3(0.0, TrainRide.FLOOR, 1.4))
		for i in 14:
			w.tick()
		var there := people.count().y
		w.trains.skip(stop.x - 20.0 - train.t)
		w.ride.catch_up()
		people.skipped()
		var jumps := []
		var before := {}
		var out := {}
		var waits := 0
		while train.t < stop.y + 0.5:
			w.tick()
			for x in people._all:
				if x.train == train and x.state == Passengers.GETS_OUT:
					out[x.n] = true
				if x.state == Passengers.WAITS and x.side != null and x.side.direction == direction and x.side.station == last:
					waits += 1
				if x.train != train or x.state == Passengers.AWAY:
					before.erase(x.n)
				else:
					if before.has(x.n) and before[x.n][0] == x.state and (before[x.n][1] as Vector3).distance_to(x.pos) > 0.06 + train.speed / 50.0 and jumps.size() < 6:
						jumps.append([x.state, before[x.n][1], x.pos])
					before[x.n] = [x.state, x.pos]
		var sits := 0
		for q in people._sitters:
			sits += 1 if q.seat >= 0 else 0
		var stays := 0
		for x in people._all:
			stays += 1 if x.train == train and x.state in [Passengers.ABOARD, Passengers.MOVES] else 0
		var title := line.stations[last]
		t.check(there >= 8 and out.size() >= line.cars * 14 / 5 and sits + stays == 0 and waits == 0 and people._shown.is_empty(), "%s: of the %d in the player's car and all others %d get out, %d stay, and %d wait for a train that goes nowhere" % [title, there, out.size(), sits + stays, waits])
		t.check(jumps.is_empty(), "%s: nobody jumps on their way out (wrong: %s)" % [title, jumps])
		# Whoever stays aboard rolls into the loop with it, and then the game goes on to the other platform.
		var asked: int = w.ride.game.asked
		while train.t > 0.0 and w.ride.game.asked == asked:
			w.tick()
		w.tick()
		var next := w.ride.next_stop()
		t.check(w.ride.game.asked > asked and absf(train.s - line.station_at[last]) > 140.0 and next["station"] == last and next["direction"] == 1 - direction,
			"%s: the train stops %.0f m behind it, and goes on to the other platform (%s)" % [title, absf(train.s - line.station_at[last]), next])
		w.ride.finish_now()
		stop = line.stop(on ^ 1, last)
		w.player.global_position = line.at(line.station_at[last], line.track(1 - direction) * 2.4) + Vector3.UP * RailStation.LEVEL
		w.bring(stop.x - 8.0, on ^ 1)
		var off := 0
		var gets_in := {}
		var loads := 0
		while train.t < stop.y + 1.0:
			w.tick()
			for x in people._all:
				if x.train == train and x.state == Passengers.GETS_IN:
					gets_in[x.n] = true
				off += 1 if x.train == train and x.state == Passengers.GETS_OUT else 0
			for c in train.line.cars:
				loads += 1 if people._shown.has(train.id + c) else 0
		t.check(gets_in.size() >= line.cars * 8 / 5 and off == 0 and loads == 0, "%s: it comes back empty (%d, %d get out), and %d get in" % [title, loads, off, gets_in.size()])
	w.player.global_position = Vector3(0.0, 40.0, -3000.0)
	for i in 100:
		w.tick()
