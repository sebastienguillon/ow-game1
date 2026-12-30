class_name AnimalKind
extends RefCounted
## One kind of animal, made by tools/animals/build.py: its body in three versions, its skin and its clips. Loaded when the player comes near the zoo, and let go again (ZooAnimals).

const FOLDER := "res://assets/animals/"
const VERSIONS := 3                        ## near, far and tiny
const SHADER := preload("res://shaders/animal.gdshader")      # kept: loading it anew takes 25 ms

var name: String
var meshes: Array[ArrayMesh] = []
var material := ShaderMaterial.new()
var clips := {}                            ## name -> Vector3(first row, pictures, how far a step of it goes (m, 0: on the spot))
var _data: Dictionary
var _bodies: Array[Array] = []
var _step := 0


## Reads and unpacks the file. May run on a worker thread.
func _init(kind: String) -> void:
	name = kind
	var packed := FileAccess.get_file_as_bytes(FOLDER + kind + ".bin")
	_data = bytes_to_var(packed.slice(4).decompress(packed.decode_u32(0), FileAccess.COMPRESSION_DEFLATE))
	for clip: String in _data["clips"]:
		var c: PackedFloat32Array = _data["clips"][clip]
		clips[clip] = Vector3(c[0], c[1], c[2])
	for i in VERSIONS:
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = _data["points%d" % i]
		a[Mesh.ARRAY_NORMAL] = _data["normals%d" % i]
		a[Mesh.ARRAY_TEX_UV] = _data["uvs%d" % i]
		a[Mesh.ARRAY_INDEX] = _data["index%d" % i]
		a[Mesh.ARRAY_CUSTOM0] = _data["bones%d" % i]
		a[Mesh.ARRAY_CUSTOM1] = _data["weights%d" % i]
		var side: PackedByteArray = _data["side%d" % i]
		var colors := PackedColorArray()
		colors.resize(side.size())
		for k in side.size():
			colors[k] = Color(side[k], 0.0, 0.0)
		a[Mesh.ARRAY_COLOR] = colors
		_bodies.append(a)


## Makes the textures and the meshes, on the main thread. Each call does a part, because the graphics card takes some milliseconds for all of it. True: nothing is left to do.
func finish() -> bool:
	_step += 1
	match _step:
		1:
			material.shader = SHADER
			material.set_shader_parameter("color_map", load(FOLDER + name + "_color.webp"))
		2:
			material.set_shader_parameter("face_map", load(FOLDER + name + "_face.webp"))
		3:
			var rows := Image.create_from_data(int(_data["bones"]) * 3, _data["rows"], false, Image.FORMAT_RGBAH, _data["motion"])
			material.set_shader_parameter("motion", ImageTexture.create_from_image(rows))
			_add_mesh(_bodies[0])
		4:
			for i in range(1, VERSIONS):
				_add_mesh(_bodies[i])
			_data = {}
			_bodies = []
	return _step > 4


func _add_mesh(body: Array) -> void:
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, body, [], {},
			(Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT) | (Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT))
	mesh.surface_set_material(0, material)
	var box := mesh.get_aabb()
	mesh.custom_aabb = AABB(Vector3(0.0, box.position.y, 0.0), Vector3(0.0, box.size.y, 0.0)).grow(maxf(box.size.z, box.size.x) * 0.75)
	meshes.append(mesh)


## The row of a clip at `phase` (0 to 1, goes around).
func row(clip: String, phase: float) -> float:
	var c: Vector3 = clips[clip]
	return c.x + fposmod(phase, 1.0) * c.y
