class_name Passengers
extends Node3D
## The people who take the métro. They exist around the player only, and cost nothing elsewhere.
##
## - In the cars that pass by, all of them are one mesh per car (Load): nine such meshes for each way to fill a car (TrainKind.layout) are shared by all trains, and put together on a worker thread at the start.
## - The car the player is in, or stands beside, has the same people one by one: they move, the nearest have a skeleton, and before a station some get up and go to the door.
## - At the stations nearby they come up the stairs, wait, get in, get out and go down to the street, where the crowd (PedestrianManager) takes them over.
##
## Those who stand and walk are drawn like the crowd (CrowdView.twin), those who sit like the guests of a cafe, with the same meshes and out of the same store of skeletons.
## Nobody ever stands in the player's way for good: they have no bodies, and step aside.

const MOST := 80                          ## People who stand or walk, at most.
const SKELETONS := 10                     ## Of these.
const SITTING := 8                        ## Skeletons of those who sit, at most.
const IN_ALL := 14                        ## Of both.
const IN_THE_STREET := 4                  ## So many are left for the crowd in the street, at least. It has all of CrowdView.SKELETONS otherwise.
const NEAR := 11.0                        ## They have one up to here (m).
const LOOKED_AT := 7.0                    ## A car that stands, or crawls, this close to the player has its people one by one.
const STATION := 120.0                    ## A platform further away than this is empty (m).
const KINDS := 3                          ## Loads for each of the three hours (late, by day, rush hour).
const SEATED := [6, 13, 20]               ## In a car, by the hour, on its 22 to 28 seats,
const UPRIGHT := [0, 2, 6]                ## and standing at the side without doors.
const STANDS := 16                        ## See stand_of. A car with three doors has only 12 of them.
const INSIDE := 1.11                      ## The walls of a car (m).
const PACE := 1.25                        ## m/s, and up to 0.35 more.
const ABOARD_PACE := 0.9
const OPEN := 0.85                        ## The doors are open enough to walk through.
const SHY := 0.55                         ## They make room for the player from here on (m).
const AT_THE_FIRST := 1.8                 ## So many times as many people as elsewhere wait at the first station,
const AT_THE_LAST := 4.0                  ## and stand at the doors before the last.
const GETS_READY := 9.0                   ## So long before a station they get up (s).
const COMES_OUT := 14.0                   ## So long before a train arrives, those who will get out of it are there (s).
const EVERY := 3                          ## They look where they go in every third tick only, and walk straight on in between.
const BEND := 0.15                        ## So far at most they walk beside the bend of a platform (m).
const FAR := 26.0                         ## From here on in every ninth, and they mind nobody.
const STREET := 6.0                       ## The next footpath may be this far from the door of Passy (m).
const LENS := 0.75                        ## Whoever is closer than this to the camera is not drawn, or a head fills the picture over the player's shoulder (m),
const EYE := 0.3                          ## and than this if it looks out of the player's own eyes.
const CORRIDOR := 25.0                    ## Nobody walks through corridors further from the player than this (m): they begin and end where nobody sees it.

enum { AWAY, GOES, WAITS, GETS_IN, ABOARD, MOVES, GETS_OUT, LINGERS }


## Who is in a car: shared by many.
class Load:
	var kind: TrainKind
	var out := 1.0                        ## The side its doors open on.
	var seats := PackedInt32Array()       ## Their number for seat_of(); from 100 on they stand, see stand_of().
	var looks := PackedInt32Array()
	var clips := PackedInt32Array()       ## Of CafeGuests.CLIPS.
	var dyes: Array[PackedVector3Array] = []
	var arrays: Array = []
	var batch: InstanceBatch


## One who stands or walks.
class Someone:
	var n := 0                            ## In `view`.
	var state := AWAY
	var side: Platform
	var up: Up                            ## The way they take between platform and street.
	var pos := Vector3.ZERO
	var yaw := 0.0
	var goal_yaw := 0.0
	var pace := 1.3
	var path := PackedVector3Array()      ## In the city, or in the car's axes for MOVES.
	var leg := 0
	var delay := 0.0
	var off := 0.0                        ## They walk so far to the right of the path,
	var shift := 0.0                      ## and at the moment so much more, around somebody,
	var wanted := 0.0                     ## and in a moment so much.
	var train: Trains.Train
	var car := 0
	var at := Vector3.ZERO                ## In the car's axes.
	var turn := 0.0                       ## The same.
	var place := -1                       ## See stand_of.
	var seat := -1                        ## The one they go to.
	var gets_off := -1                    ## At this station.
	var outside := 0                      ## The first point of their path on the platform.
	var of_load := false                  ## They came with the car: gone when nobody looks at it any more.
	var moving := false
	var far := false                      ## Further than FAR from the camera.
	var step := Vector3.ZERO              ## So they go on (m/s), see EVERY,
	var heads := 0.0                      ## and there.


## One who sits, in the car that is looked at or on a bench.
class Sitter:
	var id := 0
	var look := 0
	var clip := 0
	var phase := 0.0
	var seat := -1                        ## In the car, see seat_of.
	var bench := -1
	var side: Platform                        ## Of the bench.
	var feet := Transform3D.IDENTITY      ## Where a Person who sits there has their origin: in the car's axes or in the city.
	var slide := Vector3.ZERO             ## While they sit down they are so far from it.
	var person: Person


## The way from the street to the near end of a platform.
class Up:
	var points := PackedVector3Array()
	var street := 0                       ## So many of them lie before the foot of the stairs.
	var node := -1                        ## It begins at this point of ParisRoads.walk,
	var fades := false                    ## or nowhere: people come and go along its first half, where nobody sees it.


## A platform.
class Platform:
	var line: RailLine
	var station := 0
	var direction := 0
	var middle := Vector3.ZERO
	var below := false                    ## Under the ground (UnderStation).
	var ups: Array[Up] = []               ## The ways from the street: more than one where there are several stairs in it.
	var doors: Array[Transform3D] = []    ## Of the train that stands there, all of its cars in turn: the edge of the platform before each door, looking at the train.
	var benches: Array[Transform3D] = []  ## Where the hips are, looking at the track.
	var taken := {}                       ## Bench -> Sitter.
	var timer := 0.0
	var train: Trains.Train               ## The one that comes or stands there,
	var soon := INF                       ## and when it does (s).
	var ready := false                    ## Those who get out here are at the doors,
	var called := false                   ## and are on their way out, the others in.
	var filled := false
	var starts := false                   ## The first station of its direction: trains come in empty.
	var ends := false                     ## The last one: everybody gets out.


var trains: Trains
var peds: PedestrianManager
var guests: CafeGuests
var ride: TrainRide
var player: Player
var camera: Camera3D
var view: CrowdView
var sides: Array[Platform] = []
var last_ms := 0.0
var looked_at: Trains.Train               ## See LOOKED_AT.
var looked_car := -1

static var _backs := PackedFloat32Array() ## See back_of.

var _all: Array[Someone] = []
var _loads: Array[Load] = []
var _nobody := Load.new()
var _shown := {}                          ## Number of a car -> the load that is drawn in it.
var _sitters: Array[Sitter] = []
var _sit: Array[InstanceBatch] = []
var _ready_loads := 0                     ## So many of the loads have their mesh,
var _asked_loads := 0                     ## and so many are ready or being made. Those of the white trains are made once somebody comes near one.
var _task := -1
var _tick := 0
var _by_car := false                      ## The player drives through the tunnels.
var _unseen: Array[Person] = []           ## See LENS.
var _next_id := 0
var _rng := RandomNumberGenerator.new()
var _state := PackedByteArray()           ## For CrowdView: who may have a skeleton,
var _pos := PackedVector3Array()          ## where they are,
var _stride := PackedInt32Array()         ## and that all of them move in every tick.
var _near := PackedInt32Array()
var _ray := PhysicsRayQueryParameters3D.new()
var _material: ShaderMaterial
var _frames: Array[Transform3D] = []      ## Of the cars that were asked for in this tick,
var _framed := PackedInt32Array()         ## and in which one that was.


func _init(of: Trains, crowd: PedestrianManager, seated: CafeGuests) -> void:
	trains = of
	peds = crowd
	guests = seated
	name = "Passengers"
	process_physics_priority = 11         # after the player's ride
	process_priority = 1                  # and after the camera


func _ready() -> void:
	_rng.randomize()
	_ray.collision_mask = Layers.WORLD
	view = CrowdView.twin(peds.view(), SKELETONS)
	view.name = "MetroCrowd"
	add_child(view)
	view.resize(MOST)
	_state.resize(MOST)
	_pos.resize(MOST)
	_stride.resize(MOST)
	_stride.fill(1)
	_frames.resize(trains.trains.size() * Trains.CARS)
	_framed.resize(_frames.size())
	_framed.fill(-1)
	for i in MOST:
		var s := Someone.new()
		s.n = i
		_all.append(s)
	for m in guests.models():
		var b := InstanceBatch.new(m.close.mm.mesh, "MetroSeats%d" % _sit.size(), false, 16)
		add_child(b.node)
		_sit.append(b)
	_material = ShaderMaterial.new()
	_material.shader = load("res://shaders/passenger.gdshader")
	trains.light(_material)
	_choose_loads()
	_ask_loads(KINDS * 3)


func _exit_tree() -> void:
	if _task >= 0:
		WorkerThreadPool.wait_for_task_completion(_task)
		_task = -1


## 0 late, 1 by day, 2 in the rush hour.
static func level(hour: float) -> int:
	var much := Trains.share(hour)
	return 2 if much > 0.9 else (1 if much > 0.4 else 0)


# --- Places in a car -----------------------------------------------------------------------------

## How far behind the origin of a Person who sits the back of their jacket is (m). `who`: Person.PEOPLE.
static func back_of(who: int) -> float:
	return _backs[who] if _backs.size() > who and who >= 0 else 0.36


## A seat of a car (TrainKind.seats): where a Person who sits there has their origin, as in TrainRide.
static func seat_of(kind: TrainKind, k: int, who := -1) -> Transform3D:
	var back := kind.seats[k]
	return Transform3D(back.basis, back.origin - back.basis.z * back_of(who) + Vector3.UP * (TrainRide.FLOOR + TrainRide.SEAT_UP))


## Where one stands: four places at each of the doors, `out` is the side that the doors open on. The first two are across from the door: whoever came with the car stands there. The last two
## are beside it, for those who get in or out.
static func stand_of(kind: TrainKind, k: int, out: float) -> Vector3:
	var door := kind.doors[k / 4]
	match k % 4:
		0:
			return Vector3(-out * 0.86, TrainRide.FLOOR, door - 0.70)
		1:
			return Vector3(-out * 0.82, TrainRide.FLOOR, door + 0.76)
		2:
			return Vector3(out * 0.82, TrainRide.FLOOR, door - 0.88)
	return Vector3(out * 0.78, TrainRide.FLOOR, door + 0.88)


## Which load a car has.
func load_of(train: Trains.Train, car: int) -> Load:
	if train.empty >> car & 1:
		return _nobody
	return _loads[(train.line.kind.layout(car, train.line.cars) * 3 + train.full) * KINDS + (train.slot * 7 + train.trip * 5 + car * 2) % KINDS]


## The last car is the first one turned round, and so are the people in it, unless that kind of train has loads of its own for it.
static func _turned(train: Trains.Train, car: int) -> Transform3D:
	return Transform3D(Basis(Vector3.UP, PI), Vector3.ZERO) if train.line.turned[car] == 1 and train.line.kind.layout(car, train.line.cars) == 0 else Transform3D.IDENTITY


## Whether somebody sits where the player would like to, in a car's axes.
func is_taken(train: Trains.Train, car: int, seat: Vector3) -> bool:
	if train == looked_at and car == looked_car:
		for q in _sitters:
			if q.seat >= 0 and Vector2(q.feet.origin.x - seat.x, q.feet.origin.z - seat.z).length() < 0.15:
				return true
		for s in _all:
			if s.state == MOVES and s.seat >= 0:
				var o := _turned(train, car) * seat_of(train.line.kind, s.seat).origin
				if Vector2(o.x - seat.x, o.z - seat.z).length() < 0.15:
					return true
		return false
	for k in load_of(train, car).seats:
		if k < 100:
			var o := _turned(train, car) * seat_of(train.line.kind, k).origin
			if Vector2(o.x - seat.x, o.z - seat.z).length() < 0.15:
				return true
	return false


## Trains.frame_of, worked out once per tick at most.
func _frame(train: Trains.Train, car: int) -> Transform3D:
	if train.placed == train.s and train.version[car] == 0:
		return train.places[car]
	var id := train.id + car
	if _framed[id] != _tick:
		_framed[id] = _tick
		_frames[id] = Trains.frame_of(train, car)
	return _frames[id]


# --- The people in the other cars ----------------------------------------------------------------

func _choose_loads() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 6
	for way in TrainKind.LAYOUTS:
		var kind := TrainKind.kind_of(way)
		var stands: Array[int] = []
		for d in kind.doors.size():
			stands.append_array([d * 4, d * 4 + 1])
		for much in 3:
			for k in KINDS:
				_loads.append(_choose_load(rng, kind, way, much, stands))


func _choose_load(rng: RandomNumberGenerator, kind: TrainKind, way: int, much: int, stands: Array[int]) -> Load:
	var l := Load.new()
	l.kind = kind
	l.out = TrainKind.side_of(way)
	var free := range(kind.seats_in(way))
	for n in mini(SEATED[much] + rng.randi_range(-1, 1), free.size() - 2):
		l.seats.append(free.pop_at(rng.randi() % free.size()))
	free = stands.duplicate()
	for n in mini(UPRIGHT[much], free.size()):
		l.seats.append(100 + free.pop_at(rng.randi() % free.size()))
	for n in l.seats.size():
		var look := PeopleDistribution.pick_from("middle", rng.randf())
		for again in 6:
			if not look in l.looks:
				break
			look = PeopleDistribution.pick_from("middle", rng.randf())
		l.looks.append(look)
		l.clips.append(1 if rng.randf() < 0.3 else 0)
		l.dyes.append(Wardrobe.dyes(look))
	return l


## How somebody who came with a car stands there, looking roughly along it.
static func _stance(n: int) -> float:
	return [0.7, 2.4, -0.5, 3.6, 1.6, -1.2][n % 6]


func _ask_loads(count: int) -> void:
	_task = WorkerThreadPool.add_task(_build_loads.bind(_loads.slice(_asked_loads, count)), false, "people in the trains")
	_asked_loads = count


## On a worker thread.
func _build_loads(some: Array[Load]) -> void:
	var bent := {}
	if _backs.is_empty():
		var backs := PackedFloat32Array()
		for who in guests.models().size():
			bent[who * 4] = guests.models()[who].still(0)
			var back := 0.0
			for p: Vector3 in bent[who * 4][0]:
				if p.y > 0.45 and p.y < 1.0:      # as high as the back of a bench
					back = maxf(back, p.z)
			backs.append(back + guests.models()[who].hips.z)
		_backs = backs
	for l in some:
		var parts: Array = []
		var places: Array[Transform3D] = []
		var count := 0
		var corners := 0
		for n in l.seats.size():
			var who := Wardrobe.model_of(l.looks[n])
			var pose := 3 if l.seats[n] >= 100 else (0 if l.clips[n] == 0 else 1 + n % 2)
			var key := who * 4 + pose
			if not bent.has(key):
				bent[key] = guests.models()[who].still(pose)
			parts.append(bent[key])
			count += (bent[key][0] as PackedVector3Array).size()
			corners += (bent[key][3] as PackedInt32Array).size()
			if pose == 3:
				places.append(Transform3D(Basis(Vector3.UP, _stance(n)), stand_of(l.kind, l.seats[n] - 100, l.out)))
			else:
				places.append(seat_of(l.kind, l.seats[n], who).translated_local(guests.models()[who].hips))
		var v := PackedVector3Array()
		var normals := PackedVector3Array()
		var c := PackedColorArray()
		var index := PackedInt32Array()
		v.resize(count)
		normals.resize(count)
		c.resize(count)
		index.resize(corners)
		var i := 0
		var j := 0
		for n in parts.size():
			var pv: PackedVector3Array = parts[n][0]
			var pn: PackedVector3Array = parts[n][1]
			var pc: PackedColorArray = parts[n][2]
			var pi: PackedInt32Array = parts[n][3]
			var place := places[n]
			var dyes := l.dyes[n]
			var first := i
			for k in pv.size():
				var at := place * pv[k]
				at.x = clampf(at.x, -INSIDE, INSIDE)      # shoulders and elbows beside the window
				v[i] = at
				normals[i] = place.basis * pn[k]
				c[i] = _dyed(pc[k], dyes)
				i += 1
			for k in pi:
				index[j] = first + k
				j += 1
		var arrays: Array = []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = v
		arrays[Mesh.ARRAY_NORMAL] = normals
		arrays[Mesh.ARRAY_COLOR] = c
		arrays[Mesh.ARRAY_INDEX] = index
		l.arrays = arrays


## As in person_dye.gdshaderinc. The root of it, because dark cloth has too few shades otherwise: passenger.gdshader squares it.
static func _dyed(c: Color, dyes: PackedVector3Array) -> Color:
	var zone := int(c.a * 4.0 + 0.5)
	var by := Vector3.ONE
	if zone == 1:
		by = dyes[3]
	elif zone == 2:
		by = dyes[2] * 2.0
	elif zone == 3:
		by = dyes[1] * 2.0
	elif zone == 4:
		by = dyes[0] * 2.0
	return Color(sqrt(minf(c.r * by.x * 0.55, 1.0)), sqrt(minf(c.g * by.y * 0.55, 1.0)), sqrt(minf(c.b * by.z * 0.55, 1.0)))


## Once the worker is through: one mesh in a tick.
func _take_loads() -> void:
	if _task >= 0:
		if not WorkerThreadPool.is_task_completed(_task):
			return
		WorkerThreadPool.wait_for_task_completion(_task)
		_task = -1
	var l := _loads[_ready_loads]
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, l.arrays, [], {}, Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES)
	mesh.surface_set_material(0, _material)
	l.arrays = []
	l.batch = InstanceBatch.new(mesh, "Load%d" % _ready_loads, false, 8)
	add_child(l.batch.node)
	_ready_loads += 1


func _show_loads() -> void:
	if _ready_loads < _asked_loads:
		_take_loads()
	for train in trains.awake:
		if _task < 0 and _ready_loads == _asked_loads and _asked_loads < (train.line.kind.last_layout() + 1) * 3 * KINDS:
			_ask_loads((train.line.kind.last_layout() + 1) * 3 * KINDS)
		var there := train.distance < Trains.NEAR + 50.0 and (train.piece >= 0 and train.in_service or train == trains.ridden)
		if not there and train.loads == 0:
			continue
		for car in train.line.cars:
			var id := train.id + car
			var was: Load = _shown.get(id)
			var now: Load = load_of(train, car) if there and train.version[car] == 0 and not (train == looked_at and car == looked_car) else null
			if now != null and now.batch == null:
				now = null                    # nobody, or not ready yet
			if was != now:
				if was != null:
					_hide_load(train, id)
				if now != null:
					now.batch.add(id, _frame(train, car) * _turned(train, car), Color())
					_shown[id] = now
					train.loads += 1
			elif now != null and train.speed > 0.0:
				now.batch.move(id, _frame(train, car) * _turned(train, car))
	for n in _ready_loads:
		_loads[n].batch.flush()


func _hide_load(train: Trains.Train, id: int) -> void:
	if _shown.has(id):
		(_shown[id] as Load).batch.remove(id)
		_shown.erase(id)
		train.loads -= 1


# --- In every tick -------------------------------------------------------------------------------

func _process(_delta: float) -> void:
	if camera != null and camera.is_inside_tree() and player != null:
		clear_lens(camera.global_position)


## The people nearest to the camera all have a skeleton (_give_skeletons), so it is enough to look at those.
func clear_lens(eye: Vector3) -> void:
	var limit := LENS
	if player.visual.is_inside_tree():                # not while the player sits in a car
		var of_player := player.visual.get_global_transform_interpolated().origin
		if Vector2(eye.x - of_player.x, eye.z - of_player.z).length() < 0.5:
			limit = EYE
	for i in range(_unseen.size() - 1, -1, -1):
		if not _is_at(_unseen[i], eye, limit + 0.1, 1.75):
			_unseen[i].show_body(true)
			_unseen.remove_at(i)
	for p: Person in view.near():
		_hide_at(p, eye, limit, 1.75)
	for q in _sitters:
		if q.person != null:
			_hide_at(q.person, eye, limit, 1.35)


func _hide_at(p: Person, eye: Vector3, limit: float, tall: float) -> void:
	if _is_at(p, eye, limit, tall) and not p in _unseen:
		p.show_body(false)
		_unseen.append(p)


static func _is_at(p: Person, eye: Vector3, limit: float, tall: float) -> bool:
	if not p.is_visible_in_tree():
		return false
	var off := eye - p.get_global_transform_interpolated().origin
	return Vector3(off.x, maxf(off.y - tall, 0.0), off.z).length_squared() < limit * limit


func _physics_process(delta: float) -> void:
	step(delta)


func step(delta: float) -> void:
	if player == null:
		return
	if not _goes_on():
		if _by_car:
			_by_car = false
			_leave_all()
		return
	_by_car = not player.is_inside_tree() and trains.ridden == null
	var began := Time.get_ticks_usec()
	_tick += 1
	_show_loads()
	if _tick % 12 == 0:
		_look_at_car()
	if _tick % 40 == 1:
		look_around()
	for i in sides.size():
		if (_tick + i * 3) % 12 == 0:
			_mind(sides[i], delta * 12.0)
	var from := here()
	for s in _all:
		if s.state != AWAY:
			_go_on(s, delta, from)
	if _tick % 10 == 0:
		_give_skeletons()
	_show_sitters(delta)
	view.flush()
	for b in _sit:
		b.flush()
	last_ms = (Time.get_ticks_usec() - began) * 0.001


## In a car nothing goes on here until the player gets out, unless they drive through a tunnel (RailTunnel).
func _goes_on() -> bool:
	return player.is_inside_tree() or trains.ridden != null or trains.tunnel.inside and trains.tunnel.car != null


## Where the player is, on foot or in a car.
func here() -> Vector3:
	return player.global_position if player.is_inside_tree() or trains.tunnel.car == null else trains.tunnel.car.global_position


## The player has driven out of the tunnels again: nobody sees the people down there any more, and the crowd in the street gets its skeletons back.
func _leave_all() -> void:
	_look_away()
	while not sides.is_empty():
		_close(sides[-1])
	for s in _all:
		if s.state != AWAY:
			_drop(s)
	view.flush()
	for b in _sit:
		b.flush()
	peds.view().allow(CrowdView.SKELETONS)


## How many there are around the player: standing and walking, sitting one by one, and cars with the others.
func count() -> Vector3i:
	var out := Vector3i(0, _sitters.size(), _shown.size())
	for s in _all:
		if s.state != AWAY:
			out.x += 1
	return out


## The player has come here at once: nobody was here a moment ago, and everybody is where they would be.
func settle() -> void:
	if not _goes_on():
		return
	_tick += 1
	_look_at_car()
	look_around()
	for side in sides:
		_mind(side, 0.0)
	_give_skeletons()


## All trains have gone on at once (Trains.skip): nobody is where they were, except those in the player's car.
func skipped() -> void:
	_tick += 1
	for train in trains.awake:
		for car in train.line.cars:
			_hide_load(train, train.id + car)
	for s in _all:
		if s.state in [ABOARD, MOVES] and s.train == trains.ridden and s.car == trains.ridden_car and trains.ridden != null:
			_carry(s)
			view.snap(s.n)
			if view.is_near(s.n):
				view.person_of(s.n).reset_physics_interpolation()
		elif s.state != AWAY:
			_drop(s)
	while not sides.is_empty():
		_close(sides[-1])
	if looked_at != trains.ridden or looked_car != trains.ridden_car:
		_look_away()
	_show_sitters(0.0, true)
	settle()


## The train of the player goes back from its last station: its cars count from the other end now, and others have got in.
func turn_round() -> void:
	_look_away()
	for s in _all:
		if s.state != AWAY and s.train == trains.ridden and s.train != null:
			_drop(s)
	trains.ridden.trip += 1
	trains.ridden.empty = Trains.ALL_CARS
	_tick += 1
	_look_at_car()


## The platforms near the player.
func look_around() -> void:
	var from := here() if trains.ridden == null else trains.ridden.middle
	for i in range(sides.size() - 1, -1, -1):
		if sides[i].middle.distance_to(from) > STATION + 25.0 or sides[i].below and not _is_built(sides[i].line, sides[i].station) and not _is_watched(sides[i]):
			_close(sides[i])
	for line in trains.lines:
		for k in line.stations.size():
			if line.station_open[k] == 0 or line.at(line.station_at[k], 0.0).distance_to(from) > STATION or line.station_open[k] == 2 and not _is_built(line, k):
				continue
			for direction in 2:
				if not line.serves(direction, k):
					continue
				var there := false
				for s in sides:
					there = there or (s.line == line and s.station == k and s.direction == direction)
				if not there:
					sides.append(_open(line, k, direction))
	var room := Vector3(STATION + 60.0, 60.0, STATION + 60.0)
	view.bounds(AABB(from - room, room * 2.0), from)


# --- A platform ----------------------------------------------------------------------------------

func _open(line: RailLine, station: int, direction: int) -> Platform:
	var side := Platform.new()
	side.line = line
	side.station = station
	side.direction = direction
	side.middle = line.at(line.station_at[station], line.track(direction) * 3.0)
	side.below = line.station_open[station] == 2
	side.starts = line.is_last(1 - direction, station)
	side.ends = line.is_last(direction, station)
	var z := signf(line.track(direction))
	for k in UnderStation.layout(line, station).host().doors.size() if side.below else 1:
		side.ups.append(_way(line, station, z, k))
	var train := Trains.Train.new()
	train.line = line
	train.direction = direction
	train.s = line.station_at[station]
	for c in line.cars:
		var f := Trains.frame_of(train, c)
		var out := Trains.door_side(train, c)
		var towards := -f.basis.x * out
		var facing := Basis(Vector3.UP, atan2(-towards.x, -towards.z))
		for d in line.kind.doors:
			side.doors.append(Transform3D(facing, f * Vector3(out * TrainRide.OUT, TrainRide.PLATFORM, d)))
	if side.below or RailStation.has(line, station):
		var p := UnderStation.pen(line, station, Vector3.ZERO) if side.below else RailStation.pen(line, station, Vector3.ZERO)
		for q in UnderStation.seats(line, station) if side.below else RailStation.seats(line, station):
			if signf(q.y) == z:
				var at := p.at(q.x, RailStation.LEVEL, q.y)
				var look := p.at(q.x, RailStation.LEVEL, 0.0) - at
				side.benches.append(Transform3D(Basis(Vector3.UP, atan2(-look.x, -look.z)), at))
	return side


## The way up to the street, by one of its stairs.
func _way(line: RailLine, station: int, z: float, stairs: int) -> Up:
	var out := Up.new()
	var below := line.station_open[station] == 2
	out.points = UnderStation.street(line, station, stairs) if below else RailStation.street(line, station, z)
	out.street = out.points.size()
	out.points.append_array(UnderStation.way_up(line, station, z, stairs) if below else RailStation.way_up(line, station, z))
	for k in out.street + 1:
		var y := City.ground_height(out.points[k].x, out.points[k].z)
		if k < out.street or absf(y - out.points[k].y) < 0.8:
			out.points[k].y = y
	if below:
		out.node = City.paris.roads.walk_node(out.points[0], 0.5) if out.street > 0 else -1
		out.fades = out.node < 0
	elif RailStation.has(line, station):
		out.node = City.paris.roads.walk_node(out.points[0], 3.0) if RailStation.to_street(line, station, z)[0] else -1
		out.fades = out.node < 0
	return out


## Whether a station below the ground is there at the moment: RailTunnel has it built around the player only.
func _is_built(line: RailLine, station: int) -> bool:
	var t := trains.tunnel
	return t.line == line and t.under != null and t.under.station == station or t.has(line, station)


## Whether the player sees somebody who is on their way between this platform and the street.
func _is_watched(side: Platform) -> bool:
	for s in _all:
		if s.side == side and (s.state == GOES or s.state == GETS_OUT or s.state == LINGERS) and _is_seen(s.pos):
			return true
	return false


## Where somebody appears who comes from the street: there, or as far along the corridors as nobody can see it.
func _begin(side: Platform, up: Up) -> int:
	var k := _rng.randi() % (up.street / 2 + 1) if up.fades else 0
	if side.below:
		while k < up.points.size() - 2 and _is_far(up.points[k], up.points[k + 1]):
			k += 1
	return k


## Whether the player is far away from a piece of a corridor and sees nobody at its end.
func _is_far(a: Vector3, b: Vector3) -> bool:
	var from := here()
	return Geometry3D.get_closest_point_to_segment(from, a, b).distance_to(from) > CORRIDOR and not _is_seen(b)


func _close(side: Platform) -> void:
	for s in _all:
		if s.side == side and s.state != AWAY and s.state != ABOARD and s.state != MOVES:
			_drop(s)
	for i in range(_sitters.size() - 1, -1, -1):
		if _sitters[i].side == side:
			_remove_sitter(i)
	sides.erase(side)


## Lets people come, get in and get out.
func _mind(side: Platform, delta: float) -> void:
	var next := trains.next_at(side.line, side.station, side.direction)
	if next[0] != side.train:
		side.train = next[0]
		side.called = false
		side.ready = false
	side.soon = next[1]
	var much := Trains.share(trains.hour)
	if side.train == null or much == 0.0:
		return                            # those who are still there leave with the last train, or when the platform is closed
	var gap := side.line.whole / side.line.slots / much
	var wanted := (3.0 + 9.0 * much) * (AT_THE_FIRST if side.starts else 1.0)
	if side.ends:
		pass                              # nobody waits here
	elif not side.filled:
		side.filled = true
		side.timer = gap / wanted * _rng.randf()
		for n in roundi(wanted * clampf(1.0 - side.soon / gap, 0.0, 1.0)):
			_wait_there(side)
	side.timer -= delta
	if side.timer <= 0.0 and not side.ends:
		side.timer = gap / wanted * _rng.randf_range(0.5, 1.5) if _comes_up(side) else 1.0
	if not side.ready and side.soon < COMES_OUT and side.soon > 0.5 and not side.starts:
		_get_ready(side, wanted * (AT_THE_LAST if side.ends else 1.0))
	if side.soon <= 0.0 and side.train.open > OPEN and side.train.direction == side.direction and not side.called:
		side.called = true
		_change(side)


## The doors are open.
func _change(side: Platform) -> void:
	if side.ends and side.train == looked_at:
		for i in range(_sitters.size() - 1, -1, -1):
			if _sitters[i].seat >= 0:     # who found no room at the doors
				var s := _rise(_sitters[i])
				if s == null:
					break
				s.gets_off = side.station
	for s in _all:
		if s.state in [ABOARD, MOVES] and s.train == side.train and (s.gets_off == side.station or side.ends):
			_get_out(s, side)
	for i in range(_sitters.size() - 1, -1, -1):
		var q := _sitters[i]
		# Whoever sits near the player stays there and waits for the next one: getting up from a bench would show.
		if q.side == side and q.feet.origin.distance_to(here()) > 12.0:
			var s := _new(q.look)
			if s != null:
				s.side = side
				s.state = WAITS
				s.pos = q.feet.origin - q.feet.basis.z * 0.2
				s.yaw = q.feet.basis.get_euler().y
				s.goal_yaw = s.yaw
			_remove_sitter(i)
	var taken := PackedByteArray()        # the places to stand in the train
	taken.resize(Trains.CARS * STANDS)
	for s in _all:
		if s.train == side.train and s.place >= 0 and s.state in [ABOARD, MOVES, GETS_IN]:
			taken[s.car * STANDS + s.place] = 1
	for s in _all:
		if s.state == WAITS and s.side == side:
			_get_in(s, taken)


## Somebody for whom there is a number, or null.
func _new(look := -1) -> Someone:
	for s in _all:
		if s.state == AWAY:
			s.state = WAITS
			view.dress(s.n, look if look >= 0 else _somebody())
			s.side = null
			s.up = null
			s.train = null
			s.place = -1
			s.seat = -1
			s.gets_off = -1
			s.of_load = false
			s.pace = PACE + _rng.randf() * 0.35
			s.off = 0.0
			s.shift = 0.0
			s.wanted = 0.0
			s.delay = 0.0
			s.path.clear()
			s.step = Vector3.ZERO         # or they drift on as whoever had this place before
			s.far = false
			s.moving = false
			_state[s.n] = PedestrianManager.WALKING
			view.stand_still(s.n)
			return s
	return null


## A look that nobody here has, if possible.
func _somebody() -> int:
	var at := here()
	var look := 0
	for again in 5:
		look = PeopleDistribution.pick(at.x, at.z, _rng.randf(), _rng.randf())
		var twin := false
		for t in _all:
			twin = twin or (t.state != AWAY and view.look_of(t.n) == look)
		for q in _sitters:
			twin = twin or q.look == look
		if not twin:
			break
	return look


func _drop(s: Someone) -> void:
	s.state = AWAY
	_state[s.n] = PedestrianManager.FREE
	view.hide_person(s.n)


## A free place to wait at. More of them near the stairs than at the far end.
func _spot(side: Platform) -> Vector3:
	var best := Vector3.ZERO
	var low := 2.5 if side.below or side.line.dug_at(side.line.station_at[side.station]) > 0.0 else 1.9
	var foot := side.ups[0].points[-1]
	var narrow := RailStation.narrow(side.line, side.station, signf(side.line.track(side.direction))) if not side.below else INF
	for again in 8:
		var a := side.doors[_rng.randi() % side.doors.size()]
		var b := side.doors[_rng.randi() % side.doors.size()]
		var door := a if a.origin.distance_squared_to(foot) < b.origin.distance_squared_to(foot) else b
		best = door * Vector3((0.9 + _rng.randf() * 0.95) * (1.0 if _rng.randf() < 0.5 else -1.0), 0.0, low - 0.9 + _rng.randf() * 1.9)
		if narrow < INF and _is_far_out(side, best, narrow):
			best = door * Vector3(0.9 + _rng.randf() * 0.95, 0.0, 0.7 + _rng.randf() * 0.7)
		var near := best.distance_to(here())
		for s in _all:
			if s.side == side and (s.state == WAITS or s.state == GOES):
				near = minf(near, (s.pos if s.state == WAITS else s.path[-1]).distance_to(best))
		if near > 0.75:
			break
	return best


## Whether a place lies where a platform is only half as wide.
static func _is_far_out(side: Platform, p: Vector3, narrow: float) -> bool:
	var at_ := side.line.station_at[side.station]
	return (side.line.beside(p, at_).x - at_) * RailStation.PLAN[side.line.stations[side.station]][1] > narrow - 1.0


## Adds the way along the platform to `to`, from where the path ends so far. Many stations lie in a bend, the tightest of 126 m: straight from one end to the other one would walk across the tracks.
static func walk_along(line: RailLine, station: int, path: PackedVector3Array, to: Vector3) -> void:
	var middle := line.station_at[station]
	var from := path[-1]
	var a := line.beside(from, middle)
	var b := line.beside(to, middle)
	var bend := line.at((a.x + b.x) * 0.5, (a.y + b.y) * 0.5)
	bend.x -= (from.x + to.x) * 0.5
	bend.z -= (from.z + to.z) * 0.5
	var steps := ceili(sqrt(Vector2(bend.x, bend.z).length() / BEND)) if a.x != b.x else 1
	for k in range(1, mini(steps, 8)):
		var on := a.lerp(b, float(k) / steps)
		var p := line.at(on.x, on.y)
		p.y = lerpf(from.y, to.y, float(k) / steps)
		path.append(p)
	path.append(to)


static func _towards_track(side: Platform) -> float:
	return side.doors[side.doors.size() / 2].basis.get_euler().y


## Somebody who has been waiting since before the player came.
func _wait_there(side: Platform) -> void:
	if not side.benches.is_empty() and _rng.randf() < 0.3 and _take_bench(side, -1, Vector3.INF):
		return
	var s := _new()
	if s == null:
		return
	s.side = side
	s.pos = _spot(side)
	s.yaw = _towards_track(side) + _rng.randf_range(-0.9, 0.9)
	s.goal_yaw = s.yaw
	_show(s, 0.0, true)


## Somebody comes from the street, if nobody sees them appear there.
func _comes_up(side: Platform) -> bool:
	var up := side.ups[_rng.randi() % side.ups.size()]
	var first := _begin(side, up)
	var from := up.points[first]
	if _is_seen(from):
		return false
	var s := _new()
	if s == null:
		return true
	s.side = side
	s.up = up
	s.pos = from
	s.state = GOES
	s.path = up.points.slice(first)
	walk_along(side.line, side.station, s.path, _spot(side))
	s.leg = 1
	s.off = _rng.randf_range(-0.3, 0.3)
	var way := s.path[1] - from
	s.yaw = atan2(-way.x, -way.z)
	_walks(s, true)
	_show(s, s.pace, true)
	return true


## Whether the player could see somebody who stands there.
func _is_seen(feet: Vector3) -> bool:
	if camera == null or not camera.is_inside_tree() or camera.global_position.distance_squared_to(feet) > 70.0 * 70.0:
		return false
	var p := feet + Vector3.UP * 1.2
	if not camera.is_position_in_frustum(p):
		return false
	_ray.from = camera.global_position
	_ray.to = p
	return get_world_3d().direct_space_state.intersect_ray(_ray).is_empty()


## Before a train comes: those who will get out stand at its doors, before anybody can see them well. In the player's car, some of those who are there get up.
func _get_ready(side: Platform, wanted: float) -> void:
	var here := side.train == looked_at
	if here and side.soon > GETS_READY:
		return
	side.ready = true
	var taken := PackedByteArray()
	taken.resize(Trains.CARS * STANDS)
	for s in _all:
		if s.train == side.train and s.place >= 0 and s.state in [ABOARD, MOVES, GETS_IN]:
			taken[s.car * STANDS + s.place] = 1
	for n in roundi(wanted * 0.6):
		var car := _rng.randi() % side.train.line.cars
		if here and car == looked_car:
			continue
		var place := (_rng.randi() % side.line.kind.doors.size()) * 4 + 2 + _rng.randi() % 2
		if taken[car * STANDS + place] == 1:
			continue
		var s := _new()
		if s == null:
			return
		taken[car * STANDS + place] = 1
		s.state = ABOARD
		s.train = side.train
		s.car = car
		s.place = place
		s.at = stand_of(side.line.kind, place, Trains.door_side(side.train, car))
		s.turn = _rng.randf_range(-PI, PI)
		s.gets_off = side.station
		_carry(s)
		view.snap(s.n)
	if here:
		_get_up(side, taken)


func _get_up(side: Platform, taken: PackedByteArray) -> void:
	for s in _all:
		if s.state == ABOARD and s.of_load and s.train == looked_at and (side.ends or _rng.randf() < 0.2):
			s.gets_off = side.station
			s.of_load = false
	var left := 1 + _rng.randi() % 2 if not side.ends else 99      # of those who sit
	var out := Trains.door_side(looked_at, looked_car)
	var order := range(_sitters.size())
	order.shuffle()
	var goes := {}                        # who gets up, and the door they go to
	for i: int in order:
		var q := _sitters[i]
		if q.seat < 0 or goes.size() >= left:
			continue
		var place := _place_near(side.line.kind, q.feet.origin.z, taken, looked_car, out)
		if place >= 0:
			taken[looked_car * STANDS + place] = 1
			goes[q] = place
	for q: Sitter in goes:
		var s := _rise(q)
		if s == null:
			return
		var kind := side.line.kind
		var to := stand_of(kind, goes[q], out)
		s.place = goes[q]
		s.gets_off = side.station
		s.path = PackedVector3Array([s.at, kind.before(s.at), kind.aisle(s.at, to.z), to])
		s.leg = 1


## A free place beside the door that is next to a bench, or -1.
static func _place_near(kind: TrainKind, z: float, taken: PackedByteArray, car: int, out: float) -> int:
	var best := -1
	var near := 2.0 if not kind.in_lounge(z) else 3.5
	for k in kind.doors.size() * 4:
		var off := absf(stand_of(kind, k, out).z - z)
		if k % 4 >= 2 and taken[car * STANDS + k] == 0 and off < near:
			near = off
			best = k
	return best


func _get_out(s: Someone, side: Platform) -> void:
	var f := _frame(s.train, s.car)
	var kind := side.line.kind
	var z := kind.nearest_door(s.at.z)
	var door := side.doors[s.car * kind.doors.size() + kind.doors.find(z)]
	var out := Trains.door_side(s.train, s.car)
	var beside := z + (0.3 if s.at.z > z else -0.3)
	s.side = side
	var rises := s.state == MOVES
	s.state = GETS_OUT
	s.delay = _rng.randf_range(0.0, 1.8)
	s.place = -1
	s.path = PackedVector3Array([f * s.at])
	if rises and absf(s.at.z - z) > 1.0:
		# From a bench into the aisle first.
		s.delay = _rng.randf_range(0.5, 5.0)
		s.path.append(f * kind.before(s.at))
		s.path.append(f * Vector3(out * 0.10, TrainRide.FLOOR, lerpf(s.at.z, z, 0.8)))
	elif s.at.x * out < 0.0:
		s.path.append(f * Vector3(-out * 0.35, TrainRide.FLOOR, beside))      # around the pole
	s.path.append(f * Vector3(out * 0.50, TrainRide.FLOOR, beside))
	s.path.append(door.origin)
	s.leg = 1
	s.outside = s.path.size()
	s.path.append(door * Vector3(_rng.randf_range(-0.4, 0.4), 0.0, 0.8 + _rng.randf()))
	s.up = side.ups[_rng.randi() % side.ups.size()]
	walk_along(side.line, side.station, s.path, s.up.points[-1])
	for k in range(s.up.points.size() - 2, (_rng.randi() % (s.up.street / 2 + 1) if s.up.fades else 0) - 1, -1):
		s.path.append(s.up.points[k])
	s.off = _rng.randf_range(-0.3, 0.3)
	s.pos = s.path[0]
	s.yaw = s.turn + f.basis.get_euler().y


func _get_in(s: Someone, taken: PackedByteArray) -> void:
	var side := s.side
	var best := -1
	var near := 9.0
	var place := -1
	var per := side.line.kind.doors.size()
	for d in side.doors.size():
		var far := side.doors[d].origin.distance_to(s.pos)
		if far < near:
			var car := d / per
			for k: int in [(d % per) * 4 + 2, (d % per) * 4 + 3]:
				if taken[car * STANDS + k] == 0:
					best = d
					near = far
					place = k
	if best < 0:
		return
	var car := best / per
	taken[car * STANDS + place] = 1
	var f := _frame(side.train, car)
	var out := Trains.door_side(side.train, car)
	s.state = GETS_IN
	s.train = side.train
	s.car = car
	s.place = place
	s.at = stand_of(side.line.kind, place, out)
	s.turn = _rng.randf_range(-PI, PI)
	s.gets_off = _next_open(side.line, side.train.ride, side.station, 1 + _rng.randi() % 2 + (2 if side.starts else 0)) if _rng.randf() < 0.6 else -1
	s.delay = 2.0 + near * 0.15 + _rng.randf() * 2.2
	s.off = 0.0
	s.path = PackedVector3Array([s.pos, side.doors[best] * Vector3(_rng.randf_range(-0.2, 0.2), 0.0, 0.35), f * Vector3(out * 0.6, TrainRide.FLOOR, side.line.kind.doors[best % per]), f * s.at])
	s.leg = 1


## The station so many stops further on, of those where one can get off. -1 if the train goes back before that.
static func _next_open(line: RailLine, ride: int, from: int, count_: int) -> int:
	var i := from
	var way := 1 if ride % 2 == 0 else -1
	while count_ > 0:
		i += way
		if i == line.stations.size() and line.has_ring():
			way = -1                      # around the ring and back
			ride = 1
			continue
		if i < 0 or i >= line.stations.size():
			return -1
		if line.station_open[i] != 0 and line.stops_at(ride, i):
			count_ -= 1
	return i


# --- Somebody ------------------------------------------------------------------------------------

func _go_on(s: Someone, delta: float, from: Vector3) -> void:
	match s.state:
		WAITS:
			_make_room(s, delta, from)
		LINGERS:
			# Under the viaduct, as if they waited to get across the street: they are gone when nobody looks.
			if (_tick + s.n) % 30 == 0 and not _is_seen(s.pos):
				_drop(s)
		ABOARD, MOVES:
			var here := s.train == trains.ridden
			if s.train.piece < 0 and not (here and s.car == trains.ridden_car) or not here and (s.train.distance > 170.0 or not s.train.in_service):
				_drop(s)
			elif s.state == MOVES:
				_move(s, delta)
			elif here:
				if s.car == trains.ridden_car:
					_make_room_aboard(s, delta, from)
				_carry(s)
			elif s.train.speed > 0.0:
				_carry(s)
		_:
			if s.step == Vector3.ZERO or (_tick + s.n) % (EVERY * 3 if s.far else EVERY) == 0:
				_walk(s, delta, from)
				return
			s.pos += s.step * delta
			_pos[s.n] = s.pos
			if s.yaw == s.heads:
				view.show_flat(s.n, cos(s.yaw), sin(s.yaw), 1.0, s.pos, s.pace, false)
				return
			s.yaw = lerp_angle(s.yaw, s.heads, 0.125) if absf(angle_difference(s.yaw, s.heads)) > 0.01 else s.heads
			view.show_flat(s.n, cos(s.yaw), sin(s.yaw), 1.0, s.pos, s.pace)


## With the car.
func _carry(s: Someone, speed := 0.0) -> void:
	var f := _frame(s.train, s.car)
	s.pos = f * s.at
	_pos[s.n] = s.pos
	view.show_person(s.n, f * Transform3D(Basis(Vector3.UP, s.turn), s.at), speed, 0.0)


func _show(s: Someone, speed: float, jumps := false) -> void:
	_pos[s.n] = s.pos
	view.show_person(s.n, Transform3D(Basis(Vector3.UP, s.yaw), s.pos), speed, 0.0)
	if jumps:
		view.snap(s.n)


func _walks(s: Someone, on: bool, pace := 0.0) -> void:
	if s.moving == on:
		return
	s.moving = on
	s.step = Vector3.ZERO
	if on:
		view.start_walking(s.n, pace if pace > 0.0 else s.pace)
	else:
		view.stand_still(s.n)
		if view.is_near(s.n):
			view.person_of(s.n).move(0.0)


## One tick on their path, in which they look where they go.
func _walk(s: Someone, delta: float, from: Vector3) -> void:
	if s.delay > 0.0:
		s.delay -= delta
		return
	s.step = Vector3.ZERO
	if s.state == GETS_IN and s.leg < 3 and s.train.open < 0.55:
		# Too late: back to where one waits.
		s.state = GOES
		s.train = null
		s.place = -1
		s.path = PackedVector3Array([s.pos])
		walk_along(s.side.line, s.side.station, s.path, _spot(s.side))
		s.leg = 1
		s.shift = 0.0
	elif s.state == GETS_OUT and s.train != null:
		if s.pos.distance_to(s.path[0]) > 2.5:
			s.train = null                # out
		elif s.train.open < 0.4 and s.leg < s.outside:
			s.state = ABOARD              # on to the next one
			s.gets_off = _next_open(s.side.line, s.train.ride, s.side.station, 1)
			s.at = _frame(s.train, s.car).affine_inverse() * s.pos
			s.at.y = TrainRide.FLOOR
			_walks(s, false)
			return
	elif s.state == GETS_IN and s.train.speed > 0.0:
		_arrive(s)
		return
	_walks(s, true)
	var to := s.path[s.leg]
	var last := s.path[s.leg - 1]
	var way := to - last
	var long := Vector2(way.x, way.z).length()
	var dir := Vector3(way.x, 0.0, way.z) / maxf(long, 0.01)
	var right := Vector3(-dir.z, 0.0, dir.x)
	var ends := s.leg == s.path.size() - 1
	if s.far:
		s.wanted = 0.0
	elif (_tick + s.n) % (EVERY * 2) == 0:
		s.wanted = _look_ahead(s, dir, right, from)
	s.shift = move_toward(s.shift, s.wanted, EVERY * delta * 0.9)
	var along := (s.pos - last).dot(dir)
	# They walk towards a point 1 m ahead of them, beside the path by as much as they keep off it.
	var ahead := minf(along + 1.0, long)
	var goal := last + dir * ahead + right * ((s.off if s.leg > 1 and not ends else 0.0) + s.shift)
	var step := goal - s.pos
	step.y = 0.0
	var left := step.length()
	var go := s.pace * delta * (0.72 if absf(way.y) > 0.25 * long else 1.0)
	if along >= long - (0.03 if ends else 0.12) or left <= go:
		s.leg += 1
		if s.leg >= s.path.size():
			_arrive(s)
			return
		if s.state == GETS_OUT and s.side.below and s.leg > s.outside + 1 and _is_done(s):
			_drop(s)
			return
	else:
		step /= left
		# They go on like this until they look again: by then they must be at the height that the path has there. Corrected within one tick, a height went as far beyond in the others, and people stood up to 0.2 m above the platform.
		var ticks := EVERY * 3 if s.far else EVERY
		var y := lerpf(last.y, to.y, clampf((along + go * ticks) / maxf(long, 0.01), 0.0, 1.0))
		s.step = Vector3(step.x * go / delta, clampf((y - s.pos.y) / (delta * ticks), -3.0, 3.0), step.z * go / delta)
		s.pos += s.step * delta
		s.heads = atan2(-step.x, -step.z)
		s.yaw = lerp_angle(s.yaw, s.heads, 0.125)
	_show(s, s.pace)


## Whoever leaves is gone as soon as the rest of the way lies where nobody looks.
func _is_done(s: Someone) -> bool:
	if _is_seen(s.pos):
		return false
	for k in range(s.leg, s.path.size()):
		if not _is_far(s.path[k - 1], s.path[k]):
			return false
	return true


## How far to the right somebody has to go around the player, or whoever stands in the way.
func _look_ahead(s: Someone, dir: Vector3, right: Vector3, from: Vector3) -> float:
	var wanted := _beside(s, from - s.pos, dir, right, 0.0)
	if s.state != GETS_IN and s.side != null and absf(s.pos.y - s.side.middle.y - RailStation.LEVEL) < 0.4:
		for t in _all:
			if t.state == WAITS and t.side == s.side:
				wanted = _beside(s, t.pos - s.pos, dir, right, wanted)
	return wanted


static func _beside(s: Someone, off: Vector3, dir: Vector3, right: Vector3, wanted: float) -> float:
	var ahead := off.dot(dir)
	if absf(off.y) > 1.5 or ahead < -0.3 or ahead > 1.7:
		return wanted
	var on := off.dot(right) + s.shift    # from the path to them, if they came back to it
	if absf(on) > 0.6:
		return wanted
	return on - 0.65 if on > 0.0 else on + 0.65


func _arrive(s: Someone) -> void:
	match s.state:
		GOES:
			_walks(s, false)
			s.pos.y = s.path[-1].y
			if s.side.soon > 25.0 and _rng.randf() < 0.3 and _take_bench(s.side, view.look_of(s.n), s.pos):
				_drop(s)
				return
			s.state = WAITS
			s.goal_yaw = _towards_track(s.side) + _rng.randf_range(-0.8, 0.8)
		GETS_IN:
			_walks(s, false)
			s.state = ABOARD
			s.turn = s.yaw - _frame(s.train, s.car).basis.get_euler().y
			_carry(s)
			_look_for_seat(s)
		_:
			# Down in the street the crowd takes over.
			if s.pos.distance_to(peds.focus) < peds.despawn_distance - 20.0:
				var look := view.look_of(s.n)
				var other := -1
				if s.up.node >= 0:
					other = (peds as ParisPeds).enter(s.up.node, s.pos, look, s.yaw)
				elif not s.up.fades:
					other = peds.join(s.pos, look, s.yaw, s.pos, STREET)
				if other < 0 and _is_seen(s.pos):
					_walks(s, false)
					s.state = LINGERS
					_show(s, 0.0)
					return
			_drop(s)


## Whoever stands on the platform steps aside for the player.
func _make_room(s: Someone, delta: float, from: Vector3) -> void:
	var turned := s.yaw != s.goal_yaw
	if turned:
		s.yaw = lerp_angle(s.yaw, s.goal_yaw, 1.0 - exp(-4.0 * delta)) if absf(angle_difference(s.yaw, s.goal_yaw)) > 0.02 else s.goal_yaw
	var off := s.pos - from
	if absf(off.x) < SHY and absf(off.z) < SHY and absf(off.y) < 1.5 and Vector2(off.x, off.z).length() < SHY:
		off.y = 0.0
		var away := off.normalized() if off.length() > 0.02 else Vector3.RIGHT
		# Never towards the edge: along the platform there.
		var door := s.side.doors[0].basis
		var near := INF
		for d in s.side.doors:
			if d.origin.distance_squared_to(s.pos) < near:
				near = d.origin.distance_squared_to(s.pos)
				door = d.basis
		if away.dot(door.z) < 0.0:
			away -= door.z * away.dot(door.z)
			away = away.normalized() if away.length() > 0.1 else door.x
		s.pos += away * delta * 1.2
	elif not turned:
		return
	_show(s, 0.0)


func _make_room_aboard(s: Someone, delta: float, from: Vector3) -> void:
	var me := _frame(s.train, s.car).affine_inverse() * from
	var off := Vector2(s.at.x - me.x, s.at.z - me.z)
	if off.length() < SHY:
		off = off.normalized() if off.length() > 0.02 else Vector2.RIGHT
		var door := s.train.line.kind.nearest_door(s.at.z)
		s.at.x = clampf(s.at.x + off.x * delta * 1.2, -0.92, 0.92)
		s.at.z = clampf(s.at.z + off.y * delta * 1.2, door - 0.95, door + 0.95)


func _give_skeletons() -> void:
	_near.clear()
	var from := camera.global_position if camera != null and camera.is_inside_tree() else here()
	var low := from.y - 7.5 if not trains.tunnel.inside and trains.ridden == null else -INF      # nobody sees the platforms from the street above
	for s in _all:
		if s.state != AWAY and s.pos.distance_squared_to(from) < 24.0 * 24.0 and s.pos.y > low:
			_near.append(s.n)
	view.choose_near_from(_near, _state, _pos, _stride, from)
	for s in _all:
		if s.state != AWAY:
			var d := s.pos.distance_to(from)
			s.far = d > FAR
			view.review(s.n, d)
	_seat_skeletons(from)
	# Whatever is needed here the crowd down in the street does without.
	var seated := 0
	for q in _sitters:
		seated += 1 if q.person != null else 0
	view.allow(mini(SKELETONS, IN_ALL - seated))
	var used := seated
	for s in _all:
		used += 1 if s.state != AWAY and view.is_near(s.n) else 0
	peds.view().allow(maxi(CrowdView.SKELETONS - used, IN_THE_STREET))


# --- The car that the player looks into ----------------------------------------------------------

func _look_at_car() -> void:
	if _ready_loads < KINDS * 3:
		return
	var train := trains.ridden
	var car := trains.ridden_car
	if train == null:
		var from := here()
		var near := LOOKED_AT
		for t in trains.awake:
			if t.piece < 0 or not t.in_service or t.distance > 60.0 or t.speed > (5.0 if t == looked_at else 2.5):
				continue
			for c in t.line.cars:
				var p := _frame(t, c).affine_inverse() * from
				var d := Vector2(maxf(absf(p.x) - 1.2, 0.0), maxf(absf(p.z) - 7.4, 0.0)).length() + maxf(absf(p.y) - 3.0, 0.0) - (3.0 if t == looked_at and c == looked_car else 0.0)
				if d < near:
					near = d
					train = t
					car = c
	if train == null:
		car = -1
	if train == looked_at and car == looked_car:
		return
	_look_away()
	looked_at = train
	looked_car = car
	if train == null:
		return
	_hide_load(train, train.id + car)
	var l := load_of(train, car)
	var turned := _turned(train, car)
	var me := _frame(train, car).affine_inverse() * here()
	for n in l.seats.size():
		if l.seats[n] >= 100:
			var s := _new(l.looks[n])
			if s == null:
				continue
			s.state = ABOARD
			s.train = train
			s.car = car
			s.of_load = true
			s.at = turned * stand_of(l.kind, l.seats[n] - 100, l.out)
			s.turn = _stance(n) + turned.basis.get_euler().y
			_carry(s)
			view.snap(s.n)
		else:
			var feet := turned * seat_of(l.kind, l.seats[n], Wardrobe.model_of(l.looks[n]))
			if feet.origin.distance_to(me) > 0.35:
				_seat(l.looks[n], l.clips[n], feet).seat = l.seats[n]
	for q in _sitters:
		if q.seat >= 0:
			_draw_sitter(q)


func _look_away() -> void:
	for i in range(_sitters.size() - 1, -1, -1):
		if _sitters[i].seat >= 0:
			_remove_sitter(i)
	for s in _all:
		if s.state in [ABOARD, MOVES] and s.of_load:
			_drop(s)
		elif s.state == MOVES:
			s.state = ABOARD
			s.at = s.path[-1] if s.seat < 0 else s.path[1]
			s.at.y = TrainRide.FLOOR
			s.seat = -1
			_walks(s, false)
	looked_at = null
	looked_car = -1


## Whoever has got in takes a free seat in the player's car, if there is one next to the door.
func _look_for_seat(s: Someone) -> void:
	if s.train != looked_at or s.car != looked_car or _rng.randf() < 0.25:
		return
	var best := -1
	var near := 2.6
	var kind := s.train.line.kind
	for k in kind.seats_in(kind.layout(s.car, s.train.line.cars)):
		var o := (_turned(s.train, s.car) * seat_of(kind, k)).origin
		var d := Vector2(o.x - s.at.x, o.z - s.at.z).length() + _rng.randf() * 0.6
		if d < near and not is_taken(s.train, s.car, o) and (ride == null or ride.train == null or Vector2(ride.at.x - o.x, ride.at.z - o.z).length() > 0.35):
			near = d
			best = k
	if best < 0:
		return
	var feet := (_turned(s.train, s.car) * seat_of(kind, best)).origin
	s.seat = best
	s.state = MOVES
	s.path = PackedVector3Array([s.at, kind.aisle(feet, s.at.z), kind.before(feet)])
	s.leg = 1


## Walking about in the car, whether it stands or runs.
func _move(s: Someone, delta: float) -> void:
	_walks(s, true, ABOARD_PACE)
	var step := s.path[s.leg] - s.at
	s.at = s.at.move_toward(s.path[s.leg], ABOARD_PACE * delta)
	if Vector2(step.x, step.z).length() > 0.02:
		s.turn = lerp_angle(s.turn, atan2(-step.x, -step.z), 1.0 - exp(-7.0 * delta))
	_carry(s, ABOARD_PACE)
	if not s.at.is_equal_approx(s.path[s.leg]):
		return
	s.leg += 1
	if s.leg < s.path.size():
		return
	_walks(s, false)
	s.state = ABOARD
	if s.seat >= 0:
		_sit_down(s)


# --- Those who sit -------------------------------------------------------------------------------

## `feet`: where a Person who sits there has their origin.
func _seat(look: int, clip: int, feet: Transform3D) -> Sitter:
	var q := Sitter.new()
	q.id = _next_id
	_next_id = (_next_id + 1) % 4000
	q.look = look
	q.clip = clip
	q.phase = _rng.randf()
	q.feet = feet
	_sitters.append(q)
	return q


func _model(q: Sitter) -> CafeGuests.Model:
	return guests.models()[Wardrobe.model_of(q.look)]


## Where the origin of a Person belongs, in the city.
func _root(q: Sitter) -> Transform3D:
	var at := Transform3D(q.feet.basis, q.feet.origin + q.slide)
	return _frame(looked_at, looked_car) * at if q.seat >= 0 else at


func _draw_sitter(q: Sitter) -> void:
	var a := q.phase * TAU
	_sit[Wardrobe.model_of(q.look)].add(q.id, _root(q).translated_local(_model(q).hips), Color(cos(a), sin(a), q.clip, Wardrobe.slot_of(q.look)))


func _remove_sitter(i: int) -> void:
	var q := _sitters[i]
	if q.person != null:
		CrowdView.put_away(q.person)
		_model(q).idle.append(q.person)
		q.person = null
	else:
		_sit[Wardrobe.model_of(q.look)].remove(q.id)
	if q.side != null:
		q.side.taken.erase(q.bench)
	_sitters.remove_at(i)


## On a free bench. Whoever walks there (`from`) must be next to it, and nobody may see it: they are simply there.
func _take_bench(side: Platform, look: int, from: Vector3) -> bool:
	if side.benches.is_empty() or (from != Vector3.INF and _is_seen(from)):
		return false
	for again in 6:
		var k := _rng.randi() % side.benches.size()
		if side.taken.has(k) or (from != Vector3.INF and side.benches[k].origin.distance_to(from) > 4.0):
			continue
		if look < 0:
			look = _somebody()
		var hips: Vector3 = guests.models()[Wardrobe.model_of(look)].hips
		var q := _seat(look, 0, side.benches[k].translated_local(-hips))
		q.side = side
		q.bench = k
		side.taken[k] = q
		_draw_sitter(q)
		return true
	return false


## Somebody gets up from their seat in the car. With a skeleton they keep it, and one sees them rise.
func _rise(q: Sitter) -> Someone:
	var s := _new(q.look)
	if s == null:
		return null
	s.state = MOVES
	s.train = looked_at
	s.car = looked_car
	s.at = q.feet.origin
	s.turn = q.feet.basis.get_euler().y
	var spare := view.idle_of(Wardrobe.model_of(q.look))
	if q.person != null and not spare.is_empty():
		view.adopt(s.n, q.person)
		q.person = spare.pop_back()       # the store of those who sit gets another one for it
	_remove_sitter(_sitters.find(q))
	_carry(s)
	view.snap(s.n)
	return s


## The other way round.
func _sit_down(s: Someone) -> void:
	var feet := _turned(s.train, s.car) * seat_of(s.train.line.kind, s.seat, Wardrobe.model_of(view.look_of(s.n)))
	var q := _seat(view.look_of(s.n), 0, feet)
	q.seat = s.seat
	q.slide = s.at - feet.origin
	var store := _model(q).idle
	if view.is_near(s.n) and not store.is_empty():
		q.person = view.hand_over(s.n)
		view.idle_of(Wardrobe.model_of(q.look)).append(store.pop_back())
		q.person.play("sit", 1.0, 0.45)
	else:
		q.slide = Vector3.ZERO
		_draw_sitter(q)
	_drop(s)


func _seat_skeletons(from: Vector3) -> void:
	var ranked: Array = []
	for i in _sitters.size():
		var q := _sitters[i]
		var d := _root(q).origin.distance_to(from)
		if d < NEAR + (1.0 if q.person != null else 0.0):
			ranked.append([d - (0.6 if q.person != null else 0.0), i])
	ranked.sort()
	for r in ranked.size():
		var q := _sitters[ranked[r][1]]
		if r < SITTING and q.person == null and not _model(q).idle.is_empty():
			_sit[Wardrobe.model_of(q.look)].remove(q.id)
			var clip: String = CafeGuests.CLIPS[q.clip]
			q.person = _model(q).idle.pop_back()
			q.person.transform = _root(q)
			q.person.visible = true
			q.person.process_mode = Node.PROCESS_MODE_INHERIT
			q.person.dress(q.look)
			# In step with the light copy that was here.
			q.person.start(clip, fposmod(q.phase + Time.get_ticks_msec() * 0.001 * q.person.pace_of(clip), 1.0))
			q.person.reset_physics_interpolation()
		elif r >= SITTING:
			_to_light_copy(q)
	for q in _sitters:
		if q.person != null and _root(q).origin.distance_to(from) >= NEAR + 1.0:
			_to_light_copy(q)


func _to_light_copy(q: Sitter) -> void:
	if q.person == null:
		return
	CrowdView.put_away(q.person)
	_model(q).idle.append(q.person)
	q.person = null
	q.slide = Vector3.ZERO
	_draw_sitter(q)


## Those in the car go with it. After a jump of the train they are there at once.
func _show_sitters(delta: float, jumped := false) -> void:
	if looked_at == null:
		return
	var rolls := looked_at.speed > 0.0 or looked_at == trains.ridden or jumped
	for q in _sitters:
		if q.seat < 0:
			continue
		if q.person != null:
			var slides := q.slide != Vector3.ZERO
			if slides:
				q.slide = q.slide.move_toward(Vector3.ZERO, 1.3 * delta)
			if slides or rolls:
				var to := _root(q)
				if slides:
					to.basis = q.person.basis.slerp(to.basis, 1.0 - exp(-7.0 * delta)) if q.slide != Vector3.ZERO else to.basis
				q.person.transform = to
				if jumped:
					q.person.reset_physics_interpolation()
		elif rolls:
			_sit[Wardrobe.model_of(q.look)].move(q.id, _root(q).translated_local(_model(q).hips))
			if jumped:
				_sit[Wardrobe.model_of(q.look)].snap(q.id)
