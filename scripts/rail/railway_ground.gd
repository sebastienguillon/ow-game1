class_name RailwayGround
## What the main lines of the railway change in the chunks of the map, when those are read (assets/paris/railway.bin, made by tools/paris/railway.py): the ground goes where a line lies in a cutting of its
## own or a station has its floors, with the roofs, trees and painted tracks of today, and gravel, rails, walls and ceilings come instead. All of it on the worker that reads the chunk.

const DOOR := 7
const ROW := 11                           ## Of a box: its kind, from which height to which, and its four corners (x, z).
enum { ALL, PAINTED, HOUSES, SOLID }      ## What goes out of a box: whatever stands there, the painted tracks, houses with trees and things, or what is solid (cut off along its edges).

const WOOD := Color(0.105, 0.086, 0.068)
const DEEP := -40.0                       ## A box that begins below that has no lower edge.

static var station := Vector3.INF         ## Where the Gare de Lyon is, or INF,
static var corner := Vector3.ZERO         ## where its axes begin,
static var along := Vector3.RIGHT         ## and the way they go: along the tracks and across them.
static var across := Vector3.BACK
static var doors := PackedFloat32Array()  ## The open ones in its front: from where to where across.
static var first_point := -1              ## People walk in the station from this point of ParisRoads.walk on (lay_paths), or -1,
static var train_doors := PackedFloat32Array()    ## and here are the doors of its trains where they stop, DOOR numbers each: the platform, the point of that door, the middle of its sill at the height of the rails, and which way one gets out (x, z).
static var _levels := PackedInt32Array()  ## The floors in the grid of the heights to stand on: row, from, to, height in cm.
static var _ways := {}                    ## The ways of the people, until the footpaths have them.
static var _chunks := {}                  ## Chunk -> what railway.bin has for it, packed.


## Before the first chunk is read.
static func lay(d: Dictionary) -> void:
	_chunks.clear()
	station = d["station"][0]
	corner = d["station"][1]
	along = d["station"][2]
	across = d["station"][3]
	doors = d["doors"]
	first_point = -1
	train_doors = d["train_doors"]
	_levels = d["levels"]
	_ways = {"walk": d["walk"], "links": d["links"], "gone": d["gone"]}
	var chunks: Dictionary = d["chunks"]
	for name: String in chunks:
		var at := name.split("_")
		_chunks[Vector2i(int(at[0]), int(at[1]))] = chunks[name]


## In the invented city, and for tests.
static func forget() -> void:
	_chunks.clear()
	first_point = -1
	train_doors = PackedFloat32Array()
	_levels = PackedInt32Array()
	_ways = {}
	station = Vector3.INF


## The ways of the people in the station take the place of the footpaths that cross it on today's map (tools/paris/railway_people.py). Before those are put in order.
static func lay_paths(roads: ParisRoads) -> void:
	if _ways.is_empty():
		return
	var gone: PackedInt32Array = _ways["gone"]
	var links := roads.links
	for i in range(0, gone.size(), 3):
		var k := gone[i] * 3
		if k + 2 >= links.size() or links[k] != gone[i + 1] or links[k + 1] != gone[i + 2]:
			push_warning("The ways in the Gare de Lyon are those of another roads.bin: run tools/paris/railway.py")
			return
	var first := roads.walk.size()
	roads.walk.append_array(_ways["walk"])
	var ours: PackedInt32Array = _ways["links"]
	var count := ours.size() / 2
	# Each takes the number of one that goes. People begin their walk on any piece, so none may be left without one.
	var at := links.size()
	links.resize(at + maxi(count - gone.size() / 3, 0) * 3)
	for i in maxi(count, gone.size() / 3):
		var k := gone[i * 3] * 3 if i * 3 < gone.size() else at + (i - gone.size() / 3) * 3
		for e in 2:
			var n := ours[(i % count) * 2 + e]
			links[k + e] = n if n >= 0 else first - 1 - n
		links[k + 2] = -1
	roads.links = links
	first_point = first
	_ways = {}


## The heights to stand on of a sheet, as in RailStairs.settle: those of the floors. from: the place of its first number; corner: that of the map.
static func settle(heights: PackedByteArray, from: Vector2, map_corner: Vector2, row: int) -> void:
	var i0 := roundi((from.x - map_corner.x) * 2.0 - 0.5)
	var j0 := roundi((from.y - map_corner.y) * 2.0 - 0.5)
	var rows := heights.size() / 2 / row
	for k in range(0, _levels.size(), 4):
		var j := _levels[k] - j0
		if j < 0 or j >= rows:
			continue
		var y := _levels[k + 3]
		for i in range(maxi(_levels[k + 1] - i0, 0), mini(_levels[k + 2] - i0, row - 1) + 1):
			heights.encode_s16((j * row + i) * 2, y)


static func has(key: Vector2i) -> bool:
	return _chunks.has(key)


static func changes(key: Vector2i) -> Dictionary:
	var packed: PackedByteArray = _chunks[key]
	return bytes_to_var(packed.slice(4).decompress(packed.decode_u32(0), FileAccess.COMPRESSION_DEFLATE))


## Takes houses, trees and things out of what a chunk's file holds.
static func tidy(key: Vector2i, d: Dictionary) -> void:
	if not _chunks.has(key):
		return
	var those := _boxes(changes(key).get("clear", PackedFloat32Array()), HOUSES)
	if those.is_empty():
		return
	for what: Array in [["trees", ParisChunks.TREE, 0], ["things", ParisDetail.THING, 1]]:
		var rows: PackedFloat32Array = d[what[0]]
		var left := PackedFloat32Array()
		for i in range(0, rows.size(), what[1]):
			var k: int = i + what[2]
			if not _in_any(those, Vector3(rows[k], rows[k + 1], rows[k + 2])):
				left.append_array(rows.slice(i, i + what[1]))
		d[what[0]] = left
	# A house goes with most of its walls.
	var walls: PackedFloat32Array = d["walls"]
	var inside := {}
	var count := {}
	for i in range(0, walls.size(), ParisFacades.WALL):
		var home := int(walls[i + 7])
		count[home] = count.get(home, 0) + 1
		var middle := Vector3(walls[i] + walls[i + 3], 2.0 * maxf(walls[i + 1], walls[i + 4]), walls[i + 2] + walls[i + 5]) * 0.5
		if _in_any(those, middle):
			inside[home] = inside.get(home, 0) + 1
	var gone := PackedByteArray()
	gone.resize(walls.size() / ParisFacades.WALL)
	for i in gone.size():
		var home := int(walls[i * ParisFacades.WALL + 7])
		gone[i] = 1 if inside.get(home, 0) * 2 > count[home] else 0
	if gone.has(1):
		RailRoom.without_walls(d, gone)


## The sleepers below the rails, which one sees from close by only.
static func add_detail(key: Vector2i, mb: MeshBuilder) -> void:
	if not _chunks.has(key):
		return
	var rows: PackedFloat32Array = changes(key).get("sleepers", PackedFloat32Array())
	var finish := Vector2(0.9, ParisDetail.PAINTED)
	for i in range(0, rows.size(), 4):
		# No two alike: where tracks meet they lie across each other, and at one height they would flicker.
		var by := fposmod(rows[i] * 7.13 + rows[i + 2] * 3.71, 1.0)
		var at := Vector3(rows[i], rows[i + 1] + 0.016 + 0.014 * by, rows[i + 2])
		var ahead := Vector3(cos(rows[i + 3]), 0.0, sin(rows[i + 3])) * 0.125
		var aside := Vector3(-ahead.z, 0.0, ahead.x) * (10.2 + 0.4 * by)
		mb.add_quad(at - ahead - aside, at - ahead + aside, at + ahead + aside, at + ahead - aside, Vector3.UP, WOOD * (0.75 + 0.5 * fposmod(by * 17.0, 1.0)), Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, finish)


static func stand_in(key: Vector2i, d: Dictionary) -> void:
	if not _chunks.has(key):
		return
	var all := changes(key)
	var rows: PackedFloat32Array = all.get("clear", PackedFloat32Array())
	_dig(d, _boxes(all.get("holes", PackedFloat32Array()), ALL))
	_clear(d, _boxes(rows, ALL), _boxes(rows, PAINTED))
	var solid := _boxes(rows, SOLID)
	if not solid.is_empty():
		d["hit"] = _open(d["hit"], solid)
	if all.has("v"):
		var v: PackedVector3Array = d["v"]
		var first := v.size()
		v.append_array(all["v"])
		d["v"] = v
		for name: String in ["n", "c", "u"]:
			var a: Variant = d[name]
			a.append_array(all[name])
			d[name] = a
		var index: PackedInt32Array = d["i"]
		var more: PackedInt32Array = all["i"]
		var at := index.size()
		index.resize(at + more.size())
		for i in more.size():
			index[at + i] = more[i] + first
		d["i"] = index
	if all.has("hit"):
		var hits: PackedVector3Array = d["hit"]
		hits.append_array(all["hit"])
		d["hit"] = hits


## One of the boxes: upright, on four corners.
class Box:
	var low := 0.0
	var high := 0.0
	var corners := PackedVector2Array()   ## Around it, so that its inside lies on the left of each side seen in the plan (x to the right, z up).
	var from := Vector2.ZERO
	var to := Vector2.ZERO

	## Less than 0 outside, by how far.
	func depth(x: float, z: float) -> float:
		var out := INF
		for k in 4:
			var a := corners[k]
			var s := corners[(k + 1) % 4] - a
			out = minf(out, s.x * (z - a.y) - s.y * (x - a.x))
		return out


static func _boxes(rows: PackedFloat32Array, kind: int) -> Array[Box]:
	var out: Array[Box] = []
	for i in range(0, rows.size(), ROW):
		if int(rows[i]) != kind:
			continue
		var b := Box.new()
		b.low = rows[i + 1]
		b.high = rows[i + 2]
		for k in 4:
			b.corners.append(Vector2(rows[i + 3 + k * 2], rows[i + 4 + k * 2]))
		var turn := 0.0
		for k in 4:
			turn += b.corners[k].cross(b.corners[(k + 1) % 4])
		if turn < 0.0:
			b.corners.reverse()
		b.from = b.corners[0]
		b.to = b.corners[0]
		for q in b.corners:
			b.from = b.from.min(q)
			b.to = b.to.max(q)
		out.append(b)
	return out


static func _in_any(those: Array[Box], p: Vector3) -> bool:
	for b in those:
		if p.y > b.low and p.y < b.high and p.x > b.from.x and p.x < b.to.x and p.z > b.from.y and p.z < b.to.y and b.depth(p.x, p.z) > 0.0:
			return true
	return false


## The ground goes out of these boxes, below a street that passes above only up to the box's upper edge. Where a street passes below the tracks the box has a lower edge, too: whatever reaches below that stays,
## and what faces down, because it is the ceiling of that street.
static func _dig(d: Dictionary, those: Array[Box]) -> void:
	if those.is_empty():
		return
	var v: PackedVector3Array = d["v"]
	var n: PackedVector3Array = d["n"]
	var c: PackedColorArray = d["c"]
	var u: PackedVector2Array = d["u"]
	var index: PackedInt32Array = d["i"]
	var ground: int = d["ground"]
	var from := those[0].from
	var to := those[0].to
	for b in those:
		from = from.min(b.from)
		to = to.max(b.to)
	var out := PackedInt32Array()
	for i in range(0, ground * 3, 3):
		var p := v[index[i]]
		var q := v[index[i + 1]]
		var r := v[index[i + 2]]
		var lo := Vector2(minf(p.x, minf(q.x, r.x)), minf(p.z, minf(q.z, r.z)))
		var hi := Vector2(maxf(p.x, maxf(q.x, r.x)), maxf(p.z, maxf(q.z, r.z)))
		if hi.x <= from.x or lo.x >= to.x or hi.y <= from.y or lo.y >= to.y:
			out.append_array([index[i], index[i + 1], index[i + 2]])
			continue
		var least := minf(p.y, minf(q.y, r.y))
		var most := maxf(p.y, maxf(q.y, r.y))
		var parts: Array[PackedVector3Array] = [PackedVector3Array([p, q, r])]
		var cut := false
		for b in those:
			if hi.x <= b.from.x or lo.x >= b.to.x or hi.y <= b.from.y or lo.y >= b.to.y or least < b.low or least >= b.high - 0.01 \
					or (b.low > DEEP and n[index[i]].y < -0.3):
				continue
			var next: Array[PackedVector3Array] = []
			for one in parts:
				cut = _outside(one, b, next, most > b.high) or cut
			parts = next
		if not cut:
			out.append_array([index[i], index[i + 1], index[i + 2]])
			continue
		for one in parts:
			var first := v.size()
			for w in one:
				var s := RailCut._shares(w, p, q, r)
				v.append(w)
				n.append((n[index[i]] * s.x + n[index[i + 1]] * s.y + n[index[i + 2]] * s.z).normalized())
				c.append(c[index[i]] * s.x + c[index[i + 1]] * s.y + c[index[i + 2]] * s.z)
				u.append(u[index[i]])
			for k in range(1, one.size() - 1):
				if (one[k] - one[0]).cross(one[k + 1] - one[0]).length_squared() > 0.000004:
					out.append_array([first, first + k, first + k + 1])
	d["ground"] = out.size() / 3
	out.append_array(index.slice(ground * 3))
	d["i"] = out
	d["v"] = v
	d["n"] = n
	d["c"] = c
	d["u"] = u


## Puts what of a polygon lies outside a box into `out`. False if nothing of it lies inside: then it is put there whole. heights: cut off at the box's top and bottom, too.
static func _outside(p: PackedVector3Array, b: Box, out: Array[PackedVector3Array], heights: bool) -> bool:
	var inside := p
	var left: Array[PackedVector3Array] = []
	for k in (6 if heights else 4):
		var near := PackedVector3Array()
		var far := PackedVector3Array()
		var a := Vector2.ZERO
		var s := Vector2.ZERO
		if k < 4:
			a = b.corners[k]
			s = (b.corners[(k + 1) % 4] - a).normalized()
		for i in inside.size():
			var e := inside[i]
			var f := inside[(i + 1) % inside.size()]
			var de := s.x * (e.z - a.y) - s.y * (e.x - a.x) if k < 4 else (e.y - b.low if k == 4 else b.high - e.y)
			var df := s.x * (f.z - a.y) - s.y * (f.x - a.x) if k < 4 else (f.y - b.low if k == 4 else b.high - f.y)
			if de >= 0.0:
				near.append(e)
			if de <= 0.0:
				far.append(e)
			if de * df < 0.0:
				var w := e.lerp(f, de / (de - df))
				near.append(w)
				far.append(w)
		if near.size() < 3:
			out.append(p)
			return false
		if far.size() > 2:
			left.append(far)
		inside = near
	# A sliver along an edge is none.
	var size := 0.0
	for i in range(1, inside.size() - 1):
		size += (inside[i] - inside[0]).cross(inside[i + 1] - inside[0]).length()
	if size < 0.0004:
		out.append(p)
		return false
	out.append_array(left)
	return true


static func _clear(d: Dictionary, those: Array[Box], painted: Array[Box]) -> void:
	if those.is_empty() and painted.is_empty():
		return
	var v: PackedVector3Array = d["v"]
	var n: PackedVector3Array = d["n"]
	var index: PackedInt32Array = d["i"]
	var ground := int(d["ground"]) * 3
	var out := index.slice(0, ground)
	for i in range(ground, index.size(), 3):
		var m := (v[index[i]] + v[index[i + 1]] + v[index[i + 2]]) / 3.0
		if _in_any(those, m) or (n[index[i]].y > 0.9 and _in_any(painted, m)):
			continue
		out.append(index[i])
		out.append(index[i + 1])
		out.append(index[i + 2])
	d["i"] = out


## Cuts these boxes out of triangles that are only solid.
static func _open(hits: PackedVector3Array, those: Array[Box]) -> PackedVector3Array:
	var out := PackedVector3Array()
	for i in range(0, hits.size(), 3):
		var lo := hits[i].min(hits[i + 1]).min(hits[i + 2])
		var hi := hits[i].max(hits[i + 1]).max(hits[i + 2])
		var parts: Array[PackedVector3Array] = [hits.slice(i, i + 3)]
		for b in those:
			if hi.x <= b.from.x or lo.x >= b.to.x or hi.z <= b.from.y or lo.z >= b.to.y or hi.y <= b.low or lo.y >= b.high:
				continue
			var next: Array[PackedVector3Array] = []
			for one in parts:
				_outside(one, b, next, true)
			parts = next
		for one in parts:
			for k in range(1, one.size() - 1):
				out.append_array([one[0], one[k], one[k + 1]])
	return out
