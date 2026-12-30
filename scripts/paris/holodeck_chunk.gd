class_name HolodeckChunk
extends CityChunk
## A square of the holodeck around the map (see Holodeck): floor, outer wall and ceiling in one mesh. ChunkManager loads it like a chunk.
##
## UV: metres along the edge of the map and away from it; for walls and ceiling, UV.x: how much of the holodeck there must be before one sees
## them (Holodeck.strength): first the wall from the foot to the top, then the ceiling towards the city. UV2.x: the side of the map it lies on, for the colours of the ground there (-1: none).
## UV2.y: 0 floor, 1 a wall across x, 2 a wall across z, 3 the ceiling.

const NONE := Vector2(-1.0, 0.0)
const WALL_DONE := 0.45           ## Holodeck.strength at which the wall stands and the ceiling begins.

var curtains := {}                ## Vector2i, the way to the next square of the ring -> [ArrayMesh, RID]. Closes the view where that is not loaded.
var _v := PackedVector3Array()
var _uv := PackedVector2Array()
var _uv2 := PackedVector2Array()


## Runs on a worker thread.
static func build(square: Vector2i) -> HolodeckChunk:
	var ch := HolodeckChunk.new()
	ch.key = square
	ch.origin = Vector3(square.x, 0.0, square.y) * City.CHUNK
	ch._build(City.paris.edge)
	return ch


func _build(edge: ParisEdge) -> void:
	var y := edge.floor_of(key)
	var roof := edge.roof_of(key)
	var sides: PackedInt32Array = edge.sides_of.get(key, PackedInt32Array())
	var side := int(City.CHUNK / ParisChunks.HIT_CELL)
	for i in side * side:
		hits.append(PackedVector3Array())
	_floor(edge, sides, y)
	for i in range(0, _v.size(), 3):
		ParisChunks._hit(hits, side, _v[i], _v[i + 1], _v[i + 2])
	for s in sides:
		_skirt(edge, s)
	_ceiling(roof)
	for way in ParisEdge.TO_MAP:
		var next := key + way
		if City.paris.has_chunk(next):
			continue
		if not edge.squares.has(next):
			_wall(way, y, roof)
			_stop(way, y, roof, side)
	base_mesh = _mesh()
	for way in ParisEdge.TO_MAP:
		if edge.squares.has(key + way):
			_wall(way, y, roof)
			curtains[way] = [_mesh(), RID()]


func _mesh() -> ArrayMesh:
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = _v
	arrays[Mesh.ARRAY_TEX_UV] = _uv
	arrays[Mesh.ARRAY_TEX_UV2] = _uv2
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	m.surface_set_material(0, Holodeck.material())
	_v = PackedVector3Array()
	_uv = PackedVector2Array()
	_uv2 = PackedVector2Array()
	return m


func _ceiling(roof: PackedFloat32Array) -> void:
	const PIECES := 10
	var near: Array[Vector2i] = []
	for dz in range(-1, 2):
		for dx in range(-1, 2):
			if City.paris.has_chunk(key + Vector2i(dx, dz)):
				near.append(Vector2i(dx, dz))
	var at := PackedVector3Array()
	var uv := PackedVector2Array()
	for j in PIECES + 1:
		for i in PIECES + 1:
			var u := float(i) / PIECES
			var v := float(j) / PIECES
			at.append(Vector3(u * City.CHUNK, lerpf(lerpf(roof[0], roof[1], u), lerpf(roof[2], roof[3], u), v), v * City.CHUNK))
			var gap := 1.0
			for k in near:
				gap = minf(gap, Vector2(maxf(maxf(k.x - u, u - k.x - 1.0), 0.0), maxf(maxf(k.y - v, v - k.y - 1.0), 0.0)).length())
			uv.append(Vector2(lerpf(0.95, WALL_DONE, gap), 0.0))
	for j in PIECES:
		for i in PIECES:
			var a := j * (PIECES + 1) + i
			for k: int in [a, a + 1, a + PIECES + 2, a, a + PIECES + 2, a + PIECES + 1]:
				_point(at[k], uv[k], Vector2(-1.0, 3.0))


func _point(p: Vector3, uv: Vector2, uv2: Vector2) -> void:
	_v.append(p)
	_uv.append(uv)
	_uv2.append(uv2)


## `foot` and `top`: UV of the first two corners and of the others.
func _quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, foot: Vector2, top: Vector2, uv2: Vector2) -> void:
	_point(a, foot, uv2)
	_point(b, foot, uv2)
	_point(c, top, uv2)
	_point(a, foot, uv2)
	_point(c, top, uv2)
	_point(d, top, uv2)


## The floor, clockwise seen from above. Its row at the edge of the map has a point every 50 cm, to meet the ground there.
func _floor(edge: ParisEdge, sides: PackedInt32Array, y: PackedFloat32Array) -> void:
	const N := ParisEdge.CELLS
	var rims: Array[PackedFloat32Array] = []
	for s in sides:
		rims.append(edge.rim_of(s))
	var at := PackedVector3Array()
	at.resize(4)
	for j in N:
		for i in N:
			var row := j * (N + 1) + i
			at[0] = Vector3(i, 0.0, j) * ParisEdge.CELL + Vector3(0.0, y[row], 0.0)
			at[1] = Vector3(i + 1, 0.0, j) * ParisEdge.CELL + Vector3(0.0, y[row + 1], 0.0)
			at[2] = Vector3(i + 1, 0.0, j + 1) * ParisEdge.CELL + Vector3(0.0, y[row + N + 2], 0.0)
			at[3] = Vector3(i, 0.0, j + 1) * ParisEdge.CELL + Vector3(0.0, y[row + N + 1], 0.0)
			# The nearest side of the map.
			var best := -1
			var away := N
			for k in sides.size():
				var gap := _cells_to(edge.facing[sides[k]], i, j)
				if gap < away:
					away = gap
					best = k
			if best < 0:
				for k: int in [0, 1, 2, 0, 2, 3]:
					_point(at[k], Vector2.ZERO, NONE)
				continue
			var way := edge.facing[sides[best]]
			var look := Vector2(sides[best], 0.0)
			if away > 0:
				for k: int in [0, 1, 2, 0, 2, 3]:
					_point(at[k], _along(way, at[k]), look)
				continue
			# at[near], then clockwise at[near + 1], lie on the edge.
			var near: int = [1, 3, 2, 0][way]
			var a := at[near]
			var b := at[(near + 1) % 4]
			var c := at[(near + 2) % 4]
			var d := at[(near + 3) % 4]
			var first := roundi(_along(way, a).x / ParisEdge.FINE)
			var turn := signi(roundi(_along(way, b).x / ParisEdge.FINE) - first)
			var last := a
			for k in 8:
				var p := a.lerp(b, (k + 1) / 8.0)
				p.y = rims[best][first + turn * (k + 1)]
				if k == 0:
					last.y = rims[best][first]
				var far := d if k < 4 else c
				for q: Vector3 in [last, p, far]:
					_point(q, _along(way, q), look)
				if k == 3:
					for q: Vector3 in [p, c, d]:
						_point(q, _along(way, q), look)
				last = p


static func _cells_to(way: int, i: int, j: int) -> int:
	return [ParisEdge.CELLS - 1 - i, i, ParisEdge.CELLS - 1 - j, j][way]


## Metres along the edge and away from it.
static func _along(way: int, p: Vector3) -> Vector2:
	match way:
		0: return Vector2(p.z, City.CHUNK - p.x)
		1: return Vector2(p.z, p.x)
		2: return Vector2(p.x, City.CHUNK - p.z)
	return Vector2(p.x, p.z)


## Closes what is left between the floor and the ground of the map, and reaches a little below both. Up to the height of a curb it looks like the
## ground: black pixels showed along the edge in between.
func _skirt(edge: ParisEdge, s: int) -> void:
	var rim := edge.rim_of(s)
	var ground := edge.ground_of(s)
	var uv2 := Vector2(-1.0, 1.0 if edge.facing[s] < 2 else 2.0)
	for k in ParisEdge.SAMPLES - 1:
		var a := edge.place(s, k * ParisEdge.FINE, 0.0, true)
		var b := edge.place(s, (k + 1) * ParisEdge.FINE, 0.0, true)
		a.y = maxf(rim[k], ground[k])
		b.y = maxf(rim[k + 1], ground[k + 1])
		var c := Vector3(b.x, minf(rim[k + 1], ground[k + 1]) - 0.4, b.z)
		var d := Vector3(a.x, minf(rim[k], ground[k]) - 0.4, a.z)
		if a.y - d.y < 0.65 and b.y - c.y < 0.65:
			var u := Vector2((k + 0.5) * ParisEdge.FINE, 0.0)
			_quad(a, b, c, d, u, u, Vector2(s, 0.0))
		else:
			_quad(a, b, c, d, Vector2.ZERO, Vector2.ZERO, uv2)


## The wall on the side that `way` leads to, from the floor to the ceiling.
func _wall(way: Vector2i, y: PackedFloat32Array, roof: PackedFloat32Array) -> void:
	const N := ParisEdge.CELLS
	var uv2 := Vector2(-1.0, 1.0 if way.x != 0 else 2.0)
	for k in N:
		var p := _border(way, k, y, roof)
		var q := _border(way, k + 1, y, roof)
		_quad(p[0], q[0], q[1], p[1], Vector2.ZERO, Vector2(WALL_DONE, 0.0), uv2)


## Foot and top of a wall at the k-th point of its floor.
static func _border(way: Vector2i, k: int, y: PackedFloat32Array, roof: PackedFloat32Array) -> Array[Vector3]:
	const N := ParisEdge.CELLS
	var i := k if way.x == 0 else (N if way.x > 0 else 0)
	var j := k if way.y == 0 else (N if way.y > 0 else 0)
	var foot := Vector3(i * ParisEdge.CELL, y[j * (N + 1) + i], j * ParisEdge.CELL)
	var u := float(i) / N
	var v := float(j) / N
	return [foot, Vector3(foot.x, lerpf(lerpf(roof[0], roof[1], u), lerpf(roof[2], roof[3], u), v), foot.z)]


## What one runs into there.
func _stop(way: Vector2i, y: PackedFloat32Array, roof: PackedFloat32Array, side: int) -> void:
	for k in range(0, ParisEdge.CELLS, 10):
		var p := _border(way, k, y, roof)
		var q := _border(way, k + 10, y, roof)
		var faces := PackedVector3Array()
		ParisEdge.quad(faces, p[0] + Vector3.DOWN * 20.0, q[0] + Vector3.DOWN * 20.0, q[1], p[1], Vector3(-way.x, 0.0, -way.y))
		for i in range(0, 6, 3):
			ParisChunks._hit(hits, side, faces[i], faces[i + 1], faces[i + 2])


func show(scenario: RID, _cast_shadows := true) -> void:
	var xf := Transform3D(Basis.IDENTITY, origin)
	_always.append(_instance(base_mesh.get_rid(), scenario, xf, false))
	for way: Vector2i in curtains:
		curtains[way][1] = _instance((curtains[way][0] as ArrayMesh).get_rid(), scenario, xf, false)


func dispose() -> void:
	for way: Vector2i in curtains:
		if (curtains[way][1] as RID).is_valid():
			RenderingServer.free_rid(curtains[way][1])
	curtains.clear()
	super()
