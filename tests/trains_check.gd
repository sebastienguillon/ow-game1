extends RefCounted
## The checks of the trains, for the group "trains" of test_all.gd (`t`): the timetable, the room they have, how they come and go, and what one hears.

const CAR_HALF := 1.17                    ## A little less than the body, which leans on nothing.
const CAR_HIGH := 3.42


static func run(t: SceneTree) -> void:
	var map := ParisMap.open()
	City.paris = map
	for line in map.rails:
		_timetable(t, line)
		await _way(t, line)
		await _cuttings(t, line, map)
	_paths(t, map)
	_hours(t)
	await _trains(t)
	map.close()
	City.paris = null


## Every train stops at every station, and none ever gets close to the one ahead.
static func _timetable(t: SceneTree, line: RailLine) -> void:
	var most := 0.0
	var hard := 0.0
	var jump := 0.0
	var moving := 0.0
	var train := Trains.Train.new()
	train.line = line
	var trains: Trains = Trains.new()
	for way in 2:
		var missed := []
		train.direction = way
		for i in line.stations.size():
			var stop := line.stop(way, i)
			var m := (stop.x + stop.y) * 0.5
			if absf(line.where(way, m) - line.station_at[i]) > 0.3 or line.speed(way, m) > 0.02 or stop.y - stop.x < 12.0 or line.next_station(way, m) != i:
				missed.append(line.stations[i])
		t.check(missed.is_empty(), "line %s: a train stops at all %d stations, way %d %s" % [line.name, line.stations.size(), way, missed])
		var s := line.where(way, 0.0)
		var v := line.speed(way, 0.0)
		var time := 0.0
		while time < line.ride - 0.25:
			time += 0.25
			var now := line.where(way, time)
			var fast := line.speed(way, time)
			most = maxf(most, fast)
			hard = maxf(hard, absf(fast - v) / 0.25)
			jump = maxf(jump, absf(absf(now - s) / 0.25 - (fast + v) * 0.5))
			train.t = time
			if trains._doors(train) > 0.0:
				moving = maxf(moving, fast)
			s = now
			v = fast
	trains.free()
	t.check(most > 14.0 and most < 19.6 and hard < 1.6, "it does up to %.0f km/h, and never pulls or brakes harder than %.2f m/s²" % [most * 3.6, hard])
	t.check(jump < 0.4, "it moves as fast as the timetable says (%.2f m/s off)" % jump)
	t.check(moving < 0.1, "its doors are open only while it stands (%.2f m/s)" % moving)
	var whole := 2.0 * (line.ride + line.turn)
	var near := INF
	for phase in 40:
		var at: Array[PackedFloat32Array] = [PackedFloat32Array(), PackedFloat32Array()]
		for k in Trains.SLOTS:
			var time := fposmod((phase / 40.0 + k) * whole / Trains.SLOTS, whole)
			var way := 0 if time < whole * 0.5 else 1
			time -= way * whole * 0.5
			if time < line.ride:
				at[way].append(line.where(way, time))
		for way in 2:
			at[way].sort()
			for k in at[way].size() - 1:
				near = minf(near, at[way][k + 1] - at[way][k])
	t.check(near > line.train_long + 60.0, "in the rush hour the next train is never closer than %.0f m" % near)


## The finished map along the line: something to run on everywhere, and nothing in the way.
static func _way(t: SceneTree, line: RailLine) -> void:
	var keys := {}
	for room in line.open_air:
		for piece in line.pieces(room.x, room.y, 20.0):
			for off: float in [-12.0, 12.0]:
				keys[City.chunk_of(line.at(piece.x, off))] = true
	var body := StaticBody3D.new()
	var heavy := 0
	for key: Vector2i in keys:
		var d := ParisMap.read_chunk(key)
		if d.is_empty():
			continue
		var before: int = d["i"].size()
		RingRoof.stand_in(key, d)
		RailBed.stand_in(key, d)
		heavy = maxi(heavy, (d["i"].size() - before) / 3)
		var origin := Vector3(key.x, 0.0, key.y) * City.CHUNK
		var v: PackedVector3Array = d["v"]
		var faces := PackedVector3Array()
		var index: PackedInt32Array = d["i"]
		# Which corners lie near the tracks: a grid of them would be quicker to ask than the line for each.
		var close := _close_to(line, v, origin)
		for i in range(0, index.size(), 3):
			if close[index[i]] == 1 or close[index[i + 1]] == 1 or close[index[i + 2]] == 1:
				faces.append(v[index[i]] + origin)
				faces.append(v[index[i + 1]] + origin)
				faces.append(v[index[i + 2]] + origin)
		if faces.is_empty():
			continue
		var shape := ConcavePolygonShape3D.new()
		shape.backface_collision = true
		shape.set_faces(faces)
		var cs := CollisionShape3D.new()
		cs.shape = shape
		body.add_child(cs)
	t.world.add_child(body)
	await t.frames(2)
	var space: PhysicsDirectSpaceState3D = t.world.get_world_3d().direct_space_state
	var car := PhysicsShapeQueryParameters3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(CAR_HALF * 2.0, CAR_HIGH - 0.45, 2.0)
	car.shape = box
	var ray := PhysicsRayQueryParameters3D.new()
	ray.hit_from_inside = true
	ray.hit_back_faces = true
	var blocked := []
	var bare := []
	var steps := 0
	for room in line.open_air:
		var s := room.x + 1.5
		while s < room.y - 1.5:
			steps += 1
			for off: float in [-line.apart, line.apart]:
				var p := line.at(s, off)
				var ahead := (line.at(s + 1.0, off) - line.at(s - 1.0, off)).normalized()
				car.transform = Transform3D(Basis.looking_at(ahead), p + Vector3.UP * (0.45 + box.size.y * 0.5))
				if not space.intersect_shape(car, 1).is_empty():
					blocked.append(roundi(s))
				# On both treads.
				for side: float in [-RailBed.TREAD, RailBed.TREAD]:
					var q := line.at(s, off + side)
					ray.from = q + Vector3.UP * 0.4
					ray.to = q + Vector3.DOWN * 0.4
					var hit := space.intersect_ray(ray)
					if hit.is_empty() or absf(hit.position.y - q.y - Trains.TREAD) > 0.03:
						bare.append(roundi(s))
			s += 2.0
	t.check(steps > 2500 and blocked.is_empty(), "nothing stands in the way of the trains of line %s, looked at %d places in %d chunks %s" % [line.name, steps, keys.size(), blocked.slice(0, 20)])
	t.check(bare.is_empty(), "their wheels run on the tracks everywhere %s" % [bare.slice(0, 20)])
	# Bel-Air lies in one chunk with 200 m of its trench, where there is little else: 20,000 triangles with the houses. 900 of them are the lozenges and posts of its wall.
	t.check(heavy < 10000, "the tracks and stations add %d triangles to a chunk, at most" % heavy)
	body.queue_free()


## Whoever climbs down into a cutting has a floor below their feet everywhere, and at its open end a way out along the track without a step too high.
static func _cuttings(t: SceneTree, line: RailLine, map: ParisMap) -> void:
	var keys := {}
	for row in line.dug:
		for s in range(int(row.x) - 60, int(row.y) + 60, 10):
			for off: float in [-12.0, 12.0]:
				keys[City.chunk_of(line.at(s, off))] = true
	var body := StaticBody3D.new()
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
		var shape := ConcavePolygonShape3D.new()
		shape.set_faces(faces)
		var cs := CollisionShape3D.new()
		cs.shape = shape
		cs.position = Vector3(key.x, 0.0, key.y) * City.CHUNK
		body.add_child(cs)
	t.world.add_child(body)
	await t.frames(2)
	var space: PhysicsDirectSpaceState3D = t.world.get_world_3d().direct_space_state
	var below := func(s: float, off: float) -> float:
		var p := line.at(s, off)
		var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * 1.6, p + Vector3.DOWN * 20.0))
		return -INF if hit.is_empty() else hit.position.y
	var holes := []
	var looked := 0
	for row in line.dug:
		# Never right on the seam of two floors, where a ray finds neither.
		var s := row.x - 7.87
		while s < row.y + 8.0:
			for off: float in [-3.6, -2.4, -1.2, 0.05, 1.2, 2.4, 3.6]:
				looked += 1
				if below.call(s, off) == -INF:
					holes.append("%.1f %+.1f" % [s, off])
			s += 0.5
	t.check(looked > 1000 and holes.is_empty(), "there is a floor everywhere in the cuttings and at their ends (%d places) %s" % [looked, holes.slice(0, 12)])
	var shut := []
	for m in line.mouths:
		var highest := 0.0
		var s := m.x - m.y * 2.13             # not right on the seams either
		var was: float = below.call(s, 0.05)
		while line.dug_at(s) > 0.0 and highest < 9.0:
			for k in 8:
				s -= m.y * 0.5
				var now: float = below.call(s, 0.05)
				highest = maxf(highest, now - was)
				was = now
		if highest > 0.3:
			shut.append("%.0f (%.2f m)" % [m.x, highest])
	t.check(line.mouths.size() > 4 and shut.is_empty(), "one walks out of each of the %d cuttings along the track %s" % [line.mouths.size(), shut])
	_walkers(t, line, map, space)
	body.queue_free()
	await t.frames(1)


## Nobody walks beside the tracks in a cutting or where they come up out of it, and whoever passes it above has ground below their feet. The survey has footpaths on the floor of three of them.
static func _walkers(t: SceneTree, line: RailLine, map: ParisMap, space: PhysicsDirectSpaceState3D) -> void:
	var on_tracks := []
	var in_air := []
	var looked := 0
	var seen := {}
	for row in line.dug:
		var s := row.x
		while s < row.y + 40.0:
			var middle := line.at(minf(s, row.y), 0.0)
			map.follow(middle)
			for l: int in map.roads.links_near(middle, 160.0):
				var p := map.roads.walk[map.roads.links[l]]
				var q := map.roads.walk[map.roads.links[l + 1]]
				if p == q or seen.has(l) or Geometry2D.get_closest_point_to_segment(Vector2(middle.x, middle.z), p, q).distance_to(Vector2(middle.x, middle.z)) > 45.0:
					continue
				seen[l] = true
				var steps := ceili(p.distance_to(q) / 0.5)
				for k in steps + 1:
					var c := p.lerp(q, float(k) / steps)
					var on := line.beside(Vector3(c.x, 0.0, c.y), s)
					if absf(on.y) > 11.0 or on.x < row.x - 6.0 or on.x > row.y + 6.0:
						continue
					looked += 1
					var y := City.ground_height(c.x, c.y)
					var up := y - line.at(on.x, 0.0).y
					var what := "%d at %.1f %+.1f, %.1f above the rails" % [l, on.x, on.y, up]
					if absf(on.y) < 4.4 and up > -2.9 and up < 4.0:
						on_tracks.append(what)
						break
					# Slightly beside it, because a ray right along the seam of two triangles finds neither.
					var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(c.x + 0.013, y + 1.2, c.y + 0.017), Vector3(c.x + 0.013, y - 12.0, c.y + 0.017)))
					if hit.is_empty() or absf(hit.position.y - y) > 0.6:
						in_air.append(what + (", nothing below" if hit.is_empty() else ", the ground %.1f" % (hit.position.y - y)))
						break
			s += 40.0
	t.check(looked > 2000 and on_tracks.is_empty(), "nobody walks beside the tracks in a cutting (%d places looked at, %d footpaths: %s)" % [looked, on_tracks.size(), on_tracks.slice(0, 8)])
	t.check(in_air.is_empty(), "and nobody in the air over its edge (%d: %s)" % [in_air.size(), in_air.slice(0, 8)])


## 1 for each corner within 9 m of the middle of the line. Its pieces are asked in a grid of 10 m.
static func _close_to(line: RailLine, v: PackedVector3Array, origin: Vector3) -> PackedByteArray:
	var cells := {}
	for room in line.open_air:
		for piece in line.pieces(room.x, room.y, 6.0):
			var p := line.at(piece.x, 0.0) - origin
			if p.x > -20.0 and p.z > -20.0 and p.x < City.CHUNK + 20.0 and p.z < City.CHUNK + 20.0:
				for x in range(floori((p.x - 12.0) / 10.0), floori((p.x + 12.0) / 10.0) + 1):
					for z in range(floori((p.z - 12.0) / 10.0), floori((p.z + 12.0) / 10.0) + 1):
						cells[Vector2i(x, z)] = p.y
	var out := PackedByteArray()
	out.resize(v.size())
	for i in v.size():
		var cell := Vector2i(floori(v[i].x / 10.0), floori(v[i].z / 10.0))
		if cells.has(cell) and absf(v[i].y - cells[cell]) < 14.0:
			out[i] = 1
	return out


## Nobody walks through the station Passy, whose place was a lawn on the map.
static func _paths(t: SceneTree, map: ParisMap) -> void:
	var line := map.rails[0]
	# Its first part stands on the ground. Below the rest is a street.
	var from := PassyStation.extent(line)
	from.y = line.station_at[line.stations.find("Passy")] + PassyStation.BASE
	var middle := line.at((from.x + from.y) * 0.5, 0.0)
	var through := 0
	var links := map.roads.links_near(middle, 80.0)
	for l: int in links:
		var p := map.roads.walk[map.roads.links[l]]
		var q := map.roads.walk[map.roads.links[l + 1]]
		for k in 9:
			var at := p.lerp(q, k / 8.0)
			for s in range(int(from.x), int(from.y), 4):
				var c := line.at(s, 0.0)
				if at.distance_to(Vector2(c.x, c.z)) < 5.0:
					through += 1
	t.check(links.size() > 10 and through == 0, "no footpath of %d leads through the station Passy (%d)" % [links.size(), through])


static func _hours(t: SceneTree) -> void:
	var running := func(hour: float) -> int:
		var n := 0
		for k in Trains.SLOTS:
			n += int(Trains._runs(k, Trains.share(hour)))
		return n
	t.check(running.call(3.0) == 0 and running.call(8.0) == Trains.SLOTS and running.call(12.0) == Trains.SLOTS / 2 and running.call(23.0) == Trains.SLOTS / 4 and running.call(0.5) > 0,
		"no train runs at 3, %d at 8, %d at noon, %d at 23 h" % [running.call(8.0), running.call(12.0), running.call(23.0)])


## The trains themselves, for some minutes: where they appear, how they lie on the track, and their sounds.
static func _trains(t: SceneTree) -> void:
	var trains := Trains.new()
	trains.set_physics_process(false)
	t.world.add_child(trains)
	var line := trains.lines[0]
	for kind: int in 2:
		var near: int = trains._sets[kind * 4][0].node.multimesh.mesh.surface_get_array_index_len(0) / 3
		var far: int = trains._sets[kind * 4 + 1][0].node.multimesh.mesh.surface_get_array_index_len(0) / 3
		var tiny: int = trains._sets[kind * 4 + 2][0].node.multimesh.mesh.surface_get_array_index_len(0) / 3
		t.check(near < 25000 and far < 2000 and tiny < 600, "a car %s cab has %d, %d and %d triangles" % ["with a" if kind == 0 else "without a", near, far, tiny])
	Sound.prepare()
	var camera := Camera3D.new()
	t.world.add_child(camera)
	var station := line.stations.find("Dupleix")
	camera.global_position = line.at(line.station_at[station], 12.0) + Vector3.DOWN * 4.0
	trains.focus = camera.global_position
	trains.hour = 8.0
	trains.sounds.open(camera)
	var before := {}
	var popped := []
	var askew := 0.0
	var seen := 0
	var most := 0
	var loudest := -100.0
	var quietest := 0.0
	var heard := {}
	var times := PackedInt32Array()
	for tick in 60 * 220:
		var began := Time.get_ticks_usec()
		trains.step(1.0 / 60.0)
		times.append(Time.get_ticks_usec() - began)
		if tick % 3 > 0:
			continue
		var out := 0
		for train in trains.trains:
			if not train.in_service or train.piece < 0:
				before.erase(train.id)
				continue
			out += 1
			var way := 1.0 if train.direction == 0 else -1.0
			var old: PackedInt32Array = before.get(train.id, PackedInt32Array([3, 3, 3, 3, 3]))
			var room := line.open_air[train.piece]
			for c in Trains.CARS:
				var s := train.s + (2 - c) * Trains.PITCH * way
				if (train.version[c] == 3) != (old[c] == 3) and tick > 60 and train.distance < Trains.SEEN - 200.0 and minf(absf(s - room.x), absf(s - room.y)) > 9.5:
					popped.append("%.0f" % s)
				if train.version[c] == 0:
					seen += 1
					var place: Transform3D = trains._sets[(0 if c == 0 or c == 4 else 1) * 4][0].place_of(train.id + c)
					var on := line.at(s, line.track(train.direction))
					askew = maxf(askew, Vector2(place.origin.x - on.x, place.origin.z - on.z).length())
			before[train.id] = train.version.duplicate()
		most = maxi(most, out)
		for v in trains.sounds.voices:
			if v.train != null and v.wanted:
				heard[v.train.id] = true
				loudest = maxf(loudest, v.roll.volume_db)
				if v.train.speed < 0.01 and v.train.piece >= 0:
					quietest = minf(quietest, v.roll.volume_db)
	t.check(popped.is_empty(), "no car of a train appears or vanishes in view %s" % [popped.slice(0, 10)])
	t.check(seen > 100 and askew < 0.25, "the cars lie on their track (%.2f m beside it in the bends, %d looked at)" % [askew, seen])
	t.check(most >= 12 and most <= 26, "in the rush hour up to %d trains are above ground" % most)
	t.check(heard.size() >= 3 and loudest > -6.0 and quietest < -60.0, "%d trains are heard, up to %.0f dB, and those that stand are silent" % [heard.size(), loudest])
	var played := trains.sounds.played
	t.check(played.has("metro_air") and played.has("metro_buzzer") and played.has("metro_shut"), "air, buzzer and doors sound in the station")
	var sum := 0
	for time in times:
		sum += time
	times.sort()
	t.check(sum / times.size() < 1500, "a tick of all trains takes %.2f ms, and %.2f in the slowest of a hundred" % [sum / 1000.0 / times.size(), times[times.size() * 99 / 100] / 1000.0])
	# At night the last ones go home, and nobody sees them vanish.
	trains.hour = 3.0
	for tick in 60 * 420:
		trains.step(1.0 / 60.0)
	var late := 0
	for train in trains.trains:
		late += int(train.in_service and train.piece >= 0)
	var left := 0
	for b in trains._all:
		left += b.size()
	t.check(late == 0 and left == 0, "at 3 h the line is empty (%d trains, %d cars drawn)" % [late, left])
	for v in trains.sounds.voices:
		for p: AudioStreamPlayer3D in [v.roll, v.gears, v.single]:
			p.stop()
	trains.queue_free()
	camera.queue_free()
	await t.frames(3)
