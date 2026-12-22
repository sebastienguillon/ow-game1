class_name AIDriver
extends Node
## Drives a Vehicle through the road grid like city traffic.
##
## The route is a polyline of waypoints, extended one block at a time. At each
## intersection the driver picks straight, right or left, changes lane beforehand
## when needed, and asks the TrafficManager for the intersection (a 4-way stop).
## Steering is pure pursuit. Speed comes from the waypoints' limits, the stop
## line, and a box cast ahead that sees cars, the player and pedestrians.

const BRAKE_DECEL := 4.0
const STOP_GAP := 3.0

var vehicle: Vehicle
var traffic: TrafficManager
var rng := RandomNumberGenerator.new()
var path := PackedVector3Array()
var limits := PackedFloat32Array()
var seg := 0                 ## The car is between path[seg] and path[seg + 1].
var from_i := Vector2i.ZERO  ## Intersection the planned route last left from.
var dir := Vector2i(1, 0)
var lane := 0
var cruise := 12.0
var gave_up := false
var give_up_reason := ""
var stuck_time := 0.0
var wait_time := 0.0
var pending: Array = []      ## Intersections ahead: {key, center, entered, granted}
var _sense_free := INF
var _tick := 0

static var _probe: BoxShape3D


## Starts on the road from intersection `from` heading `d`, in `l` (0 inner, 1 outer).
func setup(v: Vehicle, from: Vector2i, d: Vector2i, l: int, tm: TrafficManager) -> void:
	vehicle = v
	traffic = tm
	from_i = from
	dir = d
	lane = l
	rng.randomize()
	cruise = rng.randf_range(10.0, 14.5)
	vehicle.brake_reverses = false
	vehicle.handbrake = false
	vehicle.controller = self
	_plan_segment()
	_plan_segment()


func _exit_tree() -> void:
	_release_all()
	if vehicle != null and is_instance_valid(vehicle) and vehicle.controller == self:
		vehicle.controller = null


func _physics_process(delta: float) -> void:
	if vehicle == null or gave_up:
		return
	_tick += 1
	var pos := vehicle.global_position
	_advance(pos)
	if path.size() - seg < 14:
		_plan_segment()
	if seg > 60:
		_trim()
	if vehicle.is_flipped() or _distance_to_path(pos) > 7.0:
		give_up("flipped" if vehicle.is_flipped() else "off path %.1f m" % _distance_to_path(pos))
		return

	# Steering: pure pursuit from the rear axle.
	var fs := vehicle.forward_speed
	var look := clampf(4.0 + absf(fs) * 0.45, 4.5, 13.0)
	var target_pt := _point_ahead(pos, look)
	var local := vehicle.global_transform.affine_inverse() * target_pt
	local.z -= vehicle.wheelbase * 0.5
	var alpha := atan2(local.x, -local.z)
	var dist := maxf(Vector2(local.x, local.z).length(), 0.5)
	var wanted := atan(2.0 * vehicle.wheelbase * sin(alpha) / dist)
	vehicle.steer_input = clampf(wanted / vehicle.current_steer_lock(), -1.0, 1.0)

	# Speed
	var target_speed := minf(_speed_limit_ahead(pos), _intersection_limit(pos))
	if _tick % 2 == 0:
		_sense_free = _sense(target_pt)
	if _sense_free < INF:
		target_speed = minf(target_speed, sqrt(2.0 * BRAKE_DECEL * maxf(_sense_free - STOP_GAP, 0.0)))
	_apply_speed(target_speed, fs)

	# Give up when stuck against something, or waiting forever.
	if target_speed > 3.0 and absf(fs) < 0.5:
		stuck_time += delta
	else:
		stuck_time = maxf(stuck_time - delta * 2.0, 0.0)
	wait_time = wait_time + delta if absf(fs) < 0.5 else 0.0
	if stuck_time > 8.0 or wait_time > 40.0:
		give_up("stuck" if stuck_time > 8.0 else "waited too long")


func give_up(reason := "") -> void:
	gave_up = true
	give_up_reason = reason
	_release_all()
	vehicle.throttle = 0.0
	vehicle.brake_input = 0.0
	vehicle.steer_input = 0.0
	vehicle.handbrake = true


func _release_all() -> void:
	if traffic == null or not is_instance_valid(traffic):
		return
	for it: Dictionary in pending:
		traffic.release(it["key"], self)


func _apply_speed(target: float, fs: float) -> void:
	if target < 0.4:
		vehicle.throttle = 0.0
		vehicle.brake_input = 1.0
		return
	var err := target - fs
	if err > 0.0:
		vehicle.throttle = clampf(0.25 + err * 0.35, 0.0, 1.0)
		vehicle.brake_input = 0.0
	elif err < -1.0:
		vehicle.throttle = 0.0
		vehicle.brake_input = clampf(-err * 0.25, 0.0, 1.0)
	else:
		vehicle.throttle = 0.0
		vehicle.brake_input = 0.0


# --- Route planning ----------------------------------------------------------

func _add_point(p: Vector3, limit: float) -> void:
	# A turn ends exactly where the next road starts: never add a zero-length step.
	if not path.is_empty() and path[path.size() - 1].distance_squared_to(p) < 0.25:
		limits[limits.size() - 1] = minf(limits[limits.size() - 1], limit)
		return
	path.append(p)
	limits.append(limit)


## Plans the road from `from_i` to the next intersection and the turn there.
func _plan_segment() -> void:
	var a := from_i
	var b := a + dir
	var d3 := City.dir3(dir)
	var r3 := City.right3(dir)
	var ca := City.intersection_pos(a)
	var cb := City.intersection_pos(b)

	var choices: Array = []
	var straight := dir
	var right := City.right_of(dir)
	var left := City.left_of(dir)
	if City.intersection_valid(b + straight):
		choices.append([straight, 55])
	if City.intersection_valid(b + right):
		choices.append([right, 25])
	if City.intersection_valid(b + left):
		choices.append([left, 20])
	var exit_dir := -dir
	if not choices.is_empty():
		var total := 0
		for c in choices:
			total += int(c[1])
		var roll := rng.randi_range(0, total - 1)
		for c in choices:
			roll -= int(c[1])
			if roll < 0:
				exit_dir = c[0]
				break

	# Lane needed for the turn: right turns from the curb lane, left turns from
	# the inner lane. Both end in the inner lane of the new road (a wide arc).
	var need := lane
	var exit_lane := lane
	if exit_dir == right:
		need = 1
		exit_lane = 0
	elif exit_dir == left:
		need = 0
		exit_lane = 0
	elif rng.randf() < 0.15:
		need = 1 - lane
		exit_lane = need

	var start := City.ROAD_HALF + 2.0
	var stop := City.BLOCK - City.ROAD_HALF - 2.0
	var off0 := City.lane_offset(lane)
	var off1 := City.lane_offset(need)
	var n := int((stop - start) / 8.0)
	for i in range(n + 1):
		var t := float(i) / n
		var off := lerpf(off0, off1, smoothstep(0.3, 0.7, t))
		_add_point(ca + d3 * lerpf(start, stop, t) + r3 * off, cruise)

	var e3 := City.dir3(exit_dir)
	var er := City.right3(exit_dir)
	var p0 := cb - d3 * (City.ROAD_HALF + 2.0) + r3 * off1
	var p2 := cb + e3 * (City.ROAD_HALF + 2.0) + er * City.lane_offset(exit_lane)
	if exit_dir == dir:
		for i in range(1, 4):
			_add_point(p0.lerp(p2, i / 3.0), cruise)
	elif exit_dir == -dir:
		# Dead end (map corner): U-turn through the intersection.
		var mid := cb + d3 * 2.0
		for i in range(1, 7):
			var t := i / 6.0
			_add_point(p0.lerp(mid, t * 2.0) if t <= 0.5 else mid.lerp(p2, (t - 0.5) * 2.0), 4.0)
	else:
		var c := cb + r3 * off1 + er * City.lane_offset(exit_lane)
		var turn_speed := 5.5 if exit_dir == right else 7.0
		for i in range(1, 9):
			var t := i / 8.0
			var q := p0 * (1.0 - t) * (1.0 - t) + c * 2.0 * (1.0 - t) * t + p2 * t * t
			_add_point(q, turn_speed)
	pending.append({"key": b, "center": cb, "entered": false, "granted": false})
	from_i = b
	dir = exit_dir
	lane = exit_lane


func _trim() -> void:
	var cut := seg - 2
	path = path.slice(cut)
	limits = limits.slice(cut)
	seg -= cut


func _advance(pos: Vector3) -> void:
	var flat := Vector3(pos.x, 0.0, pos.z)
	while seg < path.size() - 1:
		var a := path[seg]
		var ab := path[seg + 1] - a
		if ab.length_squared() < 0.01 or (flat - a).dot(ab) / ab.length_squared() >= 1.0:
			seg += 1
		else:
			break


func _distance_to_path(pos: Vector3) -> float:
	var flat := Vector3(pos.x, 0.0, pos.z)
	var best := INF
	for i in range(seg, mini(seg + 2, path.size() - 1)):
		var a := path[i]
		var ab := path[i + 1] - a
		var t := clampf((flat - a).dot(ab) / maxf(ab.length_squared(), 0.001), 0.0, 1.0)
		best = minf(best, flat.distance_to(a + ab * t))
	return best


func _point_ahead(pos: Vector3, distance: float) -> Vector3:
	var flat := Vector3(pos.x, 0.0, pos.z)
	var a := path[seg]
	var ab := path[seg + 1] - a
	var t := clampf((flat - a).dot(ab) / maxf(ab.length_squared(), 0.001), 0.0, 1.0)
	var cur := a + ab * t
	var remaining := distance
	for i in range(seg + 1, path.size()):
		var nxt := path[i]
		var d := cur.distance_to(nxt)
		if d >= remaining and d > 0.0:
			return cur + (nxt - cur) * (remaining / d)
		remaining -= d
		cur = nxt
	return cur


## Fastest speed that still allows slowing down for every waypoint limit ahead.
func _speed_limit_ahead(pos: Vector3) -> float:
	var best := limits[mini(seg + 1, limits.size() - 1)]
	var prev := Vector3(pos.x, 0.0, pos.z)
	var acc := 0.0
	for i in range(seg + 1, mini(seg + 14, path.size())):
		acc += prev.distance_to(path[i])
		prev = path[i]
		best = minf(best, sqrt(limits[i] * limits[i] + 2.0 * 3.0 * acc))
		if acc > 55.0:
			break
	return best


## Stops at the line until the TrafficManager gives us the intersection.
func _intersection_limit(pos: Vector3) -> float:
	if pending.is_empty():
		return INF
	var it: Dictionary = pending[0]
	var center: Vector3 = it["center"]
	var d := Vector3(pos.x, 0.0, pos.z).distance_to(center)
	if it["entered"]:
		if d > City.ROAD_HALF + 6.0:
			traffic.release(it["key"], self)
			pending.pop_front()
		return INF
	if d < City.ROAD_HALF + 1.5:
		it["entered"] = true
		return INF
	if d > 20.0:
		return INF
	if it["granted"] or traffic.request(it["key"], self):
		it["granted"] = true
		return INF
	var stop_at := City.ROAD_HALF + 4.5 + vehicle.half_extents.z
	return sqrt(2.0 * BRAKE_DECEL * maxf(d - stop_at, 0.0))


## Free distance ahead along the steering direction (INF if nothing in range).
func _sense(target_pt: Vector3) -> float:
	if _probe == null:
		_probe = BoxShape3D.new()
		_probe.size = Vector3(1.7, 1.0, 0.6)
	var xf := vehicle.global_transform
	var ahead := target_pt - xf.origin
	ahead.y = 0.0
	if ahead.length_squared() < 0.01:
		ahead = vehicle.heading()
	ahead = ahead.normalized()
	var reach := 6.0 + absf(vehicle.forward_speed) * 1.4
	var params := PhysicsShapeQueryParameters3D.new()
	params.shape = _probe
	params.transform = Transform3D(Basis.looking_at(ahead, Vector3.UP),
		xf.origin + ahead * (vehicle.half_extents.z + 0.5) + Vector3.UP * 0.2)
	params.motion = ahead * reach
	params.collision_mask = Layers.VEHICLES | Layers.PLAYER | Layers.PEDESTRIANS
	params.exclude = [vehicle.get_rid()]
	var res := vehicle.get_world_3d().direct_space_state.cast_motion(params)
	if res.size() < 2 or res[0] >= 1.0:
		return INF
	return res[0] * reach
