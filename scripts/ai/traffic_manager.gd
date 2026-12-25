class_name TrafficManager
extends Node3D
## Keeps the streets around the player full of cars.
##
## Only cars near the player are physics Vehicles (a handful of nodes, wheel rays,
## collisions). The others are on rails: a few numbers each, drawn together in instanced
## LOD batches per model (see Fleet). Cars switch between the two as the player moves, and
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

const DETAIL_RANGE := VehicleFactory.DETAIL_RANGE  ## Instanced cars closer than this keep mid-detail + transparent glass (m).
const DETAIL_OUT := DETAIL_RANGE + 10.0            ## Hysteresis before stepping down from detail to far (m).
const SHADOW_REACH := Look.SHADOW_REACH + 5.0      ## Cars beyond this distance are drawn without shadow (m).

## All the cars of one kind.
class Fleet:
	var kind := ""
	var ride_height := 0.5
	var detail: InstanceBatch              ## On rails / parked, within DETAIL_RANGE: simplified mid mesh + glass, no shadow.
	var close: InstanceBatch               ## Between DETAIL_RANGE and SHADOW_REACH: light far mesh, no shadow.
	var distant: InstanceBatch             ## Further away: tiny mesh, no shadow.
	var shadow: InstanceBatch              ## Within SHADOW_REACH: tiny shadow-only proxy for detail & close.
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
var _batches: Array[InstanceBatch] = []  ## Unique MultiMesh batches (flushed once per tick).
var _bounds_at := Vector3(INF, 0.0, 0.0)
var _cam_pos := Vector3.ZERO
var _cam_fwd := Vector3.FORWARD
var _has_cam := false


func _ready() -> void:
	rng.randomize()
	VehicleFactory.prepare_details()
	var shared_batches := {}       ## model -> [detail, close, distant, shadow] so taxi shares landau's MultiMeshes.
	for kind: String in VehicleFactory.KINDS:
		var f := Fleet.new()
		_fleets[kind] = f
		f.kind = kind
		f.ride_height = VehicleFactory.ride_height(kind)
		var model: String = VehicleFactory.preset_of(kind)["model"]
		if shared_batches.has(model):
			var b: Array = shared_batches[model]
			f.detail = b[0]
			f.close = b[1]
			f.distant = b[2]
			f.shadow = b[3]
		else:
			f.detail = InstanceBatch.new(VehicleFactory.detail_mesh(kind), "Detail" + model.capitalize(), false)
			f.close = InstanceBatch.new(VehicleFactory.far_mesh(kind), "Close" + model.capitalize(), false)
			f.distant = InstanceBatch.new(VehicleFactory.distant_mesh(kind), "Distant" + model.capitalize(), false)
			f.shadow = InstanceBatch.new(VehicleFactory.distant_mesh(kind), "Shadow" + model.capitalize(), false)
			f.shadow.node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
			add_child(f.detail.node)
			add_child(f.close.node)
			add_child(f.distant.node)
			add_child(f.shadow.node)
			_batches.append_array([f.detail, f.close, f.distant, f.shadow])
			shared_batches[model] = [f.detail, f.close, f.distant, f.shadow]
		for i in int(POOL[kind]):
			var v := VehicleFactory.create(kind, VehicleFactory.default_color(kind))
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
				_grid_update(ai)
				var xf := ai.rail_transform()
				ai.rail.move(ai.id, xf)
				if ai.has_shadow:
					ai.fleet.shadow.move(ai.id, xf)
	if _tick_count % 10 == 0:
		_review_parked()
	if drivers.size() < target_count:
		_try_spawn(false)
	flush_fleets()


func flush_fleets() -> void:
	if focus.distance_squared_to(_bounds_at) > 100.0:
		_update_bounds()
	for b in _batches:
		b.flush()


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
		give_ups.append("%s: %s at %s" % [ai.kind, ai.give_up_reason, ai.pos])
		if give_ups.size() > 50:
			give_ups.pop_front()
		var crashed := ai.give_up_reason == "flipped" or ai.give_up_reason.begins_with("off path")
		if not crashed and _hidden(ai.pos):
			_remove_driver(ai, index)
			return
		# Leave crashed wrecks where they landed; only abandon non-crashed cars if forced.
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
	var at_j := ai.near_junction()
	ai.think_every = THINK_NEAR if (at_j or (d < 120.0 and not behind)) else (THINK_FAR if (d < 220.0 and not behind) else 20)
	ai.roll_every = 1 if (at_j or (d < 100.0 and not behind)) else (2 if (d < 200.0 and not behind) else 4)
	if d < physics_in - _shorter(ai.pos):
		if _physics_blocked(ai.pos, ai.fwd, ai.half_length, ai.half_width):
			ai.speed = 0.0
			ai.target_speed = 0.0
			return false
		_leave_rail(ai)
		var v := _acquire_vehicle(ai.fleet, ai.paint)
		v.place(ai.pos + Vector3.UP * v.ride_height, ai.fwd)
		v.linear_velocity = ai.fwd * ai.speed
		v.forward_speed = ai.speed
		ai.take_wheel(v)
		return true
	var want := _rail_batch(ai, d)
	if ai.rail != want:
		_show_on_rails(ai, want)
	return false


func _rail_batch(ai: AIDriver, d: float) -> InstanceBatch:
	if d < (DETAIL_OUT if ai.rail == ai.fleet.detail else DETAIL_RANGE):
		return ai.fleet.detail
	if d < (SHADOW_REACH + 12.0 if ai.rail != ai.fleet.distant else SHADOW_REACH):
		return ai.fleet.close
	return ai.fleet.distant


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


## Puts a car in the batch that suits its distance, and keeps its lightweight shadow proxy in sync.
func _show_on_rails(ai: AIDriver, target: InstanceBatch = null) -> void:
	var xf := ai.rail_transform()
	if target == null:
		target = _rail_batch(ai, ai.pos.distance_to(focus))
	if ai.rail != null:
		ai.rail.remove(ai.id)
	ai.rail = target
	ai.rail.add(ai.id, xf, Color(ai.paint.r, ai.paint.g, ai.paint.b, 0.5))
	var want_shadow := target != ai.fleet.distant
	if want_shadow and not ai.has_shadow:
		ai.fleet.shadow.add(ai.id, xf, Color.WHITE)
		ai.has_shadow = true
	elif not want_shadow and ai.has_shadow:
		ai.fleet.shadow.remove(ai.id)
		ai.has_shadow = false


func _leave_rail(ai: AIDriver) -> void:
	ai.rail.remove(ai.id)
	ai.rail = null
	if ai.has_shadow:
		ai.fleet.shadow.remove(ai.id)
		ai.has_shadow = false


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
	_bounds_at = focus
	var detail_r := Vector3(DETAIL_OUT + 25.0, 35.0, DETAIL_OUT + 25.0)
	var close_r := Vector3(SHADOW_REACH + 25.0, 50.0, SHADOW_REACH + 25.0)
	var far_r := Vector3(despawn_distance + 60.0, 120.0, despawn_distance + 60.0)
	var detail_box := AABB(focus - detail_r, detail_r * 2.0)
	var close_box := AABB(focus - close_r, close_r * 2.0)
	var far_box := AABB(focus - far_r, far_r * 2.0)
	for f: Fleet in _fleets.values():
		f.detail.mm.custom_aabb = detail_box
		f.close.mm.custom_aabb = close_box
		f.shadow.mm.custom_aabb = close_box
		f.distant.mm.custom_aabb = far_box


## Free distance between `me` and the next car along its upcoming path (follows bends & turns).
## When `rails_only` is true (physics car supplementing _sense()), skips cars that already have physics bodies.
func gap_ahead_driver(me: AIDriver, rails_only := false) -> float:
	var reach := 10.0 + maxf(me.speed, 0.0) * 1.8 + me.half_length
	var s1 := minf(6.5, reach)
	var p1 := me._point_ahead(s1)
	var best := _gap_segment(me, me.pos, p1, 0.0, 1.5, true, rails_only)
	if best < s1 or reach <= s1 + 0.5:
		return best
	var s2 := minf(15.0, reach)
	var p2 := me._point_ahead(s2)
	best = minf(best, _gap_segment(me, p1, p2, s1, 2.0, false, rails_only))
	if best < s2 or reach <= s2 + 0.5:
		return best
	var p3 := me._point_ahead(reach)
	return minf(best, _gap_segment(me, p2, p3, s2, 4.0, false, rails_only))


func _gap_segment(me: RoadUser, from_p: Vector3, to_p: Vector3, base_dist: float, pad: float, first_seg: bool, rails_only := false) -> float:
	var dx := to_p.x - from_p.x
	var dz := to_p.z - from_p.z
	var l := sqrt(dx * dx + dz * dz)
	if l < 0.2:
		return INF
	return _gap_corridor(me, from_p, dx / l, dz / l, l + pad, base_dist, first_seg, rails_only)


## Free distance between `me` and the next car on the way to `target`.
func gap_ahead(me: RoadUser, target: Vector3) -> float:
	var dx := target.x - me.pos.x
	var dz := target.z - me.pos.z
	var l := sqrt(dx * dx + dz * dz)
	if l < 0.1:
		return INF
	var reach := 9.0 + maxf(me.speed, 0.0) * 1.6 + me.half_length
	return _gap_corridor(me, me.pos, dx / l, dz / l, reach + 5.0, 0.0, true, false)


func _gap_corridor(me: RoadUser, origin: Vector3, dx: float, dz: float, max_along: float, base_dist: float, first_seg: bool, rails_only := false) -> float:
	const PAD := 4.0
	var end_x := origin.x + dx * max_along
	var end_z := origin.z + dz * max_along
	var cx0 := floori((minf(origin.x, end_x) - PAD) / CELL)
	var cx1 := floori((maxf(origin.x, end_x) + PAD) / CELL)
	var cz0 := floori((minf(origin.z, end_z) - PAD) / CELL)
	var cz1 := floori((maxf(origin.z, end_z) + PAD) / CELL)
	var min_ahead := -0.3 if first_seg else -1.0
	var best := INF
	for cz in range(cz0, cz1 + 1):
		for cx in range(cx0, cx1 + 1):
			var list: Variant = _grid.get(Vector2i(cx, cz))
			if list == null:
				continue
			for u: RoadUser in list:
				if u == me or absf(u.pos.y - me.pos.y) > 3.5:
					continue
				if rails_only and u.vehicle != null:
					continue
				var rx := u.pos.x - origin.x
				var rz := u.pos.z - origin.z
				var ahead := rx * dx + rz * dz
				if ahead <= min_ahead or ahead > max_along:
					continue
				var dot := u.fwd.x * dx + u.fwd.z * dz
				var along := absf(dot)
				var across := absf(u.fwd.x * dz - u.fwd.z * dx)
				var lat := absf(rx * dz - rz * dx)
				var width_lim := me.half_width + u.half_width + 0.15 if dot < -0.5 else me.half_width + 0.32 + u.half_width * along + u.half_length * across
				if lat < width_lim:
					best = minf(best, base_dist + ahead - me.half_length - u.half_length * along - u.half_width * across)
	return maxf(best, 0.0)


func _physics_blocked(pos: Vector3, fwd: Vector3, hl: float, hw: float) -> bool:
	for v in cars:
		if absf(v.global_position.y - pos.y) > 2.5:
			continue
		if v.global_position.distance_squared_to(pos) > 36.0:
			continue
		if _boxes_overlap(pos, fwd, hl + 0.4, hw + 0.25, v.global_position, v.heading(), v.half_extents.z, v.half_extents.x):
			return true
	return _extra_physics_blocked(pos, fwd, hl, hw)


func _extra_physics_blocked(_pos: Vector3, _fwd: Vector3, _hl: float, _hw: float) -> bool:
	return false


static func _boxes_overlap(ap: Vector3, af3: Vector3, al: float, aw: float, bp: Vector3, bf3: Vector3, bl: float, bw: float) -> bool:
	var af := Vector2(af3.x, af3.z)
	var afl := af.length()
	af = af / afl if afl > 1e-4 else Vector2(0.0, -1.0)
	var ar := Vector2(-af.y, af.x)
	var bf := Vector2(bf3.x, bf3.z)
	var bfl := bf.length()
	bf = bf / bfl if bfl > 1e-4 else Vector2(0.0, -1.0)
	var br := Vector2(-bf.y, bf.x)
	var rel := Vector2(bp.x - ap.x, bp.z - ap.z)
	for axis in [af, ar, bf, br]:
		var dist := absf(rel.dot(axis))
		var ra := al * absf(af.dot(axis)) + aw * absf(ar.dot(axis))
		var rb := bl * absf(bf.dot(axis)) + bw * absf(br.dot(axis))
		if dist >= ra + rb:
			return false
	return true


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
		var hd: AIDriver = h[0]
		var hj: AIDriver.Junction = h[1]
		if hd == who:
			return true
		var age := time - float(h[2])
		var stale := hd.gone or hd.gave_up or hd.pending.is_empty() or hd.pending[0] != hj
		if stale or (not hj.entered and age > 4.5) or (hj.entered and age > 14.0):
			hj.granted = false
			c.holders.remove_at(i)
		elif not _compatible(hj, j):
			return _wait(c, j, who)
	for i in range(c.queue.size() - 1, -1, -1):
		if time - float(c.queue[i][2]) >= 1.0:
			c.queue.remove_at(i)
	for q: Array in c.queue:
		if q[0] == who:
			break
		if not _compatible(q[1], j):
			return _wait(c, j, who)
	# Do not enter when the way out is jammed (searches neighboring cells too).
	if _exit_blocked(j, who):
		return _wait(c, j, who)
	_unqueue(c, who)
	c.holders.append([who, j, time])
	return true


## Registers a car that is already physically inside an intersection so cross-traffic yields to it.
func claim_inside(j: AIDriver.Junction, who: AIDriver) -> void:
	var c: Crossing = _crossings.get(j.key)
	if c == null:
		c = Crossing.new()
		_crossings[j.key] = c
	j.granted = true
	for h: Array in c.holders:
		if h[0] == who:
			h[2] = time
			return
	_unqueue(c, who)
	c.holders.append([who, j, time])


func _exit_blocked(j: AIDriver.Junction, who: AIDriver) -> bool:
	var out_info := _way_out_dir(j)
	var out: Vector3 = out_info[0]
	var dir: Vector3 = out_info[1]
	var a := _cell_of(out - Vector3(8.0, 0.0, 8.0))
	var b := _cell_of(out + Vector3(8.0, 0.0, 8.0))
	for cz in range(a.y, b.y + 1):
		for cx in range(a.x, b.x + 1):
			var list: Variant = _grid.get(Vector2i(cx, cz))
			if list == null:
				continue
			for u: RoadUser in list:
				if u == who or u.speed >= 2.0 or absf(u.pos.y - out.y) > 3.0:
					continue
				var rx := u.pos.x - out.x
				var rz := u.pos.z - out.z
				var d2 := rx * rx + rz * rz
				if d2 < 2.1 * 2.1:
					return true
				var along := rx * dir.x + rz * dir.z
				var lat := absf(rx * dir.z - rz * dir.x)
				if along >= -2.5 and along <= 7.0 and lat < 1.65:
					return true
	return false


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


## Just past the junction, where the car will go: [position, exit_dir].
func _way_out_dir(j: AIDriver.Junction) -> Array:
	var d := City.dir3(j.exit)
	return [j.center + d * (City.ROAD_HALF + 5.5) + City.right3(j.exit) * j.lane_out, d]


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
		spawn_car(a, d, lane, along, VehicleFactory.random_kind(rng, pos, "traffic"))
		return true
	return false
