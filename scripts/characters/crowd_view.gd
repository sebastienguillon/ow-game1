class_name CrowdView
extends Node3D
## Draws the crowd of PedestrianManager.
##
## The nearest few get a Person with a skeleton. The rest are light copies, in two batches
## per model: close (with shadows) and distant (lighter). Their walk is baked into a
## texture, so they cost the CPU nothing but a position. Person `i` of the crowd is model
## `i % 5`.

const NEAR := 22.0           ## People closer than this (m) get a skeleton...
const POOL := 3              ## ...at most this many of each model.
const DISTANT := 52.0        ## People beyond this distance (m) are drawn with...
const DISTANT_TRIANGLES := 300      ## ...about this many triangles.
const SEATED_DEPTH := 0.14   ## Someone in a car is drawn down to this far below the hips (m).
const FRAMES := 16
const CLIPS := ["walk", "jog"]
## Multiplied with the clothes' own colours.
const DYES := [Color(1.1, 0.85, 0.62), Color(0.62, 0.66, 0.72), Color(0.85, 0.72, 0.6), Color(0.55, 0.6, 0.5), Color(0.45, 0.45, 0.45), Color(0.8, 0.62, 0.6)]
## Alpha 0: these replace the bright blue of the sports top and leave the rest alone.
const SPORT_DYES := [Color(0.03, 0.12, 0.42, 0.0), Color(0.38, 0.03, 0.04, 0.0), Color(0.05, 0.05, 0.055, 0.0), Color(0.5, 0.17, 0.05, 0.0), Color(0.05, 0.22, 0.13, 0.0), Color(0.45, 0.43, 0.40, 0.0)]

## One of the models.
class Model:
	var close: InstanceBatch
	var distant: InstanceBatch
	var idle: Array[Person] = []

var _models: Array[Model] = []
var _cycle := PackedFloat32Array() ## Meters covered by one cycle of each clip, model after model.
var _near := {}                    ## Index in the crowd -> Person.
var _phase := PackedFloat32Array() ## Base phase offset (0 to 1) for GPU-driven walk animation.
var _rate := PackedFloat32Array()  ## Step cycles per second for GPU-driven walk animation.
var _run := PackedByteArray()      ## 0 walk, 1 run.
var _batch: Array[InstanceBatch] = []      ## What draws each person. Null for nobody, and for those with a skeleton.
var _focus := Vector3.ZERO


static var _light_indices := {}    ## who -> simplified PackedInt32Array shared between CrowdView and CafeGuests.


static func lighter_for(who: String, mesh: ArrayMesh) -> ArrayMesh:
	var arrays := mesh.surface_get_arrays(0)
	if not _light_indices.has(who):
		var light := InstanceBatch.lighter(mesh, DISTANT_TRIANGLES)
		_light_indices[who] = light.surface_get_arrays(0)[Mesh.ARRAY_INDEX]
		return light
	arrays[Mesh.ARRAY_INDEX] = _light_indices[who]
	var out := ArrayMesh.new()
	out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	out.surface_set_material(0, mesh.surface_get_material(0))
	return out


func _ready() -> void:
	assert(Person.PEOPLE.size() == 5 and CLIPS.size() == 2 and DYES.size() == 6)      # see show_person()
	for who: String in Person.PEOPLE:
		var m := Model.new()
		_models.append(m)
		var mesh := bake(who, self, CLIPS, FRAMES)
		for c in CLIPS.size():
			_cycle.append(Person.ground_speed(who, null, CLIPS[c]) * (mesh.get_meta("lengths") as PackedFloat32Array)[c])
		m.close = InstanceBatch.new(mesh, "Close" + who.to_pascal_case(), true)
		m.distant = InstanceBatch.new(lighter_for(who, mesh), "Distant" + who.to_pascal_case(), false, 64)
		add_child(m.close.node)
		add_child(m.distant.node)
		for k in POOL:
			var p := Person.create(who)
			add_child(p)
			put_away(p)
			m.idle.append(p)


## The light mesh of a model, with some of its clips stored in a texture. Its meta data: "lengths" of the clips (s); of
## people who are `sitting`, "hips": how far they were moved so that the origin is on the ground right below their hips.
static func bake(who: String, parent: Node, clips: Array, frames: int, sitting := false) -> ArrayMesh:
	var scene := Person.model(who)
	parent.add_child(scene)
	var anim: AnimationPlayer = scene.find_children("*", "AnimationPlayer", true, false)[0]
	var skel: Skeleton3D = scene.find_children("*", "Skeleton3D", true, false)[0]
	var source: MeshInstance3D
	for mi: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		if mi.name == "far":
			source = mi
	var arrays := source.mesh.surface_get_arrays(0)
	var turn := Transform3D(Basis(Vector3.UP, PI), Vector3.ZERO)
	var hips := Vector3.ZERO
	if sitting:
		anim.play(clips[0], 0.0)
		anim.seek(0.0, true)
		hips = turn * skel.get_bone_global_pose(skel.find_bone("pelvis")).origin
		hips.y = 0.0
		turn.origin = -hips
	var lengths := PackedFloat32Array()
	var bytes := PackedByteArray()
	var width := (arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()
	for clip: String in clips:
		var length := anim.get_animation(clip).length
		lengths.append(length)
		if clip in Person.GAITS:
			Person.ground_speed(who, scene, clip)      # measured once, for _ready()
		anim.play(clip, 0.0)
		for f in frames:
			anim.seek(length * f / frames, true)
			var posed := _posed(source, skel)
			bytes.append_array((turn * (posed[Mesh.ARRAY_VERTEX] as PackedVector3Array)).to_byte_array())
			bytes.append_array((Transform3D(turn.basis) * (posed[Mesh.ARRAY_NORMAL] as PackedVector3Array)).to_byte_array())
	scene.free()
	var img := Image.create_from_data(width, clips.size() * frames * 2, false, Image.FORMAT_RGBF, bytes)
	img.convert(Image.FORMAT_RGBAH)
	var mat := ShaderMaterial.new()
	mat.shader = load("res://shaders/person_far.gdshader")
	mat.set_shader_parameter("motion", ImageTexture.create_from_image(img))
	mat.set_shader_parameter("frames", frames)
	mat.set_shader_parameter("dyes", PackedColorArray(dyes(who)))
	if sitting:
		mat.set_shader_parameter("pace", Vector2(1.0 / lengths[0], 1.0 / lengths[1]))
	var out: Array = []
	out.resize(Mesh.ARRAY_MAX)
	for k in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_COLOR, Mesh.ARRAY_INDEX]:
		out[k] = arrays[k]
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, out)
	mesh.surface_set_material(0, mat)
	mesh.set_meta("lengths", lengths)
	mesh.set_meta("hips", hips)
	return mesh


static func dyes(who: String) -> Array:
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
			out[Mesh.ARRAY_INDEX] = _without_shins(out[Mesh.ARRAY_VERTEX], arrays[Mesh.ARRAY_INDEX])
			mesh = ArrayMesh.new()
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, out)
			mesh.surface_set_material(0, Look.seated_material())
	scene.free()
	return mesh


## Drops what is further below the hips than SEATED_DEPTH: it is out of sight in a car, and would
## stick out under a low one.
static func _without_shins(vertices: PackedVector3Array, triangles: PackedInt32Array) -> PackedInt32Array:
	var kept := PackedInt32Array()
	for i in range(0, triangles.size(), 3):
		var a := triangles[i]
		var b := triangles[i + 1]
		var c := triangles[i + 2]
		if minf(vertices[a].y, minf(vertices[b].y, vertices[c].y)) > -SEATED_DEPTH:
			kept.append_array([a, b, c])
	return kept


# --- Called by PedestrianManager ------------------------------------------------------------------

func resize(count: int) -> void:
	var old := _phase.size()
	_phase.resize(count)
	_rate.resize(count)
	_run.resize(count)
	_batch.resize(count)
	for i in range(old, count):
		_phase[i] = fmod(i * 0.6180339, 1.0)


func bounds(box: AABB) -> void:
	var close_r := Vector3(DISTANT + 25.0, 20.0, DISTANT + 25.0)
	var close_box := AABB(_focus - close_r, close_r * 2.0)
	for m in _models:
		m.close.mm.custom_aabb = close_box
		m.distant.mm.custom_aabb = box


func flush() -> void:
	for m in _models:
		m.close.flush()
		m.distant.flush()


func is_near(i: int) -> bool:
	return _near.has(i)


func snap(i: int) -> void:
	if _batch[i] != null:
		_batch[i].snap(i)


func near() -> Array:
	return _near.values()


static func is_woman(i: int) -> bool:
	return Person.PEOPLE[i % Person.PEOPLE.size()].begins_with("woman")


func hide_person(i: int) -> void:
	_release(i)
	_leave_batch(i)


## Sets the GPU walk/run pace for person `i` (called on spawn and flee transitions, not every tick).
func set_motion(i: int, speed: float, running: bool) -> void:
	var run := 1 if running else 0
	var rate := speed / _cycle[i % 5 * 2 + run]
	_rate[i] = rate
	_run[i] = run
	var batch := _batch[i]
	if batch != null:
		batch.set_custom(i, Color(_phase[i], rate, run, _dye(i)))


## Fast path: updates position & heading in the MultiMesh buffer without touching custom data or allocating Transform3D.
func show_flat(i: int, c: float, sn: float, sz: float, p: Vector3, speed: float, turned := true) -> void:
	var batch := _batch[i]
	if batch != null:
		if turned:
			batch.move_flat(i, c, sn, sz, p)
		else:
			batch.move_pos(i, p)
		return
	var person: Person = _near.get(i)
	if person != null:
		person.transform = Transform3D(Vector3(c, 0.0, -sn), Vector3(0.0, sz, 0.0), Vector3(sn, 0.0, c), p)
		person.move(speed)
	else:
		var xf := Transform3D(Vector3(c, 0.0, -sn), Vector3(0.0, sz, 0.0), Vector3(sn, 0.0, c), p)
		_join_batch(i, xf, Color(_phase[i], _rate[i], _run[i], _dye(i)))


## Shows person `i` walking at `speed` with a full Transform3D (kept for callers/tests).
func show_person(i: int, xf: Transform3D, speed: float, _moved: float) -> void:
	var batch := _batch[i]
	if batch != null:
		batch.move(i, xf)
		return
	var p: Person = _near.get(i)
	if p != null:
		p.transform = xf
		p.move(speed)
	else:
		_join_batch(i, xf, Color(_phase[i], _rate[i], _run[i], _dye(i)))


func _dye(i: int) -> int:
	return (i / _models.size()) % DYES.size()


func _join_batch(i: int, xf: Transform3D, data: Color) -> void:
	var m := _models[i % _models.size()]
	_batch[i] = m.close if xf.origin.distance_squared_to(_focus) < DISTANT * DISTANT else m.distant
	_batch[i].add(i, xf, data)


func _leave_batch(i: int) -> void:
	if _batch[i] != null:
		_batch[i].remove(i)
		_batch[i] = null


## Changes to the other batch when the distance asks for it.
func review(i: int, d: float) -> void:
	var b := _batch[i]
	if b == null:
		return
	var was_close := b == _models[i % _models.size()].close
	if was_close != (d < DISTANT + (8.0 if was_close else 0.0)):
		var xf := b.place_of(i)
		var data := b.data_of(i)
		_leave_batch(i)
		_join_batch(i, xf, data)


## Gives the skeletons to the nearest people. Only those updated every tick (`stride` 1) can be among them.
func choose_near(state: PackedByteArray, pos: PackedVector3Array, stride: PackedInt32Array, focus: Vector3) -> void:
	var ranked: Array = []
	_focus = focus
	for i in state.size():
		if stride[i] == 1 and state[i] == PedestrianManager.WALKING:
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
	p.transform = _batch[i].place_of(i) if _batch[i] != null else Transform3D(Basis.IDENTITY, at)
	_leave_batch(i)
	p.visible = true
	p.process_mode = Node.PROCESS_MODE_INHERIT
	p.set_dye(dyes(p.who)[_dye(i)])
	var cur_phase := fposmod(_phase[i] + Time.get_ticks_msec() * 0.001 * _rate[i], 1.0)
	p.start("jog" if _run[i] == 1 else "walk", cur_phase)
	p.reset_physics_interpolation()
	return true


## Back to the light copy.
func _release(i: int) -> void:
	var p: Person = _near.get(i)
	if p == null:
		return
	_near.erase(i)
	_join_batch(i, p.transform, Color(_phase[i], _rate[i], _run[i], _dye(i)))
	put_away(p)
	_models[i % _models.size()].idle.append(p)


static func put_away(p: Person) -> void:
	p.visible = false
	p.process_mode = Node.PROCESS_MODE_DISABLED
