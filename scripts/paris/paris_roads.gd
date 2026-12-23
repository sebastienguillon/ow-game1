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
var turns: Array[PackedInt32Array] = []         ## Lane -> turns from its end.
var ways: Array[PackedInt32Array] = []          ## Point of `walk` -> next point, arm, next point, arm...
var _reach := PackedFloat32Array()              ## Total length of the lanes up to and including each.
var _link_cells := {}                           ## Vector2i -> PackedInt32Array of links


static func open() -> ParisRoads:
	var r := ParisRoads.new()
	var d := ParisMap.read("roads.bin")
	for k: String in d:
		r.set(k, d[k])
	r.lanes = r.lane_from.size()
	r.turns.resize(r.lanes)
	for t in r.turn_from.size():
		r.turns[r.turn_from[t]].append(t)
	var total := 0.0
	for l in r.lanes:
		total += r.length_of(l)
		r._reach.append(total)
	r.ways.resize(r.walk.size())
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
	var l := 0.0
	for i in range(lane_at[lane], lane_at[lane + 1] - 1):
		l += lane_points[i].distance_to(lane_points[i + 1])
	return l


## Any lane; long ones more often.
func random_lane(rng: RandomNumberGenerator) -> int:
	return mini(_reach.bsearch(rng.randf() * _reach[lanes - 1]), lanes - 1)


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


## The nearest place on a lane: [lane, meters from its start, distance].
func nearest(p: Vector3) -> Array:
	var best := [0, 0.0, INF]
	for l in lanes:
		var along := 0.0
		for i in range(lane_at[l], lane_at[l + 1] - 1):
			var a := lane_points[i]
			var b := lane_points[i + 1]
			var q := Geometry3D.get_closest_point_to_segment(p, a, b)
			var d := q.distance_to(p)
			if d < best[2]:
				best = [l, along + a.distance_to(q), d]
			along += a.distance_to(b)
	return best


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


## The nearest point on a footpath.
func nearest_walk(p: Vector3) -> Vector2:
	var at := Vector2(p.x, p.z)
	var best := walk[0]
	for w in walk:
		if w.distance_squared_to(at) < best.distance_squared_to(at):
			best = w
	return best
