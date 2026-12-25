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
const LANE_POINTS := 8.0       ## Waypoint spacing along a road (m).
const BACK_UP_AFTER := 2.5     ## How long a driver pushes against something before backing away from it (s)...
const BACK_UP_FOR := 2.0       ## ...for how long (s)...
const BACK_UP_SPEED := 2.5     ## ...and how fast (m/s).
const TRIES := 4               ## So many times, then the driver gives up.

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

var traffic: TrafficManager
var id := 0
var kind := "landau"
var paint := Color.WHITE
var fleet: TrafficManager.Fleet  ## The cars of the same kind.
var rail: InstanceBatch      ## What draws the car while it is on rails.
var has_shadow := false      ## True while this rail car has an active shadow proxy in fleet.shadow.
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
var target_speed := 0.0

var gave_up := false
var give_up_reason := ""
var stuck_time := 0.0
var wait_time := 0.0
var held := 0.0              ## For how long something in front, and only that, has kept the car standing (s).
var patience := 40.0          ## Longest wait (s) before giving up.
var gone := false            ## At the end of the map: take the car away.
var backing := 0.0           ## The car goes on backing up for so long (s).
var _tries := 0              ## How often it has, since it last drove freely.

# On rails
var _seg_t := 0.0            ## Distance traveled along the current segment.
var _seg_len := 1.0
var _seg_dir := Vector3.FORWARD
var _drift := Vector3.ZERO   ## Lateral error left over from physics; fades out.

static var _probe: BoxShape3D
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


## Takes over a physics car.
func take_wheel(v: Vehicle) -> void:
	vehicle = v
	v.controller = self
	v.brake_reverses = false
	v.reset_inputs()
	v.refresh_lights()


func leave_wheel() -> void:
	if vehicle != null and is_instance_valid(vehicle) and vehicle.controller == self:
		vehicle.controller = null
		vehicle.braking = false
		vehicle.refresh_lights()
	vehicle = null
	backing = 0.0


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


# --- Decisions -----------------------------------------------------------------

## Updates target_speed. Called a few times per second, `delta` seconds apart.
func think(delta: float) -> void:
	if path.size() - seg < 14:
		_plan_segment()
	if seg > 60:
		_trim()
	var gap := minf(_sense(), traffic.gap_ahead_driver(self, true)) if vehicle != null else traffic.gap_ahead_driver(self)
	var stop := _junction_limit(gap, delta)
	var target := minf(_speed_limit_ahead(), stop)
	if gap < INF:
		var lead := maxf(speed, 0.0) * delta * 0.85 if vehicle == null else 0.0
		target = minf(target, sqrt(2.0 * BRAKE_DECEL * maxf(gap - STOP_GAP - lead, 0.0)))
	target_speed = target

	# Give up when stuck against something, or waiting forever.
	var still := absf(speed) < 0.5
	stuck_time = stuck_time + delta if still and target > 3.0 else maxf(stuck_time - delta * 2.0, 0.0)
	wait_time = wait_time + delta if still else 0.0
	held = held + delta if still and stop == INF and gap < STOP_GAP + 2.5 else 0.0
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
	var acc := Vector2(prev.x - pos.x, prev.z - pos.z).length()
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
		if d > City.ROAD_HALF + 6.0:
			traffic.release(j.key, self)
			pending.pop_front()
			return INF
		# Yield to people on the way out.
		var past := -to.x * j.exit.x - to.z * j.exit.y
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
	# Release a premature grant if another car slowed down in front before the stop line.
	if j.granted and gap < maxf(stop, 0.0) - 0.5 and absf(speed) < 1.0:
		traffic.release(j.key, self)
		j.granted = false
	var clear := not traffic.crosswalk_blocked(j.key, -j.entry, j.entry, j.lane_in)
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
		_query = PhysicsShapeQueryParameters3D.new()
		_query.shape = _probe
		_query.collision_mask = Layers.VEHICLES | Layers.PLAYER


## Free distance ahead of the physics car along its path (INF if nothing in range).
func _sense() -> float:
	_init_probe()
	var to := _point_ahead(clampf(4.0 + absf(speed) * 0.45, 4.5, 13.0))
	var ahead := to - pos
	ahead.y = to.y - path[seg].y
	ahead = ahead.normalized() if ahead.length_squared() > 0.01 else fwd
	var reach := 6.0 + absf(speed) * 1.4
	var free := _free_way(ahead, reach)
	if fwd.dot(ahead) < 0.96:
		free = minf(free, _free_way(fwd, minf(reach, 5.5)))
	return free


## How far the way is free in a direction, from the end of the car (INF: as far as `reach`).
func _free_way(to: Vector3, reach: float) -> float:
	_query.transform = Transform3D(Basis.looking_at(to, Vector3.UP), pos + to * (half_length + 0.35) + Vector3.UP * 0.2)
	_query.motion = to * reach
	_query.exclude = [vehicle.get_rid()]
	var res := vehicle.get_world_3d().direct_space_state.cast_motion(_query)
	if res.size() < 2 or res[0] >= 1.0:
		return INF
	return res[0] * reach


## No car and nobody behind this one within `dist` meters.
func _room_behind(dist := 4.0) -> bool:
	_init_probe()
	_query.collision_mask |= Layers.PEDESTRIANS
	var free := _free_way(-fwd, dist)
	_query.collision_mask &= ~Layers.PEDESTRIANS
	return free == INF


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
	var local := (_point_ahead(clampf(4.0 + absf(speed) * 0.45, 4.5, 13.0)) - pos) * xf.basis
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

	var err := target_speed - speed
	vehicle.throttle = 0.0
	vehicle.brake_input = 0.0
	if target_speed < 0.4:
		vehicle.brake_input = 1.0
	elif err > 0.0:
		vehicle.throttle = minf(0.25 + err * 0.35, 1.0)
	elif err < -1.0:
		vehicle.brake_input = minf(-err * 0.25, 1.0)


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


## One physics tick on rails.
func roll(delta: float) -> void:
	if speed < target_speed:
		speed = minf(speed + RAIL_ACCEL * delta, target_speed)
	else:
		speed = maxf(speed - RAIL_DECEL * delta, target_speed)
	if speed <= 0.0:
		return
	_seg_t += speed * delta
	while _seg_t >= _seg_len and seg < path.size() - 2:
		_seg_t -= _seg_len
		seg += 1
		_enter_segment()
	_drift *= 0.95
	pos = path[seg] + _seg_dir * _seg_t + _drift
	fwd = fwd.lerp(_seg_dir, minf(speed * delta * 0.5, 1.0)).normalized()


## Position and orientation of the car body while on rails (origin on the road, matching Vehicle.body_mesh).
func rail_transform() -> Transform3D:
	return Transform3D(Vector3(-fwd.z, 0.0, fwd.x), Vector3.UP, Vector3(-fwd.x, 0.0, -fwd.z),
		Vector3(pos.x, 0.0, pos.z))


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


## The point `distance` meters further along the path.
func _point_ahead(distance: float) -> Vector3:
	var cur := Geometry3D.get_closest_point_to_segment(Vector3(pos.x, path[seg].y, pos.z), path[seg], path[seg + 1])
	for i in range(seg + 1, path.size()):
		var nxt := path[i]
		var d := cur.distance_to(nxt)
		if d >= distance and d > 0.0:
			return cur + (nxt - cur) * (distance / d)
		distance -= d
		cur = nxt
	return cur
