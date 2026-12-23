class_name InstanceBatch
extends RefCounted
## A MultiMesh whose instances come and go. Those in use stay together at the start of
## the buffer, so the graphics card never works on empty places.
##
## Every instance belongs to a number (a person, a car). Movement is interpolated
## between physics ticks.

var mm := MultiMesh.new()
var node := MultiMeshInstance3D.new()      ## Draws the batch. Add it to the scene.
var _index := {}                           ## Owner -> instance.
var _owners := PackedInt32Array()          ## Instance -> owner.
var _places: Array[Transform3D] = []       ## Reading back from a MultiMesh is slow.
var _data := PackedColorArray()


func _init(mesh: Mesh, title: String, shadows: bool, room := 16) -> void:
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = mesh
	mm.instance_count = room
	mm.visible_instance_count = 0
	node.name = title
	node.multimesh = mm
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadows else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	RenderingServer.multimesh_set_physics_interpolated(mm.get_rid(), true)


func size() -> int:
	return _owners.size()


func add(who: int, place: Transform3D, data: Color) -> void:
	var i := _owners.size()
	_index[who] = i
	_owners.append(who)
	_places.append(place)
	_data.append(data)
	if i == mm.instance_count:
		mm.instance_count = i * 2      # this clears every instance
		for k in i:
			_write(k)
	mm.visible_instance_count = i + 1
	_write(i)


func remove(who: int) -> void:
	var i: int = _index[who]
	_index.erase(who)
	var last := _owners.size() - 1
	if i != last:
		# The last one takes the empty place.
		_owners[i] = _owners[last]
		_places[i] = _places[last]
		_data[i] = _data[last]
		_index[_owners[i]] = i
		_write(i)
	_owners.resize(last)
	_places.resize(last)
	_data.resize(last)
	mm.visible_instance_count = last


func move(who: int, place: Transform3D) -> void:
	var i: int = _index[who]
	_places[i] = place
	mm.set_instance_transform(i, place)


func move_with_data(who: int, place: Transform3D, data: Color) -> void:
	var i: int = _index[who]
	_places[i] = place
	_data[i] = data
	mm.set_instance_transform(i, place)
	mm.set_instance_custom_data(i, data)


func place_of(who: int) -> Transform3D:
	return _places[_index[who]]


func data_of(who: int) -> Color:
	return _data[_index[who]]


## Call it when an instance has jumped, or it would be seen flying there.
func snap(who: int) -> void:
	mm.reset_instance_physics_interpolation(_index[who])


func _write(i: int) -> void:
	mm.set_instance_transform(i, _places[i])
	mm.set_instance_custom_data(i, _data[i])
	mm.reset_instance_physics_interpolation(i)


## A copy of `mesh` (one surface) with about `triangles` triangles, on the same vertices.
static func lighter(mesh: ArrayMesh, triangles: int) -> ArrayMesh:
	var arrays := mesh.surface_get_arrays(0)
	var levels := ImporterMesh.new()
	levels.add_surface(Mesh.PRIMITIVE_TRIANGLES, arrays)
	levels.generate_lods(60.0, 25.0, [])
	for k in levels.get_surface_lod_count(0):
		var index := levels.get_surface_lod_indices(0, k)
		if index.size() < triangles * 2:      # less than two thirds of what was asked
			break
		arrays[Mesh.ARRAY_INDEX] = index
	var out := ArrayMesh.new()
	out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	out.surface_set_material(0, mesh.surface_get_material(0))
	return out
