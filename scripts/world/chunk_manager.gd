class_name ChunkManager
extends Node3D
## Streams city chunks around `focus` (the player or their vehicle).
##
## Within full_radius chunks get trees and collision; out to view_radius they are
## only a mesh (the skyline). Building is spread over frames with a time budget
## so driving fast does not stutter.

@export var full_radius := 2      ## Chunks (x 200 m) with collision and trees.
@export var view_radius := 5      ## Chunks drawn at all.
@export var budget_ms := 3.0      ## Build time allowed per frame.

var focus := Vector3.ZERO
var chunks := {}                  ## Vector2i -> CityChunk
var _center := Vector2i(1 << 30, 1 << 30)
var _todo: Array = []             ## [distance², key, want_full], nearest first
var last_ms := 0.0                ## Time spent in the last update (profiling).


func _process(_delta: float) -> void:
	update(budget_ms)


func update(budget: float) -> void:
	var t0 := Time.get_ticks_usec()
	var c := City.chunk_of(focus)
	if c != _center:
		_center = c
		_refresh(c)
	while not _todo.is_empty():
		var item: Array = _todo.pop_front()
		_realize(item[1], item[2])
		if (Time.get_ticks_usec() - t0) * 0.001 >= budget:
			break
	last_ms = (Time.get_ticks_usec() - t0) * 0.001


## Builds everything around `focus` right now (used while loading).
func load_now() -> void:
	_center = Vector2i(1 << 30, 1 << 30)
	update(1e9)


func is_loaded_at(p: Vector3) -> bool:
	var ch: CityChunk = chunks.get(City.chunk_of(p))
	return ch != null and ch.full


func pending() -> int:
	return _todo.size()


func _refresh(c: Vector2i) -> void:
	for key in chunks.keys():
		var k: Vector2i = key
		var d := maxi(absi(k.x - c.x), absi(k.y - c.y))
		var ch: CityChunk = chunks[k]
		if d > view_radius + 1:
			ch.queue_free()
			chunks.erase(k)
		elif d > full_radius + 1 and ch.full:
			ChunkBuilder.strip_detail(ch)
	_todo.clear()
	for dz in range(-view_radius, view_radius + 1):
		for dx in range(-view_radius, view_radius + 1):
			var k := c + Vector2i(dx, dz)
			if not City.chunk_has_land(k):
				continue
			var want_full := maxi(absi(dx), absi(dz)) <= full_radius
			var ch: CityChunk = chunks.get(k)
			if ch == null or (want_full and not ch.full):
				_todo.append([dx * dx + dz * dz, k, want_full])
	_todo.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])


func _realize(k: Vector2i, want_full: bool) -> void:
	var ch: CityChunk = chunks.get(k)
	if ch == null:
		ch = ChunkBuilder.build(k)
		add_child(ch)
		chunks[k] = ch
	if want_full and not ch.full:
		ChunkBuilder.add_detail(ch)
