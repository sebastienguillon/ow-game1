class_name AIDriver
extends RoadUser
## Drives one car through the road grid like city traffic.
##
## The route is a polyline of waypoints, extended one block at a time. At each
## intersection the driver picks straight, right or left, changes lane beforehand
## when needed, and asks the TrafficManager for the intersection (a 4-way stop).
##
## Near the player the driver steers a physics Vehicle: drive(). Further away the
## car is on rails and simply rolls along the same path: roll(), about 30 times
## cheaper. think() makes the decisions for both. The TrafficManager calls all of
## these and moves the car between the two modes.

const BRAKE_DECEL := 4.0
const STOP_GAP := 3.0
const RAIL_ACCEL := 2.8
const RAIL_DECEL := 7.0
const BUS_ACCEL := 1.3
const LANE_POINTS := 8.0       ## Waypoint spacing along a road (m).
const BACK_UP_AFTER := 2.5     ## How long a driver pushes against something before backing away from it (s)...
const BACK_UP_FOR := 2.0       ## ...for how long (s)...
const BACK_UP_SPEED := 2.5     ## ...and how fast (m/s).
const LOOK_OUT := 3.0          ## Drivers see a crash with the player coming so long before (s)...
const SURPRISE := 1.3          ## ...or only so long, if the player is not in their way yet...
const ALARM := 0.8             ## ...and stay alarmed for so long after the danger is over.
const SWERVE_SPEED := 9.0      ## They slow down to this while they swerve (m/s): a car that crawls gets nowhere sideways.
const BACK_SPEED := 2.5        ## Once the player is past, they return to their path so fast (m/s): at 1.5 some were still 1.8 m beside it at the next corner, and hit a post.
const FARTHEST_ASIDE := 3.4    ## They swerve no further from their path than this (m).
const HEARD := 75.0            ## They hear a siren in their street from here (m)...
const HURRY := 1.25            ## ...go so much faster where there is no room to let it pass...
const PULL_OVER := 4.5         ## ...go so fast while they move aside for it (m/s)...
const MAKE_ROOM := 6.5         ## ...and so fast once they are there, as long as nobody has to stop (m/s)...
const TO_CURB := 0.3           ## ...up to this distance from the curb or the parked cars (m)...
const STAND_ASIDE := 12.0      ## ...wait there no longer than this (s)...
const GO_ON := 5.0             ## ...and then drive on for so long (s): something must be holding it up.
const TRIES := 4               ## So many times, then the driver gives up.
const SQUEEZE_AFTER := 6.0     ## Held for so long (s) by what stands before the car's nose but not in its way, the driver creeps past it...
const SQUEEZE_FOR := 3.0       ## ...for this long (s)...
const SQUEEZE_SPEED := 1.5     ## ...and this fast (m/s).

## An intersection on the route.
class Junction:
	var key: Vector2i
	var center: Vector3
	var entry: Vector2i        ## Direction of travel coming in...
	var exit: Vector2i         ## ...and going out.
	var lane_in: float         ## Lateral offsets from the road centerlines.
	var lane_out: float
	var entered := false
	var granted := false
	var ahead := false         ## Granted together with the one before it, because there is no room to wait in between.

var traffic: TrafficManager
var id := 0
var kind := "landau"
var paint := Color.WHITE
var hired := false           ## A taxi with a passenger.
var fleet: TrafficManager.Fleet  ## The cars of the same kind.
var rail: InstanceBatch      ## What draws the car while it is on rails...
var rear_rail: InstanceBatch  ## ...and its rear section, if it has one.
var has_shadow := false      ## True while this rail car has an active shadow proxy in fleet.shadow.
var has_ground := false      ## True while this rail car has an active under-car patch in traffic.car_grounds.
var think_every := 6         ## Ticks between decisions on rails.
var roll_every := 1          ## Ticks between rail movement updates (1 near, 2 mid, 4 far/behind).
var pinned := false          ## Never put on rails or removed (the player's car in demo mode).

var path := PackedVector3Array()
var limits := PackedFloat32Array()
var seg := 0                 ## The car is between path[seg] and path[seg + 1].
var from_i := Vector2i.ZERO  ## Intersection the planned route last left from.
var dir := Vector2i(1, 0)
var lane := 0
var cruise := 12.0
var pending: Array[Junction] = []      ## Intersections ahead on the route.
var clearing: Array[Junction] = []     ## Those behind that the tail of a bus is still in.
var target_speed := 0.0

var gave_up := false
var give_up_reason := ""
var stuck_time := 0.0
var wait_time := 0.0
var halted := false         ## Somebody is at the door: the car stops.
var held := 0.0              ## For how long something in front, and only that, has kept the car standing (s).
var patience := 40.0          ## Longest wait (s) before giving up.
var gone := false            ## At the end of the map: take the car away.
var backing := 0.0           ## The car goes on backing up for so long (s).
var _tries := 0              ## How often it has, since it last drove freely.
var _squeeze := 0.0          ## For so long (s) the driver only looks along the path, not straight ahead.

# The player comes straight at the car (see _avoid)
var alarm := 0.0             ## More than 0 while the driver fears a crash: they brake, honk and swerve.
var _aside := 0.0            ## How far the car drives beside its path at present (m, to the right)...
var _aside_to := 0.0         ## ...and how far it should.
var _clears := false         ## That is enough to let the player pass.
var _threat := 0.0           ## For so long the driver has seen it coming (s).
var _crash_side := 0.0       ## Where the player would be then: so far to the right of the path.
var _crash_ahead := 0.0      ## So far along the path (m).
var _crash_width := 0.0      ## How far apart the middles of both cars must be to pass.
var _head_on := false

# A siren behind the car, or coming towards it (see _give_way)
var _hears := 0.0            ## The driver has heard it for so long (s).
var _followed := false       ## Another driver waits behind this one in the middle of a junction.
var _no_room := false        ## The street is too narrow or too full here to let it pass...
var _in_its_way := false     ## ...and this car is right in front of it: on to where there is room, past red lights too.
var _look_in := 0.0          ## Time until the driver looks for room again (s).
var _widens := 0.0           ## The path moves away from the curb on that side, by so much per metre: a lane shifts, or the driver was about to change lanes.
var _stood := 0.0            ## For so long the car has stood at the side for it (s).

# On rails
var _seg_t := 0.0            ## Distance traveled along the current segment.
var _seg_len := 1.0
var _seg_dir := Vector3.FORWARD
var _drift := Vector3.ZERO   ## Lateral error left over from physics; fades out.
var _pa1 := Vector3.ZERO     ## Scratch points filled by _fill_ahead() for gap_ahead_driver().
var _pa2 := Vector3.ZERO
var _pa3 := Vector3.ZERO

static var _probe: BoxShape3D
static var _wide_probe: BoxShape3D
static var _query: PhysicsShapeQueryParameters3D


## Starts `along` meters after intersection `from`, heading `d`, in lane `l`
## (0 inner, 1 outer).
func setup(tm: TrafficManager, from: Vector2i, d: Vector2i, l: int, along := 0.0) -> void:
	traffic = tm
	from_i = from
	dir = d
	lane = l
	cruise = tm.rng.randf_range(10.0, 14.5)
	_plan_segment()
	_plan_segment()
	pos = City.intersection_pos(from) + City.dir3(d) * along + City.right3(d) * City.lane_offset(l)
	fwd = City.dir3(d)
	_advance()
	board_rails()
	if rear != null:
		rear.straighten(rail_transform())


## Takes over a physics car.
func take_wheel(v: Vehicle) -> void:
	vehicle = v
	v.controller = self
	v.hired = hired
	v.on_call = false
	v.lamp_switch = Vehicle.Lamps.AUTO
	if rear != null:
		v.rear = rear
		rear.vehicle = v
		v.rear_view.settle(v, v.on_road())
		v.rear_view.reset_physics_interpolation()
	v.brake_reverses = false
	v.reset_inputs()
	v.settle_lamps()
	v.refresh_lights()


func leave_wheel() -> void:
	if vehicle != null and is_instance_valid(vehicle) and vehicle.controller == self:
		vehicle.controller = null
		vehicle.hired = false
		if rear != null:
			vehicle.rear = rear.twin()
			rear.vehicle = null
		vehicle.braking = false
		vehicle.refresh_lights()
	vehicle = null
	halted = false
	backing = 0.0
	_squeeze = 0.0
	alarm = 0.0
	_threat = 0.0
	_aside = 0.0
	_aside_to = 0.0
	_hears = 0.0
	_in_its_way = false


func give_up(reason: String) -> void:
	gave_up = true
	give_up_reason = reason
	release_junctions()


func try_again() -> void:
	gave_up = false
	stuck_time = 0.0
	wait_time = 0.0
	_tries = 0
	for j in pending:
		j.granted = false


func release_junctions() -> void:
	for j in pending:
		traffic.release(j.key, self)
	for j in clearing:
		traffic.release(j.key, self)
	clearing.clear()


# --- Decisions -----------------------------------------------------------------

## Updates target_speed. Called a few times per second, `delta` seconds apart.
func think(delta: float) -> void:
	if path.size() - seg < 14:
		_plan_segment()
	if seg > 60:
		_trim()
	var gap := minf(_sense(), traffic.gap_ahead_driver(self, true)) if vehicle != null else traffic.gap_ahead_driver(self)
	var stop := _junction_limit(gap, delta)
	var target := minf(_speed_limit_ahead() * (HURRY if _in_its_way else 1.0), stop)
	if gap < INF:
		var lead := maxf(speed, 0.0) * delta * 0.85 if vehicle == null else 0.0
		target = minf(target, sqrt(2.0 * BRAKE_DECEL * maxf(gap - STOP_GAP - lead, 0.0)))
	if _squeeze > 0.0:
		_squeeze -= delta
		target = minf(target, SQUEEZE_SPEED)
	if vehicle != null:
		target = minf(target, _avoid(delta))
	target_speed = target

	# Give up when stuck against something, or waiting forever.
	var still := absf(speed) < 0.5
	stuck_time = stuck_time + delta if still and target > 3.0 else maxf(stuck_time - delta * 2.0, 0.0)
	wait_time = wait_time + delta if still else 0.0
	held = held + delta if still and stop == INF and gap < STOP_GAP + 2.5 else 0.0
	if held > SQUEEZE_AFTER and vehicle != null:
		_squeeze = SQUEEZE_FOR
	if speed > 4.0:
		_tries = 0
	if vehicle != null and stuck_time > BACK_UP_AFTER and _tries < TRIES and _room_behind(4.0):
		_tries += 1
		stuck_time = 0.0
		backing = BACK_UP_FOR
	if vehicle != null and vehicle.is_flipped():
		give_up("flipped")
	elif vehicle != null and distance_to_path() > 7.0:
		give_up("off path %.1f m" % distance_to_path())
	elif stuck_time > 8.0:
		give_up("stuck")
	elif wait_time > patience:
		if vehicle != null and distance_to_path() < 3.0 and not traffic._hidden(pos):
			try_again()
		else:
			give_up("waited too long")


## Fastest speed that still allows slowing down for every waypoint limit ahead.
func _speed_limit_ahead() -> float:
	var n := path.size()
	var i := mini(seg + 1, n - 1)
	var best := limits[i]
	var prev := path[i]
	var dx0 := prev.x - pos.x
	var dz0 := prev.z - pos.z
	var acc := sqrt(dx0 * dx0 + dz0 * dz0)
	var last := mini(seg + 12, n)
	while i < last and acc < 45.0:
		var p := path[i]
		acc += prev.distance_to(p)
		prev = p
		var l := limits[i]
		if l < best:
			best = minf(best, sqrt(l * l + 6.0 * acc))
		i += 1
	return best


## True when the driver is approaching or crossing an intersection and needs crisp rail stepping.
func near_junction() -> bool:
	if pending.is_empty():
		return false
	var j := pending[0]
	if j.entered:
		return true
	var dx := j.center.x - pos.x
	var dz := j.center.z - pos.z
	return dx * dx + dz * dz < 35.0 * 35.0


## Holds the car at the stop line until the TrafficManager grants the intersection
## and nobody is on the crosswalks in its way.
func _junction_limit(gap := INF, delta := 0.1) -> float:
	if pending.is_empty():
		return INF
	var j := pending[0]
	var to := j.center - pos
	var d := sqrt(to.x * to.x + to.z * to.z)
	if j.entered:
		# Out on the far side. The stop line can be just as far from the middle: a car that sets off there still needs the crossing.
		var past := -to.x * j.exit.x - to.z * j.exit.y
		if d > City.ROAD_HALF + 6.0 and past > City.ROAD_HALF and fwd.x * j.exit.x + fwd.z * j.exit.y > 0.3:
			traffic.release(j.key, self)
			pending.pop_front()
			return INF
		# Yield to people on the way out.
		var cgap := City.ROAD_HALF + 0.5 - past - half_length
		if cgap > -0.5 and traffic.crosswalk_blocked(j.key, j.exit, j.exit, j.lane_out):
			return sqrt(2.0 * BRAKE_DECEL * maxf(cgap, 0.0))
		return INF
	if d > 45.0:
		return INF
	var stop := d - (City.ROAD_HALF + 4.5 + half_length)
	if j.granted and (d < City.ROAD_HALF + 2.0 or stop < 0.2):
		j.entered = true
		return INF
	if d < City.ROAD_HALF - 0.5:
		traffic.claim_inside(j, self)
		j.entered = true
		return INF
	var held := traffic.siren != null and traffic.holds(j)
	# Release a premature grant if another car slowed down in front before the stop line.
	if j.granted and (held or gap < maxf(stop, 0.0) - 0.5) and absf(speed) < 1.0:
		traffic.release(j.key, self)
		j.granted = false
	var clear := not held and not traffic.crosswalk_blocked(j.key, -j.entry, j.entry, j.lane_in)
	if clear and not j.granted and stop < 16.0 and gap > maxf(stop, 0.0) + 1.0:
		clear = not traffic.crosswalk_blocked(j.key, j.exit, j.exit, j.lane_out)
		j.granted = clear and traffic.request(j, self)
	if clear and j.granted:
		return INF
	var lead := maxf(speed, 0.0) * delta * 0.55 if vehicle == null else 0.0
	return sqrt(2.0 * BRAKE_DECEL * maxf(stop - lead, 0.0))


func _init_probe() -> void:
	if _probe == null:
		_probe = BoxShape3D.new()
		_probe.size = Vector3(1.7, 1.0, 0.6)
		_wide_probe = BoxShape3D.new()
		_wide_probe.size = Vector3(2.4, 1.0, 0.6)
		_query = PhysicsShapeQueryParameters3D.new()
		_query.collision_mask = Layers.VEHICLES | Layers.PLAYER


## Free distance ahead of the physics car along its path (INF if nothing in range).
func _sense() -> float:
	_init_probe()
	var to := _aim()
	var ahead := to - pos
	ahead.y = to.y - path[seg].y
	ahead = ahead.normalized() if ahead.length_squared() > 0.01 else fwd
	var reach := 6.0 + absf(speed) * 1.4
	var free := _free_way(ahead, reach)
	if fwd.dot(ahead) < 0.96 and _squeeze <= 0.0:
		free = minf(free, _free_way(fwd, minf(reach, 5.5)))
	return free


## How far the way is free in a direction, from the end of the car (INF: as far as `reach`).
func _free_way(to: Vector3, reach: float, from: RoadUser = self) -> float:
	_query.shape = _probe if over == 0.0 else _wide_probe
	_query.transform = Transform3D(Basis.looking_at(to, Vector3.UP), Vector3(from.pos.x, pos.y, from.pos.z) + to * (from.half_length + 0.35) + Vector3.UP * 0.2)
	_query.motion = to * reach
	if alarm > 0.0 and _clears and traffic.player_vehicle != null:
		_query.exclude = [vehicle.get_rid(), traffic.player_vehicle.get_rid()]      # they will pass each other
	else:
		_query.exclude = [vehicle.get_rid()]
	var res := vehicle.get_world_3d().direct_space_state.cast_motion(_query)
	if res.size() < 2 or res[0] >= 1.0:
		return INF
	return res[0] * reach


## No car and nobody behind this one within `dist` meters.
func _room_behind(dist := 4.0) -> bool:
	if rear != null and rear.fwd.dot(fwd) < 0.95:
		return false      # it would fold up
	_init_probe()
	_query.collision_mask |= Layers.PEDESTRIANS
	var free := _free_way(-fwd, dist) if rear == null else _free_way(-rear.fwd, dist, rear)
	_query.collision_mask &= ~Layers.PEDESTRIANS
	return free == INF


# --- The player on a collision course ----------------------------------------------

## The point to steer for.
func _aim() -> Vector3:
	var far := clampf(4.0 + absf(speed) * (0.45 if alarm <= 0.0 else 0.25), 4.5, 13.0)
	var to := _point_ahead(far)
	if _aside != 0.0:
		var way := _seg_way()
		var right := Vector3(-way.z, 0.0, way.x)
		var short := _aside - (pos - _point_ahead(0.0)).dot(right)
		if alarm > 0.0:
			to += right * (_aside + clampf(short, -1.5, 1.5))      # turns in hard, and straightens as it gets there
		elif _hears > 0.0:
			to += right * (_aside + _widens * far + clampf(short * 2.0, -1.5, 1.5))
		else:
			to += right * _aside
	return to


func _seg_way() -> Vector3:
	var way := path[seg + 1] - path[seg]
	way.y = 0.0
	return way.normalized() if way.length_squared() > 0.001 else fwd


## Brakes, honks and swerves when the player's car is about to crash into this one. Returns the highest speed for that.
func _avoid(delta: float) -> float:
	if traffic.player_comes and vehicle != traffic.player_vehicle and _will_crash():
		_threat = minf(_threat + delta, 1.0)
		if _threat > 0.1 + 0.3 * fmod(id * 0.618, 1.0):      # the time to react
			alarm = ALARM
			_choose_side()
	else:
		_threat = maxf(_threat - delta, 0.0)
		alarm = maxf(alarm - delta, 0.0)
	if alarm <= 0.0:
		_clears = false
		if traffic.siren != null and vehicle != traffic.siren and _hears_siren():
			return _give_way(delta)
		_hears = 0.0
		_stood = 0.0
		_in_its_way = false
		_aside_to = 0.0
		var past := (traffic.player_pos - pos).dot(fwd) < 0.0
		_aside = move_toward(_aside, 0.0, (BACK_SPEED if past else 1.5) * delta)
		return INF
	_aside = move_toward(_aside, _aside_to, 12.0 * delta)
	return SWERVE_SPEED if _clears else 0.0


## Would the player's car hit this one if both went on as they do, this one along its path?
func _will_crash() -> bool:
	var rx := traffic.player_pos.x - pos.x
	var rz := traffic.player_pos.z - pos.z
	if absf(rx) > 80.0 or absf(rz) > 80.0 or absf(traffic.player_pos.y - pos.y) > 4.0 or rx * fwd.x + rz * fwd.z < 0.0:
		return false
	var dir_p := traffic.player_dir
	if dir_p.dot(fwd) > 0.7:
		return false      # the same way: the usual distance will do
	var mine := maxf(speed, 0.0)
	var vx := dir_p.x * traffic.player_speed - fwd.x * mine
	var vz := dir_p.z * traffic.player_speed - fwd.z * mine
	var v2 := maxf(vx * vx + vz * vz, 1.0)
	var closest := -(rx * vx + rz * vz) / v2      # the time until they are
	if closest <= 0.0 or closest > LOOK_OUT + 0.5:
		return false
	var far := mine * closest
	if target_speed < mine - 1.0:
		far = minf(far, mine * mine / (2.0 * BRAKE_DECEL))      # stopping anyway, at a light for example
	var way := _point_ahead(far) - _point_ahead(0.0) if far > 1.0 else _seg_way()
	way.y = 0.0
	way = way.normalized()
	var pace := far / closest
	var along := absf(dir_p.dot(way))
	var across := absf(dir_p.x * way.z - dir_p.z * way.x)
	var length := half_length + traffic.player_half.z * along + traffic.player_half.x * across
	var width := half_width + traffic.player_half.x * along + traffic.player_half.z * across
	var here := _point_ahead(0.0)      # where the car would be without swerving
	var until := minf(closest + 0.6, LOOK_OUT)
	var there := _point_ahead(sqrt(rx * rx + rz * rz))
	if Vector2(there.x - traffic.player_pos.x, there.z - traffic.player_pos.z).length() > width + 0.6:
		until = minf(until, SURPRISE)      # not in this lane yet: before a bend everyone seems to head for the other lane
	var t := 0.0
	while t < until:
		t += 0.15
		var p := traffic.player_at(t)
		var dx := p.x - here.x - way.x * pace * t
		var dz := p.z - here.z - way.z * pace * t
		var side := dz * way.x - dx * way.z
		if absf(dx * way.x + dz * way.z) < length and absf(side) < width + 0.1 - 0.35 * t:      # far ahead only what is plain
			_crash_side = side
			_crash_ahead = pace * t
			_crash_width = width + 0.6
			_head_on = dir_p.dot(way) < -0.6
			return true
	return false


## To the right if there is room, else to the left, else as far to the right as possible. Who comes from the side is only braked for, and so is
## everyone by a bus.
func _choose_side() -> void:
	if not _head_on or over > 0.0:
		_aside_to = 0.0
		_clears = false
		return
	var right := maxf(_crash_side + _crash_width, 0.0)
	var left := minf(_crash_side - _crash_width, 0.0)
	var now := (pos - _point_ahead(0.0)).dot(Vector3(-_seg_way().z, 0.0, _seg_way().x))
	if _aside_to != 0.0 and now * _aside_to > 0.0 and absf(now) > 0.3:
		# Under way: whoever changes sides now crosses in front of the player.
		var to := right if _aside_to > 0.0 else left
		_clears = absf(to) <= FARTHEST_ASIDE and _room_aside(to)
		if _clears:
			_aside_to = to
		return
	_clears = true
	_aside_to = right
	if right <= FARTHEST_ASIDE and _room_aside(right):
		return
	_aside_to = left
	if left >= -FARTHEST_ASIDE and _room_aside(left):
		return
	_clears = false
	for share: float in [1.4, 0.7]:
		_aside_to = minf(share, right)
		if _room_aside(_aside_to):
			return
	_aside_to = 0.0


## Can the car drive so far beside its path for the next few metres: no curb, no wall, no other car?
func _room_aside(aside: float) -> bool:
	var way := _seg_way()
	var right := Vector3(-way.z, 0.0, way.x)
	var edge := aside + signf(aside) * half_width
	var reach := clampf(_crash_ahead + half_length, 5.0, 26.0)      # until they have met; then it goes back
	for share: float in [0.35, 0.7, 1.0]:
		var ahead := reach * share
		var on := _point_ahead(ahead)
		var height := City.ground_height(on.x, on.z)
		var steps := ceili(absf(edge) / 0.7) if absf(height - on.y) < 1.5 else 0      # on a viaduct or in a tunnel the ground is another street
		for k in range(1, steps + 1):      # a curb is a step, a sloping street is not
			var out := on + right * (edge * k / steps)
			var next := City.ground_height(out.x, out.z)
			if absf(next - height) > 0.08:
				return false
			height = next
		if traffic._extra_physics_blocked(on + right * aside, way, half_length, half_width):
			return false
	_init_probe()
	var slope := (_point_ahead(12.0) - _point_ahead(1.0)).normalized()
	_query.collision_mask = Layers.WORLD | Layers.VEHICLES | Layers.PLAYER
	_query.shape = _probe
	var from := _point_ahead(2.0) + right * aside
	from.y = pos.y + 0.5
	_query.transform = Transform3D(Basis.looking_at(slope, Vector3.UP), from)
	_query.motion = slope * maxf(reach - 2.0, 3.0)
	_query.exclude = [vehicle.get_rid(), traffic.player_vehicle.get_rid()]
	var res := vehicle.get_world_3d().direct_space_state.cast_motion(_query)
	_query.collision_mask = Layers.VEHICLES | Layers.PLAYER
	return res.size() < 2 or res[0] >= 1.0


# --- A siren ----------------------------------------------------------------------

## Does it come along this street, and has not passed yet?
func _hears_siren() -> bool:
	var rx := traffic.siren_pos.x - pos.x
	var rz := traffic.siren_pos.z - pos.z
	if absf(rx) > HEARD or absf(rz) > HEARD or absf(traffic.siren_pos.y - pos.y) > 5.0 or traffic.siren_still > TrafficManager.SIREN_WAITS:
		return false
	var same := traffic.siren_dir.dot(fwd)
	if absf(same) < 0.7:
		return false      # it will cross this street: the junction is kept free for it (TrafficManager.holds)
	var ahead := rx * fwd.x + rz * fwd.z
	var both := half_length + traffic.siren.half_extents.z
	if ahead > both + 1.0 if same > 0.0 else ahead < -both:
		return false
	return absf(rz * fwd.x - rx * fwd.z) < 9.0 + 0.15 * absf(ahead)      # the more, the further away: streets bend


## Moves to the side of the street and waits there until it has passed. Where there is no room, the driver goes on until there is some. Returns the highest speed for that.
func _give_way(delta: float) -> float:
	_hears += delta
	if _hears < 0.2 + 0.8 * fmod(id * 0.618, 1.0):      # the time to react
		return INF
	if not pending.is_empty() and pending[0].entered or not clearing.is_empty():
		_aside = move_toward(_aside, 0.0, BACK_SPEED * delta)
		return INF      # out of the junction first
	var to := traffic.siren_pos - pos
	var behind := -to.dot(fwd)
	if _stood < 0.0:
		_stood = minf(_stood + delta, 0.0)
	elif _stood > STAND_ASIDE or traffic.siren_still > 2.0 and behind > 0.0 and behind < 20.0:
		_stood = -GO_ON      # it does not get past
	_look_in -= delta
	if _look_in <= 0.0:
		_look_in = 0.4
		_find_side()
	_aside = move_toward(_aside, _aside_to, 3.0 * delta)
	if behind < 0.0 and traffic.siren_dir.dot(fwd) < 0.0:
		_in_its_way = false
		return MAKE_ROOM      # it comes the other way: nobody has to stand, or two of them would stand side by side
	var way := _seg_way()
	var right := Vector3(-way.z, 0.0, way.x)
	var beside := absf(to.dot(right)) - half_width - traffic.siren.half_extents.x      # so much room is between it and this car, if both go straight on
	if _no_room or _stood < 0.0 or _followed:
		_in_its_way = beside < 0.3 or behind > 15.0 or _followed
		return INF if _in_its_way else MAKE_ROOM      # who is beside it falls back, so that those in front of it can change over
	_in_its_way = false
	if absf((pos - _point_ahead(0.0)).dot(right) - _aside_to) > 0.25:
		return PULL_OVER if behind > 15.0 else clampf(speed, PULL_OVER, 9.0)      # with the siren right behind first to the side, and then the brakes
	if behind > 10.0 + traffic.siren_pace * 2.5 or beside > 1.2:
		return MAKE_ROOM      # there is time yet, or it goes by with room to spare
	_stood += delta
	return 0.0


## Which side of the street to go to, and whether the siren gets past then. That is the nearer side: the right one, but for the left lanes of a one-way street.
## If other cars fill the room there, the right one will do as well; the left one never does, because people may come the other way.
func _find_side() -> void:
	var a := _point_ahead(0.0)
	var way := _seg_way()
	var now := (pos - a).dot(Vector3(-way.z, 0.0, way.x))
	const AHEAD := 12.0
	var at := traffic.room_beside(a, _point_ahead(AHEAD), 5.0)      # so far ahead, for it has to get back into the lane as well
	var room := Vector2(minf(at.x, at.z), minf(at.y, at.w))
	var gap := traffic.gap_around(self, way)
	_followed = gap.z < 8.0
	var need := traffic.siren.half_extents.x * 2.0 + 0.9
	var most := FARTHEST_ASIDE if over == 0.0 else 0.8
	var left := maxf(-room.x, now - half_width - gap.x)
	var right := minf(room.y, now + half_width + gap.y)
	var to_left := clampf(maxf(TO_CURB - room.x, left + 0.4 if gap.x < INF else -INF) + half_width, -most, maxf(now, 0.0))
	var to_right := clampf(minf(room.y - TO_CURB, right - 0.4 if gap.y < INF else INF) - half_width, minf(now, 0.0), most)
	_aside_to = to_right
	_no_room = to_right - half_width - left < need
	_widens = (at.w - at.y) / AHEAD if at.w > at.y and at.w < at.y + 2.2 else 0.0      # more than that is a side street
	if room.x < minf(room.y - 0.8, 2.3):
		var there := right - to_left - half_width >= need
		if there or _no_room:
			_aside_to = to_left
			_no_room = not there
			_widens = (at.x - at.z) / AHEAD if at.z > at.x and at.z < at.x + 2.2 else 0.0
	var to := traffic.siren_pos - pos
	var line := to.dot(Vector3(-way.z, 0.0, way.x))
	if to.dot(way) > -20.0 and absf(line) > 1.0 and (_aside_to - now) * line > 0.0:      # never across its bows
		_aside_to = clampf(now, -most, most)
		_widens = 0.0
		_no_room = (right - now if line > 0.0 else now - left) - half_width < need


# --- Physics car ---------------------------------------------------------------

## One physics tick at the wheel of `vehicle`.
func drive(delta: float, tick: int) -> void:
	var xf := vehicle.global_transform
	pos = xf.origin
	fwd = -xf.basis.z
	speed = vehicle.forward_speed
	_advance()
	if (tick + id) % 3 == 0:
		think(delta * 3.0)

	# Steering: pure pursuit from the rear axle.
	var local := (_aim() - pos) * xf.basis
	local.z -= vehicle.wheelbase * 0.5
	var dist2 := maxf(local.x * local.x + local.z * local.z, 0.25)
	vehicle.steer_input = clampf(atan(2.0 * vehicle.wheelbase * local.x / dist2) / vehicle.current_steer_lock(), -1.0, 1.0)
	if backing > 0.0:
		if (tick + id) % 3 == 0 and not _room_behind(2.2):
			backing = 0.0
			vehicle.brake_reverses = false
		else:
			_back_up(delta)
			return

	if halted:
		vehicle.throttle = 0.0
		vehicle.brake_input = 1.0
		return
	var err := target_speed - speed
	vehicle.throttle = 0.0
	vehicle.brake_input = 0.0
	if target_speed < 0.4:
		vehicle.brake_input = 1.0
	elif err > 0.0:
		vehicle.throttle = minf(0.25 + err * 0.35, 1.0)
	elif err < -1.0:
		vehicle.brake_input = minf(-err * 0.25, 1.0)
		if alarm > 0.0:
			vehicle.brake_input = minf(vehicle.brake_input, 0.2) if _clears else 1.0      # tyres that brake hard can't turn
		elif _hears > 0.0 and target_speed >= PULL_OVER:
			vehicle.brake_input = minf(vehicle.brake_input, 0.4)      # the siren may be right behind


## Away from what the car stands against, with the wheels the other way, so that its nose then points along the path.
func _back_up(delta: float) -> void:
	backing -= delta
	vehicle.brake_reverses = backing > 0.0
	if absf(vehicle.steer_input) > 0.15:
		vehicle.steer_input = -signf(vehicle.steer_input)
	else:
		vehicle.steer_input = 1.0 if (_tries % 2 == 0) else -1.0
	vehicle.throttle = 0.0
	vehicle.brake_input = 1.0 if speed > -BACK_UP_SPEED else 0.0


# --- On rails ------------------------------------------------------------------

## Starts rolling along the path from the current position.
func board_rails() -> void:
	_enter_segment()
	var a := path[seg]
	_seg_t = clampf((pos - a).dot(_seg_dir), 0.0, _seg_len)
	_drift = pos - (a + _seg_dir * _seg_t)
	_drift.y = 0.0


func _enter_segment() -> void:
	var ab := path[seg + 1] - path[seg]
	_seg_len = maxf(ab.length(), 0.01)
	_seg_dir = ab / _seg_len


## One physics tick on rails. Returns true if the car moved.
func roll(delta: float) -> bool:
	if speed < target_speed:
		speed = minf(speed + (RAIL_ACCEL if over == 0.0 else BUS_ACCEL) * delta, target_speed)
	else:
		speed = maxf(speed - RAIL_DECEL * delta, target_speed)
	if speed <= 0.0:
		if rear != null:
			rear.speed = 0.0
		return false
	_seg_t += speed * delta
	while _seg_t >= _seg_len and seg < path.size() - 2:
		_seg_t -= _seg_len
		seg += 1
		_enter_segment()
	_drift *= 0.95
	pos = path[seg] + _seg_dir * _seg_t + _drift
	fwd = fwd.lerp(_seg_dir, minf(speed * delta * (0.5 if over == 0.0 else 0.36), 1.0)).normalized()
	if rear != null:
		rear.speed = speed
		rear.follow(rail_transform())
	return true


## Position and orientation of the car body while on rails (origin on the road, matching Vehicle.body_mesh).
func rail_transform() -> Transform3D:
	return Transform3D(Vector3(-fwd.z, 0.0, fwd.x), Vector3.UP, Vector3(-fwd.x, 0.0, -fwd.z),
		Vector3(pos.x, 0.0, pos.z))


## Zero-allocation rail write into active MultiMesh batches.
func write_rail(batch: InstanceBatch, shadow: InstanceBatch, ground: InstanceBatch) -> void:
	var p := Vector3(pos.x, 0.0, pos.z)
	var rx := -fwd.z
	var rz := fwd.x
	batch.move_car(id, rx, rz, 0.0, 1.0, 0.0, fwd.x, 0.0, fwd.z, p)
	if shadow != null:
		shadow.move_car(id, rx, rz, 0.0, 1.0, 0.0, fwd.x, 0.0, fwd.z, p)
	if ground != null:
		ground.move_car(id, rx, rz, 0.0, 1.0, 0.0, fwd.x, 0.0, fwd.z, p)


# --- Route planning ----------------------------------------------------------

func _add_point(p: Vector3, limit: float) -> void:
	# A turn ends exactly where the next road starts: never add a zero-length step.
	if not path.is_empty() and path[path.size() - 1].distance_squared_to(p) < 0.25:
		limits[limits.size() - 1] = minf(limits[limits.size() - 1], limit)
		return
	path.append(p)
	limits.append(limit)


## Straight on, right or left, among the roads that exist; back at a dead end.
func _pick_exit(at: Vector2i) -> Vector2i:
	var options: Array[Vector2i] = [dir, City.right_of(dir), City.left_of(dir)]
	var weights := [55, 25, 20]
	var total := 0
	for i in 3:
		if not City.intersection_valid(at + options[i]):
			weights[i] = 0
		total += weights[i]
	if total == 0:
		return -dir
	var pick := traffic.rng.randi_range(0, total - 1)
	for i in 3:
		pick -= weights[i]
		if pick < 0:
			return options[i]
	return -dir


## Plans the road from `from_i` to the next intersection and the turn there.
func _plan_segment() -> void:
	var a := from_i
	var b := a + dir
	var d3 := City.dir3(dir)
	var r3 := City.right3(dir)
	var ca := City.intersection_pos(a)
	var cb := City.intersection_pos(b)
	var exit_dir := _pick_exit(b)

	# Lane needed for the turn: right turns from the curb lane, left turns from
	# the inner lane. Both end in the inner lane of the new road (a wide arc).
	var turning := exit_dir != dir and exit_dir != -dir
	var turn_right := exit_dir == City.right_of(dir)
	var need := lane
	if turning:
		need = 1 if turn_right else 0
	elif exit_dir == dir and traffic.rng.randf() < 0.15:
		need = 1 - lane
	var exit_lane := 0 if turning else need

	var start := City.ROAD_HALF + 2.0
	var stop := City.BLOCK - City.ROAD_HALF - 2.0
	var off0 := City.lane_offset(lane)
	var off1 := City.lane_offset(need)
	var off2 := City.lane_offset(exit_lane)
	var n := int((stop - start) / LANE_POINTS)
	for i in range(n + 1):
		var t := float(i) / n
		var off := lerpf(off0, off1, smoothstep(0.3, 0.7, t))
		_add_point(ca + d3 * lerpf(start, stop, t) + r3 * off, cruise)

	var e3 := City.dir3(exit_dir)
	var er := City.right3(exit_dir)
	var p0 := cb - d3 * (City.ROAD_HALF + 2.0) + r3 * off1
	var p2 := cb + e3 * (City.ROAD_HALF + 2.0) + er * off2
	if turning:
		var c := cb + r3 * off1 + er * off2
		var turn_speed := 5.5 if turn_right else 7.0
		for i in range(1, 9):
			var t := i / 8.0
			_add_point(p0 * (1.0 - t) * (1.0 - t) + c * 2.0 * (1.0 - t) * t + p2 * t * t, turn_speed)
	elif exit_dir == dir:
		for i in range(1, 4):
			_add_point(p0.lerp(p2, i / 3.0), cruise)
	else:
		# Dead end: U-turn through the intersection.
		var mid := cb + d3 * 2.0
		for i in range(1, 7):
			var t := i / 6.0
			_add_point(p0.lerp(mid, t * 2.0) if t <= 0.5 else mid.lerp(p2, (t - 0.5) * 2.0), 4.0)

	var j := Junction.new()
	j.key = b
	j.center = cb
	j.entry = dir
	j.exit = exit_dir
	j.lane_in = off1
	j.lane_out = off2
	pending.append(j)
	from_i = b
	dir = exit_dir
	lane = exit_lane


func _trim() -> void:
	var cut := seg - 2
	path = path.slice(cut)
	limits = limits.slice(cut)
	seg -= cut


# --- Path geometry -------------------------------------------------------------

## Moves `seg` forward to the segment beside the car.
func _advance() -> void:
	var last := path.size() - 2
	while seg < last:
		var a := path[seg]
		var ab := path[seg + 1] - a
		if (pos.x - a.x) * ab.x + (pos.z - a.z) * ab.z < ab.x * ab.x + ab.z * ab.z:
			break
		seg += 1


func distance_to_path() -> float:
	var flat := Vector3(pos.x, path[seg].y, pos.z)
	var best := INF
	for i in range(seg, mini(seg + 2, path.size() - 1)):
		best = minf(best, flat.distance_to(Geometry3D.get_closest_point_to_segment(flat, path[i], path[i + 1])))
	return best


## Closest point on current segment path[seg]..path[seg+1] (inline scalar, no Geometry3D call).
func _seg_closest() -> Vector3:
	if vehicle == null:
		return path[seg] + _seg_dir * _seg_t
	var a := path[seg]
	var b := path[seg + 1]
	var abx := b.x - a.x
	var aby := b.y - a.y
	var abz := b.z - a.z
	var l2 := abx * abx + aby * aby + abz * abz
	if l2 <= 1e-8:
		return a
	var t := clampf(((pos.x - a.x) * abx + (pos.z - a.z) * abz) / l2, 0.0, 1.0)
	return Vector3(a.x + abx * t, a.y + aby * t, a.z + abz * t)


## Fills _pa1, _pa2, _pa3 at increasing distances s1 <= s2 <= s3 in one pass along `path`.
func _fill_ahead(s1: float, s2: float, s3: float) -> void:
	var cur := _seg_closest()
	var n := path.size()
	var acc := 0.0
	var got1 := false
	var got2 := false
	var last_p := cur
	for i in range(seg + 1, n):
		var nxt := path[i]
		var dx := nxt.x - cur.x
		var dy := nxt.y - cur.y
		var dz := nxt.z - cur.z
		var d := sqrt(dx * dx + dy * dy + dz * dz)
		if d > 0.0:
			var next_acc := acc + d
			if not got1 and next_acc >= s1:
				var f1 := (s1 - acc) / d
				_pa1 = Vector3(cur.x + dx * f1, cur.y + dy * f1, cur.z + dz * f1)
				got1 = true
			if not got2 and next_acc >= s2:
				var f2 := (s2 - acc) / d
				_pa2 = Vector3(cur.x + dx * f2, cur.y + dy * f2, cur.z + dz * f2)
				got2 = true
			if next_acc >= s3:
				var f3 := (s3 - acc) / d
				_pa3 = Vector3(cur.x + dx * f3, cur.y + dy * f3, cur.z + dz * f3)
				return
			acc = next_acc
		cur = nxt
		last_p = nxt
	if not got1:
		_pa1 = last_p
	if not got2:
		_pa2 = last_p
	_pa3 = last_p


## The point `distance` meters further along the path.
func _point_ahead(distance: float) -> Vector3:
	var cur := _seg_closest()
	for i in range(seg + 1, path.size()):
		var nxt := path[i]
		var d := cur.distance_to(nxt)
		if d >= distance and d > 0.0:
			return cur + (nxt - cur) * (distance / d)
		distance -= d
		cur = nxt
	return cur
