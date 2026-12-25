class_name ParisAround
extends Node3D
## The city as it is seen from afar, always in memory: a light version of all chunks, drawn until ChunkManager has
## loaded the chunk itself; the famous buildings, as they are (with pre-baked reach LODs and distance-gated shadows);
## a kilometre of plain buildings beyond the area, merged into 2 x 2 tile blocks; and the roofs up to the horizon with
## the landmarks that stand out of them. Built once, on worker threads.
##
## The light version comes in large pieces, a sheet of the map each: hundreds of chunks on their own would keep the processor
## busy. The shaders leave out the chunks that are loaded (patchwork.gdshaderinc).

const FAR := 9000.0            ## The camera sees this far: the whole map, and Montmartre from its other end.
const AROUND_GROUP := 2        ## Merge 2 x 2 tiles (1000 x 1000 m) of around_* into one CityChunk.

var focus := Vector3.ZERO
var _n_sheets := 0
var _n_landmarks := 0
var _around_cols := 0
var _around_rows := 0
var _parts: Array[CityChunk] = []          ## Far sheets, then landmarks, then merged around blocks.
var _pictures: Array[Dictionary] = []      ## Of each sheet: Vector2i -> its chunk's picture for CityLight.
var _sheet_woods: Array[Array] = []        ## Of each sheet: Array[MultiMesh] of distant trees.
var _around_woods: Array[Array] = []       ## Of each merged around block: Array[MultiMesh] of far-crown trees.
var _crowns: Array[ArrayMesh] = []         ## The trees for far sheets (patchwork), by kind.
var _around_crowns: Array[ArrayMesh] = []  ## The trees for outer around blocks (non-patchwork), by kind.
var _woods: Array[RID] = []
var _wood_meshes: Array[MultiMesh] = []    ## Keeps MultiMesh RIDs alive while _woods references them.
var _near := {}                            ## Vector2i -> true, the chunks that ChunkManager draws.
var _mask: Image                           ## A pixel for each chunk of the map: whether it is one of them.
var _mask_texture: ImageTexture
var _landmarks: Array[CityChunk] = []
var _landmark_boxes: Array[AABB] = []
var _last_shadow_at := Vector3(INF, 0.0, 0.0)
var _job := -1


## Starts the work; finish() waits for it.
func start() -> void:
	var map := City.paris
	_n_sheets = map.sheet_count()
	_n_landmarks = map.landmarks
	_around_cols = ceili(float(map.around.x) / AROUND_GROUP)
	_around_rows = ceili(float(map.around.y) / AROUND_GROUP)
	for kind in ChunkBuilder.TREES:
		_crowns.append(Look.far_crown(kind + "speck", true))
		_around_crowns.append(Look.far_crown(kind + "speck", false))
	_mask = Image.create_empty(map.chunk_count().x, map.chunk_count().y, false, Image.FORMAT_R8)
	_mask_texture = ImageTexture.create_from_image(_mask)
	ParisLook.hide_loaded(_mask_texture, map.first_chunk())
	var n_around := _around_cols * _around_rows
	_parts.resize(_n_sheets + _n_landmarks + n_around)
	_pictures.resize(_n_sheets)
	_sheet_woods.resize(_n_sheets)
	_around_woods.resize(n_around)
	_job = WorkerThreadPool.add_group_task(_build, _parts.size(), -1, true, "Paris around")


## `light` learns how high the city is.
func finish(light: CityLight) -> void:
	if _job < 0:
		return
	WorkerThreadPool.wait_for_group_task_completion(_job)
	_job = -1
	var scenario := get_world_3d().scenario
	for i in _parts.size():
		var p := _parts[i]
		if p == null:
			continue
		var is_lm := i >= _n_sheets and i < _n_sheets + _n_landmarks
		var casts := is_lm and (p.reach == Vector2.ZERO or p.reach.x < Look.SHADOW_REACH + 20.0)
		p.show(scenario, casts)
		if i < _n_sheets:
			for t: MultiMesh in _sheet_woods[i]:
				_show_trees(t, p.origin)
			for k: Vector2i in _pictures[i]:
				light.add_chunk(k, _pictures[i][k])
		elif is_lm:
			if casts:
				_landmarks.append(p)
				var box := p.base_mesh.get_aabb() if p.base_mesh != null else AABB()
				box.position += p.origin
				_landmark_boxes.append(box)
		else:
			var b := i - _n_sheets - _n_landmarks
			if _around_woods[b] != null:
				for t: MultiMesh in _around_woods[b]:
					_show_trees(t, p.origin)
	_pictures.clear()
	_sheet_woods.clear()
	_around_woods.clear()
	_update_landmark_shadows()


func _process(_delta: float) -> void:
	if not _landmarks.is_empty() and _last_shadow_at.distance_squared_to(focus) > 400.0:
		_update_landmark_shadows()


func _update_landmark_shadows() -> void:
	_last_shadow_at = focus
	var reach := Look.SHADOW_REACH + 20.0
	var reach2 := reach * reach
	for i in _landmarks.size():
		var b := _landmark_boxes[i]
		var near := focus.clamp(b.position, b.end)
		_landmarks[i].set_cast_shadows(near.distance_squared_to(focus) < reach2)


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
	_wood_meshes.append(t)
	var i := RenderingServer.instance_create2(t.get_rid(), get_world_3d().scenario)
	RenderingServer.instance_set_transform(i, Transform3D(Basis.IDENTITY, origin))
	RenderingServer.instance_geometry_set_cast_shadows_setting(i, RenderingServer.SHADOW_CASTING_SETTING_OFF)
	# Up to where its nearest corner is too far away; the shader looks at each tree.
	RenderingServer.instance_geometry_set_visibility_range(i, 0.0, ParisChunks.TREE_RANGE + t.custom_aabb.size.length() * 0.5, 0.0, 0.0, RenderingServer.VISIBILITY_RANGE_FADE_DISABLED)
	_woods.append(i)


func _build(i: int) -> void:
	if i >= _n_sheets + _n_landmarks:
		_parts[i] = _build_around_block(i - _n_sheets - _n_landmarks)
		return
	var t := CityChunk.new()
	if i < _n_sheets:
		var at := City.paris.sheet_at(i)
		var d := ParisMap.read("far_%d_%d.bin" % [at.x, at.y])
		t.origin = d["origin"][0]
		if not (d["v"] as PackedVector3Array).is_empty():
			t.base_mesh = ParisChunks.static_mesh(d)
		t.court_mesh = ParisChunks.flat_walls(d["walls"], d["homes"], false, d["wall_of"])
		_sheet_woods[i] = _plant(d, t)
		_pictures[i] = _cut(d)
	else:
		var d := ParisMap.read("landmark_%d.bin" % (i - _n_sheets))
		t.origin = d["origin"][0]
		if not (d["v"] as PackedVector3Array).is_empty():
			t.base_mesh = ParisChunks.static_mesh(d)
			t.base_mesh.surface_set_material(0, ParisLook.landmark_material())
		if d.has("reach"):
			t.reach = Vector2(d["reach"][0], d["reach"][1])
	_parts[i] = t


## Merges up to 2 x 2 tiles (1000 x 1000 m) of around_*.bin into one CityChunk without shadows.
func _build_around_block(b: int) -> CityChunk:
	var around := City.paris.around
	var x0 := (b % _around_cols) * AROUND_GROUP
	var y0 := (b / _around_cols) * AROUND_GROUP
	var x1 := mini(x0 + AROUND_GROUP, around.x)
	var y1 := mini(y0 + AROUND_GROUP, around.y)
	var t := CityChunk.new()
	var verts := PackedVector3Array()
	var normals := PackedVector3Array()
	var colors := PackedColorArray()
	var uv2s := PackedVector2Array()
	var indices := PackedInt32Array()
	var walls := PackedFloat32Array()
	var homes := PackedFloat32Array()
	var trees := PackedFloat32Array()
	var has_origin := false
	for ty in range(y0, y1):
		for tx in range(x0, x1):
			var d := ParisMap.read("around_%d_%d.bin" % [tx, ty])
			var o: Vector3 = d["origin"][0]
			if not has_origin:
				t.origin = o
				has_origin = true
			var shift := o - t.origin
			var dv: PackedVector3Array = d["v"]
			if not dv.is_empty():
				var base := verts.size()
				if shift == Vector3.ZERO:
					verts.append_array(dv)
				else:
					for p in dv:
						verts.append(p + shift)
				normals.append_array(d["n"])
				colors.append_array(d["c"])
				uv2s.append_array(d["u"])
				var di: PackedInt32Array = d["i"]
				for idx in di:
					indices.append(idx + base)
			var dw: PackedFloat32Array = d.get("walls", PackedFloat32Array())
			if not dw.is_empty():
				var home_base := homes.size() / ParisFacades.HOME
				homes.append_array(d["homes"])
				var w_out := dw.duplicate()
				for k in range(0, w_out.size(), ParisFacades.WALL):
					w_out[k] += shift.x
					w_out[k + 1] += shift.y
					w_out[k + 2] += shift.z
					w_out[k + 3] += shift.x
					w_out[k + 4] += shift.y
					w_out[k + 5] += shift.z
					w_out[k + 7] += home_base
				walls.append_array(w_out)
			var dt: PackedFloat32Array = d.get("trees", PackedFloat32Array())
			if not dt.is_empty():
				var t_out := dt.duplicate()
				for k in range(0, t_out.size(), ParisChunks.TREE):
					t_out[k] += shift.x
					t_out[k + 1] += shift.y
					t_out[k + 2] += shift.z
				trees.append_array(t_out)
	if verts.is_empty() and walls.is_empty() and trees.is_empty():
		return null
	if not verts.is_empty():
		t.base_mesh = ParisChunks.static_mesh({"v": verts, "n": normals, "c": colors, "u": uv2s, "i": indices})
		t.base_mesh.surface_set_material(0, ParisLook.around_material())
	if not walls.is_empty():
		t.mesh = ParisChunks.flat_walls(walls, homes, false, PackedInt32Array(), true)
		t.mesh.surface_set_material(0, ParisLook.around_wall_material())
	if not trees.is_empty():
		_around_woods[b] = _plant_rows(trees, t.origin, _around_crowns)
	return t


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


## Builds one far-crown MultiMesh per tree kind from flat local-space rows (used by outer around blocks).
func _plant_rows(rows: PackedFloat32Array, origin: Vector3, crowns: Array[ArrayMesh]) -> Array:
	var data: Array[PackedFloat32Array] = [PackedFloat32Array(), PackedFloat32Array(), PackedFloat32Array()]
	var bounds: Array[AABB] = [AABB(), AABB(), AABB()]
	for i in range(0, rows.size(), ParisChunks.TREE):
		var tree := ParisChunks.tree_at(rows, i, origin)
		var kind: int = tree["kind"]
		var p: Vector3 = tree["pos"] - origin
		var col: Color = tree["color"]
		var x: float = cos(tree["yaw"]) * tree["wide"]
		var z: float = sin(tree["yaw"]) * tree["wide"]
		bounds[kind] = AABB(p, Vector3.ZERO) if data[kind].is_empty() else bounds[kind].expand(p)
		data[kind].append_array([x, 0.0, z, p.x, 0.0, tree["scale"], 0.0, p.y, -z, 0.0, x, p.z, col.r, col.g, col.b, 1.0])
	var out: Array = []
	for kind in data.size():
		if data[kind].is_empty():
			continue
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.mesh = crowns[kind]
		mm.instance_count = data[kind].size() / 16
		mm.custom_aabb = bounds[kind].grow(7.0).expand(bounds[kind].end + Vector3.UP * 24.0)
		mm.buffer = data[kind]
		out.append(mm)
	return out


## The trees of a sheet, one MultiMesh per kind, as ParisChunks.plant() puts them into the chunks.
func _plant(d: Dictionary, t: CityChunk) -> Array:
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
	var out: Array = []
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
		out.append(mm)
	return out


func _exit_tree() -> void:
	if _job >= 0:
		WorkerThreadPool.wait_for_group_task_completion(_job)
	for i in _woods:
		RenderingServer.free_rid(i)
	_woods.clear()
	_wood_meshes.clear()
	for p in _parts:
		if p != null:
			p.dispose()
	_parts.clear()
	_landmarks.clear()
	_landmark_boxes.clear()
