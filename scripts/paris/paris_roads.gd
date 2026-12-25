class_name ParisRoads
extends RefCounted
## The streets of Paris as traffic and people see them, made by tools/paris/roads.py.
##
## A "lane" leads from one junction to the next, a "turn" through a junction from one lane to another.
## An "arm" is a street where it meets a junction; its crosswalk runs from arm_a to arm_b. People walk
## along "links" between the points of `walk`.

enum { STRAIGHT, RIGHT, LEFT, BACK }
enum { GREEN, AMBER, RED }
const CYCLE := 46.0             ## Of the traffic lights (s): phase 0 has the main street, 1 the other.
const GREENS := [[0.0, 21.0], [25.0, 40.0]]
const AMBER_TIME := 3.0
const CELL := 40.0              ## Of the grid that finds links.
const LANE_CELL := 100.0        ## Of the one that finds lanes.

var lane_at: PackedInt32Array
var lane_points: PackedVector3Array
var lane_from: PackedInt32Array
var lane_to: PackedInt32Array
var lane_speed: PackedFloat32Array
var turn_at: PackedInt32Array
var turn_points: PackedVector3Array
var turn_from: PackedInt32Array
var turn_to: PackedInt32Array
var turn_kind: PackedInt32Array
var against_at: PackedInt32Array
var against: PackedInt32Array           ## The turns that get in the way of a turn.
var node: PackedVector3Array
var node_lights: PackedInt32Array
var arm_node: PackedInt32Array
var arm_phase: PackedInt32Array
var arm_a: PackedVector3Array
var arm_b: PackedVector3Array
var walk: PackedVector2Array
var links: PackedInt32Array             ## From, to, arm of the crosswalk or -1; and so on.
var spaces: PackedVector3Array          ## Where cars are parked...
var space_ways: PackedVector2Array      ## ...and which way they face (x, z).

var lanes := 0
var lane_length := PackedFloat32Array()         ## Precomputed length of every lane (m).
var walk_y := PackedFloat32Array()              ## Precomputed ground height of every footpath vertex.
var turns: Array[PackedInt32Array] = []         ## Lane -> turns from its end.
var ways: Array[PackedInt32Array] = []          ## Point of `walk` -> next point, arm, next point, arm...
var _lane_cells := {}                           ## Vector2i -> the lanes with their middle in that square of LANE_CELL
var _middle := PackedVector3Array()             ## Of every lane...
var _span := PackedFloat32Array()               ## ...and how far it reaches from there.
var _max_span := 0.0
var _link_cells := {}                           ## Vector2i -> PackedInt32Array of links


static func open(map: ParisMap = null) -> ParisRoads:
	var r := ParisRoads.new()
	var d := ParisMap.read("roads.bin")
	for k: String in d:
		r.set(k, d[k])
	r.lanes = r.lane_from.size()
	r.lane_length.resize(r.lanes)
	r.turns.resize(r.lanes)
	for t in r.turn_from.size():
		r.turns[r.turn_from[t]].append(t)
	for l in r.lanes:
		var a_idx := r.lane_at[l]
		var b_idx := r.lane_at[l + 1]
		var box := AABB(r.lane_points[a_idx], Vector3.ZERO)
		var total := 0.0
		for i in range(a_idx + 1, b_idx):
			box = box.expand(r.lane_points[i])
			total += r.lane_points[i - 1].distance_to(r.lane_points[i])
		r.lane_length[l] = total
		var sp := box.size.length() * 0.5
		r._middle.append(box.get_center())
		r._span.append(sp)
		r._max_span = maxf(r._max_span, sp)
		var c := Vector2i(floori(r._middle[l].x / LANE_CELL), floori(r._middle[l].z / LANE_CELL))
		if not r._lane_cells.has(c):
			r._lane_cells[c] = []
		(r._lane_cells[c] as Array).append(l)
	r.ways.resize(r.walk.size())
	r.walk_y.resize(r.walk.size())
	if map != null:
		for i in r.walk.size():
			var w := r.walk[i]
			r.walk_y[i] = map.ground_height(w.x, w.y)
	for i in range(0, r.links.size(), 3):
		var a := r.links[i]
		var b := r.links[i + 1]
		r.ways[a].append_array([b, r.links[i + 2]])
		r.ways[b].append_array([a, r.links[i + 2]])
		var m := (r.walk[a] + r.walk[b]) * 0.5
		var c := Vector2i((m / CELL).floor())
		if not r._link_cells.has(c):
			r._link_cells[c] = []
		(r._link_cells[c] as Array).append(i)
	return r


func length_of(lane: int) -> float:
	return lane_length[lane]


## The lanes that come closer than `reach` to p.
func lanes_near(p: Vector3, reach: float) -> PackedInt32Array:
	var out := PackedInt32Array()
	var n := ceili(reach / LANE_CELL) + 1
	var c := Vector2i(floori(p.x / LANE_CELL), floori(p.z / LANE_CELL))
	for j in range(-n, n + 1):
		for i in range(-n, n + 1):
			for l: int in _lane_cells.get(c + Vector2i(i, j), []):
				if _middle[l].distance_to(p) < reach + _span[l]:
					out.append(l)
	return out


## The place `along` meters after the start of a lane: [position, direction].
func place_on(lane: int, along: float) -> Array:
	var i := lane_at[lane]
	var last := lane_at[lane + 1] - 2
	while true:
		var a := lane_points[i]
		var ab := lane_points[i + 1] - a
		var l := ab.length()
		if along <= l or i == last:
			return [a + ab * clampf(along / maxf(l, 0.01), 0.0, 1.0), ab.normalized()]
		along -= l
		i += 1
	return []


## The nearest place on a lane: [lane, meters from its start, distance]. Uses _lane_cells so cost is O(1).
func nearest(p: Vector3) -> Array:
	var best := [0, 0.0, INF]
	var c := Vector2i(floori(p.x / LANE_CELL), floori(p.z / LANE_CELL))
	var max_ring := ceili(_max_span / LANE_CELL) + 3
	for ring in range(0, max_ring + 1):
		for j in range(-ring, ring + 1):
			for i in range(-ring, ring + 1):
				if ring > 0 and absi(i) < ring and absi(j) < ring:
					continue
				for l: int in _lane_cells.get(c + Vector2i(i, j), []):
					_check_lane_nearest(l, p, best)
		if best[2] < INF and ring * LANE_CELL > best[2] + _max_span:
			return best
	if best[2] == INF:
		for l in lanes:
			_check_lane_nearest(l, p, best)
	return best


func _check_lane_nearest(l: int, p: Vector3, best: Array) -> void:
	if _middle[l].distance_to(p) - _span[l] > best[2]:
		return
	var along := 0.0
	for i in range(lane_at[l], lane_at[l + 1] - 1):
		var a := lane_points[i]
		var b := lane_points[i + 1]
		var q := Geometry3D.get_closest_point_to_segment(p, a, b)
		var d := q.distance_to(p)
		if d < best[2]:
			best[0] = l
			best[1] = along + a.distance_to(q)
			best[2] = d
		along += a.distance_to(b)


## What the lights show to the arms of a phase.
func light(n: int, phase: int, time: float) -> int:
	var t := fposmod(time + n * 17.0, CYCLE)
	var g: Array = GREENS[phase]
	if t >= g[0] and t < g[1]:
		return GREEN
	return AMBER if t >= g[1] and t < g[1] + AMBER_TIME else RED


## How long the lights will stay red for a phase (s); 0 when they are not.
func red_for(n: int, phase: int, time: float) -> float:
	var t := fposmod(time + n * 17.0, CYCLE)
	var g: Array = GREENS[phase]
	if t >= g[0] and t < g[1] + AMBER_TIME:
		return 0.0
	return fposmod(g[0] - t, CYCLE)


func conflict(a: int, b: int) -> bool:
	for i in range(against_at[a], against_at[a + 1]):
		if against[i] == b:
			return true
	return false


## A footpath near `p`, at random: the index of its first number in `links`, or -1.
func random_link(p: Vector3, rng: RandomNumberGenerator) -> int:
	var list: Variant = _link_cells.get(Vector2i(floori(p.x / CELL), floori(p.z / CELL)))
	return -1 if list == null else (list as Array)[rng.randi_range(0, (list as Array).size() - 1)]


## The nearest point on a footpath. Searches nearby _link_cells first (O(1) on any map size).
func nearest_walk(p: Vector3) -> Vector2:
	var at := Vector2(p.x, p.z)
	var best := walk[0]
	var best_d2 := INF
	var c := Vector2i(floori(p.x / CELL), floori(p.z / CELL))
	for ring in range(0, 6):
		for j in range(-ring, ring + 1):
			for i in range(-ring, ring + 1):
				if ring > 0 and absi(i) < ring and absi(j) < ring:
					continue
				for link: int in _link_cells.get(c + Vector2i(i, j), []):
					for k in 2:
						var w := walk[links[link + k]]
						var d2 := w.distance_squared_to(at)
						if d2 < best_d2:
							best_d2 = d2
							best = w
		if best_d2 < INF and ring >= 1 and best_d2 <= (ring * CELL) * (ring * CELL):
			return best
	if best_d2 < INF:
		return best
	for w in walk:
		var d2 := w.distance_squared_to(at)
		if d2 < best_d2:
			best_d2 = d2
			best = w
	return best
