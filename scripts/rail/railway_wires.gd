class_name RailwayWires
extends Node3D
## The wires over the tracks of the main lines: one MultiMesh per chunk, whose pieces tools/paris/catenary.py has laid out (assets/paris/railway.bin). The masts and girders that carry them are in the chunks.

const SEEN := 300.0                       ## Further away a wire is too thin for a pixel to show it (m).
const LOW := 2.0                          ## A chunk's wires lie between these heights.
const HIGH := 45.0


func _init() -> void:
	name = "Wires"
	var wires: Dictionary = City.paris.railway["wires"]
	if wires.is_empty():
		return
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = PackedVector3Array([Vector3.ZERO, Vector3.RIGHT, Vector3(1, 1, 0), Vector3.UP])
	arrays[Mesh.ARRAY_TEX_UV] = PackedVector2Array([Vector2.ZERO, Vector2.RIGHT, Vector2.ONE, Vector2.DOWN])
	arrays[Mesh.ARRAY_INDEX] = PackedInt32Array([0, 1, 2, 0, 2, 3])
	var strip := ArrayMesh.new()
	strip.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var look := ShaderMaterial.new()
	look.shader = load("res://shaders/wire.gdshader")
	look.set_shader_parameter("reach", SEEN)
	strip.surface_set_material(0, look)
	for key: String in wires:
		var at := key.split("_")
		var pieces: PackedFloat32Array = wires[key]
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = strip
		mm.instance_count = pieces.size() / 12
		mm.buffer = pieces
		var size := City.CHUNK
		# A span may reach a few metres into the next chunk.
		mm.custom_aabb = AABB(Vector3(-10.0, LOW, -10.0), Vector3(size + 20.0, HIGH - LOW, size + 20.0))
		var node := MultiMeshInstance3D.new()
		node.multimesh = mm
		node.name = "Wires" + key
		node.position = Vector3(int(at[0]) * size, 0.0, int(at[1]) * size)
		node.visibility_range_end = SEEN + size
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		add_child(node)
