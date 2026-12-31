extends RefCounted
## The checks of the stations below the ground, for the group "under" of test_all.gd (`t`): one gets from every stairs in the street to every platform and back, nobody falls out of a corridor or is locked in,
## no wall has a gap that one looks through, and the game knows at every step where one is.

const DT := 1.0 / 60.0


class Walker:
	var player: Player
	var title := ""
	var points := PackedVector3Array()
	var next := 0
	var since := 0.0
	var given_up := false


static func run(t: SceneTree) -> void:
	var map := ParisMap.open()
	City.paris = map
	var trains := Trains.new()
	trains.set_physics_process(false)
	t.world.add_child(trains)
	var line := trains.lines[0]
	t.check(UnderStation.all(line).size() == UnderStation.PLAN.size(), "every station below the ground that has a plan is open (%d)" % UnderStation.PLAN.size())
	_gaps(t, line)
	await t.physics_frame                  # those bodies are gone
	var street := await _street(t, line)
	var tunnel := trains.tunnel
	for p in tunnel._pieces:
		if p.ways != null or p.station >= 0 and line.station_open[p.station] == 2:
			tunnel._finish(p)
	await t.frames(2)
	await _ways(t, line, street.get_meta("things"))
	await _climb(t, line)
	await _wander(t, line)
	# Now as in the game: it is there around the player only.
	for p in tunnel._pieces:
		if p.node != null:
			p.node.free()
			p.node = null
	await _knows(t, line, trains)
	street.queue_free()
	trains.queue_free()
	await t.frames(3)
	map.close()
	City.paris = null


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
			things.append(Vector3(corner.x + rows[i], corner.y + rows[i + 2], 0.7))
		rows = d["things"]
		for i in range(0, rows.size(), ParisDetail.THING):
			var kind: String = ParisDetail.KINDS[int(rows[i])]
			if not kind.begins_with("metro"):
				things.append(Vector3(corner.x + rows[i + 1], corner.y + rows[i + 3], 0.95 if kind in ["morris", "wallace", "kiosk"] else 0.6))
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


static func _somebody(t: SceneTree, at: Vector3) -> Player:
	var player := Player.new()
	t.world.add_child(player)
	player.collision_layer = 0             # they walk through each other
	player.teleport(at)
	player.guide_speed = player.run_speed
	return player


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
		var began := Time.get_ticks_usec()
		var faces := PackedVector3Array()
		var count := Vector2i.ZERO
		for k in 2:
			var skin := UnderSkin.new()
			if k == 0:
				UnderStation.draw_ways(l, l.middle, skin, MeshBuilder.new())
			else:
				UnderStation.draw_platforms(line, l.station, l.middle, skin, MeshBuilder.new())
			for i in skin.i:
				faces.append(skin.v[i])
			count += Vector2i(skin.i.size() / 3, skin.hits.size() / 3)
		slowest = maxi(slowest, Time.get_ticks_usec() - began)
		most = Vector2i(maxi(most.x, count.x), maxi(most.y, count.y))
		# Lids on what is open on purpose: both tunnels, and the stairs to the street.
		var pen := UnderStation.pen(line, l.station, -l.middle)
		for end: float in [-1.0, 1.0]:
			for k in 2:
				var c := [pen.at(end * (UnderStation.LONG + 0.02), RailBed.TOP - 0.1, -4.0), pen.at(end * (UnderStation.LONG + 0.02), RailBed.TOP - 0.1, 4.0), pen.at(end * (UnderStation.LONG + 0.02), 5.4, 4.0),
						pen.at(end * (UnderStation.LONG + 0.02), 5.4, -4.0)]
				faces.append_array([c[0], c[1], c[2], c[0], c[2], c[3]] if k == 0 else [c[0], c[2], c[1], c[0], c[3], c[2]])
		for d in l.doors:
			var foot := d.foot() - l.middle - d.down * 0.02
			var left := Vector3(d.down.z, 0.0, -d.down.x) * (d.half + 0.3)
			for k in 2:
				var c := [foot - left - Vector3.UP * 0.1, foot + left - Vector3.UP * 0.1, foot + left + Vector3.UP * 2.8, foot - left + Vector3.UP * 2.8]
				faces.append_array([c[0], c[1], c[2], c[0], c[2], c[3]] if k == 0 else [c[0], c[2], c[1], c[0], c[3], c[2]])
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
					var eye := w.path[k] - l.middle + Vector3.UP * 1.5 + (way * 1.2 if back == 1 else -before * 1.2)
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
				var to: Vector3 = from + (ways[j] - from).normalized() * 200.0 if j < ways.size() else from + Vector3(rng.randfn(), rng.randfn(), rng.randfn()).normalized() * 200.0
				ray.from = from
				ray.to = to
				rays += 1
				if state.intersect_ray(ray).is_empty() and open.size() < 40:
					var at := line.beside(from + l.middle, line.station_at[l.station])
					open.append("%s from (%.1f, %.1f, %.1f) towards %s, ray %d of %d" % [l.title, (at.x - line.station_at[l.station]) * l.way, from.y, at.y, ((to - from) * 0.005).snapped(Vector3.ONE * 0.01), j, ways.size()])
		PhysicsServer3D.free_rid(body)
	PhysicsServer3D.free_rid(space)
	var above := []
	for l: UnderStation.Layout in UnderStation.all(line):
		for r: UnderStation.Room in l.rooms.values():
			for x: float in [-1.0, 0.0, 1.0]:
				for z: float in [-1.0, 0.0, 1.0]:
					var at := r.at(x * r.half.x, r.high, z * r.half.y)
					if City.ground_height(at.x, at.z) < at.y + 0.12:
						above.append("%s, %s (%.1f, %.1f): %.2f m" % [l.title, r.title, x, z, City.ground_height(at.x, at.z) - at.y])
		for w in l.ways:
			for q in w.path:
				if w.street < 0 and City.ground_height(q.x, q.z) < q.y + UnderSkin.arch(0.0, w.half) + 0.12:
					above.append("%s, a corridor at %s: %.2f m" % [l.title, q, City.ground_height(q.x, q.z) - q.y - UnderSkin.arch(0.0, w.half)])
	t.check(above.is_empty(), "every ceiling lies below the street %s" % [above.slice(0, 12)])
	t.check(open.is_empty(), "no wall below ground has a gap (%d rays) %s" % [rays, open.slice(0, 12)])
	t.check(most.x < 14000 and slowest < 400000, "a station has %d triangles at most, %d for the physics, and takes a worker %.0f ms" % [most.x, most.y, slowest * 0.001])


## Somebody runs down every way, and somebody else up.
static func _ways(t: SceneTree, line: RailLine, things: PackedVector3Array) -> void:
	var all: Array[Walker] = []
	var close := []
	var fades := []
	for l: UnderStation.Layout in UnderStation.all(line):
		for k in l.doors.size():
			var ahead := UnderStation.street(line, l.station, k)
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
			for side: float in [-1.0, 1.0]:
				var down := UnderStation.way_up(line, l.station, side, k)
				if down.size() < 7:
					t.check(false, "%s: a way leads from stairs %d to platform %+d" % [l.title, k, side])
				down[0].y = City.ground_height(down[0].x, down[0].z)
				down.append(line.at(line.station_at[l.station], side * 5.2) + Vector3.UP * UnderStation.LEVEL)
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
				if absf(p.y - to.y) > 0.35:
					lost.append("%s: %.1f m off at point %d" % [w.title, p.y - to.y, w.next])
					w.given_up = true
				w.next += 1
				w.since = 0.0
				if w.next == w.points.size():
					w.player.guide = p
			elif w.since > 20.0 or p.y < to.y - 14.0:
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
			for x: float in [-34.0, 9.0]:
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
		if absf(off.y - UnderStation.LEVEL) > 0.15:
			below.append("%s (%.1f)" % [w.title, off.y])
		if off.dot(w.points[1]) > UnderStation.INSIDE - 0.2:
			through.append(w.title)
		w.player.queue_free()
	t.check(below.is_empty(), "below ground, too, one jumps from the tracks onto every platform %s" % [below])
	t.check(through.is_empty(), "and its wall holds whoever runs against it %s" % [through])


## People run about without looking where, against walls, gates and railings, and jump. Nobody leaves the station but by its stairs and its tunnels.
static func _wander(t: SceneTree, line: RailLine) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 6
	var all: Array[Walker] = []
	var of := {}
	for l: UnderStation.Layout in UnderStation.all(line):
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
	var out := []
	for tick in 60 * 14:
		for w in all:
			if w.given_up:
				continue
			w.since -= DT
			var p := w.player.global_position
			if w.since < 0.0:
				w.since = rng.randf_range(0.3, 2.5)
				var a := rng.randf() * TAU
				w.points[0] = Vector3(cos(a), 0.0, sin(a)) * 60.0
			w.player.guide = p + w.points[0]
			if tick % 6 == 0:
				var l: UnderStation.Layout = of[w]
				var inside := l.holds(p, 0.15) or RailTunnel._is_in(line, line.beside(p, line.station_at[l.station]), p)
				if not inside:
					# Up the stairs into the street, or into the tunnel, where nothing is built in this test.
					var on := line.beside(p, line.station_at[l.station])
					var gone := absf(on.x - line.station_at[l.station]) > UnderStation.LONG - 0.5 and absf(on.y) < RailCut.HALF + 0.3 and p.y < l.middle.y + 3.0
					for d in l.doors:
						gone = gone or absf((p - d.top).dot(d.down)) < d.end + 1.0 and absf((p - d.top).dot(Vector3(d.down.z, 0.0, -d.down.x))) < d.half + 0.3 and p.y > d.floor - 0.5
					w.given_up = true
					if not gone:
						out.append("%s: at %s, %.1f along, %.1f off, %.1f above the rails" % [w.title, p.snapped(Vector3.ONE * 0.1), on.x - line.station_at[l.station], on.y, p.y - l.middle.y])
		await t.physics_frame
	for w in all:
		w.player.queue_free()
	t.check(out.is_empty(), "nobody gets out through a wall or falls through a floor (%d people) %s" % [all.size(), out.slice(0, 12)])


## Along every way, metre by metre: the game knows when one is below, has all of it built in time, and lets the daylight go slowly.
static func _knows(t: SceneTree, line: RailLine, trains: Trains) -> void:
	var tunnel := trains.tunnel
	var wrong := []
	var jump := 0.0
	var slow := 0
	tunnel.on_foot = true
	for l: UnderStation.Layout in UnderStation.all(line):
		for k in l.doors.size():
			var path := UnderStation.way_up(line, l.station, 1.0 if k % 2 == 0 else -1.0, k)
			var p := UnderStation.pen(line, l.station, Vector3.ZERO)
			path.append(p.at(-20.0, UnderStation.LEVEL, (1.0 if k % 2 == 0 else -1.0) * 5.2))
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
						wrong.append("%s %d: lost at %s" % [l.title, k, trains.focus.snapped(Vector3.ONE * 0.1)])
						came = false
					came = came or tunnel.inside
					jump = maxf(jump, absf(tunnel.dark - was)) if i > 0 or j > 0 else jump
					was = tunnel.dark
					if tunnel.inside:
						for piece in tunnel._pieces:
							if piece.node == null and (piece.ways == l or piece.ways == null and piece.station == l.station and tunnel._on_line):
								wrong.append("%s %d: nothing built at %s (%s, %s, %s)" % [l.title, k, trains.focus, piece.ways != null, tunnel._on_line, piece.task])
			if not came or tunnel.under != l or tunnel.dark < 0.99:
				wrong.append("%s %d: on the platform it thinks inside %s, dark %.2f" % [l.title, k, tunnel.inside, tunnel.dark])
			# Out again, far away: all of it goes.
			trains.focus = Vector3(0.0, 60.0, -3000.0)
			for j in 12:
				tunnel.step()
			for piece in tunnel._pieces:
				if piece.node != null and not piece.node.is_queued_for_deletion():
					wrong.append("%s: something of it is still there" % l.title)
					break
		await t.physics_frame
	t.check(wrong.is_empty(), "the game knows at every step that one is below ground %s" % [wrong.slice(0, 10)])
	t.check(jump < 0.15, "and the light changes slowly (%.2f in 0.4 m at most; the slowest step took %.0f ms)" % [jump, slow * 0.001])
