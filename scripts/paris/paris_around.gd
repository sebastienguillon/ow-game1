class_name ParisAround
extends Node3D
## The city beyond the area of the trial: 3 x 3 km of plain buildings, then the roofs up to the horizon with
## the landmarks that stand out of them. Built once, on worker threads; nobody can go there.

const FAR := 9000.0            ## The camera sees this far: the Eiffel tower is 4 km away.
const SIDE := 5                ## Squares per side, see tools/paris/around.py.

var _tiles: Array[CityChunk] = []
var _job := -1


## Starts the work; finish() waits for it.
func start() -> void:
	_tiles.resize(SIDE * SIDE)
	_job = WorkerThreadPool.add_group_task(_build, SIDE * SIDE, -1, true, "Paris around")


func finish() -> void:
	if _job < 0:
		return
	WorkerThreadPool.wait_for_group_task_completion(_job)
	_job = -1
	for t in _tiles:
		t.show(get_world_3d().scenario)


func _build(i: int) -> void:
	var d := ParisMap.read("around_%d_%d.bin" % [i % SIDE, i / SIDE])
	var t := CityChunk.new()
	t.origin = d["origin"][0]
	if not (d["v"] as PackedVector3Array).is_empty():
		t.base_mesh = ParisChunks.static_mesh(d)
	t.mesh = ParisChunks.flat_walls(d["walls"], d["homes"], false)
	t.court_mesh = ParisChunks.flat_walls(d["walls"], d["homes"], true)
	t.tree_range = 1700.0
	ParisChunks.plant(d["trees"], t)
	_tiles[i] = t


func _exit_tree() -> void:
	if _job >= 0:
		WorkerThreadPool.wait_for_group_task_completion(_job)
	for t in _tiles:
		if t != null:
			t.dispose()
	_tiles.clear()
