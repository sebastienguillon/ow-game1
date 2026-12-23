class_name ChunkManager
extends Node3D
## Streams city chunks around `focus` (the player or their vehicle).
##
## Worker threads build the chunks, nearest first and ahead of the direction of
## travel. The main thread only registers finished ones, within a small time
## budget, so crossing the city at full speed does not drop frames.

@export var view_radius := 5      ## Chunks (x 200 m) drawn around the focus.
@export var solid_radius := 1     ## Chunks with collision: physics only happens near the player.
@export var budget_ms := 0.8      ## Main-thread time allowed per frame.
@export var max_jobs := 3         ## Chunks being built at once.

var focus := Vector3.ZERO
var light: CityLight               ## Told about every chunk that loads. Null in the plain look.
var chunks := {}                  ## Vector2i -> CityChunk, those in the world.
var last_ms := 0.0                ## Time spent in the last update (profiling).
var _last_focus := Vector3.ZERO
var _travel := Vector3.ZERO       ## Smoothed movement per frame.
var _center := Vector2i(1 << 30, 1 << 30)
var _todo: Array[Vector2i] = []   ## Not started yet, furthest first (we pop from the end).
var _jobs := {}                   ## Vector2i -> WorkerThreadPool task id.
var _done: Array[CityChunk] = []  ## Built, waiting for the main thread. Guarded by _lock.
var _lock := Mutex.new()


func _ready() -> void:
	ChunkBuilder.warm_up()


func _exit_tree() -> void:
	for id: int in _jobs.values():
		WorkerThreadPool.wait_for_task_completion(id)
	_jobs.clear()
	_done.clear()
	for ch: CityChunk in chunks.values():
		ch.dispose()
	chunks.clear()
	CityChunk.free_shared()


func _process(_delta: float) -> void:
	_travel = _travel.lerp((focus - _last_focus).limit_length(5.0), 0.05)
	_last_focus = focus
	update(budget_ms)


func update(budget: float) -> void:
	var t0 := Time.get_ticks_usec()
	var c := City.chunk_of(focus)
	if c != _center:
		_center = c
		_refresh()
	while _jobs.size() < max_jobs and not _todo.is_empty():
		_start(_todo.pop_back(), false)
	while (Time.get_ticks_usec() - t0) * 0.001 < budget and _collect_one():
		pass
	_solidify(t0, budget)
	last_ms = (Time.get_ticks_usec() - t0) * 0.001


## Collision for the chunks around the focus. The one under the player cannot wait;
## the others are 200 m away or more when they are requested.
func _solidify(t0: int, budget: float) -> void:
	var space := get_world_3d().space
	var under: CityChunk = chunks.get(_center)
	if under != null:
		under.set_solid(true, space)
	for dz in range(-solid_radius, solid_radius + 1):
		for dx in range(-solid_radius, solid_radius + 1):
			var ch: CityChunk = chunks.get(_center + Vector2i(dx, dz))
			if ch != null and not ch.solid:
				if (Time.get_ticks_usec() - t0) * 0.001 > budget:
					return
				ch.set_solid(true, space)


## Builds everything around `focus` right now (used while loading).
func load_now() -> void:
	_center = City.chunk_of(focus)
	_last_focus = focus
	_travel = Vector3.ZERO
	_refresh()
	while not _todo.is_empty():
		_start(_todo.pop_back(), true)
	for key: Vector2i in _jobs.keys():
		WorkerThreadPool.wait_for_task_completion(_jobs[key])
		_jobs[key] = -1
	while _collect_one():
		pass
	update(1e9)


## True when the chunk at `p` is in the world, collision included.
func is_loaded_at(p: Vector3) -> bool:
	var ch: CityChunk = chunks.get(City.chunk_of(p))
	return ch != null and ch.solid


func pending() -> int:
	return _todo.size() + _jobs.size()


func _start(key: Vector2i, urgent: bool) -> void:
	_jobs[key] = WorkerThreadPool.add_task(_build.bind(key), urgent, "City chunk")


## Runs on a worker thread.
func _build(key: Vector2i) -> void:
	var ch := ChunkBuilder.build(key)
	_lock.lock()
	_done.append(ch)
	_lock.unlock()


## Brings one finished chunk into the world. Returns false if there is none.
func _collect_one() -> bool:
	_lock.lock()
	var ch: CityChunk = null if _done.is_empty() else _done.pop_back()
	_lock.unlock()
	if ch == null:
		return false
	var id: int = _jobs.get(ch.key, -1)
	if id >= 0:
		WorkerThreadPool.wait_for_task_completion(id)   # it has finished: this releases the task
	_jobs.erase(ch.key)
	if _distance(ch.key) <= view_radius + 1 and not chunks.has(ch.key):
		ch.show(get_world_3d().scenario)
		if light != null:
			light.add_chunk(ch.key, ch.picture)
			ch.picture = PackedByteArray()
		chunks[ch.key] = ch
	return true


func _distance(k: Vector2i) -> int:
	return maxi(absi(k.x - _center.x), absi(k.y - _center.y))


## The focus entered another chunk: drop what is too far, list what is missing.
func _refresh() -> void:
	for k: Vector2i in chunks.keys():
		var d := _distance(k)
		var ch: CityChunk = chunks[k]
		if d > view_radius + 1:
			ch.dispose()
			chunks.erase(k)
		elif d > solid_radius + 1:
			ch.set_solid(false, RID())
	_todo.clear()
	var ahead := focus
	if _travel.length() > 0.02:
		ahead += _travel.normalized() * City.CHUNK * 1.5
	var order := {}
	for dz in range(-view_radius, view_radius + 1):
		for dx in range(-view_radius, view_radius + 1):
			var k := _center + Vector2i(dx, dz)
			if City.chunk_has_land(k) and not chunks.has(k) and not _jobs.has(k):
				_todo.append(k)
				order[k] = Vector3((k.x + 0.5) * City.CHUNK, 0.0, (k.y + 0.5) * City.CHUNK).distance_squared_to(ahead)
	_todo.sort_custom(func(a: Vector2i, b: Vector2i) -> bool: return order[a] > order[b])
