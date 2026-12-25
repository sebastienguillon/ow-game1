class_name TrafficManager
extends Node3D
## Keeps the streets around the player full of cars.
##
## Only cars near the player are physics Vehicles (a handful of nodes, wheel rays,
## collisions). The others are on rails: a few numbers each, drawn together in two
## batches per kind of car (see Fleet). Cars switch between the two as the player moves, and
## Vehicle nodes are pooled, so nothing is created or freed during play.
##
## The manager also arbitrates intersections (4-way stops) and answers "what is
## ahead of me" and "is someone on this crosswalk" for the drivers.

const THINK_NEAR := 6          ## Rail cars decide every 6 ticks (10 times per second)...
const THINK_FAR := 12          ## ...or every 12 when far away.
## Physics cars made while loading (more are created on demand if needed).
const POOL := {
	"rolltop": 2, "fiesta": 2, "gs": 1, "peugeot504": 2, "coupe": 1, "solara": 1, "landau": 1, "taxi": 1,
	"w123": 1, "j7": 1, "renault5": 1, "renault9": 1, "renault11": 1, "saab99": 1, "golf1": 1,
	"laureate": 1, "e21": 1, "targa": 1, "bx": 1, "cinquecento": 1, "v8gt": 1, "hatch205": 1,
}
const CELL := 25.0             ## Size of the grid cells used to find neighbors (m).
const UNSEEN := 30.0           ## physics_in and physics_out are this much shorter outside the camera's view (m).

@export var target_count := 120
@export var spawn_min := 110.0
@export var spawn_max := 330.0
@export var despawn_distance := 380.0
@export var physics_in := 58.0     ## Closer than this, a car gets full physics...
@export var physics_out := 76.0    ## ...and goes back on rails beyond this.

const SHADOW_REACH := Look.SHADOW_REACH + 5.0      ## Cars beyond this distance are drawn without shadow (m).

## All the cars of one kind.
class Fleet:
	var kind := ""
	var ride_height := 0.5
	var close: InstanceBatch               ## On rails, close enough to cast a shadow.
	var distant: InstanceBatch             ## On rails, further away: without shadow.
	var idle: Array[Vehicle] = []          ## Physics cars waiting to be used.

## An intersection in use: who has it, and who waits (first come, first served).
class Crossing:
	var holders: Array = []        ## [driver, junction, time granted]
	var queue: Array = []          ## [driver, junction, time last asked]

var focus := Vector3.ZERO
var camera: Camera3D
var peds: PedestrianManager
var drivers: Array[AIDriver] = []  ## All AI cars, near and far.
var cars: Array[Vehicle] = []      ## The physics cars: near traffic, wrecks, the player's.
var kept: Array[Vehicle] = []      ## Never removed (the player's cars).
var give_ups: Array[String] = []   ## The latest reasons, for tests and debugging.
var time := 0.0
var last_ms := 0.0                 ## Time spent in the last tick (profiling).
var rng := RandomNumberGenerator.new()
var _tick_count := 0
var _next_id := 0
var _crossings := {}               ## Vector2i -> Crossing
var _grid := {}                    ## Vector2i -> Array of RoadUser
var _obstacles := {}               ## Vehicle -> RoadUser, for cars without an AI driver.
var _fleets := {}                  ## kind -> Fleet
var _cam_pos := Vector3.ZERO
var _cam_fwd := Vector3.FORWARD
var _has_cam := false


func _ready() -> void:
	rng.randomize()
	for kind: String in VehicleFactory.KINDS:
		var f := Fleet.new()
		_fleets[kind] = f
		f.kind = kind
		f.ride_height = VehicleFactory.ride_height(kind)
		f.close = InstanceBatch.new(VehicleFactory.far_mesh(kind), "Close" + kind.capitalize(), true)
		f.distant = InstanceBatch.new(VehicleFactory.distant_mesh(kind), "Distant" + kind.capitalize(), false)
		add_child(f.close.node)
		add_child(f.distant.node)
		for i in int(POOL[kind]):
			var v := VehicleFactory.create(kind, Color.WHITE)
			add_child(v)
			_shelve(v)


func _physics_process(delta: float) -> void:
	var t0 := Time.get_ticks_usec()
	_tick(delta)
	last_ms = (Time.get_ticks_usec() - t0) * 0.001


func _tick(delta: float) -> void:
	time += delta
	_tick_count += 1
	_has_cam = camera != null
	if _has_cam:
		_cam_pos = camera.global_position
		_cam_fwd = -camera.global_basis.z
	for i in range(drivers.size() - 1, -1, -1):
		var ai := drivers[i]
		var turn := _tick_count + ai.id
		if ai.vehicle != null:
			ai.drive(delta, _tick_count)
			if turn % THINK_NEAR == 0 or ai.gave_up:
				_grid_update(ai)
				_review_near(ai, i)
		else:
			if turn % ai.think_every == 0:
				_grid_update(ai)
				ai.think(delta * ai.think_every)
				if _review_far(ai, i):
					continue
			var every := ai.roll_every
			if every == 1 or turn % every == 0:
				ai.roll(delta * every)
				ai.rail.move(ai.id, ai.rail_transform())
	if _tick_count % 10 == 0:
		_review_parked()
	if _tick_count % 30 == 1:
		_update_bounds()
	if drivers.size() < target_count:
		_try_spawn(false)
	flush_fleets()


func flush_fleets() -> void:
	for f: Fleet in _fleets.values():
		f.close.flush()
		f.distant.flush()


## Fills the streets at once, for the start of the game.
func prefill() -> void:
	_review_parked()
	for i in target_count * 4:
		if drivers.size() >= target_count:
			break
		_try_spawn(true)
	flush_fleets()


# --- Near and far ----------------------------------------------------------------

func _review_near(ai: AIDriver, index: int) -> void:
	if ai.gone:
		_remove_driver(ai, index)
		return
	if ai.pinned:
		if ai.gave_up:
			ai.try_again()
		return
	if ai.gave_up:
		# The car stays where it is, without a driver.
		give_ups.append("%s: %s at %s" % [ai.kind, ai.give_up_reason, ai.pos])
		if give_ups.size() > 50:
			give_ups.pop_front()
		ai.vehicle.reset_inputs(true)
		ai.leave_wheel()
		_grid_remove(ai)
		drivers.remove_at(index)
		return
	var d := ai.pos.distance_to(focus)
	ai.vehicle.animate_wheels = d < 55.0
	if d > physics_out - _shorter(ai.pos) and ai.distance_to_path() < 2.5:
		var v := ai.vehicle
		ai.leave_wheel()
		_release_vehicle(v)
		ai.board_rails()
		_show_on_rails(ai)
	elif ai.pos.y < -6.0 or d > despawn_distance:
		_remove_driver(ai, index)


## Returns true when the car is no longer on rails.
func _review_far(ai: AIDriver, index: int) -> bool:
	var d2 := ai.pos.distance_squared_to(focus)
	if d2 > despawn_distance * despawn_distance or ai.gone or (ai.gave_up and _hidden(ai.pos)):
		_remove_driver(ai, index)
		return true
	if ai.gave_up:
		ai.try_again()   # in plain sight: it cannot just vanish
	var d := sqrt(d2)
	var behind := _has_cam and _cam_fwd.dot(ai.pos - _cam_pos) < -8.0
	ai.think_every = THINK_NEAR if (d < 120.0 and not behind) else (THINK_FAR if (d < 220.0 and not behind) else 20)
	ai.roll_every = 1 if (d < 100.0 and not behind) else (2 if (d < 200.0 and not behind) else 4)
	if d < physics_in - _shorter(ai.pos):
		_leave_rail(ai)
		var v := _acquire_vehicle(ai.fleet, ai.paint)
		v.place(ai.pos + Vector3.UP * v.ride_height, ai.fwd)
		v.linear_velocity = ai.fwd * ai.speed
		v.forward_speed = ai.speed
		ai.take_wheel(v)
		return true
	if ai.rail != (ai.fleet.close if d < SHADOW_REACH + (12.0 if ai.rail == ai.fleet.close else 0.0) else ai.fleet.distant):
		_show_on_rails(ai)
	return false


func _remove_driver(ai: AIDriver, index: int) -> void:
	ai.release_junctions()
	if ai.vehicle != null:
		var v := ai.vehicle
		ai.leave_wheel()
		_release_vehicle(v)
	else:
		_leave_rail(ai)
	_grid_remove(ai)
	drivers.remove_at(index)


## Cars without a driver: put them to sleep when far, recycle them out of sight.
func _review_parked() -> void:
	for i in range(cars.size() - 1, -1, -1):
		var v := cars[i]
		if v.controller != null:
			continue
		var u: RoadUser = _obstacles.get(v)
		if u == null:
			u = RoadUser.new()
			u.vehicle = v
			u.half_length = v.half_extents.z
			u.half_width = v.half_extents.x
			_obstacles[v] = u
		u.sync()
		_grid_update(u)
		var d := u.pos.distance_to(focus)
		# There is no ground collision further out, so the car must not move there.
		v.process_mode = Node.PROCESS_MODE_DISABLED if d > 150.0 else Node.PROCESS_MODE_INHERIT
		if kept.has(v):
			v.visible = d < 500.0
		elif u.pos.y < -6.0 or d > despawn_distance or (d > 60.0 and _hidden(u.pos)):
			_release_vehicle(v)


func _shorter(p: Vector3) -> float:
	return UNSEEN if camera != null and not camera.is_position_in_frustum(p) else 0.0


func _hidden(p: Vector3) -> bool:
	return camera == null or not camera.is_position_in_frustum(p)


func _acquire_vehicle(f: Fleet, paint: Color) -> Vehicle:
	var v: Vehicle
	if f.idle.is_empty():
		v = VehicleFactory.create(f.kind, paint)
		add_child(v)
	else:
		v = f.idle.pop_back()
		v.set_paint(paint)
		v.process_mode = Node.PROCESS_MODE_INHERIT
		v.visible = true
	v.animate_wheels = true
	cars.append(v)
	return v


func fleet_of(kind: String) -> Fleet:
	return _fleets[kind]


## A physics car for someone else to look after: it is not in `cars`.
func borrow_vehicle(kind: String, paint: Color) -> Vehicle:
	var v := _acquire_vehicle(_fleets[kind], paint)
	cars.erase(v)
	return v


func return_vehicle(v: Vehicle) -> void:
	_release_vehicle(v)


func _release_vehicle(v: Vehicle) -> void:
	cars.erase(v)
	_forget_obstacle(v)
	v.reset_inputs()
	_shelve(v)


func _shelve(v: Vehicle) -> void:
	v.visible = false
	v.process_mode = Node.PROCESS_MODE_DISABLED   # also takes it out of the physics world
	(_fleets[v.preset] as Fleet).idle.append(v)


func _forget_obstacle(v: Vehicle) -> void:
	if _obstacles.has(v):
		_grid_remove(_obstacles[v])
		_obstacles.erase(v)


## Puts a car in the batch that suits its distance.
func _show_on_rails(ai: AIDriver) -> void:
	if ai.rail != null:
		ai.rail.remove(ai.id)
	ai.rail = ai.fleet.close if ai.pos.distance_to(focus) < SHADOW_REACH else ai.fleet.distant
	ai.rail.add(ai.id, ai.rail_transform(), Color(ai.paint.r, ai.paint.g, ai.paint.b, 0.0))


func _leave_rail(ai: AIDriver) -> void:
	ai.rail.remove(ai.id)
	ai.rail = null


# --- The player's cars -----------------------------------------------------------

## Takes ownership of a vehicle and never removes it.
func keep_vehicle(v: Vehicle) -> void:
	if not cars.has(v):
		cars.append(v)
	if not kept.has(v):
		kept.append(v)


func unkeep_vehicle(v: Vehicle) -> void:
	kept.erase(v)


## The driver of `v` is thrown out: nobody is at the wheel anymore.
func evict_driver(v: Vehicle) -> void:
	var ai := v.controller
	if ai != null:
		ai.release_junctions()
		ai.leave_wheel()
		_grid_remove(ai)
		drivers.erase(ai)


## An AI driver for a vehicle that is already in the world (demo mode).
func chauffeur(v: Vehicle, from: Vector2i, d: Vector2i, lane: int) -> AIDriver:
	var ai := _new_driver(v.preset, v.paint)
	ai.setup(self, from, d, lane)
	ai.pinned = true
	ai.take_wheel(v)
	_forget_obstacle(v)
	drivers.append(ai)
	return ai


# --- Neighbors ---------------------------------------------------------------------

func _cell_of(p: Vector3) -> Vector2i:
	return Vector2i(floori(p.x / CELL), floori(p.z / CELL))


## Files `u` under the cell it is in now.
func _grid_update(u: RoadUser) -> void:
	var c := _cell_of(u.pos)
	if c == u.cell:
		return
	_grid_remove(u)
	u.cell = c
	if _grid.has(c):
		(_grid[c] as Array).append(u)
	else:
		_grid[c] = [u]


func _grid_remove(u: RoadUser) -> void:
	var list: Variant = _grid.get(u.cell)
	if list != null:
		(list as Array).erase(u)
		if (list as Array).is_empty():
			_grid.erase(u.cell)
	u.cell = Vector2i(1 << 30, 0)


## Bounds of the rail cars, which are all around the focus. Setting them by hand
## saves the engine from computing them every tick.
func _update_bounds() -> void:
	var close_r := Vector3(SHADOW_REACH + 25.0, 4.0, SHADOW_REACH + 25.0)
	var far_r := Vector3(despawn_distance + 60.0, 4.0, despawn_distance + 60.0)
	var close_box := AABB(focus - close_r, close_r * 2.0)
	var far_box := AABB(focus - far_r, far_r * 2.0)
	for f: Fleet in _fleets.values():
		f.close.mm.custom_aabb = close_box
		f.distant.mm.custom_aabb = far_box


## Free distance between `me` and the next car on the way to `target`.
func gap_ahead(me: RoadUser, target: Vector3) -> float:
	var dx := target.x - me.pos.x
	var dz := target.z - me.pos.z
	var l := sqrt(dx * dx + dz * dz)
	if l < 0.1:
		return INF
	dx /= l
	dz /= l
	var reach := 9.0 + me.speed * 1.6 + me.half_length
	var a := _cell_of(me.pos)
	var b := _cell_of(me.pos + Vector3(dx * reach, 0.0, dz * reach))
	var best := INF
	for cz in range(mini(a.y, b.y), maxi(a.y, b.y) + 1):
		for cx in range(mini(a.x, b.x), maxi(a.x, b.x) + 1):
			var list: Variant = _grid.get(Vector2i(cx, cz))
			if list == null:
				continue
			for u: RoadUser in list:
				var rx := u.pos.x - me.pos.x
				var rz := u.pos.z - me.pos.z
				var ahead := rx * dx + rz * dz
				if ahead <= 0.5 or ahead > reach + 5.0 or absf(u.pos.y - me.pos.y) > 3.5:
					continue   # this also skips `me`, and cars on a bridge above
				var along := absf(u.fwd.x * dx + u.fwd.z * dz)
				var across := absf(u.fwd.x * dz - u.fwd.z * dx)
				if absf(rx * dz - rz * dx) < me.half_width + 0.3 + u.half_width * along + u.half_length * across:
					best = minf(best, ahead - me.half_length - u.half_length * along - u.half_width * across)
	return maxf(best, 0.0)


func _occupied(pos: Vector3, radius: float) -> bool:
	var a := _cell_of(pos - Vector3(radius, 0.0, radius))
	var b := _cell_of(pos + Vector3(radius, 0.0, radius))
	for cz in range(a.y, b.y + 1):
		for cx in range(a.x, b.x + 1):
			for u: RoadUser in _grid.get(Vector2i(cx, cz), []):
				if u.pos.distance_squared_to(pos) < radius * radius:
					return true
	return false


# --- Intersections -----------------------------------------------------------------

## Asks for an intersection. Cars whose paths do not cross may share it; nobody
## overtakes a waiting car they are in conflict with.
func request(j: AIDriver.Junction, who: AIDriver) -> bool:
	var c: Crossing = _crossings.get(j.key)
	if c == null:
		c = Crossing.new()
		_crossings[j.key] = c
	for i in range(c.holders.size() - 1, -1, -1):
		var h: Array = c.holders[i]
		if h[0] == who:
			return true
		if time - float(h[2]) > 9.0:
			c.holders.remove_at(i)
		elif not _compatible(h[1], j):
			return _wait(c, j, who)
	for q: Array in c.queue:
		if q[0] == who:
			break
		if time - float(q[2]) < 1.0 and not _compatible(q[1], j):
			return _wait(c, j, who)
	# Do not enter when the way out is jammed.
	var out := _way_out(j)
	for u: RoadUser in _grid.get(_cell_of(out), []):
		if u != who and u.speed < 1.5 and u.pos.distance_squared_to(out) < 20.0:
			return _wait(c, j, who)
	_unqueue(c, who)
	c.holders.append([who, j, time])
	return true


func _wait(c: Crossing, j: AIDriver.Junction, who: AIDriver) -> bool:
	for q: Array in c.queue:
		if q[0] == who:
			q[2] = time
			return false
	c.queue.append([who, j, time])
	return false


func _unqueue(c: Crossing, who: AIDriver) -> void:
	for i in range(c.queue.size() - 1, -1, -1):
		if c.queue[i][0] == who:
			c.queue.remove_at(i)


## Just past the junction, where the car will go.
func _way_out(j: AIDriver.Junction) -> Vector3:
	return j.center + City.dir3(j.exit) * (City.ROAD_HALF + 5.5) + City.right3(j.exit) * j.lane_out


func _compatible(a: AIDriver.Junction, b: AIDriver.Junction) -> bool:
	if a.exit == -a.entry or b.exit == -b.entry:
		return false                       # someone turns around
	if a.entry == b.entry:
		return true                        # side by side, or one after the other
	if a.entry != -b.entry:
		return false                       # crossing roads
	return a.exit != City.left_of(a.entry) and b.exit != City.left_of(b.entry)


func release(key: Vector2i, who: AIDriver) -> void:
	var c: Crossing = _crossings.get(key)
	if c == null:
		return
	for i in range(c.holders.size() - 1, -1, -1):
		if c.holders[i][0] == who:
			c.holders.remove_at(i)
	_unqueue(c, who)
	if c.holders.is_empty() and c.queue.is_empty():
		_crossings.erase(key)


## True when a car is about to use the crosswalk on side `arm` of the intersection.
func arm_busy(key: Vector2i, arm: Vector2i) -> bool:
	var c: Crossing = _crossings.get(key)
	if c != null:
		for h: Array in c.holders:
			var j: AIDriver.Junction = h[1]
			if j.entry == -arm or j.exit == arm:
				return true
	return false


## True when someone on the crosswalk of side `arm` is in the way of a car driving
## `heading` at `lane_offset` from the centerline.
func crosswalk_blocked(key: Vector2i, arm: Vector2i, heading: Vector2i, lane_offset: float) -> bool:
	return peds != null and peds.on_crosswalk(key, arm, heading, lane_offset)


# --- Spawning ----------------------------------------------------------------------

func _make_driver() -> AIDriver:
	return AIDriver.new()


func _new_driver(kind: String, paint: Color) -> AIDriver:
	var ai := _make_driver()
	var p := VehicleFactory.preset_of(kind)
	ai.id = _next_id
	_next_id += 1
	ai.kind = kind
	ai.fleet = _fleets[kind]
	ai.paint = paint
	ai.half_length = float(p["length"]) * 0.5
	ai.half_width = float(p["width"]) * 0.5
	return ai


## Adds one AI car, `along` meters after intersection `a`, heading `d`.
func spawn_car(a: Vector2i, d: Vector2i, lane: int, along: float, kind := "") -> AIDriver:
	if kind == "":
		kind = VehicleFactory.random_kind(rng)
	var ai := _new_driver(kind, VehicleFactory.random_color(kind, rng))
	ai.setup(self, a, d, lane, along)
	_put_on_road(ai)
	return ai


func _put_on_road(ai: AIDriver) -> void:
	ai.speed = minf(8.0, ai.cruise)
	ai.target_speed = ai.speed
	drivers.append(ai)
	_show_on_rails(ai)
	_grid_update(ai)


func _try_spawn(at_start: bool) -> bool:
	for attempt in 3:
		var ang := rng.randf() * TAU
		var nearest := 35.0 if at_start else spawn_min
		# The square root spreads cars evenly over the area of the ring.
		var r := sqrt(rng.randf_range(nearest * nearest, spawn_max * spawn_max))
		var p := focus + Vector3(cos(ang) * r, 0.0, sin(ang) * r)
		var a := Vector2i(roundi(p.x / City.BLOCK), roundi(p.z / City.BLOCK))
		var d: Vector2i = [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)][rng.randi_range(0, 3)]
		if not (City.intersection_valid(a) and City.intersection_valid(a + d)):
			continue
		var lane := rng.randi_range(0, 1)
		var along := rng.randf_range(15.0, 75.0)
		var pos := City.intersection_pos(a) + City.dir3(d) * along + City.right3(d) * City.lane_offset(lane)
		var dist := pos.distance_to(focus)
		if dist < nearest * 0.8 or dist > despawn_distance - 10.0:
			continue
		if not at_start and camera != null and dist < 260.0 and camera.is_position_in_frustum(pos):
			continue
		if _occupied(pos, 11.0):
			continue
		spawn_car(a, d, lane, along)
		return true
	return false
