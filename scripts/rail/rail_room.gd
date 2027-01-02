class_name RailRoom
## Keeps footpaths, parked cars and street furniture out of the stations, whose places were free on the baked map. `boxes` says where that is.

const BENCH := 0.45                       ## Half as deep as what stands on the sidewalk.
const TERRACE := 9.0                      ## No longer is that of a cafe.
const CELL := 40.0
const WALK := 8.2                         ## So far from the middle of the trench people pass the station Bel-Air.
const ON_WAY := 4.2                       ## A parked car keeps so far from the points of a way, which lie up to 6 m apart.
const OPEN_END := 6.0                     ## Where the tracks come up out of a cutting nobody crosses them for so long either (m).
const PARAPET := 0.4                      ## The one above the mouth of a tunnel takes so much room (m).
const CORNER := 4.0                       ## So far over the end of a cutting a path of the street may reach, and is pushed back (m).
const BEHIND := 2.5                       ## to so far behind its end: a telephone booth stands closer to one.
const BEFORE := 2.6                       ## Nothing stands so close before the first step of the stairs to a station (m).
const LINK := 60.0                        ## Half as long as almost all footpaths are at most.


## A piece of ground: the middle of both ends, and half its width. With `whole`, footpaths can't go around it but end there.
class Box:
	var from: Vector2
	var way: Vector2
	var long: float
	var half: float
	var whole: bool
	var trees := false                    # none grows here either
	var low := -INF                       # Nothing of a house below this height belongs to it (m in the game).
	var also: Box                         # The other part of an outline that no single box fits: each corner lies in one of them.

	func _init(a: Vector3, b: Vector3, wide: float, closed: bool) -> void:
		from = Vector2(a.x, a.z)
		var along := Vector2(b.x, b.z) - from
		long = along.length()
		way = along / maxf(long, 0.001)
		half = wide
		whole = closed

	func has(x: float, z: float, more := 0.0) -> bool:
		var d := Vector2(x, z) - from
		var on := d.dot(way)
		return on > -more and on < long + more and absf(d.dot(way.orthogonal())) < half + more

	func takes(p: Vector3) -> bool:
		return p.y > low and has(p.x, p.z) or also != null and also.takes(p)


## Of all stations. Each of the stairs in the middle of a boulevard is one, too, and so is each cutting: the survey has footpaths along the tracks there, on both sides of them.
static func boxes(lines: Array[RailLine]) -> Array[Box]:
	var out: Array[Box] = []
	for line in lines:
		for i in line.stations.size():
			if RailStation.has(line, i):
				var p := RailStation.pen(line, i, Vector3.ZERO)
				var closed: bool = RailStation.PLAN[line.stations[i]][0] in [RailStation.HOUSE, RailStation.WINGS, RailStation.QUAY, RailStation.GALLERY, RailStation.BANK, RailStation.BASIN] or line.stations[i] in RailStation.IN_THE_WAY
				for f in RailStation.footprints(line, i):
					out.append(Box.new(p.at(f.x, 0.0, f.z), p.at(f.y, 0.0, f.z), f.w, closed))
		for one in line.stairs:
			out.append(one.room())
			if one.house != null:
				out.append(one.house)
		for one in line.doors:
			# A tree stood right before the stairs of Ternes.
			var free := Box.new(one.top - one.down * BEFORE, one.top, 0.5, false)
			free.trees = true
			out.append(free)
		out.append_array(RailTruss.boxes(line))
		out.append_array(RailMarne.boxes(line))
		for i in RailTrench.stations(line):
			for part in RailTrench.parts(line, i):
				# The low walls on one side tell where the trench is open. The paths of the map only lead onto the footbridge and back.
				if int(part.x) == RailTrench.DECK or int(part.x) == RailTrench.RIM and part.y > 0.0 and (part.w < RailTrench.FROM + 0.01 or part.z > RailTrench.wing(1.0) - 0.01):
					var s := line.station_at[i]
					out.append(Box.new(line.at(s + part.z, 0.0), line.at(s + part.w, 0.0), RailTrench.FAR + 0.2, true))
		for row in line.dug:
			if Array(RailTrench.stations(line)).any(func(i: int) -> bool: return line.station_at[i] > row.x and line.station_at[i] < row.y):
				continue                  # it has its own, above
			var from := row.x - (OPEN_END if _is_open_end(line, row.x, -1.0) else PARAPET)
			var to := row.y + (OPEN_END if _is_open_end(line, row.y, 1.0) else PARAPET)
			var last := Vector2.ZERO
			for piece in line.pieces(from, to, 24.0):
				var a := line.at(piece.x, 0.0)
				var b := line.at(piece.y, 0.0)
				var way := Vector2(b.x - a.x, b.z - a.z).normalized()
				if last != Vector2.ZERO:
					# In a bend there was a wedge between two of them: a path ended in it, beside the tracks.
					a -= Vector3(way.x, 0.0, way.y) * (0.1 + (row.z + 0.3) * absf(tan(last.angle_to(way))))
				last = way
				out.append(Box.new(a, b, row.z + 0.3, true))
		var passy := PassyStation.extent(line)
		if passy != Vector2.ZERO:
			out.append(Box.new(line.at(passy.x - 1.0, 0.0), line.at(line.station_at[line.stations.find("Passy")] + PassyStation.BASE + 1.0, 0.0), PassyStation.KEEP_OFF, true))
			# A bush stood right before one of its doors.
			var door := PassyStation.bays(line)[PassyStation.DOOR]
			out.append(Box.new(line.at((door.x + door.y) * 0.5, -PassyStation.KEEP_OFF - 4.0), line.at((door.x + door.y) * 0.5, PassyStation.KEEP_OFF + 4.0), 1.5, false))
	return out


## Whether the tracks come out into the open where a cutting ends at `s` (`way`: 1 or -1), and don't go into a tunnel or on in a wider or narrower cutting.
static func _is_open_end(line: RailLine, s: float, way: float) -> bool:
	return line.dug_at(s + way * 0.5) == 0.0 and RailCut.light(line, s) == 1.0 and not RailBank.is_over_street(line, s) and not RailBastille.goes_on(line, s) and not line.mouths.any(func(m: Vector4) -> bool: return absf(m.x - s) < 0.5)


## The ways from the footpaths to the stairs of the stations below the ground, which there are only once there are footpaths. What stands on the sidewalk there goes, and a railing has a gap: a hedge and the fence of the park
## stood before the stairs of Buttes-Chaumont, and nobody got down.
static func ways(line: RailLine, roads: ParisRoads) -> Array[Box]:
	var out: Array[Box] = []
	for l: UnderStation.Layout in UnderStation.all(line):
		for k in l.doors.size():
			var path := UnderStation.street(line, l.station, k, roads)
			path.append(l.doors[k].top - l.doors[k].down * 1.6)
			for i in path.size() - 1:
				out.append(Box.new(path[i], path[i + 1], 0.5, false))
	return out


## A chunk without what stands in these ways. The tables of a cafe stay, with the people who sit at them: no way leads through a terrace.
static func open_ways(d: Dictionary, origin: Vector3, those: Array) -> void:
	var things: PackedFloat32Array = d["things"]
	var left := PackedFloat32Array()
	for i in range(0, things.size(), ParisDetail.THING):
		var kind: String = ParisDetail.KINDS[int(things[i])]
		if kind in ["cafe", "menu"] or kind.begins_with("metro") or not those.any(func(box: Box) -> bool: return box.has(things[i + 1] + origin.x, things[i + 3] + origin.z, BENCH)):
			left.append_array(things.slice(i, i + ParisDetail.THING))
	d["things"] = left
	var rails: PackedFloat32Array = d["rails"]
	var parted := PackedFloat32Array()
	var hits: PackedVector3Array = d["hit"]
	for i in range(0, rails.size(), ParisDetail.RAIL):
		var a := Vector3(rails[i], rails[i + 1], rails[i + 2])
		var b := Vector3(rails[i + 3], rails[i + 4], rails[i + 5])
		var from := Vector2(a.x + origin.x, a.z + origin.z)
		var to := Vector2(b.x + origin.x, b.z + origin.z)
		var long := from.distance_to(to)
		var gap := Vector2(INF, -INF)
		for box: Box in those:
			if long > 0.01 and Geometry2D.segment_intersects_segment(from, to, box.from, box.from + box.way * box.long) != null:
				var at: Vector2 = Geometry2D.segment_intersects_segment(from, to, box.from, box.from + box.way * box.long)
				var wide := (box.half + BENCH) / maxf(absf((to - from).normalized().dot(box.way.orthogonal())), 0.4)
				gap = Vector2(minf(gap.x, from.distance_to(at) - wide), maxf(gap.y, from.distance_to(at) + wide))
		if gap.x > gap.y:
			parted.append_array(rails.slice(i, i + ParisDetail.RAIL))
			continue
		var high := Vector3.UP * rails[i + 6]
		var kept := PackedVector3Array()
		for k in range(0, hits.size(), 3):
			if not _is_of(a, b, hits[k]) or not _is_of(a, b, hits[k + 1]) or not _is_of(a, b, hits[k + 2]):
				kept.append_array(hits.slice(k, k + 3))
		hits = kept
		for piece: Vector2 in [Vector2(0.0, gap.x), Vector2(gap.y, long)]:
			if piece.y - piece.x > 0.1:
				var p := a.lerp(b, piece.x / long)
				var q := a.lerp(b, piece.y / long)
				parted.append_array([p.x, p.y, p.z, q.x, q.y, q.z, rails[i + 6]])
				hits.append_array([p, q, q + high, p, q + high, p + high, q, p, p + high, q, p + high, q + high])
	d["rails"] = parted
	d["hit"] = hits


## Whether a corner of something solid belongs to a railing between two points.
static func _is_of(a: Vector3, b: Vector3, q: Vector3) -> bool:
	return Vector2(q.x - a.x, q.z - a.z).length_squared() < 0.0004 or Vector2(q.x - b.x, q.z - b.z).length_squared() < 0.0004


## When the map is opened.
static func clear(roads: ParisRoads, lines: Array[RailLine]) -> void:
	var those := boxes(lines)
	for line in lines:
		for i in RailTrench.stations(line):
			_push_aside(roads, line, i)
		_push_out(roads, line)
	_end_paths(roads, those.filter(func(box: Box) -> bool: return box.whole))
	# Parked cars: neither there, nor on the way that people take from the stairs to the street.
	var cells := {}                       # squares of 40 m, and what lies around them
	for box in those:
		var middle := (box.from + box.way * box.long * 0.5) / CELL
		var n := ceili((box.long * 0.5 + box.half + 2.4) / CELL)
		_put(cells, Vector2i(middle.floor()), n, box)
	for line in lines:
		for k in line.stations.size():
			if line.station_open[k] == 1:
				for side: float in [-1.0, 1.0]:
					for p in RailStation.street(line, k, side):
						_put(cells, Vector2i((Vector2(p.x, p.z) / CELL).floor()), 1, p)
	for i in roads.spaces.size():
		var p := roads.spaces[i]
		for one: Variant in cells.get(Vector2i(floori(p.x / CELL), floori(p.z / CELL)), []):
			if (one as Box).has(p.x, p.z, 2.4) if one is Box else Vector2(p.x - one.x, p.z - one.z).length() < ON_WAY:
				roads.bus_spaces.append(i)
				break


static func _put(cells: Dictionary, at: Vector2i, n: int, what: Variant) -> void:
	for x in range(-n, n + 1):
		for z in range(-n, n + 1):
			var cell := at + Vector2i(x, z)
			if not cells.has(cell):
				cells[cell] = []
			(cells[cell] as Array).append(what)


## What stands on the sidewalk, out of a chunk's rows of "things".
static func without_things(things: PackedFloat32Array, origin: Vector3, those: Array) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	for i in range(0, things.size(), ParisDetail.THING):
		var free := true
		for box: Box in those:
			free = free and not box.has(things[i + 1] + origin.x, things[i + 3] + origin.z, BENCH)
		if free:
			out.append_array(things.slice(i, i + ParisDetail.THING))
	return out


## The walls of the house that is gone, out of a chunk. Its cafes know theirs by its number.
static func without_house(d: Dictionary, origin: Vector3, those: Array) -> void:
	var walls: PackedFloat32Array = d["walls"]
	var gone := PackedByteArray()
	for i in range(0, walls.size(), ParisFacades.WALL):
		var free := true
		for box: Box in those:
			free = free and not (box.takes(Vector3(walls[i], walls[i + 1], walls[i + 2]) + origin) and box.takes(Vector3(walls[i + 3], walls[i + 4], walls[i + 5]) + origin))
		gone.append(0 if free else 1)
	without_walls(d, gone)


## Takes walls out of a chunk, those with a 1. Cafes know theirs by number.
static func without_walls(d: Dictionary, gone: PackedByteArray) -> void:
	var walls: PackedFloat32Array = d["walls"]
	var left := PackedFloat32Array()
	var number := PackedInt32Array()      # of each wall from now on
	for i in gone.size():
		number.append(left.size() / ParisFacades.WALL if gone[i] == 0 else -1)
		if gone[i] == 0:
			left.append_array(walls.slice(i * ParisFacades.WALL, (i + 1) * ParisFacades.WALL))
	d["walls"] = left
	var cafes: PackedFloat32Array = d["cafes"]
	var open := PackedFloat32Array()
	for i in range(0, cafes.size(), ParisDetail.CAFE):
		if number[int(cafes[i])] >= 0:
			var cafe := cafes.slice(i, i + ParisDetail.CAFE)
			cafe[0] = number[int(cafes[i])]
			open.append_array(cafe)
	d["cafes"] = open


## The cafes whose terrace lies in one of these, out of a chunk: without it they are shops like any other. Its tables go with the other things on the sidewalk.
static func without_terraces(d: Dictionary, origin: Vector3, those: Array) -> void:
	var cafes: PackedFloat32Array = d["cafes"]
	if cafes.is_empty():
		return
	var f := ParisFacades.new()
	var open := PackedFloat32Array()
	for i in range(0, cafes.size(), ParisDetail.CAFE):
		f.read(d["walls"], int(cafes[i]), d["homes"])
		var p := f.a + f.along * (cafes[i + 1] + cafes[i + 2] * 0.5) * f.bay + f.out * cafes[i + 5] * 0.6 + origin
		if not those.any(func(box: Box) -> bool: return box.has(p.x, p.z)):
			open.append_array(cafes.slice(i, i + ParisDetail.CAFE))
	d["cafes"] = open


## Rows that begin with a place, without those that lie in one of the boxes: people on the terraces of cafes sat in the air above the tracks. A cafe's guests follow each other in their list. Where at least half of those
## within `along` metres go, the others go too: its terrace is not there any more, and they would sit on nothing. After RailBed.lay, on any thread.
static func outside(rows: PackedFloat32Array, width: int, along := 0.0) -> PackedFloat32Array:
	var gone := {}
	for i in range(0, rows.size(), width):
		if RailBed.is_clear(Vector3(rows[i], 0.0, rows[i + 2]), BENCH):
			continue
		gone[i] = true
		var others := []
		var with_it := 1
		for step: int in [-width, width]:
			var k := i + step
			while k >= 0 and k < rows.size() and Vector2(rows[k] - rows[i], rows[k + 2] - rows[i + 2]).length() < along:
				others.append(k)
				with_it += int(not RailBed.is_clear(Vector3(rows[k], 0.0, rows[k + 2]), BENCH))
				k += step
		if with_it * 2 > others.size():
			for k: int in others:
				gone[k] = true
	var those := gone.keys()
	those.sort()
	var out := PackedFloat32Array()
	var from := 0
	for i: int in those:
		out.append_array(rows.slice(from, i))
		from = i + width
	out.append_array(rows.slice(from))
	return out


## The station in the trench is a little wider than the house that the footpaths go around: they keep to the middle of the sidewalk now.
static func _push_aside(roads: ParisRoads, line: RailLine, station: int) -> void:
	var middle := line.station_at[station]
	var done := {}
	for l: int in roads.links_near(line.at(middle, 0.0), 80.0):
		for end: int in [roads.links[l], roads.links[l + 1]]:
			if done.has(end):
				continue
			done[end] = true
			var p := roads.walk[end]
			var on := line.beside(Vector3(p.x, 0.0, p.y), middle)
			if on.x > middle + RailTrench.FROM - 1.0 and on.x < middle + RailTrench.wing(on.y) + 1.0 and absf(on.y) > RailTrench.SHELL - 0.6 and absf(on.y) < WALK:
				var q := line.at(on.x, WALK * signf(on.y))
				roads.walk[end] = Vector2(q.x, q.z)


## Paths of the street that lead over the last corner of a cutting, where it goes into a tunnel or gets narrower. They stood in the air there, because more ground is dug out than the map knows.
static func _push_out(roads: ParisRoads, line: RailLine) -> void:
	for row in line.dug:
		for way: float in [-1.0, 1.0]:
			var end := row.y if way > 0.0 else row.x
			var next := line.dug_at(end + way * 0.5)
			if next >= row.z or _is_open_end(line, end, way):
				continue
			var links := roads.links_near(line.at(end, 0.0), LINK)
			var pushed := {}
			for l in links:
				for k in 2:
					var node := roads.links[l + k]
					var here := _place(roads, line, node, end)
					var there := _place(roads, line, roads.links[l + 1 - k], end)
					var over := (end - here.x) * way
					if over <= 0.0 or over > CORNER or (there.x - end) * way <= 0.0:
						continue
					var off := absf(lerpf(here.y, there.y, over / absf(there.x - here.x)))
					if off > next and off < row.z:
						pushed[node] = here.y
						if (there.x - end) * way < BEHIND:
							pushed[roads.links[l + 1 - k]] = there.y
			# Whoever comes from beside the cutting must not cut the corner either.
			for l in links:
				for k in 2:
					var here := _place(roads, line, roads.links[l + 1 - k], end)
					if pushed.has(roads.links[l + k]) and absf(here.y) >= row.z and absf(here.y) < row.z + 2.0 and (end - here.x) * way > 0.0 and (end - here.x) * way < CORNER:
						pushed[roads.links[l + 1 - k]] = here.y
			for node: int in pushed:
				var p := line.at(end + way * BEHIND, pushed[node])
				roads.walk[node] = Vector2(p.x, p.z)


static func _place(roads: ParisRoads, line: RailLine, node: int, near: float) -> Vector2:
	return line.beside(Vector3(roads.walk[node].x, 0.0, roads.walk[node].y), near)


## Footpaths end before the closed boxes. A link that led through one leads from one of its ends to the same end now, and nobody is sent into it any more. All of them at once: what ends before one box may lie in the next.
static func _end_paths(roads: ParisRoads, those: Array[Box]) -> void:
	var gone := {}
	var ends := PackedInt32Array()        # of paths around them, all of them outside
	for box in those:
		var middle := box.from + box.way * box.long * 0.5
		for l: int in roads.links_near(Vector3(middle.x, 0.0, middle.y), box.long * 0.5 + LINK):
			var p := roads.walk[roads.links[l]]
			var q := roads.walk[roads.links[l + 1]]
			for k in 9:
				var at := p.lerp(q, k / 8.0)
				if box.has(at.x, at.y):
					gone[l] = true
					break
			for end: int in [roads.links[l], roads.links[l + 1]]:
				if not _is_in(those, roads.walk[end]):
					ends.append(end)
	for l: int in gone:
		_part(roads, roads.links[l], roads.links[l + 1])
		_part(roads, roads.links[l + 1], roads.links[l])
	# People begin their walk at any piece: one with both ends in there goes to the nearest end outside.
	for l: int in gone:
		var keep := -1
		for end: int in [roads.links[l], roads.links[l + 1]]:
			if not _is_in(those, roads.walk[end]):
				keep = end
		if keep < 0:
			var from := roads.walk[roads.links[l]]
			for end in ends:
				if keep < 0 or from.distance_squared_to(roads.walk[end]) < from.distance_squared_to(roads.walk[keep]):
					keep = end
		if keep >= 0:
			roads.links[l] = keep
			roads.links[l + 1] = keep


static func _is_in(those: Array[Box], p: Vector2) -> bool:
	for box in those:
		if box.has(p.x, p.y):
			return true
	return false


## Whoever is at `node` no longer goes to `other`, but the way they came from.
static func _part(roads: ParisRoads, node: int, other: int) -> void:
	var instead := -1
	for k in range(roads.ways_at[node], roads.ways_at[node + 1]):
		if roads.ways_to[k] != other:
			instead = k
	for k in range(roads.ways_at[node], roads.ways_at[node + 1]):
		if roads.ways_to[k] == other:
			roads.ways_to[k] = roads.ways_to[instead] if instead >= 0 else node
			roads.ways_arm[k] = roads.ways_arm[instead] if instead >= 0 else -1
