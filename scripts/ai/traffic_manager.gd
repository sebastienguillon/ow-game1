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
	"rolltop": 1, "fiesta": 1, "escort": 1, "gs": 1, "peugeot504": 1, "coupe": 1, "solara": 1, "landau": 1,
	"w123": 1, "j7": 1, "renault5": 1, "renault9": 1, "renault11": 1, "saab99": 1, "golf1": 1,
	"laureate": 1, "e21": 1, "targa": 1, "targa_open": 1, "bx": 1, "cinquecento": 1, "v8gt": 1, "hatch205": 1,
	"renault4": 1, "renault4_f4": 1, "renault4_ptt": 1, "renault12": 1, "renault12_police": 1,
	"peugeot305": 1, "peugeot505": 1, "cx": 1, "sc10": 1,
	"peugeot504_taxi": 1, "peugeot505_taxi": 1, "w123_taxi": 1, "talbot1510_taxi": 1,
	"alfasud": 1,
	"typeh": 1,
	"porsche911": 1, "porsche911_open": 1,
	"pr180": 1,
	"w115": 1,
	"beetle": 1,
	"volvo245": 1,
	"audi80": 1,
	"estafette": 1,
	"corniche": 1,
	"trafic": 1,
	"ritmo": 1,
	"j9": 1,
	"sg2": 1,
	"trafic_sos": 1,
	"simca1100": 1,
	"talbot1308": 1, "talbot1510": 1,
	"horizon": 1,
	"samba": 1, "renault14": 1, "renault16": 1, "simca1301": 1, "taunus": 1, "visa": 1, "peugeot104": 1, "supercinq": 1, "mini": 1, "ami8": 1,
	"jn90": 1,
	"manta": 1, "mantab": 1,
	"countach": 1,
	"testarossa": 1,
	"camargue": 1,
	"renault20": 1,
	"renault30": 1, "renault25": 1, "espace": 1,
	"rancho": 1,
	"w116": 1,
	"mulsanne": 1,
	"f275": 1,
	"berliet770": 1,
	"mustang_marginal": 1,
	"panda": 1,
	"delta": 1,
	"rangerover": 1,
	"a310": 1,
	"xj6": 1,
	"xj12": 1,
	"a112": 1,
}
const WITH_PASSENGER := 0.6    ## So many of the taxis have one.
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

## Added to the number of an articulated bus for the patch under its rear part in `car_grounds`.
const REAR := 1 << 24

## All the cars of one kind.
class Fleet:
	var kind := ""
	var ride_height := 0.5
	var ground_data := Color.BLACK         ## (half_w, half_l, half_track/4, half_wb/4) for car_grounds.
	var detail: InstanceBatch              ## On rails / parked, within DETAIL_RANGE: simplified mid mesh + glass, no shadow.
	var close: InstanceBatch               ## Between DETAIL_RANGE and SHADOW_REACH: light far mesh, no shadow.
	var distant: InstanceBatch             ## Further away: tiny mesh, no shadow.
	var shadow: InstanceBatch              ## Within SHADOW_REACH: tiny shadow-only proxy for detail & close.
	var idle: Array[Vehicle] = []          ## Physics cars waiting to be used.
	var rear: Fleet = null                 ## The batches for what is behind the joint of articulated buses.

## An intersection in use: who has it, and who waits (first come, first served).
class Crossing:
	var holders: Array = []        ## [driver, junction, time granted]
	var queue: Array = []          ## [driver, junction, time last asked, time first asked]

var focus := Vector3.ZERO
var camera: Camera3D
var peds: PedestrianManager
var player_vehicle: Vehicle        ## The car the player drives, or null. The drivers get out of its way (AIDriver._avoid).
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
var _grid := {}                    ## Packed cell key (_cell_key) -> Array of RoadUser
var _obstacles := {}               ## Vehicle -> RoadUser, for cars without an AI driver.
var _fleets := {}                  ## kind -> Fleet
var car_grounds: InstanceBatch     ## Unified under-car dark patch batch for all detail-range instanced cars.
var _batches: Array[InstanceBatch] = []  ## Unique MultiMesh batches (flushed once per tick).
var _bounds_at := Vector3(INF, 0.0, 0.0)
var _cam_pos := Vector3.ZERO
var _cam_fwd := Vector3.FORWARD
var _has_cam := false

# The player's car in this tick. It is expected to go on along its present curve, no further than it needs to stop if it brakes.
var player_comes := false
var player_pos := Vector3.ZERO
var player_dir := Vector3.FORWARD
var player_speed := 0.0
var player_half := Vector3(0.92, 0.6, 2.3)
var _player_curve := 0.0           ## 1 / radius, positive to the right.
var _player_reach := 0.0

# The player's car while its siren is on (Vehicle.on_call): everybody lets it through (AIDriver._give_way, holds).
const SIREN_AHEAD := 70.0          ## The junctions it will come to within this distance are kept free for it (m)...
const SIREN_WAITS := 10.0          ## ...until it has stood still for so long (s): then it is where it is needed, and life goes on around it.
var siren: Vehicle = null          ## Null: there is none.
var siren_pos := Vector3.ZERO
var siren_dir := Vector3.FORWARD   ## Where its nose points, flat.
var siren_pace := 0.0              ## Its speed over the last second or so (m/s): it does not drop to 0 at once when it brakes.
var siren_still := 0.0             ## It has stood still for so long (s).
var _kept_free := {}               ## Key of a junction -> the arm by which it will get there (_arm_of).
var _ray: PhysicsRayQueryParameters3D


func _ready() -> void:
	rng.randomize()
	VehicleFactory.prepare_details()
	car_grounds = InstanceBatch.new(Look.under_car_unit_mesh(), "CarGrounds", false, 64)
	add_child(car_grounds.node)
	_batches.append(car_grounds)
	var shared_batches := {}       ## model -> [detail, close, distant, shadow] so that kinds with the same model share its MultiMeshes.
	for kind: String in VehicleFactory.KINDS:
		MetroTicket.tell(VehicleFactory.KINDS.size() + _fleets.size(), VehicleFactory.KINDS.size() * 2)
		var f := Fleet.new()
		_fleets[kind] = f
		f.kind = kind
		f.ride_height = VehicleFactory.ride_height(kind)
		var pr := VehicleFactory.preset_of(kind)
		f.ground_data = Color(float(pr["width"]) * 0.5, float(pr["length"]) * 0.5, float(pr["track"]) * 0.125, float(pr["wheelbase"]) * 0.125)
		var model: String = pr["model"]
		if shared_batches.has(model):
			var b: Array = shared_batches[model]
			f.detail = b[0]
			f.close = b[1]
			f.distant = b[2]
			f.shadow = b[3]
		else:
			_add_batches(f, kind)
			shared_batches[model] = [f.detail, f.close, f.distant, f.shadow]
		if pr.has("rear"):
			var rp := VehicleFactory.preset_of(pr["rear"])
			f.rear = Fleet.new()
			f.rear.ground_data = Color(float(rp["width"]) * 0.5, float(rp["length"]) * 0.5, float(rp["track"]) * 0.125, float(rp["middle"]) * 0.25)
			_add_batches(f.rear, pr["rear"])
		for i in int(POOL[kind]):
			var v := VehicleFactory.create(kind, VehicleFactory.default_color(kind))
			add_child(v)
			_shelve(v)


func _add_batches(f: Fleet, kind: String) -> void:
	var title: String = (VehicleFactory.preset_of(kind)["model"] as String).capitalize()
	f.detail = InstanceBatch.new(VehicleFactory.detail_mesh(kind), "Detail" + title, false)
	f.close = InstanceBatch.new(VehicleFactory.far_mesh(kind), "Close" + title, false)
	f.distant = InstanceBatch.new(VehicleFactory.distant_mesh(kind), "Distant" + title, false)
	f.shadow = InstanceBatch.new(VehicleFactory.distant_mesh(kind), "Shadow" + title, false)
	f.shadow.node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	for b: InstanceBatch in [f.detail, f.close, f.distant, f.shadow]:
		add_child(b.node)
		_batches.append(b)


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
	_look_at_player()
	_look_for_siren(delta)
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
				if ai.roll(delta * every):
					_grid_update(ai)
					ai.write_rail(ai.rail, ai.fleet.shadow if ai.has_shadow else null, car_grounds if ai.has_ground else null)
					if ai.rear != null:
						ai.rear_rail.move(ai.id, ai.rear.place)
						if ai.has_shadow:
							ai.fleet.rear.shadow.move(ai.id, ai.rear.place)
						if ai.has_ground:
							car_grounds.move(REAR + ai.id, ai.rear.middle_place())
	if _tick_count % 10 == 7:
		_review_parked()
	if drivers.size() < target_count:
		_try_spawn(false)
	flush_fleets()


func _look_at_player() -> void:
	player_comes = false
	var v := player_vehicle
	if v == null or v.flight != null or v.below:
		return
	var vel := v.linear_velocity
	vel.y = 0.0
	player_speed = vel.length()
	if player_speed < 5.0:
		return
	player_comes = true
	player_pos = v.global_position
	player_dir = vel / player_speed
	player_half = v.half_extents
	_player_curve = clampf(-v.angular_velocity.y / player_speed, -0.12, 0.12)
	_player_reach = minf(100.0, 0.8 / maxf(absf(_player_curve), 0.001))      # nobody drives in circles
	if v.braking and not v.reversing:
		_player_reach = minf(_player_reach, player_speed * player_speed / 14.0)


## Where the player's car will be in `t` seconds.
func player_at(t: float) -> Vector3:
	var way := minf(player_speed * t, _player_reach)
	var side := 0.5 * _player_curve * way * way
	return Vector3(player_pos.x + player_dir.x * way - player_dir.z * side, player_pos.y, player_pos.z + player_dir.z * way + player_dir.x * side)


func _look_for_siren(delta: float) -> void:
	var v := player_vehicle
	if v == null or not v.on_call or v.flight != null or v.below:
		if siren != null:
			siren = null
			_kept_free.clear()
		return
	var fast := absf(v.linear_velocity.dot(v.heading()))
	if siren != v:
		siren = v
		siren_still = 0.0
		siren_pace = fast
	siren_pos = v.global_position
	siren_dir = v.heading()
	siren_pace = lerpf(siren_pace, fast, minf(delta, 1.0))
	siren_still = siren_still + delta if fast < 0.5 else 0.0
	if siren_still > SIREN_WAITS:
		_kept_free.clear()
	elif _tick_count % 10 == 3:
		_look_where_siren_goes()


## Fills _kept_free with the next junctions on its way.
func _look_where_siren_goes() -> void:
	_kept_free.clear()
	var d := Vector2i(1 if siren_dir.x > 0.0 else -1, 0) if absf(siren_dir.x) > absf(siren_dir.z) else Vector2i(0, 1 if siren_dir.z > 0.0 else -1)
	var to := City.dir3(d)
	var i := Vector2i(roundi(siren_pos.x / City.BLOCK), roundi(siren_pos.z / City.BLOCK))
	if (City.intersection_pos(i) - siren_pos).dot(to) < -City.ROAD_HALF:
		i += d
	if City.intersection_valid(i) and (City.intersection_pos(i) - siren_pos).dot(to) < SIREN_AHEAD:
		_kept_free[i] = d


## Which way a driver comes to a junction, as _kept_free has it.
func _arm_of(j: AIDriver.Junction) -> Variant:
	return j.entry


## Must a driver wait at this junction for the siren? Those in the same street ahead of it may go on: they are in its way.
func holds(j: AIDriver.Junction) -> bool:
	return _kept_free.has(j.key) and _kept_free[j.key] != _arm_of(j)


## How far one can go to the left (x) and to the right (y) of `a` before there is a curb, a wall or a parked car, and the same at `b` (z and w), up to `most` metres.
func room_beside(a: Vector3, b: Vector3, most: float) -> Vector4:
	const STEP := 0.3
	var way := b - a
	way.y = 0.0
	var length := way.length()
	if length < 0.1:
		return Vector4.ZERO
	way /= length
	var right := Vector3(-way.z, 0.0, way.x)
	var parked := _room_between_parked(a, way, length, most)
	var room := Vector4(parked.x, parked.y, parked.x, parked.y)
	if _ray == null:
		_ray = PhysicsRayQueryParameters3D.new()
		_ray.collision_mask = Layers.WORLD
	var space := get_world_3d().direct_space_state
	for end in 2:
		var on := a if end == 0 else b
		var height := City.ground_height(on.x, on.z)
		var here := absf(height - on.y) < 1.5      # on a viaduct or in a tunnel the ground is another street
		for side in 2:
			var out := right if side == 1 else -right
			var far := parked[side]
			_ray.from = on + Vector3.UP * 0.5
			_ray.to = _ray.from + out * far
			var hit := space.intersect_ray(_ray)
			if not hit.is_empty():
				far = Vector2(hit.position.x - on.x, hit.position.z - on.z).length()
			var last := height
			var k := STEP * 2.0      # the lane itself is even
			while here and k < far:
				var next := City.ground_height(on.x + out.x * k, on.z + out.z * k)
				if absf(next - last) > 0.05:      # a curb is a step, a sloping street is not
					far = k - STEP
					for part: float in [0.5, 0.25, 0.125]:      # where exactly?
						var there := far + STEP * part
						if absf(City.ground_height(on.x + out.x * there, on.z + out.z * there) - last) <= 0.05:
							far = there
					break
				last = next
				k += STEP
			room[end * 2 + side] = far
	return room


func _room_between_parked(_from: Vector3, _way: Vector3, _length: float, most: float) -> Vector2:
	return Vector2(most, most)


## How far a car can move to the left (x) and to the right (y) before it touches another one, and how far behind it somebody waits in the middle of a junction (z).
## Who comes the other way and drives does not count: they are gone in a moment.
func gap_around(me: AIDriver, way: Vector3) -> Vector3:
	var gap := Vector3(INF, INF, INF)
	var cx0 := floori((me.pos.x - 18.0) / CELL)
	var cx1 := floori((me.pos.x + 18.0) / CELL)
	var cz0 := floori((me.pos.z - 18.0) / CELL)
	var cz1 := floori((me.pos.z + 18.0) / CELL)
	for cz in range(cz0, cz1 + 1):
		var row := (cz + 32768) * 65536 + 32768
		for cx in range(cx0, cx1 + 1):
			var list: Variant = _grid.get(row + cx)
			if list == null:
				continue
			for u: RoadUser in list:
				if u == me or u == me.rear or u.vehicle == siren or absf(u.pos.y - me.pos.y) > 3.0:
					continue
				var dot := u.fwd.x * way.x + u.fwd.z * way.z
				if dot < -0.5 and u.speed > 1.0:
					continue
				var across := absf(u.fwd.x * way.z - u.fwd.z * way.x)
				var rx := u.pos.x - me.pos.x
				var rz := u.pos.z - me.pos.z
				var along := rx * way.x + rz * way.z
				var half := me.half_length + u.half_length * absf(dot) + u.half_width * across
				var off := rz * way.x - rx * way.z
				if along < -half and dot > 0.5 and absf(off) < 1.5 and u is AIDriver and not (u as AIDriver).pending.is_empty() and (u as AIDriver).pending[0].entered:
					gap.z = minf(gap.z, -along - half)
				if along < -half - 0.5 or along > half + 3.0:
					continue
				var free := maxf(absf(off) - me.half_width - u.half_width * absf(dot) - u.half_length * across, 0.0)
				if off > 0.0:
					gap.y = minf(gap.y, free)
				else:
					gap.x = minf(gap.x, free)
	return gap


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


## Takes all cars off the streets except those that are kept, before the player turns up somewhere else.
func clear() -> void:
	for i in range(drivers.size() - 1, -1, -1):
		if not drivers[i].pinned:
			_remove_driver(drivers[i], i)
	for i in range(cars.size() - 1, -1, -1):
		if cars[i].controller == null and not kept.has(cars[i]):
			_release_vehicle(cars[i])


# --- Near and far ----------------------------------------------------------------

func _review_near(ai: AIDriver, index: int) -> void:
	if ai.gone:
		if ai.pinned:
			_turn_back(ai)
		else:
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
		if not crashed and _unseen(ai):
			_remove_driver(ai, index)
			return
		# Leave crashed wrecks where they landed; only abandon non-crashed cars if forced.
		ai.vehicle.reset_inputs(true)
		ai.leave_wheel()
		_grid_remove(ai)
		drivers.remove_at(index)
		return
	var d := ai.pos.distance_to(focus)
	var cam_d := ai.pos.distance_to(_cam_pos) if _has_cam else d
	ai.vehicle.animate_wheels = cam_d < VehicleFactory.MID_RANGE + ai.vehicle.furthest() + 2.0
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
	if d2 > despawn_distance * despawn_distance or ai.gone or (ai.gave_up and _unseen(ai)):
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
		if _physics_blocked(ai.pos, ai.fwd, ai.half_length, ai.half_width) \
				or ai.rear != null and _physics_blocked(ai.rear.pos, ai.rear.fwd, ai.rear.half_length, ai.rear.half_width):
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


## The road ends for the demo's driver. In the invented city none does.
func _turn_back(ai: AIDriver) -> void:
	ai.gone = false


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
		if v.stored:                      # in a tunnel that isn't there now (RailTunnel)
			if not kept.has(v):
				_release_vehicle(v)
			continue
		var u: RoadUser = _obstacles.get(v)
		if u == null:
			u = RoadUser.new()
			u.vehicle = v
			u.half_length = v.half_extents.z
			u.half_width = v.half_extents.x
			u.rear = v.rear
			if v.rear != null:
				v.rear.vehicle = v
			_obstacles[v] = u
		u.sync()
		_grid_update(u)
		var d := u.pos.distance_to(focus)
		# There is no ground collision further out, so the car must not move there. When the player flies, the focus stays below.
		v.process_mode = Node.PROCESS_MODE_DISABLED if d > 150.0 and not v.occupied else Node.PROCESS_MODE_INHERIT
		if kept.has(v):
			v.visible = d < 500.0
		elif u.pos.y < -6.0 or d > despawn_distance or (d > 60.0 and _unseen(u)):
			_release_vehicle(v)


func _shorter(p: Vector3) -> float:
	return UNSEEN if camera != null and not camera.is_position_in_frustum(p) else 0.0


func _hidden(p: Vector3) -> bool:
	return camera == null or not camera.is_position_in_frustum(p)


## Hidden from one end to the other.
func _unseen(u: RoadUser) -> bool:
	return _hidden(u.pos) and (u.rear == null or _hidden(u.rear.pos))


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
	v.lamp_switch = Vehicle.Lamps.AUTO
	_shelve(v)


func _shelve(v: Vehicle) -> void:
	if v.door != null:
		v.door.remove()
	v.visible = false
	v.stored = false
	v.tunnel_at = -1.0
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
	ai.rail.add(ai.id, xf, Color(ai.paint.r, ai.paint.g, ai.paint.b, Vehicle.HIRED + 0.5 if ai.hired else 0.5))
	var want_shadow := target != ai.fleet.distant
	if ai.rear != null:
		_show_rear(ai, want_shadow)
	if want_shadow and not ai.has_shadow:
		ai.fleet.shadow.add(ai.id, xf, Color.WHITE)
		ai.has_shadow = true
	elif not want_shadow and ai.has_shadow:
		ai.fleet.shadow.remove(ai.id)
		ai.has_shadow = false
	var want_ground := target == ai.fleet.detail
	if want_ground and not ai.has_ground:
		car_grounds.add(ai.id, xf, ai.fleet.ground_data)
		if ai.rear != null:
			car_grounds.add(REAR + ai.id, ai.rear.middle_place(), ai.fleet.rear.ground_data)
		ai.has_ground = true
	elif not want_ground and ai.has_ground:
		_drop_ground(ai)


## The same for what is behind its joint.
func _show_rear(ai: AIDriver, want_shadow: bool) -> void:
	var r := ai.fleet.rear
	if ai.rear_rail != null:
		ai.rear_rail.remove(ai.id)
	ai.rear_rail = r.detail if ai.rail == ai.fleet.detail else (r.close if ai.rail == ai.fleet.close else r.distant)
	ai.rear_rail.add(ai.id, ai.rear.place, Color(ai.paint.r, ai.paint.g, ai.paint.b, 0.5))
	if want_shadow and not ai.has_shadow:
		r.shadow.add(ai.id, ai.rear.place, Color.WHITE)
	elif not want_shadow and ai.has_shadow:
		r.shadow.remove(ai.id)


func _leave_rail(ai: AIDriver) -> void:
	ai.rail.remove(ai.id)
	ai.rail = null
	if ai.rear != null:
		ai.rear_rail.remove(ai.id)
		ai.rear_rail = null
		if ai.has_shadow:
			ai.fleet.rear.shadow.remove(ai.id)
	if ai.has_shadow:
		ai.fleet.shadow.remove(ai.id)
		ai.has_shadow = false
	if ai.has_ground:
		_drop_ground(ai)


func _drop_ground(ai: AIDriver) -> void:
	car_grounds.remove(ai.id)
	if ai.rear != null:
		car_grounds.remove(REAR + ai.id)
	ai.has_ground = false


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

static func _cell_key(cx: int, cz: int) -> int:
	return (cz + 32768) * 65536 + (cx + 32768)


func _cell_of(p: Vector3) -> int:
	return _cell_key(floori(p.x / CELL), floori(p.z / CELL))


## Files `u` under the cell it is in now.
func _grid_update(u: RoadUser) -> void:
	var c := _cell_of(u.pos)
	if c != u.cell:
		_grid_remove(u)
		u.cell = c
		var list: Variant = _grid.get(c)
		if list != null:
			(list as Array).append(u)
		else:
			_grid[c] = [u]
	if u.rear != null:      # last: _grid_remove takes it out, too
		_grid_update(u.rear)


func _grid_remove(u: RoadUser) -> void:
	if u.rear != null:
		_grid_remove(u.rear)
	if u.cell == -1:
		return
	var list: Variant = _grid.get(u.cell)
	if list != null:
		(list as Array).erase(u)
		if (list as Array).is_empty():
			_grid.erase(u.cell)
	u.cell = -1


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
	car_grounds.mm.custom_aabb = detail_box
	for fleet: Fleet in _fleets.values():
		var f := fleet
		while f != null:
			f.detail.mm.custom_aabb = detail_box
			f.close.mm.custom_aabb = close_box
			f.shadow.mm.custom_aabb = close_box
			f.distant.mm.custom_aabb = far_box
			f = f.rear


## Free distance between `me` and the next car along its upcoming path (follows bends & turns).
## When `rails_only` is true (physics car supplementing _sense()), skips cars that already have physics bodies.
func gap_ahead_driver(me: AIDriver, rails_only := false) -> float:
	var reach := 10.0 + maxf(me.speed, 0.0) * 1.8 + me.half_length
	var s1 := minf(6.5, reach)
	var s2 := minf(15.0, reach)
	me._fill_ahead(s1, s2, reach)
	var p1 := me._pa1
	var p2 := me._pa2
	var p3 := me._pa3
	# Fast path: on straight/gently curving roads (lateral deviation < 0.35 m), one corridor scan covers the whole reach.
	var cdx := p3.x - me.pos.x
	var cdz := p3.z - me.pos.z
	var cl := sqrt(cdx * cdx + cdz * cdz)
	if cl >= 0.2:
		var ux := cdx / cl
		var uz := cdz / cl
		var dev1 := absf((p1.x - me.pos.x) * uz - (p1.z - me.pos.z) * ux)
		var dev2 := absf((p2.x - me.pos.x) * uz - (p2.z - me.pos.z) * ux)
		if dev1 < 0.35 and dev2 < 0.35:
			return _gap_corridor(me, me.pos, ux, uz, cl + 4.0, 0.0, true, rails_only)
	var best := _gap_segment(me, me.pos, p1, 0.0, 1.5, true, rails_only)
	if best < s1 or reach <= s1 + 0.5:
		return best
	best = minf(best, _gap_segment(me, p1, p2, s1, 2.0, false, rails_only))
	if best < s2 or reach <= s2 + 0.5:
		return best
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
	const PAD := 5.0      # from the middle of a car or a bus to what is in the way
	var end_x := origin.x + dx * max_along
	var end_z := origin.z + dz * max_along
	var cx0 := floori((minf(origin.x, end_x) - PAD) / CELL)
	var cx1 := floori((maxf(origin.x, end_x) + PAD) / CELL)
	var cz0 := floori((minf(origin.z, end_z) - PAD) / CELL)
	var cz1 := floori((maxf(origin.z, end_z) + PAD) / CELL)
	var min_ahead := -0.3 if first_seg else -1.0
	var best := INF
	var grid := _grid
	for cz in range(cz0, cz1 + 1):
		var row := (cz + 32768) * 65536 + 32768
		for cx in range(cx0, cx1 + 1):
			var list: Variant = grid.get(row + cx)
			if list == null:
				continue
			for u: RoadUser in list:
				if u == me or u == me.rear or absf(u.pos.y - me.pos.y) > 3.5:
					continue
				if rails_only and u.vehicle != null:
					continue
				if u.over > 0.0:
					best = minf(best, _gap_to_long(me, u, origin, dx, dz, min_ahead, max_along) + base_dist)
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


## The same up to a bus: three boxes as long as a car, one behind the other. A single one would also block the lanes beside a bus that turns.
func _gap_to_long(me: RoadUser, u: RoadUser, origin: Vector3, dx: float, dz: float, min_ahead: float, max_along: float) -> float:
	var half := u.half_length / 3.0
	var dot := u.fwd.x * dx + u.fwd.z * dz
	var along := absf(dot)
	var across := absf(u.fwd.x * dz - u.fwd.z * dx)
	var width_lim := me.half_width + u.half_width + 0.15 if dot < -0.5 else me.half_width + 0.32 + u.half_width * along + half * across
	var best := INF
	for i in range(-1, 2):
		var rx := u.pos.x + u.fwd.x * half * 2.0 * i - origin.x
		var rz := u.pos.z + u.fwd.z * half * 2.0 * i - origin.z
		var ahead := rx * dx + rz * dz
		var lat := absf(rx * dz - rz * dx)
		if ahead > min_ahead and ahead <= max_along and lat < width_lim:
			# Beside me already, in the next lane: two buses would wait for each other for ever.
			if dot > 0.7 and lat > me.half_width + u.half_width - 0.3 and ahead - half < me.half_length - 0.5:
				continue
			best = minf(best, ahead - me.half_length - half * along - u.half_width * across)
	return best


func _physics_blocked(pos: Vector3, fwd: Vector3, hl: float, hw: float) -> bool:
	var beside := 0.25 if hl < RoadUser.CAR_HALF else 0.08      # a bus has no more than that in some streets
	for v in cars:
		if absf(v.global_position.y - pos.y) > 2.5:
			continue
		var near := hl + v.furthest() + 2.0
		if v.global_position.distance_squared_to(pos) > near * near:
			continue
		if v.overlaps(pos, fwd, hl + 0.4, hw + beside):
			return true
	return _extra_physics_blocked(pos, fwd, hl, hw)


func _extra_physics_blocked(_pos: Vector3, _fwd: Vector3, _hl: float, _hw: float) -> bool:
	return false


static func _boxes_overlap(ap: Vector3, af3: Vector3, al: float, aw: float, bp: Vector3, bf3: Vector3, bl: float, bw: float) -> bool:
	var afx := af3.x
	var afz := af3.z
	var afl := sqrt(afx * afx + afz * afz)
	if afl > 1e-4:
		var inv := 1.0 / afl
		afx *= inv
		afz *= inv
	else:
		afx = 0.0
		afz = -1.0
	var bfx := bf3.x
	var bfz := bf3.z
	var bfl := sqrt(bfx * bfx + bfz * bfz)
	if bfl > 1e-4:
		var inv := 1.0 / bfl
		bfx *= inv
		bfz *= inv
	else:
		bfx = 0.0
		bfz = -1.0
	var rx := bp.x - ap.x
	var rz := bp.z - ap.z
	var c := absf(afx * bfx + afz * bfz)
	var s := absf(afx * bfz - afz * bfx)
	if absf(rx * afx + rz * afz) >= al + bl * c + bw * s:
		return false
	if absf(-rx * afz + rz * afx) >= aw + bl * s + bw * c:
		return false
	if absf(rx * bfx + rz * bfz) >= bl + al * c + aw * s:
		return false
	if absf(-rx * bfz + rz * bfx) >= bw + al * s + aw * c:
		return false
	return true


func _occupied(pos: Vector3, radius: float) -> bool:
	var cx0 := floori((pos.x - radius) / CELL)
	var cx1 := floori((pos.x + radius) / CELL)
	var cz0 := floori((pos.z - radius) / CELL)
	var cz1 := floori((pos.z + radius) / CELL)
	var r2 := radius * radius
	var grid := _grid
	for cz in range(cz0, cz1 + 1):
		var row := (cz + 32768) * 65536 + 32768
		for cx in range(cx0, cx1 + 1):
			var list: Variant = grid.get(row + cx)
			if list == null:
				continue
			for u: RoadUser in list:
				if u.pos.distance_squared_to(pos) < r2:
					return true
	return false


# --- Intersections -----------------------------------------------------------------

## Asks for an intersection. Cars whose paths do not cross may share it; nobody
## overtakes a waiting car they are in conflict with (_their_turn).
func request(j: AIDriver.Junction, who: AIDriver) -> bool:
	if not is_free(j, who):
		return false
	take(j, who)
	return true


## May this driver go now? `queues`: if not, they get a place in the queue, and nobody who comes later and is in their way goes first.
func is_free(j: AIDriver.Junction, who: AIDriver, queues := true) -> bool:
	var c: Crossing = _crossings.get(j.key)
	if c == null:
		if not queues:
			return not _exit_blocked(j, who)
		c = Crossing.new()
		_crossings[j.key] = c
	var taken := 0.0      # of the way out, by those who are on their way there
	for i in range(c.holders.size() - 1, -1, -1):
		var h: Array = c.holders[i]
		var hd: AIDriver = h[0]
		var hj: AIDriver.Junction = h[1]
		if hd == who:
			return true
		var age := time - float(h[2])
		var stale := hd.gone or hd.gave_up or not (hd.pending.has(hj) or hd.clearing.has(hj))
		if stale or (not hj.entered and not hj.ahead and age > 4.5) or age > _patience(hd):
			hj.granted = false
			c.holders.remove_at(i)
		elif not _compatible(hj, j) and not _past(hd, hj, j):
			return queues and _wait(c, j, who)
		else:
			taken += _takes_room(hd, hj, j)
	if not queues:
		return not _exit_blocked(j, who, taken)
	for i in range(c.queue.size() - 1, -1, -1):
		if time - float(c.queue[i][2]) >= 1.0:
			c.queue.remove_at(i)
	var their_turn := _their_turn(j)
	for q: Array in c.queue:
		if q[0] == who:
			break
		if not _compatible(q[1], j) and time - float(q[3]) >= their_turn:
			return _wait(c, j, who)
	# Do not enter when the way out is jammed (searches neighboring cells too).
	return not _exit_blocked(j, who, taken) or _wait(c, j, who)


## So long the others leave a junction to a driver who stands in it (s).
func _patience(d: AIDriver) -> float:
	return 14.0 if d.over == 0.0 else 35.0


func take(j: AIDriver.Junction, who: AIDriver) -> void:
	var c: Crossing = _crossings.get(j.key)
	if c == null:
		c = Crossing.new()
		_crossings[j.key] = c
	_unqueue(c, who)
	for h: Array in c.holders:
		if h[0] == who and h[1] == j:
			return
	c.holders.append([who, j, time])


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


func _exit_blocked(j: AIDriver.Junction, who: AIDriver, taken := 0.0) -> bool:
	var out_info := _way_out_dir(j)
	var out: Vector3 = out_info[0]
	var dir: Vector3 = out_info[1]
	var room := 7.0 + taken + who.over * 2.0 + (who.rear.trail if who.rear != null else 0.0)      # a bus needs more of it
	var wide := room + 1.0 + (3.0 if who.over > 0.0 else 0.0)
	var cx0 := floori((out.x - wide) / CELL)
	var cx1 := floori((out.x + wide) / CELL)
	var cz0 := floori((out.z - wide) / CELL)
	var cz1 := floori((out.z + wide) / CELL)
	var grid := _grid
	for cz in range(cz0, cz1 + 1):
		var row := (cz + 32768) * 65536 + 32768
		for cx in range(cx0, cx1 + 1):
			var list: Variant = grid.get(row + cx)
			if list == null:
				continue
			for u: RoadUser in list:
				if u == who or u == who.rear or u.speed >= 2.0 or absf(u.pos.y - out.y) > 3.0:
					continue
				var rx := u.pos.x - out.x
				var rz := u.pos.z - out.z
				var d2 := rx * rx + rz * rz
				if d2 < 2.1 * 2.1:
					return true
				var along := rx * dir.x + rz * dir.z
				var lat := absf(rx * dir.z - rz * dir.x)
				if along >= -2.5 - u.over and along <= room + u.over and lat < 1.65:
					return true
	return false


func _wait(c: Crossing, j: AIDriver.Junction, who: AIDriver) -> bool:
	for q: Array in c.queue:
		if q[0] == who:
			q[2] = time
			return false
	c.queue.append([who, j, time, time])
	return false


func _unqueue(c: Crossing, who: AIDriver) -> void:
	for i in range(c.queue.size() - 1, -1, -1):
		if c.queue[i][0] == who:
			c.queue.remove_at(i)


## Just past the junction, where the car will go: [position, exit_dir].
func _way_out_dir(j: AIDriver.Junction) -> Array:
	var d := City.dir3(j.exit)
	return [j.center + d * (City.ROAD_HALF + 5.5) + City.right3(j.exit) * j.lane_out, d]


## How much of the way out behind the junction (m) `who`, who is on it for `a`, will take from those who come for `b`.
func _takes_room(_who: AIDriver, _a: AIDriver.Junction, _b: AIDriver.Junction) -> float:
	return 0.0


## How long a car has to wait before a junction until those who come later must let it go first (s).
func _their_turn(_j: AIDriver.Junction) -> float:
	return 0.0


## True when `who`, who is on the junction for `a`, is no longer in the way of anybody who comes for `b`, although their ways cross.
func _past(_who: AIDriver, _a: AIDriver.Junction, _b: AIDriver.Junction) -> bool:
	return false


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


## True when a car is about to use the crosswalk on side `arm` of the intersection, or a siren comes.
func arm_busy(key: Vector2i, arm: Vector2i) -> bool:
	if _kept_free.has(key):
		return true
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
	if p.has("rear"):
		ai.rear = RearSection.of(VehicleFactory.preset_of(p["rear"]), ai.half_length)
	ai.hired = p.has("back_seat") and rng.randf() < WITH_PASSENGER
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
