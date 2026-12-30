class_name ChunkManager
extends Node3D
## Streams city chunks around `focus` (the player or their vehicle).
##
## Worker threads build the chunks, nearest first and ahead of the direction of
## travel. The main thread only registers finished ones, within a small time
## budget, so crossing the city at full speed does not drop frames.
##
## Chunks close to the focus also get a ChunkDetail.

@export var view_radius := 5      ## Chunks (x 200 m) drawn around the focus.
@export var solid_radius := 1     ## Chunks with collision: physics only happens near the player.
@export var budget_ms := 0.8      ## Main-thread time allowed per frame.
@export var max_jobs := 3         ## Chunks being built at once.
@export var detail_in := 130.0    ## Chunks closer than this (m) are drawn in detail...
@export var detail_out := 175.0   ## ...until they are further away than this.

const PARIS_RADIUS := 2           ## The same for Paris: beyond it, ParisAround draws the city.

var focus := Vector3.ZERO
var light: CityLight               ## Told about every chunk that loads. Null in tests, and in Paris (see ParisAround).
var around: ParisAround            ## Draws the chunks that are not loaded (Paris).
var holodeck: Holodeck             ## Shows what lies beyond the edge of Paris. Its squares are loaded like chunks.
var chunks := {}                  ## Vector2i -> CityChunk, those in the world.
var last_ms := 0.0                ## Time spent in the last update (profiling).
var _last_focus := Vector3.ZERO
var _travel := Vector3.ZERO       ## Smoothed movement per frame.
var _center := Vector2i(1 << 30, 1 << 30)
var _todo: Array[Vector2i] = []   ## Not started yet, furthest first (we pop from the end).
var _jobs := {}                   ## Vector2i -> WorkerThreadPool task id.
var _done: Array[CityChunk] = []  ## Built, waiting for the main thread. Guarded by _lock.
var _lock := Mutex.new()
var _detail_jobs := {}            ## Vector2i -> WorkerThreadPool task id.
var _details: Array[ChunkDetail] = []     ## Built, waiting for the main thread. Guarded by _lock.
var _growing: Array[ChunkDetail] = []     ## Shown, but not all of their trees and lamps are there.
var _leaving: Array[ChunkDetail] = []     ## Being taken apart, a few parts per frame.
var _detail_at := Vector3(INF, 0.0, 0.0)  ## Where the focus was when we last looked what is close.


func _ready() -> void:
	if City.paris != null:
		view_radius = PARIS_RADIUS
		ParisChunks.warm_up()
	else:
		ChunkBuilder.warm_up()


func _exit_tree() -> void:
	for id: int in _jobs.values():
		WorkerThreadPool.wait_for_task_completion(id)
	for id: int in _detail_jobs.values():
		WorkerThreadPool.wait_for_task_completion(id)
	_jobs.clear()
	_detail_jobs.clear()
	_done.clear()
	_details.clear()
	for ch: CityChunk in chunks.values():
		if ch.detail != null:
			_leaving.append(ch.detail)
	for d in _leaving:
		d.remove(1 << 60)
	_leaving.clear()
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
	_update_detail(t0, budget)
	while _jobs.size() + _detail_jobs.size() < max_jobs and not _todo.is_empty():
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
				ch.set_solid(true, space, t0 + int(minf(budget, 1e6) * 1000.0))


## Builds everything around `focus` right now (used while loading).
func load_now() -> void:
	_center = City.chunk_of(focus)
	_last_focus = focus
	_travel = Vector3.ZERO
	_refresh()
	while not _todo.is_empty():
		_start(_todo.pop_back(), true)
	var all := _jobs.size() + 9      # some nine of them get their detail as well
	var done := 0
	for key: Vector2i in _jobs.keys():
		WorkerThreadPool.wait_for_task_completion(_jobs[key])
		_jobs[key] = -1
		done += 1
		MetroTicket.tell(done, all)
	while _collect_one():
		pass
	_detail_at.x = INF
	_look_around(true)
	for id: int in _detail_jobs.values():
		WorkerThreadPool.wait_for_task_completion(id)
		done = mini(done + 1, all)
		MetroTicket.tell(done, all)
	for k: Vector2i in _detail_jobs:
		_detail_jobs[k] = -1
	update(1e9)


## True when the chunk at `p` is in the world, collision included.
func is_loaded_at(p: Vector3) -> bool:
	var ch: CityChunk = chunks.get(City.chunk_of(p))
	return ch != null and ch.solid


## True while the ground at `p` is still on its way.
func is_coming_at(p: Vector3) -> bool:
	var k := City.chunk_of(p)
	var ch: CityChunk = chunks.get(k)
	return _todo.has(k) or _jobs.has(k) if ch == null else not ch.solid and maxi(absi(k.x - _center.x), absi(k.y - _center.y)) <= solid_radius


func pending() -> int:
	return _todo.size() + _jobs.size() + _detail_jobs.size()


# --- Detail near the player ---------------------------------------------------------------------

func _update_detail(t0: int, budget: float) -> void:
	if _detail_at.distance_squared_to(focus) > 64.0:
		_look_around(false)
	var until := t0 + int(minf(budget, 1e6) * 1000.0)
	while true:
		_lock.lock()
		var d: ChunkDetail = null if _details.is_empty() else _details.pop_back()
		_lock.unlock()
		if d == null:
			break
		var id: int = _detail_jobs.get(d.key, -1)
		if id >= 0:
			WorkerThreadPool.wait_for_task_completion(id)
		_detail_jobs.erase(d.key)
		var ch: CityChunk = chunks.get(d.key)
		if ch != null and ch.detail == null and _gap_to(d.key, focus) < detail_out:
			d.show_blocks(get_world_3d().scenario, _gap_to(d.key, focus) < Look.SHADOW_REACH + 15.0)
			ch.set_detail(d)
			_growing.append(d)
			if budget < 1e6:
				break       # one per frame: its meshes travel to the graphics card
	while not _growing.is_empty() and Time.get_ticks_usec() < until:
		if not _growing[0].show_things(get_world_3d().scenario, until):
			break
		_growing.pop_front()
	while not _leaving.is_empty() and Time.get_ticks_usec() < until:
		if not _leaving[0].remove(until):
			break
		_leaving.pop_front()


## Distance on the ground from `p` to a chunk (0 inside).
static func _gap_to(k: Vector2i, p: Vector3) -> float:
	var x := maxf(maxf(k.x * City.CHUNK - p.x, p.x - (k.x + 1) * City.CHUNK), 0.0)
	var z := maxf(maxf(k.y * City.CHUNK - p.z, p.z - (k.y + 1) * City.CHUNK), 0.0)
	return sqrt(x * x + z * z)


## Starts and drops details, depending on how close the chunks are. `all`: start every job at once.
func _look_around(all: bool) -> void:
	var c := City.chunk_of(focus)
	var ahead := focus + _travel * 60.0      # in about a second
	var wanted: Array = []
	var waiting := false
	for dz in range(-2, 3):
		for dx in range(-2, 3):
			var k := c + Vector2i(dx, dz)
			var ch: CityChunk = chunks.get(k)
			if ch == null:
				waiting = waiting or City.chunk_has_land(k)
				continue
			if ch is HolodeckChunk:
				continue
			var gap := minf(_gap_to(k, focus), _gap_to(k, ahead))
			if ch.detail != null:
				var dist := _gap_to(k, focus)
				if dist > detail_out:
					_drop_detail(ch)
				else:
					ch.detail.set_cast_shadows(dist < Look.SHADOW_REACH + 15.0)
			elif gap < detail_in and not _detail_jobs.has(k):
				wanted.append([gap, k])
	wanted.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	for w: Array in wanted:
		# One at a time: it keeps a core busy for a third of a second, and the game needs the others.
		if not all and not _detail_jobs.is_empty():
			waiting = true
			break
		_detail_jobs[w[1]] = WorkerThreadPool.add_task(_build_detail.bind(w[1]), all, "City detail")
	if not waiting:
		_detail_at = focus


func _drop_detail(ch: CityChunk) -> void:
	var d := ch.detail
	ch.set_detail(null)
	_growing.erase(d)
	_leaving.append(d)


## Runs on a worker thread.
func _build_detail(k: Vector2i) -> void:
	var d := ChunkDetail.build(k) if City.paris == null else ParisDetail.build(k)
	_lock.lock()
	_details.append(d)
	_lock.unlock()


# --- Chunks -------------------------------------------------------------------------------------

func _start(key: Vector2i, urgent: bool) -> void:
	_jobs[key] = WorkerThreadPool.add_task(_build.bind(key), urgent, "City chunk")


## Runs on a worker thread.
func _build(key: Vector2i) -> void:
	var ch: CityChunk
	if City.paris == null:
		ch = ChunkBuilder.build(key)
	elif City.paris.has_chunk(key):
		ch = ParisChunks.build(key)
	else:
		ch = HolodeckChunk.build(key)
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
		ch.show(get_world_3d().scenario, _distance(ch.key) <= solid_radius)
		if light != null:
			light.add_chunk(ch.key, ch.picture)
			ch.picture = PackedByteArray()
		if around != null:
			around.set_near(ch.key, true)
		chunks[ch.key] = ch
		if ch is HolodeckChunk:
			holodeck.add(ch)
	return true


func _distance(k: Vector2i) -> int:
	return maxi(absi(k.x - _center.x), absi(k.y - _center.y))


## The focus entered another chunk: drop what is too far, list what is missing.
func _refresh() -> void:
	for k: Vector2i in chunks.keys():
		var d := _distance(k)
		var ch: CityChunk = chunks[k]
		if d > view_radius + 1:
			if ch.detail != null:
				_drop_detail(ch)
			if ch is HolodeckChunk:
				holodeck.remove(k)
			ch.dispose()
			chunks.erase(k)
			if light != null:
				light.remove_chunk(k)
			if around != null:
				around.set_near(k, false)
		elif d > solid_radius + 1:
			ch.set_solid(false, RID())
			ch.set_cast_shadows(false)
		else:
			ch.set_cast_shadows(d <= solid_radius)
	_todo.clear()
	var ahead := focus
	if _travel.length() > 0.02:
		ahead += _travel.normalized() * City.CHUNK * 1.5
	var order := {}
	for dz in range(-view_radius, view_radius + 1):
		for dx in range(-view_radius, view_radius + 1):
			var k := _center + Vector2i(dx, dz)
			if (City.chunk_has_land(k) or holodeck != null and City.paris.edge.squares.has(k)) and not chunks.has(k) and not _jobs.has(k):
				_todo.append(k)
				order[k] = Vector3((k.x + 0.5) * City.CHUNK, 0.0, (k.y + 0.5) * City.CHUNK).distance_squared_to(ahead)
	_todo.sort_custom(func(a: Vector2i, b: Vector2i) -> bool: return order[a] > order[b])
