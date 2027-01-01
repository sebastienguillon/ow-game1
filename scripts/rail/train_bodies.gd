class_name TrainBodies
extends Node3D
## Makes the trains solid for the player's car. They have no bodies (Trains), and whoever is on foot is kept off them by TrainRide. So the few cars of a train that are close to the player's car, or to the one they have just left, get one
## from here for as long as they are there.
##
## Nothing stops a train: it pushes a car out of its way. Its front slants for that, towards the other track, or a car would be driven ahead of it to the next station. Where there is no room, between the train and a platform or a wall, it runs
## through the car instead: squeezed between two things that don't give way, the car would be shot through one of them.

const NEAR := 26.0                        ## A car of a train whose middle is so close has a body (m),
const LEVEL := 6.0                        ## and not if it runs on another level.
const SLANT := 0.34                       ## How far its front leans back for every metre across.
const LOW := 0.15                         ## Above the rails (m).
const HIGH := 3.4
const DEEP := 0.55                        ## A car that is so far inside a train has no way out (m),
const LETS_THROUGH := 1.5                 ## and for so long the train is no obstacle then (s).

var game: Node3D
var trains: Trains
var _bodies: Array[Body] = []
var _through := {}                        ## Trains that are no obstacle now, with the time until when.
var _clock := 0.0

static var _shapes := {}


class Body:
	var train: Trains.Train
	var car := -1
	var node: AnimatableBody3D
	var holds: CollisionShape3D
	var fresh := true                     ## It has just been brought here: for one tick it touches nothing, or it would sweep everything away on its way.
	var used := false


func _ready() -> void:
	process_physics_priority = 12         # after the trains


func _physics_process(delta: float) -> void:
	_clock += delta
	for b in _bodies:
		b.used = false
	_follow(game.vehicle)
	if game.last_vehicle != game.vehicle and is_instance_valid(game.last_vehicle):
		_follow(game.last_vehicle)
	for b in _bodies:
		if not b.used and b.train != null:
			b.train = null
			b.car = -1
			b.node.collision_layer = 0


func _follow(v: Vehicle) -> void:
	if v == null or not v.is_inside_tree() or v.stored or v.process_mode == Node.PROCESS_MODE_DISABLED:
		return
	var p := v.global_position
	for t in trains.awake:
		if t.piece < 0 or not t.in_service or absf(t.middle.y - p.y) > LEVEL or t.middle.distance_to(p) > 0.5 * t.line.train_long + NEAR:
			continue
		for c in t.line.cars:
			var f := Trains.frame_of(t, c)
			if f.origin.distance_squared_to(p) > NEAR * NEAR:
				continue
			_put(t, c, f)
			if _is_squeezed(v, t, c, f):
				_through[t] = _clock + LETS_THROUGH


func _put(t: Trains.Train, c: int, f: Transform3D) -> void:
	var b := _body_of(t, c)
	b.used = true
	b.node.global_transform = f
	var solid := not b.fresh
	b.fresh = false
	if _through.has(t):
		if _clock < _through[t]:
			solid = false
		else:
			_through.erase(t)
	b.node.collision_layer = Layers.TRAINS if solid else 0


func _body_of(t: Trains.Train, c: int) -> Body:
	var free: Body = null
	for b in _bodies:
		if b.train == t and b.car == c:
			return b
		if b.train == null:
			free = b
	if free == null:
		free = Body.new()
		free.node = AnimatableBody3D.new()
		free.node.sync_to_physics = false
		free.node.collision_layer = 0
		free.node.collision_mask = 0
		free.node.physics_material_override = PhysicsMaterial.new()
		free.node.physics_material_override.friction = 0.1
		free.holds = CollisionShape3D.new()
		free.node.add_child(free.holds)
		add_child(free.node)
		_bodies.append(free)
	free.train = t
	free.car = c
	free.fresh = true
	free.holds.shape = _shape(t, c)
	return free


## A car of a train as a body. The front of the first and the last one slants away from the other track.
static func _shape(t: Trains.Train, c: int) -> ConvexPolygonShape3D:
	var line := t.line
	var kind := line.kind
	var inner := 0.0
	if c == 0 or c == line.cars - 1:
		# On which side of it the other track is: to its right if it runs on the left of the line.
		inner = signf(line.track(t.direction)) * (1.0 if t.direction == 0 else -1.0) * (-1.0 if line.turned[c] == 1 else 1.0)
	var key := "%s %d %d" % [kind.name, line.models[c], int(inner)]
	if not _shapes.has(key):
		var box := kind.box(line.models[c])
		var back := Vector2.ZERO            # how far the front lies back on the left and on the right
		if inner != 0.0:
			back[1 if inner > 0.0 else 0] = SLANT * box.size.x
		var points := PackedVector3Array()
		for y: float in [LOW, HIGH]:
			points.append(Vector3(box.position.x, y, box.position.z + back.x))
			points.append(Vector3(box.end.x, y, box.position.z + back.y))
			points.append(Vector3(box.position.x, y, box.end.z))
			points.append(Vector3(box.end.x, y, box.end.z))
		var shape := ConvexPolygonShape3D.new()
		shape.points = points
		_shapes[key] = shape
	return _shapes[key]


## Whether a car is so deep inside one of a train that it can't get out of its way.
static func _is_squeezed(v: Vehicle, t: Trains.Train, c: int, f: Transform3D) -> bool:
	var box := t.line.kind.box(t.line.models[c])
	var to := f.affine_inverse() * v.global_transform
	var half := v.half_extents
	for x: float in [-1.0, 0.0, 1.0]:
		for z: float in [-1.0, -0.5, 0.0, 0.5, 1.0]:
			var p := to * Vector3(x * half.x, 0.0, z * half.z)
			if absf(p.x) < t.line.kind.skin - DEEP and p.y > LOW and p.y < HIGH and p.z > box.position.z + SLANT * box.size.x + DEEP and p.z < box.end.z:
				return true
	return false
