class_name InstanceBatch
extends RefCounted
## A MultiMesh whose instances come and go. Those in use stay together at the start of
## the buffer, so the graphics card never works on empty places.
##
## Every instance belongs to a number (a person, a car). Movement is interpolated
## between physics ticks.

const DENSE_LIMIT := 8192                  ## IDs at or above this limit stay in _index as _slot grows.

var mm := MultiMesh.new()
var node := MultiMeshInstance3D.new()      ## Draws the batch. Add it to the scene.
var _index := {}                           ## Negative/sparse owner -> instance.
var _slot := PackedInt32Array()            ## Direct O(1) lookup for dense non-negative owners (pedestrians).
var _owners := PackedInt32Array()          ## Instance -> owner.
var _buf := PackedFloat32Array()           ## Current tick buffer (16 floats/instance: 12 xform + 4 custom).
var _prev := PackedFloat32Array()          ## Previous tick buffer for physics interpolation (empty when static).
var _interpolated := true
var _dirty := false
var _settled := true


func _init(mesh: Mesh, title: String, shadows: bool, room := 16, interpolated := true) -> void:
	_interpolated = interpolated
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = mesh
	# Before there are instances: later, Godot reads their buffer back from the graphics card, and the frame waits 25 ms for it.
	RenderingServer.multimesh_set_physics_interpolated(mm.get_rid(), _interpolated)
	mm.instance_count = room
	mm.visible_instance_count = 0
	node.visible = false      # an empty batch would still take a draw call in every pass
	_buf.resize(room * 16)
	if _interpolated:
		_prev.resize(room * 16)
	node.name = title
	node.multimesh = mm
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadows else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if not _interpolated:
		node.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF


func size() -> int:
	return _owners.size()


func _set_slot(who: int, idx: int) -> void:
	if who >= 0 and who < DENSE_LIMIT:
		if who >= _slot.size():
			var old := _slot.size()
			_slot.resize(mini(DENSE_LIMIT, maxi(who + 1, old * 2)))
			for j in range(old, _slot.size()):
				_slot[j] = -1
		_slot[who] = idx
	else:
		if idx < 0:
			_index.erase(who)
		else:
			_index[who] = idx


func _get_slot(who: int) -> int:
	if who >= 0 and who < _slot.size():
		return _slot[who]
	return _index[who]


func add(who: int, place: Transform3D, data: Color) -> void:
	var i := _owners.size()
	_set_slot(who, i)
	_owners.append(who)
	if i == mm.instance_count:
		var grown := maxi(i * 2, 16)
		mm.instance_count = grown      # this clears every instance on the GPU; flush() uploads _buf
		RenderingServer.multimesh_set_physics_interpolated(mm.get_rid(), _interpolated)
		_buf.resize(grown * 16)
		if _interpolated:
			_prev.resize(grown * 16)
	var k := i * 16
	_write_both(k, place, data)
	mm.visible_instance_count = i + 1
	if i == 0:
		node.visible = true
	_dirty = true


func remove(who: int) -> void:
	var i := _get_slot(who)
	_set_slot(who, -1)
	var last := _owners.size() - 1
	if i != last:
		# The last one takes the empty place in both current and previous buffers.
		var moved_owner := _owners[last]
		_owners[i] = moved_owner
		_set_slot(moved_owner, i)
		var dst := i * 16
		var src := last * 16
		if _interpolated:
			for j in 16:
				_buf[dst + j] = _buf[src + j]
				_prev[dst + j] = _prev[src + j]
		else:
			for j in 16:
				_buf[dst + j] = _buf[src + j]
	_owners.resize(last)
	mm.visible_instance_count = last
	if last == 0:
		node.visible = false
	_dirty = true


func move(who: int, place: Transform3D) -> void:
	var k := _get_slot(who) * 16
	var b := place.basis
	var o := place.origin
	_buf[k] = b.x.x
	_buf[k + 1] = b.y.x
	_buf[k + 2] = b.z.x
	_buf[k + 3] = o.x
	_buf[k + 4] = b.x.y
	_buf[k + 5] = b.y.y
	_buf[k + 6] = b.z.y
	_buf[k + 7] = o.y
	_buf[k + 8] = b.x.z
	_buf[k + 9] = b.y.z
	_buf[k + 10] = b.z.z
	_buf[k + 11] = o.z
	_dirty = true


## Fast path for upright Y-rotated instances (pedestrians): avoids building a Transform3D.
func move_flat(who: int, c: float, sn: float, sz: float, p: Vector3) -> void:
	var k := _get_slot(who) * 16
	_buf[k] = c
	_buf[k + 2] = sn
	_buf[k + 3] = p.x
	_buf[k + 5] = sz
	_buf[k + 7] = p.y
	_buf[k + 8] = -sn
	_buf[k + 10] = c
	_buf[k + 11] = p.z
	_dirty = true


## Fastest path when heading & scale did not change (straight-line walking): only 3 float writes.
func move_pos(who: int, p: Vector3) -> void:
	var k := _get_slot(who) * 16
	_buf[k + 3] = p.x
	_buf[k + 7] = p.y
	_buf[k + 11] = p.z
	_dirty = true


## Fast path for rail cars (r.y = 0, basis columns r, up, -f): avoids allocating Transform3D/Basis.
func move_car(who: int, rx: float, rz: float, ux: float, uy: float, uz: float, fx: float, fy: float, fz: float, p: Vector3) -> void:
	var k := _get_slot(who) * 16
	_buf[k] = rx
	_buf[k + 1] = ux
	_buf[k + 2] = -fx
	_buf[k + 3] = p.x
	_buf[k + 4] = 0.0
	_buf[k + 5] = uy
	_buf[k + 6] = -fy
	_buf[k + 7] = p.y
	_buf[k + 8] = rz
	_buf[k + 9] = uz
	_buf[k + 10] = -fz
	_buf[k + 11] = p.z
	_dirty = true


func move_with_data(who: int, place: Transform3D, data: Color) -> void:
	move(who, place)
	var k := _get_slot(who) * 16 + 12
	_buf[k] = data.r
	_buf[k + 1] = data.g
	_buf[k + 2] = data.b
	_buf[k + 3] = data.a


func set_custom(who: int, data: Color, snap_custom := true) -> void:
	var k := _get_slot(who) * 16 + 12
	_buf[k] = data.r
	_buf[k + 1] = data.g
	_buf[k + 2] = data.b
	_buf[k + 3] = data.a
	if snap_custom and _interpolated:
		_prev[k] = data.r
		_prev[k + 1] = data.g
		_prev[k + 2] = data.b
		_prev[k + 3] = data.a
	_dirty = true


func place_of(who: int) -> Transform3D:
	var k := _get_slot(who) * 16
	return Transform3D(
		Vector3(_buf[k], _buf[k + 4], _buf[k + 8]),
		Vector3(_buf[k + 1], _buf[k + 5], _buf[k + 9]),
		Vector3(_buf[k + 2], _buf[k + 6], _buf[k + 10]),
		Vector3(_buf[k + 3], _buf[k + 7], _buf[k + 11]))


func data_of(who: int) -> Color:
	var k := _get_slot(who) * 16 + 12
	return Color(_buf[k], _buf[k + 1], _buf[k + 2], _buf[k + 3])


## Call it when an instance has jumped, or it would be seen flying there.
func snap(who: int) -> void:
	if not _interpolated:
		return
	var k := _get_slot(who) * 16
	for j in 16:
		_prev[k + j] = _buf[k + j]
	_dirty = true


## Uploads the whole batch to the RenderingServer in a single call.
func flush() -> void:
	if not _interpolated:
		if _dirty:
			RenderingServer.multimesh_set_buffer(mm.get_rid(), _buf)
			_dirty = false
		return
	if _dirty:
		RenderingServer.multimesh_set_buffer_interpolated(mm.get_rid(), _buf, _prev)
		_prev = _buf.duplicate()
		_dirty = false
		_settled = false
	elif not _settled:
		RenderingServer.multimesh_set_buffer_interpolated(mm.get_rid(), _buf, _buf)
		_settled = true


func _write_both(k: int, place: Transform3D, data: Color) -> void:
	var b := place.basis
	var o := place.origin
	_buf[k] = b.x.x; _buf[k + 1] = b.y.x; _buf[k + 2] = b.z.x; _buf[k + 3] = o.x
	_buf[k + 4] = b.x.y; _buf[k + 5] = b.y.y; _buf[k + 6] = b.z.y; _buf[k + 7] = o.y
	_buf[k + 8] = b.x.z; _buf[k + 9] = b.y.z; _buf[k + 10] = b.z.z; _buf[k + 11] = o.z
	_buf[k + 12] = data.r; _buf[k + 13] = data.g; _buf[k + 14] = data.b; _buf[k + 15] = data.a
	if _interpolated:
		for j in 16:
			_prev[k + j] = _buf[k + j]
