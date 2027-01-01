class_name Railway
extends Node3D
## The trains of the main lines: so far the TGV at the Gare de Lyon (platforms C, E and F). They come from the edge of the map, stop at the buffers for twelve minutes, and leave again.
##
## As in the metro nobody decides anything: the clock says where each train is (`runs`), and it never stops. Two trains take turns at each platform, because one that leaves is still
## on its way out while the next comes in. Their way comes from assets/paris/railway.bin (tools/paris/railway.py).
## A train is ten cars and thirteen bogies in shared batches (InstanceBatch). Where somebody is close, the cars have bodies, and whoever stands on the track is taken up onto the platform.

const LONG := 200.19                      ## From one nose to the other (m).
const MOTOR := 22.15                      ## The lengths of the cars: at each end one that pulls,
const END := 21.845                       ## then one with a bogie of its own beside that,
const PITCH := 18.7                       ## and six that share theirs with their neighbours.
const CARS := 10
const BOGIES := 13
const WIDE := 2.81
const HIGH := 3.45
const WHEEL := 0.46                       ## Half as high as a wheel.
const SLOW := 8.3                         ## How fast they go in the station (m/s),
const FAST := 38.0                        ## and on the line behind it.
const THROAT := 620.0                     ## They speed up once their tail has gone this far, and slow down before.
const STARTS := 0.33                      ## How fast they get faster (m/s²): at the platform,
const SPEEDS := 0.42                      ## and further out.
const LEAD := 260.0                       ## So long before it stops a train comes in sight, and so long after it set out it is gone (s).
const OPENS := 3.0                        ## After it stands (s),
const CLOSES := 14.0                      ## and before it leaves.
const DOOR_TIME := 2.2
const DOOR := Vector2(0.92, 0.09)         ## How far a door slides, and before that how far it comes out of the wall (m).
const NEAR := 90.0                        ## Up to here one looks into the cars (m).
const FAR := 420.0
const SEEN := 3500.0
const SHADOWS := 110.0
const SPARE := 6.0
const BODIES := 130.0                     ## Within this distance the cars of a train are solid.
const SWAPS := 20.0                       ## So long after it stopped the lamps change over: the front is then at the other end (s).
const HIT := 3.0                          ## A train slower than this only pushes (m/s).
const BODY := 0.33                        ## Half as wide as somebody who stands there (m).
const PLATFORMS := 420.0                  ## So far from the buffers there are platforms (m).
const EDGE := 0.57                        ## The platforms above the rails, and a little more (m).
const MINUTE := 60.0
enum { CAB, TAIL, MIDDLE, DRIVEN, ROLLING }      ## The models: both ends, the car behind them, those in between, and the two kinds of bogies.
const MODELS: Array[String] = ["motor", "end", "middle", "bogie_motor", "bogie"]

var focus := Vector3.ZERO
var hour := 12.0
var minutes_per_second := 1.0             ## Of the game's clock: the boards go by it.
var clock := 0.0
var trains: Array[Train]
var ways: Array[PackedVector3Array]       ## Platform by platform, the way out and the way in: a point every `step` metres from the buffers on.
var names: PackedStringArray
var player: Player
var station: Terminus
var sounds: RailwaySounds
var standing: StandingTrains              ## Those at the other platforms.

var _step := 5.0
var _cycle := 900.0
var _stop := 4.0
var _edge := 4800.0
var _times: Array[Vector2]                ## Of each platform: when its train stands still, and when it leaves.
var _said: Array[PackedStringArray]       ## Where they go, their number, and where they stop.
var _sets: Array[Array]                   ## Of each model the batches of each version: near, far, tiny.
var _shadows: Array[InstanceBatch]
var _all: Array[InstanceBatch]
var _materials: Array[ShaderMaterial]
var _night := -1.0
var _tick := 0
var _bodies: Array[AnimatableBody3D]


class Train:
	var platform := 0
	var turn := 0                         ## Which of both it is at its platform.
	var id := 0                           ## Of its first part in the batches.
	var t := 0.0                          ## s since it stood still at the buffers; negative before.
	var stay := 720.0
	var s := 0.0                          ## How far its rear end is from the buffers (m along its way): the front on the way in.
	var speed := 0.0
	var is_there := false
	var is_out := false                   ## It is on its way out, and on that track.
	var distance := INF
	var open := 0.0
	var version: PackedInt32Array         ## Of each part: 0 near, 1 far, 2 tiny, 3 not there.
	var shaded: PackedInt32Array
	var places: Array[Transform3D]        ## Of its cars.

	func _init() -> void:
		version.resize(CARS + BOGIES)
		version.fill(3)
		shaded.resize(CARS + BOGIES)
		places.resize(CARS)
		places.fill(Transform3D.IDENTITY)


## The cars of a train, from the buffers on: model, where its two pivots are (m from that end), 1 if its front looks back towards the buffers. The front of a coach is the end with its doors: they all look
## towards the nearer end of the train.
static var cars: Array[Vector4]
## And its bogies: model, and where.
static var bogies: Array[Vector2]
var _sides := PackedFloat32Array()        ## Of each platform: see door_side.
var _hours := {}                          ## Of each departure that a board has shown: the time it said.
var _hint := ""
var _hint_age := INF


func _init() -> void:
	_lay_out()
	var d: Dictionary = City.paris.railway
	_step = d["step"][0]
	_edge = d["edge"][0]
	names = (d["names"] as String).split(" ")
	var points: PackedVector3Array = d["points"]
	var first: PackedInt32Array = d["first"]
	for i in first.size() - 1:
		ways.append(points.slice(first[i], first[i + 1]))
	var times: PackedFloat32Array = d["times"]
	_cycle = times[0]
	_stop = times[1]
	for i in names.size():
		_times.append(Vector2(times[2 + i * 2], times[3 + i * 2]))
	for row in (d["trains"] as String).split("|"):
		_said.append(row.split(";"))
	for i in names.size():
		for turn in 2:
			var train := Train.new()
			train.platform = i
			train.turn = turn
			train.id = trains.size() * (CARS + BOGIES)
			train.stay = fposmod(_times[i].y - _times[i].x, _cycle)
			trains.append(train)


## From tools/blender/tgv_lines.py (PIVOTS, BOGIE_AT): measured in photos.
static func _lay_out() -> void:
	if not cars.is_empty():
		return
	const AXLES: Array[float] = [5.005, 19.005, MOTOR + 3.145]
	const JOINT := MOTOR + END
	cars.append(Vector4(CAB, AXLES[0], AXLES[1], 1))
	cars.append(Vector4(TAIL, AXLES[2], JOINT, 1))
	for k in 6:
		cars.append(Vector4(MIDDLE, JOINT + PITCH * k, JOINT + PITCH * (k + 1), 1 if k < 3 else 0))
	cars.append(Vector4(TAIL, LONG - JOINT, LONG - AXLES[2], 0))
	cars.append(Vector4(CAB, LONG - AXLES[1], LONG - AXLES[0], 0))
	for s in AXLES:
		bogies.append(Vector2(DRIVEN, s))
		bogies.append(Vector2(DRIVEN, LONG - s))
	for k in 7:
		bogies.append(Vector2(ROLLING, JOINT + PITCH * k))


## How long a car is, and how far its middle lies ahead of its origin (which is halfway between its pivots).
static func _size_of(model: int) -> Vector2:
	match model:
		CAB:
			return Vector2(MOTOR, (5.005 + 19.005 - MOTOR) * 0.5)
		TAIL:
			return Vector2(END, 3.145 * 0.5)
	return Vector2(PITCH, 0.0)


func _ready() -> void:
	process_physics_priority = 10         # after the player
	# On which side the platform lies, as one looks along the tracks away from the buffers: F has it on the far side of its track, C and E on the near one.
	var right := RailwayGround.along.cross(Vector3.UP).dot(RailwayGround.across)
	for title in names:
		_sides.append(signf(right) * (1.0 if title == "F" else -1.0))
	station = Terminus.new()
	add_child(station)
	standing = StandingTrains.new(City.paris.railway.get("standing", PackedFloat32Array()))
	add_child(standing)
	add_child(RailwayWires.new())
	_make_batches()
	for i in CARS:
		var body := AnimatableBody3D.new()
		body.sync_to_physics = false
		body.collision_layer = Layers.WORLD
		body.collision_mask = 0
		var shape := CollisionShape3D.new()
		var box := BoxShape3D.new()
		var size := _size_of(int(cars[i].x))
		box.size = Vector3(WIDE, HIGH - 0.5, size.x - 0.1)
		shape.shape = box
		shape.position = Vector3(0.0, 0.5 + box.size.y * 0.5, -size.y)
		body.add_child(shape)
		body.process_mode = Node.PROCESS_MODE_DISABLED
		body.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		add_child(body)
		_bodies.append(body)
	sounds = RailwaySounds.new()
	sounds.name = "RailwaySounds"
	sounds.of = self
	add_child(sounds)
	for train in trains:
		_look_up(train)


func _make_batches() -> void:
	var meshes := {}
	var scene := (load("res://assets/trains/tgv.glb") as PackedScene).instantiate()
	for mi: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		meshes[String(mi.name)] = mi.mesh
	scene.free()
	var body := ShaderMaterial.new()
	body.shader = load("res://shaders/tgv.gdshader")
	var glass := ShaderMaterial.new()
	glass.shader = load("res://shaders/train_glass.gdshader")
	glass.set_shader_parameter("tint", 0.55)
	body.set_shader_parameter("station_corner", RailwayGround.corner)
	body.set_shader_parameter("station_along", RailwayGround.along)
	body.set_shader_parameter("station_across", RailwayGround.across)
	_materials.append(body)
	for m: ShaderMaterial in [body, glass]:
		m.set_shader_parameter("ends", _edge)
		m.set_shader_parameter("door", DOOR)
	standing.open(body, glass)
	for model in MODELS:
		for part: String in ["", "_glass", "_far", "_tiny"]:
			if meshes.has(model + part):
				(meshes[model + part] as ArrayMesh).surface_set_material(0, glass if part == "_glass" else body)
		var near: Array[InstanceBatch] = [_batch(meshes[model], "tgv " + model)]
		if meshes.has(model + "_glass"):
			near.append(_batch(meshes[model + "_glass"], "tgv glass " + model))
		_sets.append(near)
		_sets.append([_batch(meshes[model + "_far"], "tgv far " + model)])
		_sets.append([_batch(meshes[model + "_tiny"], "tgv tiny " + model)] if meshes.has(model + "_tiny") else [])
		_sets.append([])
		var shadow := _batch(meshes[model + "_far"], "tgv shadow " + model)
		shadow.node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		_shadows.append(shadow)


func _batch(mesh: Mesh, title: String) -> InstanceBatch:
	var b := InstanceBatch.new(mesh, title.to_pascal_case(), false)
	add_child(b.node)
	_all.append(b)
	return b


func set_night(night: float) -> void:
	station.set_night(night)
	if absf(night - _night) > 0.002:
		_night = night
		for m in _materials:
			m.set_shader_parameter("night", night)


## How far a train has come, and how fast it is, so long after it set out (or before it stands still: then the other way round). m, m/s.
static func travelled(t: float) -> Vector2:
	if t <= 0.0:
		return Vector2.ZERO
	var t1 := SLOW / STARTS
	if t < t1:
		return Vector2(0.5 * STARTS * t * t, STARTS * t)
	var x1 := 0.5 * STARTS * t1 * t1
	var t2 := t1 + (THROAT - x1) / SLOW
	if t < t2:
		return Vector2(x1 + SLOW * (t - t1), SLOW)
	var t3 := t2 + (FAST - SLOW) / SPEEDS
	if t < t3:
		return Vector2(THROAT + SLOW * (t - t2) + 0.5 * SPEEDS * (t - t2) * (t - t2), SLOW + SPEEDS * (t - t2))
	return Vector2(THROAT + (SLOW + FAST) * 0.5 * (t3 - t2) + FAST * (t - t3), FAST)


## After a jump across the city: what stands near `focus` has to be there.
func arrive() -> void:
	station.focus = focus
	station.look(true)
	standing.focus = focus
	standing.look()
	skip(0.0)


## All trains go on by so many seconds at once.
func skip(seconds: float) -> void:
	clock += seconds
	for train in trains:
		_hide(train)
		_look_up(train)
		if train.is_there:
			_draw(train)
	for b in _all:
		b.flush()


## Turns the clock so that the train at a platform is `t` seconds past the moment when it stood still, and returns it. For tests and pictures.
func bring(platform: int, t: float) -> Train:
	skip(fposmod(_times[platform].x + t - clock, _cycle * 2.0))
	for train in trains:
		if train.platform == platform and absf(train.t - t) < 0.01:
			return train
	return null


## A place on a way.
func place(way: int, s: float) -> Vector3:
	var p := ways[way]
	var k := clampf(s / _step, 0.0, p.size() - 1.001)
	return p[int(k)].lerp(p[int(k) + 1], k - int(k))


## The next trains to leave, for the boards: [hour, where to, number, where it stops, platform].
func departures(most := 7) -> Array:
	var out: Array = []
	for i in names.size():
		for round_ in 4:
			var at := _times[i].y + (floorf((clock - _times[i].y) / _cycle) + 1.0 + round_) * _cycle
			var said := _said[posmod(roundi(at / 300.0) * 7, _said.size())]
			out.append([at - clock, said[0], int(said[1]), said[2], names[i], roundi(at)])
	out.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	out.resize(mini(most, out.size()))
	var hours := {}
	for row: Array in out:
		# By the clock of the game, which goes sixty times as fast. What the board has said once stays, unless somebody has changed the clock.
		var h := fposmod(hour + row[0] * minutes_per_second / MINUTE, 24.0)
		var said: float = _hours.get(row[5], INF)
		if absf(fposmod(h - said + 12.0, 24.0) - 12.0) > 0.1 or said == INF:
			said = fposmod(roundf(h * 12.0) / 12.0 + 0.001, 24.0)
		hours[row[5]] = said
		row[0] = said
	_hours = hours
	return out


## What happens next at the platforms: [s from now, platform, 1 if a train leaves and 0 if one comes in].
func next_event() -> Array:
	var best: Array = []
	for i in names.size():
		for leaves in 2:
			var wait := fposmod(_times[i][leaves] - clock, _cycle)
			if best.is_empty() or wait < best[0]:
				best = [wait, i, leaves]
	return best


## What the keys do for somebody who waits in the station, or "".
func hint() -> String:
	if _hint_age < 0.25:
		return _hint
	_hint_age = 0.0
	_hint = ""
	if not station.is_there or not player.is_inside_tree() or not station.holds(player.global_position):
		return _hint
	var next := next_event()
	var left: float = next[0]
	_hint = "TGV %s, voie %s" % ["au départ" if next[2] == 1 else "à l’arrivée", names[next[1]]]
	if left >= 1.0:
		_hint += " : dans %s" % ("%d s" % ceili(left) if left < 60.0 else "%d min %02d" % [int(left) / 60, int(left) % 60])
	if can_skip():
		_hint += "      %s : passer l’attente" % (get_node(^"/root/Controls") as Node).call("key_name", &"skip_ahead")
	return _hint


const AHEAD := [48.0, 22.0]               ## So long before a train stops, or leaves, one begins to look (s).


func can_skip() -> bool:
	var next := next_event()
	return next[0] > AHEAD[next[2]] + 5.0


## On to the next train that comes or goes.
func skip_ahead() -> void:
	var next := next_event()
	skip(next[0] - AHEAD[next[2]])


func _physics_process(delta: float) -> void:
	step(delta)


func step(delta: float) -> void:
	clock += delta
	_tick += 1
	_hint_age += delta
	station.focus = focus
	standing.focus = focus
	standing.step()
	if _tick % 15 == 1:
		station.look()
	if station.is_there and _tick % 30 == 2:
		station.hour = hour
		if station.tell(departures()):
			sounds.rattle(station.boards)
	elif station.is_there and _tick % 3 == 0:
		station.hour = hour
		station.turn_hands()
	for i in trains.size():
		var train := trains[i]
		# One that stands still, or is far away, is looked at less often.
		var every := 8
		if train.is_there:
			every = 30 if train.distance > SEEN else 4 if train.distance > 1200.0 else 2 if train.distance > 500.0 else 1
			if train.speed == 0.0 and (train.open <= 0.0 or train.open >= 1.0):
				every = maxi(every, 8)
		if (_tick + i) % every == 0:
			_look_up(train)
			if train.is_there:
				_draw(train)
	for b in _all:
		b.flush()
	_stand_in()
	_push(delta)
	sounds.step(delta)


func _look_up(train: Train) -> void:
	var t := fposmod(clock - _times[train.platform].x - train.turn * _cycle + LEAD, 2.0 * _cycle) - LEAD
	train.t = t
	var x := Vector2.ZERO
	train.is_out = t > train.stay
	if t < 0.0:
		x = travelled(-t)
	elif train.is_out:
		x = travelled(t - train.stay)
	train.s = _stop + x.x
	train.speed = x.y
	train.open = smoothstep(0.0, 1.0, minf(t - OPENS, train.stay - CLOSES + DOOR_TIME - t) / DOOR_TIME)
	var there := t < train.stay + LEAD and train.s < (ways[0].size() - 2) * _step - LONG
	if train.is_there and not there:
		_hide(train)
	train.is_there = there


func _hide(train: Train) -> void:
	for k in CARS + BOGIES:
		_show_part(train, k, 3, Transform3D.IDENTITY, Color(), false)
	train.distance = INF


## Of the train that stands at a platform: for how long its doors have been open, and how long they still will be (s); or -1.
func doors_open(platform: int) -> Vector2:
	for turn in 2:
		var train := trains[platform * 2 + turn]
		if train.is_there and train.open >= 1.0:
			return Vector2(train.t - OPENS - DOOR_TIME, train.stay - CLOSES - train.t)
	return Vector2(-1.0, -1.0)


## Which side its doors open on, as one looks away from the buffers: 1 for the right.
func door_side(platform: int) -> float:
	return _sides[platform]


func _draw(train: Train) -> void:
	var way := train.platform * 2 + (0 if train.is_out else 1)
	var middle := place(way, train.s + LONG * 0.5)
	train.distance = maxf(middle.distance_to(focus) - LONG * 0.5, 0.0)
	if train.distance > SEEN + SPARE:
		for k in CARS + BOGIES:
			if train.version[k] != 3:
				_show_part(train, k, 3, Transform3D.IDENTITY, Color(), false)
		return
	# Of the two ends: 1 for white lamps, 2 for red ones.
	var away := train.t > SWAPS
	var rolled := fmod(train.s / WHEEL, TAU * 64.0)
	var side := door_side(train.platform)
	for k in CARS + BOGIES:
		var a := 0.0
		var b := 0.0
		var model := 0
		var back := false
		if k < CARS:
			var car := cars[k]
			model = int(car.x)
			a = train.s + car.y
			b = train.s + car.z
			back = car.w > 0.5
		else:
			var bogie := bogies[k - CARS]
			model = int(bogie.x)
			a = train.s + bogie.y - 1.5
			b = train.s + bogie.y + 1.5
		var p := place(way, a)
		var q := place(way, b)
		var at := (p + q) * 0.5
		var f := (p - q if back else q - p).normalized()
		var right := f.cross(Vector3.UP).normalized()
		var here := Transform3D(Basis(right, right.cross(f), -f), at)
		if k < CARS:
			train.places[k] = here
		var d := at.distance_to(focus)
		var old := train.version[k]
		var version := 0
		if d > NEAR + (SPARE if old == 0 else 0.0):
			version = 1 if d < FAR + (SPARE if old == 1 else 0.0) else 2 if d < SEEN else 3
		if at.z > _edge + 30.0:
			version = 3
		# What the shader is told: how far the doors on the right and on the left are open; the lamps of a car that pulls, or the class of a coach; the number of the train, or how far the wheels have turned.
		var data := Color()
		if k >= CARS:
			data.a = rolled
		elif model == CAB:
			data = Color(0.0, 0.0, 1.0 if (k > 0) == away else 2.0, 23 + train.platform * 11 + train.turn * 4)
		else:
			var on_right := (side > 0.0) != back
			data = Color(train.open if on_right else 0.0, 0.0 if on_right else train.open, 1.0 if k < 4 else 2.0, 0.0)
		_show_part(train, k, version, here, data, d < SHADOWS)


func _show_part(train: Train, k: int, version: int, at: Transform3D, data: Color, shaded: bool) -> void:
	var model := int(cars[k].x) if k < CARS else int(bogies[k - CARS].x)
	var id := train.id + k
	var old := train.version[k]
	if version != old:
		for b: InstanceBatch in _sets[model * 4 + old]:
			b.remove(id)
		for b: InstanceBatch in _sets[model * 4 + version]:
			b.add(id, at, data)
		train.version[k] = version
	else:
		for b: InstanceBatch in _sets[model * 4 + version]:
			b.move_with_data(id, at, data)
	shaded = shaded and version < 3
	if shaded != (train.shaded[k] == 1):
		train.shaded[k] = 1 if shaded else 0
		if shaded:
			_shadows[model].add(id, at, data)
		else:
			_shadows[model].remove(id)
	elif shaded:
		_shadows[model].move(id, at)


## The train next to the player, or null.
func nearest() -> Train:
	var out: Train = null
	for train in trains:
		if train.is_there and (out == null or train.distance < out.distance):
			out = train
	return out


## Lends bodies to the cars of the nearest train.
func _stand_in() -> void:
	var train := nearest()
	var on := train != null and train.distance < BODIES
	for i in CARS:
		var body := _bodies[i]
		if on:
			body.global_transform = train.places[i]
			if body.process_mode == Node.PROCESS_MODE_DISABLED:
				body.process_mode = Node.PROCESS_MODE_INHERIT
		elif body.process_mode != Node.PROCESS_MODE_DISABLED:
			body.process_mode = Node.PROCESS_MODE_DISABLED


## Nobody stays in the way of a train. On the platform it pushes them back from the edge, on the track aside, or up onto the platform if that is nearer.
func _push(_delta: float) -> void:
	if player == null or not player.is_inside_tree():
		return
	var p := player.global_position
	for train in trains:
		if not train.is_there or train.distance > 20.0 or train.speed < 0.05:
			continue
		for i in CARS:
			var at := train.places[i]
			var q := at.affine_inverse() * p
			var size := _size_of(int(cars[i].x))
			if absf(q.x) > WIDE * 0.5 + BODY or absf(q.z + size.y) > size.x * 0.5 + 0.9 or q.y < -1.0 or q.y > HIGH:
				continue
			var at_platform := _sides[train.platform] * (-1.0 if cars[i].w > 0.5 else 1.0)
			var side := signf(q.x) if absf(q.x) > 0.5 else at_platform
			var hit := train.speed > HIT and q.y < EDGE - 0.1 and player.stun <= 0.0
			q.x = side * (WIDE * 0.5 + BODY + 0.03)
			if side == at_platform and train.s < PLATFORMS:
				q.y = maxf(q.y, EDGE)
			var push := at.basis.x * side
			player.global_position = at * q
			if hit:
				player.stun = 1.6
				player.velocity = push * 2.0 + Vector3.UP * 2.2
				player.grounded = false
				player.bumped.emit(player.global_position + Vector3.UP * 0.9, 1.4, true)
			else:
				player.velocity -= push * minf(player.velocity.dot(push), 0.0)
			return
