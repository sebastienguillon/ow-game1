class_name ParisEdge
extends RefCounted
## What lies beyond the edge of the map, as tools/paris/holodeck.py worked it out: a ring of squares (as large as chunks) with the floor of
## the holodeck, and along every side of the map where one gets out and what the ground there looks like. HolodeckChunk builds the squares.

const CELL := 4.0                         ## Of the floor (m).
const CELLS := 50                         ## In a row of a square.
const FINE := 0.5                         ## Along the edge (m).
const SAMPLES := 401                      ## There, for each side.
const DEEP := 6.0                         ## So far down below the ground its walls go,
const ABOVE := 2.5                        ## and so far where a station of the métro lies below them (m).
const MARK := 1.2                         ## How far inside the edge the wall for everybody but the player stands (m).
const TO_MAP: Array[Vector2i] = [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]    ## The four ways a side can face.

var squares := {}                         ## Vector2i -> the number of a square of the ring.
var sides_of := {}                        ## Square -> PackedInt32Array: its sides on the map.
var sides_in := {}                        ## Chunk of the map -> PackedInt32Array: its sides on the ring.
var facing: PackedInt32Array              ## Side -> which of TO_MAP leads to the map.
var cuts := {}                            ## Chunk -> Vector4i: first of the triangles with planks, how many; first one of the wall, how many.
var looks: PackedByteArray                ## A pixel for every 50 cm of every side: tint, and 1 + surface + 16 * style.
var _floor: PackedByteArray               ## Heights in cm (16 bit), by square, row and place.
var _roof: PackedFloat32Array
var _rim: PackedByteArray                 ## Height of the floor along the edge...
var _ground: PackedByteArray              ## ...and of the ground.
var _open: PackedByteArray


static func open() -> ParisEdge:
	var e := ParisEdge.new()
	var d := ParisMap.read("holodeck.bin")
	var cells: PackedInt32Array = d["cells"]
	for i in range(0, cells.size(), 2):
		e.squares[Vector2i(cells[i], cells[i + 1])] = i / 2
	e._floor = d["floor"]
	e._roof = d["roof"]
	e._rim = d["rim"]
	e._ground = d["ground"]
	e._open = d["open"]
	e.looks = d["look"]
	var sides: PackedInt32Array = d["sides"]
	for i in sides.size() / 2:
		var k := Vector2i(cells[sides[i * 2] * 2], cells[sides[i * 2] * 2 + 1])
		var way := sides[i * 2 + 1]
		e.facing.append(way)
		for at: Array in [[e.sides_of, k], [e.sides_in, k + TO_MAP[way]]]:
			var list: PackedInt32Array = (at[0] as Dictionary).get(at[1], PackedInt32Array())
			list.append(i)
			at[0][at[1]] = list
	var rows: PackedInt32Array = d["cuts"]
	for i in range(0, rows.size(), 6):
		e.cuts[Vector2i(rows[i], rows[i + 1])] = Vector4i(rows[i + 2], rows[i + 3], rows[i + 4], rows[i + 5])
	return e


## The heights of a square's floor: rows from north to south of CELLS + 1 places.
func floor_of(square: Vector2i) -> PackedFloat32Array:
	return _heights(_floor, squares[square], (CELLS + 1) * (CELLS + 1))


## The height of its ceiling in the corners: north-west, north-east, south-west, south-east.
func roof_of(square: Vector2i) -> PackedFloat32Array:
	return _roof.slice(squares[square] * 4, squares[square] * 4 + 4)


func rim_of(side: int) -> PackedFloat32Array:
	return _heights(_rim, side, SAMPLES)


func ground_of(side: int) -> PackedFloat32Array:
	return _heights(_ground, side, SAMPLES)


## Whether one gets out at every place of a side.
func open_of(side: int) -> PackedByteArray:
	return _open.slice(side * SAMPLES, (side + 1) * SAMPLES)


static func _heights(from: PackedByteArray, number: int, count: int) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	out.resize(count)
	var at := number * count * 2
	for i in count:
		out[i] = from.decode_s16(at + i * 2) * 0.01
	return out


## Height of the floor at a place in the ring, or NAN outside.
func height(x: float, z: float) -> float:
	var number: int = squares.get(Vector2i(floori(x / City.CHUNK), floori(z / City.CHUNK)), -1)
	if number < 0:
		return NAN
	var u := fposmod(x, City.CHUNK) / CELL
	var v := fposmod(z, City.CHUNK) / CELL
	var i := mini(int(u), CELLS - 1)
	var j := mini(int(v), CELLS - 1)
	u -= i
	v -= j
	var at := (number * (CELLS + 1) * (CELLS + 1) + j * (CELLS + 1) + i) * 2
	var below := at + (CELLS + 1) * 2
	return lerpf(lerpf(_floor.decode_s16(at), _floor.decode_s16(at + 2), u), lerpf(_floor.decode_s16(below), _floor.decode_s16(below + 2), u), v) * 0.01


## A place on a side, seen from the corner of its square of the ring (`outside`) or of its chunk: `s` along it, `d` away from the edge, outwards.
func place(side: int, s: float, d: float, outside: bool) -> Vector3:
	var way := TO_MAP[facing[side]]
	var forward := way.x + way.y > 0
	var across := (City.CHUNK if forward == outside else 0.0) + (-d if forward else d)
	return Vector3(across, 0.0, s) if way.x != 0 else Vector3(s, 0.0, across)


## A pixel for each square around: green where the suburbs make room (the ring and the squares on both sides: houses stand across its border),
## red also where trees do (not on the map).
## Returns [the texture, the first square].
func mask() -> Array:
	var from := Vector2i(1 << 20, 1 << 20)
	var to := -from
	for k: Vector2i in squares:
		from = from.min(k)
		to = to.max(k)
	from -= Vector2i.ONE
	to += Vector2i.ONE
	var img := Image.create_empty(to.x - from.x + 1, to.y - from.y + 1, false, Image.FORMAT_RG8)
	for k: Vector2i in squares:
		for dz in range(-1, 2):
			for dx in range(-1, 2):
				var at := k + Vector2i(dx, dz) - from
				img.set_pixelv(at, Color(0.0 if City.paris.has_chunk(at + from) else 1.0, 1.0, 0.0))
	return [ImageTexture.create_from_image(img), from]


# --- For the chunks of the map (worker threads) ---------------------------------------------------

## Takes the planks at the edge and the wall behind them out of a chunk's file.
func clear(key: Vector2i, d: Dictionary) -> void:
	if not cuts.has(key):
		return
	var c: Vector4i = cuts[key]
	var index: PackedInt32Array = d["i"]
	var rest := index.slice(0, c.x * 3)
	rest.append_array(index.slice((c.x + c.y) * 3))
	d["i"] = rest
	var hit: PackedVector3Array = d["hit"]
	var kept := hit.slice(0, c.z * 3)
	kept.append_array(hit.slice((c.z + c.w) * 3))
	d["hit"] = kept


## What stands at the edge of a chunk instead. In `closed` a wall for everybody, where the river, a cutting or a house leaves the map; it has two sides.
## In `fence` one for all but the player, who does not feel Layers.EDGE.
func fences(key: Vector2i, closed: PackedVector3Array, fence: PackedVector3Array) -> void:
	for side: int in sides_in.get(key, PackedInt32Array()):
		var rim := rim_of(side)
		var ground := ground_of(side)
		var free := open_of(side)
		var out_ := -TO_MAP[facing[side]]
		var inward := Vector3(-out_.x, 0.0, -out_.y)
		var deep := ABOVE if _has_station(key) else DEEP
		var from := 0
		for k in range(1, SAMPLES):
			if free[k] != free[k - 1] or k == SAMPLES - 1 or k - from >= 80:
				if not (free[from] and free[k - 1]):
					_upright(closed, side, from, k, -0.01, rim, ground, inward, deep)
					_upright(closed, side, from, k, 0.0, rim, ground, -inward, deep)
				_upright(fence, side, from, k, -MARK, rim, ground, inward, deep)
				from = k


## Whether the platforms of a station lie below a chunk. At Maisons-Alfort they pass below the edge of the map, and its wall stood in their vault.
static func _has_station(key: Vector2i) -> bool:
	if City.paris == null:
		return false                      # a test that only reads the map's files
	for line in City.paris.rails:
		for i in line.stations.size():
			if line.station_open[i] == 2:
				for s: float in [-RailStation.LONG, 0.0, RailStation.LONG]:
					if City.chunk_of(line.at(line.station_at[i] + s, 0.0)) == key:
						return true
	return false


## A piece of wall between two samples, solid from the side that `towards` points to.
func _upright(into: PackedVector3Array, side: int, a: int, b: int, d: float, rim: PackedFloat32Array, ground: PackedFloat32Array, towards: Vector3, deep: float) -> void:
	var low := INF
	var high := -INF
	for k in range(a, b + 1, 4):
		low = minf(low, minf(rim[k], ground[k]))
		high = maxf(high, maxf(rim[k], ground[k]))
	var p := place(side, a * FINE, d, false)
	var q := place(side, b * FINE, d, false)
	quad(into, p + Vector3.UP * (low - deep), q + Vector3.UP * (low - deep), q + Vector3.UP * (high + 40.0), p + Vector3.UP * (high + 40.0), towards)


## Two triangles that turn clockwise, seen from where `towards` points to: only that side is solid.
static func quad(into: PackedVector3Array, a: Vector3, b: Vector3, c: Vector3, d: Vector3, towards: Vector3) -> void:
	if (b - a).cross(c - a).dot(towards) > 0.0:
		var t := b
		b = d
		d = t
	into.append(a)
	into.append(b)
	into.append(c)
	into.append(a)
	into.append(c)
	into.append(d)
