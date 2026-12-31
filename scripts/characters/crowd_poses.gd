class_name CrowdPoses
extends RefCounted
## Bakes the walk of a person into a table for person_far.gdshader: a column per vertex; for each pose, a row of positions and one of normals.
##
## The graphics card works out all poses in one go. Asked for them one by one, with MeshInstance3D.bake_mesh_from_current_skeleton_pose(),
## it was made to wait 64 times per person: 6 s at the start with sixteen of them.

var _rd := RenderingServer.get_rendering_device()      ## Null without a graphics card (tests).
var _arrays: Array                                    ## Of the mesh that is to be bent.
var _skeleton: Skeleton3D
var _bones := PackedInt32Array()                      ## Of each bind of the skin...
var _binds: Array[Transform3D] = []                   ## ...and where it was bound.
var _turn: Transform3D
var _matrices := PackedVector3Array()                 ## Four columns for every bind of every pose.
var _poses := 0


func _init(source: MeshInstance3D, skeleton: Skeleton3D, turn: Transform3D) -> void:
	_skeleton = skeleton
	_turn = turn
	if source == null:
		return
	_arrays = source.mesh.surface_get_arrays(0)
	var skin := source.skin
	for k in skin.get_bind_count():
		var bone := skin.get_bind_bone(k)
		_bones.append(bone if bone >= 0 else skeleton.find_bone(skin.get_bind_name(k)))
		_binds.append(skin.get_bind_pose(k))


## The same person once more, for other poses.
func again(turn: Transform3D) -> CrowdPoses:
	var out := CrowdPoses.new(null, _skeleton, turn)
	out._arrays = _arrays
	out._bones = _bones
	out._binds = _binds
	return out


## Adds the pose in which the skeleton is now.
func add() -> void:
	_poses += 1
	for k in _bones.size():
		var t := _turn * _skeleton.get_bone_global_pose(_bones[k]) * _binds[k]
		_matrices.append(t.basis.x)
		_matrices.append(t.basis.y)
		_matrices.append(t.basis.z)
		_matrices.append(t.origin)


## The mesh in one of the poses, worked out here, for meshes that are put together from people who don't move (Passengers): points, normals, colours and triangles, of which it takes those in `index`.
## It needs neither the scene nor the graphics card, so a worker thread can do it.
func bend(pose: int, index: PackedInt32Array) -> Array:
	var from_v: PackedVector3Array = _arrays[Mesh.ARRAY_VERTEX]
	var from_n: PackedVector3Array = _arrays[Mesh.ARRAY_NORMAL]
	var from_c: PackedColorArray = _arrays[Mesh.ARRAY_COLOR]
	var bones := PackedInt32Array(_arrays[Mesh.ARRAY_BONES])
	var weights := PackedFloat32Array(_arrays[Mesh.ARRAY_WEIGHTS])
	var per := bones.size() / from_v.size()
	var matrices := _matrices
	var first := pose * _bones.size() * 4
	var place := PackedInt32Array()        # of each point in the new mesh
	place.resize(from_v.size())
	place.fill(-1)
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var c := PackedColorArray()
	var triangles := PackedInt32Array()
	triangles.resize(index.size())
	for i in index.size():
		var k := index[i]
		if place[k] < 0:
			place[k] = v.size()
			var p := from_v[k]
			var q := from_n[k]
			var to := Vector3.ZERO
			var up := Vector3.ZERO
			for j in range(k * per, (k + 1) * per):
				var w := weights[j]
				if w > 0.0:
					var m := first + bones[j] * 4
					to += (matrices[m] * p.x + matrices[m + 1] * p.y + matrices[m + 2] * p.z + matrices[m + 3]) * w
					up += (matrices[m] * q.x + matrices[m + 1] * q.y + matrices[m + 2] * q.z) * w
			v.append(to)
			n.append(up.normalized())
			c.append(from_c[k])
		triangles[i] = place[k]
	return [v, n, c, triangles]


## The table of all poses added.
func table() -> ImageTexture:
	var count: int = (_arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()
	var bytes := PackedByteArray()
	if _rd == null:
		bytes.resize(count * _poses * 2 * 8)
	else:
		bytes = _compute(count)
	return ImageTexture.create_from_image(Image.create_from_data(count, _poses * 2, false, Image.FORMAT_RGBAH, bytes))


func _compute(count: int) -> PackedByteArray:
	var shader := _rd.shader_create_from_spirv((load("res://shaders/crowd_poses.glsl") as RDShaderFile).get_spirv())
	var pipeline := _rd.compute_pipeline_create(shader)
	var out_size := count * _poses * 2 * 8
	var buffers: Array[RID] = []
	for data: PackedByteArray in [(_arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array).to_byte_array(), (_arrays[Mesh.ARRAY_NORMAL] as PackedVector3Array).to_byte_array(),
			PackedInt32Array(_arrays[Mesh.ARRAY_BONES]).to_byte_array(), PackedFloat32Array(_arrays[Mesh.ARRAY_WEIGHTS]).to_byte_array(), _matrices.to_byte_array()]:
		buffers.append(_rd.storage_buffer_create(data.size(), data))
	buffers.append(_rd.storage_buffer_create(out_size))
	var uniforms: Array[RDUniform] = []
	for k in buffers.size():
		var u := RDUniform.new()
		u.uniform_type = RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER
		u.binding = k
		u.add_id(buffers[k])
		uniforms.append(u)
	var uniform_set := _rd.uniform_set_create(uniforms, shader, 0)
	var push := PackedInt32Array([count, _poses, _bones.size(), 0]).to_byte_array()
	var list := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, pipeline)
	_rd.compute_list_bind_uniform_set(list, uniform_set, 0)
	_rd.compute_list_set_push_constant(list, push, push.size())
	_rd.compute_list_dispatch(list, ceili(count / 64.0), _poses, 1)
	_rd.compute_list_end()
	var bytes := _rd.buffer_get_data(buffers[-1])
	for b in buffers:
		_rd.free_rid(b)
	_rd.free_rid(shader)      # and what depends on it
	return bytes
