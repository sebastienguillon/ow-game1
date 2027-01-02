extends RefCounted
## The checks of the stations below the ground, for the groups "under" (line 6) and "under_2" of test_all.gd (`t`): one gets from every stairs in the street to every platform and back, nobody falls out of a corridor or is locked in,
## no wall has a gap that one looks through, and the game knows at every step where one is.

const DT := 1.0 / 60.0


class Walker:
	var player: Player
	var title := ""
	var points := PackedVector3Array()
	var next := 0
	var since := 0.0
	var limit := 20.0                      # so long they may take to the next point (s)
	var rig: CameraRig                    # some have a camera behind them that turns about
	var given_up := false


static func run(t: SceneTree, name: String) -> void:
	var map := ParisMap.open()
	City.paris = map
	var trains := Trains.new()
	trains.set_physics_process(false)
	t.world.add_child(trains)
	var line := RailLine.named(trains.lines, name)
	var shut := PackedStringArray()
	for i in line.stations.size():
		if line.station_open[i] == 0:
			shut.append(line.stations[i])
	t.check(shut.is_empty(), "every station of line %s is open (%d below the ground)%s" % [name, UnderStation.all(line).size(), "" if shut.is_empty() else ": shut are " + ", ".join(shut)])
	var crossed := crossings(line)
	t.check(crossed.is_empty(), "no corridor or hall runs through another, the tunnel, or the stairs of another, and all lie below the street %s" % [crossed.slice(0, 12)])
	crossed = clashes(line)
	t.check(crossed.is_empty(), "nothing that the city has below the street stands in them %s" % [crossed.slice(0, 12)])
	for one in line.stairs:
		t.check(_from_behind(one) == 0, "one sees the stairs that the map lacks from their front, all of them (%d of %d triangles the wrong way round)" % [_from_behind(one), one._v.size() / 3])
	_gaps(t, line)
	await t.physics_frame                  # those bodies are gone
	var street := await _street(t, line)
	var tunnel := trains.tunnel
	# With all that one gets to from there on foot, as in the game (Layout.beyond): somebody ran from line 8 through the hall of line 3 into the corridor to line 7, and fell, because this test had not built it.
	for p in tunnel._pieces:
		if p.station >= 0 and p.line.station_open[p.station] == 2 and _on_foot(UnderStation.layout(p.line, p.station)).any(func(o: UnderStation.Layout) -> bool: return o.line == line):
			tunnel._finish(p)
	await t.frames(2)
	await _ways(t, line, street.get_meta("things"))
	await _climb(t, line)
	await _wander(t, line)
	await _views(t, line)
	# Now as in the game: it is there around the player only.
	for p in tunnel._pieces:
		if p.node != null:
			p.node.free()
			p.node = null
	await _knows(t, line, trains)
	await _from_train(t, line, trains)
	street.queue_free()
	trains.queue_free()
	await t.frames(3)
	map.close()
	City.paris = null


## How many triangles of such stairs one sees only from the back of their normal: those of one half of every wall did until 2026-12-31, and a grey sheet lay over the steps of Picpus.
static func _from_behind(one: RailStairs) -> int:
	var out := 0
	for i in range(0, one._v.size(), 3):
		if (one._v[i + 1] - one._v[i]).cross(one._v[i + 2] - one._v[i]).dot(one._n[i]) > 0.00001:       # a splinter has no side
			out += 1
	return out


## The ground and all that is solid around the stairs in the street.
static func _street(t: SceneTree, line: RailLine) -> StaticBody3D:
	var keys := {}
	for l: UnderStation.Layout in UnderStation.all(line):
		for k in l.doors.size():
			for q in UnderStation.street(line, l.station, k):
				keys[City.chunk_of(q)] = true
			for x: float in [-3.0, 0.0, l.doors[k].end + 2.5]:
				for z: float in [-3.0, 3.0]:
					keys[City.chunk_of(l.doors[k].top + l.doors[k].down * x + Vector3(l.doors[k].down.z, 0.0, -l.doors[k].down.x) * z)] = true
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
			things.append(Vector3(corner.x + rows[i], corner.y + rows[i + 2], 0.6))           # half a trunk and half a person
		rows = d["things"]
		for i in range(0, rows.size(), ParisDetail.THING):
			var kind: String = ParisDetail.KINDS[int(rows[i])]
			if not kind.begins_with("metro"):
				things.append(Vector3(corner.x + rows[i + 1], corner.y + rows[i + 3], 0.95 if kind in ["morris", "wallace", "kiosk"] else (0.5 if kind in ["nord_sud_bay", "guimard_bay", "metro_rail"] else 0.6)))
		var shape := ConcavePolygonShape3D.new()
		shape.set_faces(faces)
		var cs := CollisionShape3D.new()
		cs.shape = shape
		cs.position = Vector3(key.x, 0.0, key.y) * City.CHUNK
		body.add_child(cs)
	for i in PhoneBooths.count():
		var p := PhoneBooths.place_of(i)
		if keys.has(City.chunk_of(p)):
			things.append(Vector3(p.x, p.z, PhoneModel.HALF + 0.35))
	t.world.add_child(body)
	body.set_meta("things", things)
	await t.frames(2)
	return body


static func _somebody(t: SceneTree, at: Vector3) -> Player:
	var player := Player.new()
	t.world.add_child(player)
	player.collision_layer = 0             # they walk through each other
	player.teleport(at)
	player.guide_speed = player.run_speed
	return player


## Whether a way of station `of` begins or ends in room `r` of station `there`.
static func _leads_to(w: UnderStation.Way, of: UnderStation.Layout, there: UnderStation.Layout, r: UnderStation.Room) -> bool:
	return of == there and (w.from[0] == r.title or w.to[0] == r.title) or w.other == there and w.to[1] == r.title


## Where the rooms and corridors of a station come too close to each other, to those of another line there, to a vault or a tunnel, to any stairs in the sidewalk, or to the street above.
static func crossings(line: RailLine) -> PackedStringArray:
	var out := PackedStringArray()
	for l: UnderStation.Layout in UnderStation.all(line):
		var s0 := line.station_at[l.station]
		var those: Array[UnderStation.Layout] = [l]
		for of: Dictionary in UnderStation._layouts.values():
			for m: UnderStation.Layout in of.values():
				if m != l and m.box.grow(45.0).intersects(l.box):
					those.append(m)
		var found := {}
		var stairs: Array[RailLine.Door] = []
		for d in line.doors:
			if absf(d.top.x - l.middle.x) < 200.0 and absf(d.top.z - l.middle.z) < 200.0:
				stairs.append(d)
		var points: Array[Array] = []      # a place, whose it is, whether it is the ceiling, and whether it may touch the rooms at its ends
		for n in l.ways.size():
			var w := l.ways[n]
			var whole := 0.0
			for k in w.path.size() - 1:
				whole += UnderStation._flat(w.path[k], w.path[k + 1])
			var far := 0.0
			for k in w.path.size() - 1:
				var long := UnderStation._flat(w.path[k], w.path[k + 1])
				var way := (w.path[k + 1] - w.path[k]) * Vector3(1.0, 0.0, 1.0) / maxf(long, 0.001)
				for j in ceili(long / 0.5):
					var x := j * 0.5
					var middle := w.path[k].lerp(w.path[k + 1], x / long)
					for z: float in [-1.0, -0.5, 0.0, 0.5, 1.0]:
						var side := middle + Vector3(way.z, 0.0, -way.x) * z * w.half
						var ends := far + x < w.half + 0.5 or far + x > whole - w.half - 0.5
						points.append([side, w, false, ends])
						points.append([side + Vector3.UP * UnderSkin.arch(z * w.half, w.half), w, true, ends])
				far += long
		for r: UnderStation.Room in l.rooms.values():
			for x in 9:
				for z in 9:
					for high in 2:
						points.append([r.at(lerpf(-r.half.x, r.half.x, x / 8.0), r.high * high, lerpf(-r.half.y, r.half.y, z / 8.0)), r, high == 1, false])
		for one in points:
			var p: Vector3 = one[0]
			var what := ""
			var tight := 0.1
			for m in those:
				var at := m.line.station_at[m.station]
				var on := m.line.beside(p, at) if absf(p.x - m.middle.x) < 60.0 and absf(p.z - m.middle.z) < 60.0 else Vector2(INF, 0.0)
				if on.x == INF:
					on = m.line.beside(p, at + signf((p - m.middle).dot(m.line.at(at + 1.0, 0.0) - m.middle)) * 90.0)
				var y := p.y - m.line.at(on.x, 0.0).y
				var whose := "" if m == l else " of line " + m.line.name
				if what != "":
					break
				# `beside` finds nothing that is further away than some 60 m: it gave a place on the platforms for a corridor 125 m from them, in the loop behind the Châtelet.
				var there := m.line.at(on.x, on.y)
				if Vector2(there.x - p.x, there.z - p.z).length() > 3.0:
					on.x = -1e6
				if absf(on.x - at) < m.line.half + tight:
					if absf(on.y) < UnderStation.INSIDE + tight and y > -0.4 and y < UnderStation.vault_at(on.y, UnderStation.crown_of(m.line, m.station)) + 0.2 and not (one[3] and m == l):
						what = "the vault" + whose
				elif absf(on.y) < RailCut.HALF + tight and y > -0.4 and y < RailTunnel._arch(on.y) + 0.08 and absf(on.x - at) < 170.0:
					what = "the tunnel" + whose
				for n in m.ways.size():
					var w := m.ways[n]
					if w == one[1] or what != "" or one[3]:
						continue
					for k in w.path.size() - 1:
						var q := Geometry3D.get_closest_point_to_segment(Vector3(p.x, 0.0, p.z), w.path[k] * Vector3(1.0, 0.0, 1.0), w.path[k + 1] * Vector3(1.0, 0.0, 1.0))
						var off := Vector2(p.x - q.x, p.z - q.z).length()
						if off < w.half + tight:
							var floor := lerpf(w.path[k].y, w.path[k + 1].y, UnderStation._flat(w.path[k], q) / maxf(UnderStation._flat(w.path[k], w.path[k + 1]), 0.001))
							# A room may touch the ways that begin in it.
							if p.y > floor - 0.2 and p.y < floor + UnderSkin.arch(minf(off, w.half), w.half) + 0.15 and not (one[1] is UnderStation.Room and _leads_to(w, m, l, one[1])):
								what = "way %d%s" % [n, whose]
				for r: UnderStation.Room in m.rooms.values():
					var d := p - r.middle
					if r == one[1] or what != "":
						continue
					var its: bool = one[1] is UnderStation.Way and _leads_to(one[1], l, m, r)
					if absf(d.dot(r.ahead)) < r.half.x + tight and absf(d.dot(r.left)) < r.half.y + tight and d.y > -0.2 and d.y < r.high + 0.15 and not (its and one[3]):
						what = "the " + r.title + whose
			for d in stairs:
				var u := (p - d.top).dot(d.down)
				var own: bool = one[1] is UnderStation.Way and one[1].street >= 0 and l.doors[one[1].street] == d
				var shaft := d.floor           # its walls go down to its floor all along, or end below its steps (`open_gates`)
				if l.doors.has(d):
					shaft = maxf(d.floor + (d.top.y - d.floor) * UnderStation.FOOT * (1.0 - u / d.end), d.top.y - 0.51 * u - 0.16)
				if what == "" and not own and u > -0.2 and u < d.end + 0.1 and absf((p - d.top).dot(Vector3(d.down.z, 0.0, -d.down.x))) < d.half + 0.05 and p.y > shaft - (0.03 if l.doors.has(d) else 0.25):
					what = "the stairs at (%.1f, %.1f)" % [d.top.x, d.top.z]
			if what == "" and one[2] and City.paris != null and not (one[1] is UnderStation.Way and one[1].street >= 0 and one[3]) and City.ground_height(p.x, p.z) < p.y + 0.15:
				what = "the street (%.2f m)" % (City.ground_height(p.x, p.z) - p.y)
			if what != "":
				var whose: String = "the " + one[1].title if one[1] is UnderStation.Room else "way %d" % l.ways.find(one[1])
				var key := "%s: %s and %s" % [l.title, whose, what.get_slice(" (", 0)]
				if not found.has(key):
					found[key] = true
					var on := line.beside(p, s0)
					out.append("%s at x %.1f, z %.1f, %.1f above the rails" % ["%s: %s and %s" % [l.title, whose, what], (on.x - s0) * l.way, on.y, p.y - l.middle.y])
	return out


## What the city has below the street, such as the cellar walls of a house, may not stand in a corridor, a hall, or the vault of a station: the chunks and the famous buildings around each of them.
static func clashes(line: RailLine) -> PackedStringArray:
	var out := PackedStringArray()
	var space := PhysicsServer3D.space_create()
	PhysicsServer3D.space_set_active(space, true)
	var state := PhysicsServer3D.space_get_direct_state(space)
	var famous := []                       # box, number
	for k in City.paris.landmarks:
		var d := ParisMap.read("landmark_%d.bin" % k)
		var v: PackedVector3Array = d["v"]
		if v.is_empty():
			continue
		var low := v[0]
		var high := v[0]
		for q in v:
			low = low.min(q)
			high = high.max(q)
		famous.append([AABB(low + d["origin"][0], high - low), k])
	for l: UnderStation.Layout in UnderStation.all(line):
		var pen := UnderStation.pen(line, l.station, Vector3.ZERO)
		var box := l.box
		for x: float in [-line.half, 0.0, line.half]:
			box = box.expand(pen.at(x, 0.0, 0.0)).expand(pen.at(x, 6.0, 8.0)).expand(pen.at(x, 6.0, -8.0))
		var bodies: Array[RID] = []
		var shapes: Array[Shape3D] = []
		var whose := {}
		var lists := []
		var from := City.chunk_of(box.position)
		var to := City.chunk_of(box.end)
		for x in range(from.x, to.x + 1):
			for z in range(from.y, to.y + 1):
				var key := Vector2i(x, z)
				if not City.paris.has_chunk(key):
					continue
				var d := ParisMap.read_chunk(key)
				City.paris.edge.clear(key, d)
				RingRoof.stand_in(key, d)
				RailBed.stand_in(key, d)
				var faces := PackedVector3Array()
				var v: PackedVector3Array = d["v"]
				for i: int in d["i"]:
					faces.append(v[i])
				lists.append(["the chunk %s" % key, faces, Vector3(x, 0.0, z) * City.CHUNK])
				lists.append(["a wall of the chunk %s" % key, d["hit"], Vector3(x, 0.0, z) * City.CHUNK])
		for one: Array in famous:
			if (one[0] as AABB).intersects(box):
				var d := ParisMap.read("landmark_%d.bin" % one[1])
				UnderStation.clear(line, d)
				var faces := PackedVector3Array()
				var v: PackedVector3Array = d["v"]
				for i: int in d["i"]:
					faces.append(v[i])
				lists.append(["landmark_%d" % one[1], faces, d["origin"][0]])
		for one: Array in lists:
			var near := PackedVector3Array()
			var here := box.grow(0.5)
			here.position -= one[2]
			var faces: PackedVector3Array = one[1]
			for i in range(0, faces.size(), 3):
				if AABB(faces[i], Vector3.ZERO).expand(faces[i + 1]).expand(faces[i + 2]).intersects(here):
					near.append_array(PackedVector3Array([faces[i], faces[i + 1], faces[i + 2], faces[i], faces[i + 2], faces[i + 1]]))
			if near.is_empty():
				continue
			var shape := ConcavePolygonShape3D.new()
			shape.set_faces(near)
			var body := PhysicsServer3D.body_create()
			PhysicsServer3D.body_set_mode(body, PhysicsServer3D.BODY_MODE_STATIC)
			PhysicsServer3D.body_add_shape(body, shape.get_rid())
			PhysicsServer3D.body_set_state(body, PhysicsServer3D.BODY_STATE_TRANSFORM, Transform3D(Basis.IDENTITY, one[2]))
			PhysicsServer3D.body_set_space(body, space)
			bodies.append(body)
			shapes.append(shape)
			whose[body] = one[0]
		# Boxes that fill all rooms: middle, half their size, their way along x.
		var boxes := []
		for w in l.ways:
			for k in w.path.size() - 1:
				var a := w.path[k]
				var b := w.path[k + 1]
				var long := UnderStation._flat(a, b)
				var way := (b - a) / maxf(long, 0.001)
				for j in ceili(long / 0.8):
					var x := (j + 0.5) * long / ceili(long / 0.8)
					if w.street >= 0 and k == 0 and x < 1.2:
						continue
					for part: Vector3 in [Vector3(1.0, 0.25, UnderSkin.SPRING), Vector3(0.6, UnderSkin.SPRING, UnderSkin.arch(0.6 * w.half, w.half))]:
						boxes.append([a + way * x + Vector3.UP * (part.y + part.z) * 0.5, Vector3(0.38, (part.z - part.y) * 0.5, w.half * part.x), Vector3(way.x, 0.0, way.z), "way %d" % l.ways.find(w)])
		for r: UnderStation.Room in l.rooms.values():
			boxes.append([r.at(0.0, r.high * 0.5, 0.0), Vector3(r.half.x, r.high * 0.5 - 0.02, r.half.y), r.ahead, "the " + r.title])
		for k in 19:
			var x := (k - 9) * 4.0
			var crown := UnderStation.crown_of(line, l.station)
			for part: Vector3 in [Vector3(UnderStation.INSIDE, 0.0, crown.x), Vector3(5.0, crown.x, UnderStation.vault_at(5.0, crown)), Vector3(2.0, 3.0, UnderStation.vault_at(2.0, crown))]:
				boxes.append([pen.at(x, (part.y + part.z) * 0.5, 0.0), Vector3(1.9, (part.z - part.y) * 0.5, part.x), pen.at(x + 1.0, 0.0, 0.0) - pen.at(x - 1.0, 0.0, 0.0), "the vault"])
		var found := {}
		var q := PhysicsShapeQueryParameters3D.new()
		var shape := BoxShape3D.new()
		q.shape = shape
		for b: Array in boxes:
			shape.size = b[1] * 2.0
			var ahead := ((b[2] as Vector3) * Vector3(1.0, 0.0, 1.0)).normalized()
			q.transform = Transform3D(Basis(ahead, Vector3.UP, ahead.cross(Vector3.UP)), b[0])
			for hit in state.intersect_shape(q, 8):
				var key := "%s: %s and %s" % [l.title, b[3], whose[hit["rid"]]]
				if not found.has(key):
					found[key] = true
					var on := line.beside(b[0], line.station_at[l.station])
					out.append("%s at %s, x %.1f, z %.1f" % [key, (b[0] as Vector3).snapped(Vector3.ONE * 0.1), (on.x - line.station_at[l.station]) * l.way, on.y])
		for body in bodies:
			PhysicsServer3D.free_rid(body)
	PhysicsServer3D.free_rid(space)
	return out


## Seen from both sides.
static func _lid(faces: PackedVector3Array, a: Vector3, b: Vector3, c: Vector3, d: Vector3) -> void:
	faces.append_array(PackedVector3Array([a, b, c, a, c, d, a, c, b, a, d, c]))


## Looks through every wall for places where nothing is: from inside, each ray must end at a face that looks back at it. What one sees counts, not what one runs into.
static func _gaps(t: SceneTree, line: RailLine) -> void:
	var space := PhysicsServer3D.space_create()
	PhysicsServer3D.space_set_active(space, true)
	var state := PhysicsServer3D.space_get_direct_state(space)
	var ray := PhysicsRayQueryParameters3D.new()
	var open := []
	var rays := 0
	var most := Vector2i.ZERO
	var slowest := 0
	var rng := RandomNumberGenerator.new()
	rng.seed = 14
	for l: UnderStation.Layout in UnderStation.all(line):
		var pen := UnderStation.pen(line, l.station, -l.middle)
		var faces := PackedVector3Array()
		# With all stations of other lines that one gets to on foot: one looks into them.
		var those: Array[UnderStation.Layout] = [l]
		var upto := 0
		while upto < those.size():
			for other in those[upto].linked:
				if other not in those:
					those.append(other)
			upto += 1
		for m in those:
			var began := Time.get_ticks_usec()
			var count := Vector2i.ZERO
			for k in 2:
				var skin := UnderSkin.new()
				if k == 0:
					UnderStation.draw_ways(m, l.middle, skin, MeshBuilder.new())
				else:
					UnderStation.draw_platforms(m.line, m.station, l.middle, skin, MeshBuilder.new())
					UnderStation.draw_between(m.line, m.station, l.middle, skin)
				for i in skin.i:
					faces.append(skin.v[i])
				count += Vector2i(skin.i.size() / 3, skin.hits.size() / 3)
			slowest = maxi(slowest, Time.get_ticks_usec() - began)
			most = Vector2i(maxi(most.x, count.x), maxi(most.y, count.y))
			# Lids on what is open on purpose: both tunnels, and the stairs to the street.
			var its := UnderStation.pen(m.line, m.station, -l.middle)
			for end: float in [-1.0, 1.0]:
				var x := end * (m.line.half + 0.02)
				_lid(faces, its.at(x, RailBed.TOP - 0.1, -4.0), its.at(x, RailBed.TOP - 0.1, 4.0), its.at(x, 5.4, 4.0), its.at(x, 5.4, -4.0))
			for d in m.doors:
				# No larger than the gate: a larger one hid a strip of 0.2 m beside it that was open.
				var foot := d.foot() - l.middle
				var left := Vector3(d.down.z, 0.0, -d.down.x) * (d.gate + 0.01)
				_lid(faces, foot - left - Vector3.UP * 0.01, foot + left - Vector3.UP * 0.01, foot + left + Vector3.UP * (UnderStation.GATE_HIGH + 0.01), foot - left + Vector3.UP * (UnderStation.GATE_HIGH + 0.01))
		var shape := ConcavePolygonShape3D.new()
		shape.set_faces(faces)
		var body := PhysicsServer3D.body_create()
		PhysicsServer3D.body_set_mode(body, PhysicsServer3D.BODY_MODE_STATIC)
		PhysicsServer3D.body_add_shape(body, shape.get_rid())
		PhysicsServer3D.body_set_space(body, space)
		var eyes := PackedVector3Array()
		var towards := []                      # and what each of them looks at in particular
		for r: UnderStation.Room in l.rooms.values():
			eyes.append(r.at(0.0, 1.6, 0.3) - l.middle)
			towards.append([])
		for w in l.ways:
			for k in w.path.size():
				var next := w.path[k + 1] if k + 1 < w.path.size() else w.path[k] * 2.0 - w.path[k - 1]
				var way := Vector3(next.x - w.path[k].x, 0.0, next.z - w.path[k].z).normalized()
				var last := w.path[k] - w.path[maxi(k - 1, 0)]
				var before := Vector3(last.x, 0.0, last.z).normalized() if k > 0 else way
				# The rim of each corridor, from both sides: that is where two surfaces meet.
				for back in 2:
					# No further away than the piece is long, or the eye is in the street.
					var off_it := minf(1.2, UnderStation._flat(w.path[k], w.path[k + 1 if back == 1 and k + 1 < w.path.size() else maxi(k - 1, 0)]) - 0.1)
					var eye := w.path[k] - l.middle + Vector3.UP * 1.5 + (way * off_it if back == 1 else -before * off_it)
					var rim := []
					var across := (w.first if k == 0 else (w.last if k == w.path.size() - 1 else Vector3(way.z + before.z, 0.0, -way.x - before.x).normalized())) as Vector3
					var wide: float = w.half / maxf(absf(across.dot(Vector3(way.z, 0.0, -way.x))), 0.35)
					for j in 57:
						var z := lerpf(-0.99, 0.99, j / 56.0)
						for off: float in [-0.012, 0.012]:
							rim.append(w.path[k] - l.middle + across * (z * wide) + Vector3.UP * (UnderSkin.arch(z * w.half, w.half) + off))
							rim.append(w.path[k] - l.middle + across * ((wide + off) * (1.0 if j % 2 == 0 else -1.0)) + Vector3.UP * (0.03 + 1.8 * j / 56.0))
					if k > 0 or back == 1:
						eyes.append(eye)
						towards.append(rim)
		for x: float in [-25.0, 0.0, 30.0]:
			for side: float in [-1.0, 1.0]:
				eyes.append(pen.at(x, UnderStation.LEVEL + 1.6, side * 5.0))
				towards.append([])
		for k in eyes.size():
			var from := eyes[k]
			var ways: Array = towards[k]
			for j in ways.size() + 260:
				var to: Vector3 = from + (ways[j] - from).normalized() * 500.0 if j < ways.size() else from + Vector3(rng.randfn(), rng.randfn(), rng.randfn()).normalized() * 500.0          # the corridor at Saint-Lazare is 220 m long
				ray.from = from
				ray.to = to
				rays += 1
				if state.intersect_ray(ray).is_empty() and open.size() < 40:
					# One that goes right between two triangles finds neither. A gap is what those beside it on all sides go through, too: from half a millimetre on.
					var one := (to - from).normalized()
					var u := one.cross(Vector3.UP if absf(one.y) < 0.9 else Vector3.RIGHT).normalized() * 0.0003
					var missed := 0
					for o: Vector3 in [u, -u, u.cross(one), -u.cross(one)]:
						ray.from = from + o
						ray.to = to + o
						missed += int(state.intersect_ray(ray).is_empty())
					if missed < 4:
						continue
					if OS.has_environment("GAP"):
						for o: Vector3 in [u, -u, u.cross(one), -u.cross(one)]:
							for f: float in [2.0, 5.0, 10.0, 30.0, 100.0, 300.0]:
								ray.from = from + o * f
								ray.to = to + o * f
								var hit := state.intersect_ray(ray)
								print(l.title, " ", o.normalized().snapped(Vector3.ONE * 0.01), " ", 0.3 * f, " mm ", hit.get("position", Vector3.INF), " ", hit.get("normal", Vector3.ZERO), " ", from.distance_to(hit.get("position", Vector3.INF)))
						print("eye ", from, " to ", to)
					var at := line.beside(from + l.middle, line.station_at[l.station])
					open.append("%s from (%.1f, %.1f, %.1f) towards %s, ray %d of %d" % [l.title, (at.x - line.station_at[l.station]) * l.way, from.y, at.y, ((to - from) * 0.002).snapped(Vector3.ONE * 0.01), j, ways.size()])
		PhysicsServer3D.free_rid(body)
	PhysicsServer3D.free_rid(space)
	t.check(open.is_empty(), "no wall below ground has a gap (%d rays) %s" % [rays, open.slice(0, 12)])
	t.check(most.x < 17000 and slowest < 400000, "a station has %d triangles at most, %d for the physics, and takes a worker %.0f ms" % [most.x, most.y, slowest * 0.001])


## The ways through the corridors of this line to the platforms of others: [what it is called, the way from platform to platform, the station it leads to].
static func _changes(line: RailLine) -> Array[Array]:
	var out: Array[Array] = []
	for l: UnderStation.Layout in UnderStation.all(line):
		for w in l.ways:
			if w.other == null:
				continue
			for side in UnderStation.in_use(line, l.station):
				for there in UnderStation.in_use(w.other.line, w.other.station):
					var path := UnderStation.change(l, side, w.other, there)
					if not path.is_empty():
						# From the middle of one platform to that of the other, along the bends of both.
						var from := PackedVector3Array([line.at(line.station_at[l.station], side * 5.2) + Vector3.UP * UnderStation.LEVEL])
						Passengers.walk_along(line, l.station, from, path[0])
						from.append_array(path.slice(1))
						path = from
						Passengers.walk_along(w.other.line, w.other.station, path, w.other.line.at(w.other.line.station_at[w.other.station], there * 5.2) + Vector3.UP * UnderStation.LEVEL)
					out.append(["%s %+d to line %s %+d" % [l.title, side, w.other.line.name, there], path, w.other])
	return out


## Somebody runs down every way, and somebody else up.
static func _ways(t: SceneTree, line: RailLine, things: PackedVector3Array) -> void:
	var all: Array[Walker] = []
	var close := []
	var fades := []
	for l: UnderStation.Layout in UnderStation.all(line):
		for k in l.doors.size():
			var ahead := UnderStation.street(line, l.station, k)
			var entrance := "%s %s %d" % [line.name, l.title, k]
			if entrance in UnderStation.FOOTPATHS:
				t.check(not ahead.is_empty(), "the chosen footpath reaches the stairs at %s" % entrance)
			if ahead.is_empty():
				fades.append("%s %d" % [l.title, k])
			for i in ahead.size():
				ahead[i].y = City.ground_height(ahead[i].x, ahead[i].z)
				var a := Vector2(ahead[i].x, ahead[i].z)
				var to := l.doors[k].top - l.doors[k].down * 1.6 if i == ahead.size() - 1 else ahead[i + 1]
				for one in things:
					var off := Geometry2D.get_closest_point_to_segment(Vector2(one.x, one.y), a, Vector2(to.x, to.z)).distance_to(Vector2(one.x, one.y))
					if off < one.z:
						close.append("%s %d: %.2f m from a thing at (%.1f, %.1f)" % [l.title, k, off, one.x, one.y])
			for side in UnderStation.in_use(line, l.station):
				var down := UnderStation.way_up(line, l.station, side, k)
				if down.size() < 7:
					t.check(false, "%s: a way leads from stairs %d to platform %+d" % [l.title, k, side])
				down[0].y = City.ground_height(down[0].x, down[0].z)
				Passengers.walk_along(line, l.station, down, line.at(line.station_at[l.station], side * 5.2) + Vector3.UP * UnderStation.LEVEL)
				var there := ahead.duplicate()
				there.append_array(down)
				for back in 2:
					var w := Walker.new()
					w.points = there.duplicate()
					if back == 1:
						w.points.reverse()
					w.title = "%s %d %+d %s" % [l.title, k, side, "up" if back == 1 else "down"]
					w.player = _somebody(t, w.points[0] + Vector3.UP * 0.03)
					w.next = 1
					all.append(w)
	# And from one line to the other.
	for path in _changes(line):
		if path[1].is_empty():
			t.check(false, "one gets from %s" % path[0])
			continue
		for back in 2:
			var w := Walker.new()
			w.points = path[1].duplicate()
			if back == 1:
				w.points.reverse()
			w.title = path[0] + (" back" if back == 1 else "")
			w.player = _somebody(t, w.points[0] + Vector3.UP * 0.03)
			w.next = 1
			all.append(w)
	var lost := []
	for tick in 60 * 90:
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
				if absf(p.y - to.y) > 0.5:             # those at the Rue de la Pompe are so steep that the first step lies 0.45 m below the sidewalk where one is counted as there
					lost.append("%s: %.1f m off at point %d" % [w.title, p.y - to.y, w.next])
					w.given_up = true
				w.next += 1
				w.since = 0.0
				if w.next < w.points.size():
					w.limit = 6.0 + w.points[w.next].distance_to(w.points[w.next - 1]) / 3.0
				if w.next == w.points.size():
					w.player.guide = p
			elif w.since > w.limit or p.y < to.y - 14.0:
				lost.append("%s: stuck before point %d, %.1f m away, %.1f too high, at (%.1f, %.1f, %.1f)" % [w.title, w.next, Vector2(p.x - to.x, p.z - to.z).length(), p.y - to.y, p.x, p.y, p.z])
				w.given_up = true
		if on_way == 0:
			break
		await t.physics_frame
	for w in all:
		w.player.queue_free()
	t.check(close.is_empty(), "nothing stands between the footpaths and the stairs %s" % [close.slice(0, 12)])
	t.check(all.size() >= 4 and lost.is_empty(), "one gets from the street to every platform and back (%d ways, %d stairs without a footpath: %s) %s" % [all.size(), fades.size(), fades, lost.slice(0, 12)])


## From the tracks back onto the platforms by a jump. Their walls hold.
static func _climb(t: SceneTree, line: RailLine) -> void:
	var all: Array[Walker] = []
	for l: UnderStation.Layout in UnderStation.all(line):
		for side: float in [-1.0, 1.0]:
			for x: float in [4.0 - line.half, 9.0]:
				var w := Walker.new()
				w.title = "%s %+d %.0f" % [l.title, side, x]
				var s := line.station_at[l.station] + x
				w.player = _somebody(t, line.at(s, side * 1.5) + Vector3.UP * 0.4)
				var way := line.at(s, side * 5.0) - line.at(s, side * 1.5)
				w.player.camera_yaw = atan2(-way.x, -way.z)
				w.points = PackedVector3Array([line.at(s, 0.0), way.normalized()])
				all.append(w)
	await t.frames(20)
	Input.action_press("move_forward")
	await t.frames(20)
	for k in 3:
		Input.action_press("jump")
		await t.frames(4)
		Input.action_release("jump")
		await t.frames(50)
	await t.frames(100)
	Input.action_release("move_forward")
	var below := []
	var through := []
	for w in all:
		var off := w.player.global_position - w.points[0]
		# On the platform, or on the bench along its wall.
		if absf(off.y - UnderStation.LEVEL) > 0.15 and absf(off.y - UnderStation.LEVEL - UnderStation.LEDGE.y) > 0.15:
			below.append("%s (%.1f)" % [w.title, off.y])
		if off.dot(w.points[1]) > UnderStation.INSIDE - 0.2:
			through.append(w.title)
		w.player.queue_free()
	t.check(below.is_empty(), "below ground, too, one jumps from the tracks onto every platform %s" % [below])
	t.check(through.is_empty(), "and its wall holds whoever runs against it %s" % [through])


## A station and all those that one gets to from it without going up into the street.
static func _on_foot(from: UnderStation.Layout) -> Array:
	var out := [from]
	for l: UnderStation.Layout in out:
		for o in l.linked:
			if o not in out:
				out.append(o)
	return out


## People run about without looking where, against walls, gates and railings, and jump. Nobody leaves the station but by its stairs and its tunnels.
static func _wander(t: SceneTree, line: RailLine) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 6
	var all: Array[Walker] = []
	var of := {}
	var near := {}
	for l: UnderStation.Layout in UnderStation.all(line):
		near[l] = _on_foot(l)
		var starts := PackedVector3Array()
		for r: UnderStation.Room in l.rooms.values():
			starts.append_array([r.at(0.4 * r.half.x, 0.05, 0.12), r.at(-0.4 * r.half.x, 0.05, -0.5 * r.half.y)])
		for w in l.ways:
			for k in w.path.size() - 1:
				if w.path[k].distance_to(w.path[k + 1]) > 3.0:
					starts.append(w.path[k].lerp(w.path[k + 1], 0.5) + Vector3.UP * 0.1)
		var p := UnderStation.pen(line, l.station, Vector3.ZERO)
		for side: float in [-1.0, 1.0]:
			starts.append(p.at(20.0, UnderStation.LEVEL + 0.05, side * 5.0))
		for at in starts:
			var w := Walker.new()
			w.title = l.title
			w.player = _somebody(t, at)
			w.points = PackedVector3Array([at])
			of[w] = l
			all.append(w)
			if all.size() % 4 == 0:
				w.rig = CameraRig.new()
				t.world.add_child(w.rig)
				w.rig.follow(w.player, false)
				w.rig.snap()
	var out := []
	var views := 0
	var through := []
	var space: PhysicsDirectSpaceState3D = t.world.get_world_3d().direct_space_state
	for tick in 60 * 14:
		for w in all:
			if w.given_up:
				continue
			if w.rig != null:
				if tick % 4 == 0 and tick > 30:
					views += 1
					if not _sees_from_inside(space, w.rig, w.player.get_global_transform_interpolated().origin + Vector3.UP * 1.55):
						through.append("%s: from %s at somebody at %s" % [w.title, w.rig.camera.global_position.snapped(Vector3.ONE * 0.1), w.player.global_position.snapped(Vector3.ONE * 0.1)])
				w.rig._look(0.035 * sin(tick * 0.011 + all.size()), 0.006 * sin(tick * 0.023))
			w.since -= DT
			var p := w.player.global_position
			if w.since < 0.0:
				w.since = rng.randf_range(0.3, 2.5)
				var a := rng.randf() * TAU
				w.points[0] = Vector3(cos(a), 0.0, sin(a)) * 60.0
			w.player.guide = p + w.points[0]
			if tick % 6 == 0:
				var l: UnderStation.Layout = of[w]
				# A corridor may lead on to the station of another line, and from there to a third one: at Opéra somebody got from line 8 to line 7 by the hall of line 3.
				var inside: bool = near[l].any(func(o: UnderStation.Layout) -> bool: return o.holds(p, 0.15) or RailTunnel._is_in(o.line, o.line.beside(p, o.line.station_at[o.station]), p))
				if not inside:
					# Up the stairs into the street, or into the tunnel, where nothing is built in this test: also that of the line they have walked over to (from line 9 to line 3 at Havre-Caumartin).
					var on := line.beside(p, line.station_at[l.station])
					var gone: bool = near[l].any(func(o: UnderStation.Layout) -> bool:
						var there := o.line.beside(p, o.line.station_at[o.station])
						return absf(there.x - o.line.station_at[o.station]) > o.line.half - 0.5 and absf(there.y) < RailCut.HALF + 0.3 and p.y < o.middle.y + 3.0)
					for d: RailLine.Door in near[l].reduce(func(those: Array, o: UnderStation.Layout) -> Array: return those + o.doors, []):
						gone = gone or absf((p - d.top).dot(d.down)) < d.end + 1.0 and absf((p - d.top).dot(Vector3(d.down.z, 0.0, -d.down.x))) < d.half + 0.3 and p.y > d.floor - 0.5
					w.given_up = true
					if not gone:
						out.append("%s: at %s, %.1f along, %.1f off, %.1f above the rails" % [w.title, p.snapped(Vector3.ONE * 0.1), on.x - line.station_at[l.station], on.y, p.y - l.middle.y])
		await t.physics_frame
	for w in all:
		w.player.queue_free()
		if w.rig != null:
			w.rig.queue_free()
	t.check(views > 300 * UnderStation.all(line).size() and through.is_empty(), "nor does the camera behind them (%d views, %d from outside: %s)" % [views, through.size(), through.slice(0, 8)])
	t.check(out.is_empty(), "nobody gets out through a wall or falls through a floor (%d people) %s" % [all.size(), out.slice(0, 12)])


## One step after the other: from the head to the place beside it, and from there to the camera. A wall in between is seen from its back.
static func _sees_from_inside(space: PhysicsDirectSpaceState3D, rig: CameraRig, head: Vector3) -> bool:
	return space.intersect_ray(PhysicsRayQueryParameters3D.create(head, rig.arm.global_position, Layers.WORLD)).is_empty() \
			and space.intersect_ray(PhysicsRayQueryParameters3D.create(rig.arm.global_position, rig.camera.global_position, Layers.WORLD)).is_empty()


## Whoever stands close to a wall below the ground still sees the station from inside, whichever way they look. Until 2026-12-31 a wall at the player's right shoulder let the camera through, and it hung above
## the corridors of Denfert-Rochereau, with their backs and the city's in view.
static func _views(t: SceneTree, line: RailLine) -> void:
	var spots := PackedVector3Array()
	var named := []
	# The three places of the debug screenshots first.
	for p: Vector3 in [Vector3(-1048.41, 31.05, 2315.52), Vector3(-1048.19, 31.05, 2314.23), Vector3(-1048.24, 31.11, 2334.10)]:
		spots.append(p)
		named.append("Denfert-Rochereau, screenshot")
	for l: UnderStation.Layout in UnderStation.all(line):
		for w in l.ways:
			for k in w.path.size() - 1:
				var a := w.path[k]
				var b := w.path[k + 1]
				if a.distance_to(b) < 1.5:
					continue
				var side := Vector3(b.z - a.z, 0.0, a.x - b.x).normalized() * (w.half - 0.34)
				for sign_: float in [-1.0, 1.0]:
					spots.append(a.lerp(b, 0.5) + side * sign_)
					named.append(l.title)
		for r: UnderStation.Room in l.rooms.values():
			for x: float in [-1.0, 1.0]:
				for z: float in [-1.0, 1.0]:
					var at := r.at((r.half.x - 0.34) * x, 0.0, (r.half.y - 0.34) * z)
					spots.append(at)
					named.append(l.title)
	const ROUND := 8
	var space: PhysicsDirectSpaceState3D = t.world.get_world_3d().direct_space_state
	var rigs: Array[CameraRig] = []
	var stands: Array[Node3D] = []
	for i in 40:
		var stand := Node3D.new()
		t.world.add_child(stand)
		stands.append(stand)
		for k in ROUND:
			var rig := CameraRig.new()
			t.world.add_child(rig)
			rigs.append(rig)
	var out := []
	var looked := 0
	var close := 0
	for from in range(0, spots.size(), stands.size()):
		var n := mini(stands.size(), spots.size() - from)
		for i in n:
			stands[i].global_position = spots[from + i]
			stands[i].reset_physics_interpolation()
			for k in ROUND:
				var rig := rigs[i * ROUND + k]
				rig.follow(stands[i], false)
				rig.snap()
				rig.yaw = TAU * k / ROUND + 0.1
				rig.pitch = -0.4 if k % 2 == 0 else 0.05
				rig._dist = 4.3
				rig._aside = 1.0
		await t.frames(24)
		for i in n:
			var head := spots[from + i] + Vector3.UP * 1.55
			for k in ROUND:
				var rig := rigs[i * ROUND + k]
				var eye := rig.camera.global_position
				looked += 1
				close += int(rig.arm.get_hit_length() < 0.8)
				if not _sees_from_inside(space, rig, head):
					out.append("%s at %s, yaw %.0f: camera at %s" % [named[from + i], spots[from + i].snapped(Vector3.ONE * 0.1), rad_to_deg(rig.yaw), eye.snapped(Vector3.ONE * 0.1)])
	for rig in rigs:
		rig.queue_free()
	for stand in stands:
		stand.queue_free()
	t.check(looked > 120 * UnderStation.all(line).size() and out.is_empty(), "the camera stays inside, however close to a wall one stands (%d views, %d of them from close by; %d from outside: %s)" % [looked, close, out.size(), out.slice(0, 10)])


## Along every way, metre by metre: the game knows when one is below, has all of it built in time, and lets the daylight go slowly.
static func _knows(t: SceneTree, line: RailLine, trains: Trains) -> void:
	var tunnel := trains.tunnel
	var wrong := []
	var jump := 0.0
	var at := ""
	var slow := 0
	tunnel.on_foot = true
	var walks: Array[Array] = []           # what they are called, the way, and the station it leads to
	for l: UnderStation.Layout in UnderStation.all(line):
		var sides := UnderStation.in_use(line, l.station)
		sides.reverse()
		for k in l.doors.size():
			var side := sides[k % sides.size()]
			var path := UnderStation.way_up(line, l.station, side, k)
			var p := UnderStation.pen(line, l.station, Vector3.ZERO)
			for x: float in [line.half - 10.0, 18.0, 8.0, -2.0, -12.0, -20.0]:
				path.append(p.at(x, UnderStation.LEVEL, side * 5.2))
			walks.append(["%s %d" % [l.title, k], path, l])
	walks.append_array(_changes(line))
	for one in walks:
		var path: PackedVector3Array = one[1]
		var was := 0.0
		var came := false
		for i in path.size() - 1:
			var steps := ceili(path[i].distance_to(path[i + 1]) / 0.4)
			for j in steps:
				trains.focus = path[i].lerp(path[i + 1], float(j) / steps)
				var began := Time.get_ticks_usec()
				tunnel.step()
				slow = maxi(slow, Time.get_ticks_usec() - began)
				if came and not tunnel.inside:
					wrong.append("%s: lost at %s" % [one[0], trains.focus.snapped(Vector3.ONE * 0.1)])
					came = false
				came = came or tunnel.inside
				if absf(tunnel.dark - was) > jump and (i > 0 or j > 0):
					jump = absf(tunnel.dark - was)
					at = "%s at %s" % [one[0], trains.focus.snapped(Vector3.ONE * 0.1)]
				was = tunnel.dark
				if tunnel.inside:
					var here := tunnel.under
					for piece in tunnel._pieces:
						if piece.node == null and piece.line == here.line and (piece.ways == here or piece.ways == null and piece.station == here.station and tunnel._on_line):
							wrong.append("%s: nothing built at %s (%s, %s, %s)" % [one[0], trains.focus, piece.ways != null, tunnel._on_line, piece.task])
		if not came or tunnel.under != one[2] or tunnel.line != tunnel.under.line or tunnel.dark < 0.99:
			wrong.append("%s: on the platform it thinks inside %s, dark %.2f" % [one[0], tunnel.inside, tunnel.dark])
		# Out again, far away: all of it goes.
		trains.focus = Vector3(0.0, 60.0, -3000.0)
		for j in 12:
			tunnel.step()
		for piece in tunnel._pieces:
			if piece.node != null and not piece.node.is_queued_for_deletion():
				wrong.append("%s: something of it is still there" % one[0])
				break
		await t.physics_frame
	t.check(wrong.is_empty(), "the game knows at every step that one is below ground %s" % [wrong.slice(0, 10)])
	t.check(jump < 0.15, "and the light changes slowly (%.2f in 0.4 m at most, %s; the slowest step took %.0f ms)" % [jump, at, slow * 0.001])


## From a train, too, one looks through the arches on the platforms into the corridors behind them, as soon as it comes in and as long as it stands there. Until 2026-12-31 they were put away when the player
## stepped in, and behind the exits of the Nation one saw the trains on the tracks of other tunnels.
static func _from_train(t: SceneTree, line: RailLine, trains: Trains) -> void:
	var tunnel := trains.tunnel
	var bare := []
	var slow := [0, 0]                    # the longest that a worker took (ms), and a step on the main thread (us)
	var there := func(station: int) -> bool:
		return tunnel._pieces.any(func(p: RailTunnel.Piece) -> bool: return p.ways != null and p.station == station and p.node != null and not p.node.is_queued_for_deletion())
	# So long the workers may take: nothing here waits for a real train.
	var settle := func() -> void:
		var began := Time.get_ticks_msec()
		for p in tunnel._pieces:
			while p.task >= 0 and not WorkerThreadPool.is_task_completed(p.task):
				OS.delay_usec(300)
		slow[0] = maxi(slow[0], Time.get_ticks_msec() - began)
	var train := Trains.Train.new()
	train.line = line
	for l: UnderStation.Layout in UnderStation.all(line):
		var middle := line.station_at[l.station]
		var p := UnderStation.pen(line, l.station, Vector3.ZERO)
		# Somebody gets in here,
		trains.ridden = null
		trains.focus = p.at(0.0, UnderStation.LEVEL, 5.2)
		for k in 12:
			tunnel.step()
		train.s = middle
		trains.ridden = train
		for k in 25:
			tunnel.step()
			if not there.call(l.station):
				bare.append("%s: gone after getting in" % l.title)
				break
		# and somebody else comes from the station before.
		trains.ridden = null
		trains.focus = Vector3(0.0, 60.0, -3000.0)
		for k in 12:
			tunnel.step()
		trains.ridden = train
		var s := maxf(middle - 260.0, 0.0)
		while s < middle:
			train.s = s
			var began := Time.get_ticks_usec()
			tunnel.step()
			slow[1] = maxi(slow[1], Time.get_ticks_usec() - began)
			settle.call()
			s += 0.4
			if s > middle - line.half - 20.0 and not there.call(l.station):
				bare.append("%s: not there from %.0f m away" % [l.title, middle - s])
				break
		await t.physics_frame
	trains.ridden = null
	trains.focus = Vector3(0.0, 60.0, -3000.0)
	for k in 12:
		tunnel.step()
	t.check(tunnel._pieces.all(func(p: RailTunnel.Piece) -> bool: return p.node == null or p.node.is_queued_for_deletion()), "and all of it goes when the player is far away")
	t.check(bare.is_empty(), "from the train one sees the corridors of every station behind its exits (a worker took up to %d ms for a piece, a step up to %.1f ms) %s" % [slow[0], slow[1] * 0.001, bare])
