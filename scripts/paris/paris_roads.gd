class_name ParisRoads
extends RefCounted
## The streets of Paris as traffic and people see them, made by tools/paris/roads.py.
##
## A "lane" leads from one junction to the next, a "turn" through a junction from one lane to another.
## An "arm" is a street where it meets a junction; its crosswalk runs from arm_a to arm_b. People walk
## along "links" between the points of `walk`.

enum { STRAIGHT, RIGHT, LEFT, BACK }
enum { GREEN, AMBER, RED }
enum { NO_LIGHTS, LIGHTS, FREE }       ## node_lights. FREE: a junction of the ring road, where nobody stops but those who join it.
const CYCLE := 46.0             ## Of the traffic lights (s): phase 0 has the main street, 1 the other.
const AMBER_TIME := 3.0
const IN_STEP := 0.8            ## Two lights in a row must both let cars through for this share of the first one's green, or drivers don't wait for the second.
const PAUSE := 1.0              ## After the amber of phase 0, before the other one gets green.
const CELL := 40.0              ## Of the grid that finds links.
const LANE_CELL := 100.0        ## Of the one that finds lanes.

var lane_at: PackedInt32Array
var lane_points: PackedVector3Array
var lane_from: PackedInt32Array
var lane_to: PackedInt32Array
var lane_speed: PackedFloat32Array
var lane_fast: PackedByteArray          ## 2 on the ring road, 1 on its slip roads and the motorways.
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
var arm_phase: PackedByteArray
var node_first: PackedByteArray         ## Seconds of green for phase 0 (tools/paris/lights.py)...
var node_second: PackedByteArray        ## ...and for phase 1; 0 where all cars go at once and the rest is for people.
var node_clock: PackedByteArray         ## By how much the lights of a junction are ahead (s).
var signals: PackedByteArray            ## The phase each traffic light of ParisMap.signals shows.
var arm_a: PackedVector3Array
var arm_b: PackedVector3Array
var walk: PackedVector2Array
var links: PackedInt32Array             ## From, to, arm of the crosswalk or -1; and so on.
var spaces: PackedVector3Array          ## Where cars are parked...
var space_ways: PackedVector2Array      ## ...and which way they face (x, z).
var generated_spaces := 0               ## The first part of spaces, before any reserved curb stops.
var bays := {}                          ## Space -> the kind of car that belongs there: the garages of the fire stations.

var lane_back := PackedFloat32Array()           ## How far before the end of a lane cars wait, because others pass there (tools/paris/stops.py); 0 for most.
var turn_free := PackedByteArray()              ## Turn -> 1 if nobody else's way crosses it and it has no crosswalk: such a joint is a piece of road.

# Where a bus of 11 m fits (tools/paris/buses.py).
var bus_reach := PackedFloat32Array()           ## Lane -> how far it can go on from the start of it (m); 0 if it does not fit.
var bus_takes := PackedByteArray()              ## Turn -> 1 if it gets round.
var long_reach := PackedFloat32Array()          ## The same for an articulated bus...
var long_takes := PackedByteArray()             ## ...which cuts its corners more.
var bus_spaces := PackedInt32Array()            ## The parking spaces that stay free for it.

var lanes := 0
var lane_length := PackedFloat32Array()         ## Precomputed length of every lane (m).
var turns: Array[PackedInt32Array] = []         ## Lane -> turns from its end.
var ways_at := PackedInt32Array()               ## Point of `walk` -> start offset in ways_to / ways_arm (CSR).
var ways_to := PackedInt32Array()               ## Adjacent walk vertex index for each directed edge.
var ways_arm := PackedInt32Array()              ## Crosswalk arm index or -1 for each directed edge.
var lane_inner := PackedByteArray()             ## 1 for a piece of street between two junctions on which cars would lock each other up if they waited there (tools/paris/groups.py)...
var arm_inner := PackedByteArray()              ## ...1 for the arms at its ends...
var turn_beside := {}                           ## ...and turn -> the turns of the other junctions there that get in its way.
var meets := {}                                 ## Way on a fast road (a lane, or the number of lanes + a turn) -> Array of Meet: where others run into it (tools/paris/merges.py).
var _in_step := {}                              ## Turn -> in_step()
var _clear_of := {}                             ## Two turns -> clear_of()
var _lane_cells := {}                           ## Vector2i -> the lanes with their middle in that square of LANE_CELL
var _middle := PackedVector3Array()             ## Of every lane...
var _span := PackedFloat32Array()               ## ...and how far it reaches from there.
var _max_span := 0.0
var _link_grid: SpatialGrid                     ## Flat CSR spatial grid of footpath links (index into `links`).


## Where a way becomes one with another, or comes too close to it to drive side by side.
class Meet:
	var other := 0            ## The other way.
	var at := 0.0             ## So far along this way it begins (m)...
	var there := 0.0          ## ...so far along the other one...
	var till := 0.0           ## ...and so far along this way it ends.
	var first := 0            ## 1: who comes along this way goes first, if in doubt. -1: the other. 0: it is all the same.


static func open() -> ParisRoads:
	var r := ParisRoads.new()
	var d := ParisMap.read("roads.bin")
	d.erase("arm_phase")      # A guess from the angles of the streets. lights.py knows better.
	d.merge(ParisMap.read("lights.bin"))
	for k: String in d:
		r.set(k, d[k])
	# The west curb at 17 rue du Faubourg-Montmartre has room for the SOS van between
	# the two crossings, but the parking generator skips the entire junction.
	r.generated_spaces = r.spaces.size()
	r.spaces.append(Vector3(-185.55, 5.65, -2028.0))
	r.space_ways.append(Vector2(-0.099, -0.995))
	FireStations.add_bays(r)
	# Off the street, on the cobbles in front of the workshop.
	r.spaces.append(CanalYard.PARK)
	r.space_ways.append(Vector2.LEFT)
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
	var stops := ParisMap.read("stops.bin")
	var waits: PackedInt32Array = stops["lane"]
	var back: PackedFloat32Array = stops["back"]
	r.lane_back.resize(r.lane_from.size())
	for i in waits.size():
		r.lane_back[waits[i]] = back[i]
	var groups := ParisMap.read("groups.bin")
	r.lane_inner.resize(r.lanes)
	r.arm_inner.resize(r.arm_node.size())
	for l: int in groups["lane"]:
		r.lane_inner[l] = 1
		r.arm_inner[r.lane_from[l]] = 1
		r.arm_inner[r.lane_to[l]] = 1
	var one: PackedInt32Array = groups["one"]
	var other: PackedInt32Array = groups["other"]
	for i in one.size():
		r._beside(one[i], other[i])
		r._beside(other[i], one[i])
	var merges := ParisMap.read("merges.bin")
	var way: PackedInt32Array = merges["way"]
	for i in way.size():
		var m := Meet.new()
		m.other = merges["other"][i]
		m.at = merges["at"][i]
		m.there = merges["there"][i]
		m.till = merges["till"][i]
		m.first = merges["first"][i]
		if not r.meets.has(way[i]):
			r.meets[way[i]] = []
		(r.meets[way[i]] as Array).append(m)
	var buses := ParisMap.read("buses.bin")
	r.bus_reach = buses["reach"]
	r.bus_spaces = buses["free"]
	r.bus_takes.resize(r.turn_from.size())
	for t: int in buses["takes"]:
		r.bus_takes[t] = 1
	r.long_reach = buses["long_reach"]
	r.long_takes.resize(r.turn_from.size())
	for t: int in buses["long_takes"]:
		r.long_takes[t] = 1
	RailwayGround.lay_paths(r)
	var n_walk := r.walk.size()
	var links := r.links
	var walk := r.walk
	var n_links := links.size() / 3
	# Two-pass flat CSR build for footpath adjacency (replaces ~1.1M separate PackedInt32Array allocations).
	var crossed := PackedByteArray()      # arms with a crosswalk
	crossed.resize(r.arm_node.size())
	var ways_at := PackedInt32Array()
	ways_at.resize(n_walk + 1)
	var lcx := PackedInt32Array()
	var lcz := PackedInt32Array()
	var lids := PackedInt32Array()
	lcx.resize(n_links)
	lcz.resize(n_links)
	lids.resize(n_links)
	var inv_cell := 1.0 / CELL
	for li in n_links:
		var i := li * 3
		var a := links[i]
		var b := links[i + 1]
		ways_at[a + 1] += 1
		ways_at[b + 1] += 1
		if links[i + 2] >= 0:
			crossed[links[i + 2]] = 1
		var wa := walk[a]
		var wb := walk[b]
		lcx[li] = floori((wa.x + wb.x) * 0.5 * inv_cell)
		lcz[li] = floori((wa.y + wb.y) * 0.5 * inv_cell)
		lids[li] = i
	for v in range(1, n_walk + 1):
		ways_at[v] += ways_at[v - 1]
	var total_edges := ways_at[n_walk]
	var ways_to := PackedInt32Array()
	var ways_arm := PackedInt32Array()
	ways_to.resize(total_edges)
	ways_arm.resize(total_edges)
	var cursor := ways_at.duplicate()
	for li in n_links:
		var i := li * 3
		var a := links[i]
		var b := links[i + 1]
		var arm := links[i + 2]
		var pa := cursor[a]
		ways_to[pa] = b
		ways_arm[pa] = arm
		cursor[a] = pa + 1
		var pb := cursor[b]
		ways_to[pb] = a
		ways_arm[pb] = arm
		cursor[b] = pb + 1
	r.turn_free.resize(r.turn_from.size())
	for t in r.turn_from.size():
		if r.turn_kind[t] != BACK and r.against_at[t] == r.against_at[t + 1] and crossed[r.lane_to[r.turn_from[t]]] + crossed[r.lane_from[r.turn_to[t]]] == 0:
			r.turn_free[t] = 1
	r.ways_at = ways_at
	r.ways_to = ways_to
	r.ways_arm = ways_arm
	r._link_grid = SpatialGrid.build(lcx, lcz, lids, CELL)
	ParisPosters.clear_paths(r)
	PhoneBooths.clear_paths(r)
	RailRoom.clear(r, RailBed.lines())
	FilmRoute.clear_lane(r)
	return r


func _beside(turn: int, other: int) -> void:
	var those: PackedInt32Array = turn_beside.get(turn, PackedInt32Array())
	those.append(other)
	turn_beside[turn] = those


func on_ring(lane: int) -> bool:
	return lane_fast[lane] == 2


## Whether p lies on the ring road itself, and not on a street above or below it.
func ring_at(p: Vector3) -> bool:
	for l in lanes_near(p, 6.0):
		if lane_fast[l] != 2:
			continue
		for i in range(lane_at[l], lane_at[l + 1] - 1):
			if Geometry3D.get_closest_point_to_segment(p, lane_points[i], lane_points[i + 1]).distance_squared_to(p) < 16.0:
				return true
	return false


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
	var reach := 50.0
	while best[2] > reach and reach < 20000.0:           # What lanes_near() leaves out is further away than that.
		reach *= 2.0
		for l in lanes_near(p, reach):
			if _middle[l].distance_to(p) - _span[l] > best[2]:
				continue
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
	var t := _since_green(n, phase, time)
	var green := node_first[n] if phase == 0 else node_second[n]
	if green == 0:
		return RED
	return GREEN if t < green else AMBER if t < green + AMBER_TIME else RED


## How long the lights will stay red for a phase (s); 0 when they are not.
func red_for(n: int, phase: int, time: float) -> float:
	var green := node_first[n] if phase == 0 else node_second[n]
	if green == 0:
		return CYCLE
	var t := _since_green(n, phase, time)
	return 0.0 if t < green + AMBER_TIME else CYCLE - t


func _since_green(n: int, phase: int, time: float) -> float:
	return fposmod(time + node_clock[n] - (0.0 if phase == 0 else node_first[n] + AMBER_TIME + PAUSE), CYCLE)


## Do the light before a turn and the one at the end of the lane behind it let a car through one after the other, for long enough in every cycle?
func in_step(turn: int) -> bool:
	var known: Variant = _in_step.get(turn)
	if known != null:
		return known
	var lane := turn_to[turn]
	var a := lane_to[turn_from[turn]]
	var b := lane_to[lane]
	var way := lane_length[lane]
	for i in range(turn_at[turn], turn_at[turn + 1] - 1):
		way += turn_points[i].distance_to(turn_points[i + 1])
	var time := sqrt(2.0 * way / AIDriver.RAIL_ACCEL)
	var seconds := 0
	var green := 0
	for s in int(CYCLE):
		if node_lights[arm_node[a]] != LIGHTS or light(arm_node[a], arm_phase[a], s) == GREEN:
			green += 1
			seconds += int(light(arm_node[b], arm_phase[b], s + time - ParisDriver.SPARE) != RED and light(arm_node[b], arm_phase[b], s + time + ParisDriver.SPARE) != RED)
	_in_step[turn] = seconds >= green * IN_STEP
	return _in_step[turn]


func conflict(a: int, b: int) -> bool:
	for i in range(against_at[a], against_at[a + 1]):
		if against[i] == b:
			return true
	return false


## Where a car on turn a is out of the way of those on turn b: x, z and the direction there. That is behind the last place where they cross, or where both become one.
func clear_of(a: int, b: int) -> Vector4:
	var key := a << 32 | b
	var known: Variant = _clear_of.get(key)
	if known != null:
		return known
	var first := turn_at[a]
	var last := turn_at[a + 1] - 1
	var i := last
	while i > first and _near_turn(turn_points[i], b):          # They end as one.
		i -= 1
	if i == last:
		while i > first and not _near_turn(turn_points[i - 1], b):
			i -= 1
	var d := turn_points[mini(i + 1, last)] - turn_points[maxi(i - 1, first)]
	var l := maxf(sqrt(d.x * d.x + d.z * d.z), 0.01)
	var out := Vector4(turn_points[i].x, turn_points[i].z, d.x / l, d.z / l)
	_clear_of[key] = out
	return out


func _near_turn(p: Vector3, b: int) -> bool:
	for k in range(turn_at[b], turn_at[b + 1] - 1):
		if Geometry3D.get_closest_point_to_segment(p, turn_points[k], turn_points[k + 1]).distance_squared_to(p) < 2.5 * 2.5:
			return true
	return false


## A footpath near `p`, at random: the index of its first number in `links`, or -1.
func random_link(p: Vector3, rng: RandomNumberGenerator) -> int:
	var ci := _link_grid.cell_index(floori(p.x / CELL), floori(p.z / CELL))
	if ci < 0:
		return -1
	var lo := _link_grid.at[ci]
	var hi := _link_grid.at[ci + 1]
	return -1 if lo == hi else _link_grid.items[rng.randi_range(lo, hi - 1)]


## The footpaths and crosswalks whose middle is within `reach` of p: the index of the first number of each in `links`.
func links_near(p: Vector3, reach: float) -> PackedInt32Array:
	var out := PackedInt32Array()
	var at := Vector2(p.x, p.z)
	for z in range(floori((p.z - reach) / CELL), floori((p.z + reach) / CELL) + 1):
		for x in range(floori((p.x - reach) / CELL), floori((p.x + reach) / CELL) + 1):
			var ci := _link_grid.cell_index(x, z)
			if ci < 0:
				continue
			for k in range(_link_grid.at[ci], _link_grid.at[ci + 1]):
				var l := _link_grid.items[k]
				if ((walk[links[l]] + walk[links[l + 1]]) * 0.5).distance_to(at) < reach:
					out.append(l)
	return out


## The footpath nearest to `p`, no crosswalk: the index of its first number in `links`, or -1 if there is none within some 40 m.
func nearest_link(p: Vector3) -> int:
	var at := Vector2(p.x, p.z)
	var best := -1
	var best_d := INF
	for j in range(-1, 2):
		for i in range(-1, 2):
			var ci := _link_grid.cell_index(floori(p.x / CELL) + i, floori(p.z / CELL) + j)
			if ci < 0:
				continue
			for k in range(_link_grid.at[ci], _link_grid.at[ci + 1]):
				var l := _link_grid.items[k]
				if links[l + 2] >= 0:
					continue
				var d := Geometry2D.get_closest_point_to_segment(at, walk[links[l]], walk[links[l + 1]]).distance_squared_to(at)
				if d < best_d:
					best_d = d
					best = l
	return best


## The end of a footpath or crosswalk nearest to `p`, a number for `walk`, or -1 if there is none within `reach`.
func walk_node(p: Vector3, reach: float) -> int:
	var at := Vector2(p.x, p.z)
	var best := -1
	for l in links_near(p, 30.0):
		for w: int in [links[l], links[l + 1]]:
			if walk[w].distance_to(at) < reach:
				reach = walk[w].distance_to(at)
				best = w
	return best


## The nearest point on a footpath. Searches nearby _link_grid cells first (O(1) on any map size).
func nearest_walk(p: Vector3) -> Vector2:
	var at := Vector2(p.x, p.z)
	var best := Vector2(INF, INF)
	var c := Vector2i((at / CELL).floor())
	var n := 0
	var g := _link_grid
	var g_at := g.at
	var g_items := g.items
	while n < 500 and not best.distance_to(at) < (n - 1) * CELL:        # One square more: links lie where their middle is.
		n += 1
		for j in range(-n, n + 1):
			for i in range(-n, n + 1):
				if n == 1 or maxi(absi(i), absi(j)) == n:
					var ci := g.cell_index(c.x + i, c.y + j)
					if ci < 0:
						continue
					for k in range(g_at[ci], g_at[ci + 1]):
						var l := g_items[k]
						var wa := walk[links[l]]
						if not best.is_finite() or wa.distance_squared_to(at) < best.distance_squared_to(at):
							best = wa
						var wb := walk[links[l + 1]]
						if wb.distance_squared_to(at) < best.distance_squared_to(at):
							best = wb
	return best
