class_name RealCrowd
extends Node3D
## Draws the crowd of PedestrianManager with realistic people.
##
## The nearest few get a Person with a skeleton. The rest are light copies in one
## MultiMesh per model; their walk is baked into a texture, so they cost the CPU nothing
## but a position. Person `i` of the crowd is model `i % 5`, slot `i / 5`.

const NEAR := 40.0           ## People closer than this (m) get a skeleton...
const POOL := 4              ## ...at most this many of each model.
const FRAMES := 16
const CLIPS := ["walk", "jog"]
## Multiplied with the clothes' own colours.
const DYES := [Color(1.1, 0.85, 0.62), Color(0.62, 0.66, 0.72), Color(0.85, 0.72, 0.6), Color(0.55, 0.6, 0.5), Color(0.45, 0.45, 0.45), Color(0.8, 0.62, 0.6)]
## Alpha 0: these replace the bright blue of the sports top and leave the rest alone.
const SPORT_DYES := [Color(0.03, 0.12, 0.42, 0.0), Color(0.38, 0.03, 0.04, 0.0), Color(0.05, 0.05, 0.055, 0.0), Color(0.5, 0.17, 0.05, 0.0), Color(0.05, 0.22, 0.13, 0.0), Color(0.45, 0.43, 0.40, 0.0)]

## One of the models.
class Model:
	var mm := MultiMesh.new()
	var stride := [1.5, 2.6]             ## Meters covered by one cycle of each clip.
	var idle: Array[Person] = []

var _models: Array[Model] = []
var _near := {}                    ## Index in the crowd -> Person.
var _phase := PackedFloat32Array() ## Step cycle, 0 to 1.


func _ready() -> void:
	for who: String in Person.PEOPLE:
		var m := Model.new()
		_models.append(m)
		m.mm.transform_format = MultiMesh.TRANSFORM_3D
		m.mm.use_custom_data = true
		m.mm.mesh = _bake(who, m)
		var node := MultiMeshInstance3D.new()
		node.name = "Far" + who.to_pascal_case()
		node.multimesh = m.mm
		add_child(node)
		RenderingServer.multimesh_set_physics_interpolated(m.mm.get_rid(), true)
		for k in POOL:
			var p := Person.create(who)
			add_child(p)
			_put_away(p)
			m.idle.append(p)


## The light mesh of a model, with its walk and run stored in a texture.
func _bake(who: String, m: Model) -> ArrayMesh:
	var scene := Person.model(who)
	add_child(scene)
	var anim: AnimationPlayer = scene.find_children("*", "AnimationPlayer", true, false)[0]
	var skel: Skeleton3D = scene.find_children("*", "Skeleton3D", true, false)[0]
	var source: MeshInstance3D
	for mi: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		if mi.name == "far":
			source = mi
	var arrays := source.mesh.surface_get_arrays(0)
	var turn := Transform3D(Basis(Vector3.UP, PI), Vector3.ZERO)
	var bytes := PackedByteArray()
	var width := (arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()
	for c in CLIPS.size():
		var length := anim.get_animation(CLIPS[c]).length
		m.stride[c] = Person.ground_speed(who, scene, CLIPS[c]) * length
		anim.play(CLIPS[c], 0.0)
		for f in FRAMES:
			anim.seek(length * f / FRAMES, true)
			var posed := _posed(source, skel)
			bytes.append_array((turn * (posed[Mesh.ARRAY_VERTEX] as PackedVector3Array)).to_byte_array())
			bytes.append_array((turn * (posed[Mesh.ARRAY_NORMAL] as PackedVector3Array)).to_byte_array())
	scene.free()
	var img := Image.create_from_data(width, CLIPS.size() * FRAMES * 2, false, Image.FORMAT_RGBF, bytes)
	img.convert(Image.FORMAT_RGBAH)
	var mat := ShaderMaterial.new()
	mat.shader = load("res://shaders/person_far.gdshader")
	mat.set_shader_parameter("motion", ImageTexture.create_from_image(img))
	mat.set_shader_parameter("frames", FRAMES)
	mat.set_shader_parameter("dyes", PackedColorArray(_dyes(who)))
	var out: Array = []
	out.resize(Mesh.ARRAY_MAX)
	for k in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_COLOR, Mesh.ARRAY_INDEX]:
		out[k] = arrays[k]
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, out)
	mesh.surface_set_material(0, mat)
	return mesh


static func _dyes(who: String) -> Array:
	return SPORT_DYES if who == "woman_sport" else DYES


## The mesh arrays of `mi` in the current pose.
static func _posed(mi: MeshInstance3D, skel: Skeleton3D) -> Array:
	if DisplayServer.get_name() == "headless":
		return mi.mesh.surface_get_arrays(0)      # poses are kept by the renderer, and there is none
	skel.notification(Skeleton3D.NOTIFICATION_UPDATE_SKELETON)      # now, not at the end of the frame
	return mi.bake_mesh_from_current_skeleton_pose().surface_get_arrays(0)


## Someone sitting in a car, for its driver's seat. The origin is at the hips.
static func seated(who: String, parent: Node) -> ArrayMesh:
	var scene := Person.model(who)
	parent.add_child(scene)
	var anim: AnimationPlayer = scene.find_children("*", "AnimationPlayer", true, false)[0]
	var skel: Skeleton3D = scene.find_children("*", "Skeleton3D", true, false)[0]
	var mesh: ArrayMesh
	anim.play("drive", 0.0)
	anim.seek(0.0, true)
	for mi: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		if mi.name == "far":
			var arrays := _posed(mi, skel)
			var hips := skel.get_bone_global_pose(skel.find_bone("pelvis")).origin
			var turn := Transform3D(Basis(Vector3.UP, PI), Vector3.ZERO) * Transform3D(Basis.IDENTITY, -hips)
			var out: Array = []
			out.resize(Mesh.ARRAY_MAX)
			out[Mesh.ARRAY_VERTEX] = turn * (arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array)
			out[Mesh.ARRAY_NORMAL] = Transform3D(turn.basis) * (arrays[Mesh.ARRAY_NORMAL] as PackedVector3Array)
			out[Mesh.ARRAY_COLOR] = (mi.mesh as ArrayMesh).surface_get_arrays(0)[Mesh.ARRAY_COLOR]
			out[Mesh.ARRAY_INDEX] = arrays[Mesh.ARRAY_INDEX]
			mesh = ArrayMesh.new()
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, out)
			var m := StandardMaterial3D.new()
			m.vertex_color_use_as_albedo = true
			m.roughness = 0.85
			mesh.surface_set_material(0, m)
	scene.free()
	return mesh


# --- Called by PedestrianManager ------------------------------------------------------------------

func resize(count: int) -> void:
	_phase.resize(count)
	for k in _models.size():
		_models[k].mm.instance_count = ceili(float(count) / _models.size())


func bounds(box: AABB) -> void:
	for m in _models:
		m.mm.custom_aabb = box


func snap(i: int) -> void:
	_models[i % _models.size()].mm.reset_instance_physics_interpolation(i / _models.size())


func hide_person(i: int, at: Vector3) -> void:
	_release(i)
	_models[i % _models.size()].mm.set_instance_transform(i / _models.size(), Transform3D(Basis.from_scale(Vector3.ZERO), at))


## Shows person `i` walking at `speed`; `moved` is the distance covered since the last call.
func show_person(i: int, xf: Transform3D, speed: float, moved: float) -> void:
	var m := _models[i % _models.size()]
	var run := 1 if speed > 2.6 else 0
	_phase[i] = fposmod(_phase[i] + moved / float(m.stride[run]), 1.0)
	var p: Person = _near.get(i)
	if p != null:
		p.transform = xf
		p.move(speed)
		return
	var slot := i / _models.size()
	var a := _phase[i] * TAU
	m.mm.set_instance_transform(slot, xf)
	m.mm.set_instance_custom_data(slot, Color(cos(a), sin(a), run, slot % DYES.size()))


## Gives the skeletons to the nearest people.
func choose_near(state: PackedByteArray, pos: PackedVector3Array, focus: Vector3) -> void:
	var ranked: Array = []
	for i in state.size():
		if state[i] == PedestrianManager.WALKING:
			var d := pos[i].distance_squared_to(focus)
			if d < NEAR * NEAR:
				ranked.append([d, i])
	ranked.sort()
	var want := {}
	var used := PackedInt32Array()
	used.resize(_models.size())
	for i: int in _near:
		if state[i] == PedestrianManager.DOWN:
			used[i % _models.size()] += 1
	for r: Array in ranked:
		var k: int = r[1] % _models.size()
		if used[k] < POOL:
			used[k] += 1
			want[r[1]] = true
	for i: int in _near.keys():
		if not want.has(i) and state[i] != PedestrianManager.DOWN:
			_release(i)
	for i: int in want:
		if not _near.has(i):
			_take(i, pos[i])


## Knocked down: the person falls and slides along with the physics body.
func fall(i: int, at: Vector3) -> void:
	if not _near.has(i) and not _take(i, at):
		return
	var p: Person = _near[i]
	p.pose(p.rotation.y, true)


func lie(i: int, xf: Transform3D) -> void:
	var p: Person = _near.get(i)
	if p != null:
		p.position = Vector3(xf.origin.x, maxf(City.ground_height(xf.origin.x, xf.origin.z), xf.origin.y - 0.3), xf.origin.z)


func _take(i: int, at: Vector3) -> bool:
	var m := _models[i % _models.size()]
	if m.idle.is_empty():
		return false
	var p: Person = m.idle.pop_back()
	_near[i] = p
	var slot := i / _models.size()
	var xf := m.mm.get_instance_transform(slot)
	p.transform = xf if xf.basis.determinant() > 0.1 else Transform3D(Basis.IDENTITY, at)
	p.visible = true
	p.process_mode = Node.PROCESS_MODE_INHERIT
	p.set_dye(_dyes(p.who)[slot % DYES.size()])
	p.start("walk", _phase[i])
	p.reset_physics_interpolation()
	m.mm.set_instance_transform(slot, Transform3D(Basis.from_scale(Vector3.ZERO), at))
	m.mm.reset_instance_physics_interpolation(slot)
	return true


func _release(i: int) -> void:
	var p: Person = _near.get(i)
	if p == null:
		return
	_near.erase(i)
	var m := _models[i % _models.size()]
	var slot := i / _models.size()
	m.mm.set_instance_transform(slot, p.transform)
	m.mm.reset_instance_physics_interpolation(slot)
	_put_away(p)
	m.idle.append(p)


func _put_away(p: Person) -> void:
	p.visible = false
	p.process_mode = Node.PROCESS_MODE_DISABLED
