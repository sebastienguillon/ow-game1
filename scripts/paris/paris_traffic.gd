class_name ParisTraffic
extends TrafficManager
## The traffic of Paris: the parent class on the lanes of ParisRoads, and parked cars.

const BUS := "sc10"
const LONG_BUS := "pr180"
const BUSES := 0.05                     ## Their share of the new traffic where a bus gets through and can go on...
const LONG := 0.35                      ## ...and that of the articulated ones among them where those can, too.
const THEIR_TURN := 5.0                 ## Who has waited for so long (s) before a junction without lights goes before those who come later.

var roads: ParisRoads
var parking: ParisParking
var bus_share := BUSES                  ## Tests ask for more of them.
var long_share := LONG                  ## ...and of the articulated ones.
var coming := {}                        ## Way with a ParisRoads.Meet -> Array of [driver, ParisDriver.Stretch]: who is on it, or will be soon.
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
	var v := a as ParisDriver.Way
	var w := b as ParisDriver.Way
	if v.sweeps or w.sweeps:
		return roads.turn_from[v.turn] == roads.turn_from[w.turn]      # one behind the other
	return not roads.conflict(v.turn, w.turn)


## On a circle, and wherever nobody has a light, the way stays free for a while for those who can go on. Where the lights change this would take the time from those who turn left.
func _their_turn(j: AIDriver.Junction) -> float:
	var n := j.key.x
	return 0.0 if roads.node_lights[n] == ParisRoads.LIGHTS and roads.node_first[n] < int(ParisRoads.CYCLE) else THEIR_TURN


## True when `who`, who is on the junction for `a`, has left the place behind where `b` comes across, or where both ways become one.
func _past(who: AIDriver, a: AIDriver.Junction, b: AIDriver.Junction) -> bool:
	var v := a as ParisDriver.Way
	var w := b as ParisDriver.Way
	if not v.entered or v.sweeps or w.sweeps or who.over > 0.0:
		return false
	var out := roads.clear_of(v.turn, w.turn)
	return (who.pos.x - out.x) * out.z + (who.pos.z - out.y) * out.w > who.half_length + 0.5


## The ways of other junctions close by count, too (ParisRoads.turn_beside).
func is_free(j: AIDriver.Junction, who: AIDriver, queues := true) -> bool:
	var those: Variant = roads.turn_beside.get((j as ParisDriver.Way).turn)
	if those != null:
		for t: int in those:
			var c: Crossing = _crossings.get(Vector2i(roads.arm_node[roads.lane_to[roads.turn_from[t]]], 0))
			if c == null:
				continue
			for h: Array in c.holders:
				var way := h[1] as ParisDriver.Way
				var by: AIDriver = h[0]
				if way.turn == t and by != who and not by.gone and not by.gave_up and (by.pending.has(way) or by.clearing.has(way)) and time - float(h[2]) <= _patience(by) and not _past(by, way, j):
					return false
	return super(j, who, queues)


## Whoever waits because the way out is full keeps the junction free for others. Where nobody crosses (ParisRoads.turn_free) there is nothing to keep free:
## in a chain of short pieces, such as a small roundabout, cars that waited at every joint let through one at a time.
func _exit_blocked(j: AIDriver.Junction, who: AIDriver, taken := 0.0) -> bool:
	return roads.turn_free[(j as ParisDriver.Way).turn] == 0 and super(j, who, taken)


## Two who drive into the same lane one after the other both need room there. Nobody stays on a piece of street that is too short to wait on.
func _takes_room(who: AIDriver, a: AIDriver.Junction, b: AIDriver.Junction) -> float:
	var to := roads.turn_to[(a as ParisDriver.Way).turn]
	return who.half_length * 2.0 + 2.0 if to == roads.turn_to[(b as ParisDriver.Way).turn] and roads.lane_inner[to] == 0 else 0.0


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
		var near := hl + pv.furthest() + 2.0
		if pv.global_position.distance_squared_to(pos) > near * near:
			continue
		if pv.overlaps(pos, fwd, hl + 0.35, hw + (0.2 if hl < RoadUser.CAR_HALF else 0.08)):
			return true
	return false


func _room_between_parked(from: Vector3, way: Vector3, length: float, most: float) -> Vector2:
	return parking.room_beside(from, way, length, most)


## The junction at the end of the lane the siren is in, and the one after it straight on. Against the traffic, the one where the lane begins.
func _look_where_siren_goes() -> void:
	for key: Vector2i in _kept_free.keys():
		if Vector2(roads.node[key.x].x - siren_pos.x, roads.node[key.x].z - siren_pos.z).length() > 16.0:      # still in it, perhaps turning
			_kept_free.erase(key)
	var lane := -1
	var against := false
	var best := 14.0
	for l in roads.lanes_near(siren_pos, best):
		for i in range(roads.lane_at[l], roads.lane_at[l + 1] - 1):
			var a := roads.lane_points[i]
			var b := roads.lane_points[i + 1]
			var with := (b - a).normalized().dot(siren_dir)
			if absf(with) < 0.6:
				continue
			var d := Geometry3D.get_closest_point_to_segment(siren_pos, a, b).distance_to(siren_pos) + (0.0 if with > 0.0 else 6.0)
			if d < best:
				best = d
				lane = l
				against = with < 0.0
	if lane < 0:
		return
	if against:
		_keep_free(roads.lane_from[lane], -1)
		return
	if not _keep_free(roads.lane_to[lane], roads.lane_to[lane]):
		return
	for t in roads.turns[lane]:
		if roads.turn_kind[t] == ParisRoads.STRAIGHT:
			var next := roads.lane_to[roads.turn_to[t]]
			_keep_free(next, next)
			return


## Returns false if the siren is still too far from the junction of `arm`. `by`: the arm it comes from.
func _keep_free(arm: int, by: int) -> bool:
	var n := roads.arm_node[arm]
	if roads.node[n].distance_to(siren_pos) > SIREN_AHEAD:
		return false
	if roads.node_lights[n] != ParisRoads.FREE:      # on the ring road nobody stops
		_kept_free[Vector2i(n, 0)] = by
	return true


func _arm_of(j: AIDriver.Junction) -> Variant:
	return (j as ParisDriver.Way).arm_in


## True when someone on the crosswalk of `arm` is in the way of a car that passes near `p`, or is about to be. `over`: RoadUser.over.
func arm_blocked(arm: int, p: Vector3, over := 0.0) -> bool:
	return peds != null and (peds as ParisPeds).on_arm(arm, p, over)


## May people step onto the crosswalk of `arm`?
func can_cross(arm: int) -> bool:
	var n := roads.arm_node[arm]
	if _kept_free.has(Vector2i(n, 0)):
		return false      # one hears the siren
	var lights := roads.node_lights[n] == 1
	if lights:
		var wide := roads.arm_a[arm].distance_to(roads.arm_b[arm])
		if roads.red_for(n, roads.arm_phase[arm], time) <= wide / 1.3:
			return false
	var c: Crossing = _crossings.get(Vector2i(n, 0))
	if c != null:
		for h: Array in c.holders:
			if lights and (h[0] as AIDriver).over == 0.0 and roads.arm_inner[arm] == 0:
				continue      # a car is gone in a moment, a bus can still stand across the crosswalk. Between junctions drivers don't look at the lights.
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
		var bus := roads.bus_reach[lane] >= ParisDriver.BUS_FAR and rng.randf() < bus_share
		var along := rng.randf() * (roads.length_of(lane) - roads.lane_back[lane])
		var long := bus and roads.length_of(lane) > 20.0 and roads.long_reach[lane] >= ParisDriver.BUS_FAR and rng.randf() < long_share
		if bus:
			along = clampf(along, 17.0 if long else 6.0, roads.length_of(lane))      # not with its tail in the junction behind
		var at: Vector3 = roads.place_on(lane, along)[0]
		var dist := at.distance_to(focus)
		if dist < (35.0 if at_start else spawn_min) or dist > spawn_max:
			continue
		if not at_start and camera != null and dist < 260.0 and camera.is_position_in_frustum(at):
			continue
		if _occupied(at, 16.0 if bus else 11.0):
			continue
		if long:
			var tail: Vector3 = roads.place_on(lane, maxf(along - 10.0, 0.0))[0]
			if _occupied(tail, 13.0) or (not at_start and camera != null and dist < 260.0 and camera.is_position_in_frustum(tail)):
				continue
		var kind := LONG_BUS if long else BUS if bus else VehicleFactory.random_kind(rng, at, "traffic")
		# The ladder truck is a bus for the traffic, too: it starts only where one can go on, and not with its tail in the junction behind.
		if not bus and float(VehicleFactory.PRESETS[kind]["length"]) * 0.5 > RoadUser.CAR_HALF and (roads.bus_reach[lane] < ParisDriver.BUS_FAR or along < 6.0 or _occupied(at, 16.0)):
			continue
		var ai := _new_driver(kind, VehicleFactory.random_color(kind, rng)) as ParisDriver
		ai.start_on(self, lane, along)
		_put_on_road(ai)
		if roads.lane_fast[lane] > 0:
			# Somebody may come from behind at 70 km/h, 12 m away: whoever still had to get going there was hit.
			ai.speed = ai._speed_limit_ahead()
			ai.speed = minf(ai.speed, sqrt(2.0 * AIDriver.BRAKE_DECEL * maxf(gap_ahead_driver(ai) - AIDriver.STOP_GAP, 0.0)))
			ai.target_speed = ai.speed
		# Before a red light no faster than it can stop there.
		var arm := roads.lane_to[lane]
		var n := roads.arm_node[arm]
		if roads.node_lights[n] == ParisRoads.LIGHTS and roads.light(n, roads.arm_phase[arm], time) == ParisRoads.RED:
			var stop := roads.length_of(lane) - roads.lane_back[lane] - along - ai.half_length - ParisDriver.STOP_BEFORE
			ai.speed = minf(ai.speed, sqrt(2.0 * AIDriver.BRAKE_DECEL * maxf(stop, 0.0)))
			ai.target_speed = ai.speed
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


## A motorway ends at the edge of the map: the player's car goes on along the nearest lane that leads away from there. Taken off the road like any other, it would turn into a parked car with the camera on it.
func _turn_back(ai: AIDriver) -> void:
	var v := ai.vehicle
	var from := ai.pos
	var best := -1
	var near := INF
	for l in roads.lanes_near(from, 300.0):
		var a := roads.lane_points[roads.lane_at[l]]
		var d := a.distance_to(from)
		if d < near and not roads.turns[l].is_empty() and roads.lane_points[roads.lane_at[l + 1] - 1].distance_to(from) > d + 10.0:
			best = l
			near = d
	evict_driver(v)
	if best >= 0:
		var to := roads.place_on(best, 0.0)
		v.place(to[0] + Vector3.UP * v.ride_height, to[1])
	chauffeur_here(v)
