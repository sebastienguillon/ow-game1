class_name Pedestrian
extends CharacterBody3D
## A pedestrian walking around city blocks on the sidewalk, sometimes crossing
## at a crosswalk. Moved directly (no physics); a vehicle that hits it fast
## enough knocks it down (see PedestrianManager.knock_down).

## Crossings from each block corner (0 NW, 1 NE, 2 SE, 3 SW): [block offset, corner on that block].
const CROSSINGS := [
	[[Vector2i(-1, 0), 1], [Vector2i(0, -1), 3]],
	[[Vector2i(1, 0), 0], [Vector2i(0, -1), 2]],
	[[Vector2i(1, 0), 3], [Vector2i(0, 1), 1]],
	[[Vector2i(-1, 0), 2], [Vector2i(0, 1), 0]],
]

var manager: PedestrianManager
var block := Vector2i.ZERO
var corner := 0              ## The corner we are walking to.
var clockwise := true
var inset := 9.5             ## Distance of our path from the road centerline.
var speed := 1.4
var crossing := false
var flee_time := 0.0
var visual: Humanoid
var rng := RandomNumberGenerator.new()
var target := Vector3.ZERO
var _heading := 0.0
var _area: Area3D


func setup(m: PedestrianManager, b: Vector2i, start_corner: int, seed_value: int) -> void:
	manager = m
	block = b
	rng.seed = seed_value
	inset = rng.randf_range(9.2, 10.6)
	speed = rng.randf_range(1.1, 1.6)
	clockwise = rng.randf() < 0.5
	collision_layer = Layers.PEDESTRIANS
	collision_mask = 0
	var cs := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.3
	cap.height = 1.75
	cs.shape = cap
	cs.position.y = 0.88
	add_child(cs)
	_area = Area3D.new()
	_area.collision_layer = 0
	_area.collision_mask = Layers.VEHICLES
	_area.monitorable = false
	var acs := CollisionShape3D.new()
	var sphere := SphereShape3D.new()
	sphere.radius = 0.75
	acs.shape = sphere
	acs.position.y = 0.9
	_area.add_child(acs)
	add_child(_area)
	_area.body_entered.connect(_on_body_entered)
	visual = Humanoid.new()
	add_child(visual)
	visual.build_random(rng)
	# Start somewhere on the edge that leads to start_corner.
	corner = start_corner
	var prev := _corner_pos(block, _next_corner(corner, not clockwise))
	target = _corner_pos(block, corner)
	var p := prev.lerp(target, rng.randf())
	p.y = City.ground_height(p.x, p.z)
	global_position = p
	reset_physics_interpolation()


func _corner_pos(b: Vector2i, k: int) -> Vector3:
	var x0 := b.x * City.BLOCK
	var z0 := b.y * City.BLOCK
	var far := City.BLOCK - inset
	match k:
		0: return Vector3(x0 + inset, 0.0, z0 + inset)
		1: return Vector3(x0 + far, 0.0, z0 + inset)
		2: return Vector3(x0 + far, 0.0, z0 + far)
		_: return Vector3(x0 + inset, 0.0, z0 + far)


func _next_corner(k: int, cw: bool) -> int:
	return (k + 1) % 4 if cw else (k + 3) % 4


func _arrive() -> void:
	if not crossing and flee_time <= 0.0 and rng.randf() < 0.3:
		var options: Array = CROSSINGS[corner]
		var pick: Array = options[rng.randi_range(0, 1)]
		var nb: Vector2i = block + pick[0]
		if City.block_valid(nb):
			block = nb
			corner = pick[1]
			target = _corner_pos(block, corner)
			crossing = true
			return
	crossing = false
	corner = _next_corner(corner, clockwise)
	target = _corner_pos(block, corner)


## Run away from a fast car, along the sidewalk.
func scare(from: Vector3) -> void:
	if flee_time <= 0.0 and not crossing:
		var to_target := target - global_position
		if to_target.dot(from - global_position) > 0.0:
			clockwise = not clockwise
			corner = _next_corner(corner, clockwise)
			target = _corner_pos(block, corner)
	flee_time = 2.5


func _physics_process(delta: float) -> void:
	if flee_time > 0.0:
		flee_time -= delta
	var pos := global_position
	var to := target - pos
	to.y = 0.0
	var d := to.length()
	if d < 0.35:
		_arrive()
		to = target - pos
		to.y = 0.0
		d = maxf(to.length(), 0.001)
	var spd := speed * (3.2 if flee_time > 0.0 else 1.0)
	pos += to / d * minf(spd * delta, d)
	pos.y = move_toward(pos.y, City.ground_height(pos.x, pos.z), 2.5 * delta)
	global_position = pos
	_heading = lerp_angle(_heading, atan2(-to.x, -to.z), 1.0 - exp(-10.0 * delta))
	visual.rotation.y = _heading
	visual.animate(spd, true, delta)


func _on_body_entered(body: Node3D) -> void:
	var v := body as Vehicle
	if v != null and manager != null and v.linear_velocity.length() > 3.0:
		manager.knock_down.call_deferred(self, v)
