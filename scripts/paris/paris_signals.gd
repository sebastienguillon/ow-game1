class_name ParisSignals
extends MultiMeshInstance3D
## The traffic lights near the player, showing what ParisRoads.light() tells the drivers.

const REACH := 260.0           ## How far they are drawn (m).
const CELL := 6                ## Numbers per light in the file: position, angle, junction, phase.
const GRID := 100.0            ## Spatial bucket size (m) so _pick() stays O(1) on any map size.

var focus := Vector3.ZERO
var clock := 0.0               ## The time the drivers go by.
var _all := PackedFloat32Array()
var _cells := {}               ## Vector2i -> PackedInt32Array of signal indices.
var _shown := PackedInt32Array()
var _state := PackedInt32Array()
var _at := Vector3(INF, 0.0, 0.0)
var _next := 0


func _ready() -> void:
	_all = City.paris.signals
	var total := _all.size() / CELL
	for i in total:
		var c := Vector2i(floori(_all[i * CELL] / GRID), floori(_all[i * CELL + 2] / GRID))
		if not _cells.has(c):
			_cells[c] = []
		(_cells[c] as Array).append(i)
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_custom_data = true
	multimesh.mesh = ParisDetail.thing("signal")
	multimesh.instance_count = mini(total, 512)
	multimesh.visible_instance_count = 0
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF


func _process(_delta: float) -> void:
	if _at.distance_squared_to(focus) > 900.0:
		_pick()
	# A tenth of them per frame: nobody sees a delay of a sixth of a second.
	var n := _shown.size()
	for i in range(_next, n, 10):
		_show_state(i)
	_next = (_next + 1) % 10


func _pick() -> void:
	_at = focus
	_shown.clear()
	var c := Vector2i(floori(focus.x / GRID), floori(focus.z / GRID))
	var r := ceili(REACH / GRID)
	var reach2 := REACH * REACH
	for dz in range(-r, r + 1):
		for dx in range(-r, r + 1):
			for i: int in _cells.get(c + Vector2i(dx, dz), []):
				var p := Vector3(_all[i * CELL], _all[i * CELL + 1], _all[i * CELL + 2])
				if p.distance_squared_to(focus) < reach2:
					_shown.append(i)
	if _shown.size() > multimesh.instance_count:
		multimesh.instance_count = _shown.size()
	for k in _shown.size():
		var i := _shown[k] * CELL
		var p := Vector3(_all[i], _all[i + 1], _all[i + 2])
		multimesh.set_instance_transform(k, ParisDetail.standing(p, _all[i + 3]))
	_state.resize(_shown.size())
	_state.fill(-1)
	for k in _shown.size():
		_show_state(k)
	multimesh.visible_instance_count = _shown.size()
	var half := Vector3(REACH + 10.0, 25.0, REACH + 10.0)
	multimesh.custom_aabb = AABB(focus - half, half * 2.0)


func _show_state(k: int) -> void:
	var i := _shown[k] * CELL
	var s := City.paris.roads.light(int(_all[i + 4]), int(_all[i + 5]), clock)
	if s != _state[k]:
		_state[k] = s
		# The lens that shines: 0 red, 1 amber, 2 green.
		multimesh.set_instance_custom_data(k, Color((2 - s) * 0.5, 0.0, 0.0, 1.0))
