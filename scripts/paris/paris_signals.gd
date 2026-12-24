class_name ParisSignals
extends MultiMeshInstance3D
## The traffic lights near the player, showing what ParisRoads.light() tells the drivers.

const REACH := 260.0           ## How far they are drawn (m).
const CELL := 6                ## Numbers per light in the file: position, angle, junction, phase.

var focus := Vector3.ZERO
var clock := 0.0               ## The time the drivers go by.
var _all := PackedFloat32Array()
var _shown := PackedInt32Array()
var _state := PackedInt32Array()
var _at := Vector3(INF, 0.0, 0.0)
var _next := 0


func _ready() -> void:
	_all = City.paris.signals
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_custom_data = true
	multimesh.mesh = ParisDetail.thing("signal")
	multimesh.instance_count = _all.size() / CELL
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
	for i in _all.size() / CELL:
		var p := Vector3(_all[i * CELL], _all[i * CELL + 1], _all[i * CELL + 2])
		if p.distance_squared_to(focus) < REACH * REACH:
			var k := _shown.size()
			_shown.append(i)
			multimesh.set_instance_transform(k, ParisDetail.standing(p, _all[i * CELL + 3]))
	_state.resize(_shown.size())
	_state.fill(-1)
	for k in _shown.size():
		_show_state(k)
	multimesh.visible_instance_count = _shown.size()


func _show_state(k: int) -> void:
	var i := _shown[k] * CELL
	var s := City.paris.roads.light(int(_all[i + 4]), int(_all[i + 5]), clock)
	if s != _state[k]:
		_state[k] = s
		# The lens that shines: 0 red, 1 amber, 2 green.
		multimesh.set_instance_custom_data(k, Color((2 - s) * 0.5, 0.0, 0.0, 1.0))
