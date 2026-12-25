class_name ChunkBuilder
extends RefCounted
## Turns the City layout of one chunk into a CityChunk: one mesh for everything
## static (a single draw call), one MultiMesh for its trees, and the list of
## collision boxes.
##
## build() runs on worker threads. Call warm_up() on the main thread first; it
## creates the resources all chunks share.

const SLAB_COLOR := Color(0.62, 0.61, 0.59)
const GROUND_DEPTH := 20.0     ## Thickness of the ground collider.
const SEA_WALL := 6.0          ## Depth of the promenade below street level.
const TREES := ["", "round_", "plane_"]      ## The kinds of trees, as Look.thing_mesh names them.
const TRUNK := 0.55            ## Width of the trunk of a big one.


static func warm_up() -> void:
	City.zone_map()
	Look.city_material()
	Look.thing_mesh("tiny")


## Builds chunk `key`. Thread-safe.
static func build(key: Vector2i) -> CityChunk:
	var ch := CityChunk.new()
	ch.key = key
	ch.origin = Vector3(key.x * City.CHUNK, 0.0, key.y * City.CHUNK)
	var mb := MeshBuilder.new()
	var tree_list: Array = []
	_add_ground(ch)
	add_promenade(mb, ch.origin)
	for bz in range(key.y * 2, key.y * 2 + 2):
		for bx in range(key.x * 2, key.x * 2 + 2):
			var b := Vector2i(bx, bz)
			if City.block_valid(b):
				_add_block(mb, b, ch)
				tree_list.append_array(City.block_trees(b))
	if not mb.is_empty():
		ch.mesh = mb.commit(null, Look.city_material())
	if not tree_list.is_empty():
		add_trees(tree_list, ch)
	ch.picture = _picture(key)
	return ch


## What CityLight needs to know about the chunk.
static func _picture(key: Vector2i) -> PackedByteArray:
	var boxes: Array = []
	var corner := Vector2(key) * City.CHUNK
	for bz in 2:
		for bx in 2:
			var b := key * 2 + Vector2i(bx, bz)
			var zone := City.block_zone(b)
			if zone < 0:
				continue
			var at := Vector2(bx, bz) * City.BLOCK
			boxes.append([Rect2(at, Vector2.ONE * City.BLOCK).grow(-City.ROAD_HALF), 0.0, Color(0.32, 0.31, 0.29)])
			if zone == City.Zone.PARK or zone == City.Zone.RESIDENTIAL:
				boxes.append([Rect2(at, Vector2.ONE * City.BLOCK).grow(-City.LOT_INSET), 0.1, Color(0.055, 0.07, 0.028)])
			for c: Array in StreetLayout.containers(b):
				var size: Vector3 = c[1] - c[0]
				boxes.append([Rect2(c[0].x - corner.x, c[0].z - corner.y, size.x, size.z), c[1].y, Color(0.12, 0.1, 0.09)])
			for bd: Dictionary in City.block_buildings(b):
				var mn: Vector3 = bd["min"]
				var mx: Vector3 = bd["max"]
				boxes.append([Rect2(mn.x - corner.x, mn.z - corner.y, mx.x - mn.x, mx.z - mn.z), mx.y + float(bd["rise"]) * 0.5, Look.wall_color(bd)])
	return CityLight.paint(boxes)


static func _add_collider(ch: CityChunk, mn: Vector3, mx: Vector3) -> void:
	ch.boxes.append((mn + mx) * 0.5)
	ch.boxes.append(mx - mn)


## The ground colliders: the land, and the promenade where the chunk reaches the coast.
static func _add_ground(ch: CityChunk) -> void:
	var o := ch.origin
	var cst := City.coast
	var land := Rect2(-cst, -cst, cst * 2.0, cst * 2.0).intersection(Rect2(o.x, o.z, City.CHUNK, City.CHUNK))
	if not land.has_area():
		return
	_add_collider(ch, Vector3(land.position.x - o.x, -GROUND_DEPTH, land.position.y - o.z),
		Vector3(land.end.x - o.x, 0.0, land.end.y - o.z))
	for box: Array in _promenade(o):
		_add_collider(ch, box[0], box[1])


static func add_promenade(mb: MeshBuilder, o: Vector3) -> void:
	for box: Array in _promenade(o):
		mb.add_box(box[0], box[1], SLAB_COLOR, City.S_CONCRETE, City.S_SIDEWALK)


## The parts of the promenade inside the chunk at `o`: [lower corner, upper corner].
static func _promenade(o: Vector3) -> Array:
	var out: Array = []
	var cst := City.coast
	var e := City.half_extent + City.ROAD_HALF
	var w := cst - e
	for strip: Rect2 in [Rect2(-cst, -cst, cst * 2.0, w), Rect2(-cst, e, cst * 2.0, w),
			Rect2(-cst, -e, w, e * 2.0), Rect2(e, -e, w, e * 2.0)]:
		var r := strip.intersection(Rect2(o.x, o.z, City.CHUNK, City.CHUNK))
		if r.has_area():
			out.append([Vector3(r.position.x - o.x, -SEA_WALL, r.position.y - o.z), Vector3(r.end.x - o.x, City.CURB_H, r.end.y - o.z)])
	return out


static func _add_block(mb: MeshBuilder, b: Vector2i, ch: CityChunk) -> void:
	var origin := ch.origin
	var zone := City.block_zone(b)
	var x0 := b.x * City.BLOCK - origin.x
	var z0 := b.y * City.BLOCK - origin.z
	var e := City.ROAD_HALF
	var s0 := Vector3(x0 + e, 0.0, z0 + e)
	var s1 := Vector3(x0 + City.BLOCK - e, City.CURB_H, z0 + City.BLOCK - e)
	mb.add_box(s0, s1, SLAB_COLOR, City.S_CONCRETE, City.S_SIDEWALK)
	_add_collider(ch, s0, s1)
	if zone == City.Zone.PARK or zone == City.Zone.RESIDENTIAL:
		var g := City.LOT_INSET
		mb.add_box(Vector3(x0 + g, City.CURB_H, z0 + g), Vector3(x0 + City.BLOCK - g, City.CURB_H + 0.03, z0 + City.BLOCK - g),
			GroundBuilder.LAWN_COLOR, City.S_GRASS, City.S_GRASS)
	var houses := HouseBuilder.new(mb, null)
	_add_street(mb, b, ch)
	var lot := Rect2(x0 + City.LOT_INSET, z0 + City.LOT_INSET, City.LOT_SIZE, City.LOT_SIZE)
	for bd: Dictionary in City.block_buildings(b):
		var mn: Vector3 = bd["min"] - origin
		var mx: Vector3 = bd["max"] - origin
		var style: float = bd["style"]
		if style == City.S_HOUSE:
			houses.add_house(bd, mn, mx, lot, true)
		elif style == City.S_INDUSTRIAL:
			houses.add_warehouse(bd, mn, mx, lot, true)
		else:
			var top_style := City.S_CONCRETE if style == City.S_CONCRETE else City.S_ROOF
			mb.add_box(mn, mx, bd["color"], style, top_style, bd["seed"], bd["roof_color"], City.CURB_H)
		if bd["collide"]:
			_add_collider(ch, mn, mx)


## Lamps, furniture and containers: their colliders, and what can be seen of them from afar.
static func _add_street(mb: MeshBuilder, b: Vector2i, ch: CityChunk) -> void:
	for p: Array in StreetLayout.props(b) + StreetLayout.park_props(b):
		var at: Vector3 = p[1] - ch.origin
		ch.props.append([p[0], Transform3D(Basis(Vector3.UP, p[2]), at)])
		if p[0] == "lamp":
			_far_lamp(mb, at, Basis(Vector3.UP, p[2]) * Vector3.BACK)
	for s: Array in StreetLayout.solids(b):
		_add_collider(ch, s[0] - ch.origin, s[1] - ch.origin)
	for c: Array in StreetLayout.containers(b):
		mb.add_box(c[0] - ch.origin, c[1] - ch.origin, WallBuilder.tint_of(WallBuilder._linear(c[2]) * 2.1), WallBuilder.P_SURFACE, WallBuilder.P_SURFACE,
			c[3], Color(-1.0, 0.0, 0.0), 0.0, WallBuilder.STEEL)


## A pole and a head that shines at night. `arm`: towards the street.
static func _far_lamp(mb: MeshBuilder, at: Vector3, arm: Vector3) -> void:
	var side := arm.cross(Vector3.UP) * 0.09
	var pole := Color(0.18, 0.2, 0.19, 0.0)
	var uv2 := Vector2(0.5, WallBuilder.P_METAL)
	var up := Vector3(0.0, 8.0, 0.0)
	var z := Vector2.ZERO
	for q: Vector3 in [side, arm * 0.09]:
		var n := q.cross(Vector3.UP).normalized()
		for s: float in [1.0, -1.0]:
			mb.add_quad(at - q, at + q, at + q + up, at - q + up, n * s, pole, z, z, z, z, uv2)
	var a := at + up
	var b := at + up + arm * 2.6
	var t := side * 1.3
	mb.add_quad(a - t, a + t, b + t, b - t, Vector3.UP, pole, z, z, z, z, uv2)
	var c := at + up + arm * 2.0 + Vector3(0.0, -0.06, 0.0)
	b.y -= 0.06
	mb.add_quad(c - t * 1.4, c + t * 1.4, b + t * 1.4, b - t * 1.4, Vector3.DOWN, Color(1.0, 0.86, 0.62, 0.0), z, z, z, z, Vector2(1.0, WallBuilder.P_SIGN))


## Trees seen from afar. `list`: {pos (world), yaw, scale, color, and in Paris kind (see TREES), wide (scale of the crown)}.
static func add_trees(list: Array, ch: CityChunk, specks_only := false) -> void:
	var by_kind := {}
	for t: Dictionary in list:
		var kind: int = t.get("kind", 0)
		if not by_kind.has(kind):
			by_kind[kind] = []
		(by_kind[kind] as Array).append(t)
	for kind: int in by_kind:
		_add_kind(by_kind[kind], kind, ch, specks_only)


static func _add_kind(list: Array, kind: int, ch: CityChunk, specks_only := false) -> void:
	var data := PackedFloat32Array()
	data.resize(list.size() * 16)   # zero-filled
	var k := 0
	var bounds := AABB(list[0]["pos"] - ch.origin, Vector3.ZERO)
	for t: Dictionary in list:
		var p: Vector3 = t["pos"] - ch.origin
		bounds = bounds.expand(p)
		var s: float = t["scale"]
		var w: float = t.get("wide", s)
		if not specks_only:
			if kind == 0:
				ch.trunks.append(p + Vector3(0.0, 1.6, 0.0))
			else:
				ch.boxes.append_array([p + Vector3(0.0, 1.8, 0.0), Vector3(TRUNK * w, 3.6, TRUNK * w)])
		var c := cos(t["yaw"]) * w
		var sn := sin(t["yaw"]) * w
		var col: Color = t["color"]
		# Row-major 3 x 4 transform (rotation around Y, scale), then the color.
		data[k] = c
		data[k + 2] = sn
		data[k + 3] = p.x
		data[k + 5] = s
		data[k + 7] = p.y
		data[k + 8] = -sn
		data[k + 10] = c
		data[k + 11] = p.z
		data[k + 12] = col.r
		data[k + 13] = col.g
		data[k + 14] = col.b
		data[k + 15] = 1.0
		k += 16
	var versions := ["speck"] if specks_only else ["tiny", "speck"]
	for which: String in versions:
		# Never copy the numbers from one MultiMesh to the other: reading them on a worker thread waits for ever.
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.mesh = Look.thing_mesh(TREES[kind] + which)
		mm.instance_count = list.size()
		mm.custom_aabb = bounds.grow(7.0).expand(bounds.end + Vector3.UP * 24.0)
		mm.buffer = data
		(ch.trees if which == "tiny" else ch.specks).append(mm)
