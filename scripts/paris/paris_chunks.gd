class_name ParisChunks
extends RefCounted
## Turns the files of ParisMap into CityChunks. Runs on worker threads.

const FOUNDATION := 0.7       ## Walls go this deep below the lowest ground next to them.
const HIT_CELL := 50.0        ## The ground's collision comes in squares of this size.
const TREE_RANGE := 1700.0    ## Trees are drawn up to here (m).
const CHUNK_FORMAT := Mesh.ARRAY_CUSTOM_R_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT
const TREE := 6               ## Numbers per tree in a file: place, height, half width of its crown, kind.
## Height and half width of the crowns of the models, by kind, as in tools/paris/parks.py.
const TREE_SIZES := [Vector2(6.9, 2.05), Vector2(11.0, 3.6), Vector2(15.0, 4.3)]


static func warm_up() -> void:
	ParisDetail.make_modules()
	Look.thing_mesh("tiny")


static func build(key: Vector2i) -> CityChunk:
	var ch := CityChunk.new()
	ch.key = key
	ch.origin = Vector3(key.x, 0.0, key.y) * City.CHUNK
	var d := ParisMap.read_chunk(key)
	ch.base_mesh = static_mesh(d)
	ch.mesh = flat_walls(d["walls"], d["homes"], false)
	ch.court_mesh = flat_walls(d["walls"], d["homes"], true)
	ch.occluder = build_occluder(d["walls"], d["homes"])
	ch.tree_range = TREE_RANGE
	ch.hits = _hits(d)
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
## `generate_lods`: generates automatic LOD levels (used for heavy landmarks).
static func static_mesh(d: Dictionary, which := "", generate_lods := false) -> ArrayMesh:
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
	var m: ArrayMesh
	if generate_lods and not pieces and (d["i" + which] as PackedInt32Array).size() > 30000:
		var im := ImporterMesh.new()
		im.add_surface(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {}, null, "", flags)
		im.generate_lods(60.0, 25.0, [])
		m = im.get_mesh()
	else:
		m = ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {}, flags)
	m.surface_set_material(0, ParisLook.far_material() if pieces else ParisLook.material())
	return m


## Inset opaque building walls for Godot's software occlusion culling.
static func build_occluder(walls: PackedFloat32Array, homes: PackedFloat32Array) -> ArrayOccluder3D:
	var verts := PackedVector3Array()
	var indices := PackedInt32Array()
	var f := ParisFacades.new()
	for i in walls.size() / ParisFacades.WALL:
		f.read(walls, i, homes)
		if f.length < 3.0:
			continue
		var y0 := minf(f.a.y, f.b.y) - 0.5
		var y1 := f.eave - 0.6
		if y1 - y0 < 4.0:
			continue
		var back := f.out * -0.85
		var a := f.a + f.along * 0.5 + back
		var b := f.b - f.along * 0.5 + back
		var at := verts.size()
		verts.append_array([Vector3(a.x, y0, a.z), Vector3(b.x, y0, b.z), Vector3(b.x, y1, b.z), Vector3(a.x, y1, a.z)])
		indices.append_array([at, at + 2, at + 1, at, at + 3, at + 2])
	if verts.is_empty():
		return null
	var occ := ArrayOccluder3D.new()
	occ.set_arrays(verts, indices)
	return occ


## The walls on the street, all the others (`courts`), every wall merged (`all`), or seen from afar (`chunk_of`).
static func flat_walls(walls: PackedFloat32Array, homes: PackedFloat32Array, courts: bool, chunk_of := PackedInt32Array(), all := false) -> ArrayMesh:
	var pieces := not chunk_of.is_empty()
	var chunk := PackedFloat32Array()
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var c := PackedColorArray()
	var uv := PackedVector2Array()
	var uv2 := PackedVector2Array()
	var spec := PackedFloat32Array()
	var index := PackedInt32Array()
	var f := ParisFacades.new()
	for i in walls.size() / ParisFacades.WALL:
		f.read(walls, i, homes)
		if f.street == courts and not pieces and not all:
			continue
		var y0 := minf(minf(f.a.y, f.b.y), f.base) - FOUNDATION
		var at := v.size()
		v.append_array([Vector3(f.a.x, y0, f.a.z), Vector3(f.b.x, y0, f.b.z), Vector3(f.b.x, f.eave, f.b.z), Vector3(f.a.x, f.eave, f.a.z)])
		uv.append_array([Vector2(0.0, y0 - f.base), Vector2(f.bays, y0 - f.base), Vector2(f.bays, f.eave - f.base), Vector2(0.0, f.eave - f.base)])
		var tint := Color(f.tint.r / 3.0, f.tint.g / 3.0, f.tint.b / 3.0, f.seed_ / 255.0)
		for k in 4:
			n.append(f.out)
			c.append(tint)
			uv2.append(Vector2(f.floors, f.roof))
			spec.append_array([f.first, f.each, f.bay, f.code()])
		index.append_array([at, at + 2, at + 1, at, at + 3, at + 2])
		if pieces:
			var k := float(chunk_of[i])
			chunk.append_array([k, k, k, k])
	if v.is_empty():
		return null
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = v
	arrays[Mesh.ARRAY_NORMAL] = n
	arrays[Mesh.ARRAY_COLOR] = c
	arrays[Mesh.ARRAY_TEX_UV] = uv
	arrays[Mesh.ARRAY_TEX_UV2] = uv2
	arrays[Mesh.ARRAY_CUSTOM0] = spec
	arrays[Mesh.ARRAY_INDEX] = index
	if pieces:
		arrays[Mesh.ARRAY_CUSTOM1] = chunk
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
		var p := points[index[i]]
		var q := points[index[i + 1]]
		var r := points[index[i + 2]]
		var m := (p + q + r) / 3.0
		out[clampi(int(m.z / HIT_CELL), 0, side - 1) * side + clampi(int(m.x / HIT_CELL), 0, side - 1)].append_array([p, q, r])
	var hit: PackedVector3Array = d["hit"]
	for i in range(0, hit.size(), 3):
		var m := (hit[i] + hit[i + 1] + hit[i + 2]) / 3.0
		out[clampi(int(m.z / HIT_CELL), 0, side - 1) * side + clampi(int(m.x / HIT_CELL), 0, side - 1)].append_array([hit[i], hit[i + 1], hit[i + 2]])
	var walls: PackedFloat32Array = d["walls"]
	var homes: PackedFloat32Array = d["homes"]
	var f := ParisFacades.new()
	for i in walls.size() / ParisFacades.WALL:
		f.read(walls, i, homes)
		var y0 := minf(f.a.y, f.b.y) - FOUNDATION
		var p := Vector3(f.a.x, y0, f.a.z)
		var q := Vector3(f.b.x, y0, f.b.z)
		var up := Vector3(0.0, maxf(f.eave - y0, 3.0), 0.0)
		var m := (p + q) * 0.5
		out[clampi(int(m.z / HIT_CELL), 0, side - 1) * side + clampi(int(m.x / HIT_CELL), 0, side - 1)].append_array([p, q + up, q, p, p + up, q + up])
	return out
