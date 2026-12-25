class_name ParisAround
extends Node3D
## The city as it is seen from afar, always in memory: a light version of every chunk, drawn until ChunkManager has
## loaded the chunk itself; the famous buildings, as they are (with automatic LODs and distance-gated shadows); a
## kilometre of plain buildings beyond the area, merged into 4 quadrant super-chunks; and the roofs up to the horizon.

const FAR := 9000.0            ## The camera sees this far: the Eiffel tower is 3 km away.
const SIDE := 8                ## Squares per side beyond the area, see tools/paris/around.py.
const QUADS := 4               ## Merged 2 x 2 quadrants of around_* tiles (cuts ~435 instances to ~24).

var focus := Vector3.ZERO
var _keys: Array = []                  ## The chunks; their files come first.
var _parts: Array[CityChunk] = []      ## far chunks, then landmarks, then 4 merged around quadrants.
var _far := {}                         ## Vector2i -> CityChunk, the light version of a chunk.
var _near := {}                        ## Vector2i -> true, the chunks that ChunkManager draws.
var _landmarks: Array[CityChunk] = []
var _landmark_boxes: Array[AABB] = []
var _last_shadow_at := Vector3(INF, 0.0, 0.0)
var _job := -1


## Starts the work; finish() waits for it.
func start() -> void:
	_keys = City.paris.chunk_keys()
	_parts.resize(_keys.size() + City.paris.landmarks + QUADS)
	_job = WorkerThreadPool.add_group_task(_build, _parts.size(), -1, true, "Paris around")


## `light` learns how high the city is.
func finish(light: CityLight) -> void:
	if _job < 0:
		return
	WorkerThreadPool.wait_for_group_task_completion(_job)
	_job = -1
	var scenario := get_world_3d().scenario
	var n_far := _keys.size()
	var n_lm := City.paris.landmarks
	for i in _parts.size():
		var p := _parts[i]
		var is_lm := i >= n_far and i < n_far + n_lm
		p.show(scenario, is_lm)
		if is_lm:
			_landmarks.append(p)
			var box := p.base_mesh.get_aabb() if p.base_mesh != null else AABB()
			box.position += p.origin
			_landmark_boxes.append(box)
	for i in n_far:
		var ch := _parts[i]
		light.add_chunk(ch.key, ch.picture)
		ch.picture = PackedByteArray()
		_far[ch.key] = ch
		ch.set_visible(not _near.has(ch.key))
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
	if _far.has(k):
		(_far[k] as CityChunk).set_visible(not on)


## True when the light version of chunk `k` is drawn.
func shows(k: Vector2i) -> bool:
	return _far.has(k) and not _near.has(k)


func _build(i: int) -> void:
	var n_far := _keys.size()
	var n_lm := City.paris.landmarks
	if i >= n_far + n_lm:
		_parts[i] = _build_around_quadrant(i - n_far - n_lm)
		return
	var file := "far_%d_%d.bin" % [_keys[i].x, _keys[i].y] if i < n_far else "landmark_%d.bin" % (i - n_far)
	var d := ParisMap.read(file)
	var t := CityChunk.new()
	if i < n_far:
		t.key = _keys[i]
		t.origin = Vector3(t.key.x, 0.0, t.key.y) * City.CHUNK
		t.picture = d["picture"]
		if not (d["v"] as PackedVector3Array).is_empty():
			t.base_mesh = ParisChunks.static_mesh(d)
		t.mesh = ParisChunks.flat_walls(d["walls"], d["homes"], false, true)
		t.tree_range = ParisChunks.TREE_RANGE
		ParisChunks.plant(d["trees"], t)
	else:
		t.origin = d["origin"][0]
		if not (d["v"] as PackedVector3Array).is_empty():
			t.base_mesh = ParisChunks.static_mesh(d, "", true)
			t.base_mesh.surface_set_material(0, ParisLook.landmark_material())
	_parts[i] = t


## Merges 4 x 4 tiles of around_*.bin into one CityChunk so the outer city costs ~6 draw calls per quadrant.
func _build_around_quadrant(q: int) -> CityChunk:
	var half := SIDE / 2
	var x0 := (q % 2) * half
	var y0 := (q / 2) * half
	var t := CityChunk.new()
	t.tree_range = ParisChunks.TREE_RANGE
	var verts := PackedVector3Array()
	var normals := PackedVector3Array()
	var colors := PackedColorArray()
	var uv2s := PackedVector2Array()
	var indices := PackedInt32Array()
	var walls := PackedFloat32Array()
	var homes := PackedFloat32Array()
	var trees := PackedFloat32Array()
	var has_origin := false
	for dy in half:
		for dx in half:
			var d := ParisMap.read("around_%d_%d.bin" % [x0 + dx, y0 + dy])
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
			var dw: PackedFloat32Array = d["walls"]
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
			var dt: PackedFloat32Array = d["trees"]
			if not dt.is_empty():
				var t_out := dt.duplicate()
				for k in range(0, t_out.size(), ParisChunks.TREE):
					t_out[k] += shift.x
					t_out[k + 1] += shift.y
					t_out[k + 2] += shift.z
				trees.append_array(t_out)
	if not verts.is_empty():
		t.base_mesh = ParisChunks.static_mesh({"v": verts, "n": normals, "c": colors, "u": uv2s, "i": indices})
	if not walls.is_empty():
		t.mesh = ParisChunks.flat_walls(walls, homes, false, true)
	if not trees.is_empty():
		ParisChunks.plant(trees, t)
	return t


func _exit_tree() -> void:
	if _job >= 0:
		WorkerThreadPool.wait_for_group_task_completion(_job)
	for p in _parts:
		if p != null:
			p.dispose()
	_parts.clear()
	_far.clear()
	_landmarks.clear()
	_landmark_boxes.clear()
