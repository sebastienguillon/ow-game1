class_name ParisChunks
extends RefCounted
## Turns the files of ParisMap into CityChunks. Runs on worker threads.

const HIT_CELL := 50.0        ## The ground's collision comes in squares of this size.
const TREE_RANGE := 1700.0    ## Trees are drawn up to here (m).
const CHUNK_FORMAT := Mesh.ARRAY_CUSTOM_R_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT
const TREE := 6               ## Numbers per tree in a file: place, height, half width of its crown, kind.
## Height and half width of the crowns of the models, by kind, as in tools/paris/parks.py.
const TREE_SIZES := [Vector2(6.9, 2.05), Vector2(11.0, 3.6), Vector2(15.0, 4.3)]


static func warm_up() -> void:
	ParisDetail.make_modules()
	ParisPosters.warm_up()
	RailStation.warm_up()
	Look.thing_mesh("tiny")


static func build(key: Vector2i) -> CityChunk:
	var ch := CityChunk.new()
	ch.key = key
	ch.origin = Vector3(key.x, 0.0, key.y) * City.CHUNK
	var d := ParisMap.read_chunk(key)
	ParisMap.stash_detail(key, d)
	City.paris.edge.clear(key, d)
	ParisPosters.stand_in(key, d)
	RingRoof.stand_in(key, d)
	RailBed.stand_in(key, d)
	RailwayGround.stand_in(key, d)
	ch.base_mesh = static_mesh(d)
	ch.mesh = flat_walls(d["walls"], d["homes"], false)
	ch.court_mesh = flat_walls(d["walls"], d["homes"], true)
	ParisFacades.new().block_view(d["walls"], d["homes"], ch.occluder_vertices, ch.occluder_indices)
	ch.tree_range = TREE_RANGE
	ch.hits = _hits(d)
	var closed := PackedVector3Array()
	City.paris.edge.fences(key, closed, ch.fence)
	for i in range(0, closed.size(), 3):
		_hit(ch.hits, int(City.CHUNK / HIT_CELL), closed[i], closed[i + 1], closed[i + 2])
	plant(d["trees"], ch)
	var things: PackedFloat32Array = d["things"]
	for i in range(0, things.size(), ParisDetail.THING):
		var p := Vector3(things[i + 1], things[i + 2], things[i + 3])
		match ParisDetail.KINDS[int(things[i])]:
			"lantern", "mast":
				ch.trunks.append(p + Vector3.UP * 1.6)
			"morris", "wallace":
				ch.boxes.append_array([p + Vector3.UP * 1.5, Vector3(1.1, 3.0, 1.1)])
			"kiosk":
				ch.boxes.append_array([p + Vector3.UP * 1.5, Vector3(2.4, 3.0, 2.4)])
			"cafe", "planter":
				ch.boxes.append_array([p + Vector3.UP * 0.4, Vector3(0.95, 0.8, 0.95) if ParisDetail.KINDS[int(things[i])] == "cafe" else Vector3(0.5, 0.8, 0.5)])
			"bench":
				ch.boxes.append_array([p + Vector3.UP * 0.35, Vector3(0.9, 0.7, 0.9)])
	return ch


## The trees of a file.
static func plant(rows: PackedFloat32Array, ch: CityChunk, specks_only := false) -> void:
	var trees: Array = []
	for i in range(0, rows.size(), TREE):
		trees.append(tree_at(rows, i, ch.origin))
	if not trees.is_empty():
		ChunkBuilder.add_trees(trees, ch, specks_only)


## How the tree with its numbers from `i` on stands, in a chunk at `origin`.
static func tree_at(rows: PackedFloat32Array, i: int, origin: Vector3) -> Dictionary:
	var p := Vector3(rows[i], rows[i + 1], rows[i + 2])
	var kind := int(rows[i + 5])
	var size: Vector2 = TREE_SIZES[kind]
	var seed_ := absf(fmod(p.x * 12.9898 + p.z * 78.233, 1.0))
	return {"pos": p + origin, "yaw": seed_ * TAU, "kind": kind, "scale": rows[i + 3] / size.x, "wide": rows[i + 4] / size.y,
		"color": City.TREE_COLORS[int(seed_ * 3.99)]}


## `which`: ending of the names in the file, when it holds several meshes.
static func static_mesh(d: Dictionary, which := "") -> ArrayMesh:
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = d["v" + which]
	arrays[Mesh.ARRAY_NORMAL] = d["n" + which]
	arrays[Mesh.ARRAY_COLOR] = d["c" + which]
	arrays[Mesh.ARRAY_TEX_UV2] = d["u" + which]
	arrays[Mesh.ARRAY_INDEX] = d["i" + which]
	var pieces := d.has("of")               # The chunks of its points: seen from afar.
	if pieces:
		arrays[Mesh.ARRAY_CUSTOM1] = d["of"]
	var flags := Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES | (CHUNK_FORMAT if pieces else 0)
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {}, flags)
	m.surface_set_material(0, ParisLook.far_material() if pieces else ParisLook.material())
	return m


## The walls on the street, all the others (`courts`), every wall merged (`all`), or seen from afar (`chunk_of`).
static func flat_walls(walls: PackedFloat32Array, homes: PackedFloat32Array, courts: bool, chunk_of := PackedInt32Array(), all := false) -> ArrayMesh:
	var pieces := not chunk_of.is_empty()
	var arrays := ParisFacades.new().flat(walls, homes, courts, chunk_of, all)
	if arrays.is_empty():
		return null
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {},
		Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES | (Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT) | (CHUNK_FORMAT if pieces else 0))
	m.surface_set_material(0, ParisLook.far_wall_material() if pieces else ParisLook.wall_material())
	return m


## Triangles to collide with, in squares: the ground, and the walls.
static func _hits(d: Dictionary) -> Array[PackedVector3Array]:
	var side := int(City.CHUNK / HIT_CELL)
	var out: Array[PackedVector3Array] = []
	for i in side * side:
		out.append(PackedVector3Array())
	# The ground comes first among the triangles that one sees.
	var points: PackedVector3Array = d["v"]
	var index: PackedInt32Array = d["i"]
	var ground_end := int(d["ground"]) * 3
	for i in range(0, ground_end, 3):
		_hit(out, side, points[index[i]], points[index[i + 1]], points[index[i + 2]])
	var hit: PackedVector3Array = d["hit"]
	for i in range(0, hit.size(), 3):
		_hit(out, side, hit[i], hit[i + 1], hit[i + 2])
	var walls: PackedFloat32Array = d["walls"]
	var homes: PackedFloat32Array = d["homes"]
	ParisFacades.new().solid(walls, homes, out, side, HIT_CELL)
	_collapsed_floors(walls, homes, points, d["u"], index, ground_end, out, side)
	return out


## Buildings with collapsed or ground-level eaves skip wall collision in ParisFacades.solid().
## Add their upward-facing roof triangles from the non-ground mesh so walking onto them never falls into a void.
static func _collapsed_floors(walls: PackedFloat32Array, homes: PackedFloat32Array, points: PackedVector3Array,
		uv2: PackedVector2Array, index: PackedInt32Array, ground_end: int, out: Array[PackedVector3Array], side: int) -> void:
	if walls.is_empty() or ground_end >= index.size():
		return
	var open := {}
	for w in range(0, walls.size(), ParisFacades.WALL):
		var hid := int(walls[w + 7])
		var low := minf(walls[w + 1], walls[w + 4])
		if homes[hid * ParisFacades.HOME + 1] <= low + 0.15:
			open[hid] = true
	if open.is_empty():
		return
	var bounds := {}
	for w in range(0, walls.size(), ParisFacades.WALL):
		var hid := int(walls[w + 7])
		if not open.has(hid):
			continue
		var ax := walls[w]
		var ay := walls[w + 1]
		var az := walls[w + 2]
		var bx := walls[w + 3]
		var by := walls[w + 4]
		var bz := walls[w + 5]
		var b: Array = bounds.get(hid, [])
		if b.is_empty():
			bounds[hid] = [minf(ax, bx), maxf(ax, bx), minf(az, bz), maxf(az, bz), minf(ay, by), maxf(ay, by)]
		else:
			b[0] = minf(b[0], minf(ax, bx))
			b[1] = maxf(b[1], maxf(ax, bx))
			b[2] = minf(b[2], minf(az, bz))
			b[3] = maxf(b[3], maxf(az, bz))
			b[4] = minf(b[4], minf(ay, by))
			b[5] = maxf(b[5], maxf(ay, by))
	var boxes := PackedFloat32Array()
	boxes.resize(bounds.size() * 6)
	var at := 0
	for hid: int in bounds:
		var b: Array = bounds[hid]
		var h := hid * ParisFacades.HOME
		var eave := homes[h + 1]
		var rise := homes[h + 11]
		boxes[at] = b[0] - 0.35
		boxes[at + 1] = b[1] + 0.35
		boxes[at + 2] = b[2] - 0.35
		boxes[at + 3] = b[3] + 0.35
		boxes[at + 4] = minf(b[4], eave) - 1.5
		boxes[at + 5] = maxf(b[5], eave + rise) + 1.5
		at += 6
	var n_boxes := boxes.size()
	for i in range(ground_end, index.size(), 3):
		var i0 := index[i]
		if uv2[i0].y > 8.5:
			continue
		var p := points[i0]
		var q := points[index[i + 1]]
		var r := points[index[i + 2]]
		var cr := (q - p).cross(r - p)
		if cr.y >= 0.0 or cr.y * cr.y < 0.12 * cr.length_squared():
			continue
		var m := (p + q + r) * (1.0 / 3.0)
		for b in range(0, n_boxes, 6):
			if m.x >= boxes[b] and m.x <= boxes[b + 1] and m.z >= boxes[b + 2] and m.z <= boxes[b + 3] and m.y >= boxes[b + 4] and m.y <= boxes[b + 5]:
				_hit(out, side, p, q, r)
				break


static func _hit(out: Array[PackedVector3Array], side: int, p: Vector3, q: Vector3, r: Vector3) -> void:
	var m := (p + q + r) / 3.0
	var square := out[clampi(int(m.z / HIT_CELL), 0, side - 1) * side + clampi(int(m.x / HIT_CELL), 0, side - 1)]
	square.append(p)
	square.append(q)
	square.append(r)
