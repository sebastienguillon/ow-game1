extends RefCounted
## The checks of the main lines, for the group "railway" of test_all.gd (`t`): the timetable, the room the trains have from the buffers to the edge of the map, the ways through the station, its boards, and
## that nobody is run over.

const Ride := preload("res://tests/ride_check.gd")
const DT := 1.0 / 60.0
const DOOR_V := [30.7, 34.6, 46.4, 50.3, 62.05, 66.0]      ## The middles of the open doors in the front (m across the tracks, OPEN in gare_de_lyon.py),
const WAY_V := [20.5, 35.5, 46.5, 61.5, 76.5]              ## and of the ways from that hall to the concourse.
const FLOOR := 10.85


static func run(t: SceneTree) -> void:
	var map := ParisMap.open()
	City.paris = map
	Sound.prepare()
	var railway := Railway.new()
	railway.set_physics_process(false)
	t.world.add_child(railway)
	_timetable(t, railway)
	_board(t, railway)
	var body := await _solid(t)
	_tracks(t, railway)
	_wires(t, railway)
	_standing(t, railway)
	await _walk(t, railway)
	await _aside(t, railway)
	_ways(t)
	await _people(t, railway)
	body.queue_free()
	railway.queue_free()
	await t.frames(2)
	map.close()
	City.paris = null


## They come and go without a jump, stand at the buffers with open doors, and keep clear of each other.
static func _timetable(t: SceneTree, railway: Railway) -> void:
	var jump := 0.0
	var fast := 0.0
	var moving := 0.0
	var near := INF
	var who := ""
	var seen := {}
	var was := {}
	railway.clock = 0.0
	var at := {}
	for second in int(railway._cycle * 2.0):
		railway.clock = second
		for train in railway.trains:
			railway._look_up(train)
			if not train.is_there:
				was.erase(train)
				at.erase(train)
				continue
			seen[train] = true
			if was.has(train):
				jump = maxf(jump, absf(absf(train.s - was[train].x) - (train.speed + was[train].y) * 0.5))
			was[train] = Vector2(train.s, train.speed)
			fast = maxf(fast, train.speed)
			if train.open > 0.0:
				moving = maxf(moving, train.speed)
			var way := train.platform * 2 + (0 if train.is_out else 1)
			var places := PackedVector3Array()
			for k in 21:
				places.append(railway.place(way, train.s + k * 10.0))
			at[train] = places
		if second % 2 == 0:
			for i in railway.trains.size():
				for j in i:
					var a := railway.trains[i]
					var b := railway.trains[j]
					if not at.has(a) or not at.has(b) or (at[a][10] as Vector3).distance_to(at[b][10]) > 230.0:
						continue
					for p: Vector3 in at[a]:
						for k in 20:
							var d := Geometry3D.get_closest_point_to_segment(p, at[b][k], at[b][k + 1]).distance_to(p)
							if d < near:
								near = d
								who = "%s and %s at %d s" % [railway.names[a.platform], railway.names[b.platform], second]
	t.check(seen.size() == railway.trains.size() and jump < 0.3, "all %d trains come and go without a jump (%.2f m)" % [seen.size(), jump])
	t.check(fast > 30.0 and fast <= Railway.FAST + 0.01 and moving == 0.0, "they do up to %.0f km/h, and their doors are open only while they stand" % (fast * 3.6))
	t.check(near > 3.3, "two of them never come closer than %.1f m from track to track (%s)" % [near, who])
	var last := Railway.travelled(Railway.LEAD)
	t.check(last.x > railway._edge, "a train is behind the edge of the map when it goes (%.0f m)" % last.x)
	# Where the cars hang: one after the other, without gaps.
	var ends := []
	for c in Railway.cars:
		var size := Railway._size_of(int(c.x))
		var middle := (c.y + c.z) * 0.5 + (-size.y if c.w > 0.5 else size.y)
		ends.append(Vector2(middle - size.x * 0.5, middle + size.x * 0.5))
	var gap := maxf(absf(ends[0].x), absf(ends[-1].y - Railway.LONG))
	for i in range(1, ends.size()):
		gap = maxf(gap, absf(ends[i].x - ends[i - 1].y))
	t.check(ends.size() == 10 and gap < 0.02, "ten cars make a train of %.2f m (%.3f m between them)" % [Railway.LONG, gap])


## The board has a letter for everything it says, and what it said once stays.
static func _board(t: SceneTree, railway: Railway) -> void:
	railway.hour = 8.0
	railway.clock = 100.0
	var rows := railway.departures()
	var text := Terminus.text_of(rows)
	var unknown := []
	for c in text:
		if not c in Terminus.ALPHABET:
			unknown.append(c)
	t.check(text.length() == Terminus.CELLS.x * Terminus.CELLS.y and unknown.is_empty(), "the board shows %d trains, and has every letter %s" % [rows.size(), unknown])
	var turned := 0
	for k in 600:
		railway.clock += 0.1
		railway.hour += 0.1 * railway.minutes_per_second / 60.0 * (1.0 + 0.02 * sin(k))
		if Terminus.text_of(railway.departures()) != text:
			turned += 1
			text = Terminus.text_of(railway.departures())
	t.check(turned <= 1, "within a minute it turns %d times" % turned)
	print("        ", text.substr(0, 56).strip_edges(false), "\n        ", text.substr(56, 56).strip_edges(false))


## All that is solid along the lines.
static func _solid(t: SceneTree) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.collision_layer = Layers.WORLD
	var keys := {}
	for key: Vector2i in RailwayGround._chunks:
		for dx in range(-1, 2):
			for dz in range(-1, 2):
				keys[key + Vector2i(dx, dz)] = true
	var jobs: Array = keys.keys().filter(func(key: Vector2i) -> bool: return FileAccess.file_exists("%schunk_%d_%d.bin" % [ParisMap.FOLDER, key.x, key.y]))
	var faces: Array[PackedVector3Array] = []
	faces.resize(jobs.size())
	var work := WorkerThreadPool.add_group_task(func(i: int) -> void: faces[i] = _faces(jobs[i]), jobs.size())
	WorkerThreadPool.wait_for_group_task_completion(work)
	var heavy := 0
	for i in jobs.size():
		if faces[i].is_empty():
			continue
		heavy = maxi(heavy, faces[i].size() / 3)
		var shape := ConcavePolygonShape3D.new()
		shape.set_faces(faces[i])
		var cs := CollisionShape3D.new()
		cs.shape = shape
		cs.position = Vector3(jobs[i].x, 0.0, jobs[i].y) * City.CHUNK
		body.add_child(cs)
	t.world.add_child(body)
	await t.frames(2)
	t.check(jobs.size() > 40, "%d chunks along the lines, the largest with %d solid triangles" % [jobs.size(), heavy])
	return body


static func _faces(key: Vector2i) -> PackedVector3Array:
	var d := ParisMap.read_chunk(key)
	var out := PackedVector3Array()
	if d.is_empty() or not d.has("ground"):
		return out
	RingRoof.stand_in(key, d)
	RailBed.stand_in(key, d)
	RailwayGround.stand_in(key, d)
	var v: PackedVector3Array = d["v"]
	var index: PackedInt32Array = d["i"]
	out.resize(int(d["ground"]) * 3)
	for i in out.size():
		out[i] = v[index[i]]
	out.append_array(d["hit"])
	# The walls of houses: two triangles each.
	var walls: PackedFloat32Array = d["walls"]
	for i in range(0, walls.size(), ParisFacades.WALL):
		var a := Vector3(walls[i], walls[i + 1], walls[i + 2])
		var b := Vector3(walls[i + 3], walls[i + 4], walls[i + 5])
		var up := Vector3.UP * 12.0
		out.append_array([a, b, b + up, a, b + up, a + up])
	return out


## A box as large as a car goes along every way, from the buffers to the edge of the map, and there is a track below it.
static func _tracks(t: SceneTree, railway: Railway) -> void:
	var space: PhysicsDirectSpaceState3D = t.world.get_world_3d().direct_space_state
	var car := PhysicsShapeQueryParameters3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(Railway.WIDE - 0.02, 3.0, 4.0)
	car.shape = box
	car.collision_mask = Layers.WORLD
	var ray := PhysicsRayQueryParameters3D.new()
	ray.collision_mask = Layers.WORLD
	ray.hit_back_faces = true
	var steps := 0
	for way in railway.ways.size():
		var blocked := []
		var bare := []
		var s := 3.5
		while s < railway._edge + 60.0:
			var p := railway.place(way, s)
			if p.z > railway._edge - 4.0:
				break
			steps += 1
			var ahead := (railway.place(way, s + 1.0) - railway.place(way, maxf(s - 1.0, 0.0))).normalized()
			car.transform = Transform3D(Basis.looking_at(ahead), p + Vector3.UP * (0.95 + box.size.y * 0.5))
			if not space.intersect_shape(car, 1).is_empty():
				blocked.append(roundi(s))
			ray.from = p + Vector3.UP * 0.5
			ray.to = p + Vector3.DOWN * 1.2
			if space.intersect_ray(ray).is_empty():
				bare.append(roundi(s))
			s += 3.0
		t.check(blocked.is_empty() and bare.is_empty(), "the way %s %s is free and has ground below it: %s %s" % [railway.names[way / 2], ["out", "in"][way % 2], blocked.slice(0, 16), bare.slice(0, 16)])
	t.check(steps > 9000, "looked at %d places" % steps)


## A wire hangs over the whole way of every train, where its current collector slides along: 5.40 m above the rails (WIRE in tools/paris/catenary.py and tools/blender/tgv.py).
static func _wires(t: SceneTree, railway: Railway) -> void:
	const HANGS := 5.40
	const WIDE := 0.55                      # half as wide as the level part of the collector's bow
	var near := {}                          # the contact wires in squares of 20 m
	var wires: Dictionary = City.paris.railway["wires"]
	for key: String in wires:
		var at := key.split("_")
		var corner := Vector3(int(at[0]), 0.0, int(at[1])) * City.CHUNK
		var p: PackedFloat32Array = wires[key]
		for i in range(0, p.size(), 12):
			if absf(p[i + 1] - 0.020) > 0.0005:
				continue
			var a := corner + Vector3(p[i + 3], p[i + 7], p[i + 11])
			var b := a + Vector3(p[i], p[i + 4], p[i + 8])
			# Into every square of 20 m that it comes close to.
			for k in range(0, int(a.distance_to(b)) + 2):
				var q := a.move_toward(b, k)
				for e: Vector2 in [Vector2(-WIDE, -WIDE), Vector2(WIDE, -WIDE), Vector2(-WIDE, WIDE), Vector2(WIDE, WIDE)]:
					var square := Vector2i(floori((q.x + e.x) / 20.0), floori((q.z + e.y) / 20.0))
					if not near.has(square):
						near[square] = []
					if near[square].is_empty() or near[square][-1] != a:
						near[square].append(b)
						near[square].append(a)
	var bare := 0
	var of := 0
	var first := ""
	for way in railway.ways.size():
		var s := 20.0
		while true:
			var p := railway.place(way, s)
			if p.z > railway._edge - 60.0 or s > railway.ways[way].size() * railway._step - 10.0:
				break
			of += 1
			var found := false
			var those: Array = near.get(Vector2i(floori(p.x / 20.0), floori(p.z / 20.0)), [])
			for i in range(0, those.size(), 2):
				var q := Geometry3D.get_closest_point_to_segment(p + Vector3.UP * HANGS, those[i + 1], those[i])
				if Vector2(q.x - p.x, q.z - p.z).length() < WIDE and absf(q.y - p.y - HANGS) < 0.06:
					found = true
					break
			if not found:
				bare += 1
				if first.is_empty():
					first = ", the first %.0f m along way %d (%.0f, %.0f)" % [s, way, p.x, p.z]
			s += 5.0
	t.check(bare == 0, "a wire hangs over all %d places along the ways of the trains (%d without%s)" % [of, bare, first])


## The trains at the other platforms touch nothing, stand one car behind the other, and leave those that come and go their room.
static func _standing(t: SceneTree, railway: Railway) -> void:
	var space: PhysicsDirectSpaceState3D = t.world.get_world_3d().direct_space_state
	var standing := railway.standing
	var car := PhysicsShapeQueryParameters3D.new()
	var box := BoxShape3D.new()
	car.shape = box
	car.collision_mask = Layers.WORLD
	car.exclude = [standing.body.get_rid()]
	var touching := []
	var near := INF
	var gap := 0.0
	for i in standing.cars.size():
		var size := StandingTrains.SIZES[standing.models[i]]
		box.size = size - Vector3(0.0, 1.0, 0.2)
		var at := standing.cars[i]
		car.transform = at.translated_local(Vector3.UP * (0.9 + box.size.y * 0.5))
		if not space.intersect_shape(car, 1).is_empty():
			touching.append([i, at.origin.snapped(Vector3.ONE * 0.1)])
		for way in railway.ways.size():
			for s in range(2, 620, 6):
				var q := at.affine_inverse() * railway.place(way, s)
				near = minf(near, Vector2(q.x, maxf(absf(q.z) - size.z * 0.5, 0.0)).length())
		if i > 0 and standing.models[i - 1] == StandingTrains.COACH:
			var before := at.affine_inverse() * standing.cars[i - 1].origin
			var long := before.length()
			var should := 26.40 if standing.models[i] == standing.models[i - 1] else 21.94
			if long < 60.0 and absf(before.x) < 1.0:
				gap = maxf(gap, absf(long - should))
	var pull := Array(standing.models).count(StandingTrains.LOCO)
	t.check(standing.cars.size() > 50 and pull > 3 and touching.is_empty(), "%d carriages and %d locomotives stand at the other platforms and touch nothing: %s" % [standing.cars.size() - pull, pull, touching.slice(0, 8)])
	t.check(near > 3.2 and gap < 0.05, "their middle is %.1f m and more from the tracks in use, and they hang together (%.2f m)" % [near, gap])


static func _at(u: float, v: float, h := FLOOR) -> Vector3:
	return RailwayGround.corner + RailwayGround.along * u + RailwayGround.across * v + Vector3.UP * h


## From the square through the doors and the hall to each train, far out to the end of the platform, down its ramp and back.
static func _walk(t: SceneTree, railway: Railway) -> void:
	var space: PhysicsDirectSpaceState3D = t.world.get_world_3d().direct_space_state
	var all: Array[Ride.Walker] = []
	for k in DOOR_V.size():
		var platform := k % railway.names.size()
		var way: float = WAY_V.reduce(func(a: float, b: float) -> float: return a if absf(a - DOOR_V[k]) < absf(b - DOOR_V[k]) else b)
		var points: Array[Vector3] = [_at(-14.0, DOOR_V[k]), _at(-6.0, DOOR_V[k]), _at(1.5, DOOR_V[k]), _at(5.5, way), _at(14.0, way)]
		var side := railway.door_side(platform)
		# Straight on between the kiosks and the benches, and then along the heads of the tracks.
		var head := railway.place(platform * 2, 0.0) - RailwayGround.corner
		points.append(_at(47.0, way))
		points.append(_at(50.0, head.dot(RailwayGround.across) + 3.0 * signf(way - head.dot(RailwayGround.across))) if absf(way - head.dot(RailwayGround.across)) > 8.0 else _at(50.0, way))
		for s: float in [-6.0, 4.0, 60.0, 150.0, 250.0, 330.0, 380.0]:
			var here := railway.place(platform * 2, maxf(s, 0.0))
			var f := (railway.place(platform * 2, maxf(s, 0.0) + 5.0) - here).normalized()
			points.append(here + f * minf(s, 0.0) + f.cross(Vector3.UP).normalized() * side * 3.0)
		for i in points.size():
			var ray := PhysicsRayQueryParameters3D.create(Vector3(points[i].x, FLOOR + 1.6, points[i].z), Vector3(points[i].x, FLOOR - 5.0, points[i].z), Layers.WORLD)
			var hit := space.intersect_ray(ray)
			if not hit.is_empty():
				points[i] = hit.position
		for back in 2:
			var w := Ride.Walker.new()
			w.points = points.duplicate()
			if back == 1:
				w.points.reverse()
			w.title = "door %d, platform %s, %s" % [k, railway.names[platform], "back" if back == 1 else "there"]
			w.player = Ride._somebody(t, w.points[0] + Vector3.UP * 0.02)
			w.player.guide_speed = w.player.run_speed
			w.next = 1
			all.append(w)
	var lost := []
	for tick in 60 * 110:
		var on_way := 0
		for w in all:
			if w.given_up or w.next >= w.points.size():
				continue
			on_way += 1
			var to := w.points[w.next]
			var p := w.player.global_position
			w.player.guide = to
			w.since += DT
			if Vector2(p.x - to.x, p.z - to.z).length() < 0.3:
				if absf(p.y - to.y) > 0.35:
					lost.append("%s: %.1f m off at point %d" % [w.title, p.y - to.y, w.next])
					w.given_up = true
				w.next += 1
				w.since = 0.0
			elif w.since > 22.0 or p.y < to.y - 12.0:
				lost.append("%s: stuck before point %d, %.1f m away, %.1f too high, at %s" % [w.title, w.next, Vector2(p.x - to.x, p.z - to.z).length(), p.y - to.y, p])
				w.given_up = true
		if on_way == 0:
			break
		await t.physics_frame
	for w in all:
		w.player.queue_free()
	t.check(lost.is_empty(), "from the square one gets through every door to the trains and back (%d ways) %s" % [all.size(), lost])


## The ways of the crowd: clear of everything solid, and as high as the floor.
static func _ways(t: SceneTree) -> void:
	var roads := City.paris.roads
	var first := RailwayGround.first_point
	t.check(first > 0, "the station's ways belong to this roads.bin (point %d)" % first)
	var space: PhysicsDirectSpaceState3D = t.world.get_world_3d().direct_space_state
	var someone := PhysicsShapeQueryParameters3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.25
	capsule.height = 1.4
	someone.shape = capsule
	someone.collision_mask = Layers.WORLD
	var barred := []
	var steps := 0
	var far := 0.0
	var high := []
	var metres := 0.0
	var node := 0
	while node < roads.walk.size() - first:
		for k in range(roads.ways_at[first + node], roads.ways_at[first + node + 1]):
			var to := roads.ways_to[k]
			if to < first + node and to >= first:
				continue                  # from the other end
			var a := roads.walk[first + node]
			var b := roads.walk[to]
			metres += a.distance_to(b)
			for i in range(1, maxi(int(a.distance_to(b)), 2)):
				var p := a.lerp(b, i / a.distance_to(b))
				var y := City.ground_height(p.x, p.y)
				var q := Vector3(p.x, y, p.y)
				steps += 1
				someone.transform = Transform3D(Basis.IDENTITY, q + Vector3.UP * 1.05)
				if not space.intersect_shape(someone, 1).is_empty():
					barred.append(q.snapped(Vector3.ONE * 0.1))
				var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(q + Vector3.UP * 1.0, q + Vector3.DOWN * 3.0, Layers.WORLD))
				var off := 9.0 if hit.is_empty() else absf(hit.position.y - y)
				if off > 0.27:
					high.append([q.snapped(Vector3.ONE * 0.01), snappedf(off, 0.01)])
				far = maxf(far, off)
		node += 1
	t.check(metres > 5000.0 and barred.is_empty(), "%d m of ways in the station, all clear: %s" % [roundi(metres), barred.slice(0, 8)])
	t.check(high.is_empty(), "nobody stands more than %.2f m above or below its floor: %d do, %s" % [far, high.size(), high.slice(0, 12)])


## Who comes with a train gets out and goes to the city, others get in, and nobody is left in the door.
static func _people(t: SceneTree, railway: Railway) -> void:
	var peds := ParisPeds.new()
	peds.target_count = 260
	peds.railway = railway
	peds.set_physics_process(false)
	t.world.add_child(peds)
	var train := railway.bring(1, -2.0)
	peds.focus = railway.place(3, 70.0)
	railway.focus = peds.focus
	for k in 40:
		railway.step(DT)
	while not railway.station.is_there:
		railway.step(DT)
		await t.process_frame
	peds.prefill()
	var inside := 0
	for i in peds.state.size():
		if peds.state[i] == PedestrianManager.WALKING and peds._goal[i] >= RailwayGround.first_point:
			inside += 1
	t.check(inside > 60, "%d people are in the station" % inside)
	var out := {}
	var inside_door := {}
	var took := 0
	var early := 0
	var sunk := 0.0
	var late := 0
	for tick in 60 * 110:
		if tick == 60 * 50:
			railway.bring(1, train.stay - 62.0)            # the last minute before it leaves
		railway.step(DT)
		peds._tick(DT)
		for i in peds.state.size():
			if inside_door.has(i) and peds._train[i] != ParisPeds.GETS_IN:
				inside_door.erase(i)
				took += 1
			if peds.state[i] != PedestrianManager.WALKING or peds._train[i] != ParisPeds.ON_FOOT and int(RailwayGround.train_doors[peds._door[i]]) != 1:
				continue                  # or at the door of another train
			if peds._train[i] == ParisPeds.GETS_OUT:
				out[i] = 1
			elif peds._train[i] == ParisPeds.GETS_IN:
				inside_door[i] = true
				early += 1 if tick < 60 * 50 else 0
				late += 1 if train.open < 1.0 else 0
			elif tick % 20 == 0 and peds._goal[i] >= RailwayGround.first_point and peds._came[i] >= RailwayGround.first_point:
				sunk = maxf(sunk, absf(peds.pos[i].y - City.ground_height(peds.pos[i].x, peds.pos[i].z)))
	t.check(out.size() > 40 and took > 5 and early == 0 and late == 0 and inside_door.is_empty(), "%d get out of the train, and %d get in before it leaves, all in time (%d too early, %d too late)" % [out.size(), took, early, late])
	t.check(sunk < 0.3, "they walk on the floor (%.2f m off at most)" % sunk)
	peds.queue_free()


## Whoever stands on the track of a train that comes in is not in it afterwards, but on the platform or beside it. One who waits at the edge stays there.
static func _aside(t: SceneTree, railway: Railway) -> void:
	for body in railway._bodies:
		body.collision_layer = Layers.WORLD
	var deep := []
	var up := 0
	var below := 0
	for case: Array in [[0, 40.0, 0.1], [1, 90.0, -0.6], [2, 150.0, 0.9], [0, 120.0, 1.9], [1, 2.5, 0.0]]:
		var platform: int = case[0]
		var way := platform * 2 + 1
		var here := railway.place(way, case[1])
		var right := (railway.place(way, case[1] + 2.0) - here).normalized().cross(Vector3.UP).normalized() * railway.door_side(platform)
		var player := Ride._somebody(t, here + right * case[2] + Vector3.UP * (0.6 if case[2] > 1.5 else 0.3))
		await t.frames(30)
		railway.player = player
		railway.focus = player.global_position
		var train := railway.bring(platform, -24.0)
		t.check(train != null, "a train comes in at platform %s, %.0f m before the buffers" % [railway.names[platform], train.s])
		var worst := 0.0
		for tick in 60 * 27:
			railway.focus = player.global_position
			railway.step(DT)
			for i in Railway.CARS:
				var q := train.places[i].affine_inverse() * player.global_position
				var size := Railway._size_of(int(Railway.cars[i].x))
				if absf(q.z + size.y) < size.x * 0.5 - 0.5 and q.y > -0.9 and q.y < 3.0:
					worst = maxf(worst, Railway.WIDE * 0.5 - absf(q.x))
			await t.physics_frame
		if worst > 0.1:
			deep.append("%s at %.0f m: %.2f m" % [railway.names[platform], case[1], worst])
		var high := player.global_position.y - here.y
		up += 1 if high > 0.45 else 0
		below += 1 if high < -1.5 else 0
		railway.player = null
		player.queue_free()
	t.check(deep.is_empty() and below == 0, "a train that comes in pushes everybody aside %s" % [deep])
	t.check(up >= 3, "%d of 5 stand on a platform afterwards" % up)
