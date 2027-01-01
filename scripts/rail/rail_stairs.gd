class_name RailStairs
## Stairs in a sidewalk down to a station below ground which the baked map lacks (`ADDED` in tools/paris/rails.py: Picpus, Stalingrad, the ends of lines 3 and 5, and the two station houses of line 3bis, which stand over theirs). rails.bin has them as bake.py would have built them, and they go into
## their chunk when it is read, on worker threads: the hole, the steps with the stone around them, what people stand on and run against, and the ironwork.

const LOW_WALL := 0.25                    ## What the street survey has there is higher than this,
const ROW := 28                           ## Numbers for each (rails.added_to).
const AROUND := 0.5                       ## and may stand so far outside the new stone.

var corners := PackedVector2Array()       ## Of the hole (xz): right and left of the first step, seen on the way down, are the first and the last.
var house: RailRoom.Box                   ## What the house over them takes, or null (tools/paris/plumet.py). It stands in the place of a plain one on the baked map, which has to go.
var _slope := PackedVector3Array()        ## What one walks on, as far as one sees the sky.
var _v := PackedVector3Array()
var _n := PackedVector3Array()
var _c := PackedColorArray()
var _u := PackedVector2Array()
var _hit := PackedVector3Array()
var _things := PackedFloat32Array()


## Those of a line.
static func read(d: Dictionary) -> Array[RailStairs]:
	var out: Array[RailStairs] = []
	var rows: PackedFloat32Array = d.get("added", PackedFloat32Array())
	var at := Vector3i.ZERO
	for i in range(0, rows.size(), ROW):
		var one := RailStairs.new()
		for k in range(i + 3, i + 11, 2):
			one.corners.append(Vector2(rows[k], rows[k + 1]))
		for k in range(i + 11, i + 23, 3):
			one._slope.append(Vector3(rows[k], rows[k + 1], rows[k + 2]))
		if rows[i + 27] > 0.0:
			one.house = RailRoom.Box.new(Vector3(rows[i + 23], 0.0, rows[i + 24]), Vector3(rows[i + 25], 0.0, rows[i + 26]), rows[i + 27], true)
		var to := at + Vector3i(int(rows[i]) * 3, int(rows[i + 1]) * 3, int(rows[i + 2]) * ParisDetail.THING)
		one._v = (d["added_v"] as PackedVector3Array).slice(at.x, to.x)
		one._n = (d["added_n"] as PackedVector3Array).slice(at.x, to.x)
		one._c = (d["added_c"] as PackedColorArray).slice(at.x, to.x)
		one._u = (d["added_u"] as PackedVector2Array).slice(at.x, to.x)
		one._hit = (d["added_hit"] as PackedVector3Array).slice(at.y, to.y)
		one._things = (d["added_things"] as PackedFloat32Array).slice(at.z, to.z)
		at = to
		out.append(one)
	return out


func chunk() -> Vector2i:
	return Vector2i(((corners[0] + corners[2]) * 0.5 / City.CHUNK).floor())


## What must stay free: the stone, and the place before the first step.
func room() -> RailRoom.Box:
	var from := (corners[0] + corners[3]) * 0.5
	var to := (corners[1] + corners[2]) * 0.5
	var way := (to - from).normalized()
	from -= way * 2.2
	to += way * 0.3
	return RailRoom.Box.new(Vector3(from.x, 0.0, from.y), Vector3(to.x, 0.0, to.y), corners[0].distance_to(corners[3]) * 0.5 + 0.3, true)


## What is dug out for them.
func hole() -> RailCut.Hole:
	var out := RailCut.Hole.new()
	out.corners = corners
	out.bottom = Vector2.ONE * (_slope[2].y - 1.0)
	out.beside = Vector2(-1.0, -1.0)
	out.half = corners[0].distance_to(corners[3]) * 0.5
	out.box = Rect2(corners[0], Vector2.ZERO)
	for p in corners:
		out.box = out.box.expand(p)
	return out


## Into what a chunk's file holds. shift: from the city to the chunk.
func stand_in(d: Dictionary, shift: Vector3) -> void:
	_without_low_wall(d, shift)
	RailCut.dig(d, [hole()] as Array[RailCut.Hole], shift, [MeshBuilder.new(), MeshBuilder.new()])       # the stone stands where walls would come
	var v: PackedVector3Array = d["v"]
	var index: PackedInt32Array = d["i"]
	var first := v.size()
	for k in _v.size():
		v.append(_v[k] + shift)
		index.append(first + k)
	d["v"] = v
	d["i"] = index
	d["n"].append_array(_n)
	d["c"].append_array(_c)
	d["u"].append_array(_u)
	var hits: PackedVector3Array = d["hit"]
	for p in _hit:
		hits.append(p + shift)
	d["hit"] = hits


func _without_low_wall(d: Dictionary, shift: Vector3) -> void:
	var v: PackedVector3Array = d["v"]
	var index: PackedInt32Array = d["i"]
	var ground: int = d["ground"]
	var from := corners[0]
	var way := (corners[1] - from).normalized()
	var long := from.distance_to(corners[1])
	var wide := from.distance_to(corners[3])
	var across := (corners[3] - from) / wide
	var street := _slope[0].y + shift.y + LOW_WALL
	var out := PackedInt32Array()
	for i in range(0, ground * 3, 3):
		var inside := maxf(v[index[i]].y, maxf(v[index[i + 1]].y, v[index[i + 2]].y)) > street
		for k in 3:
			if inside:
				var q := Vector2(v[index[i + k]].x - shift.x, v[index[i + k]].z - shift.z) - from
				inside = absf(q.dot(way) - long * 0.5) < long * 0.5 + AROUND and absf(q.dot(across) - wide * 0.5) < wide * 0.5 + AROUND
		if not inside:
			out.append_array([index[i], index[i + 1], index[i + 2]])
	d["ground"] = out.size() / 3
	out.append_array(index.slice(ground * 3))
	d["i"] = out


## The ironwork, as rows of a chunk's "things".
func things(origin: Vector3) -> PackedFloat32Array:
	var out := _things.duplicate()
	for i in range(0, out.size(), ParisDetail.THING):
		out[i + 1] -= origin.x
		out[i + 2] -= origin.y
		out[i + 3] -= origin.z
	return out


## The heights to stand on of a sheet (ground_i_j.bin: 1/100 m, two to the metre, `row` in a row) go down with the steps. from: the place of its first number.
func settle(heights: PackedByteArray, from: Vector2, row: int) -> void:
	var plan := PackedVector2Array()
	var box := Rect2(Vector2(_slope[0].x, _slope[0].z), Vector2.ZERO)
	for p in _slope:
		plan.append(Vector2(p.x, p.z))
		box = box.expand(plan[-1])
	var n := (_slope[1] - _slope[0]).cross(_slope[2] - _slope[0])
	var rows := heights.size() / 2 / row
	for j in range(maxi(ceili((box.position.y - from.y) * 2.0), 0), mini(floori((box.end.y - from.y) * 2.0) + 1, rows)):
		for i in range(maxi(ceili((box.position.x - from.x) * 2.0), 0), mini(floori((box.end.x - from.x) * 2.0) + 1, row)):
			var p := from + Vector2(i, j) * 0.5
			if Geometry2D.is_point_in_polygon(p, plan):
				var y := _slope[0].y - ((p.x - _slope[0].x) * n.x + (p.y - _slope[0].z) * n.z) / n.y
				heights.encode_s16((j * row + i) * 2, roundi(y * 100.0))
