class_name ParisAround
extends Node3D
## The city as it is seen from afar, always in memory: a light version of every chunk, drawn until ChunkManager has
## loaded the chunk itself; the famous buildings, as they are; a kilometre of plain buildings beyond the area, where nobody
## can go; and the roofs up to the horizon with the landmarks that stand out of them. Built once, on worker threads.

const FAR := 9000.0            ## The camera sees this far: the Eiffel tower is 3 km away.
const SIDE := 8                ## Squares per side beyond the area, see tools/paris/around.py.

var _files := PackedStringArray()
var _keys: Array = []                  ## The chunks; their files come first.
var _parts: Array[CityChunk] = []      ## One per file.
var _far := {}                         ## Vector2i -> CityChunk, the light version of a chunk.
var _near := {}                        ## Vector2i -> true, the chunks that ChunkManager draws.
var _job := -1


## Starts the work; finish() waits for it.
func start() -> void:
	_keys = City.paris.chunk_keys()
	for k: Vector2i in _keys:
		_files.append("far_%d_%d.bin" % [k.x, k.y])
	for i in City.paris.landmarks:
		_files.append("landmark_%d.bin" % i)
	for i in SIDE * SIDE:
		_files.append("around_%d_%d.bin" % [i % SIDE, i / SIDE])
	_parts.resize(_files.size())
	_job = WorkerThreadPool.add_group_task(_build, _files.size(), -1, true, "Paris around")


## `light` learns how high the city is.
func finish(light: CityLight) -> void:
	if _job < 0:
		return
	WorkerThreadPool.wait_for_group_task_completion(_job)
	_job = -1
	for p in _parts:
		p.show(get_world_3d().scenario)
	for i in _keys.size():
		var ch := _parts[i]
		light.add_chunk(ch.key, ch.picture)
		ch.picture = PackedByteArray()
		_far[ch.key] = ch
		ch.set_visible(not _near.has(ch.key))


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
	var d := ParisMap.read(_files[i])
	var t := CityChunk.new()
	if i < _keys.size():
		t.key = _keys[i]
		t.origin = Vector3(t.key.x, 0.0, t.key.y) * City.CHUNK
		t.picture = d["picture"]
	else:
		t.origin = d["origin"][0]
	if not (d["v"] as PackedVector3Array).is_empty():
		t.base_mesh = ParisChunks.static_mesh(d)
	if d.has("walls"):
		t.mesh = ParisChunks.flat_walls(d["walls"], d["homes"], false)
		t.court_mesh = ParisChunks.flat_walls(d["walls"], d["homes"], true)
		t.tree_range = ParisChunks.TREE_RANGE
		ParisChunks.plant(d["trees"], t)
	else:
		t.base_mesh.surface_set_material(0, ParisLook.landmark_material())
	_parts[i] = t


func _exit_tree() -> void:
	if _job >= 0:
		WorkerThreadPool.wait_for_group_task_completion(_job)
	for p in _parts:
		if p != null:
			p.dispose()
	_parts.clear()
	_far.clear()
