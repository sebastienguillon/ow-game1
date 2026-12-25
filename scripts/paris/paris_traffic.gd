class_name ParisTraffic
extends TrafficManager
## The traffic of Paris: the parent class on the lanes of ParisRoads, and parked cars.

var roads: ParisRoads
var parking: ParisParking
var _near := PackedInt32Array()         ## The lanes around _near_at, where new cars start...
var _reach := PackedFloat32Array()      ## ...and their total length up to and including each.
var _near_at := Vector3(INF, 0.0, 0.0)


func _init() -> void:
	roads = City.paris.roads


func _ready() -> void:
	super()
	parking = ParisParking.new(self)


func _tick(delta: float) -> void:
	parking.tick(_tick_count)
	super(delta)


func prefill() -> void:
	super()
	parking.fill()
	flush_fleets()


func _make_driver() -> AIDriver:
	return ParisDriver.new()


func _compatible(a: AIDriver.Junction, b: AIDriver.Junction) -> bool:
	return not roads.conflict((a as ParisDriver.Way).turn, (b as ParisDriver.Way).turn)


func _way_out_dir(j: AIDriver.Junction) -> Array:
	var w := j as ParisDriver.Way
	var at := roads.place_on(roads.turn_to[w.turn], 4.0)
	var d := Vector3(at[1].x, 0.0, at[1].z)
	return [at[0], d.normalized() if d.length_squared() > 1e-6 else Vector3.FORWARD]


func _extra_physics_blocked(pos: Vector3, fwd: Vector3, hl: float, hw: float) -> bool:
	if parking == null:
		return false
	for pv: Vehicle in parking._real.values():
		if absf(pv.global_position.y - pos.y) > 2.5:
			continue
		if pv.global_position.distance_squared_to(pos) > 36.0:
			continue
		if _boxes_overlap(pos, fwd, hl + 0.35, hw + 0.2, pv.global_position, pv.heading(), pv.half_extents.z, pv.half_extents.x):
			return true
	return false


## True when someone on the crosswalk of `arm` is in the way of a car that passes near `p`, or is about to be.
func arm_blocked(arm: int, p: Vector3) -> bool:
	return peds != null and (peds as ParisPeds).on_arm(arm, p)


## May people step onto the crosswalk of `arm`?
func can_cross(arm: int) -> bool:
	var n := roads.arm_node[arm]
	if roads.node_lights[n] == 1:
		var wide := roads.arm_a[arm].distance_to(roads.arm_b[arm])
		return roads.red_for(n, roads.arm_phase[arm], time) > wide / 1.3
	var c: Crossing = _crossings.get(Vector2i(n, 0))
	if c != null:
		for h: Array in c.holders:
			var w := h[1] as ParisDriver.Way
			if w.arm_in == arm or w.arm_out == arm:
				return false
	return true


## A lane near the focus; long ones more often. -1 if there is none.
func _random_lane() -> int:
	if _near_at.distance_squared_to(focus) > 2500.0:
		_near_at = focus
		_near = roads.lanes_near(focus, spawn_max)
		_reach.clear()
		var total := 0.0
		for l in _near:
			total += roads.length_of(l)
			_reach.append(total)
	if _near.is_empty():
		return -1
	return _near[mini(_reach.bsearch(rng.randf() * _reach[-1]), _near.size() - 1)]


func _try_spawn(at_start: bool) -> bool:
	for attempt in 6:
		var lane := _random_lane()
		if lane < 0:
			return false
		var lt := roads.turns[lane]
		if lt.size() == 1 and roads.turn_kind[lt[0]] == ParisRoads.BACK:
			continue
		var along := rng.randf() * roads.length_of(lane)
		var at: Vector3 = roads.place_on(lane, along)[0]
		var dist := at.distance_to(focus)
		if dist < (35.0 if at_start else spawn_min) or dist > spawn_max:
			continue
		if not at_start and camera != null and dist < 260.0 and camera.is_position_in_frustum(at):
			continue
		if _occupied(at, 11.0):
			continue
		var kind := VehicleFactory.random_kind(rng, at, "traffic")
		var ai := _new_driver(kind, VehicleFactory.random_color(kind, rng)) as ParisDriver
		ai.start_on(self, lane, along)
		_put_on_road(ai)
		return true
	return false


## An AI driver for the player's car, on the nearest lane (demo mode).
func chauffeur_here(v: Vehicle) -> AIDriver:
	var ai := _new_driver(v.preset, v.paint) as ParisDriver
	var near := roads.nearest(v.global_position)
	ai.start_on(self, near[0], near[1])
	v.place(ai.pos + Vector3.UP * v.ride_height, ai.fwd)
	ai.pinned = true
	ai.take_wheel(v)
	_forget_obstacle(v)
	drivers.append(ai)
	return ai
