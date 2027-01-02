class_name ParisAround
extends Node3D
## The city as it is seen from afar: a light version of all chunks, drawn until ChunkManager has
## loaded the chunk itself; the famous buildings (skyline always resident, local/mid LODs streamed
## ahead of their visibility reach); a kilometre of plain buildings beyond the area, merged into
## 2 x 2 tile blocks; and far-sheet trees & CityLight height pictures streamed around the focus.
##
## The light version comes in large pieces, a sheet of the map each: hundreds of chunks on their own would keep the processor
## busy. The shaders leave out the chunks that are loaded (patchwork.gdshaderinc).

const FAR := 9000.0            ## The camera sees this far: the whole map, and Montmartre from its other end.
const AROUND_REACH := 1100.0   ## No part of a merged block is further from its origin than this (m, on each axis).
const AROUND_GROUP := 2        ## Merge 2 x 2 tiles (1000 x 1000 m) of around_* into one CityChunk.
const SKYLINE_REACH := 3200.0  ## Landmarks visible beyond this stay resident; closer LODs stream in/out.
const LM_MARGIN_IN := 400.0    ## Load a streamed landmark this far before its reach begins (m).
const LM_MARGIN_OUT := 700.0   ## Unload a streamed landmark this far beyond its reach (m).
const TREE_IN := ParisChunks.TREE_RANGE + 350.0   ## Build far-sheet tree MultiMeshes within this range (m).
const TREE_OUT := ParisChunks.TREE_RANGE + 650.0  ## Release far-sheet tree MultiMeshes beyond this range (m).
const PIC_IN := 1100.0         ## Chebyshev distance (m) to load a sheet's CityLight height pictures (map is +-800 m).
const PIC_OUT := 1450.0        ## Chebyshev distance (m) to evict a sheet's CityLight height pictures.
const AT_ONCE := 10            ## So many sheets the workers build before the ticket on the screen is drawn again (see start), and ten times as many of the small parts.
const SHEET := 6               ## A sheet takes as long as so many of those.
const LM_CACHE_PATH := "user://paris_lm_manifest_v1.bin"
const LM_CACHE_VERSION := 1

var focus := ParisMap.START
var _start_focus := ParisMap.START
var _n_sheets := 0
var _n_landmarks := 0
var _around_cols := 0
var _around_rows := 0
var _n_around := 0
var _parts: Array[CityChunk] = []          ## Far sheets, then landmarks, then merged around blocks.
var _sheet_coords: Array[Vector2i] = []
var _sheet_rects: Array[Rect2] = []
var _sheet_chunk_keys: Array = []          ## Of each sheet: Array[Vector2i] of chunk keys.
var _sheet_tree_data: Array = []           ## Of each sheet: [trees, numbers, tree_at, origin] or null.
var _around_tree_data: Array = []          ## Of each around block: [trees, origin, box_pos, box_size] or null.
var _pictures: Array = []                  ## Startup staging: sheet -> Dictionary of chunk pictures.
var _sheet_woods: Array = []               ## Startup staging: sheet -> Array[MultiMesh].
var _around_woods: Array = []              ## Startup staging: around block -> Array[MultiMesh].
var _crowns: Array[ArrayMesh] = []         ## The trees for far sheets (patchwork), by kind.
var _around_crowns: Array[ArrayMesh] = []  ## The trees for outer around blocks (non-patchwork), by kind.
var _woods: Array[RID] = []                ## All currently mounted far-tree RenderingServer instances.
var _sheet_wood_rids: Array = []           ## Per sheet: Array[RID].
var _sheet_wood_meshes: Array = []         ## Per sheet: Array[MultiMesh] keeping RIDs alive.
var _sheet_wood_loaded := PackedByteArray()
var _around_wood_rids: Array = []          ## Per around block: Array[RID].
var _around_wood_meshes: Array = []        ## Per around block: Array[MultiMesh] keeping RIDs alive.
var _around_wood_loaded := PackedByteArray()
var _pic_loaded := PackedByteArray()       ## Per sheet: 1 while its chunk pictures are registered in CityLight.
var _lm_meta: Array = []                   ## Per landmark: [origin, reach, box_pos, box_size].
var _lm_origin := PackedVector3Array()
var _lm_reach := PackedVector2Array()
var _lm_box_pos := PackedVector3Array()
var _lm_box_size := PackedVector3Array()
var _lm_streamed := PackedByteArray()      ## 1 for local/mid-range landmark LODs (0 < reach.y <= SKYLINE_REACH).
var _lm_loaded := PackedByteArray()        ## 1 while mounted in `_parts[_n_sheets + k]`.
var _lm_manifest_hit := false
var _lm_sig: Array = []
var _landmark_mat: Material
var _near := {}                            ## Vector2i -> true, the chunks that ChunkManager draws.
var _mask: Image                           ## A pixel for each chunk of the map: whether it is one of them.
var _mask_texture: ImageTexture
var _landmarks: Array[CityChunk] = []      ## Currently loaded shadow-casting landmarks.
var _landmark_boxes: Array[AABB] = []
var _last_shadow_at := Vector3(INF, 0.0, 0.0)
var _falling := {}                         ## The merged around blocks that fall apart, by number.
var _last_stream_at := Vector3(INF, 0.0, 0.0)
var _light: CityLight
var _finished := false
var _job := -1
var _lock := Mutex.new()
var _lm_pending := {}                      ## landmark index -> WorkerThreadPool task id
var _pic_pending := {}                     ## sheet index -> WorkerThreadPool task id
var _sheet_tree_pending := {}              ## sheet index -> WorkerThreadPool task id
var _around_tree_pending := {}             ## around block index -> WorkerThreadPool task id
var _lm_ready: Array = []                  ## [[k, CityChunk], ...]
var _pic_ready: Array = []                 ## [[s, Dictionary], ...]
var _sheet_tree_ready: Array = []          ## [[s, Array[MultiMesh]], ...]
var _around_tree_ready: Array = []         ## [[b, Array[MultiMesh]], ...]


## Starts the work; finish() waits for it.
func start(initial_focus := Vector3(INF, 0.0, 0.0)) -> void:
	var map := City.paris
	if is_finite(initial_focus.x):
		focus = initial_focus
	_start_focus = focus
	_sheet_coords = map.sheets()
	_n_sheets = _sheet_coords.size()
	_n_landmarks = map.landmarks
	_around_cols = ceili(float(map.around.x) / AROUND_GROUP)
	_around_rows = ceili(float(map.around.y) / AROUND_GROUP)
	_n_around = _around_cols * _around_rows
	for kind in ChunkBuilder.TREES:
		_crowns.append(Look.far_crown(kind + "speck", true))
		_around_crowns.append(Look.far_crown(kind + "speck", false))
	_mask = Image.create_empty(map.chunk_count().x, map.chunk_count().y, false, Image.FORMAT_R8)
	_mask_texture = ImageTexture.create_from_image(_mask)
	ParisLook.hide_loaded(_mask_texture, map.first_chunk())
	_landmark_mat = ParisLook.landmark_material()
	var s_size := map.sheet_size()
	_sheet_rects.resize(_n_sheets)
	for i in _n_sheets:
		_sheet_rects[i] = Rect2(map.corner + Vector2(_sheet_coords[i]) * s_size, s_size)
	_sheet_chunk_keys.resize(_n_sheets)
	_sheet_tree_data.resize(_n_sheets)
	_around_tree_data.resize(_n_around)
	_pictures.resize(_n_sheets)
	_sheet_woods.resize(_n_sheets)
	_around_woods.resize(_n_around)
	_lm_meta.resize(_n_landmarks)
	_lm_sig = _lm_signature(map)
	_lm_manifest_hit = _load_lm_manifest(_lm_sig)
	_parts.resize(_n_sheets + _n_landmarks + _n_around)
	if MetroTicket.filling == null:
		_job = WorkerThreadPool.add_group_task(_build, _parts.size(), -1, true, "Paris around")
		return
	# A picture of the ticket is not drawn before the renderer has taken in all that the workers hand it, and they hand it something all the time:
	# in one go it stood still for six seconds. So they get some at a time. It takes no longer.
	var from := 0
	while from < _parts.size():
		var some := mini(AT_ONCE if from < _n_sheets else AT_ONCE * 10, _parts.size() - from)
		WorkerThreadPool.wait_for_group_task_completion(WorkerThreadPool.add_group_task(func(i: int) -> void: _build(from + i), some, -1, true, "Paris around"))
		from += some
		MetroTicket.tell(mini(from, _n_sheets) * SHEET + from, _n_sheets * SHEET + _parts.size())


## `light` learns how high the city is around the current focus.
func finish(light: CityLight) -> void:
	if _finished or _parts.is_empty():
		return
	if _job >= 0:
		WorkerThreadPool.wait_for_group_task_completion(_job)
	_job = -1
	_light = light
	_lm_origin.resize(_n_landmarks)
	_lm_reach.resize(_n_landmarks)
	_lm_box_pos.resize(_n_landmarks)
	_lm_box_size.resize(_n_landmarks)
	_lm_streamed.resize(_n_landmarks)
	_lm_loaded.resize(_n_landmarks)
	_lm_loaded.fill(0)
	for k in _n_landmarks:
		var m: Array = _lm_meta[k]
		_lm_origin[k] = m[0]
		var reach: Vector2 = m[1]
		_lm_reach[k] = reach
		_lm_box_pos[k] = m[2]
		_lm_box_size[k] = m[3]
		_lm_streamed[k] = 1 if (reach.y > 0.0 and reach.y <= SKYLINE_REACH) else 0
	if not _lm_manifest_hit:
		_save_lm_manifest(_lm_sig)
	_lm_meta.clear()

	_pic_loaded.resize(_n_sheets)
	_pic_loaded.fill(0)
	_sheet_wood_loaded.resize(_n_sheets)
	_sheet_wood_loaded.fill(0)
	_sheet_wood_rids.resize(_n_sheets)
	_sheet_wood_meshes.resize(_n_sheets)
	for i in _n_sheets:
		_sheet_wood_rids[i] = []
		_sheet_wood_meshes[i] = []
	_around_wood_loaded.resize(_n_around)
	_around_wood_loaded.fill(0)
	_around_wood_rids.resize(_n_around)
	_around_wood_meshes.resize(_n_around)
	for b in _n_around:
		_around_wood_rids[b] = []
		_around_wood_meshes[b] = []

	var scenario := get_world_3d().scenario
	for i in _parts.size():
		var p := _parts[i]
		if p == null:
			continue
		var is_lm := i >= _n_sheets and i < _n_sheets + _n_landmarks
		if i < _n_sheets:
			p.show(scenario, false)
			var woods: Array = _sheet_woods[i] if _sheet_woods[i] != null else []
			if not woods.is_empty():
				_sheet_wood_loaded[i] = 1
				for t: MultiMesh in woods:
					_show_trees(t, p.origin, _sheet_wood_rids[i], _sheet_wood_meshes[i])
			var pics: Dictionary = _pictures[i] if _pictures[i] != null else {}
			if not pics.is_empty():
				_pic_loaded[i] = 1
				for k: Vector2i in pics:
					light.add_chunk(k, pics[k])
		elif is_lm:
			_mount_landmark(i - _n_sheets, p, scenario)
		else:
			p.show(scenario, false)
			var b := i - _n_sheets - _n_landmarks
			var woods: Array = _around_woods[b] if _around_woods[b] != null else []
			if not woods.is_empty():
				_around_wood_loaded[b] = 1
				for t: MultiMesh in woods:
					_show_trees(t, p.origin, _around_wood_rids[b], _around_wood_meshes[b])
	_pictures.clear()
	_sheet_woods.clear()
	_around_woods.clear()
	_finished = true
	_last_stream_at = _start_focus
	if focus.distance_squared_to(_start_focus) > 10000.0:
		sync_now(focus)
	else:
		_update_landmark_shadows()


## Synchronously loads all nearby pictures, far-sheet trees, and streaming landmarks for `p`
## (used on teleport or a large jump before `CityLight.refresh()`).
func sync_now(p: Vector3) -> void:
	focus = p
	if not _finished:
		return
	_wait_pending()
	_drain_ready(100000)
	_last_stream_at = focus
	var scenario := get_world_3d().scenario

	# Evict everything beyond the unload radius first.
	for s in _n_sheets:
		if _pic_loaded[s] == 1 and _sheet_dist_cheb(s, focus) > PIC_OUT:
			_unload_pictures(s)
		if _sheet_wood_loaded[s] == 1 and _sheet_dist(s, focus) > TREE_OUT:
			_unload_trees(_sheet_wood_rids[s], _sheet_wood_meshes[s])
			_sheet_wood_loaded[s] = 0
	for b in _n_around:
		if _around_wood_loaded[b] == 1 and _around_tree_dist(b, focus) > TREE_OUT:
			_unload_trees(_around_wood_rids[b], _around_wood_meshes[b])
			_around_wood_loaded[b] = 0
	for k in _n_landmarks:
		if _lm_streamed[k] == 1 and _lm_loaded[k] == 1 and _aabb_dist(_lm_box_pos[k], _lm_box_size[k], focus) > _lm_reach[k].y + LM_MARGIN_OUT:
			_unmount_landmark(k)

	# Collect everything needed at the new focus and build in parallel.
	var want_pics: Array[int] = []
	var want_sheet_trees: Array[int] = []
	for s in _n_sheets:
		if _pic_loaded[s] == 0 and _sheet_dist_cheb(s, focus) < PIC_IN:
			want_pics.append(s)
		if _sheet_wood_loaded[s] == 0 and _sheet_tree_data[s] != null and _sheet_dist(s, focus) < TREE_IN:
			want_sheet_trees.append(s)
	var want_around_trees: Array[int] = []
	for b in _n_around:
		if _around_wood_loaded[b] == 0 and _around_tree_data[b] != null and _around_tree_dist(b, focus) < TREE_IN:
			want_around_trees.append(b)
	var want_lms: Array[int] = []
	for k in _n_landmarks:
		if _lm_streamed[k] == 1 and _lm_loaded[k] == 0 and _aabb_dist(_lm_box_pos[k], _lm_box_size[k], focus) <= _lm_reach[k].y + LM_MARGIN_IN:
			want_lms.append(k)

	var pic_out: Array = []
	pic_out.resize(want_pics.size())
	var st_out: Array = []
	st_out.resize(want_sheet_trees.size())
	var at_out: Array = []
	at_out.resize(want_around_trees.size())
	var lm_out: Array = []
	lm_out.resize(want_lms.size())

	var total := want_pics.size() + want_sheet_trees.size() + want_around_trees.size() + want_lms.size()
	if total > 0:
		var n0 := want_pics.size()
		var n1 := n0 + want_sheet_trees.size()
		var n2 := n1 + want_around_trees.size()
		var gjob := WorkerThreadPool.add_group_task(func(idx: int) -> void:
			if idx < n0:
				var s := want_pics[idx]
				var at := _sheet_coords[s]
				pic_out[idx] = _cut(ParisMap.read("far_%d_%d.bin" % [at.x, at.y]))
			elif idx < n1:
				var j := idx - n0
				var td: Array = _sheet_tree_data[want_sheet_trees[j]]
				st_out[j] = _plant_sheet(td[0], td[1], td[2], td[3], _crowns)
			elif idx < n2:
				var j := idx - n1
				var td: Array = _around_tree_data[want_around_trees[j]]
				at_out[j] = _plant_rows(td[0], td[1], _around_crowns)
			else:
				var j := idx - n2
				lm_out[j] = _load_landmark(want_lms[j], _landmark_mat)
		, total, -1, true, "Paris around sync")
		WorkerThreadPool.wait_for_group_task_completion(gjob)

	if _light != null:
		for idx in want_pics.size():
			var s := want_pics[idx]
			var pics: Dictionary = pic_out[idx]
			if not pics.is_empty():
				_pic_loaded[s] = 1
				for ck: Vector2i in pics:
					_light.add_chunk(ck, pics[ck])
	for idx in want_sheet_trees.size():
		var s := want_sheet_trees[idx]
		var woods: Array = st_out[idx]
		_sheet_wood_loaded[s] = 1
		var origin: Vector3 = _sheet_tree_data[s][3]
		for t: MultiMesh in woods:
			_show_trees(t, origin, _sheet_wood_rids[s], _sheet_wood_meshes[s])
	for idx in want_around_trees.size():
		var b := want_around_trees[idx]
		var woods: Array = at_out[idx]
		_around_wood_loaded[b] = 1
		var origin: Vector3 = _around_tree_data[b][1]
		for t: MultiMesh in woods:
			_show_trees(t, origin, _around_wood_rids[b], _around_wood_meshes[b])
	for idx in want_lms.size():
		var k := want_lms[idx]
		var chunk: CityChunk = lm_out[idx]
		_parts[_n_sheets + k] = chunk
		_mount_landmark(k, chunk, scenario)
	_update_landmark_shadows()


func _process(_delta: float) -> void:
	if not _finished:
		return
	_drain_ready(4)
	if _last_stream_at.distance_squared_to(focus) > 625.0:
		_last_stream_at = focus
		_update_streaming()
	if not _landmarks.is_empty() and _last_shadow_at.distance_squared_to(focus) > 400.0:
		_update_landmark_shadows()


func _update_streaming() -> void:
	for s in _n_sheets:
		var dc := _sheet_dist_cheb(s, focus)
		if _pic_loaded[s] == 1 and dc > PIC_OUT:
			_unload_pictures(s)
		elif _pic_loaded[s] == 0 and dc < PIC_IN and not _pic_pending.has(s):
			var at := _sheet_coords[s]
			_pic_pending[s] = WorkerThreadPool.add_task(_task_pictures.bind(s, at), false, "Paris light pic")
		if _sheet_tree_data[s] != null:
			var dt := _sheet_dist(s, focus)
			if _sheet_wood_loaded[s] == 1 and dt > TREE_OUT:
				_unload_trees(_sheet_wood_rids[s], _sheet_wood_meshes[s])
				_sheet_wood_loaded[s] = 0
			elif _sheet_wood_loaded[s] == 0 and dt < TREE_IN and not _sheet_tree_pending.has(s):
				var td: Array = _sheet_tree_data[s]
				_sheet_tree_pending[s] = WorkerThreadPool.add_task(_task_sheet_trees.bind(s, td[0], td[1], td[2], td[3], _crowns), false, "Paris far trees")
	for b in _n_around:
		if _around_tree_data[b] == null:
			continue
		var dt := _around_tree_dist(b, focus)
		if _around_wood_loaded[b] == 1 and dt > TREE_OUT:
			_unload_trees(_around_wood_rids[b], _around_wood_meshes[b])
			_around_wood_loaded[b] = 0
		elif _around_wood_loaded[b] == 0 and dt < TREE_IN and not _around_tree_pending.has(b):
			var td: Array = _around_tree_data[b]
			_around_tree_pending[b] = WorkerThreadPool.add_task(_task_around_trees.bind(b, td[0], td[1], _around_crowns), false, "Paris around trees")
	for k in _n_landmarks:
		if _lm_streamed[k] == 0:
			continue
		var d := _aabb_dist(_lm_box_pos[k], _lm_box_size[k], focus)
		var ry := _lm_reach[k].y
		if _lm_loaded[k] == 1 and d > ry + LM_MARGIN_OUT:
			_unmount_landmark(k)
		elif _lm_loaded[k] == 0 and d <= ry + LM_MARGIN_IN and not _lm_pending.has(k):
			_lm_pending[k] = WorkerThreadPool.add_task(_task_landmark.bind(k, _landmark_mat), false, "Paris landmark")


func _task_pictures(s: int, at: Vector2i) -> void:
	var pics := _cut(ParisMap.read("far_%d_%d.bin" % [at.x, at.y]))
	_lock.lock()
	_pic_ready.append([s, pics])
	_lock.unlock()


func _task_sheet_trees(s: int, rows: PackedFloat32Array, numbers: PackedInt32Array, from: PackedInt32Array, origin: Vector3, crowns: Array[ArrayMesh]) -> void:
	var woods := _plant_sheet(rows, numbers, from, origin, crowns)
	_lock.lock()
	_sheet_tree_ready.append([s, woods])
	_lock.unlock()


func _task_around_trees(b: int, rows: PackedFloat32Array, origin: Vector3, crowns: Array[ArrayMesh]) -> void:
	var woods := _plant_rows(rows, origin, crowns)
	_lock.lock()
	_around_tree_ready.append([b, woods])
	_lock.unlock()


func _task_landmark(k: int, mat: Material) -> void:
	var chunk := _load_landmark(k, mat)
	_lock.lock()
	_lm_ready.append([k, chunk])
	_lock.unlock()


func _drain_ready(budget: int) -> void:
	var pics_done: Array = []
	var st_done: Array = []
	var at_done: Array = []
	var lm_done: Array = []
	_lock.lock()
	var left := budget
	while left > 0 and not _pic_ready.is_empty():
		pics_done.append(_pic_ready.pop_front())
		left -= 1
	while left > 0 and not _sheet_tree_ready.is_empty():
		st_done.append(_sheet_tree_ready.pop_front())
		left -= 1
	while left > 0 and not _around_tree_ready.is_empty():
		at_done.append(_around_tree_ready.pop_front())
		left -= 1
	while left > 0 and not _lm_ready.is_empty():
		lm_done.append(_lm_ready.pop_front())
		left -= 1
	_lock.unlock()
	if pics_done.is_empty() and st_done.is_empty() and at_done.is_empty() and lm_done.is_empty():
		return
	var scenario := get_world_3d().scenario
	for item: Array in pics_done:
		var s: int = item[0]
		if _pic_pending.has(s):
			WorkerThreadPool.wait_for_task_completion(_pic_pending[s])
			_pic_pending.erase(s)
		if _pic_loaded[s] == 0 and _light != null and _sheet_dist_cheb(s, focus) <= PIC_OUT:
			var pics: Dictionary = item[1]
			_pic_loaded[s] = 1
			for ck: Vector2i in pics:
				_light.add_chunk(ck, pics[ck])
	for item: Array in st_done:
		var s: int = item[0]
		if _sheet_tree_pending.has(s):
			WorkerThreadPool.wait_for_task_completion(_sheet_tree_pending[s])
			_sheet_tree_pending.erase(s)
		if _sheet_wood_loaded[s] == 0 and _sheet_dist(s, focus) <= TREE_OUT:
			_sheet_wood_loaded[s] = 1
			var origin: Vector3 = _sheet_tree_data[s][3]
			for t: MultiMesh in item[1]:
				_show_trees(t, origin, _sheet_wood_rids[s], _sheet_wood_meshes[s])
	for item: Array in at_done:
		var b: int = item[0]
		if _around_tree_pending.has(b):
			WorkerThreadPool.wait_for_task_completion(_around_tree_pending[b])
			_around_tree_pending.erase(b)
		if _around_wood_loaded[b] == 0 and _around_tree_dist(b, focus) <= TREE_OUT:
			_around_wood_loaded[b] = 1
			var origin: Vector3 = _around_tree_data[b][1]
			for t: MultiMesh in item[1]:
				_show_trees(t, origin, _around_wood_rids[b], _around_wood_meshes[b])
	var mounted_lm := false
	for item: Array in lm_done:
		var k: int = item[0]
		if _lm_pending.has(k):
			WorkerThreadPool.wait_for_task_completion(_lm_pending[k])
			_lm_pending.erase(k)
		if _lm_loaded[k] == 0 and _aabb_dist(_lm_box_pos[k], _lm_box_size[k], focus) <= _lm_reach[k].y + LM_MARGIN_OUT:
			var chunk: CityChunk = item[1]
			_parts[_n_sheets + k] = chunk
			_mount_landmark(k, chunk, scenario)
			mounted_lm = true
	if mounted_lm:
		_last_shadow_at = Vector3(INF, 0.0, 0.0)


func _wait_pending() -> void:
	for d: Dictionary in [_lm_pending, _pic_pending, _sheet_tree_pending, _around_tree_pending]:
		for id: int in d.values():
			WorkerThreadPool.wait_for_task_completion(id)
		d.clear()


func _mount_landmark(k: int, p: CityChunk, scenario: RID) -> void:
	var casts := p.reach == Vector2.ZERO or p.reach.x < Look.SHADOW_REACH + 20.0
	p.show(scenario, casts)
	_lm_loaded[k] = 1
	if casts:
		_landmarks.append(p)
		_landmark_boxes.append(AABB(_lm_box_pos[k], _lm_box_size[k]))


func _unmount_landmark(k: int) -> void:
	var idx := _n_sheets + k
	var p := _parts[idx]
	if p != null:
		var si := _landmarks.find(p)
		if si >= 0:
			var last := _landmarks.size() - 1
			if si != last:
				_landmarks[si] = _landmarks[last]
				_landmark_boxes[si] = _landmark_boxes[last]
			_landmarks.resize(last)
			_landmark_boxes.resize(last)
		p.dispose()
		_parts[idx] = null
	_lm_loaded[k] = 0


func _unload_pictures(s: int) -> void:
	if _light != null and _sheet_chunk_keys[s] != null:
		for ck: Vector2i in _sheet_chunk_keys[s]:
			_light.remove_chunk(ck)
	_pic_loaded[s] = 0


func _unload_trees(rids: Array, meshes: Array) -> void:
	for r: RID in rids:
		RenderingServer.free_rid(r)
		var wi := _woods.find(r)
		if wi >= 0:
			var last := _woods.size() - 1
			if wi != last:
				_woods[wi] = _woods[last]
			_woods.resize(last)
	rids.clear()
	meshes.clear()


func _update_landmark_shadows() -> void:
	_last_shadow_at = focus
	var reach := Look.SHADOW_REACH + 20.0
	var reach2 := reach * reach
	for i in _landmarks.size():
		var b := _landmark_boxes[i]
		var near := focus.clamp(b.position, b.end)
		_landmarks[i].set_cast_shadows(near.distance_squared_to(focus) < reach2)


## The famous buildings whose box a line of sight meets, as the numbers of their files. Of several versions, the one drawn at that distance.
func landmarks_on(eye: Vector3, to: Vector3) -> PackedInt32Array:
	var out := PackedInt32Array()
	for k in _lm_box_pos.size():
		var away := _aabb_dist(_lm_box_pos[k], _lm_box_size[k], eye)
		if away >= _lm_reach[k].x and (_lm_reach[k].y == 0.0 or away < _lm_reach[k].y) and AABB(_lm_box_pos[k], _lm_box_size[k]).intersects_segment(eye, to) != null:
			out.append(k)
	return out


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


## The suburbs near the player fall apart as the holodeck takes their place, or stand as they were.
func dissolve(on: bool) -> void:
	for i in range(_n_sheets + _n_landmarks, _parts.size()):
		var p := _parts[i]
		if p == null:
			continue
		var near := Vector2(focus.x, focus.z).clamp(Vector2(p.origin.x, p.origin.z) - Vector2(AROUND_REACH, AROUND_REACH), Vector2(p.origin.x, p.origin.z) + Vector2(AROUND_REACH, AROUND_REACH))
		var yes := on and near.distance_squared_to(Vector2(focus.x, focus.z)) < 700.0 * 700.0
		if yes != _falling.has(i):
			if yes:
				_falling[i] = true
			else:
				_falling.erase(i)
			p.override_materials(ParisLook.gone_wall_material() if yes else null, ParisLook.gone_material() if yes else null)


## Number of landmarks currently mounted in memory (for budget tests / diagnostics).
func loaded_landmark_count() -> int:
	return _lm_loaded.count(1)


func _show_trees(t: MultiMesh, origin: Vector3, rids: Array, meshes: Array) -> void:
	meshes.append(t)
	var i := RenderingServer.instance_create2(t.get_rid(), get_world_3d().scenario)
	RenderingServer.instance_set_transform(i, Transform3D(Basis.IDENTITY, origin))
	RenderingServer.instance_geometry_set_cast_shadows_setting(i, RenderingServer.SHADOW_CASTING_SETTING_OFF)
	# Up to where its nearest corner is too far away; the shader looks at each tree.
	RenderingServer.instance_geometry_set_visibility_range(i, 0.0, ParisChunks.TREE_RANGE + t.custom_aabb.size.length() * 0.5, 0.0, 0.0, RenderingServer.VISIBILITY_RANGE_FADE_DISABLED)
	rids.append(i)
	_woods.append(i)


func _sheet_dist(s: int, p: Vector3) -> float:
	var r := _sheet_rects[s]
	var at := Vector2(p.x, p.z)
	return at.distance_to(at.clamp(r.position, r.end))


func _sheet_dist_cheb(s: int, p: Vector3) -> float:
	var r := _sheet_rects[s]
	var dx := maxf(0.0, maxf(r.position.x - p.x, p.x - r.end.x))
	var dz := maxf(0.0, maxf(r.position.y - p.z, p.z - r.end.y))
	return maxf(dx, dz)


func _around_tree_dist(b: int, p: Vector3) -> float:
	var td: Array = _around_tree_data[b]
	return _aabb_dist(td[2], td[3], p)


static func _aabb_dist(pos: Vector3, sz: Vector3, p: Vector3) -> float:
	var near := p.clamp(pos, pos + sz)
	return near.distance_to(p)


static func _verts_aabb(v: PackedVector3Array, origin: Vector3) -> AABB:
	if v.is_empty():
		return AABB(origin, Vector3.ZERO)
	var lo := v[0]
	var hi := v[0]
	for i in range(1, v.size()):
		var p := v[i]
		lo = lo.min(p)
		hi = hi.max(p)
	return AABB(origin + lo, hi - lo)


static func _file_sig(path: String) -> Array:
	var mtime := FileAccess.get_modified_time(path)
	var sz := -1
	var f := FileAccess.open(path, FileAccess.READ)
	if f != null:
		sz = f.get_length()
	return [mtime, sz]


static func _lm_signature(map: ParisMap) -> Array:
	var last_i := maxi(map.landmarks - 1, 0)
	return [
		LM_CACHE_VERSION,
		map.landmarks,
		map.corner,
		map.size,
		_file_sig(ParisMap.FOLDER + "map.bin"),
		_file_sig(ParisMap.FOLDER + "landmark_0.bin"),
		_file_sig(ParisMap.FOLDER + "landmark_%d.bin" % last_i),
	]


func _load_lm_manifest(sig: Array) -> bool:
	if not FileAccess.file_exists(LM_CACHE_PATH):
		return false
	var bytes := FileAccess.get_file_as_bytes(LM_CACHE_PATH)
	if bytes.is_empty():
		return false
	var cached: Variant = bytes_to_var(bytes)
	if not (cached is Dictionary) or cached.get("sig", []) != sig:
		return false
	var meta: Variant = cached.get("meta", null)
	if not (meta is Array) or meta.size() != _n_landmarks:
		return false
	_lm_meta = meta
	return true


func _save_lm_manifest(sig: Array) -> void:
	var f := FileAccess.open(LM_CACHE_PATH, FileAccess.WRITE)
	if f == null:
		return
	f.store_buffer(var_to_bytes({"sig": sig, "meta": _lm_meta}))


func _build(i: int) -> void:
	if i >= _n_sheets + _n_landmarks:
		_parts[i] = _build_around_block(i - _n_sheets - _n_landmarks)
		return
	if i < _n_sheets:
		var t := CityChunk.new()
		var at := _sheet_coords[i]
		var d := ParisMap.read("far_%d_%d.bin" % [at.x, at.y])
		t.origin = d["origin"][0]
		var numbers: PackedInt32Array = d["numbers"]
		if numbers.has(CanalYard.NUMBER):
			CanalYard.new().build(d, true)
		if not (d["v"] as PackedVector3Array).is_empty():
			t.base_mesh = ParisChunks.static_mesh(d)
		t.court_mesh = ParisChunks.flat_walls(d["walls"], d["homes"], false, d["wall_of"])
		var keys: Array[Vector2i] = []
		keys.resize(numbers.size())
		for ci in numbers.size():
			keys[ci] = _key(numbers[ci])
		_sheet_chunk_keys[i] = keys
		var rows := RailBed.clear_trees(d["trees"], t.origin, true)
		if not rows.is_empty():
			var from: PackedInt32Array = d["tree_at"]
			_sheet_tree_data[i] = [rows, numbers, from, t.origin]
			if _sheet_dist(i, _start_focus) < TREE_IN:
				_sheet_woods[i] = _plant_sheet(rows, numbers, from, t.origin, _crowns)
		if _sheet_dist_cheb(i, _start_focus) < PIC_IN:
			_pictures[i] = _cut(d)
		_parts[i] = t
	else:
		var k := i - _n_sheets
		if _lm_manifest_hit:
			var m: Array = _lm_meta[k]
			var reach: Vector2 = m[1]
			if reach.y > 0.0 and reach.y <= SKYLINE_REACH and _aabb_dist(m[2], m[3], _start_focus) > reach.y + LM_MARGIN_IN:
				return
		var d := _read_landmark(k)
		var origin: Vector3 = d["origin"][0]
		var reach := Vector2(d["reach"][0], d["reach"][1]) if d.has("reach") else Vector2.ZERO
		var verts: PackedVector3Array = d["v"]
		if not _lm_manifest_hit:
			var box := _verts_aabb(verts, origin)
			_lm_meta[k] = [origin, reach, box.position, box.size]
			if reach.y > 0.0 and reach.y <= SKYLINE_REACH and _aabb_dist(box.position, box.size, _start_focus) > reach.y + LM_MARGIN_IN:
				return
		var t := CityChunk.new()
		t.origin = origin
		t.reach = reach
		if not verts.is_empty():
			t.base_mesh = ParisChunks.static_mesh(d)
			t.base_mesh.surface_set_material(0, _landmark_mat)
		_parts[i] = t


static func _read_landmark(k: int) -> Dictionary:
	var d := ParisMap.read("landmark_%d.bin" % k)
	for line in City.paris.rails:
		UnderStation.clear(line, d)
		RailGallery.open(line, d)
	Terminus.open_doors(d)
	return d


static func _load_landmark(k: int, mat: Material) -> CityChunk:
	var d := _read_landmark(k)
	var t := CityChunk.new()
	t.origin = d["origin"][0]
	if not (d["v"] as PackedVector3Array).is_empty():
		t.base_mesh = ParisChunks.static_mesh(d)
		t.base_mesh.surface_set_material(0, mat)
	if d.has("reach"):
		t.reach = Vector2(d["reach"][0], d["reach"][1])
	return t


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
		var lo := Vector3(INF, INF, INF)
		var hi := Vector3(-INF, -INF, -INF)
		for k in range(0, trees.size(), ParisChunks.TREE):
			var tp := Vector3(trees[k], trees[k + 1], trees[k + 2]) + t.origin
			lo = lo.min(tp)
			hi = hi.max(tp)
		_around_tree_data[b] = [trees, t.origin, lo, hi - lo]
		if _aabb_dist(lo, hi - lo, _start_focus) < TREE_IN:
			_around_woods[b] = _plant_rows(trees, t.origin, _around_crowns)
	return t


## Which chunk has this number: see number_of() in tools/paris/bake.py.
static func _key(number: int) -> Vector2i:
	return Vector2i(number % 1000 - 500, number / 1000 - 500)


## The pictures of a sheet's chunks.
static func _cut(d: Dictionary) -> Dictionary:
	var numbers: PackedInt32Array = d["numbers"]
	var all: PackedByteArray = d["pictures"]
	var one := all.size() / numbers.size()
	var out := {}
	for i in numbers.size():
		out[_key(numbers[i])] = all.slice(i * one, (i + 1) * one)
	return out


## Builds one far-crown MultiMesh per tree kind from flat local-space rows (used by outer around blocks).
static func _plant_rows(rows: PackedFloat32Array, origin: Vector3, crowns: Array[ArrayMesh]) -> Array:
	var trees: Array[Dictionary] = []
	for i in range(0, rows.size(), ParisChunks.TREE):
		trees.append(ParisChunks.tree_at(rows, i, origin))
	return _forest(trees, origin, crowns)


## The trees of a sheet, one MultiMesh per kind, as ParisChunks.plant() puts them into the chunks.
static func _plant_sheet(rows: PackedFloat32Array, numbers: PackedInt32Array, from: PackedInt32Array, sheet_origin: Vector3, crowns: Array[ArrayMesh]) -> Array:
	var trees: Array[Dictionary] = []
	for c in numbers.size():
		var origin := Vector3(_key(numbers[c]).x, 0.0, _key(numbers[c]).y) * City.CHUNK
		for i in range(from[c], from[c + 1]):
			trees.append(ParisChunks.tree_at(rows, i * ParisChunks.TREE, origin))
	return _forest(trees, sheet_origin, crowns)


## Trees of ParisChunks.tree_at() as they are seen from afar, a MultiMesh for each kind there is.
static func _forest(trees: Array[Dictionary], origin: Vector3, crowns: Array[ArrayMesh]) -> Array:
	var out: Array = []
	for kind in crowns.size():
		var data := PackedFloat32Array()
		var bounds := AABB()
		var at := 0
		data.resize(trees.size() * 16)
		for tree in trees:
			if tree["kind"] != kind:
				continue
			var p: Vector3 = tree["pos"] - origin
			var col: Color = tree["color"]
			var x: float = cos(tree["yaw"]) * tree["wide"]
			var z: float = sin(tree["yaw"]) * tree["wide"]
			bounds = AABB(p, Vector3.ZERO) if at == 0 else bounds.expand(p)
			data[at] = x
			data[at + 2] = z
			data[at + 3] = p.x
			data[at + 5] = tree["scale"]
			data[at + 7] = p.y
			data[at + 8] = -z
			data[at + 10] = x
			data[at + 11] = p.z
			data[at + 12] = col.r
			data[at + 13] = col.g
			data[at + 14] = col.b
			data[at + 15] = 1.0
			at += 16
		if at == 0:
			continue
		data.resize(at)
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.mesh = crowns[kind]
		mm.instance_count = at / 16
		mm.custom_aabb = bounds.grow(7.0).expand(bounds.end + Vector3.UP * 24.0)
		mm.buffer = data
		out.append(mm)
	return out


func _exit_tree() -> void:
	if _job >= 0:
		WorkerThreadPool.wait_for_group_task_completion(_job)
		_job = -1
	_wait_pending()
	_lock.lock()
	_lm_ready.clear()
	_pic_ready.clear()
	_sheet_tree_ready.clear()
	_around_tree_ready.clear()
	_lock.unlock()
	for i in _woods:
		RenderingServer.free_rid(i)
	_woods.clear()
	_sheet_wood_rids.clear()
	_sheet_wood_meshes.clear()
	_around_wood_rids.clear()
	_around_wood_meshes.clear()
	for p in _parts:
		if p != null:
			p.dispose()
	_parts.clear()
	_landmarks.clear()
	_landmark_boxes.clear()
	_light = null
