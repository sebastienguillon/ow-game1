class_name CrowdView
extends Node3D
## Draws the crowd of PedestrianManager.
##
## The nearest few get a Person with a skeleton. The rest are light copies, in two batches
## per model: close (with shadows) and distant (lighter). Their walk is baked into a
## texture, so they cost the CPU nothing but a position. What person `i` looks like, and so
## which model it is, is a look of Wardrobe: dress() sets it when somebody appears.

const NEAR := 22.0           ## People closer than this (m) get a skeleton...
const POOL := 3              ## ...at most this many of each model...
const SKELETONS := 15        ## ...and this many in all.
const DISTANT := 52.0        ## People beyond this distance (m) are drawn with 400 triangles.
const SEATED_DEPTH := 0.14   ## Someone in a car is drawn down to this far below the hips (m).
const FRAMES := 16
const CLIPS := ["walk", "jog"]
const STILL := [["sit", 0.0], ["chat", 0.3], ["chat", 0.7], ["idle", 0.0]]      ## Clip and moment of the poses for meshes that don't move.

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
var _look := PackedInt32Array()    ## See Wardrobe.
var _kind := PackedInt32Array()    ## Which of _models draws the person...
var _dye := PackedInt32Array()     ## ...and in which of its colours.
var _batch: Array[InstanceBatch] = []      ## What draws each person. Null for nobody, and for those with a skeleton.
var _focus := Vector3.ZERO
var _most := SKELETONS
var _twin_of: CrowdView


static var _light_indices := {}    ## who -> the triangles of a person far away, for CrowdView and CafeGuests.


## Draws other people with the meshes and the skeletons of another view, at most `most` of them with one.
static func twin(of: CrowdView, most: int) -> CrowdView:
	var out := CrowdView.new()
	out._twin_of = of
	out._most = most
	return out


## The triangles of the version for people far away.
static func light_triangles(who: String) -> PackedInt32Array:
	return _light_indices[who]


## The version of a baked `mesh` for people far away: some of its triangles.
static func lighter_for(who: String, mesh: ArrayMesh) -> ArrayMesh:
	var arrays := mesh.surface_get_arrays(0)
	arrays[Mesh.ARRAY_INDEX] = _light_indices[who]
	var out := ArrayMesh.new()
	out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	out.surface_set_material(0, mesh.surface_get_material(0))
	return out


## Reads them from the "far" mesh of a model. Its UV holds the number of each point and of the one that takes its place
## far away (far_copy in person.py): a triangle whose corners fall together is gone.
static func fewer_triangles(arrays: Array) -> PackedInt32Array:
	var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var colors: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
	var index: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var vertex := {}                    # Vector2i(point, dye) -> a vertex there. Vertices are split where two colours meet.
	for i in uv.size():
		vertex.get_or_add(Vector2i(roundi(uv[i].x), roundi(colors[i].a * 4.0)), i)
		vertex.get_or_add(Vector2i(roundi(uv[i].x), -1), i)
	var out := PackedInt32Array()
	for i in range(0, index.size(), 3):
		var a := roundi(uv[index[i]].y)
		var b := roundi(uv[index[i + 1]].y)
		var c := roundi(uv[index[i + 2]].y)
		if a == b or b == c or c == a:
			continue
		var dye := roundi(colors[index[i]].a * 4.0)
		for p: int in [a, b, c]:
			out.append(vertex.get(Vector2i(p, dye), vertex[Vector2i(p, -1)]))
	return out


func _ready() -> void:
	assert(CLIPS.size() == 2)      # see set_motion()
	if _twin_of != null:
		_cycle = _twin_of._cycle
		for of in _twin_of._models:
			var m := Model.new()
			m.close = InstanceBatch.new(of.close.mm.mesh, String(of.close.node.name), true)
			m.distant = InstanceBatch.new(of.distant.mm.mesh, String(of.distant.node.name), false)
			m.idle = of.idle               # the same list
			add_child(m.close.node)
			add_child(m.distant.node)
			_models.append(m)
		return
	for who: String in Person.PEOPLE:
		MetroTicket.tell(_models.size(), Person.PEOPLE.size())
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
	if not _light_indices.has(who):
		_light_indices[who] = fewer_triangles(arrays)
	var turn := Transform3D(Basis(Vector3.UP, PI), Vector3.ZERO)
	var hips := Vector3.ZERO
	if sitting:
		anim.play(clips[0], 0.0)
		anim.seek(0.0, true)
		hips = turn * skel.get_bone_global_pose(skel.find_bone("pelvis")).origin
		hips.y = 0.0
		turn.origin = -hips
	var lengths := PackedFloat32Array()
	var poses := CrowdPoses.new(source, skel, turn)
	for clip: String in clips:
		var length := anim.get_animation(clip).length
		lengths.append(length)
		if clip in Person.GAITS:
			Person.ground_speed(who, scene, clip)      # measured once, for _ready()
		anim.play(clip, 0.0)
		for f in frames:
			anim.seek(length * f / frames, true)
			poses.add()
	# Those who sit are also needed without a texture, and standing (see Passengers).
	var still: Array[CrowdPoses] = []
	if sitting:
		still = [poses.again(turn), poses.again(Transform3D(turn.basis, Vector3.ZERO))]
		for q: Array in STILL:
			anim.play(q[0], 0.0)
			anim.seek(anim.get_animation(q[0]).length * q[1], true)
			still[0 if q[0] in clips else 1].add()
	scene.free()
	var mat := ShaderMaterial.new()
	mat.shader = load("res://shaders/person_far.gdshader")
	mat.set_shader_parameter("motion", poses.table())
	mat.set_shader_parameter("frames", frames)
	for k in Person.DYES.size():
		mat.set_shader_parameter(Person.DYES[k], Wardrobe.palette(who, k))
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
	mesh.set_meta("still", still)
	return mesh


## The mesh arrays of `mi` in the current pose.
static func _posed(mi: MeshInstance3D, skel: Skeleton3D) -> Array:
	if DisplayServer.get_name() == "headless":
		return mi.mesh.surface_get_arrays(0)      # poses are kept by the renderer, and there is none
	skel.notification(Skeleton3D.NOTIFICATION_UPDATE_SKELETON)      # now, not at the end of the frame
	return mi.bake_mesh_from_current_skeleton_pose().surface_get_arrays(0)


## Someone sitting in a car, once for each of `poses` ([clip, recline]): "drive" is at the wheel, "sit" a passenger, for recline see Puppet.lie_back.
## The origin is at the hips. All poses at once, because loading the model takes six times as long as the rest.
static func seated(who: String, parent: Node, poses: Array) -> Array[ArrayMesh]:
	var scene := Person.model(who)
	parent.add_child(scene)
	var anim: AnimationPlayer = scene.find_children("*", "AnimationPlayer", true, false)[0]
	var skel: Skeleton3D = scene.find_children("*", "Skeleton3D", true, false)[0]
	var far: MeshInstance3D = scene.find_children("far", "MeshInstance3D", true, false)[0]
	var colours: PackedColorArray = (far.mesh as ArrayMesh).surface_get_arrays(0)[Mesh.ARRAY_COLOR]
	var made: Array[ArrayMesh] = []
	for pose: Array in poses:
		anim.play(pose[0], 0.0)
		anim.seek(0.0, true)
		if pose[1] > 0.0:
			Puppet.new(null, skel).lie_back(Vector3.RIGHT, pose[1])
		var arrays := _posed(far, skel)
		var hips := skel.get_bone_global_pose(skel.find_bone("pelvis")).origin
		var turn := Transform3D(Basis(Vector3.UP, PI), Vector3.ZERO) * Transform3D(Basis.IDENTITY, -hips)
		var out: Array = []
		out.resize(Mesh.ARRAY_MAX)
		out[Mesh.ARRAY_VERTEX] = turn * (arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array)
		out[Mesh.ARRAY_NORMAL] = Transform3D(turn.basis) * (arrays[Mesh.ARRAY_NORMAL] as PackedVector3Array)
		out[Mesh.ARRAY_COLOR] = colours
		out[Mesh.ARRAY_INDEX] = _without_shins(out[Mesh.ARRAY_VERTEX], arrays[Mesh.ARRAY_INDEX])
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, out)
		mesh.surface_set_material(0, Look.seated_material())
		made.append(mesh)
	scene.free()
	return made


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
	_look.resize(count)
	_kind.resize(count)
	_dye.resize(count)
	for i in range(old, count):
		_phase[i] = fmod(i * 0.6180339, 1.0)


func bounds(box: AABB, center := Vector3(INF, 0.0, 0.0)) -> void:
	var at := center if is_finite(center.x) else _focus
	var close_r := Vector3(DISTANT + 25.0, 80.0, DISTANT + 25.0)
	var close_box := AABB(at - close_r, close_r * 2.0)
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


## Says who person `i` is. Only for somebody who is not shown yet.
func dress(i: int, look: int) -> void:
	_look[i] = look
	_kind[i] = Wardrobe.model_of(look)
	_dye[i] = Wardrobe.slot_of(look)


func look_of(i: int) -> int:
	return _look[i]


func is_woman(i: int) -> bool:
	return Wardrobe.is_woman(_look[i])


func hide_person(i: int) -> void:
	_release(i)
	_leave_batch(i)


## Sets the GPU walk/run pace for person `i` (called on spawn and flee transitions, not every tick).
func set_motion(i: int, speed: float, running: bool) -> void:
	var run := 1 if running else 0
	var rate := speed / _cycle[_kind[i] * 2 + run]
	_rate[i] = rate
	_run[i] = run
	var batch := _batch[i]
	if batch != null:
		batch.set_custom(i, Color(_phase[i], rate, run, _dye[i]))


## Person `i` stands, with both feet on the ground, until start_walking().
func stand_still(i: int) -> void:
	_phase[i] = Person.FEET_TOGETHER
	set_motion(i, 0.0, false)


## They set out from there.
func start_walking(i: int, speed: float) -> void:
	_phase[i] = fposmod(Person.FEET_TOGETHER - Time.get_ticks_msec() * 0.001 * speed / _cycle[_kind[i] * 2], 1.0)
	set_motion(i, speed, false)


## The skeleton of person `i`, or null.
func person_of(i: int) -> Person:
	return _near.get(i)


## The free skeletons of a model.
func idle_of(kind: int) -> Array[Person]:
	return _models[kind].idle


## Person `i`, who is new here, goes on with a skeleton that somebody else had...
func adopt(i: int, p: Person) -> void:
	_leave_batch(i)
	_near[i] = p


## ...or hands theirs over to somebody else, and is gone.
func hand_over(i: int) -> Person:
	var p: Person = _near[i]
	_near.erase(i)
	return p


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
		_join_batch(i, xf, Color(_phase[i], _rate[i], _run[i], _dye[i]))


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
		_join_batch(i, xf, Color(_phase[i], _rate[i], _run[i], _dye[i]))


func _join_batch(i: int, xf: Transform3D, data: Color) -> void:
	var m := _models[_kind[i]]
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
	var was_close := b == _models[_kind[i]].close
	if was_close != (d < DISTANT + (8.0 if was_close else 0.0)):
		var xf := b.place_of(i)
		var data := b.data_of(i)
		_leave_batch(i)
		_join_batch(i, xf, data)


## So many skeletons at most, from the next choice on.
func allow(most: int) -> void:
	_most = mini(most, SKELETONS)


## Gives the skeletons to the nearest people. Only those updated every tick (`stride` 1) can be among them.
func choose_near(state: PackedByteArray, pos: PackedVector3Array, stride: PackedInt32Array, focus: Vector3) -> void:
	var ranked: Array = []
	_focus = focus
	var near2 := NEAR * NEAR
	for i in state.size():
		if stride[i] == 1 and state[i] == PedestrianManager.WALKING:
			var d := pos[i].distance_squared_to(focus)
			if d < near2:
				ranked.append([d, i])
	_assign_near(ranked, state, pos)


## O(local) variant using pre-filtered nearby pedestrian indices from PedestrianManager.peds_near().
func choose_near_from(candidates: PackedInt32Array, state: PackedByteArray, pos: PackedVector3Array, stride: PackedInt32Array, focus: Vector3) -> void:
	var ranked: Array = []
	_focus = focus
	var near2 := NEAR * NEAR
	for i in candidates:
		if stride[i] == 1 and state[i] == PedestrianManager.WALKING:
			var d := pos[i].distance_squared_to(focus)
			if d < near2:
				ranked.append([d, i])
	_assign_near(ranked, state, pos)


func _assign_near(ranked: Array, state: PackedByteArray, pos: PackedVector3Array) -> void:
	ranked.sort()
	var want := {}
	var used := PackedInt32Array()
	used.resize(_models.size())
	var left := _most
	for i: int in _near:
		if state[i] == PedestrianManager.DOWN:
			used[_kind[i]] += 1
			left -= 1
	for r: Array in ranked:
		if left <= 0:
			break
		var k := _kind[r[1]]
		if used[k] < POOL:
			used[k] += 1
			left -= 1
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
	var m := _models[_kind[i]]
	if m.idle.is_empty():
		return false
	var p: Person = m.idle.pop_back()
	_near[i] = p
	p.transform = _batch[i].place_of(i) if _batch[i] != null else Transform3D(Basis.IDENTITY, at)
	_leave_batch(i)
	p.visible = true
	p.process_mode = Node.PROCESS_MODE_INHERIT
	p.dress(_look[i])
	if _rate[i] == 0.0:
		p.start("idle", fmod(i * 0.6180339, 1.0))
		p.reset_physics_interpolation()
		return true
	var cur_phase := fposmod(_phase[i] + Time.get_ticks_msec() * 0.001 * _rate[i], 1.0)
	p.start("jog" if _run[i] == 1 else "walk", cur_phase)
	p.reset_physics_interpolation()
	return true


## Somebody who stood here until now, drawn by others: a skeleton at once, if one is free. They start from standing still.
func welcome(i: int) -> bool:
	if not _take(i, Vector3.ZERO):
		return false
	(_near[i] as Person).start("idle", 0.0)
	return true


## Back to the light copy.
func _release(i: int) -> void:
	var p: Person = _near.get(i)
	if p == null:
		return
	_near.erase(i)
	_join_batch(i, p.transform, Color(_phase[i], _rate[i], _run[i], _dye[i]))
	put_away(p)
	_models[_kind[i]].idle.append(p)


static func put_away(p: Person) -> void:
	p.visible = false
	p.process_mode = Node.PROCESS_MODE_DISABLED
