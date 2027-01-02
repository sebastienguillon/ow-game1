extends RefCounted
## The checks of the trains, for the group "trains" of test_all.gd (`t`): the timetable, the room they have, how they come and go, and what one hears.

const CAR_HALF := 1.17                    ## A little less than the body, which leans on nothing.
const CAR_HIGH := 3.42


static func run(t: SceneTree) -> void:
	var map := ParisMap.open()
	City.paris = map
	for line in map.rails:
		_timetable(t, line)
		if line.open_air.is_empty():
			t.check(line.mouths.is_empty() and line.dug.is_empty(), "line %s lies below the ground from end to end" % line.name)
			continue
		await _way(t, line)
		await _cuttings(t, line, map)
		await _mouths(t, line)
	_paths(t, map)
	for line in map.rails:
		_hours(t, line)
	await _trains(t, "6", "Dupleix", 12)
	await _trains(t, "2", "Stalingrad", 5)
	await _trains(t, "5", "Quai de la Rapée", 5)
	await _trains(t, "8", "the Marne", 1)
	await _trains(t, "1", "Bastille", 2)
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
	for way in line.rides.size():
		var missed := []
		train.direction = way % 2
		train.route = way / 2
		var stops := 0
		for i in line.stations.size():
			if not line.stops_at(way, i):
				continue
			stops += 1
			var stop := line.stop(way, i)
			var m := (stop.x + stop.y) * 0.5
			if absf(line.where(way, m) - line.station_at[i]) > 0.3 or line.speed(way, m) > 0.02 or stop.y - stop.x < 12.0 or line.next_station(way, m) != i:
				missed.append(line.stations[i])
		t.check(missed.is_empty() and (stops == line.stations.size() or line.has_ring() and way == 1 or line.parts() and stops > 18 or line.eye > 0.0 and stops > 17), "line %s: a train stops at all %d stations, way %d %s" % [line.name, stops, way, missed])
		var s := line.counted(line.where(way, 0.0), way == 1)
		var v := line.speed(way, 0.0)
		var time := 0.0
		while time < line.rides[way] - 0.25:
			time += 0.25
			var now := line.counted(line.where(way, time), way == 1)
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
	if line.has_ring():
		# From one direction to the other it is the same place and the same speed.
		var from := line.at(line.where(0, line.rides[0]), line.track(0))
		var to := line.at(line.where(1, 0.0), line.track(1))
		var apart := 0.0
		for k in 100:
			var s := line.end + k
			apart = maxf(apart, line.at(s, line.track(0)).distance_to(line.at(line.mirror(s), line.track(1))))
		t.check(from.distance_to(to) < 0.05 and absf(line.speed(0, line.rides[0]) - line.speed(1, 0.0)) < 0.05 and apart < 0.03,
			"it comes back from its ring onto the other track without a jump (%.3f m, %.3f m along the way)" % [from.distance_to(to), apart])
	if line.eye > 0.0:
		# The way back begins and ends on the tracks of the line, and a whole train fits there at both ends.
		var apart := 0.0
		for k in int(RailLine.TAIL):
			apart = maxf(apart, line.at(line.limb.x + k, 0.0).distance_to(line.at(line.real(line.limb.x + k), 0.0)))
			apart = maxf(apart, line.at(line.limb_end + k, 0.0).distance_to(line.at(line.real(line.limb_end + k), 0.0)))
		var between := INF
		for k in range(0, int(line.limb_end - line.limb.x - RailLine.TAIL), 10):
			var p := line.at(line.limb.x + RailLine.TAIL + k, 0.0)
			if k > 150 and line.limb_end - line.limb.x - RailLine.TAIL - k > 150.0:
				for q in range(int(line.fork), int(line.eye), 10):
					between = minf(between, Vector2(p.x, p.z).distance_to(Vector2(line.at(q, 0.0).x, line.at(q, 0.0).z)))
		var one_way := 0
		for i in line.stations.size():
			one_way += int(line.stops_at(0, i) != line.stops_at(1, i))
		t.check(apart < 0.03 and between > 8.0 and one_way == 6, "line %s: each direction has a tunnel of its own, which leaves the other and comes back to it without a step (%.3f m off; they stay %.0f m apart), and %d stations have trains one way only" % [line.name, apart, between, one_way])
	if line.parts():
		# The limb begins on the tracks before the fork, and a whole train fits there. Both ways take the same time, or two trains would meet on their way back.
		var apart := 0.0
		for k in int(RailLine.TAIL):
			apart = maxf(apart, line.at(line.limb.x + k, 0.0).distance_to(line.at(line.limb.x + k - line.limb.y, 0.0)))
		var over := line.fork - RailLine.GOES_OVER
		t.check(apart < 0.03 and absf(line.limb.x - line.limb.y - line.fork + RailLine.TAIL) < 0.1 and over - line.train_long * 0.5 > line.fork - RailLine.TAIL and over + line.train_long * 0.5 < line.fork, "line %s parts, and its limb begins on the tracks before the fork (%.3f m off)" % [line.name, apart])
		t.check(absf(line.begin(3) + line.rides[3] + line.turn - line.whole) < 0.01 and line.wait >= 0.0, "both ways take %.0f minutes, with a wait of %.0f s behind the nearer end" % [line.whole / 60.0, line.wait])
		var ways := PackedStringArray()
		for every: int in [1, 2, 4]:
			var one := 0
			for k in range(0, line.slots, every):
				one += line.route_of(k)
			ways.append("%d of %d" % [one, line.slots / every])
			t.check(one * every * 2 == line.slots, "%s trains go to %s" % [ways[-1], line.goes_to(2)])
	var whole := line.whole
	var near := INF
	for phase in 40:
		var at: Array[PackedFloat32Array] = [PackedFloat32Array(), PackedFloat32Array(), PackedFloat32Array(), PackedFloat32Array()]
		for k in line.slots:
			var time := fposmod((phase / 40.0 + k) * whole / line.slots, whole)
			var route := 2 * line.route_of(k)
			var way := route + (0 if time < line.begin(route + 1) else 1)
			time -= line.begin(way)
			if time >= line.rides[way]:
				continue
			if line.parts():
				# Behind the fork each way counts for itself.
				var s := line.counted(line.where(way, time))
				at[way].append(s)
				if s < line.fork:
					at[way ^ 2].append(s)
			else:
				# On a line with a ring they all follow each other.
				at[0 if line.has_ring() else way].append(line.mirror(line.where(way, time)) if way == 1 and line.has_ring() else line.counted(line.where(way, time), way == 1))
		for way in 4:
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
	_on_the_map(keys)
	var body := StaticBody3D.new()
	var heavy := 0
	var houses := []
	for key: Vector2i in keys:
		var d := ParisMap.read_chunk(key)
		if d.is_empty():
			continue
		houses.append_array(_houses(line, d["walls"], Vector3(key.x, 0.0, key.y) * City.CHUNK))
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
	var long := 0.0
	for room in line.open_air:
		long += room.y - room.x
		var s := room.x + (3.5 if line.edge > 0.0 else 1.5)      # the map ends 2.5 m behind its edge
		while s < room.y - 1.5:
			steps += 1
			for off: float in [-line.apart, line.apart]:
				var p := line.at(s, off)
				var ahead := (line.at(s + 1.0, off) - line.at(s - 1.0, off)).normalized()
				car.transform = Transform3D(Basis.looking_at(ahead), p + Vector3.UP * (0.45 + box.size.y * 0.5))
				if not space.intersect_shape(car, 1).is_empty():
					blocked.append(roundi(s))
				# On both treads, or both rails.
				var tread := RailBed.TREAD if line.on_tyres else RailBed.RAIL
				for side: float in [-tread, tread]:
					var q := line.at(s, off + side)
					ray.from = q + Vector3.UP * 0.4
					ray.to = q + Vector3.DOWN * 0.4
					var hit := space.intersect_ray(ray)
					if hit.is_empty() or absf(hit.position.y - q.y - Trains.TREAD) > 0.03:
						bare.append(roundi(s))
			s += 2.0
	t.check(long > (150.0 if line.name == "1" else 350.0) and steps > long * 0.47 and blocked.is_empty(), "nothing stands in the way of the trains of line %s, looked at %d places in %d chunks %s" % [line.name, steps, keys.size(), blocked.slice(0, 20)])
	t.check(houses.is_empty(), "nor is there the wall of a house %s" % [houses.slice(0, 12)])
	t.check(bare.is_empty(), "their wheels run on the tracks everywhere %s" % [bare.slice(0, 20)])
	# Bel-Air lies in one chunk with 200 m of its trench, where there is little else: 20,000 triangles with the houses. 900 of them are the lozenges and posts of its wall.
	# Of line 2 it is the truss bridge over the tracks of the Gare du Nord, with La Chapelle beside it.
	t.check(heavy < 14000, "the tracks and stations add %d triangles to a chunk, at most" % heavy)
	body.queue_free()


## Without the chunks that are not there: line 13 comes from behind the edge of the map.
static func _on_the_map(keys: Dictionary) -> void:
	for key: Vector2i in keys.keys():
		if not City.paris.has_chunk(key):
			keys.erase(key)


## Walls of houses that stand on the viaduct. The game draws them apart from the triangles of a chunk.
static func _houses(line: RailLine, walls: PackedFloat32Array, origin: Vector3) -> Array:
	var points := PackedVector3Array()
	for i in range(0, walls.size(), ParisFacades.WALL):
		for k in 5:
			points.append(Vector3(walls[i], walls[i + 1], walls[i + 2]).lerp(Vector3(walls[i + 3], walls[i + 4], walls[i + 5]), k * 0.25))
	var close := _close_to(line, points, origin)
	var out := []
	for i in points.size():
		if close[i] == 1:
			for room in line.open_air:
				var near := _nearest(line, points[i] + origin, room)
				if RailCut.light(line, near.x) < 1.0 and points[i].y > line.at(near.x, 0.0).y + 4.3:
					continue               # on the slab over a tunnel
				# Below a viaduct none may stand under the stations either, whose platforms reach further out than its deck.
				var station := Array(range(line.stations.size())).any(func(k: int) -> bool: return line.station_open[k] == 1 and absf(line.station_at[k] - near.x) < 60.0)
				if near.y < ((8.0 if station else 4.6) if points[i].y < line.at(near.x, 0.0).y - 3.0 else 3.4):
					out.append("%.0f" % near.x)
	return out


## Where a place lies beside a piece of the line in the open air: (m along it, how far off). A step of 8 m is close enough to begin with.
static func _nearest(line: RailLine, p: Vector3, room: Vector2) -> Vector2:
	var best := Vector2(0.0, INF)
	for step: float in [24.0, 4.0, 0.5]:
		var from := room.x if best.y == INF else maxf(best.x - step * 6.0, room.x)
		var to := room.y if best.y == INF else minf(best.x + step * 6.0, room.y)
		best.y = INF
		var s := from
		while s <= to:
			var c := line.at(s, 0.0)
			var off := Vector2(c.x - p.x, c.z - p.z).length()
			if off < best.y:
				best = Vector2(s, off)
			s += step
	return best


## Whoever climbs down into a cutting has a floor below their feet everywhere, and at its open end a way out along the track without a step too high.
static func _cuttings(t: SceneTree, line: RailLine, map: ParisMap) -> void:
	var keys := {}
	for row in line.dug:
		for s in range(int(row.x) - 60, int(row.y) + 60, 10):
			for off: float in [-12.0, 12.0]:
				keys[City.chunk_of(line.at(s, off))] = true
	_on_the_map(keys)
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
		var s := maxf(row.x - 7.87, line.edge + 3.13 if line.edge > 0.0 else 0.0)
		# Where a slab covers the end of it, that is a tunnel already, and further in the floor is RailTunnel's.
		while s < row.y + (8.0 if RailCut.light(line, row.y) == 1.0 else 0.0):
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
	t.check(not line.mouths.is_empty() and shut.is_empty(), "one walks out of each of the cuttings along the track (%d mouths) %s" % [line.mouths.size(), shut])
	_walkers(t, line, map, space)
	body.queue_free()
	await t.frames(1)


## The openings of the tunnels have no holes, for the eye or for the feet, and nothing of the map stands or hangs in them (a wall did at Passy; those of houses are looked for in every chunk, by `hanging` in the group paris_map).
static func _mouths(t: SceneTree, line: RailLine) -> void:
	var space: PhysicsDirectSpaceState3D = t.world.get_world_3d().direct_space_state
	var open := []
	var full := []
	var bare := []
	var looked := 0
	for m in line.mouths:
		# What one sees of it, and what one runs into: two bodies, each in a layer of its own.
		var box := AABB(line.at(m.x - m.y * 7.0, 0.0), Vector3.ZERO)
		for deep: float in [0.0, m.z * 0.5, m.z]:
			box = box.expand(line.at(m.x + m.y * deep, 0.0))
		box = box.grow(12.0)
		var seen := PackedVector3Array()
		var solid := PackedVector3Array()
		for x in range(floori(box.position.x / City.CHUNK), floori(box.end.x / City.CHUNK) + 1):
			for z in range(floori(box.position.z / City.CHUNK), floori(box.end.z / City.CHUNK) + 1):
				if not City.paris.has_chunk(Vector2i(x, z)):
					continue
				var d := ParisMap.read_chunk(Vector2i(x, z))
				RingRoof.stand_in(Vector2i(x, z), d)
				RailBed.stand_in(Vector2i(x, z), d)
				var origin := Vector3(x, 0.0, z) * City.CHUNK
				var v: PackedVector3Array = d["v"]
				var index: PackedInt32Array = d["i"]
				for i in range(0, index.size(), 3):
					_keep(seen, box, v[index[i]] + origin, v[index[i + 1]] + origin, v[index[i + 2]] + origin)
				for i in range(0, int(d["ground"]) * 3, 3):
					_keep(solid, box, v[index[i]] + origin, v[index[i + 1]] + origin, v[index[i + 2]] + origin)
				var hit: PackedVector3Array = d["hit"]
				for i in range(0, hit.size(), 3):
					_keep(solid, box, hit[i] + origin, hit[i + 1] + origin, hit[i + 2] + origin)
		var bodies: Array[StaticBody3D] = []
		for k in 2:
			var body := StaticBody3D.new()
			body.collision_layer = 1 << (20 + k)
			var shape := ConcavePolygonShape3D.new()
			shape.set_faces([seen, solid][k])
			var cs := CollisionShape3D.new()
			cs.shape = shape
			body.add_child(cs)
			t.world.add_child(body)
			bodies.append(body)
		await t.frames(2)
		var ask := func(from: Vector3, to: Vector3, what: int) -> Variant:
			var ray := PhysicsRayQueryParameters3D.create(from, to, 1 << (20 + what))
			ray.hit_back_faces = false
			var found := space.intersect_ray(ray)
			return null if found.is_empty() else found.position
		var platforms := PassyStation.has_mouth(line, m)
		var half := RailCut.half_at(line, m.x + m.y * 2.0)
		# How high the ceiling is above the rails at a place across.
		var ceiling := func(off: float) -> float:
			return RailCut.CEILING if platforms else RailCut.SPRING + RailCut.RISE * sqrt(maxf(1.0 - pow(off / (half + 0.05), 2.0), 0.0))
		var deep := 0.31                       # never right on the seams
		while deep < m.z - 0.2:
			var s := m.x + m.y * deep
			var middle := line.at(s, 0.0)
			var left := (line.at(s, 1.0) - middle).normalized()
			var eye := middle + left * 0.07 + Vector3.UP * 1.9
			for k in 32:
				var angle := (k + 0.5) / 32.0 * TAU
				var found: Variant = ask.call(eye, eye + (left * cos(angle) + Vector3.UP * sin(angle)) * 14.0, 0)
				looked += 1
				if found == null:
					open.append("%.1f, %d°" % [s, rad_to_deg(angle)])
					continue
				var off: float = (found - middle).dot(left)
				var up: float = found.y - middle.y
				if absf(off) > half + 0.08 or up > ceiling.call(off) + 0.08 or up < -0.7:
					open.append("%.1f, %d° (%+.1f, %.1f up)" % [s, rad_to_deg(angle), off, up])
				elif up > 1.2 and up < ceiling.call(off) - 0.3 and absf(off) < (2.9 if platforms else half - 0.3):
					full.append("%.1f %+.1f, %.1f up" % [s, off, up])
			var across := -half + 0.12
			while across < half - 0.1:
				var p := middle + left * across
				var found: Variant = ask.call(p + Vector3.UP * 1.6, p + Vector3.DOWN * 3.0, 1)
				if found == null or found.y < middle.y - 0.6 or found.y > middle.y + 1.2:
					bare.append("%.1f %+.1f" % [s, across])
				across += 0.43
			for side: float in [-1.0, 1.0]:
				for up: float in [1.3, 2.3]:
					var found: Variant = ask.call(middle + Vector3.UP * up, middle + Vector3.UP * up + left * side * 14.0, 1)
					if found == null or absf((found - middle).dot(left)) > half + 0.08:
						bare.append("the side at %.1f %+.0f, %.1f up" % [s, side, up])
			deep += 0.83
		# The wall around the opening, as one sees it from before it.
		var front := line.at(m.x, 0.0)
		var beside := (line.at(m.x, 1.0) - front).normalized()
		var eyes := line.at(m.x - m.y * 5.0, 0.07) + Vector3.UP * 1.9
		var behind := line.at(m.x + m.y * 0.9, 0.0) - front
		var wide := (line.dug_at(m.x - m.y * 1.0) if line.dug_at(m.x - m.y * 1.0) > 0.0 else RailStation.INSIDE) - 0.1
		var off := -wide
		while off < wide:
			var up := 0.11
			while up < m.w - 0.1:
				if absf(off) > half + 0.1 or up > ceiling.call(off) + 0.1:
					looked += 1
					if ask.call(eyes, front + behind + beside * off + Vector3.UP * up, 0) == null:
						open.append("the front at %.0f, %+.1f, %.1f up" % [m.x, off, up])
				up += 0.37
			off += 0.37
		for body in bodies:
			body.queue_free()
		await t.frames(1)
	t.check(looked > 500 * line.mouths.size() and open.is_empty(), "the mouths of line %s have no holes (%d of %d looks went through: %s)" % [line.name, open.size(), looked, open.slice(0, 10)])
	t.check(full.is_empty(), "nothing stands or hangs in them (%d: %s)" % [full.size(), full.slice(0, 10)])
	t.check(bare.is_empty(), "and there is a floor and a wall on both sides all the way in (%d: %s)" % [bare.size(), bare.slice(0, 10)])


static func _keep(to: PackedVector3Array, box: AABB, a: Vector3, b: Vector3, c: Vector3) -> void:
	if AABB(a, Vector3.ZERO).expand(b).expand(c).intersects(box.grow(0.01)):
		to.append(a)
		to.append(b)
		to.append(c)


## Where the tunnels lie, in squares of 8 m: the number of a line and the place along it, one after the other, and the height of the highest ceiling there in the first place.
static func tunnels(map: ParisMap) -> Dictionary:
	var out := {}
	for k in map.rails.size():
		var line := map.rails[k]
		for piece in line.pieces(0.0, line.length, 3.0):
			var s := (piece.x + piece.y) * 0.5
			if line.is_open(s) or RailCut.light(line, s) == 1.0 and RailTunnel.darkness(line, s) == 0.0:
				continue
			var p := line.at(s, 0.0)
			var high := p.y + (UnderStation.CROWN if Array(range(line.stations.size())).any(func(i: int) -> bool: return line.station_open[i] != 1 and absf(line.station_at[i] - s) < line.half) else RailCut.SPRING + RailCut.RISE)
			for x in range(floori((p.x - 8.0) / 8.0), floori((p.x + 8.0) / 8.0) + 1):
				for z in range(floori((p.z - 8.0) / 8.0), floori((p.z + 8.0) / 8.0) + 1):
					var row: PackedFloat32Array = out.get(Vector2i(x, z), PackedFloat32Array([-INF]))
					row[0] = maxf(row[0], high)
					row.append(k)
					row.append(s)
					out[Vector2i(x, z)] = row
	return out


## The fronts of houses in a chunk that hang through the ceiling of a tunnel. A house on a slope has its floor at the height of the lowest street beside it, and on the upper side its front goes on down to there.
static func hanging(map: ParisMap, key: Vector2i, d: Dictionary, below: Dictionary) -> Array:
	var out := []
	var walls: PackedFloat32Array = d["walls"]
	var homes: PackedFloat32Array = d["homes"]
	var origin := Vector3(key.x, 0.0, key.y) * City.CHUNK
	for i in range(0, walls.size(), ParisFacades.WALL):
		var ground := minf(walls[i + 1], walls[i + 4])
		var foot := minf(ground, homes[int(walls[i + 7]) * ParisFacades.HOME]) - ParisFacades.FOUNDATION
		var a := Vector3(walls[i], foot, walls[i + 2]) + origin
		var b := Vector3(walls[i + 3], foot, walls[i + 5]) + origin
		var steps := ceili(a.distance_to(b)) + 1
		for n in steps + 1:
			var p := a.lerp(b, float(n) / steps)
			var row: PackedFloat32Array = below.get(Vector2i(floori(p.x / 8.0), floori(p.z / 8.0)), PackedFloat32Array())
			if row.is_empty() or row[0] < foot:
				continue
			var best := INF
			var at := 0
			for j in range(1, row.size(), 2):
				var c := map.rails[int(row[j])].at(row[j + 1], 0.0)
				var away := Vector2(c.x - p.x, c.z - p.z).length() + (0.0 if c.y + UnderStation.CROWN > foot else 100.0)
				if away < best:
					best = away
					at = j
			var line := map.rails[int(row[at])]
			var on := line.beside(p, row[at + 1])
			var rail := line.at(on.x, 0.0).y
			var station := Array(range(line.stations.size())).any(func(k: int) -> bool: return line.station_open[k] != 1 and absf(line.station_at[k] - on.x) < line.half)
			var half := RailTunnel.FAR if station else RailCut.half_at(line, on.x)
			var spring := UnderStation.SPRING if station else RailCut.SPRING
			var rise := UnderStation.CROWN - UnderStation.SPRING if station else RailCut.RISE
			# A house whose lowest corner stands hardly higher than the vault may reach a hand's breadth into it, or one would look in below its wall from the street.
			if absf(on.y) > half - 0.1 or foot > rail + spring + rise * sqrt(1.0 - pow(on.y / maxf(half, absf(on.y)), 2.0)) - 0.2 or ground < rail + 3.0:
				continue
			out.append("line %s at %.0f %+.1f, %.1f above the rails (wall %d of %s)" % [line.name, on.x, on.y, foot - rail, i / ParisFacades.WALL, key])
			break
	return out


## Nobody walks beside the tracks in a cutting or where they come up out of it, and whoever passes it above has ground below their feet. The survey has footpaths on the floor of three of them.
static func _walkers(t: SceneTree, line: RailLine, map: ParisMap, space: PhysicsDirectSpaceState3D) -> void:
	var on_tracks := []
	var in_air := []
	var looked := 0
	var seen := {}
	for row in line.dug:
		# On line 2 the nearest footpath crosses 6.7 m beyond the tunnel mouth.
		# Keep the shorter reach at open ends, where a path can run beside the viaduct.
		var first := row.x - 6.0
		var last := row.y + 6.0
		for m in line.mouths:
			if m.y < 0 and absf(m.x - row.x) < 0.1:
				first = row.x - 8.0
			if m.y > 0 and absf(m.x - row.y) < 0.1:
				last = row.y + 8.0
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
					if absf(on.y) > 11.0 or on.x < first or on.x > last:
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
	t.check(looked > 10 and on_tracks.is_empty(), "nobody walks beside the tracks in a cutting (%d places looked at, %d footpaths: %s)" % [looked, on_tracks.size(), on_tracks.slice(0, 8)])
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


static func _hours(t: SceneTree, line: RailLine) -> void:
	var running := func(hour: float) -> int:
		var n := 0
		for k in line.slots:
			n += int(Trains._runs(k, Trains.share(hour)))
		return n
	t.check(running.call(3.0) == 0 and running.call(8.0) == line.slots and running.call(12.0) == line.slots / 2 and running.call(23.0) == line.slots / 4 and running.call(0.5) > 0,
		"no train of line %s runs at 3, %d at 8, %d at noon, %d at 23 h" % [line.name, running.call(8.0), running.call(12.0), running.call(23.0)])


## The trains of a line themselves, for some minutes around a station: where they appear, how they lie on the track, and their sounds. least: so many are above ground at once in the rush hour.
static func _trains(t: SceneTree, name: String, where: String, least: int) -> void:
	var trains := Trains.new()
	trains.set_physics_process(false)
	t.world.add_child(trains)
	var line: RailLine = trains.lines.filter(func(l: RailLine) -> bool: return l.name == name)[0]
	var mine := trains.trains.filter(func(train: Trains.Train) -> bool: return train.line == line)
	var sets: Array[Array] = mine[0].stock.sets
	for kind: int in 2:
		var near: int = sets[kind * 4][0].node.multimesh.mesh.surface_get_array_index_len(0) / 3
		var far: int = sets[kind * 4 + 1][0].node.multimesh.mesh.surface_get_array_index_len(0) / 3
		var tiny: int = sets[kind * 4 + 2][0].node.multimesh.mesh.surface_get_array_index_len(0) / 3
		# The white cars have dark frames around their windows, which one sees from afar.
		t.check(near < 25000 and far < 2400 and tiny < 680, "a car of the %s %s cab has %d, %d and %d triangles" % [line.train, "with a" if kind == 0 else "without a", near, far, tiny])
	Sound.prepare()
	var camera := Camera3D.new()
	t.world.add_child(camera)
	var station := line.stations.find(where)
	# Or the middle of the way in the open air, where there is no station.
	camera.global_position = line.at(line.station_at[station] if station >= 0 else (line.open_air[0].x + line.open_air[0].y) * 0.5, 12.0) + Vector3.DOWN * 4.0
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
		for train: Trains.Train in mine:
			if not train.in_service or train.piece < 0:
				before.erase(train.id)
				continue
			out += 1
			var way := 1.0 if train.direction == 0 else -1.0
			var old: PackedInt32Array = before.get(train.id, PackedInt32Array([3, 3, 3, 3, 3, 3, 3, 3]))
			var room := line.open_air[train.piece]
			for c in line.cars:
				var s := train.s + line.middles[c] * way
				# In the mouth of a tunnel it does. A train behind the camera is asked in every eighth tick only.
				if (train.version[c] == 3) != (old[c] == 3) and tick > 60 and train.distance < Trains.SEEN - 200.0 and minf(absf(s - room.x), absf(s - room.y)) > 7.6 + train.speed * 11.0 / 60.0:
					popped.append("%.0f" % s)
				if train.version[c] == 0:
					seen += 1
					var place: Transform3D = sets[line.models[c] * 4][0].place_of(train.id + c)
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
	# With its bogies on the track, the middle of a car lies inside a bend, by 0.29 m in the narrowest one of line 5 (43 m, before the Quai de la Rapée) and by 0.38 m behind the Bastille on line 1 (33 m).
	t.check(seen > 100 and askew < (0.4 if name == "1" else 0.33), "the cars lie on their track (%.2f m beside it in the bends, %d looked at)" % [askew, seen])
	t.check(most >= least and most <= line.slots * 0.65, "in the rush hour up to %d trains of line %s are above ground" % [most, name])
	# At the Bastille all trains creep: a narrow bend lies right at each end.
	t.check(heard.size() >= 3 and loudest > (-8.0 if name == "1" else -6.0) and (quietest < -60.0 or station < 0), "%d trains are heard, up to %.0f dB, and those that stand are silent" % [heard.size(), loudest])
	var played := trains.sounds.played
	t.check(station < 0 or played.has("metro_air") and played.has("metro_buzzer") and played.has("metro_shut"), "air, buzzer and doors sound in the station")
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
