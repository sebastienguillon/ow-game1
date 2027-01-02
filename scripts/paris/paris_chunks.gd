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
	for i in range(0, int(d["ground"]) * 3, 3):
		_hit(out, side, points[index[i]], points[index[i + 1]], points[index[i + 2]])
	var hit: PackedVector3Array = d["hit"]
	for i in range(0, hit.size(), 3):
		_hit(out, side, hit[i], hit[i + 1], hit[i + 2])
	ParisFacades.new().solid(d["walls"], d["homes"], out, side, HIT_CELL)
	return out


static func _hit(out: Array[PackedVector3Array], side: int, p: Vector3, q: Vector3, r: Vector3) -> void:
	var m := (p + q + r) / 3.0
	var square := out[clampi(int(m.z / HIT_CELL), 0, side - 1) * side + clampi(int(m.x / HIT_CELL), 0, side - 1)]
	square.append(p)
	square.append(q)
	square.append(r)
