class_name TrafficManager
extends Node3D
## Keeps a ring of AI traffic around the player: spawns cars out of sight on the
## road grid, removes them far away, and arbitrates intersections (one car at a
## time, like a 4-way stop).

@export var target_count := 24
@export var spawn_min := 90.0
@export var spawn_max := 230.0
@export var despawn_distance := 300.0

var focus := Vector3.ZERO
var camera: Camera3D
var cars: Array[Vehicle] = []     ## Every vehicle this manager owns.
var kept: Array[Vehicle] = []     ## Never despawned (the player's cars).
var reservations := {}            ## Vector2i -> [holder, time]
var time := 0.0
var rng := RandomNumberGenerator.new()


func _ready() -> void:
	rng.randomize()


var last_ms := 0.0   ## Time spent in the last tick (profiling).


func _physics_process(delta: float) -> void:
	var t0 := Time.get_ticks_usec()
	_tick(delta)
	last_ms = (Time.get_ticks_usec() - t0) * 0.001


func _tick(delta: float) -> void:
	time += delta
	for i in range(cars.size() - 1, -1, -1):
		var v := cars[i]
		if kept.has(v):
			continue
		var d := v.global_position.distance_to(focus)
		var ai := v.controller as AIDriver
		var dead := ai == null or ai.gave_up
		var hidden := camera == null or not camera.is_position_in_frustum(v.global_position)
		if d > despawn_distance or v.global_position.y < -6.0 or (dead and d > 60.0 and hidden):
			cars.remove_at(i)
			v.queue_free()
	if cars.size() - kept.size() < target_count:
		_try_spawn()


func ai_count() -> int:
	var n := 0
	for v in cars:
		if v.controller != null:
			n += 1
	return n


## Takes ownership of a vehicle and never despawns it.
func keep_vehicle(v: Vehicle) -> void:
	if not cars.has(v):
		cars.append(v)
	if not kept.has(v):
		kept.append(v)


func unkeep_vehicle(v: Vehicle) -> void:
	kept.erase(v)


func request(key: Vector2i, who: Object) -> bool:
	var r: Variant = reservations.get(key)
	if r == null or not is_instance_valid(r[0]) or r[0] == who or time - float(r[1]) > 9.0:
		if r == null or not is_instance_valid(r[0]) or r[0] != who:
			reservations[key] = [who, time]
		return true
	return false


func release(key: Vector2i, who: Object) -> void:
	var r: Variant = reservations.get(key)
	if r != null and (not is_instance_valid(r[0]) or r[0] == who):
		reservations.erase(key)


## Spawns one AI car on a random road segment in the ring around the focus.
func spawn_car(a: Vector2i, d: Vector2i, lane: int, along: float, kind := "") -> Vehicle:
	if kind == "":
		kind = VehicleFactory.random_kind(rng)
	var v := VehicleFactory.create(kind, VehicleFactory.random_color(kind, rng))
	add_child(v)
	var pos := City.intersection_pos(a) + City.dir3(d) * along + City.right3(d) * City.lane_offset(lane)
	v.place(pos + Vector3.UP * 0.7, City.dir3(d))
	v.linear_velocity = City.dir3(d) * 8.0
	var ai := AIDriver.new()
	ai.name = "AIDriver"
	v.add_child(ai)
	ai.setup(v, a, d, lane, self)
	cars.append(v)
	return v


func _try_spawn() -> bool:
	for attempt in 6:
		var ang := rng.randf() * TAU
		var p := focus + Vector3(cos(ang), 0.0, sin(ang)) * rng.randf_range(spawn_min, spawn_max)
		var a := Vector2i(roundi(p.x / City.BLOCK), roundi(p.z / City.BLOCK))
		var d := Vector2i(1 if rng.randf() < 0.5 else -1, 0)
		if rng.randf() < 0.5:
			d = Vector2i(0, d.x)
		if not (City.intersection_valid(a) and City.intersection_valid(a + d)):
			continue
		var lane := rng.randi_range(0, 1)
		var along := rng.randf_range(15.0, 80.0)
		var pos := City.intersection_pos(a) + City.dir3(d) * along + City.right3(d) * City.lane_offset(lane)
		if pos.distance_to(focus) < spawn_min * 0.8:
			continue
		if camera != null and pos.distance_to(camera.global_position) < 170.0 and camera.is_position_in_frustum(pos):
			continue
		if _occupied(pos, 10.0):
			continue
		spawn_car(a, d, lane, along)
		return true
	return false


func _occupied(pos: Vector3, radius: float) -> bool:
	for v in cars:
		if v.global_position.distance_to(pos) < radius:
			return true
	return false
