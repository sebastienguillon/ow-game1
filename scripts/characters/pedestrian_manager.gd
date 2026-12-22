class_name PedestrianManager
extends Node3D
## Keeps pedestrians on the sidewalks around the player, makes them run from a
## fast car, and turns the ones that get hit into tumbling ragdolls.

@export var target_count := 40
@export var spawn_min := 35.0
@export var spawn_max := 140.0
@export var despawn_distance := 170.0

var focus := Vector3.ZERO
var camera: Camera3D
var player_vehicle: Vehicle
var peds: Array[Pedestrian] = []
var _ragdolls: Array = []          ## [RigidBody3D, seconds left]
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	_rng.randomize()


var last_ms := 0.0   ## Time spent in the last tick (profiling).


func _physics_process(delta: float) -> void:
	var t0 := Time.get_ticks_usec()
	_tick(delta)
	last_ms = (Time.get_ticks_usec() - t0) * 0.001


func _tick(delta: float) -> void:
	for i in range(peds.size() - 1, -1, -1):
		var p := peds[i]
		if p.global_position.distance_to(focus) > despawn_distance:
			peds.remove_at(i)
			p.queue_free()
	for k in 2:
		if peds.size() < target_count:
			_try_spawn()
	if player_vehicle != null and is_instance_valid(player_vehicle):
		var vp := player_vehicle.global_position
		var vv := player_vehicle.linear_velocity
		if vv.length() > 7.0:
			for p in peds:
				var to := p.global_position - vp
				if to.length() < 16.0 and to.dot(vv) > 0.0:
					p.scare(vp)
	for i in range(_ragdolls.size() - 1, -1, -1):
		var r: Array = _ragdolls[i]
		r[1] = float(r[1]) - delta
		if r[1] <= 0.0:
			(r[0] as Node).queue_free()
			_ragdolls.remove_at(i)


func _try_spawn() -> void:
	var ang := _rng.randf() * TAU
	var p := focus + Vector3(cos(ang), 0.0, sin(ang)) * _rng.randf_range(spawn_min, spawn_max)
	var b := City.block_of(p)
	if not City.block_valid(b):
		return
	if City.block_zone(b) == City.Zone.INDUSTRIAL and _rng.randf() < 0.7:
		return
	var ped := Pedestrian.new()
	ped.name = "Ped"
	add_child(ped)
	ped.setup(self, b, _rng.randi_range(0, 3), _rng.randi())
	var gp := ped.global_position
	var seen := camera != null and gp.distance_to(camera.global_position) < 70.0 and camera.is_position_in_frustum(gp)
	if gp.distance_to(focus) < spawn_min * 0.8 or seen:
		ped.queue_free()
		return
	peds.append(ped)


## Replaces a pedestrian with a ragdoll thrown by the vehicle.
func knock_down(ped: Pedestrian, v: Vehicle) -> void:
	if not is_instance_valid(ped) or not peds.has(ped):
		return
	peds.erase(ped)
	var rb := RigidBody3D.new()
	rb.name = "Ragdoll"
	rb.collision_layer = Layers.DEBRIS
	rb.collision_mask = Layers.WORLD | Layers.DEBRIS
	rb.mass = 70.0
	var cs := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.28
	cap.height = 1.75
	cs.shape = cap
	cs.position.y = 0.88
	rb.add_child(cs)
	add_child(rb)
	rb.global_transform = ped.global_transform
	ped.visual.reparent(rb)
	ped.visual.set_limp(1.0)
	var vv := v.linear_velocity
	rb.linear_velocity = vv * 0.85 + Vector3.UP * (2.0 + vv.length() * 0.12)
	rb.angular_velocity = Vector3(_rng.randf_range(-6.0, 6.0), _rng.randf_range(-3.0, 3.0), _rng.randf_range(-6.0, 6.0))
	rb.reset_physics_interpolation()
	v.apply_central_impulse(-vv * 70.0 * 0.25)
	_ragdolls.append([rb, 12.0])
	ped.queue_free()
