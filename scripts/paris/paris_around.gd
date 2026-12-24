class_name ParisAround
extends Node3D
## The city as it is seen from afar, always in memory: a light version of all chunks, drawn until ChunkManager has
## loaded the chunk itself; the famous buildings, as they are; a kilometre of plain buildings beyond the area, where nobody
## can go; and the roofs up to the horizon with the landmarks that stand out of them. Built once, on worker threads.
##
## The light version comes in large pieces, a sheet of the map each: hundreds of chunks on their own would keep the processor
## busy. The shaders leave out the chunks that are loaded (patchwork.gdshaderinc).

const FAR := 9000.0            ## The camera sees this far: the whole map, and Montmartre from its other end.

var _files := PackedStringArray()
var _parts: Array[CityChunk] = []      ## One per file. The sheets come first.
var _pictures: Array[Dictionary] = []  ## Of each sheet: Vector2i -> its chunk's picture for CityLight.
var _crowns: Array[ArrayMesh] = []     ## The trees, by kind.
var _woods: Array[RID] = []
var _near := {}                        ## Vector2i -> true, the chunks that ChunkManager draws.
var _mask: Image                       ## A pixel for each chunk of the map: whether it is one of them.
var _mask_texture: ImageTexture
var _job := -1


## Starts the work; finish() waits for it.
func start() -> void:
	var map := City.paris
	for i in map.sheet_count():
		_files.append("far_%d_%d.bin" % [map.sheet_at(i).x, map.sheet_at(i).y])
	for i in map.landmarks:
		_files.append("landmark_%d.bin" % i)
	for j in map.around.y:
		for i in map.around.x:
			_files.append("around_%d_%d.bin" % [i, j])
	for kind in ChunkBuilder.TREES:
		_crowns.append(Look.far_crown(kind + "speck"))
	_mask = Image.create_empty(map.chunk_count().x, map.chunk_count().y, false, Image.FORMAT_R8)
	_mask_texture = ImageTexture.create_from_image(_mask)
	ParisLook.hide_loaded(_mask_texture, map.first_chunk())
	_parts.resize(_files.size())
	_pictures.resize(map.sheet_count())
	_job = WorkerThreadPool.add_group_task(_build, _files.size(), -1, true, "Paris around")


## `light` learns how high the city is.
func finish(light: CityLight) -> void:
	if _job < 0:
		return
	WorkerThreadPool.wait_for_group_task_completion(_job)
	_job = -1
	for i in _parts.size():
		_parts[i].show(get_world_3d().scenario)
		if i < _pictures.size():
			_parts[i].without_shadow()
			for t in _parts[i].specks:
				_show_trees(t, _parts[i].origin)
			for k: Vector2i in _pictures[i]:
				light.add_chunk(k, _pictures[i][k])
	_pictures.clear()


## ChunkManager draws chunk `k` itself, or no longer does.
func set_near(k: Vector2i, on: bool) -> void:
	if on:
		_near[k] = true
	else:
		_near.erase(k)
	if City.paris.has_chunk(k):
		var at := k - City.paris.first_chunk()
		_mask.set_pixel(at.x, at.y, Color.WHITE if on else Color.BLACK)
		_mask_texture.update(_mask)


## True when the light version of chunk `k` is drawn.
func shows(k: Vector2i) -> bool:
	var at := k - City.paris.first_chunk()
	return City.paris.has_chunk(k) and _mask.get_pixel(at.x, at.y).r < 0.5


func _show_trees(t: MultiMesh, origin: Vector3) -> void:
	var i := RenderingServer.instance_create2(t.get_rid(), get_world_3d().scenario)
	RenderingServer.instance_set_transform(i, Transform3D(Basis.IDENTITY, origin))
	RenderingServer.instance_geometry_set_cast_shadows_setting(i, RenderingServer.SHADOW_CASTING_SETTING_OFF)
	# Up to where its nearest corner is too far away; the shader looks at each tree.
	RenderingServer.instance_geometry_set_visibility_range(i, 0.0, ParisChunks.TREE_RANGE + t.custom_aabb.size.length() * 0.5, 0.0, 0.0, RenderingServer.VISIBILITY_RANGE_FADE_DISABLED)
	_woods.append(i)


func _build(i: int) -> void:
	var d := ParisMap.read(_files[i])
	var t := CityChunk.new()
	t.origin = d["origin"][0]
	if not (d["v"] as PackedVector3Array).is_empty():
		t.base_mesh = ParisChunks.static_mesh(d)
	if i < _pictures.size():
		t.court_mesh = ParisChunks.flat_walls(d["walls"], d["homes"], false, d["wall_of"])
		_plant(d, t)
		_pictures[i] = _cut(d)
	elif d.has("walls"):
		t.mesh = ParisChunks.flat_walls(d["walls"], d["homes"], false)
		t.court_mesh = ParisChunks.flat_walls(d["walls"], d["homes"], true)
		t.tree_range = ParisChunks.TREE_RANGE
		ParisChunks.plant(d["trees"], t)
	else:
		t.base_mesh.surface_set_material(0, ParisLook.landmark_material())
		if d.has("reach"):
			t.reach = Vector2(d["reach"][0], d["reach"][1])
	_parts[i] = t


static func _key(number: int) -> Vector2i:
	var across := City.paris.chunk_count().x
	return City.paris.first_chunk() + Vector2i(number % across, number / across)


## The pictures of a sheet's chunks.
func _cut(d: Dictionary) -> Dictionary:
	var numbers: PackedInt32Array = d["numbers"]
	var all: PackedByteArray = d["pictures"]
	var one := all.size() / numbers.size()
	var out := {}
	for i in numbers.size():
		out[_key(numbers[i])] = all.slice(i * one, (i + 1) * one)
	return out


## The trees of a sheet, one MultiMesh per kind, as ParisChunks.plant() puts them into the chunks.
func _plant(d: Dictionary, t: CityChunk) -> void:
	var rows: PackedFloat32Array = d["trees"]
	var numbers: PackedInt32Array = d["numbers"]
	var from: PackedInt32Array = d["tree_at"]
	var data: Array[PackedFloat32Array] = [PackedFloat32Array(), PackedFloat32Array(), PackedFloat32Array()]
	var bounds: Array[AABB] = [AABB(), AABB(), AABB()]
	for c in numbers.size():
		var origin := Vector3(_key(numbers[c]).x, 0.0, _key(numbers[c]).y) * City.CHUNK
		for i in range(from[c], from[c + 1]):
			var tree := ParisChunks.tree_at(rows, i * ParisChunks.TREE, origin)
			var kind: int = tree["kind"]
			var p: Vector3 = tree["pos"] - t.origin
			var col: Color = tree["color"]
			var x: float = cos(tree["yaw"]) * tree["wide"]
			var z: float = sin(tree["yaw"]) * tree["wide"]
			bounds[kind] = AABB(p, Vector3.ZERO) if data[kind].is_empty() else bounds[kind].expand(p)
			data[kind].append_array([x, 0.0, z, p.x, 0.0, tree["scale"], 0.0, p.y, -z, 0.0, x, p.z, col.r, col.g, col.b, 1.0])
	for kind in data.size():
		if data[kind].is_empty():
			continue
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.mesh = _crowns[kind]
		mm.instance_count = data[kind].size() / 16
		mm.custom_aabb = bounds[kind].grow(7.0).expand(bounds[kind].end + Vector3.UP * 24.0)
		mm.buffer = data[kind]
		t.specks.append(mm)


func _exit_tree() -> void:
	if _job >= 0:
		WorkerThreadPool.wait_for_group_task_completion(_job)
	for i in _woods:
		RenderingServer.free_rid(i)
	_woods.clear()
	for p in _parts:
		if p != null:
			p.dispose()
	_parts.clear()
