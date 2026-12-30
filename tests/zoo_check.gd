extends RefCounted
## Can one walk around the zoo of Vincennes, and out of every enclosure again? Looks at what is solid there, on a grid: the ground, the moats, the rocks, the fence.
## test_all.gd uses it, and so can a script of its own.

const FENCE: PackedVector2Array = [
	Vector2(5002, 2367), Vector2(5012, 2370), Vector2(5065, 2365), Vector2(5143, 2351), Vector2(5244, 2314), Vector2(5396, 2243), Vector2(5418, 2250), Vector2(5429, 2268), Vector2(5443, 2308),
	Vector2(5441, 2433), Vector2(5454, 2558), Vector2(5457, 2634), Vector2(5454, 2688), Vector2(5443, 2749), Vector2(5423, 2811), Vector2(5396, 2872), Vector2(5367, 2874), Vector2(5338, 2797),
	Vector2(5307, 2737), Vector2(5254, 2662), Vector2(5185, 2578), Vector2(5136, 2526), Vector2(5086, 2480), Vector2(4993, 2410), Vector2(4990, 2406)]
const WEST := Vector2(4980, 2398)            ## Outside the entrance on the Avenue Daumesnil...
const NORTH_EAST := Vector2(5411, 2236)      ## ...and outside the small one behind.
const INSIDE := Vector2(5100, 2397)          ## On the wide path that leads from the entrance to the rocks.
const STEP := 1.0
const CLIMB := 0.6                           ## Player gets up a step of so many metres without a jump.
const CHEST := 0.9
const ROOM := 4.0                            ## Smaller holes than this don't count (m2).
static var _query := PhysicsRayQueryParameters3D.create(Vector3.ZERO, Vector3.ZERO, Layers.WORLD)

const WAYS := [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]


## "locked": places inside that one cannot get away from. "off": where the heights to stand on differ from what is solid. "gates": whether one gets in and out through each of the two.
## `space` is a space of the physics server with nothing in it.
static func look(map: ParisMap, space: RID, step := STEP) -> Dictionary:
	var box := Rect2(FENCE[0], Vector2.ZERO)
	for p in FENCE:
		box = box.expand(p)
	box = box.grow(12.0)
	var chunks: Array[CityChunk] = []
	var a := Vector2i((box.position / City.CHUNK).floor())
	var b := Vector2i((box.end / City.CHUNK).floor())
	for z in range(a.y, b.y + 1):
		for x in range(a.x, b.x + 1):
			var ch := CityChunk.new()
			ch.key = Vector2i(x, z)
			ch.origin = Vector3(x, 0.0, z) * City.CHUNK
			ch.hits = ParisChunks._hits(ParisMap.read_chunk(ch.key))
			ch.set_solid(true, space)
			chunks.append(ch)
	var state := PhysicsServer3D.space_get_direct_state(space)
	var wide := int(box.size.x / step)
	var long := int(box.size.y / step)
	var place := func(i: int) -> Vector2: return box.position + Vector2(i % wide + 0.37, i / wide + 0.41) * step
	var number := func(p: Vector2) -> int: return int((p.x - box.position.x) / step) + int((p.y - box.position.y) / step) * wide
	var high := PackedFloat32Array()
	var table := PackedFloat32Array()        # the heights that people and cars stand on
	var inside := PackedByteArray()
	high.resize(wide * long)
	table.resize(wide * long)
	inside.resize(wide * long)
	var off := []
	high.fill(-INF)
	var around: PackedVector2Array = Geometry2D.offset_polygon(FENCE, 14.0)[0]
	for i in wide * long:
		var p: Vector2 = place.call(i)
		if not Geometry2D.is_point_in_polygon(p, around):
			continue
		var y := map.ground_height(p.x, p.y)
		var hit := _ray(state, Vector3(p.x, y + 1.0, p.y), Vector3(p.x, y - 4.0, p.y))
		high[i] = hit["position"].y if hit else -INF
		inside[i] = int(Geometry2D.is_point_in_polygon(p, FENCE))
		if inside[i] == 0:
			continue
		table[i] = y
	# Below a roof or inside a rock nothing counts.
	var open := func(i: int) -> bool:
		var p: Vector2 = place.call(i)
		return _ray(state, Vector3(p.x, table[i] + 0.3, p.y), Vector3(p.x, table[i] + 40.0, p.y)).is_empty()
	for i in wide * long:
		# Beside a wall or a parapet the table goes over from one height to the other.
		if inside[i] == 0 or absf(high[i] - table[i]) < 0.3 or not open.call(i) or range(9).any(func(k: int) -> bool: return absf(high[i + k % 3 - 1 + (k / 3 - 1) * wide] - high[i]) > 0.4):
			continue
		var p: Vector2 = place.call(i)
		off.append(["%.2f m" % (high[i] - table[i]), Vector3(p.x, high[i], p.y)])
	# Where one gets from the path, and from where one gets back to it: the steps are the same, but a drop leads one way only.
	var down := PackedByteArray()            # one bit for each way that leads on from there
	down.resize(wide * long)
	for i in wide * long:
		if high[i] == -INF:
			continue
		var p: Vector2 = place.call(i)
		for k: int in [0, 2]:
			var j: int = i + WAYS[k].x + WAYS[k].y * wide
			if j >= high.size() or high[j] == -INF:
				continue
			var q: Vector2 = place.call(j)
			var y := maxf(high[i], high[j]) + CHEST
			if _ray(state, Vector3(p.x, y, p.y), Vector3(q.x, y, q.y)).is_empty():
				if high[j] <= high[i] + CLIMB:
					down[i] |= 1 << k
				if high[i] <= high[j] + CLIMB:
					down[j] |= 2 << k
	var start: int = number.call(INSIDE)
	var there := _flood(down, wide, start, false)
	var back := _flood(down, wide, start, true)
	var locked := []
	var stuck := PackedByteArray()
	stuck.resize(wide * long)
	for i in wide * long:
		stuck[i] = int(inside[i] == 1 and back[i] == 0 and open.call(i))
	for i in wide * long:
		# A place or two between a rock and a wall is no room to fall into.
		if stuck[i] == 1:
			var room := PackedInt32Array([i])
			stuck[i] = 2
			var k := 0
			while k < room.size():
				for way in WAYS:
					var j: int = room[k] + way.x + way.y * wide
					if stuck[j] == 1:
						stuck[j] = 2
						room.append(j)
				k += 1
			if room.size() * step * step > ROOM:
				for j in room:
					var p: Vector2 = place.call(j)
					locked.append(Vector3(p.x, high[j], p.y))
	var gates := []
	for p: Vector2 in [WEST, NORTH_EAST]:
		var i: int = number.call(p)
		gates.append(there[i] == 1 and back[i] == 1)
	for ch in chunks:
		ch.set_solid(false, space)
	return {"wide": wide, "high": high, "there": there, "back": back, "locked": locked, "off": off, "gates": gates, "places": inside.count(1), "reached": range(wide * long).reduce(func(n: int, i: int) -> int: return n + (inside[i] & there[i] & back[i]), 0)}


static func _flood(down: PackedByteArray, wide: int, start: int, backwards: bool) -> PackedByteArray:
	var seen := PackedByteArray()
	seen.resize(down.size())
	seen[start] = 1
	var todo := PackedInt32Array([start])
	while not todo.is_empty():
		var i := todo[-1]
		todo.remove_at(todo.size() - 1)
		for k in 4:
			var j: int = i + WAYS[k].x + WAYS[k].y * wide
			if j < 0 or j >= down.size() or seen[j] == 1:
				continue
			if (down[j] >> (k ^ 1)) & 1 if backwards else (down[i] >> k) & 1:
				seen[j] = 1
				todo.append(j)
	return seen


static func _ray(state: PhysicsDirectSpaceState3D, from: Vector3, to: Vector3) -> Dictionary:
	_query.from = from
	_query.to = to
	return state.intersect_ray(_query)
