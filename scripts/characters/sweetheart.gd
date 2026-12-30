class_name Sweetheart
extends Node3D
## The woman at the end of the drive of RendezVous: she comes up the stairs, walks to the player (around the cars between them) and waits
## for them. RendezVous says where to.

const MODEL := "woman_skirt"     ## A light blouse, a brown skirt and fair hair.
const SLOT := 1
const GAINS := 3.5               ## How fast she gets going and stops (m/s²).
const TURNS := 7.0               ## How fast she turns around (1/s).
const SLIM := 0.3                ## She needs so much room to each side (m)...
const SQUEEZED := 0.05           ## ...or this if she stands closer to something already...
const BEFORE := 0.5              ## The last bit before the player doesn't count (m).
const CLEAR := 0.6               ## ...and passes the corners of a car at this distance (m).
const CARS := 4                  ## She goes around so many of them at most...
const TRIES := 4                 ## ...and tries so many ways, if a wall is in the way of one.
const LOOKS_AGAIN := 60          ## Ticks before she looks for a way once more, if there was none.

var person: Person
var speed := 0.0
var _way: Array[Vector2] = []    ## Places still to come past.
var _pace := 0.0
var _to := Vector2.INF           ## Whom she looks at.
var _wants := 0.0
var _heading := 0.0
var _around: Array[Vector2] = []  ## Corners of cars to pass on the way to the player...
var _for := Vector2.INF          ## ...who stood here when she chose it.
var _patience := 0
var _look := PhysicsShapeQueryParameters3D.new()
var _ball := SphereShape3D.new()


func _init() -> void:
	person = Person.create(MODEL, Wardrobe.look_of(MODEL, SLOT))
	add_child(person)
	_look.shape = _ball
	_look.collision_mask = Layers.WORLD | Layers.VEHICLES


## Appears at the first of these places and walks to the last.
func come(way: Array[Vector2], pace: float) -> void:
	_way = way.slice(1)
	_pace = pace
	speed = pace
	var ahead := way[1] - way[0]
	_heading = atan2(-ahead.x, -ahead.y)
	_put(way[0])
	person.rotation.y = _heading
	reset_physics_interpolation()


func arrived() -> bool:
	return _way.is_empty()


## Looks at somebody, and walks to them at `pace`.
func meet(at: Vector3, pace: float) -> void:
	_to = Vector2(at.x, at.z)
	_wants = pace


## Whether she can walk to the player, straight or around the cars between them. Then `meet` leads her that way.
func finds_way(at: Vector3) -> bool:
	var here := Vector2(global_position.x, global_position.z)
	var there := Vector2(at.x, at.z)
	if _is_free(here, there, BEFORE):
		_around.clear()
		return true
	if not _around.is_empty() and here.distance_to(_around[0]) < 0.3:
		_around.pop_front()
	if not _around.is_empty() and _for.distance_to(there) < 0.8:
		return true
	_around.clear()
	_patience -= 1
	if _patience > 0:
		return false
	_patience = LOOKS_AGAIN
	_around = _way_past(here, there)
	_for = there
	return not _around.is_empty()


## The shortest way from corner to corner of the parked cars, or none. Physics only looks at the ways found (for walls and moving cars): asked for
## each of the 150 pairs of corners it took 15 ms.
func _way_past(here: Vector2, there: Vector2) -> Array[Vector2]:
	var places: Array[Vector2] = [there, here]
	var cars := _cars_near((here + there) * 0.5)
	for car in cars:
		var half := car.half_extents + Vector3.ONE * CLEAR
		for c: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
			var p := car.global_transform * Vector3(c.x * half.x, 0.0, c.y * half.z)
			places.append(Vector2(p.x, p.z))
	var count := places.size()
	var clear := PackedByteArray()      # from one place to another: 0 nobody has looked, 1 free, 2 blocked
	clear.resize(count * count)
	for car in cars:
		var into := car.global_transform.affine_inverse()
		var half := Vector3(car.half_extents.x + SLIM, 9.0, car.half_extents.z + SLIM)
		var box := AABB(-half, half * 2.0)
		var spots := PackedVector3Array()
		for p in places:
			spots.append(into * Vector3(p.x, car.global_position.y, p.y))
		if box.has_point(spots[1]):
			continue      # she brushes against this one already: physics will tell
		for i in range(1, count):
			for k in i:
				var end := spots[k]
				if k == 0:
					end = spots[i] + (end - spots[i]).limit_length(maxf(spots[i].distance_to(end) - BEFORE, 0.0))
				if clear[i * count + k] == 0 and box.intersects_segment(spots[i], end) != null:
					clear[i * count + k] = 2
					clear[k * count + i] = 2
	for n in TRIES:
		var found := _shortest(places, clear)
		var way: Array[Vector2] = []
		for k in range(found.size() - 1, -1, -1):
			var to := found[k]
			var from := found[k + 1] if k + 1 < found.size() else 1
			if clear[from * count + to] == 0:
				clear[from * count + to] = 1 if _is_free(places[from], places[to], BEFORE if to == 0 else 0.0) else 2
				clear[to * count + from] = clear[from * count + to]
			if clear[from * count + to] == 2:
				way.clear()
				break
			if to > 0:
				way.append(places[to])
		if found.is_empty() or not way.is_empty():
			return way
	return []


## From place 1 to place 0 (A*): the numbers of the places on the way, the last one first. Empty if there is none.
func _shortest(places: Array[Vector2], clear: PackedByteArray) -> PackedInt32Array:
	var count := places.size()
	var walked := PackedFloat32Array()
	walked.resize(count)
	walked.fill(INF)
	walked[1] = 0.0
	var before := PackedInt32Array()
	before.resize(count)
	var done := PackedByteArray()
	done.resize(count)
	var i := 1
	while i != 0:
		done[i] = 1
		var least := INF
		var next := -1
		for k in count:
			if done[k] == 1:
				continue
			if clear[i * count + k] != 2:
				var length := walked[i] + places[i].distance_to(places[k])
				if length < walked[k]:
					walked[k] = length
					before[k] = i
			var whole := walked[k] + places[k].distance_to(places[0])
			if whole < least:
				least = whole
				next = k
		if next < 0:
			return PackedInt32Array()
		i = next
	var out := PackedInt32Array()
	while i != 1:
		out.append(i)
		i = before[i]
	return out


## The parked cars around a place, the nearest first.
func _cars_near(at: Vector2) -> Array[Vehicle]:
	_ball.radius = 8.0
	_look.transform = Transform3D(Basis.IDENTITY, Vector3(at.x, City.ground_height(at.x, at.y), at.y))
	_look.motion = Vector3.ZERO
	_look.collision_mask = Layers.VEHICLES
	var cars: Array[Vehicle] = []
	for hit in get_world_3d().direct_space_state.intersect_shape(_look):
		var car := hit["collider"] as Vehicle
		if car != null and not cars.has(car) and car.linear_velocity.length() < 0.5:
			cars.append(car)
	_look.collision_mask = Layers.WORLD | Layers.VEHICLES
	var middle := _look.transform.origin
	cars.sort_custom(func(a: Vehicle, b: Vehicle) -> bool: return a.global_position.distance_squared_to(middle) < b.global_position.distance_squared_to(middle))
	return cars.slice(0, CARS)


## Whether nothing stands between two places. The last metres (`but`) don't count.
func _is_free(from: Vector2, to: Vector2, but := 0.0) -> bool:
	var length := from.distance_to(to) - but
	if length < 0.05:
		return true
	var end := from + (to - from).limit_length(length)
	var a := Vector3(from.x, City.ground_height(from.x, from.y) + 0.65, from.y)
	_look.transform = Transform3D(Basis.IDENTITY, a)
	_look.motion = Vector3(end.x, City.ground_height(end.x, end.y) + 0.65, end.y) - a
	_ball.radius = SLIM
	var space := get_world_3d().direct_space_state
	var free := space.cast_motion(_look)
	if free[1] <= 0.0:
		_ball.radius = SQUEEZED
		free = space.cast_motion(_look)
	return free[1] >= 1.0


func step(delta: float) -> void:
	var here := Vector2(global_position.x, global_position.z)
	var wants := _wants
	var to := _to if _around.is_empty() else _around[0]
	if _way.size() == 1 and here.distance_to(_way[0]) < 4.0 and not _is_free(here, here + (_way[0] - here).limit_length(1.2)):
		_way.clear()      # a car stands at the top of the stairs
	if not _way.is_empty():
		to = _way[0]
		if here.distance_to(to) < 0.3:
			_way.pop_front()
		# She slows down in time for the last step.
		wants = minf(_pace, sqrt(2.0 * GAINS * maxf(here.distance_to(to), 0.05))) if _way.size() < 2 else _pace
	if to == Vector2.INF:
		wants = 0.0
	else:
		var ahead := to - here
		if ahead.length_squared() > 0.01:
			_heading = lerp_angle(_heading, atan2(-ahead.x, -ahead.y), 1.0 - exp(-TURNS * delta))
	speed = move_toward(speed, wants, GAINS * delta)
	if speed > 0.0:
		_put(here + Vector2(-sin(_heading), -cos(_heading)) * speed * delta)
	person.rotation.y = _heading
	person.move(speed)


func _put(at: Vector2) -> void:
	global_position = Vector3(at.x, City.ground_height(at.x, at.y), at.y)


## Back from an embrace, at `place`.
func stand(place: Transform3D, who: Person) -> void:
	add_child(who)
	speed = 0.0
	_wants = 0.0
	_heading = place.basis.get_euler().y
	global_position = place.origin
	who.transform = Transform3D(Basis(Vector3.UP, _heading), Vector3.ZERO)
	reset_physics_interpolation()
