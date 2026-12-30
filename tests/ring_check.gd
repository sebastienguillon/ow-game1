extends RefCounted
## Is the ring road solid? Looks at every lane and turn of the Boulevard Périphérique, its slip roads and the motorways that leave it,
## on viaducts and in tunnels alike: something to drive on, room above it, nothing across it. test_all.gd uses it, and so can a script of its own.

const STEP := 3.0
const ROOM := 3.1                 ## Above the road (m): a coach is that high.
const SIDE := 1.0                 ## Half a car, a little more.
const NEAR := 12.0                ## A triangle belongs to the chunk of its middle: so far beyond the edge it can reach (m).
const FLAT := 0.3                 ## How far the road may lie from the lane (m).
const BUMP := 0.12                ## A step in the road itself (m): 20 cm in the middle of a lane threw a car 1 m up. The lanes follow the ground, so they show none of it.
const OPEN := 45.0                ## Within so many metres of a lane of the ring road a parapet or a wall stands on either side, across all other lanes (m).
const FINE := 0.5                 ## For that it is looked at so often (m).


## All faults, as [what, place]. "gaps": where the ring road is open towards the city or the other direction. `space` is a space of the physics server with nothing in it. "length" and "off" tell how much there was to look at.
static func look(map: ParisMap, space: RID) -> Dictionary:
	var r := map.roads
	var ways: Array[PackedVector3Array] = []
	var ring := 0                     # so many of them are lanes of the ring road itself
	for l in r.lanes:
		if r.lane_fast[l] == 2:
			ways.append(_even(r.lane_points.slice(r.lane_at[l], r.lane_at[l + 1])))
			ring += 1
	for l in r.lanes:
		if r.lane_fast[l] == 1:
			ways.append(_even(r.lane_points.slice(r.lane_at[l], r.lane_at[l + 1])))
	for t in r.turn_from.size():
		if r.lane_fast[r.turn_from[t]] != 0 and r.lane_fast[r.turn_to[t]] != 0:
			ways.append(_even(r.turn_points.slice(r.turn_at[t], r.turn_at[t + 1])))
	var keys := {}
	for way in ways:
		for p in way:
			for to: Vector2 in [Vector2(-NEAR, -NEAR), Vector2(NEAR, -NEAR), Vector2(-NEAR, NEAR), Vector2(NEAR, NEAR)]:
				var k := Vector2i(((Vector2(p.x, p.z) + to) / City.CHUNK).floor())
				if map._keys.has(k):
					keys[k] = true
	var list := keys.keys()
	var hits := []
	hits.resize(list.size())
	var job := WorkerThreadPool.add_group_task(func(i: int) -> void: hits[i] = ParisChunks._hits(ParisMap.read_chunk(list[i])), list.size())
	WorkerThreadPool.wait_for_group_task_completion(job)
	var chunks: Array[CityChunk] = []
	for i in list.size():
		var ch := CityChunk.new()
		ch.key = list[i]
		ch.origin = Vector3(list[i].x, 0.0, list[i].y) * City.CHUNK
		ch.hits = hits[i]
		ch.set_solid(true, space)
		chunks.append(ch)
	var state := PhysicsServer3D.space_get_direct_state(space)
	var faults := []
	var bumps := []
	var gaps := []
	var number := 0
	var places := 0
	var off := 0
	for way in ways:
		number += 1
		var last := []                    # of the three tracks: where the road was
		for i in way.size():
			var p := way[i]
			var on := (way[mini(i + 1, way.size() - 1)] - way[maxi(i - 1, 0)]).normalized()
			var side := Vector3(-on.z, 0.0, on.x).normalized() * SIDE
			if not keys.has(Vector2i((Vector2(p.x, p.z) / City.CHUNK).floor())):
				last = []
				continue
			places += 1
			off += int(absf(map.ground_height(p.x, p.z) - p.y) > 2.0)
			var now := []
			for k in range(-1, 2):
				var q := p + side * k
				var road := _ray(state, q + Vector3.UP * 1.2, q + Vector3.DOWN * 1.5)
				if road.is_empty():                 # a ray right along the edge between two chunks can miss both
					road = _ray(state, q + Vector3(0.03, 1.2, 0.03), q + Vector3(0.03, -1.5, 0.03))
				if road.is_empty():
					faults.append(["no road", q])
					now.append(q)
				else:
					now.append(road["position"])
					if absf(road["position"].y - q.y) > FLAT:
						faults.append(["road %+.2f m" % (road["position"].y - q.y), q])
					elif road["normal"].y < 0.9:
						faults.append(["steep", q])
				var above := _ray(state, now[-1] + Vector3.UP * 0.4, now[-1] + Vector3.UP * ROOM)
				if not above.is_empty():
					faults.append(["%.1f m high" % (above["position"].y - now[-1].y), q])
				if last.size() == 3:
					for up: float in [0.25, 1.1]:
						var bar := _ray(state, last[k + 1] + Vector3.UP * up, now[-1] + Vector3.UP * up)
						if bar.is_empty():          # walls are solid from one side only
							bar = _ray(state, now[-1] + Vector3.UP * up, last[k + 1] + Vector3.UP * up)
						if not bar.is_empty():
							faults.append(["barred", bar["position"]])
							break
			if number <= ring and side != Vector3.ZERO:
				for s: float in [-1.0, 1.0]:
					var from := now[1] as Vector3 + Vector3.UP * 0.6
					if _ray(state, from, from + side * s * OPEN / SIDE).is_empty():
						var out := _walk_off(state, from, side.normalized() * s)
						if out != Vector3.INF:
							gaps.append(["open", out])
			if last.size() == 3:
				_feel(state, last[1], now[1], bumps)
			last = now
	for ch in chunks:
		ch.set_solid(false, space)
	return {"faults": faults, "bumps": bumps, "gaps": gaps, "length": places * STEP, "off": off * STEP}


## Goes on from there across all lanes, up and down with the road, until something stands in the way. Returns the place where one falls off or has walked too far, or INF.
static func _walk_off(state: PhysicsDirectSpaceState3D, from: Vector3, way: Vector3) -> Vector3:
	var p := from
	for i in int(OPEN):
		var next := p + way
		if not _ray(state, p, next).is_empty():
			return Vector3.INF
		var floor_ := _ray(state, next, next + Vector3.DOWN * 2.6)
		if floor_.is_empty():
			return next
		p = floor_["position"] + Vector3.UP * 0.6
	return p


## Steps in the road between two places on it.
static func _feel(state: PhysicsDirectSpaceState3D, a: Vector3, b: Vector3, bumps: Array) -> void:
	var n := int(a.distance_to(b) / FINE)
	var z := PackedFloat32Array([a.y])
	for i in range(1, n):
		var q := a.lerp(b, float(i) / n)
		var road := _ray(state, q + Vector3.UP * 1.2, q + Vector3.DOWN * 1.5)
		z.append(road["position"].y if not road.is_empty() else z[-1])
	z.append(b.y)
	for i in range(1, z.size()):
		# More than the slope between the two places, and more than the road falls right before it or behind it.
		var step := absf(z[i] - z[i - 1] - (b.y - a.y) / n)
		if step > BUMP:
			bumps.append(["bump %.2f m" % step, a.lerp(b, float(i) / n)])


static func _ray(state: PhysicsDirectSpaceState3D, from: Vector3, to: Vector3) -> Dictionary:
	return state.intersect_ray(PhysicsRayQueryParameters3D.create(from, to, Layers.WORLD))


## A way with points every STEP metres.
static func _even(points: PackedVector3Array) -> PackedVector3Array:
	var out := PackedVector3Array([points[0]])
	var left := STEP
	for i in points.size() - 1:
		var long := points[i].distance_to(points[i + 1])
		while left < long:
			out.append(points[i].lerp(points[i + 1], left / long))
			left += STEP
		left -= long
	return out


## Faults close to each other, as one: "what at (x, y, z)" with their number.
static func places(faults: Array, near := 15.0) -> PackedStringArray:
	var groups := {}
	for f: Array in faults:
		var what: String = f[0].get_slice(" ", 0) if f[0].begins_with("road") or f[0].begins_with("bump") else f[0].get_slice(" ", 2) if f[0].ends_with("high") else f[0]
		var c := "%s %d %d" % [what, floori(f[1].x / near), floori(f[1].z / near)]
		if not groups.has(c):
			groups[c] = [f, 0]
		groups[c][1] += 1
	var out := PackedStringArray()
	for g: Array in groups.values():
		out.append("%s at (%.0f, %.1f, %.0f)%s" % [g[0][0], g[0][1].x, g[0][1].y, g[0][1].z, " x%d" % g[1] if g[1] > 1 else ""])
	return out
