class_name RailRoom
## Keeps footpaths, parked cars and street furniture out of the stations, whose places were free on the baked map. `boxes` says where that is.

const BENCH := 0.45                       ## Half as deep as what stands on the sidewalk.
const CELL := 40.0
const ON_WAY := 4.2                       ## A parked car keeps so far from the points of a way, which lie up to 6 m apart.


## A piece of ground: the middle of both ends, and half its width. With `whole`, footpaths can't go around it but end there.
class Box:
	var from: Vector2
	var way: Vector2
	var long: float
	var half: float
	var whole: bool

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


## Of all stations. Each of the stairs in the middle of a boulevard is one, too.
static func boxes(lines: Array[RailLine]) -> Array[Box]:
	var out: Array[Box] = []
	for line in lines:
		for i in line.stations.size():
			if RailStation.has(line, i):
				var p := RailStation.pen(line, i, Vector3.ZERO)
				for f in RailStation.footprints(line, i):
					out.append(Box.new(p.at(f.x, 0.0, f.z), p.at(f.y, 0.0, f.z), f.w, RailStation.PLAN[line.stations[i]][0] == RailStation.HOUSE))
		var passy := PassyStation.extent(line)
		if passy != Vector2.ZERO:
			out.append(Box.new(line.at(passy.x - 1.0, 0.0), line.at(line.station_at[line.stations.find("Passy")] + PassyStation.BASE + 1.0, 0.0), PassyStation.KEEP_OFF, true))
			# A bush stood right before one of its doors.
			var door := PassyStation.bays(line)[PassyStation.DOOR]
			out.append(Box.new(line.at((door.x + door.y) * 0.5, -PassyStation.KEEP_OFF - 4.0), line.at((door.x + door.y) * 0.5, PassyStation.KEEP_OFF + 4.0), 1.5, false))
	return out


## When the map is opened.
static func clear(roads: ParisRoads, lines: Array[RailLine]) -> void:
	var those := boxes(lines)
	for box in those:
		if box.whole:
			_end_paths(roads, box)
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


## Footpaths end before the box. A link that led through it leads from one of its ends to the same end now, and nobody is sent into it any more.
static func _end_paths(roads: ParisRoads, box: Box) -> void:
	var middle := box.from + box.way * box.long * 0.5
	var gone := PackedInt32Array()
	for l: int in roads.links_near(Vector3(middle.x, 0.0, middle.y), box.long * 0.5 + 25.0):
		var p := roads.walk[roads.links[l]]
		var q := roads.walk[roads.links[l + 1]]
		for k in 9:
			var at := p.lerp(q, k / 8.0)
			if box.has(at.x, at.y):
				gone.append(l)
				break
	for l in gone:
		_part(roads, roads.links[l], roads.links[l + 1])
		_part(roads, roads.links[l + 1], roads.links[l])
	# A piece with both ends in there goes to an end of another one: people begin their walk at any of them.
	var outside := -1
	for turn in 2:
		for l in gone:
			var keep := outside
			for end: int in [roads.links[l], roads.links[l + 1]]:
				if not box.has(roads.walk[end].x, roads.walk[end].y):
					keep = end
					outside = end
			if keep >= 0:
				roads.links[l] = keep
				roads.links[l + 1] = keep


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
