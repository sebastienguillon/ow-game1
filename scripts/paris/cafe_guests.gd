class_name CafeGuests
extends Node3D
## The people on the terraces of the cafes. Where they sit comes from tools/paris/cafes.py.
##
## All that sit nearby are drawn in a few batches, like the crowd (see CrowdView): the graphics card moves them, and
## they cost the processor nothing while the player stays away from them. The nearest few get a Person with a skeleton.

const GUEST := 5             ## Numbers per guest: place, angle, a number for who it is.
const CELL := 60.0
const REACH := 120.0         ## Up to here you see guests (m)...
const DISTANT := 32.0        ## ...from here on with fewer triangles and no shadow.
const NEAR := 14.0           ## Closer ones get a skeleton...
const POOL := 2              ## ...at most this many of each model...
const SKELETONS := 10        ## ...and this many in all.
const CLIPS := ["sit", "chat"]
const FRAMES := 16
const EVERY := 12            ## Ticks between two looks around.
const AT_ONCE := 60          ## Guests that may appear per look: this spreads the work.

class Model:
	var close: InstanceBatch
	var distant: InstanceBatch
	var hips := Vector3.ZERO                ## Where the hips are when the feet are at the origin (level).
	var idle: Array[Person] = []
	var _still: Array[CrowdPoses]
	var _light: PackedInt32Array

	## The points, normals, colours and triangles of somebody who doesn't move: `pose` 0 to 2 sitting (the origin is below their hips), 3 standing. For worker threads.
	func still(pose: int) -> Array:
		return _still[0].bend(pose, _light) if pose < 3 else _still[1].bend(0, _light)

var focus := Vector3.ZERO
var hour := 15.0
var last_ms := 0.0
var _rows := PackedFloat32Array()
var _grid: SpatialGrid                      ## Flat CSR spatial grid of guest indices.
var _models: Array[Model] = []
var _batch := {}                            ## Guest -> the InstanceBatch that draws it.
var _near := {}                             ## Guest -> Person.
var _looks := {}                            ## Guest -> look (Wardrobe), of those within reach.
var _tick := 0
var _last_focus := Vector3(INF, 0.0, 0.0)
var _last_hour := -10.0
var _more := false


func _ready() -> void:
	_rows = City.paris.guests
	_grid = SpatialGrid.from_floats(_rows, GUEST, 0, 2, CELL)
	for who: String in Person.PEOPLE:
		var m := Model.new()
		_models.append(m)
		var mesh := CrowdView.bake(who, self, CLIPS, FRAMES, true)
		m.hips = mesh.get_meta("hips")
		m._still = mesh.get_meta("still")
		m._light = CrowdView.light_triangles(who)
		m.close = InstanceBatch.new(mesh, "CloseGuest" + who.to_pascal_case(), true, 16)
		m.distant = InstanceBatch.new(CrowdView.lighter_for(who, mesh), "DistantGuest" + who.to_pascal_case(), false, 32)
		add_child(m.close.node)
		add_child(m.distant.node)
		for k in POOL:
			var p := Person.create(who)
			add_child(p)
			CrowdView.put_away(p)
			m.idle.append(p)


## What they are drawn with, for others who sit (Passengers).
func models() -> Array[Model]:
	return _models


func shown() -> int:
	return _batch.size() + _near.size()


## The guests nearby who are talking: where their mouth is, and whether it is a woman.
func talkers() -> Array:
	var out: Array = []
	for i: int in _near:
		if CLIPS[_clip(i)] == "chat":
			out.append({"at": _place(i).origin + Vector3.UP * 1.15, "woman": Wardrobe.is_woman(_look(i))})
	return out


func _physics_process(_delta: float) -> void:
	_tick += 1
	if _tick % EVERY == 0:
		if not _more and _last_focus.distance_squared_to(focus) < 9.0 and absf(hour - _last_hour) < 0.08:
			last_ms = 0.0
			return
		var t := Time.get_ticks_usec()
		look_around(AT_ONCE)
		last_ms = (Time.get_ticks_usec() - t) * 0.001


## How full the terraces are at that hour, 0 to 1.
static func busy(h: float) -> float:
	h = fposmod(h, 24.0)
	return clampf(minf((h - 6.5) / 4.0, 1.0) if h > 6.0 else (2.5 - h) / 2.0, 0.0, 1.0)


func _place(i: int) -> Transform3D:
	var k := i * GUEST
	return Transform3D(Basis(Vector3.UP, _rows[k + 3] - PI * 0.5), Vector3(_rows[k], _rows[k + 1], _rows[k + 2]))


## Shows and hides guests as the player moves, at most `most` new ones.
func look_around(most: int) -> void:
	_last_focus = focus
	_last_hour = hour
	_more = false
	var full := busy(hour)
	var ranked: Array = []
	var wanted := {}
	var box := _grid.range_for(focus.x, focus.z, REACH + 8.0)
	var cols := _grid.cols
	var g_at := _grid.at
	var g_items := _grid.items
	for gz in range(box.z, box.w + 1):
		var row := gz * cols
		for gx in range(box.x, box.y + 1):
			var ci := row + gx
			for idx in range(g_at[ci], g_at[ci + 1]):
				var i := g_items[idx]
				var k := i * GUEST
				var d := Vector2(_rows[k] - focus.x, _rows[k + 2] - focus.z).length()
				var there := _batch.has(i) or _near.has(i)
				if d > REACH + (8.0 if there else 0.0) or fmod(_rows[k + 4] * 0.618, 1.0) > full:
					continue
				wanted[i] = d
				if d < NEAR + (1.0 if _near.has(i) else 0.0):
					ranked.append([d, i])
	for i: int in _near.keys():
		if not wanted.has(i):
			_leave(i)
	for i: int in _batch.keys():
		if not wanted.has(i):
			(_batch[i] as InstanceBatch).remove(i)
			_batch.erase(i)
			_looks.erase(i)
	ranked.sort()
	var used := PackedInt32Array()
	used.resize(_models.size())
	var skeletons := {}
	for q: Array in ranked:
		if skeletons.size() == SKELETONS:
			break
		var who := _who(q[1])
		if used[who] < POOL:
			used[who] += 1
			skeletons[q[1]] = true
	for i: int in _near.keys():
		if not skeletons.has(i):
			_leave(i)
	for i: int in skeletons:
		if not _near.has(i):
			_sit(i)
	for i: int in wanted:
		if _near.has(i):
			continue
		var m := _models[_who(i)]
		var now: InstanceBatch = _batch.get(i)
		var best := m.close if wanted[i] < DISTANT + (4.0 if now == m.close else 0.0) else m.distant
		if now == best:
			continue
		if now != null:
			now.remove(i)
		elif most <= 0:
			_more = true
			continue
		else:
			most -= 1
		_join(i, best)
	var close_box := AABB(focus - Vector3(DISTANT + 16.0, 80.0, DISTANT + 16.0), Vector3(DISTANT + 16.0, 80.0, DISTANT + 16.0) * 2.0)
	var far_box := AABB(focus - Vector3(REACH + 20.0, 80.0, REACH + 20.0), Vector3(REACH + 20.0, 80.0, REACH + 20.0) * 2.0)
	for m in _models:
		m.close.mm.custom_aabb = close_box
		m.distant.mm.custom_aabb = far_box
		m.close.flush()
		m.distant.flush()


func _look(i: int) -> int:
	var known: Variant = _looks.get(i)
	if known != null:
		return known
	var k := i * GUEST
	var n := _rows[k + 4]
	var look := PeopleDistribution.pick(_rows[k], _rows[k + 2], fmod(n * 0.7548777, 1.0), fmod(n * 0.5698403, 1.0))
	# Nobody sits beside somebody dressed the same. The guests of a terrace follow each other in the list.
	# Who came first keeps the look, so somebody may wear another one when the player comes back.
	for again in 3:
		if not (look in [_looks.get(i - 1), _looks.get(i - 2), _looks.get(i - 3), _looks.get(i + 1), _looks.get(i + 2), _looks.get(i + 3)]):
			break
		look = PeopleDistribution.pick(_rows[k], _rows[k + 2], fmod(n * 0.7548777, 1.0), fmod(n * 0.5698403 + 0.29 * (again + 1), 1.0))
	_looks[i] = look
	return look


func _who(i: int) -> int:
	return Wardrobe.model_of(_look(i))


func _clip(i: int) -> int:
	return int(_rows[i * GUEST + 4]) % CLIPS.size()


func _phase(i: int) -> float:
	return fmod(_rows[i * GUEST + 4] * 0.377, 1.0)


func _join(i: int, b: InstanceBatch) -> void:
	var a := _phase(i) * TAU
	b.add(i, _place(i), Color(cos(a), sin(a), _clip(i), Wardrobe.slot_of(_look(i))))
	_batch[i] = b


func _sit(i: int) -> void:
	var m := _models[_who(i)]
	if m.idle.is_empty():
		return
	if _batch.has(i):
		(_batch[i] as InstanceBatch).remove(i)
		_batch.erase(i)
	var p: Person = m.idle.pop_back()
	_near[i] = p
	p.transform = _place(i).translated_local(-m.hips)
	p.visible = true
	p.process_mode = Node.PROCESS_MODE_INHERIT
	p.dress(_look(i))
	# In step with the light copy that was here.
	p.start(CLIPS[_clip(i)], fposmod(_phase(i) + Time.get_ticks_msec() * 0.001 * p.pace_of(CLIPS[_clip(i)]), 1.0))
	p.reset_physics_interpolation()


func _leave(i: int) -> void:
	var p: Person = _near[i]
	_near.erase(i)
	CrowdView.put_away(p)
	_models[_who(i)].idle.append(p)
	var d := Vector2(p.position.x - focus.x, p.position.z - focus.z).length()
	if d < REACH:
		_join(i, _models[_who(i)].close if d < DISTANT else _models[_who(i)].distant)
	else:
		_looks.erase(i)
