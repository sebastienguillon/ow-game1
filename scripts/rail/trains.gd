class_name Trains
extends Node3D
## The trains of the metro. Above the streets they come out of a tunnel, stop at the stations, and vanish in the next.
##
## No train is a node. Each has a slot on its line's round trip, all of them equally far apart, and the timetable (RailLine) says where it is at any moment: whether one
## looks or not, they are always where they belong. A train decides whether it is in service when it comes out of a tunnel, by the hour, and keeps to it until
## the next one: nobody sees one appear or vanish. The clock of the game runs sixty times as fast as the trains.
##
## A line sleeps while the player is far from where one could see it: its trains are in no loop then, and cost nothing. So it doesn't matter how many lines there are.
##
## Its cars are drawn in shared batches (InstanceBatch), in three versions, by how far away they are. Each kind of train has its own (Stock).

const CARS := 6                           ## The longest train has so many (RailLine.cars says how many those of a line have).
const TREAD := 0.02                       ## The top of the tracks above the height in rails.bin.
const NEAR := 75.0                        ## Up to here one can look in (m).
const CLOSE := 125.0                      ## A train whose middle is nearer than this has doors that move and wheels that turn.
const HALF := 7.5                         ## Half the length of a car, more or less.
const FAR := 420.0                        ## Beyond, a few boxes are enough.
const SEEN := 3500.0                      ## Beyond, there are none.
const SHADOWS := 110.0
const SPARE := 6.0                        ## So much further away a car keeps its version, or it would change back and forth.
const OPENS := 0.7                        ## After it stands (s),
const CLOSES := 3.2                       ## and before it leaves.
const DOOR_TIME := 1.3
const BELOW := 1000                       ## Instead of a piece in the open air: the tunnel around the player (RailTunnel.below).
const ALL_CARS := (1 << CARS) - 1         ## Those that a shorter train lacks count as empty, too.
const FILLS := 15.0                       ## So long after the first station the cars have people in them (s), and after the last but one they have none. Nobody sees it in the tunnel.
const NUMBERS := {"2": 201, "3": 301, "3bis": 351, "5": 501, "6": 601, "9": 901, "12": 1201, "7bis": 751, "7": 701, "8": 801, "13": 1301, "1": 101, "4": 401, "11": 1101, "10": 1001}     ## On the front of the train in the first slot of each line.
const ASLEEP := 40                        ## Every so many ticks a line is asked whether somebody is near it.
const ENDS: Array[String] = [             ## The names that the blinds can show, those of the white trains in the order of mf77.py and then those of ma51.py, as the stations are called in rails.bin.
	"Fort d'Aubervilliers", "Mairie d'Ivry", "Le Kremlin-Bicêtre", "Balard", "Créteil-Préfecture", "Basilique de Saint-Denis", "Gabriel Péri", "Châtillon-Montrouge",
	"Boulogne-Pont de Saint-Cloud", "Gare d'Orléans-Austerlitz"]

var focus := Vector3.ZERO
var hour := 12.0
var lines: Array[RailLine]
var clock := 0.0                          ## s. It never stops, and the trains go by it alone.
var trains: Array[Train]                  ## All there are,
var awake: Array[Train]                   ## and those of the lines that aren't asleep.
var sounds: TrainSounds
var ridden: Train                         ## The one the player is in (TrainRide). It stays in service, and is drawn in the tunnels too.
var ridden_car := 0
var tunnel: RailTunnel

var _all: Array[InstanceBatch]
var _is_awake: Array[bool]                ## Of each line.
var _materials: Array[ShaderMaterial]
var _night := -1.0
var _panes: Array[ShaderMaterial]
var _ends := INF                          ## The edge of the map that trains may not cross (z).
var _tick := 0


## What all trains of a kind are drawn with.
class Stock:
	var wheel := 0.5
	var sets: Array[Array]                ## The batches of each version, for one model after the other (TrainKind.MOTOR...).
	var shadow: Array[InstanceBatch]


## One slot of a line.
class Train:
	var line: RailLine
	var stock: Stock
	var slot := 0
	var number := 0
	var id := 0                           ## Of its first car, in the batches.
	var direction := 0
	var route := 0                        ## 1 if it goes to the other end of a line that parts (RailLine.fork),
	var ride: int:                        ## and both together: which of the rides of its line it is on.
		get:
			return direction + 2 * route
	var t := 0.0                          ## s since it set out from the loop before the first station of its direction. Negative while it stands in there.
	var s := 0.0                          ## Where its middle is along the line,
	var middle := Vector3.ZERO            ## and in the city.
	var speed := 0.0
	var piece := -1                       ## The open air it runs through, BELOW, or -1 where nobody sees it.
	var in_service := false
	var distance := INF
	var open := 0.0                       ## How far its doors are open, 0 to 1.
	var version: PackedInt32Array         ## Of each car: 0 near, 1 far, 2 tiny, 3 not there.
	var shaded: PackedInt32Array
	var places: Array[Transform3D]        ## Of its cars, for those of version 0,
	var placed := INF                     ## when `s` was this.
	var full := 1                         ## How many people are in it, 0 to 2 (Passengers.level),
	var trip := 0                         ## and which: another number after every tunnel.
	var loads := 0                        ## Of its cars, how many show them.
	var empty := 0                        ## A bit for each car without any: before the first station, and after the last but one, where Passengers has them at the doors.

	func _init() -> void:
		version.resize(CARS)
		version.fill(3)
		shaded.resize(CARS)
		places.resize(CARS)
		places.fill(Transform3D.IDENTITY)


## How many trains of a line are on their way at an hour, of all its slots. They stay equally far apart.
static func share(at: float) -> float:
	if at >= 1.25 and at < 5.5:
		return 0.0
	if (at >= 7.0 and at < 9.5) or (at >= 16.5 and at < 19.5):
		return 1.0
	return 0.5 if at >= 6.25 and at < 21.0 else 0.25


func _init() -> void:
	lines = City.paris.rails
	var id := 0
	for line in lines:
		for k in line.slots:
			var train := Train.new()
			train.line = line
			train.slot = k
			train.route = line.route_of(k)
			train.number = NUMBERS[line.name] + k
			train.id = id
			id += CARS
			trains.append(train)


func _ready() -> void:
	var kinds := {}
	for line in lines:
		if not kinds.has(line.train):
			kinds[line.train] = _stock(line.train)
	for train in trains:
		train.stock = kinds[train.line.train]
	wake_up()
	for train in awake:
		_look_up(train)
	sounds = TrainSounds.new()
	sounds.of = self
	sounds.name = "Sounds"
	add_child(sounds)
	tunnel = RailTunnel.new(self)
	add_child(tunnel)


func _stock(kind: String) -> Stock:
	var out := Stock.new()
	var sizes := TrainKind.of(kind)
	out.wheel = sizes.wheels.x
	var meshes := {}
	var scene := (load("res://assets/trains/%s.glb" % kind) as PackedScene).instantiate()
	for mi: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		meshes[String(mi.name)] = mi.mesh
	scene.free()
	var body := ShaderMaterial.new()
	body.shader = load("res://shaders/train.gdshader")
	body.set_shader_parameter("wheels", sizes.wheels)
	if kind == "mf77":
		body.set_shader_parameter("white", true)
		body.set_shader_parameter("livery", Vector3(0.195, 0.205, 0.560))      # Until 1991, from a slide of May 1982.
	if kind in ["mp59", "mp55"]:
		body.set_shader_parameter("belt", Vector4(1.99, 2.09, 3.11, 3.125))
	_materials.append(body)
	var glass := ShaderMaterial.new()
	glass.shader = load("res://shaders/train_glass.gdshader")
	_panes.append(glass)
	for m: ShaderMaterial in [body, glass]:
		m.set_shader_parameter("door", Vector2(sizes.door_way, sizes.door_out))
	if kind == "ma51":
		body.set_shader_parameter("belt", Vector4(1.916, 2.042, 3.12, 3.125))
		body.set_shader_parameter("cab", -5.62)
		body.set_shader_parameter("livery", Vector3(0.150, 0.300, 0.610))      # A royal blue, deeper than that of the others: a photo of 1993.
	for car: String in ["motor", "trailer", "inner"]:
		if not meshes.has(car):
			continue
		for part: String in ["", "_glass", "_far", "_tiny"]:
			(meshes[car + part] as ArrayMesh).surface_set_material(0, glass if part == "_glass" else body)
		var title := kind + " " + car
		out.sets.append([_batch(meshes[car], title + " near"), _batch(meshes[car + "_glass"], title + " glass")])
		out.sets.append([_batch(meshes[car + "_far"], title + " far")])
		out.sets.append([_batch(meshes[car + "_tiny"], title + " tiny")])
		out.sets.append([])
		var shadow := _batch(meshes[car + "_far"], title + " shadow")
		shadow.node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		out.shadow.append(shadow)
	return out


## Asks all lines at once whether somebody is near them. `trains` may have changed, too.
func wake_up() -> void:
	_is_awake.resize(lines.size())
	for i in lines.size():
		_is_awake[i] = _is_near(lines[i])
	_gather()


func _is_near(line: RailLine) -> bool:
	return tunnel != null and tunnel.line == line or ridden != null and ridden.line == line or line.distance_to(focus) < SEEN + 150.0


func _gather() -> void:
	awake.clear()
	for train in trains:
		if _is_awake[lines.find(train.line)]:
			awake.append(train)
		else:
			if train.piece >= 0:
				_hide(train)
			train.piece = -1
			train.distance = INF


## Each line in turn.
func _ask_one() -> void:
	if _tick % ASLEEP >= lines.size():
		return
	var i := _tick % ASLEEP
	var near := _is_near(lines[i])
	if near == _is_awake[i]:
		return
	if not near:
		# Whoever sits in one of its trains has to be gone first (Passengers).
		for train in awake:
			if train.line == lines[i] and train.loads > 0:
				return
	_is_awake[i] = near
	_gather()


## The player leaves the train they were in. In a tunnel nobody sees it any more.
func let_go() -> void:
	if ridden != null and ridden.piece < 0:
		_hide(ridden)
	ridden = null


## All trains go on by so many seconds at once.
func skip(seconds: float) -> void:
	wake_up()
	for train in awake:
		if train.piece >= 0 or train == ridden:
			_hide(train)
	clock += seconds
	if ridden != null:
		_look_up(ridden)
		tunnel.build_now(ridden.line, ridden.s)      # before the others look whether they are in it
	for train in awake:
		_look_up(train)
		if train.piece >= 0 and train.in_service or train == ridden:
			_draw(train)
	for b in _all:
		b.flush()


## Turns the clock so that a train is `t` seconds along a ride, and returns it. It is one that is in service at any hour. For tests and pictures.
func bring(line: RailLine, ride: int, t: float) -> Train:
	for train in trains:
		if train.line == line and train.route == ride / 2 and train.slot % 4 == 0:
			skip(t + line.begin(ride) - train.slot * line.whole / line.slots - clock)
			return train
	return null


## The train that comes next to a station, or stands there with its doors open: null if there is none, and then how many seconds from now it arrives.
func next_at(line: RailLine, station: int, direction: int) -> Array:
	if not line.serves(direction, station):
		return [null, INF]
	var whole := line.whole
	var piece := piece_at(line, line.station_at[station])
	var best: Train = null
	var soon := INF
	for train in trains:
		var ride := direction + 2 * train.route
		if train.line != line or not line.stops_at(ride, station):
			continue
		if not (train.in_service if train.piece == piece and train.direction == direction else _runs(train.slot, share(hour))):
			continue
		var t := fposmod(clock + train.slot * whole / line.slots - line.begin(ride), whole)
		var left := line.stop(ride, station).x - t
		if left < -(line.stay - CLOSES - 1.0):
			left += whole
		if left < soon:
			soon = left
			best = train
	return [best, soon]


func _batch(mesh: Mesh, title: String) -> InstanceBatch:
	var b := InstanceBatch.new(mesh, title.to_pascal_case(), false)
	add_child(b.node)
	_all.append(b)
	return b


## A material that shines like the walls of the cars.
func light(material: ShaderMaterial) -> void:
	_materials.append(material)
	material.set_shader_parameter("night", maxf(_night, 0.0))


func set_night(night: float) -> void:
	night = maxf(night, tunnel.dark)      # the lamps of a train look brighter in there
	if absf(night - _night) > 0.002:
		_night = night
		for m in _materials:
			m.set_shader_parameter("night", night)


## Whether the player's car is beyond the edge of the map, where a line comes from under the open sky (RailLine.edge).
func is_beyond() -> bool:
	return ridden != null and ridden.line.edge > 0.0 and TrainRide.place_of(ridden, ridden_car) < ridden.line.edge


## Trains end at the edge of the map (train.gdshader), but not the one that takes the player across it.
func _end_them() -> void:
	var at := INF
	for line in lines:
		if line.edge > 0.0 and _is_near(line) and (ridden == null or ridden.line != line or ridden.s - 0.5 * line.train_long > line.edge):
			at = roundf(line.at(line.edge, 0.0).z / City.CHUNK) * City.CHUNK
	if at != _ends:
		_ends = at
		for m: ShaderMaterial in _materials + _panes:
			m.set_shader_parameter("ends", minf(at, 1.0e9))


func _physics_process(delta: float) -> void:
	step(delta)


func step(delta: float) -> void:
	clock += delta
	_tick += 1
	_ask_one()
	var eye := sounds.camera
	var from := eye.global_position if eye != null else focus
	var ahead := -eye.global_basis.z if eye != null else Vector3.ZERO
	for i in awake.size():
		var train := awake[i]
		# Whoever is in a tunnel, behind the camera or too far away to be seen is asked eight times a second, one after the other.
		var every := 8
		if train.piece >= 0 and train.in_service and train.distance < SEEN + 100.0:
			every = 1 if train.distance < 500.0 else (2 if train.distance < 1000.0 else 4)
			if train.distance > 2.0 * SHADOWS and (train.middle - from).dot(ahead) < -45.0:
				every = 8
		if train == ridden:
			every = 1
		if (_tick + i) % every == 0:
			_look_up(train)
			if train.piece >= 0 and train.in_service or train == ridden:
				_draw(train)
	for b in _all:
		b.flush()
	_end_them()
	tunnel.step()
	sounds.ridden = ridden
	sounds.dark = tunnel.dark
	sounds.step(delta)


## Where the train is now.
func _look_up(train: Train) -> void:
	var line := train.line
	var t := fposmod(clock + train.slot * line.whole / line.slots, line.whole)
	var direction := 0 if t < line.begin(2 * train.route + 1) else 1
	if direction != train.direction and train == ridden and not (direction == 1 and line.has_ring()):
		_hide(train)                      # it goes back on the other track: nothing may be seen on its way there
	train.direction = direction
	var ride := train.ride
	t -= line.begin(ride)
	train.t = t if t < line.rides[ride] or line.turn_after(ride) == 0.0 else t - line.rides[ride] - line.turn_after(ride)
	var piece := -1
	if train.t >= 0.0:
		train.s = line.where(ride, train.t)
		piece = piece_at(line, train.s)
	if piece >= 0 or train == ridden:
		_empty(train)
	if piece == train.piece:
		return
	var there := train.piece >= 0
	if train != ridden and there and piece < 0:
		train.empty = 0
		if train.in_service:
			_hide(train)
	train.piece = piece
	if piece >= 0 and not there and train != ridden:
		train.in_service = _runs(train.slot, share(hour))
		train.distance = 0.0
		train.full = Passengers.level(hour)
		train.trip += 1


func _empty(train: Train) -> void:
	var line := train.line
	var ride := train.ride
	var first := line.firsts[ride]
	if first >= 0 and train.t < line.stop(ride, first).y + FILLS or train.t > line.last_but_one[ride] + FILLS:
		train.empty = ALL_CARS
	elif train.empty == ALL_CARS:
		train.empty = 1 << ridden_car if train == ridden else 0      # in the player's car there are only those who got in


## The piece in the open air that a train is in whose middle is there, BELOW, or -1.
func piece_at(line: RailLine, s: float) -> int:
	var piece := line.open_at(s)
	if piece < 0 and tunnel != null and tunnel.line == line:
		var half := 0.5 * line.train_long
		var below := tunnel.below_for(s)
		if below.y > below.x and s > below.x - half and s < below.y + half:
			return BELOW
	return piece


## From where to where a train may be seen: a stretch in the open air, with the tunnel around the player if that goes on from it.
func room_of(train: Train) -> Vector2:
	var line := train.line
	if train == ridden:
		return Vector2(-INF, INF)
	var there := tunnel != null and tunnel.line == line and tunnel.below.y > tunnel.below.x
	if train.piece == BELOW:
		if tunnel.line != line:
			return Vector2.ZERO               # it has just been let go: the train hears of that in its next tick
		var here := tunnel.below_for(train.s)
		if here != tunnel.below:
			return here                       # no tunnel of a ring or behind a fork goes on in the open air right beside it
	var out := tunnel.below if train.piece == BELOW else line.in_sight[train.piece]
	if there:
		for again in 2:
			if tunnel.below.x < out.y + 1.0 and tunnel.below.y > out.x - 1.0:
				out = Vector2(minf(out.x, tunnel.below.x), maxf(out.y, tunnel.below.y))
			for piece in line.in_sight:
				if piece.x < out.y + 1.0 and piece.y > out.x - 1.0:
					out = Vector2(minf(out.x, piece.x), maxf(out.y, piece.y))
	return out


static func _runs(slot: int, much: float) -> bool:
	return much > 0.0 and slot % roundi(1.0 / much) == 0


func _hide(train: Train) -> void:
	for c in train.line.cars:
		_show_car(train, c, 3, Transform3D.IDENTITY, Color(), false)


func _draw(train: Train) -> void:
	var line := train.line
	var way := 1.0 if train.direction == 0 else -1.0
	var strung := line.kind.strung.size() > 0
	var off := line.track(train.direction)
	var room := room_of(train)
	train.speed = line.speed(train.ride, train.t)
	train.middle = line.at(train.s, off)
	train.distance = train.middle.distance_to(focus)
	train.open = _doors(train) if train.distance < CLOSE else 0.0
	var turned := fmod(train.s / train.stock.wheel * way, TAU * 64.0)
	var on_right := line.side < 0.0
	# A car lies on the track with its two bogies. From further away the joints between the cars will do, which two of them share. In an articulated train both are the same.
	var close := train.distance < CLOSE
	var half := line.kind.bogie if close or strung else line.kind.pitch * 0.5
	var p := line.at(train.s + (line.middles[0] + half) * way, off)
	train.placed = train.s if close else INF
	for c in line.cars:
		var s := train.s + line.middles[c] * way
		if c > 0 and (c == 3 if strung else close):
			p = line.at(s + half * way, off)
		var q := line.at(s - half * way, off)
		if s < room.x - HALF or s > room.y + HALF:
			if train.version[c] != 3 or train.shaded[c] == 1:
				_show_car(train, c, 3, Transform3D.IDENTITY, Color(), false)
			p = q
			continue
		var turned_round := line.turned[c] == 1
		var f := (q - p if turned_round else p - q).normalized()
		var flat := sqrt(f.x * f.x + f.z * f.z)
		var rx := -f.z / flat
		var rz := f.x / flat
		var at := (p + q) * 0.5
		at.y += TREAD
		var d := at.distance_to(focus)
		var old := train.version[c]
		var version := 0
		if d > NEAR + (SPARE if old == 0 else 0.0):
			version = 1 if d < FAR + (SPARE if old == 1 else 0.0) else (2 if d < SEEN else 3)
		var shaded := d < SHADOWS
		var data := Color()
		if version != old or train.distance < CLOSE:
			var lamps := 1 if c == 0 else (2 if c == line.cars - 1 else 0)
			var right := on_right != turned_round
			data = Color(train.open if right else 0.0, 0.0 if right else train.open, lamps + (4 if c == line.cars / 2 else 0) + 8 * (train.number + 10000 * line.shown[train.ride]), -turned if turned_round else turned)
		if version == 0 and close:
			train.places[c] = Transform3D(Basis(Vector3(rx, 0.0, rz), Vector3(-rz * f.y, flat, rx * f.y), -f), at)
		if version != old or shaded != (train.shaded[c] == 1):
			_show_car(train, c, version, Transform3D(Basis(Vector3(rx, 0.0, rz), Vector3(-rz * f.y, flat, rx * f.y), -f), at), data, shaded)
		else:
			var kind := line.models[c]
			for b: InstanceBatch in train.stock.sets[kind * 4 + version]:
				b.move_car(train.id + c, rx, rz, -rz * f.y, flat, rx * f.y, f.x, f.y, f.z, at)
				if train.distance < CLOSE:
					b.set_custom(train.id + c, data, false)
			if shaded:
				train.stock.shadow[kind].move_car(train.id + c, rx, rz, -rz * f.y, flat, rx * f.y, f.x, f.y, f.z, at)
		p = q


## Where a car stands: its front is at -z, as in its model, and the last car looks back (RailLine.turned). The same as _draw works out for a train close by.
static func frame_of(train: Train, c: int) -> Transform3D:
	var way := 1.0 if train.direction == 0 else -1.0
	var off := train.line.track(train.direction)
	var kind := train.line.kind
	var s := train.s + train.line.middles[c] * way
	var p := train.line.at(s + kind.bogie * way, off)
	var q := train.line.at(s - kind.bogie * way, off)
	var f := (q - p if train.line.turned[c] == 1 else p - q).normalized()
	var flat := sqrt(f.x * f.x + f.z * f.z)
	var rx := -f.z / flat
	var rz := f.x / flat
	return Transform3D(Basis(Vector3(rx, 0.0, rz), Vector3(-rz * f.y, flat, rx * f.y), -f), (p + q) * 0.5 + Vector3.UP * TREAD)


## The side of a car that its doors open on, seen from inside: 1 for its right.
static func door_side(train: Train, c: int) -> float:
	return 1.0 if (train.line.side < 0.0) != (train.line.turned[c] == 1) else -1.0


func _doors(train: Train) -> float:
	var station := train.line.next_station(train.ride, train.t)
	if station < 0 or train.line.station_open[station] == 0:
		return 0.0                        # it is shut
	var stop := train.line.stop(train.ride, station)
	return smoothstep(0.0, 1.0, minf(train.t - stop.x - OPENS, stop.y - CLOSES + DOOR_TIME - train.t) / DOOR_TIME)


func _show_car(train: Train, c: int, version: int, place: Transform3D, data: Color, shaded: bool) -> void:
	var kind := train.line.models[c]
	var id := train.id + c
	var old := train.version[c]
	if version != old:
		for b: InstanceBatch in train.stock.sets[kind * 4 + old]:
			b.remove(id)
		for b: InstanceBatch in train.stock.sets[kind * 4 + version]:
			b.add(id, place, data)
		train.version[c] = version
	else:
		for b: InstanceBatch in train.stock.sets[kind * 4 + version]:
			b.move_with_data(id, place, data)
	if shaded != (train.shaded[c] == 1):
		train.shaded[c] = 1 if shaded else 0
		if shaded:
			train.stock.shadow[kind].add(id, place, data)
		else:
			train.stock.shadow[kind].remove(id)
	elif shaded:
		train.stock.shadow[kind].move(id, place)
