class_name GpsRouter
extends RefCounted
## Turn-by-turn GPS navigation for both 1984 Paris and the invented city.
##
## In Paris, builds a compact directed carriageway graph lazily on first route
## request (0 ms startup cost) by grouping parallel lanes of the same street
## segment (`ParisRoads.lane_to`). That preserves every one-way street,
## roundabout and legal turn while allowing natural lane changes along
## multi-lane boulevards. Weighted A* routes by travel time with a pre-allocated
## binary min-heap and stamp arrays; automatic off-route reroutes while driving
## run on `WorkerThreadPool` so the main thread never drops a frame.
##
## In the invented city, solves shortest Manhattan grid paths analytically in
## O(1) time for any map size (`City.half_blocks`), along the right-hand lane
## with rounded intersection curves and real `SignNames` street labels.

enum Turn { STRAIGHT, SLIGHT_RIGHT, RIGHT, SLIGHT_LEFT, LEFT, UTURN, ARRIVE }

const PARIS_HEUR_SPEED := 11.2     ## Weighted A* heuristic speed (m/s): near-optimal routes, ~5x fewer expansions.
const TURN_PENALTY := 1.6          ## Slight preference (s) for straight boulevards over zig-zagging.
const UTURN_PENALTY := 9.0         ## Penalty (s) for dead-end U-turns in Paris.
const REROUTE_PARIS := 38.0        ## Off-route trigger distance in Paris (m).
const REROUTE_CITY := 45.0         ## Off-route trigger distance in the invented city (m).
const REROUTE_COOLDOWN := 1.5      ## Minimum seconds between automatic reroutes.
const BACKTRACK_REROUTE := 40.0    ## Reroute if driving backwards along the route by this much (m).
const ARRIVE_DRIVE := 22.0         ## Direct arrival radius when driving (m).
const ARRIVE_WALK := 14.0          ## Direct arrival radius when on foot (m).

var active := false
var destination := Vector2.ZERO
var destination_name := ""
var points := PackedVector2Array()
var cum_dist := PackedFloat32Array()
var total_distance := 0.0
var remaining_distance := 0.0
var progress_index := 0
var progress_point := Vector2.ZERO
var off_route_distance := 0.0
var maneuvers: Array[Dictionary] = []
var next_turn_kind: int = Turn.STRAIGHT
var next_turn_dist := 0.0
var next_turn_street := ""
var is_road_route := false
var last_compute_ms := 0.0
var fixed := false                 ## Follows a way that was given (follow), instead of working one out.

var _reroute_timer := 0.0
var _best_progress := 0.0
var _last_reroute_pos := Vector2(INF, INF)
var _reroute_task := -1
var _reroute_gen := 0
var _reroute_result := {}
var _span := Vector2i.ZERO         ## Of a fixed way: the first and the last piece one can be on now.

# Lazy Paris carriageway graph (weak-referenced to ParisRoads so Paris unloads cleanly).
var _roads_ref: WeakRef
var _seg_count := 0
var _arm_to_seg := PackedInt32Array()
var _seg_lanes: Array[PackedInt32Array] = []
var _seg_rep_lane := PackedInt32Array()
var _seg_len := PackedFloat32Array()
var _seg_speed := PackedFloat32Array()
var _seg_start_xz := PackedVector2Array()
var _seg_end_xz := PackedVector2Array()
var _seg_y := PackedFloat32Array()
var _seg_fwd_reach := PackedByteArray()
var _seg_rev_reach := PackedByteArray()
var _adj_at := PackedInt32Array()
var _adj_to := PackedInt32Array()
var _adj_turn := PackedInt32Array()
var _adj_cost := PackedFloat32Array()

# Reusable A* working buffers (allocated once per graph; stamped by _search_id).
var _search_id := 0
var _g_score := PackedFloat32Array()
var _seen_stamp := PackedInt32Array()
var _closed_stamp := PackedInt32Array()
var _came_from := PackedInt32Array()
var _came_turn := PackedInt32Array()
var _goal_stamp := PackedInt32Array()
var _goal_along := PackedFloat32Array()
var _goal_pen := PackedFloat32Array()
var _goal_lane := PackedInt32Array()
var _heap_node := PackedInt32Array()
var _heap_f := PackedFloat32Array()


## Sets a new GPS destination and computes the route immediately.
## Returns true if a road route was found (false falls back to a direct line).
func set_destination(origin: Vector3, heading: Vector2, dest: Vector2, label := "", driving := false) -> bool:
	_wait_reroute()
	_reroute_gen += 1
	var t0 := Time.get_ticks_usec()
	var res := _compute_route(origin, heading, dest, label, driving)
	_apply_route(res, Vector2(origin.x, origin.z))
	last_compute_ms = (Time.get_ticks_usec() - t0) * 0.001
	return is_road_route


## Leads along a given way to its end, whatever the player does: it is never worked out anew, and only its owner ends it (clear).
## `turns` are maneuvers: dist, pos, kind and street of each, in order.
func follow(way: PackedVector2Array, turns: Array[Dictionary], label: String, origin: Vector3) -> void:
	_wait_reroute()
	_reroute_gen += 1
	_apply_route({"dest": way[-1], "name": label, "points": way, "maneuvers": turns, "is_road": true}, Vector2(origin.x, origin.z))
	fixed = true
	keep_between(0.0, total_distance)


## Where a fixed way crosses itself or comes back beside itself, only its owner knows how far the player is: between these places,
## in metres from its start.
func keep_between(from: float, to: float) -> void:
	_span = Vector2i(maxi(cum_dist.bsearch(from, false) - 1, 0), clampi(cum_dist.bsearch(to) - 1, 0, points.size() - 2))


## Clears the active GPS route.
func clear() -> void:
	_wait_reroute()
	_reroute_gen += 1
	active = false
	fixed = false
	destination = Vector2.ZERO
	destination_name = ""
	points = PackedVector2Array()
	cum_dist = PackedFloat32Array()
	total_distance = 0.0
	remaining_distance = 0.0
	progress_index = 0
	progress_point = Vector2.ZERO
	off_route_distance = 0.0
	maneuvers.clear()
	next_turn_kind = Turn.STRAIGHT
	next_turn_dist = 0.0
	next_turn_street = ""
	is_road_route = false
	_reroute_timer = 0.0
	_best_progress = 0.0
	_last_reroute_pos = Vector2(INF, INF)


## Waits for any background reroute task before unloading the scene or map.
func close() -> void:
	_wait_reroute()
	release_cache()


## Releases cached Paris graph buffers (WeakRef already avoids holding ParisMap).
func release_cache() -> void:
	_wait_reroute()
	_roads_ref = null
	_seg_count = 0
	_arm_to_seg = PackedInt32Array()
	_seg_lanes.clear()
	_seg_rep_lane = PackedInt32Array()
	_seg_len = PackedFloat32Array()
	_seg_speed = PackedFloat32Array()
	_seg_start_xz = PackedVector2Array()
	_seg_end_xz = PackedVector2Array()
	_seg_y = PackedFloat32Array()
	_seg_fwd_reach = PackedByteArray()
	_seg_rev_reach = PackedByteArray()
	_adj_at = PackedInt32Array()
	_adj_to = PackedInt32Array()
	_adj_turn = PackedInt32Array()
	_adj_cost = PackedFloat32Array()
	_g_score = PackedFloat32Array()
	_seen_stamp = PackedInt32Array()
	_closed_stamp = PackedInt32Array()
	_came_from = PackedInt32Array()
	_came_turn = PackedInt32Array()
	_goal_stamp = PackedInt32Array()
	_goal_along = PackedFloat32Array()
	_goal_pen = PackedFloat32Array()
	_goal_lane = PackedInt32Array()
	_heap_node = PackedInt32Array()
	_heap_f = PackedFloat32Array()


## Updates route progress, next maneuver, arrival and automatic off-route rerouting.
## Returns the destination name on the frame the player arrives, or "" otherwise.
func update(origin: Vector3, heading: Vector2, driving: bool, delta: float) -> String:
	_poll_reroute(Vector2(origin.x, origin.z))
	if not active or points.size() < 2:
		return ""
	_reroute_timer = maxf(_reroute_timer - delta, 0.0)
	var at := Vector2(origin.x, origin.z)
	var progressed := _sync_progress(at, false)
	if fixed:
		return ""
	var direct_d := at.distance_to(destination)
	var road_end := points[points.size() - 1]
	var end_d := at.distance_to(road_end)
	var road_rem := maxf(total_distance - progressed, 0.0)
	var arrive_r := ARRIVE_DRIVE if driving else ARRIVE_WALK

	if direct_d <= arrive_r or (driving and is_road_route and total_distance > 30.0 and road_rem <= 18.0 and end_d <= 22.0):
		var reached := destination_name
		clear()
		return reached if not reached.is_empty() else "Destination"

	if progressed > _best_progress:
		_best_progress = progressed
	var reroute_dist := REROUTE_PARIS if City.paris != null else REROUTE_CITY
	var off_route := off_route_distance > reroute_dist and at.distance_to(_last_reroute_pos) > 15.0
	var backtracked := (_best_progress - progressed) > BACKTRACK_REROUTE
	if (off_route or backtracked) and _reroute_timer <= 0.0 and _reroute_task < 0:
		_reroute_timer = REROUTE_COOLDOWN
		_last_reroute_pos = at
		if City.paris != null and _seg_count > 0:
			_start_async_reroute(origin, heading, destination, destination_name, driving)
		else:
			var t0 := Time.get_ticks_usec()
			var res := _compute_route(origin, heading, destination, destination_name, driving)
			_apply_route(res, at)
			last_compute_ms = (Time.get_ticks_usec() - t0) * 0.001
	return ""


## Formats a distance cleanly for HUD and map display (e.g. "45 m", "320 m", "2,4 km").
static func format_distance(meters: float) -> String:
	var m := maxf(meters, 0.0)
	if m >= 1000.0:
		return ("%.1f km" % (m / 1000.0)).replace(".", ",")
	if m >= 100.0:
		return "%d m" % (roundi(m / 10.0) * 10)
	if m >= 20.0:
		return "%d m" % (roundi(m / 5.0) * 5)
	return "%d m" % roundi(m)


## Short action phrase for a Turn enum value.
static func turn_label(kind: int) -> String:
	match kind:
		Turn.SLIGHT_RIGHT: return "Serrez à droite"
		Turn.RIGHT: return "À droite"
		Turn.SLIGHT_LEFT: return "Serrez à gauche"
		Turn.LEFT: return "À gauche"
		Turn.UTURN: return "Demi-tour"
		Turn.ARRIVE: return "Arrivée"
		_: return "Tout droit"


# --- Async reroute lifecycle -------------------------------------------------

func _start_async_reroute(origin: Vector3, heading: Vector2, dest: Vector2, label: String, driving: bool) -> void:
	var gen := _reroute_gen
	_reroute_result = {}
	_reroute_task = WorkerThreadPool.add_task(func() -> void:
		var t0 := Time.get_ticks_usec()
		var res := _compute_route(origin, heading, dest, label, driving)
		res["gen"] = gen
		res["ms"] = (Time.get_ticks_usec() - t0) * 0.001
		_reroute_result = res,
		false, "GPS reroute")


func _poll_reroute(at: Vector2) -> void:
	if _reroute_task < 0 or not WorkerThreadPool.is_task_completed(_reroute_task):
		return
	WorkerThreadPool.wait_for_task_completion(_reroute_task)
	_reroute_task = -1
	if not _reroute_result.is_empty() and int(_reroute_result.get("gen", -1)) == _reroute_gen and active:
		last_compute_ms = float(_reroute_result.get("ms", 0.0))
		_apply_route(_reroute_result, at)
	_reroute_result = {}


func _wait_reroute() -> void:
	if _reroute_task >= 0:
		WorkerThreadPool.wait_for_task_completion(_reroute_task)
		_reroute_task = -1
	_reroute_result = {}


func _compute_route(origin: Vector3, heading: Vector2, dest: Vector2, label: String, driving: bool) -> Dictionary:
	var pts := PackedVector2Array()
	var man: Array[Dictionary] = []
	var road_ok := false
	var resolved_name := label

	if City.paris != null:
		road_ok = _route_paris(origin, heading, dest, driving, pts, man)
		if resolved_name.is_empty():
			resolved_name = _paris_label(dest, pts[pts.size() - 1] if not pts.is_empty() else dest)
	else:
		road_ok = _route_invented(origin, heading, dest, driving, pts, man)
		if resolved_name.is_empty():
			resolved_name = SignNames.place_at(dest)

	if pts.size() < 2:
		road_ok = false
		pts = PackedVector2Array([Vector2(origin.x, origin.z), dest])
		man.clear()

	return {
		"dest": dest,
		"name": resolved_name,
		"points": pts,
		"maneuvers": man,
		"is_road": road_ok,
	}


func _apply_route(res: Dictionary, origin_xz: Vector2) -> void:
	active = true
	fixed = false
	destination = res["dest"]
	destination_name = res["name"]
	points = res["points"]
	maneuvers = res["maneuvers"]
	is_road_route = res["is_road"]
	progress_index = 0
	progress_point = origin_xz
	off_route_distance = 0.0
	_best_progress = 0.0
	_last_reroute_pos = origin_xz
	_rebuild_distances()
	_ensure_arrive_maneuver()
	_sync_progress(origin_xz, true)


# --- Progress & maneuvers ----------------------------------------------------

func _rebuild_distances() -> void:
	var n := points.size()
	cum_dist.resize(n)
	var acc := 0.0
	if n > 0:
		cum_dist[0] = 0.0
	for i in range(1, n):
		acc += points[i - 1].distance_to(points[i])
		cum_dist[i] = acc
	total_distance = acc


func _ensure_arrive_maneuver() -> void:
	var end_pt := points[points.size() - 1] if not points.is_empty() else destination
	if maneuvers.is_empty() or maneuvers[maneuvers.size() - 1]["kind"] != Turn.ARRIVE:
		maneuvers.append({
			"dist": total_distance,
			"pos": end_pt,
			"kind": Turn.ARRIVE,
			"street": destination_name,
		})
	else:
		maneuvers[maneuvers.size() - 1]["dist"] = total_distance
		maneuvers[maneuvers.size() - 1]["pos"] = end_pt
		maneuvers[maneuvers.size() - 1]["street"] = destination_name


func _sync_progress(at: Vector2, full_scan: bool) -> float:
	var n := points.size()
	if n < 2:
		progress_index = 0
		progress_point = at
		off_route_distance = at.distance_to(destination)
		remaining_distance = off_route_distance
		return 0.0
	var last_seg := n - 2
	var lo := 0 if full_scan else maxi(0, progress_index - 3)
	var hi := last_seg if full_scan else mini(last_seg, progress_index + 18)
	if fixed:
		lo = _span.x
		hi = _span.y
		full_scan = true
	var best_idx := progress_index
	var best_pt := points[clampi(progress_index, 0, n - 1)]
	var best_d2 := INF
	for i in range(lo, hi + 1):
		var q := Geometry2D.get_closest_point_to_segment(at, points[i], points[i + 1])
		var d2 := q.distance_squared_to(at)
		if d2 < best_d2:
			best_d2 = d2
			best_idx = i
			best_pt = q
	if not full_scan and best_d2 > 28.0 * 28.0:
		for i in range(0, last_seg + 1):
			if i >= lo and i <= hi:
				continue
			var q := Geometry2D.get_closest_point_to_segment(at, points[i], points[i + 1])
			var d2 := q.distance_squared_to(at)
			if d2 < best_d2:
				best_d2 = d2
				best_idx = i
				best_pt = q

	progress_index = best_idx
	progress_point = best_pt
	off_route_distance = sqrt(best_d2)
	var progressed := cum_dist[best_idx] + points[best_idx].distance_to(best_pt)
	var tail := points[n - 1].distance_to(destination)
	remaining_distance = maxf(total_distance - progressed, 0.0) + (tail if tail > 8.0 else 0.0)
	_update_next_maneuver(progressed)
	return progressed


func _update_next_maneuver(progressed: float) -> void:
	for m in maneuvers:
		var m_dist: float = m["dist"]
		if m["kind"] == Turn.ARRIVE or m_dist > progressed + 6.0:
			next_turn_kind = m["kind"]
			next_turn_dist = maxf(m_dist - progressed, 0.0)
			if next_turn_kind == Turn.ARRIVE:
				next_turn_dist = remaining_distance
			next_turn_street = m["street"]
			return
	next_turn_kind = Turn.ARRIVE
	next_turn_dist = remaining_distance
	next_turn_street = destination_name


# --- Paris carriageway graph & A* --------------------------------------------

func _ensure_paris_graph(roads: ParisRoads) -> void:
	if _roads_ref != null and _roads_ref.get_ref() == roads and _seg_count > 0:
		return
	_roads_ref = weakref(roads)
	var arm_count := roads.arm_node.size()
	_arm_to_seg = PackedInt32Array()
	_arm_to_seg.resize(arm_count)
	_arm_to_seg.fill(-1)
	_seg_lanes.clear()
	_seg_count = 0

	var lane_to := roads.lane_to
	for l in roads.lanes:
		var arm := lane_to[l]
		var s := _arm_to_seg[arm]
		if s < 0:
			s = _seg_count
			_seg_count += 1
			_arm_to_seg[arm] = s
			var arr := PackedInt32Array()
			arr.append(l)
			_seg_lanes.append(arr)
		else:
			_seg_lanes[s].append(l)

	_seg_rep_lane.resize(_seg_count)
	_seg_len.resize(_seg_count)
	_seg_speed.resize(_seg_count)
	_seg_start_xz.resize(_seg_count)
	_seg_end_xz.resize(_seg_count)
	_seg_y.resize(_seg_count)
	var lane_at := roads.lane_at
	var lane_points := roads.lane_points
	var lane_length := roads.lane_length
	var lane_speed := roads.lane_speed
	for s in _seg_count:
		var lanes := _seg_lanes[s]
		var rep := lanes[lanes.size() / 2]
		_seg_rep_lane[s] = rep
		_seg_len[s] = maxf(lane_length[rep], 1.0)
		_seg_speed[s] = maxf(lane_speed[rep], 4.0)
		var p0 := lane_points[lane_at[rep]]
		var p1 := lane_points[lane_at[rep + 1] - 1]
		_seg_start_xz[s] = Vector2(p0.x, p0.z)
		_seg_end_xz[s] = Vector2(p1.x, p1.z)
		_seg_y[s] = (p0.y + p1.y) * 0.5

	# Compact CSR adjacency (one best legal turn per carriageway pair) + reverse adjacency for reachability.
	_adj_at.resize(_seg_count + 1)
	var adj_to_tmp := PackedInt32Array()
	var adj_turn_tmp := PackedInt32Array()
	var adj_cost_tmp := PackedFloat32Array()
	var rev_adj: Array[PackedInt32Array] = []
	rev_adj.resize(_seg_count)
	var turn_at := roads.turn_at
	var turn_points := roads.turn_points
	var turn_to := roads.turn_to
	var turn_kind := roads.turn_kind
	var turns_arr := roads.turns
	var arm_to_seg := _arm_to_seg

	for u in _seg_count:
		_adj_at[u] = adj_to_tmp.size()
		var best_v := PackedInt32Array()
		var best_t := PackedInt32Array()
		var best_c := PackedFloat32Array()
		var best_s := PackedFloat32Array()
		var rep_u := _seg_rep_lane[u]
		var spd_u := _seg_speed[u]
		for l in _seg_lanes[u]:
			var l_pen := 0.0 if l == rep_u else 0.05
			for t in turns_arr[l]:
				var v := arm_to_seg[lane_to[turn_to[t]]]
				if v < 0 or v == u:
					continue
				var ta := turn_at[t]
				var tb := turn_at[t + 1] - 1
				var tlen := turn_points[ta].distance_to(turn_points[tb]) * 1.15
				var kind := turn_kind[t]
				var pen := 0.0 if kind == ParisRoads.STRAIGHT else (UTURN_PENALTY if kind == ParisRoads.BACK else TURN_PENALTY)
				var c := tlen / spd_u + pen
				var score := c + l_pen
				var idx := best_v.find(v)
				if idx < 0:
					best_v.append(v)
					best_t.append(t)
					best_c.append(c)
					best_s.append(score)
				elif score < best_s[idx]:
					best_t[idx] = t
					best_c[idx] = c
					best_s[idx] = score
		for k in best_v.size():
			var v := best_v[k]
			adj_to_tmp.append(v)
			adj_turn_tmp.append(best_t[k])
			adj_cost_tmp.append(best_c[k])
			rev_adj[v].append(u)
	_adj_at[_seg_count] = adj_to_tmp.size()
	_adj_to = adj_to_tmp
	_adj_turn = adj_turn_tmp
	_adj_cost = adj_cost_tmp

	# Main navigable network (reachable to/from Notre-Dame) so destinations never snap to
	# outbound-only exit stubs and starts never strand on map-edge exit lanes.
	var hub := 0
	var hub_near := roads.nearest(ParisMap.START_CAR)
	if hub_near[2] < INF:
		hub = arm_to_seg[lane_to[int(hub_near[0])]]
	_seg_fwd_reach = PackedByteArray()
	_seg_fwd_reach.resize(_seg_count)
	var q := PackedInt32Array()
	q.resize(_seg_count)
	var qh := 0
	var qt := 0
	_seg_fwd_reach[hub] = 1
	q[qt] = hub
	qt += 1
	while qh < qt:
		var u := q[qh]
		qh += 1
		for e in range(_adj_at[u], _adj_at[u + 1]):
			var v := _adj_to[e]
			if _seg_fwd_reach[v] == 0:
				_seg_fwd_reach[v] = 1
				q[qt] = v
				qt += 1

	_seg_rev_reach = PackedByteArray()
	_seg_rev_reach.resize(_seg_count)
	qh = 0
	qt = 0
	_seg_rev_reach[hub] = 1
	q[qt] = hub
	qt += 1
	while qh < qt:
		var u := q[qh]
		qh += 1
		for v in rev_adj[u]:
			if _seg_rev_reach[v] == 0:
				_seg_rev_reach[v] = 1
				q[qt] = v
				qt += 1

	# Pre-allocate reusable A* scratch arrays once.
	_search_id = 0
	_g_score.resize(_seg_count)
	_seen_stamp.resize(_seg_count)
	_seen_stamp.fill(0)
	_closed_stamp.resize(_seg_count)
	_closed_stamp.fill(0)
	_came_from.resize(_seg_count)
	_came_turn.resize(_seg_count)
	_goal_stamp.resize(_seg_count)
	_goal_stamp.fill(0)
	_goal_along.resize(_seg_count)
	_goal_pen.resize(_seg_count)
	_goal_lane.resize(_seg_count)
	if _heap_node.size() < 2048:
		_heap_node.resize(2048)
		_heap_f.resize(2048)


## Finds nearby Paris carriageways in 2D XZ without calling ParisMap.ground_height() (zero disk I/O).
## Returns Array of [seg, lane, along, dist2d, dir_xz, y_diff, eff_d].
func _paris_candidates(roads: ParisRoads, at: Vector2, use_y: bool, ref_y: float, reach_mask: PackedByteArray, extra_radius: float) -> Array:
	var best_by_seg := {}
	var min_d := INF
	var reach := 60.0
	var lane_to := roads.lane_to
	var lane_at := roads.lane_at
	var lane_points := roads.lane_points
	var lane_cells := roads._lane_cells
	var middle := roads._middle
	var span := roads._span
	var arm_to_seg := _arm_to_seg

	while reach <= 2400.0:
		var n := ceili(reach / ParisRoads.LANE_CELL) + 1
		var c := Vector2i(floori(at.x / ParisRoads.LANE_CELL), floori(at.y / ParisRoads.LANE_CELL))
		for j in range(-n, n + 1):
			for i in range(-n, n + 1):
				var bucket: Variant = lane_cells.get(c + Vector2i(i, j))
				if bucket == null:
					continue
				for l: int in bucket:
					var s := arm_to_seg[lane_to[l]]
					if s < 0 or reach_mask[s] == 0:
						continue
					var mid := middle[l]
					var dx := mid.x - at.x
					var dz := mid.z - at.y
					var lim := reach + span[l]
					if dx * dx + dz * dz > lim * lim:
						continue
					var along := 0.0
					var local_d := INF
					var local_along := 0.0
					var local_dir := Vector2.RIGHT
					var local_y := mid.y
					for k in range(lane_at[l], lane_at[l + 1] - 1):
						var a3 := lane_points[k]
						var b3 := lane_points[k + 1]
						var a2 := Vector2(a3.x, a3.z)
						var b2 := Vector2(b3.x, b3.z)
						var q2 := Geometry2D.get_closest_point_to_segment(at, a2, b2)
						var d2 := q2.distance_to(at)
						var seg3 := a3.distance_to(b3)
						if d2 < local_d:
							local_d = d2
							var frac := a2.distance_to(q2) / maxf(a2.distance_to(b2), 0.001)
							local_along = along + seg3 * clampf(frac, 0.0, 1.0)
							var ab2 := b2 - a2
							local_dir = ab2.normalized() if ab2.length_squared() > 1e-6 else local_dir
							local_y = lerpf(a3.y, b3.y, clampf(frac, 0.0, 1.0))
						along += seg3
					var y_diff := absf(local_y - ref_y) if use_y else 0.0
					var eff_d := local_d + (maxf(y_diff - 3.5, 0.0) * 8.0 if use_y else 0.0)
					var prev: Variant = best_by_seg.get(s)
					if prev == null or eff_d < float((prev as Array)[6]):
						best_by_seg[s] = [s, l, local_along, local_d, local_dir, y_diff, eff_d]
						if eff_d < min_d:
							min_d = eff_d
		if min_d + extra_radius <= reach:
			break
		reach *= 2.0

	var out: Array = []
	var cutoff := min_d + extra_radius
	for cand: Array in best_by_seg.values():
		if float(cand[6]) <= cutoff:
			out.append(cand)
	out.sort_custom(func(a: Array, b: Array) -> bool: return float(a[6]) < float(b[6]))
	if out.size() > 12:
		out.resize(12)
	return out


func _route_paris(origin: Vector3, heading: Vector2, dest: Vector2, driving: bool, out_pts: PackedVector2Array, out_man: Array[Dictionary]) -> bool:
	var roads := City.paris.roads
	_ensure_paris_graph(roads)
	if _seg_count == 0:
		return false

	var origin_xz := Vector2(origin.x, origin.z)
	var starts := _paris_candidates(roads, origin_xz, true, origin.y, _seg_rev_reach, 26.0)
	var goals := _paris_candidates(roads, dest, false, 0.0, _seg_fwd_reach, 38.0)
	if starts.is_empty() or goals.is_empty():
		return false

	_search_id += 1
	var sid := _search_id
	var inv_h := 1.0 / PARIS_HEUR_SPEED
	var gx := dest.x
	var gz := dest.y

	# Local refs avoid repeated property lookups in the A* hot loop.
	var adj_at := _adj_at
	var adj_to := _adj_to
	var adj_turn := _adj_turn
	var adj_cost := _adj_cost
	var seg_len := _seg_len
	var seg_speed := _seg_speed
	var seg_end := _seg_end_xz
	var g_score := _g_score
	var seen_stamp := _seen_stamp
	var closed_stamp := _closed_stamp
	var came_from := _came_from
	var came_turn := _came_turn
	var goal_stamp := _goal_stamp
	var goal_along := _goal_along
	var goal_pen := _goal_pen
	var goal_lane := _goal_lane
	var heap_node := _heap_node
	var heap_f := _heap_f
	var heap_cap := heap_node.size()

	var goal_margin := 0.0
	for g: Array in goals:
		var gs: int = g[0]
		var gd: float = g[3]
		goal_stamp[gs] = sid
		goal_along[gs] = float(g[2])
		goal_pen[gs] = gd / 3.5
		goal_lane[gs] = int(g[1])
		goal_margin = maxf(goal_margin, gd + 8.0)

	var heap_size := 0
	var best_cost := INF
	var best_goal_seg := -1
	var best_goal_prev := -1
	var best_goal_turn := -1
	var best_same_start: Array = []

	var has_heading := driving and heading.length_squared() > 0.25
	var hdir := heading.normalized() if has_heading else Vector2.ZERO
	var start_info := {}

	for sc: Array in starts:
		var s: int = sc[0]
		var lane: int = sc[1]
		var along: float = sc[2]
		var dist2d: float = sc[3]
		var ldir: Vector2 = sc[4]
		var y_diff: float = sc[5]
		var start_pen := dist2d / 4.0 + maxf(y_diff - 3.5, 0.0) * 2.0
		if has_heading:
			var align := ldir.dot(hdir)
			if align < 0.0:
				start_pen += 5.5 * (-align)
		start_info[s] = [lane, along]

		if goal_stamp[s] == sid and goal_along[s] >= along - 5.0:
			var same_c := start_pen + maxf(goal_along[s] - along, 0.0) / seg_speed[s] + goal_pen[s]
			if same_c < best_cost:
				best_cost = same_c
				best_goal_seg = s
				best_goal_prev = -1
				best_goal_turn = -1
				best_same_start = [s, lane, along, goal_along[s]]

		var rem_len := maxf(seg_len[s] - along, 0.0)
		var g0 := start_pen + rem_len / seg_speed[s]
		if seen_stamp[s] != sid or g0 < g_score[s]:
			seen_stamp[s] = sid
			g_score[s] = g0
			came_from[s] = -1
			came_turn[s] = -1
			var ep := seg_end[s]
			var f0 := g0 + maxf(sqrt((ep.x - gx) * (ep.x - gx) + (ep.y - gz) * (ep.y - gz)) - goal_margin, 0.0) * inv_h
			if heap_size >= heap_cap:
				heap_cap *= 2
				heap_node.resize(heap_cap)
				heap_f.resize(heap_cap)
			var hi := heap_size
			heap_size += 1
			while hi > 0:
				var p := (hi - 1) >> 1
				if heap_f[p] <= f0:
					break
				heap_node[hi] = heap_node[p]
				heap_f[hi] = heap_f[p]
				hi = p
			heap_node[hi] = s
			heap_f[hi] = f0

	# Inlined binary-heap A* loop.
	while heap_size > 0:
		var u := heap_node[0]
		var uf := heap_f[0]
		heap_size -= 1
		if heap_size > 0:
			var ln := heap_node[heap_size]
			var lf := heap_f[heap_size]
			var pi := 0
			var half := heap_size >> 1
			while pi < half:
				var lch := (pi << 1) + 1
				var rch := lch + 1
				var best_ch := rch if (rch < heap_size and heap_f[rch] < heap_f[lch]) else lch
				if lf <= heap_f[best_ch]:
					break
				heap_node[pi] = heap_node[best_ch]
				heap_f[pi] = heap_f[best_ch]
				pi = best_ch
			heap_node[pi] = ln
			heap_f[pi] = lf

		if uf >= best_cost:
			break
		if closed_stamp[u] == sid:
			continue
		closed_stamp[u] = sid
		var gu := g_score[u]

		for e in range(adj_at[u], adj_at[u + 1]):
			var v := adj_to[e]
			var tc := adj_cost[e]
			if goal_stamp[v] == sid:
				var cand := gu + tc + goal_along[v] / seg_speed[v] + goal_pen[v]
				if cand < best_cost:
					best_cost = cand
					best_goal_seg = v
					best_goal_prev = u
					best_goal_turn = adj_turn[e]
					best_same_start.clear()
			if closed_stamp[v] == sid:
				continue
			var ng := gu + tc + seg_len[v] / seg_speed[v]
			if seen_stamp[v] != sid or ng < g_score[v]:
				seen_stamp[v] = sid
				g_score[v] = ng
				came_from[v] = u
				came_turn[v] = adj_turn[e]
				var ep := seg_end[v]
				var fv := ng + maxf(sqrt((ep.x - gx) * (ep.x - gx) + (ep.y - gz) * (ep.y - gz)) - goal_margin, 0.0) * inv_h
				if heap_size >= heap_cap:
					heap_cap *= 2
					heap_node.resize(heap_cap)
					heap_f.resize(heap_cap)
				var hi := heap_size
				heap_size += 1
				while hi > 0:
					var p := (hi - 1) >> 1
					if heap_f[p] <= fv:
						break
					heap_node[hi] = heap_node[p]
					heap_f[hi] = heap_f[p]
					hi = p
				heap_node[hi] = v
				heap_f[hi] = fv

	_heap_node = heap_node
	_heap_f = heap_f

	if best_goal_seg < 0:
		return false

	if not best_same_start.is_empty():
		var lane: int = best_same_start[1]
		var a0: float = best_same_start[2]
		var a1: float = best_same_start[3]
		_append_lane_slice(out_pts, roads, lane, a0, maxf(a1, a0 + 0.5))
		return out_pts.size() >= 2

	var seg_seq := PackedInt32Array()
	var turn_seq := PackedInt32Array()
	seg_seq.append(best_goal_seg)
	var cur := best_goal_prev
	var cur_turn := best_goal_turn
	while cur >= 0:
		turn_seq.append(cur_turn)
		seg_seq.append(cur)
		cur_turn = came_turn[cur]
		cur = came_from[cur]
	seg_seq.reverse()
	turn_seq.reverse()

	_build_paris_polyline(roads, seg_seq, turn_seq, start_info, out_pts, out_man)
	return out_pts.size() >= 2


func _build_paris_polyline(roads: ParisRoads, seg_seq: PackedInt32Array, turn_seq: PackedInt32Array, start_info: Dictionary, out_pts: PackedVector2Array, out_man: Array[Dictionary]) -> void:
	var count := seg_seq.size()
	var s0 := seg_seq[0]
	var sinfo: Array = start_info[s0]
	var start_lane: int = sinfo[0]
	var start_along: float = sinfo[1]
	var first_out_lane := roads.turn_from[turn_seq[0]] if not turn_seq.is_empty() else start_lane
	var acc_dist := 0.0
	if start_lane == first_out_lane:
		acc_dist += _append_lane_slice(out_pts, roads, start_lane, start_along, roads.lane_length[start_lane])
	else:
		acc_dist += _append_lane_blend(out_pts, roads, start_lane, first_out_lane, start_along, roads.lane_length[start_lane])

	var prev_street := _paris_street_of_lane(roads, first_out_lane)

	for i in turn_seq.size():
		var t := turn_seq[i]
		var in_lane := roads.turn_from[t]
		var out_lane := roads.turn_to[t]
		var ta := roads.turn_at[t]
		var tb := roads.turn_at[t + 1]
		var turn_pos := Vector2(roads.turn_points[ta].x, roads.turn_points[ta].z)
		var turn_dist := acc_dist
		for k in range(ta, tb):
			var p3 := roads.turn_points[k]
			acc_dist += _append_pt(out_pts, Vector2(p3.x, p3.z))

		var next_street := _paris_street_of_lane(roads, out_lane)
		var m_kind := _classify_paris_turn(roads, in_lane, out_lane, t, seg_seq[i], prev_street, next_street)
		if m_kind != Turn.STRAIGHT:
			out_man.append({
				"dist": turn_dist,
				"pos": turn_pos,
				"kind": m_kind,
				"street": next_street,
			})
		if not next_street.is_empty():
			prev_street = next_street

		var next_seg := seg_seq[i + 1]
		var is_last := i + 1 == count - 1
		if is_last:
			var g_along := clampf(_goal_along[next_seg], 0.0, roads.lane_length[out_lane])
			acc_dist += _append_lane_slice(out_pts, roads, out_lane, 0.0, g_along)
		else:
			var leave_lane := roads.turn_from[turn_seq[i + 1]]
			if out_lane == leave_lane:
				acc_dist += _append_lane_slice(out_pts, roads, out_lane, 0.0, roads.lane_length[out_lane])
			else:
				acc_dist += _append_lane_blend(out_pts, roads, out_lane, leave_lane, 0.0, roads.lane_length[out_lane])

	_simplify_polyline(out_pts, 0.35)


func _classify_paris_turn(roads: ParisRoads, in_lane: int, out_lane: int, turn_idx: int, seg_u: int, prev_street: String, next_street: String) -> int:
	var kind := roads.turn_kind[turn_idx]
	if kind == ParisRoads.BACK:
		return Turn.UTURN
	var ia := roads.lane_at[in_lane]
	var ib := roads.lane_at[in_lane + 1] - 1
	var oa := roads.lane_at[out_lane]
	var ob := roads.lane_at[out_lane + 1] - 1
	var d_in := Vector2(roads.lane_points[ib].x - roads.lane_points[maxi(ia, ib - 1)].x,
			roads.lane_points[ib].z - roads.lane_points[maxi(ia, ib - 1)].z)
	var d_out := Vector2(roads.lane_points[mini(ob, oa + 1)].x - roads.lane_points[oa].x,
			roads.lane_points[mini(ob, oa + 1)].z - roads.lane_points[oa].z)
	if d_in.length_squared() < 1e-6 or d_out.length_squared() < 1e-6:
		return Turn.STRAIGHT
	d_in = d_in.normalized()
	d_out = d_out.normalized()
	# In XZ (+X east, +Z south): positive cross = right turn, negative cross = left turn.
	var ang := atan2(d_in.x * d_out.y - d_in.y * d_out.x, d_in.dot(d_out))
	var deg := rad_to_deg(ang)
	var abs_deg := absf(deg)
	if abs_deg > 145.0:
		return Turn.UTURN
	if abs_deg >= 46.0:
		return Turn.RIGHT if deg > 0.0 else Turn.LEFT
	var has_choice := (_adj_at[seg_u + 1] - _adj_at[seg_u]) > 1
	var street_changed := not prev_street.is_empty() and not next_street.is_empty() and prev_street != next_street
	if abs_deg >= 24.0 and (kind != ParisRoads.STRAIGHT or has_choice or street_changed):
		return Turn.SLIGHT_RIGHT if deg > 0.0 else Turn.SLIGHT_LEFT
	return Turn.STRAIGHT


func _paris_street_of_lane(roads: ParisRoads, lane: int) -> String:
	if roads.on_ring(lane):
		return ParisMap.RING_ROAD
	var mid := roads.place_on(lane, roads.lane_length[lane] * 0.5)[0] as Vector3
	return City.paris.street_name(mid)


func _paris_label(dest: Vector2, road_end: Vector2) -> String:
	var s := City.paris.street_name(Vector3(dest.x, 0.0, dest.y))
	if s.is_empty():
		s = City.paris.street_name(Vector3(road_end.x, 0.0, road_end.y))
	return s if not s.is_empty() else "Destination"


static func _append_pt(out_pts: PackedVector2Array, p: Vector2) -> float:
	var n := out_pts.size()
	if n > 0:
		var d := out_pts[n - 1].distance_to(p)
		if d < 0.5:
			return 0.0
		out_pts.append(p)
		return d
	out_pts.append(p)
	return 0.0


## Exact Douglas-Peucker simplification: preserves every bend within `tol` meters while thinning straightaways.
static func _simplify_polyline(pts: PackedVector2Array, tol: float) -> void:
	var n := pts.size()
	if n <= 3:
		return
	var keep := PackedByteArray()
	keep.resize(n)
	keep[0] = 1
	keep[n - 1] = 1
	var tol2 := tol * tol
	var stack := PackedInt32Array([0, n - 1])
	while not stack.is_empty():
		var hi := stack[stack.size() - 1]
		var lo := stack[stack.size() - 2]
		stack.resize(stack.size() - 2)
		var a := pts[lo]
		var b := pts[hi]
		var best_i := -1
		var best_d2 := tol2
		for i in range(lo + 1, hi):
			var d2 := pts[i].distance_squared_to(Geometry2D.get_closest_point_to_segment(pts[i], a, b))
			if d2 > best_d2:
				best_d2 = d2
				best_i = i
		if best_i >= 0:
			keep[best_i] = 1
			stack.append(lo)
			stack.append(best_i)
			stack.append(best_i)
			stack.append(hi)
	var write := 0
	for i in n:
		if keep[i] != 0:
			pts[write] = pts[i]
			write += 1
	pts.resize(write)


static func _append_lane_slice(out_pts: PackedVector2Array, roads: ParisRoads, lane: int, from_along: float, to_along: float) -> float:
	var len_l := roads.lane_length[lane]
	var a0 := clampf(from_along, 0.0, len_l)
	var a1 := clampf(to_along, a0, len_l)
	var added := 0.0
	var p_start: Vector3 = roads.place_on(lane, a0)[0]
	added += _append_pt(out_pts, Vector2(p_start.x, p_start.z))
	var acc := 0.0
	for i in range(roads.lane_at[lane], roads.lane_at[lane + 1] - 1):
		var pa := roads.lane_points[i]
		var pb := roads.lane_points[i + 1]
		var seg_d := pa.distance_to(pb)
		var next_acc := acc + seg_d
		if next_acc > a0 + 0.5 and next_acc < a1 - 0.5:
			added += _append_pt(out_pts, Vector2(pb.x, pb.z))
		acc = next_acc
	var p_end: Vector3 = roads.place_on(lane, a1)[0]
	added += _append_pt(out_pts, Vector2(p_end.x, p_end.z))
	return added


## Smoothly transitions between two parallel lanes of the same Paris carriageway.
static func _append_lane_blend(out_pts: PackedVector2Array, roads: ParisRoads, from_lane: int, to_lane: int, from_along: float, to_along: float) -> float:
	var len_a := maxf(roads.lane_length[from_lane], 0.01)
	var len_b := maxf(roads.lane_length[to_lane], 0.01)
	var a0 := clampf(from_along, 0.0, len_a)
	var a1 := clampf(to_along, a0, len_a)
	var span := maxf(a1 - a0, 1.0)
	var steps := clampi(ceili(span / 8.0), 2, 24)
	var added := 0.0
	for i in range(steps + 1):
		var u := float(i) / steps
		var dist_a := lerpf(a0, a1, u)
		var dist_b := (dist_a / len_a) * len_b
		var pa: Vector3 = roads.place_on(from_lane, dist_a)[0]
		var pb: Vector3 = roads.place_on(to_lane, dist_b)[0]
		var w := smoothstep(0.15, 0.85, u)
		added += _append_pt(out_pts, Vector2(lerpf(pa.x, pb.x, w), lerpf(pa.z, pb.z, w)))
	return added


# --- Invented city analytical grid router ------------------------------------

static func _snap_grid(p: Vector2) -> Dictionary:
	var hb := City.half_blocks
	var he := City.half_extent
	var cx := clampf(p.x, -he, he)
	var cz := clampf(p.y, -he, he)
	var ix := clampi(roundi(cx / City.BLOCK), -hb, hb)
	var iz := clampi(roundi(cz / City.BLOCK), -hb, hb)
	var dx := absf(cx - ix * City.BLOCK)
	var dz := absf(cz - iz * City.BLOCK)
	if dx < dz:
		var z0 := clampi(floori(cz / City.BLOCK), -hb, hb)
		var z1 := clampi(ceili(cz / City.BLOCK), -hb, hb)
		return {
			"axis": 1, "line": ix, "pos": Vector2(ix * City.BLOCK, cz),
			"a": Vector2i(ix, z0), "b": Vector2i(ix, z1),
		}
	var x0 := clampi(floori(cx / City.BLOCK), -hb, hb)
	var x1 := clampi(ceili(cx / City.BLOCK), -hb, hb)
	return {
		"axis": 0, "line": iz, "pos": Vector2(cx, iz * City.BLOCK),
		"a": Vector2i(x0, iz), "b": Vector2i(x1, iz),
	}


func _route_invented(origin: Vector3, heading: Vector2, dest: Vector2, driving: bool, out_pts: PackedVector2Array, out_man: Array[Dictionary]) -> bool:
	var s := _snap_grid(Vector2(origin.x, origin.z))
	var g := _snap_grid(dest)
	var sp: Vector2 = s["pos"]
	var gp: Vector2 = g["pos"]

	if int(s["axis"]) == int(g["axis"]) and int(s["line"]) == int(g["line"]):
		if sp.distance_to(gp) < 1.0:
			out_pts.append(sp)
			out_pts.append(dest)
			return true
		var d := (gp - sp).normalized()
		var right := Vector2(-d.y, d.x) * City.lane_offset(0)
		out_pts.append(sp + right)
		out_pts.append(gp + right)
		return true

	var has_h := driving and heading.length_squared() > 0.25
	var hdir := heading.normalized() if has_h else Vector2.ZERO
	var best_score := INF
	var best_nodes: Array[Vector2] = []

	var sa: Vector2i = s["a"]
	var sb: Vector2i = s["b"]
	var s_ends: Array[Vector2i] = [sa]
	if sb != sa:
		s_ends.append(sb)
	var ga: Vector2i = g["a"]
	var gb: Vector2i = g["b"]
	var g_ends: Array[Vector2i] = [ga]
	if gb != ga:
		g_ends.append(gb)

	for u in s_ends:
		var up := Vector2(u.x * City.BLOCK, u.y * City.BLOCK)
		for v in g_ends:
			var vp := Vector2(v.x * City.BLOCK, v.y * City.BLOCK)
			var corners: Array[Vector2] = []
			if u.x == v.x or u.y == v.y:
				corners.append(up)
			else:
				corners.append(Vector2(vp.x, up.y))
				corners.append(Vector2(up.x, vp.y))
			for corner in corners:
				var raw: Array[Vector2] = [sp, up, corner, vp, gp]
				var cleaned := _clean_grid_nodes(raw)
				if cleaned.size() < 2:
					continue
				var dist := 0.0
				var turns := 0
				for i in range(1, cleaned.size()):
					dist += cleaned[i - 1].distance_to(cleaned[i])
					if i >= 2:
						turns += 1
				var pen := turns * 18.0
				if has_h:
					var init_dir := (cleaned[1] - cleaned[0]).normalized()
					var align := init_dir.dot(hdir)
					if align < -0.25:
						pen += 140.0 * (-align)
				var score := dist + pen
				if score < best_score:
					best_score = score
					best_nodes = cleaned

	if best_nodes.size() < 2:
		return false

	_build_invented_polyline(best_nodes, out_pts, out_man)
	return out_pts.size() >= 2


static func _clean_grid_nodes(raw: Array[Vector2]) -> Array[Vector2]:
	var pts: Array[Vector2] = []
	for p in raw:
		if pts.is_empty() or pts[pts.size() - 1].distance_to(p) > 0.5:
			pts.append(p)
	var out: Array[Vector2] = []
	for p in pts:
		while out.size() >= 2:
			var a := out[out.size() - 2]
			var b := out[out.size() - 1]
			var d1 := (b - a).normalized()
			var d2 := (p - b).normalized()
			if d1.dot(d2) > 0.999 or d1.dot(d2) < -0.999:
				out.pop_back()
			else:
				break
		if out.is_empty() or out[out.size() - 1].distance_to(p) > 0.5:
			out.append(p)
	return out


func _build_invented_polyline(nodes: Array[Vector2], out_pts: PackedVector2Array, out_man: Array[Dictionary]) -> void:
	var lane_off := City.lane_offset(0)
	var corner_r := City.ROAD_HALF + 2.0
	var n := nodes.size()
	var acc_dist := 0.0

	for i in range(n - 1):
		var a := nodes[i]
		var b := nodes[i + 1]
		var seg_v := b - a
		var seg_len := seg_v.length()
		if seg_len < 0.1:
			continue
		var d := seg_v / seg_len
		var r := Vector2(-d.y, d.x) * lane_off
		var trim_a := minf(corner_r, seg_len * 0.45) if i > 0 else 0.0
		var trim_b := minf(corner_r, seg_len * 0.45) if i + 1 < n - 1 else 0.0
		var p0 := a + d * trim_a + r
		var p1 := b - d * trim_b + r
		acc_dist += _append_pt(out_pts, p0)
		acc_dist += _append_pt(out_pts, p1)

		if i + 1 < n - 1:
			var nxt := nodes[i + 2]
			var nd := (nxt - b).normalized()
			var nr := Vector2(-nd.y, nd.x) * lane_off
			var trim_n := minf(corner_r, b.distance_to(nxt) * 0.45)
			var p2 := b + nd * trim_n + nr
			var ctrl := b + r + nr
			var turn_dist := acc_dist
			for k in range(1, 7):
				var t := k / 6.0
				var q := p1 * (1.0 - t) * (1.0 - t) + ctrl * 2.0 * (1.0 - t) * t + p2 * t * t
				acc_dist += _append_pt(out_pts, q)
			var cross := d.x * nd.y - d.y * nd.x
			var kind := Turn.RIGHT if cross > 0.0 else Turn.LEFT
			out_man.append({
				"dist": turn_dist,
				"pos": b,
				"kind": kind,
				"street": _invented_road_name(b, nd),
			})


static func _invented_road_name(at: Vector2, dir: Vector2) -> String:
	if absf(dir.x) > absf(dir.y):
		return SignNames.street_name(roundi(at.y / City.BLOCK))
	return SignNames.avenue_name(roundi(at.x / City.BLOCK))
