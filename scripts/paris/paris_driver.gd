class_name ParisDriver
extends AIDriver
## Drives through Paris: along the lanes of ParisRoads, up and down its hills, with traffic lights at the
## large junctions. At the others, whoever comes first goes first, as in the parent class.

const STOP_BEFORE := 0.5       ## Distance to the stop line (m).
const SIDEWAYS := 2.6          ## Acceleration drivers accept in bends (m/s2)...
const BUS_SIDEWAYS := 1.6      ## ...and with people standing behind them.
const BUS_FAR := 1000.0        ## A bus stays where it can go on for so long (m).
const MEETING := 5.0           ## On the ring road and its slip roads drivers look out for those who will run into their lane so long before (s)...
const MEETING_FROM := 45.0     ## ...or from here, if that is further (m).
const HEADWAY := 0.6           ## They fall in so far behind the one before them (s, and STOP_GAP).
const MANNERS := 1.0           ## Who comes from a slip road, or a lane that ends, lets those go first who will be there so much later (s)...
const PATIENCE := 4.0          ## ...but not after having waited for so long (s).
const CLOSE := 30.0            ## Drivers think of the next junction before they have left the last if the lane between them is shorter (m).
const ROOM_TO_WAIT := 2.0      ## Whoever waits on that lane needs so much more of it than half the length of the car (m). Where it is shorter, they must get through both lights in one go...
const SPARE := 1.0             ## ...and get to the second one no sooner than so long after it turns green, and no later than so long before it turns red (s).
const INNER_AHEAD := 9         ## So many junctions a driver plans ahead at most where there is no room to wait between them.
const IN_THE_WAY := 25.0       ## A car that is held up on a junction or before it for so long (s) goes as soon as nobody looks.

## A junction on the route.
class Way:
	extends Junction
	var turn := 0
	var stop := 0              ## Waypoint at the stop line...
	var leave := 0             ## ...and where the next lane starts.
	var sweeps := false        ## A bus turns here and needs the room beside it.
	var arm_in := 0
	var arm_out := 0
	var back := 0.0            ## ParisRoads.lane_back
	var halts := false         ## The driver has decided to stop at the light, and doesn't change that halfway.
	var inner := false         ## ParisRoads.lane_inner: whoever waits before it still stands on the junction behind.

## A way ahead where others run into it (ParisRoads.meets).
class Stretch:
	var way := 0
	var from := 0.0            ## Where it begins and ends, as in _laid.
	var till := 0.0
	var known := false         ## It is in ParisTraffic.coming.
	var left := 0.0            ## So far the driver still had to its beginning (m)...
	var when := 0.0            ## ...at this time.

var roads: ParisRoads
var _laid := PackedFloat32Array()      ## Waypoint -> how long the way is from the first one ever to there (m).
var _stretches: Array[Stretch] = []
var _ends := false             ## The route leads out of the map.
var _pace := 1.0
var _reach: PackedFloat32Array ## ParisRoads.bus_reach and bus_takes, or those for a bus as long as this one.
var _takes: PackedByteArray
var _held_up := false          ## The car stands on a junction, or is the first before one and can't go on although the lights are not red...
var _jammed := 0.0             ## ...and has done so for so long since it last moved (s).


## Starts `along` meters from the beginning of a lane.
func start_on(tm: TrafficManager, on: int, along: float) -> void:
	traffic = tm
	roads = (tm as ParisTraffic).roads
	patience = 100.0
	_reach = roads.bus_reach if rear == null else roads.long_reach
	_takes = roads.bus_takes if rear == null else roads.long_takes
	_pace = tm.rng.randf_range(0.85, 1.1) if over == 0.0 else tm.rng.randf_range(0.75, 0.9)
	lane = on
	_add_lane(on)
	_note(on, 0)
	_plan_segment()
	_plan_segment()
	var at := roads.place_on(on, along)
	pos = at[0]
	fwd = Vector3(at[1].x, 0.0, at[1].z).normalized()
	while seg < path.size() - 2 and _laid[seg + 1] < along - 1.0:      # In a loop _advance would stop at the first piece of it, and the car slid across.
		seg += 1
	_advance()
	board_rails()
	if rear != null:
		rear.straighten(rail_transform())
		rear.axle = roads.place_on(on, maxf(along - rear.joint - rear.reach, 0.0))[0]
		rear.follow(rail_transform())


func _add_lane(l: int) -> void:
	cruise = roads.lane_speed[l] * _pace
	for i in range(roads.lane_at[l], roads.lane_at[l + 1]):
		_add_bend(roads.lane_points[i])


## Adds a waypoint; the sharper the bend before it, the slower.
func _add_bend(p: Vector3) -> void:
	var n := path.size()
	_add_point(p, cruise)
	if path.size() > n:
		_laid.append(0.0 if n == 0 else _laid[n - 1] + Vector2(p.x - path[n - 1].x, p.z - path[n - 1].z).length())
	if n >= 2 and path.size() > n:
		var u := path[n - 1] - path[n - 2]
		var v := p - path[n - 1]
		var turn := absf(Vector2(u.x, u.z).angle_to(Vector2(v.x, v.z)))
		if turn > 0.02:
			var limit := maxf(sqrt((SIDEWAYS if over == 0.0 else BUS_SIDEWAYS) * v.length() / turn), 3.0)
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
	elif over > 0.0:
		turn = _best_for_bus(options)
	else:
		# All exits are dead ends/U-turns: pick any so the car still clears out.
		turn = options[traffic.rng.randi_range(0, options.size() - 1)]
	_take(turn)


## Adds a turn to the route, and the lane it leads to.
func _take(turn: int) -> void:
	var w := Way.new()
	w.turn = turn
	w.stop = path.size() - 1
	w.arm_in = roads.lane_to[lane]
	w.back = roads.lane_back[lane]
	w.inner = roads.lane_inner[lane] == 1
	var n := roads.arm_node[w.arm_in]
	w.key = Vector2i(n, 0)
	w.sweeps = over > 0.0 and roads.turn_kind[turn] != ParisRoads.STRAIGHT
	w.center = roads.node[n]
	for i in range(roads.turn_at[turn], roads.turn_at[turn + 1]):
		_add_bend(roads.turn_points[i])
	w.leave = path.size() - 1
	lane = roads.turn_to[turn]
	w.arm_out = roads.lane_from[lane]
	pending.append(w)
	_note(roads.lanes + turn, w.stop)
	_add_lane(lane)
	_note(lane, w.leave)


## Remembers a way that has just been added from waypoint `from` on, if others run into it.
func _note(way: int, from: int) -> void:
	var those: Variant = roads.meets.get(way)
	if those == null:
		return
	var s := Stretch.new()
	s.way = way
	s.from = _laid[from]
	for m: ParisRoads.Meet in those:
		s.till = maxf(s.till, s.from + m.till)
	_stretches.append(s)


## Another way through the junction ahead whose way out is not full. Returns false if there is none.
func _turn_off(w: Way) -> bool:
	var other := Way.new()
	for t in roads.turns[roads.turn_from[w.turn]]:
		other.turn = t
		if t == w.turn or _weight(t) == 0.0 or traffic._exit_blocked(other, self):
			continue
		traffic.release(w.key, self)
		path.resize(w.stop + 1)
		limits.resize(w.stop + 1)
		_laid.resize(w.stop + 1)
		for i in range(_stretches.size() - 1, -1, -1):
			if _stretches[i].from > _laid[w.stop] - 0.1:
				_forget(_stretches[i])
				_stretches.remove_at(i)
		pending.clear()
		lane = roads.turn_from[t]
		_ends = false
		_take(t)
		while roads.lane_inner[lane] == 1 and pending.size() < INNER_AHEAD and not _ends:
			_plan_segment()
		return true
	return false


func _weight(t: int) -> float:
	if roads.turn_kind[t] == ParisRoads.BACK:
		return 0.0
	var nxt := roads.turn_to[t]
	var nxt_turns := roads.turns[nxt]
	if nxt_turns.size() == 1 and roads.turn_kind[nxt_turns[0]] == ParisRoads.BACK:
		return 0.0
	if over > 0.0 and (_takes[t] == 0 or _reach[nxt] < BUS_FAR):
		return 0.0
	return [5.0, 2.0, 2.0, 0.0][roads.turn_kind[t]]


## Where a bus gets furthest, if it cannot go on for long anywhere.
func _best_for_bus(options: PackedInt32Array) -> int:
	var best := options[0]
	var most := -INF
	for t in options:
		var far := _reach[roads.turn_to[t]] if _takes[t] == 1 else -1.0 - roads.turn_kind[t]
		if far > most:
			most = far
			best = t
	return best


func _trim() -> void:
	var cut := seg - 2
	super()
	_laid = _laid.slice(cut)
	for w: Way in pending:
		w.stop -= cut
		w.leave -= cut
	for w: Way in clearing:
		w.leave -= cut


func think(delta: float) -> void:
	while (pending.size() < 3 or roads.lane_inner[lane] == 1 and pending.size() < INNER_AHEAD) and not _ends:
		_plan_segment()
	super(delta)
	if _ends and path.size() - seg <= 4:
		var left := pos.distance_to(path[path.size() - 1])
		if left < maxf(speed, 4.0):
			gone = true
	# Cars on neighbouring junctions, or around a roundabout, can wait for each other in a ring. It opens as soon as one of them is gone.
	# Time at a red light does not count, or drivers vanish at the moment they get green.
	if absf(speed) >= 0.5:
		_jammed = 0.0
	elif _held_up:
		_jammed += delta
	if _jammed > IN_THE_WAY and not pinned and traffic._unseen(self):
		give_up("in the way")


func near_junction() -> bool:
	if pending.is_empty():
		return false
	var w: Way = pending[0]
	if w.entered:
		return true
	return _flat(path[w.stop]) < 32.0


func release_junctions() -> void:
	super()
	for s in _stretches:
		_forget(s)


func _junction_limit(gap := INF, delta := 0.1) -> float:
	var limit := _limit_at_junctions(gap, delta)
	return limit if _stretches.is_empty() else minf(limit, _merge_limit(delta))


func _limit_at_junctions(gap: float, delta: float) -> float:
	for i in range(clearing.size() - 1, -1, -1):
		var behind: Way = clearing[i]
		if behind.leave < 0 or _flat(path[behind.leave]) > half_length + (rear.trail if rear != null else 0.0):
			traffic.release(behind.key, self)
			clearing.remove_at(i)
	_held_up = not clearing.is_empty() or not pending.is_empty() and pending[0].entered      # The tail of a bus still stands on the one behind it.
	if pending.is_empty():
		return INF
	var w: Way = pending[0]
	if seg > w.leave or (seg == w.leave and _flat(path[w.leave]) > 0.8):
		pending.pop_front()
		if over > 0.0:
			clearing.append(w)      # its tail is still in there
		else:
			traffic.release(w.key, self)
		return INF
	if w.entered:
		var limit := INF
		# Let people cross on the way out.
		if seg < w.leave:
			var cgap := _flat(path[w.leave]) - half_length - 5.5
			if cgap > -1.0 and (traffic as ParisTraffic).arm_blocked(w.arm_out, path[w.leave], _bulk()):
				limit = sqrt(2.0 * BRAKE_DECEL * maxf(cgap, 0.0))
		# The next junction may follow so closely that it is too late to stop once this one is left. Where a car waits there, it must be clear of this one.
		if pending.size() > 1:
			var next: Way = pending[1]
			var room := roads.lane_length[roads.turn_to[w.turn]] - next.back
			if room < CLOSE and room > half_length + ROOM_TO_WAIT and _flat(path[next.stop]) < 40.0:
				var d := _along(next.stop)
				if gap > d - half_length - STOP_BEFORE - next.back:      # Else it is the car ahead that counts, and perhaps one can get past it (held).
					limit = minf(limit, _limit_before(next, d, gap, delta))
		return limit
	return _limit_before(w, _flat(path[w.stop]), gap, delta)


## How fast the car may go so that it can stop before a junction, `d` meters ahead, unless the way through is free.
func _limit_before(w: Way, d: float, gap: float, delta: float) -> float:
	if d > 80.0:
		return INF
	var stop := d - half_length - STOP_BEFORE - w.back
	if roads.node_lights[w.key.x] == ParisRoads.FREE:
		w.granted = true
		w.entered = seg >= w.stop
		return INF
	if d > 50.0:
		return INF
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
	var red := false
	# It stands where the others pass: they wait for it, so it must not wait for them, nor for a siren.
	var blocks := w.back > 0.0 and stop < -1.0
	var held := traffic.siren != null and traffic.holds(w)
	if not blocks and not w.inner and (held or not _in_its_way):
		var can_stop := w.halts or stop > speed * speed / 9.0 - 0.5
		var shows: int = ParisRoads.GREEN
		if held:
			shows = ParisRoads.AMBER if speed > 2.0 else ParisRoads.RED
		elif roads.node_lights[n] == ParisRoads.LIGHTS:
			shows = roads.light(n, roads.arm_phase[w.arm_in], traffic.time)
		if shows == ParisRoads.GREEN:
			red = can_stop and _red_behind(w)
		else:
			red = can_stop or shows == ParisRoads.RED and not w.granted
		w.halts = red
		if red:
			clear = false
			if w.granted:
				_let_go(w)
	if clear:
		clear = not (traffic as ParisTraffic).arm_blocked(w.arm_in, path[w.stop], _bulk())
	# Release a premature grant if another car slowed down in front before the stop line.
	if w.granted and not w.ahead and gap < maxf(stop, 0.0) - 0.5 and absf(speed) < 1.0:
		_let_go(w)
	if clear and not w.granted and blocks:
		traffic.claim_inside(w, self)
	elif clear and not w.granted and stop < 16.0 and gap > maxf(stop, 0.0) + 1.0:
		_ask(w)
		if not w.granted and w == pending[0] and _in_its_way and traffic._exit_blocked(w, self) and _turn_off(w):
			w = pending[0]
			_ask(w)
	if clear and w.granted:
		return INF
	_held_up = _held_up or not red and stop < 3.0
	var lead := maxf(speed, 0.0) * delta * 0.55 if vehicle == null else 0.0
	return sqrt(2.0 * BRAKE_DECEL * maxf(stop - lead, 0.0))


## Where the next junction follows without room to wait before it, its light must let the car through as well: true if it will be red by then.
func _red_behind(w: Way) -> bool:
	var i := pending.find(w)
	while i + 1 < pending.size():
		var next: Way = pending[i + 1]
		if roads.lane_length[roads.turn_to[pending[i].turn]] - next.back > half_length + ROOM_TO_WAIT:
			return false
		var n := next.key.x
		if not next.inner and roads.node_lights[n] == ParisRoads.LIGHTS:
			if wait_time > ParisRoads.CYCLE or not roads.in_step(pending[i].turn):
				next.inner = true      # That never happens, or too seldom: the car crosses both at once, when nobody comes.
			else:
				var phase := roads.arm_phase[next.arm_in]
				var there := traffic.time + _time_to(next.stop)
				if roads.light(n, phase, there - SPARE) == ParisRoads.RED or roads.light(n, phase, there + SPARE) == ParisRoads.RED:
					return true
		i += 1
	return false


## About how long the car needs to a waypoint (s), if nothing holds it up.
func _time_to(i: int) -> float:
	var a := 2.0 * (RAIL_ACCEL if over == 0.0 else BUS_ACCEL)
	var v := maxf(speed, 0.0)
	var time := 0.0
	for k in range(seg + 1, i + 1):
		var way := _flat(path[k]) if k == seg + 1 else path[k - 1].distance_to(path[k])
		var then := minf(sqrt(v * v + a * way), limits[k])
		time += 2.0 * way / maxf(v + then, 1.0)
		v = then
	return time - half_length / maxf(v, 2.0)


## Asks for a junction, and at once for those behind it as long as there is no room to wait in between: all of them, or none.
func _ask(w: Way) -> void:
	if not traffic.is_free(w, self):
		return
	var first := pending.find(w)
	var end := first + 1
	while end < pending.size() and (pending[end] as Way).inner:
		if traffic.siren != null and traffic.holds(pending[end]) or not traffic.is_free(pending[end], self, false):
			traffic._wait(traffic._crossings[w.key], w, self)
			return
		end += 1
	for i in range(first, end):
		traffic.take(pending[i], self)
		pending[i].granted = true
		pending[i].ahead = i > first


func _let_go(w: Way) -> void:
	var i := pending.find(w)
	while i < pending.size() and (pending[i] == w or pending[i].ahead):
		traffic.release(pending[i].key, self)
		pending[i].granted = false
		pending[i].ahead = false
		i += 1


## On the ring road and its slip roads nobody stops. Where two ways run together, or too close to each other, drivers fall in like the teeth of a zip: long before, everyone knows
## who else is on the way there, and whoever will be there later drops back until there is room behind the other. Returns the highest speed for that.
func _merge_limit(delta: float) -> float:
	var limit := INF
	var here := _laid[seg + 1] - _flat(path[seg + 1])
	var tail := half_length if rear == null else half_length + rear.trail
	var reach := maxf(speed * MEETING, MEETING_FROM)
	var i := 0
	while i < _stretches.size():
		var s := _stretches[i]
		if here - tail > s.till:
			_forget(s)
			_stretches.remove_at(i)
			continue
		i += 1
		s.left = s.from - here
		s.when = traffic.time
		if s.left > reach:
			break
		var coming := (traffic as ParisTraffic).coming
		if not s.known:
			s.known = true
			if not coming.has(s.way):
				coming[s.way] = []
			(coming[s.way] as Array).append([self, s])
		for m: ParisRoads.Meet in roads.meets[s.way]:
			var those: Variant = coming.get(m.other)
			if those == null or here - tail > s.from + m.till:
				continue
			for c: Array in those:
				var by: ParisDriver = c[0]
				if by != self:
					limit = minf(limit, _behind(by, s.left + m.at, (c[1] as Stretch).left - by.speed * (traffic.time - (c[1] as Stretch).when) + m.there, m, delta))
	return limit


## How fast the car may go so that it is behind `by`, if that one is first where their ways meet: `mine` and `theirs` are what both still have to go to there (m).
func _behind(by: ParisDriver, mine: float, theirs: float, m: ParisRoads.Meet, delta: float) -> float:
	var room := mine - half_length            # from its nose
	if theirs < -(m.till - m.at) - by.half_length or _goes_first(self, mine, by, theirs, m.first):
		return INF
	var gap := mine - theirs - half_length - by.half_length - (by.rear.trail if by.rear != null else 0.0)
	var short := STOP_GAP + HEADWAY * by.speed - gap
	var lead := maxf(speed, 0.0) * delta * 0.55 if vehicle == null else 0.0
	var v := by.speed - short / maxf(room / maxf(speed, 1.0), 0.5) if short > 0.0 else sqrt(by.speed * by.speed - 2.0 * BRAKE_DECEL * short)
	var stop := sqrt(2.0 * BRAKE_DECEL * maxf(room - 1.0 - lead, 0.0))      # So fast it can still stop before that place: no need to drop back any sooner.
	if stop < 2.0 and v < 2.0:
		_held_up = true
	return maxf(maxf(v, stop), 0.0)


## Both drivers ask this, and must get the same answer. `first`: ParisRoads.Meet.first, as `a` sees it.
static func _goes_first(a: ParisDriver, to_a: float, b: ParisDriver, to_b: float, first: int) -> bool:
	var there_a := to_a - a.half_length <= 0.0
	var there_b := to_b - b.half_length <= 0.0
	if there_a != there_b:
		return there_a
	if not there_a:
		var t_a := to_a / maxf(a.speed, 5.0) + (_manners(a, to_a) if first < 0 else 0.0)
		var t_b := to_b / maxf(b.speed, 5.0) + (_manners(b, to_b) if first > 0 else 0.0)
		if absf(t_a - t_b) > 0.01:
			return t_a < t_b
	return to_a < to_b if absf(to_a - to_b) > 0.05 else a.id < b.id


## For how much longer than others a driver who has to give way counts: not after a long wait, and not if it is too late to stop.
static func _manners(d: ParisDriver, to: float) -> float:
	var room := to - d.half_length - 1.0
	return MANNERS * clampf(1.0 - d.wait_time / PATIENCE, 0.0, 1.0) if room > d.speed * d.speed / (2.0 * RAIL_DECEL) else 0.0


func _forget(s: Stretch) -> void:
	if not s.known:
		return
	s.known = false
	var coming := (traffic as ParisTraffic).coming
	var those: Array = coming[s.way]
	for i in those.size():
		if those[i][1] == s:
			those.remove_at(i)
			break
	if those.is_empty():
		coming.erase(s.way)


## RoadUser.over, and more for the rear section: people wait until it has passed as well.
func _bulk() -> float:
	return over if rear == null else over + 2.5


## The way that is left to a waypoint (m).
func _along(i: int) -> float:
	var left := _flat(path[mini(seg + 1, i)])
	for k in range(seg + 1, i):
		left += path[k].distance_to(path[k + 1])
	return left


func _flat(p: Vector3) -> float:
	var dx := p.x - pos.x
	var dz := p.z - pos.z
	return sqrt(dx * dx + dz * dz)


## The body follows the slope of the street (origin on the road, matching Vehicle.body_mesh).
func rail_transform() -> Transform3D:
	var f := Vector3(fwd.x, _seg_dir.y, fwd.z).normalized()
	var r := Vector3(-fwd.z, 0.0, fwd.x)
	var up := r.cross(f)
	return Transform3D(r, up, -f, pos)


## Zero-allocation hill-aligned rail write into active MultiMesh batches.
func write_rail(batch: InstanceBatch, shadow: InstanceBatch, ground: InstanceBatch) -> void:
	var fy := _seg_dir.y
	var inv := 1.0 / maxf(sqrt(fwd.x * fwd.x + fy * fy + fwd.z * fwd.z), 1e-6)
	var fx := fwd.x * inv
	fy *= inv
	var fz := fwd.z * inv
	var rx := -fwd.z
	var rz := fwd.x
	var ux := -rz * fy
	var uy := rz * fx - rx * fz
	var uz := rx * fy
	batch.move_car(id, rx, rz, ux, uy, uz, fx, fy, fz, pos)
	if shadow != null:
		shadow.move_car(id, rx, rz, ux, uy, uz, fx, fy, fz, pos)
	if ground != null:
		ground.move_car(id, rx, rz, ux, uy, uz, fx, fy, fz, pos)
