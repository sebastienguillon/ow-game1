class_name ParisDriver
extends AIDriver
## Drives through Paris: along the lanes of ParisRoads, up and down its hills, with traffic lights at the
## large junctions. At the others, whoever comes first goes first, as in the parent class.

const STOP_BEFORE := 0.5       ## Distance to the stop line (m).
const SIDEWAYS := 2.6          ## Acceleration drivers accept in bends (m/s2).

## A junction on the route.
class Way:
	extends Junction
	var turn := 0
	var stop := 0              ## Waypoint at the stop line...
	var leave := 0             ## ...and where the next lane starts.
	var arm_in := 0
	var arm_out := 0

var roads: ParisRoads
var _ends := false             ## The route leads out of the map.
var _pace := 1.0


## Starts `along` meters from the beginning of a lane.
func start_on(tm: TrafficManager, on: int, along: float) -> void:
	traffic = tm
	roads = (tm as ParisTraffic).roads
	patience = 100.0
	_pace = tm.rng.randf_range(0.85, 1.1)
	lane = on
	_add_lane(on)
	_plan_segment()
	_plan_segment()
	var at := roads.place_on(on, along)
	pos = at[0]
	fwd = Vector3(at[1].x, 0.0, at[1].z).normalized()
	_advance()
	board_rails()


func _add_lane(l: int) -> void:
	cruise = roads.lane_speed[l] * _pace
	for i in range(roads.lane_at[l], roads.lane_at[l + 1]):
		_add_bend(roads.lane_points[i])


## Adds a waypoint; the sharper the bend before it, the slower.
func _add_bend(p: Vector3) -> void:
	var n := path.size()
	_add_point(p, cruise)
	if n >= 2 and path.size() > n:
		var u := path[n - 1] - path[n - 2]
		var v := p - path[n - 1]
		var turn := absf(Vector2(u.x, u.z).angle_to(Vector2(v.x, v.z)))
		if turn > 0.02:
			var limit := maxf(sqrt(SIDEWAYS * v.length() / turn), 3.0)
			limits[n - 1] = minf(limits[n - 1], limit)
			limits[n] = minf(limits[n], limit)


## Plans the way through the next junction, and the lane behind it.
func _plan_segment() -> void:
	var options := roads.turns[lane]
	if options.is_empty():
		_ends = true
		return
	var total := 0.0
	for t in options:
		total += _weight(t)
	var turn := options[0]
	if total > 0.0:
		var pick := traffic.rng.randf() * total
		for t in options:
			pick -= _weight(t)
			if pick <= 0.0:
				turn = t
				break
	else:
		# All exits are dead ends/U-turns: pick any so the car still clears out.
		turn = options[traffic.rng.randi_range(0, options.size() - 1)]
	var w := Way.new()
	w.turn = turn
	w.stop = path.size() - 1
	w.arm_in = roads.lane_to[lane]
	var n := roads.arm_node[w.arm_in]
	w.key = Vector2i(n, 0)
	w.center = roads.node[n]
	for i in range(roads.turn_at[turn], roads.turn_at[turn + 1]):
		_add_bend(roads.turn_points[i])
	w.leave = path.size() - 1
	lane = roads.turn_to[turn]
	w.arm_out = roads.lane_from[lane]
	pending.append(w)
	_add_lane(lane)


func _weight(t: int) -> float:
	if roads.turn_kind[t] == ParisRoads.BACK:
		return 0.0
	var nxt := roads.turn_to[t]
	var nxt_turns := roads.turns[nxt]
	if nxt_turns.size() == 1 and roads.turn_kind[nxt_turns[0]] == ParisRoads.BACK:
		return 0.0
	return [5.0, 2.0, 2.0, 0.0][roads.turn_kind[t]]


func _trim() -> void:
	var cut := seg - 2
	super()
	for w: Way in pending:
		w.stop -= cut
		w.leave -= cut


func think(delta: float) -> void:
	while pending.size() < 3 and not _ends:
		_plan_segment()
	super(delta)
	if _ends and path.size() - seg <= 4:
		var left := pos.distance_to(path[path.size() - 1])
		if left < maxf(speed, 4.0):
			gone = true


func near_junction() -> bool:
	if pending.is_empty():
		return false
	var w: Way = pending[0]
	if w.entered:
		return true
	return _flat(path[w.stop]) < 32.0


func _junction_limit(gap := INF, delta := 0.1) -> float:
	if pending.is_empty():
		return INF
	var w: Way = pending[0]
	if seg > w.leave or (seg == w.leave and _flat(path[w.leave]) > 0.8):
		traffic.release(w.key, self)
		pending.pop_front()
		return INF
	if w.entered:
		# Let people cross on the way out.
		if seg < w.leave:
			var cgap := _flat(path[w.leave]) - half_length - 5.5
			if cgap > -1.0 and (traffic as ParisTraffic).arm_blocked(w.arm_out, path[w.leave]):
				return sqrt(2.0 * BRAKE_DECEL * maxf(cgap, 0.0))
		return INF
	var d := _flat(path[w.stop])
	if d > 50.0:
		return INF
	var stop := d - half_length - STOP_BEFORE
	if w.granted and (seg >= w.stop or stop < 0.2):
		w.entered = true
		return INF
	if seg > w.stop + 1:
		# Already deep inside the junction (e.g. spawned/pushed in): register so cross-traffic yields.
		traffic.claim_inside(w, self)
		w.entered = true
		return INF
	var n := w.key.x
	var clear := true
	if roads.node_lights[n] == 1:
		var shows := roads.light(n, roads.arm_phase[w.arm_in], traffic.time)
		if shows == ParisRoads.RED or (shows == ParisRoads.AMBER and stop > speed * speed / 9.0):
			clear = false
			if w.granted:
				traffic.release(w.key, self)
				w.granted = false
	if clear:
		clear = not (traffic as ParisTraffic).arm_blocked(w.arm_in, path[w.stop])
	# Release a premature grant if another car slowed down in front before the stop line.
	if w.granted and gap < maxf(stop, 0.0) - 0.5 and absf(speed) < 1.0:
		traffic.release(w.key, self)
		w.granted = false
	if clear and not w.granted and stop < 16.0 and gap > maxf(stop, 0.0) + 1.0:
		w.granted = traffic.request(w, self)
	if clear and w.granted:
		return INF
	var lead := maxf(speed, 0.0) * delta * 0.55 if vehicle == null else 0.0
	return sqrt(2.0 * BRAKE_DECEL * maxf(stop - lead, 0.0))


func _flat(p: Vector3) -> float:
	return Vector2(p.x - pos.x, p.z - pos.z).length()


## The body follows the slope of the street (origin on the road, matching Vehicle.body_mesh).
func rail_transform() -> Transform3D:
	var f := Vector3(fwd.x, _seg_dir.y, fwd.z).normalized()
	var r := Vector3(-fwd.z, 0.0, fwd.x)
	var up := r.cross(f)
	return Transform3D(r, up, -f, pos)
