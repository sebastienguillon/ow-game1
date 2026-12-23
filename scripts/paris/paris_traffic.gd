class_name ParisTraffic
extends TrafficManager
## The traffic of Paris: the parent class on the lanes of ParisRoads, and parked cars.

var roads: ParisRoads
var parking: ParisParking


func _init() -> void:
	roads = City.paris.roads


func _ready() -> void:
	super()
	parking = ParisParking.new(self)


func _tick(delta: float) -> void:
	super(delta)
	parking.tick(_tick_count)


func prefill() -> void:
	super()
	parking.fill()


func _make_driver() -> AIDriver:
	return ParisDriver.new()


func _compatible(a: AIDriver.Junction, b: AIDriver.Junction) -> bool:
	return not roads.conflict((a as ParisDriver.Way).turn, (b as ParisDriver.Way).turn)


func _way_out(j: AIDriver.Junction) -> Vector3:
	var w := j as ParisDriver.Way
	return roads.place_on(roads.turn_to[w.turn], 3.0)[0]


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


func _try_spawn(at_start: bool) -> bool:
	for attempt in 6:
		var lane := roads.random_lane(rng)
		var along := rng.randf() * roads.length_of(lane)
		var at: Vector3 = roads.place_on(lane, along)[0]
		var dist := at.distance_to(focus)
		if dist < (35.0 if at_start else spawn_min) or dist > spawn_max:
			continue
		if not at_start and camera != null and dist < 260.0 and camera.is_position_in_frustum(at):
			continue
		if _occupied(at, 11.0):
			continue
		var kind := VehicleFactory.random_kind(rng)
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
