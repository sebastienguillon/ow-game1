class_name UnderStation
## The stations of line 6 below the ground, from the stairs in the sidewalk down to the platforms: corridors, a hall with its ticket office and gates, stairs, and the vault with the two platforms.
## What they looked like in 1984 is in the research folder (Metro/Stations below ground of line 6). Nobody publishes plans or heights, so the ways inside are invented: they lead from the stairs
## that are there in the street to the platforms as directly as they can.
##
## PLAN has a line for each. Lengths count along RailPen's axes, x towards the end where the hall is. `Layout` is what comes out of that, in the city: worked out once, when the map is opened.
## RailTunnel has all of it built on worker threads when the player comes near (`draw_ways`, `draw_platforms`). Nothing of it is in the chunks but the open gate at the foot of the stairs (`open_gates`).

const LONG := RailStation.LONG
const EDGE := RailStation.EDGE
const INSIDE := RailStation.INSIDE
const LEVEL := RailStation.LEVEL
const SPRING := 3.46                      ## Of a station's vault: here its walls end,
const CROWN := 5.55                       ## and this is its middle.
const SLOPE := 0.5                        ## Of all stairs.
const GATE_HIGH := 2.2                    ## The opening at the foot of the stairs from the street (metro_entrances.py).
const STAIRS_AT := 5.75                   ## The middle of the door at the end of a platform,
const STAIRS_HALF := 1.28                 ## and half its width.
const ABOVE := 5.1                        ## The floor of a room over the tunnel, above the rails.
const HIGH := 2.62                        ## Of a room,
const LOWEST := 2.25                      ## and of one that lies right below the street,
const COVER := 0.35                       ## which begins so far above its ceiling at least.
const STRIP := Vector2(4.45, 3.62)        ## The tubes hang over the edge of the platform: how far from the middle of the line, and how high.
const SEATS: Array[float] = [-2.0, -1.0, 0.0, 1.0, 2.0]
const FOOTPATH := 24.0                    ## The next one may be so far from the stairs in the street (m).
const LAMPS := 4.5                        ## From one lamp of a corridor to the next (m).
const POSTERS := 5.2                      ## The same for posters.
const LIGHT := Color(1.0, 0.96, 0.84)

## Walls of a room: at its end with the larger x and with the smaller one, on its left and on its right.
enum { FAR, NEAR, LEFT, RIGHT }

## For each station: `way`, the end where the hall is (1: towards Nation). `rooms`: from x to x, half the width, and how high the floor lies above the rails (left out: as high as the foot of the stairs
## from the street). The one called "hall" has the gates, `across` them one gets from its FAR to its NEAR end. `ways`: from where to where, half the width, and points in between (x, z). A place is
## ["street", number of the stairs], [room, wall, place along it] or ["platform", side]. Without a place along the wall, the way goes straight there.
const PLAN := {
	"Edgar Quinet": {"way": -1.0, "rooms": {"hall": [93.0, 106.0, 6.2], "fork": [46.9, 52.6, 7.2, ABOVE]},
		"ways": [[["street", 0], ["hall", FAR], 1.70], [["hall", NEAR, 0.0], ["fork", FAR, 0.0], 1.60], [["fork", NEAR, STAIRS_AT], ["platform", 1.0], STAIRS_HALF], [["fork", NEAR, -STAIRS_AT], ["platform", -1.0], STAIRS_HALF]]},
}

## What the platforms looked like in 1984. `wall`, `vault` and `ends`: colour and part of under.gdshader. `lamps`: the casing of the tubes. `seats`: the colour of the shells, or of slats (`slats`).
## `ledge`: the tiled bench along the walls that Andreu and Motte put below them.
const LOOKS := {
	"Edgar Quinet": {"seats": Color(0.27, 0.010, 0.008)},
}
const USUAL := {"wall": [Color(0.70, 0.695, 0.65), UnderSkin.TILE], "vault": [Color(0.62, 0.61, 0.56), UnderSkin.PAINT], "lamps": Color(0.40, 0.40, 0.375)}

const TILES := Color(0.70, 0.695, 0.65)
const CEILING := Color(0.52, 0.51, 0.46)
const EDGE_TINT := Color(0.40, 0.39, 0.35)
const BALLAST := Color(0.115, 0.100, 0.085)
const FRONT := Color(0.085, 0.080, 0.074)
const GREEN := Color(0.055, 0.105, 0.075, 0.6)
const OAK := Color(0.10, 0.055, 0.03, 0.6)
const STEEL := Color(0.33, 0.335, 0.33, 0.7)
const IRON := Color(0.060, 0.066, 0.066, 0.6)
const RAIL := Color(0.075, 0.030, 0.018, 0.6)

static var _layouts := {}                 ## Station number -> Layout, for each line by its name.


class Room:
	var title := ""
	var middle := Vector3.ZERO            ## Of its floor.
	var ahead := Vector3.RIGHT            ## From its NEAR end to its FAR end,
	var left := Vector3.FORWARD           ## to the left of the line,
	var half := Vector2.ZERO              ## and half of its length and of its width.
	var holes := [[], [], [], []]         ## In each wall, for UnderSkin.pierced: they count from its right end as one stands inside before it (FAR, NEAR), or from the NEAR end (LEFT, RIGHT).
	var gates := false
	var high := HIGH

	func at(x: float, y: float, z: float) -> Vector3:
		return middle + ahead * x + left * z + Vector3.UP * y

	func has(p: Vector3, more := 0.0) -> bool:
		var d := p - middle
		return absf(d.dot(ahead)) < half.x + more and absf(d.dot(left)) < half.y + more and d.y > -1.2 and d.y < high + 0.6


## A corridor or a flight of stairs.
class Way:
	var from := []
	var to := []
	var half := 1.5
	var path := PackedVector3Array()      ## The middle of its floor. What is steep in it is stairs.
	var first := Vector3.LEFT             ## Along the wall that it begins in,
	var last := Vector3.LEFT              ## and the one that it ends in.
	var street := -1                      ## The stairs in the sidewalk that it leads to (RailLine.doors).


class Layout:
	var line: RailLine
	var station := 0
	var title := ""
	var way := 1.0
	var middle := Vector3.ZERO
	var rooms := {}
	var ways: Array[Way] = []
	var doors: Array[RailLine.Door] = []  ## The stairs in the sidewalks that are open.
	var box := AABB()

	## Whether somebody is in one of the rooms or corridors, not on the platforms.
	func holds(p: Vector3, more := 0.4) -> bool:
		if not box.grow(more + 1.0).has_point(p):
			return false
		for r: Room in rooms.values():
			if r.has(p, more):
				return true
		for w in ways:
			for k in w.path.size() - 1:
				var a := w.path[k]
				var on := Geometry3D.get_closest_point_to_segment(p, a, w.path[k + 1])
				if Vector2(p.x - on.x, p.z - on.z).length() < w.half + more and p.y > on.y - 1.5 and p.y < on.y + 3.2:
					return true
		return false


static func has(line: RailLine, station: int) -> bool:
	return _layouts.has(line.name) and _layouts[line.name].has(station)


static func layout(line: RailLine, station: int) -> Layout:
	return _layouts[line.name][station]


static func all(line: RailLine) -> Array:
	return _layouts[line.name].values() if _layouts.has(line.name) else []


## Opens the stations of a line that have a plan. When the map is opened.
static func open(line: RailLine) -> void:
	_layouts[line.name] = {}
	if line.name != "6":
		return
	for i in line.stations.size():
		if PLAN.has(line.stations[i]) and line.station_open[i] == 0:
			_layouts[line.name][i] = _lay_out(line, i)
			line.station_open[i] = 2


static func look_of(title: String) -> Dictionary:
	var out := USUAL.duplicate()
	out.merge(LOOKS.get(title, {}), true)
	if not out.has("ends"):
		out["ends"] = out["wall"]
	return out


static func pen(line: RailLine, station: int, shift: Vector3) -> RailPen:
	return RailPen.new(line, line.station_at[station], PLAN[line.stations[station]]["way"], shift)


# --- Where everything lies -----------------------------------------------------------------------

static func _lay_out(line: RailLine, station: int) -> Layout:
	var out := Layout.new()
	var plan: Dictionary = PLAN[line.stations[station]]
	out.line = line
	out.station = station
	out.title = line.stations[station]
	out.way = plan["way"]
	out.middle = line.at(line.station_at[station], 0.0)
	var p := pen(line, station, Vector3.ZERO)
	var stairs: Array[RailLine.Door] = []
	for d in line.doors:
		if d.station == station:
			stairs.append(d)
	for title: String in plan["rooms"]:
		var row: Array = plan["rooms"][title]
		var r := Room.new()
		r.title = title
		r.gates = title == "hall"
		var x: float = (row[0] + row[1]) * 0.5
		r.middle = p.at(x, 0.0, 0.0)
		r.ahead = p.at(x + 1.0, 0.0, 0.0) - p.at(x - 1.0, 0.0, 0.0)
		r.ahead = Vector3(r.ahead.x, 0.0, r.ahead.z).normalized()
		r.left = Vector3(r.ahead.z, 0.0, -r.ahead.x) * out.way
		r.half = Vector2((row[1] - row[0]) * 0.5, row[2])
		if row.size() > 3:
			r.middle.y += row[3]
		else:
			for w: Array in plan["ways"]:
				if w[0][0] == "street" and w[1][0] == title:
					var d := stairs[w[0][1]]
					r.middle.y = d.floor
					r.high = clampf(d.top.y - d.floor - COVER, LOWEST, HIGH)
		out.rooms[title] = r
	for row: Array in plan["ways"]:
		var w := Way.new()
		w.from = row[0]
		w.to = row[1]
		w.half = row[2]
		var via := PackedVector3Array()
		for q: Vector2 in row.slice(3):
			via.append(p.at(q.x, 0.0, q.y))
		var a := _end(out, stairs, p, w.from, w, via)
		var b := _end(out, stairs, p, w.to, w, via)
		if b[0] == Vector3.INF:
			b = _straight(out.rooms[w.to[0]], w.to[1], a[0], a[2])
		w.first = a[1]
		w.last = b[1]
		var path := PackedVector3Array([a[0]])
		path.append_array(via)
		path.append(b[0])
		w.path = _with_stairs(path, w.to[0] == "platform")
		for k in 2:
			var end: Array = [w.from, w.to][k]
			if out.rooms.has(end[0]):
				var way := w.path[1] - w.path[0] if k == 0 else w.path[-1] - w.path[-2]
				_pierce(out.rooms[end[0]], end[1], w.path[0 if k == 0 else -1], way, w.half)
			elif end[0] == "street":
				w.street = out.doors.size()
				out.doors.append(stairs[end[1]])
		out.ways.append(w)
	out.box = AABB(out.middle, Vector3.ZERO)
	for w in out.ways:
		for q in w.path:
			out.box = out.box.expand(q)
	for r: Room in out.rooms.values():
		for x: float in [-1.0, 1.0]:
			for z: float in [-1.0, 1.0]:
				out.box = out.box.expand(r.at(x * r.half.x, 0.0, z * r.half.y))
	out.box = out.box.grow(3.0)
	return out


## An end of a way: the place on the floor, the way along the wall there, and the way out of it. INF: wherever one gets going straight on.
static func _end(out: Layout, stairs: Array[RailLine.Door], p: RailPen, end: Array, w: Way, _via: PackedVector3Array) -> Array:
	match end[0]:
		"street":
			var d := stairs[end[1]]
			return [d.foot(), Vector3(d.down.z, 0.0, -d.down.x), d.down]
		"platform":
			var at := p.at(LONG, LEVEL, end[1] * STAIRS_AT)
			return [at, (p.at(LONG, 0.0, 1.0) - p.at(LONG, 0.0, 0.0)).normalized(), Vector3.ZERO]
	if end.size() < 3:
		return [Vector3.INF, Vector3.ZERO, Vector3.ZERO]
	var r: Room = out.rooms[end[0]]
	match end[1]:
		FAR:
			return [r.at(r.half.x, 0.0, end[2]), r.left, r.ahead]
		NEAR:
			return [r.at(-r.half.x, 0.0, end[2]), r.left, -r.ahead]
		LEFT:
			return [r.at(end[2], 0.0, r.half.y), r.ahead, r.left]
	return [r.at(end[2], 0.0, -r.half.y), r.ahead, -r.left]


static func _straight(r: Room, wall: int, from: Vector3, way: Vector3) -> Array:
	var normal := [r.ahead, -r.ahead, r.left, -r.left][wall] as Vector3
	var on := r.middle + normal * (r.half.x if wall == FAR or wall == NEAR else r.half.y)
	var far := (on - from).dot(normal) / way.dot(normal)
	var at := from + way * far
	at.y = r.middle.y
	return [at, r.left if wall == FAR or wall == NEAR else r.ahead, way]


## Gives a path the heights in between: a flight of stairs in its longest piece, or before the platform, if it would be steeper than a ramp may be.
static func _with_stairs(path: PackedVector3Array, at_end: bool) -> PackedVector3Array:
	var a := path[0].y
	var b := path[-1].y
	var all_ := 0.0
	var longest := 0
	for k in path.size() - 1:
		all_ += _flat(path[k], path[k + 1])
		if _flat(path[k], path[k + 1]) > _flat(path[longest], path[longest + 1]):
			longest = k
	if absf(b - a) <= 0.05 * all_:
		var far := 0.0
		for k in range(1, path.size() - 1):
			far += _flat(path[k - 1], path[k])
			path[k].y = lerpf(a, b, far / all_)
		return path
	var run := absf(b - a) / SLOPE
	if at_end:
		longest = path.size() - 2
	var long := _flat(path[longest], path[longest + 1])
	var from := long - run - 0.05 if at_end else (long - run) * 0.5
	if from < 0.0:
		push_error("No room for the stairs of a station: %.1f m, but they need %.1f" % [long, run])
	for k in path.size():
		path[k].y = a if k <= longest else b
	var way := (path[longest + 1] - path[longest]) * Vector3(1.0, 0.0, 1.0) / long
	var foot := path[longest] + way * maxf(from, 0.0)
	var top := foot + way * run
	top.y = b
	var out := path.slice(0, longest + 1)
	out.append(foot)
	out.append(top)
	out.append_array(path.slice(longest + 1))
	return out


static func _flat(a: Vector3, b: Vector3) -> float:
	return Vector2(b.x - a.x, b.z - a.z).length()


static func _pierce(r: Room, wall: int, at: Vector3, way: Vector3, half: float) -> void:
	var along := r.left if wall == FAR or wall == NEAR else r.ahead
	var normal := r.ahead if wall == FAR or wall == NEAR else r.left
	var d := (at - r.middle).dot(along)
	way.y = 0.0
	var lean := absf(way.normalized().dot(normal))
	(r.holes[wall] as Array).append([d + (r.half.y if wall == FAR or wall == NEAR else r.half.x), half / maxf(lean, 0.35), 0.0, half, 0.0])


static func vault_at(z: float) -> float:
	return SPRING + (CROWN - SPRING) * sqrt(maxf(1.0 - z * z / (INSIDE * INSIDE), 0.0))


# --- On foot -------------------------------------------------------------------------------------

## From the street to the end of a platform (`side`: 1 on the left of the line), in the city. The first point lies before the stairs in the sidewalk.
static func way_up(line: RailLine, station: int, side: float, stairs := 0) -> PackedVector3Array:
	var out := layout(line, station)
	var door := out.doors[stairs]
	var path := PackedVector3Array([door.top - door.down * 1.6, door.top + door.down * 0.25, door.foot() - door.down * 1.6])
	var first: Way = null
	for w in out.ways:
		if w.street == stairs:
			first = w
	var used := {}
	path.append_array(_search(out, first, ["street", 0], side, used))
	var p := pen(line, station, Vector3.ZERO)
	path.append(p.at(LONG - 1.0, LEVEL, side * STAIRS_AT))
	return path


## From the nearest footpath to where `way_up` begins, without that point, or nothing if there is no footpath near or a roadway lies in between. The heights are left at 0. Main thread only.
static func street(line: RailLine, station: int, stairs := 0) -> PackedVector3Array:
	var out := PackedVector3Array()
	var door := layout(line, station).doors[stairs]
	var to := door.top - door.down * 1.6
	var roads := City.paris.roads
	var node := roads.walk_node(to, FOOTPATH)
	if node < 0:
		return out
	var from := Vector3(roads.walk[node].x, 0.0, roads.walk[node].y)
	out.append(from)
	# Around the railing, if the footpath lies beside the stairs or behind them.
	var left := Vector3(door.down.z, 0.0, -door.down.x)
	var off := from - door.top
	if off.dot(door.down) > -0.6:
		var beside := left * signf(off.dot(left) + 0.001) * (door.half + 1.2)
		if absf(off.dot(left)) < door.half + 1.0:
			out.append(door.top + beside + door.down * off.dot(door.down))
		out.append(door.top + beside - door.down * 1.4)
	var path := out.duplicate()
	path.append(to)
	for k in path.size():
		path[k].y = 0.0
	for k in path.size() - 1:
		for l in roads.lanes_near(path[k], 30.0):
			for n in range(roads.lane_at[l], roads.lane_at[l + 1] - 1):
				var a := roads.lane_points[n]
				var b := roads.lane_points[n + 1]
				var near := Geometry2D.get_closest_points_between_segments(Vector2(path[k].x, path[k].z), Vector2(path[k + 1].x, path[k + 1].z), Vector2(a.x, a.z), Vector2(b.x, b.z))
				if near[0].distance_to(near[1]) < 2.2:
					return PackedVector3Array()
	for k in out.size():
		out[k].y = 0.0
	return out


## On from the end `from` of a way to a platform, or nothing if it leads elsewhere.
static func _search(out: Layout, w: Way, from: Array, side: float, used: Dictionary) -> PackedVector3Array:
	used[w] = true
	var turned: bool = w.from[0] != from[0]
	var path := w.path.duplicate()
	if turned:
		path.reverse()
	var to: Array = w.from if turned else w.to
	if to[0] == "platform":
		return path if to[1] == side else PackedVector3Array()
	var r: Room = out.rooms[to[0]]
	for next in out.ways:
		if used.has(next) or not (next.from[0] == r.title or next.to[0] == r.title):
			continue
		var rest := _search(out, next, [r.title], side, used)
		if rest.is_empty():
			continue
		# Not along the wall from one door to the other.
		path.append(path[-1] + (r.middle - path[-1]) * (0.9 / maxf(path[-1].distance_to(r.middle), 0.9)))
		if r.gates:
			var z := 0.0
			var best := INF
			for g in gaps(r):
				var off := absf(g - (path[-1] - r.middle).dot(r.left)) + absf(g - (rest[0] - r.middle).dot(r.left))
				if off < best:
					best = off
					z = g
			path.append(r.at(1.0, 0.0, z))
			path.append(r.at(-1.0, 0.0, z))
		path.append(rest[0] + (r.middle - rest[0]) * (0.9 / maxf(rest[0].distance_to(r.middle), 0.9)))
		path.append_array(rest)
		return path
	used.erase(w)
	return PackedVector3Array()


## Where the boxes stand between which one goes through the gates of a hall (z),
static func posts(r: Room) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	var count := maxi(floori(2.0 * r.half.y / 1.24), 2)
	for k in count + 1:
		out.append(lerpf(-r.half.y, r.half.y, float(k) / count))
	return out


## and the gaps between them.
static func gaps(r: Room) -> PackedFloat32Array:
	var those := posts(r)
	var out := PackedFloat32Array()
	for k in those.size() - 1:
		out.append((those[k] + those[k + 1]) * 0.5)
	return out


# --- What a worker thread draws ------------------------------------------------------------------

## The rooms and corridors of a station. `things` gets the shader of the signs. `lights`: where the lamps hang, for the people below them.
static func draw_ways(out: Layout, origin: Vector3, skin: UnderSkin, things: MeshBuilder) -> void:
	for r: Room in out.rooms.values():
		_draw_room(out, r, origin, skin, things)
	for w in out.ways:
		_draw_way(out, w, origin, skin, things)


static func _draw_room(out: Layout, r: Room, origin: Vector3, skin: UnderSkin, things: MeshBuilder) -> void:
	var p := FlatPen.new(r.middle, r.ahead, -origin, out.way)
	var a := r.half.x
	var b := r.half.y
	var tubes := PackedVector2Array()
	for x in _evenly(a, 3.6):
		for z in _evenly(b, 4.2):
			tubes.append(Vector2(x, z))
	skin.lamps.clear()
	for t in tubes:
		skin.lamps.append(p.at(t.x, r.high - 0.3, t.y))
	skin.strong = 1.9
	var c := [p.at(-a, 0.0, -b), p.at(a, 0.0, -b), p.at(a, 0.0, b), p.at(-a, 0.0, b)]
	var up := Vector3.UP * r.high
	skin.both(c[0], c[1], c[2], c[3], Vector3.UP, UnderSkin.FLOOR_TINT, UnderSkin.ASPHALT, UnderSkin._plan(c[0], c[1], c[2], c[3]))
	skin.both(c[0] + up, c[1] + up, c[2] + up, c[3] + up, Vector3.DOWN, CEILING, UnderSkin.PAINT, UnderSkin._plan(c[0], c[1], c[2], c[3]))
	var top := func(_t: float) -> float: return r.high
	skin.pierced(c[1], r.left, 2.0 * b, top, -r.ahead, r.holes[FAR], TILES, UnderSkin.TILE)
	skin.pierced(c[0], r.left, 2.0 * b, top, r.ahead, r.holes[NEAR], TILES, UnderSkin.TILE)
	skin.pierced(c[3], r.ahead, 2.0 * a, top, -r.left, r.holes[LEFT], TILES, UnderSkin.TILE)
	skin.pierced(c[0], r.ahead, 2.0 * a, top, r.left, r.holes[RIGHT], TILES, UnderSkin.TILE)
	var plain := Vector2(RailStation.PLAIN, 0.0)
	# Iron beams carry the street.
	for x in _evenly(a, 1.8):
		p.box(things, 1.0, x - 0.07, x + 0.07, -b, b, r.high - 0.16, r.high, Color(0.34, 0.33, 0.29, 0.55), plain, RailPen.BELOW | RailPen.ENDS)
	for t in tubes:
		RailStation._tube(p, things, t.x, r.high - 0.27, t.y, false)
	if r.gates:
		_draw_gates(out, r, p, skin, things)
	else:
		for wall: int in [NEAR]:
			for h: Array in r.holes[wall]:
				var z: float = h[0] - b
				for w in out.ways:
					if w.to[0] == "platform" and w.from[0] == r.title and w.from[1] == wall and absf(w.from[2] - z) < 0.2:
						p.sign_at(things, RailStation._bound_for(pen(out.line, out.station, Vector3.ZERO), w.to[1]), -a + 0.03, 2.43, z, 1.75, 0.32, Vector2(1.0, 0.0), 0.85, RailStation.SIGN)
		p.sign_at(things, "plan", -a + 0.03, 1.62, 0.0, 3.6, 0.226, Vector2(1.0, 0.0), 0.9, RailStation.SIGN)
		for h: Array in r.holes[FAR]:
			p.sign_at(things, "SORTIE", a - 0.03, 2.55 if h[1] > 1.4 else 2.5, h[0] - b, 0.62, 0.15, Vector2(-1.0, 0.0), 0.9, RailStation.SIGN)


## Evenly spread over 2 * half, about `apart` from one to the next.
static func _evenly(half: float, apart: float) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	var count := maxi(roundi(2.0 * half / apart), 1)
	for k in count:
		out.append(-half + 2.0 * half * (k + 0.5) / count)
	return out


static func _draw_gates(out: Layout, r: Room, p: FlatPen, skin: UnderSkin, things: MeshBuilder) -> void:
	var plain := Vector2(RailStation.PLAIN, 0.0)
	var b := r.half.y
	var solid := MeshBuilder.new()
	var those := posts(r)
	for k in those.size():
		var z := those[k]
		var end := k == 0 or k == those.size() - 1
		if not end:
			p.box(things, 1.0, -0.62, 0.62, z - 0.11, z + 0.11, 0.0, 0.98, STEEL, plain, RailPen.TOP | RailPen.SIDES | RailPen.ENDS)
			p.box(things, 1.0, -0.63, 0.63, z - 0.12, z + 0.12, 0.80, 0.88, Color(0.42, 0.18, 0.02, 0.7), plain, RailPen.SIDES | RailPen.ENDS)
			p.box(things, 1.0, 0.40, 0.52, z - 0.05, z + 0.05, 0.98, 1.03, Color(0.42, 0.18, 0.02, 0.7), plain, RailPen.TOP | RailPen.SIDES | RailPen.ENDS)
			p.pointed(solid, 0.0, z, 0.64, 0.12, false, 0.0, 1.5, STEEL, plain)
	# The ticket office, on the street's side of the gates.
	var side := -1.0
	for h: Array in r.holes[FAR]:
		side = -1.0 if h[0] - b > -0.5 else 1.0
	var from := 1.5
	var to := r.half.x - 0.5
	var deep := b - 1.75
	p.box(things, side, from, to, deep, b, 0.0, 1.02, GREEN, plain, RailPen.SIDES | RailPen.ENDS)
	p.box(things, side, from, to, deep, b, 1.95, 2.40, GREEN, plain, RailPen.TOP | RailPen.BELOW | RailPen.SIDES | RailPen.ENDS)
	p.box(things, side, from, to, deep + 0.05, b, 1.02, 1.95, Color(0.05, 0.058, 0.055, 0.9), plain, RailPen.SIDES | RailPen.ENDS)
	p.box(things, side, from - 0.02, to + 0.02, deep - 0.22, deep + 0.02, 0.98, 1.03, OAK, plain, RailPen.TOP | RailPen.BELOW | RailPen.SIDES | RailPen.ENDS)
	for q: float in [0.27, 0.73]:
		var x := lerpf(from, to, q)
		for e: float in [-0.62, 0.62]:
			p.box(things, side, x + e - 0.03, x + e + 0.03, deep + 0.02, deep + 0.07, 1.02, 1.95, GREEN, plain, RailPen.SIDES | RailPen.ENDS)
		p.quad(things, Vector3(x - 0.55, 1.10, side * (deep + 0.04)), Vector3(x + 0.55, 1.10, side * (deep + 0.04)), Vector3(x + 0.55, 1.86, side * (deep + 0.04)), Vector3(x - 0.55, 1.86, side * (deep + 0.04)),
			Vector3(0.0, 0.0, -side), Color(0.34, 0.33, 0.24, 1.0), plain)
		# Somebody's chair and the ticket machine behind the pane.
		p.box(things, side, x - 0.16, x + 0.16, deep + 0.030, deep + 0.036, 1.10, 1.42, Color(0.10, 0.10, 0.10, 0.8), plain, RailPen.NEAR)
	p.sign_at(things, "GUICHET", (from + to) * 0.5, 2.175, side * (deep - 0.012), 1.3, 0.315, Vector2(0.0, -side), 0.9, RailStation.SIGN)
	p.box(solid, side, from, to, deep - 0.1, b, 0.0, r.high, GREEN, plain, RailPen.SIDES | RailPen.ENDS)
	solid.add_to_hits(skin.hits)
	# Signs over the ways out. Not over the gates: the camera behind whoever walks there would look at nothing else.
	for h: Array in r.holes[NEAR]:
		p.sign_at(things, "ACCÈS AUX QUAIS", -r.half.x + 0.03, 2.43, h[0] - b, 1.25, 0.30, Vector2(1.0, 0.0), 0.9, RailStation.SIGN)
	for h: Array in r.holes[FAR]:
		p.sign_at(things, "SORTIE", r.half.x - 0.03, 2.45, h[0] - b, 1.0, 0.24, Vector2(-1.0, 0.0), 0.9, RailStation.SIGN)
	# The plan of the line hangs on the wall across from the office.
	p.sign_at(things, "plan", r.half.x * 0.5, 1.62, -side * (b - 0.03), 3.6, 0.226, Vector2(0.0, side), 0.9, RailStation.SIGN)
	for x: float in [-r.half.x * 0.5]:
		for s: float in [-1.0, 1.0]:
			_poster(p, things, x, s * b, 2.4, (hash(out.title) + int(s)) % StationSigns.POSTERS, 1.36)


## On a wall along x: in a frame.
static func _poster(p: RailPen, things: MeshBuilder, x: float, z: float, wide: float, which: int, y: float) -> void:
	var side := signf(z)
	var high := wide * 0.7027
	p.box(things, side, x - wide * 0.5 - 0.06, x + wide * 0.5 + 0.06, absf(z) - 0.035, absf(z), y - high * 0.5 - 0.06, y + high * 0.5 + 0.06, Color(0.10, 0.10, 0.095, 0.7), Vector2(RailStation.PLAIN, 0.0),
		RailPen.TOP | RailPen.BELOW | RailPen.ENDS | RailPen.NEAR)
	p.sign_at(things, "poster_%d" % posmod(which, StationSigns.POSTERS), x, y, side * (absf(z) - 0.040), wide, high, Vector2(0.0, -side), 0.85, RailStation.PAPER)


static func _draw_way(out: Layout, w: Way, origin: Vector3, skin: UnderSkin, things: MeshBuilder) -> void:
	var path := PackedVector3Array()
	for q in w.path:
		path.append(q - origin)
	var far := 0.0
	var number := out.ways.find(w)
	skin.lamps.clear()
	skin.strong = 2.5
	var top := UnderSkin.arch(0.0, w.half)
	for k in path.size() - 1:
		var long := _flat(path[k], path[k + 1])
		if long < 1.6:
			continue
		var along := path[k + 1] - path[k]
		var tilt := along.y / long
		var p := FlatPen.new(path[k], along, Vector3.ZERO)
		var count := maxi(roundi(long / LAMPS), 1)
		for j in count:
			var x := long * (j + 0.5) / count
			skin.lamps.append(p.at(x, tilt * x + top - 0.25, 0.0))
			if absf(tilt) < 0.1:
				RailStation._tube(p, things, x, tilt * x + top - 0.17, 0.0, false)
			else:
				_slanted_tube(p, things, x, tilt, top - 0.17)
		if absf(tilt) > 0.1:
			# Handrails.
			for side: float in [-1.0, 1.0]:
				var z := side * (w.half - 0.08)
				p.slant(things, 1.0, -0.1, long + 0.1, z - 0.022, z + 0.022, 0.86 - tilt * 0.1, 0.90 - tilt * 0.1, tilt * long + 0.86 + tilt * 0.1, tilt * long + 0.90 + tilt * 0.1, RAIL, Vector2(RailStation.PLAIN, 0.0),
					RailPen.TOP | RailPen.BELOW | RailPen.SIDES | RailPen.ENDS)
				for j in range(0, ceili(long / 1.6)):
					var x := minf(0.4 + j * 1.6, long)
					p.box(things, side, x - 0.012, x + 0.012, w.half - 0.09, w.half, tilt * x + 0.83, tilt * x + 0.86, IRON, Vector2(RailStation.PLAIN, 0.0), RailPen.TOP | RailPen.BELOW | RailPen.ENDS)
		elif long > 6.0:
			var those := floori((long - 1.5) / POSTERS)
			for j in those:
				var x := long * (j + 0.5) / those
				_poster(p, things, x, (1.0 if j % 2 == 0 else -1.0) * w.half, 1.62, number * 3 + j * 5 + hash(out.title), 1.14)
		far += long
	skin.corridor(path, w.half, w.first, w.last, TILES, UnderSkin.TILE)
	if w.street >= 0:
		# The back of the wall at the foot of the stairs, around its opening.
		var d := out.doors[w.street]
		var low := path[0]
		for side: float in [-1.0, 1.0]:
			_beside_gate(skin, low, w.first * side, d, w.half)
		_beside_gate(skin, low, Vector3.ZERO, d, w.half)


static func _slanted_tube(p: RailPen, things: MeshBuilder, x: float, tilt: float, y: float) -> void:
	p.slant(things, 1.0, x - 0.66, x + 0.66, -0.07, 0.07, tilt * (x - 0.66) + y, tilt * (x - 0.66) + y + 0.07, tilt * (x + 0.66) + y, tilt * (x + 0.66) + y + 0.07, Color(0.45, 0.45, 0.42, 0.6), Vector2(RailStation.PLAIN, 0.0),
		RailPen.TOP | RailPen.SIDES | RailPen.ENDS)
	p.slant(things, 1.0, x - 0.62, x + 0.62, -0.06, 0.06, tilt * (x - 0.62) + y - 0.03, tilt * (x - 0.62) + y, tilt * (x + 0.62) + y - 0.03, tilt * (x + 0.62) + y, Color.WHITE, Vector2(RailStation.GLOW, 0.0),
		RailPen.BELOW | RailPen.SIDES | RailPen.ENDS)


## `along`: to one side of the opening, or ZERO for what is above it.
static func _beside_gate(skin: UnderSkin, foot: Vector3, along: Vector3, d: RailLine.Door, half: float) -> void:
	var hint := d.down
	var cuts := PackedFloat32Array()
	var from := d.gate if along != Vector3.ZERO else -d.gate
	var to := half if along != Vector3.ZERO else d.gate
	var way := along if along != Vector3.ZERO else Vector3(d.down.z, 0.0, -d.down.x)
	for k in 7:
		cuts.append(lerpf(from, to, k / 6.0))
	for k in 6:
		var a := cuts[k]
		var b := cuts[k + 1]
		var low := 0.0 if along != Vector3.ZERO else GATE_HIGH
		var ya := maxf(UnderSkin.arch(clampf(a, -half, half), half), low)
		var yb := maxf(UnderSkin.arch(clampf(b, -half, half), half), low)
		skin.both(foot + way * a + Vector3.UP * low, foot + way * b + Vector3.UP * low, foot + way * b + Vector3.UP * yb, foot + way * a + Vector3.UP * ya, hint, TILES, UnderSkin.TILE,
			PackedVector2Array([Vector2(a, low), Vector2(b, low), Vector2(b, yb), Vector2(a, ya)]))


## The vault of a station with its platforms, tracks and end walls. `tube`: what the tunnels at both ends look like in cross-section.
static func draw_platforms(line: RailLine, station: int, origin: Vector3, skin: UnderSkin, things: MeshBuilder) -> void:
	var title := line.stations[station]
	var out := layout(line, station) if has(line, station) else null
	var way := out.way if out != null else 1.0
	var p := RailPen.new(line, line.station_at[station], way, -origin)
	var look := look_of(title)
	skin.lamps.clear()
	for k in RailStation.BAYS * 2:
		for side: float in [-1.0, 1.0]:
			skin.lamps.append(p.at(-LONG + (k + 0.5) * RailStation.BAY * 0.5, STRIP.y - 0.05, side * STRIP.x))
	skin.strong = 1.75
	var shape := PackedVector2Array([Vector2(INSIDE, LEVEL + UnderSkin.PLINTH), Vector2(INSIDE, SPRING)])
	var looks := PackedVector2Array([Vector2(-1.0, 0.0), Vector2(-1.0, 0.0)])
	for k in range(1, 17):
		var angle := PI * k / 16.0
		shape.append(Vector2(INSIDE * cos(angle), SPRING + (CROWN - SPRING) * sin(angle)))
		looks.append(-Vector2(cos(angle) * (CROWN - SPRING), sin(angle) * INSIDE).normalized())
	shape.append(Vector2(-INSIDE, LEVEL + UnderSkin.PLINTH))
	looks.append(Vector2(1.0, 0.0))
	var steps := RailStation.BAYS * 2
	# The walls, the vault, and each strip of the platforms.
	_sweep(p, skin, steps, shape.slice(0, 2), looks.slice(0, 2), look["wall"][0], look["wall"][1])
	_sweep(p, skin, steps, shape.slice(1, 18), looks.slice(1, 18), look["vault"][0], look["vault"][1])
	_sweep(p, skin, steps, shape.slice(17), looks.slice(17), look["wall"][0], look["wall"][1])
	var up := PackedVector2Array([Vector2(0.0, 1.0), Vector2(0.0, 1.0)])
	for side: float in [-1.0, 1.0]:
		var towards := PackedVector2Array([Vector2(-side, 0.0), Vector2(-side, 0.0)])
		_sweep(p, skin, steps, PackedVector2Array([Vector2(side * INSIDE, LEVEL), Vector2(side * INSIDE, LEVEL + UnderSkin.PLINTH)]), towards, UnderSkin.PLINTH_TINT, UnderSkin.PLAIN)
		_sweep(p, skin, steps, PackedVector2Array([Vector2(side * (EDGE + 0.42), LEVEL), Vector2(side * 5.4, LEVEL), Vector2(side * INSIDE, LEVEL)]), PackedVector2Array([up[0], up[0], up[0]]), UnderSkin.FLOOR_TINT, UnderSkin.ASPHALT)
		_sweep(p, skin, steps, PackedVector2Array([Vector2(side * EDGE, LEVEL), Vector2(side * (EDGE + 0.42), LEVEL)]), up, EDGE_TINT, UnderSkin.ASPHALT)
		_sweep(p, skin, steps, PackedVector2Array([Vector2(side * EDGE, LEVEL - 0.20), Vector2(side * EDGE, LEVEL)]), towards, EDGE_TINT, UnderSkin.PLAIN)
		_sweep(p, skin, steps, PackedVector2Array([Vector2(side * (EDGE + 0.10), RailBed.TOP), Vector2(side * (EDGE + 0.10), LEVEL - 0.20)]), towards, FRONT, UnderSkin.PLAIN)
		_sweep(p, skin, steps, PackedVector2Array([Vector2(side * EDGE, LEVEL - 0.20), Vector2(side * (EDGE + 0.10), LEVEL - 0.20)]), PackedVector2Array([-up[0], -up[0]]), FRONT, UnderSkin.PLAIN)
	_sweep(p, skin, steps, PackedVector2Array([Vector2(EDGE + 0.1, RailBed.TOP), Vector2(0.0, RailBed.TOP), Vector2(-EDGE - 0.1, RailBed.TOP)]), PackedVector2Array([up[0], up[0], up[0]]), BALLAST, UnderSkin.STONES)
	for track: float in [-line.apart, line.apart]:
		for side: float in [-1.0, 1.0]:
			var m := track + side * RailBed.TREAD
			_beam(p, skin, m - RailBed.TREAD_HALF, m + RailBed.TREAD_HALF, RailBed.TOP, RailBed.TREAD_TOP, RailBed.STEEL)
			var bar := track + side * RailBed.BAR
			_beam(p, skin, minf(bar, bar + side * RailBed.BAR_WIDE), maxf(bar, bar + side * RailBed.BAR_WIDE), RailBed.BAR_FOOT, RailBed.BAR_TOP, Color(0.10, 0.07, 0.055))
	_draw_ends(p, out, look, skin, things)
	for k in RailStation.BAYS:
		for side: float in [-1.0, 1.0]:
			_furnish(p, k, side, title, look, things)


## A bay of a platform: a strip of tubes over the edge, plates with the name, posters and seats along the wall, and boards that say where the trains go.
static func _furnish(p: RailPen, k: int, side: float, title: String, look: Dictionary, things: MeshBuilder) -> void:
	var plain := Vector2(RailStation.PLAIN, 0.0)
	var m := -LONG + (k + 0.5) * RailStation.BAY
	var half := RailStation.BAY * 0.5
	var z := STRIP.x
	var y := STRIP.y
	var casing: Color = look["lamps"]
	casing.a = 0.7
	p.box(things, side, m - half, m + half, z - 0.10, z + 0.10, y, y + 0.09, casing, plain, RailPen.TOP | RailPen.BELOW | RailPen.SIDES | (RailPen.ENDS if k == 0 or k == RailStation.BAYS - 1 else 0))
	for x: float in [-1.0, 1.0]:
		p.box(things, side, m + x - 0.76, m + x + 0.76, z - 0.05, z + 0.05, y - 0.035, y - 0.001, Color.WHITE, Vector2(RailStation.GLOW, 0.0), RailPen.BELOW | RailPen.SIDES | RailPen.ENDS)
	p.box(things, side, m - 0.012, m + 0.012, z - 0.012, z + 0.012, y + 0.09, vault_at(z) + 0.02, IRON, plain, RailPen.SIDES | RailPen.ENDS)
	if (k + 1) % 3 == 0:
		p.box(things, side, m - 1.29, m + 1.29, INSIDE - 0.05, INSIDE - 0.012, 2.62, 3.10, IRON, plain, RailPen.TOP | RailPen.BELOW | RailPen.ENDS)
		p.sign_at(things, title, m, 2.86, side * (INSIDE - 0.052), 2.55, 0.466, Vector2(0.0, -side), 0.85, RailStation.SIGN)
		if look.has("slats"):
			RailStation._bench(p, things, side, m)
		else:
			for q in SEATS:
				_seat(p, things, side, m + q * 0.60, look["seats"])
			p.box(things, side, m - 1.5, m + 1.5, INSIDE - 0.42, INSIDE - 0.34, LEVEL + 0.30, LEVEL + 0.36, IRON, plain, RailPen.TOP | RailPen.BELOW | RailPen.SIDES | RailPen.ENDS)
			for x: float in [-1.15, 1.15]:
				p.box(things, side, m + x - 0.03, m + x + 0.03, INSIDE - 0.41, INSIDE - 0.35, LEVEL, LEVEL + 0.30, IRON, plain, RailPen.SIDES | RailPen.ENDS)
	elif k > 0 and k < RailStation.BAYS - 1:
		var which := posmod(k * 5 + (3 if side > 0.0 else 0) + hash(title) % 8, StationSigns.POSTERS)
		p.box(things, side, m - 1.56, m + 1.56, INSIDE - 0.045, INSIDE, 1.18, 3.38, Color(0.10, 0.10, 0.095, 0.7), plain, RailPen.TOP | RailPen.BELOW | RailPen.ENDS | RailPen.NEAR)
		p.sign_at(things, "poster_%d" % which, m, 2.28, side * (INSIDE - 0.05), 2.96, 2.08, Vector2(0.0, -side), 0.85, RailStation.PAPER)
	if k == 5 or k == RailStation.BAYS - 5:
		for looks: float in [-1.0, 1.0]:
			p.sign_at(things, RailStation._bound_for(p, side), m + looks * 0.03 + 0.8, 3.38, side * 5.6, 1.9, 0.347, Vector2(looks, 0.0), 0.8, RailStation.SIGN)
		p.box(things, side, m + 0.77, m + 0.83, 4.63, 6.57, 3.19, 3.57, IRON, plain, RailPen.TOP | RailPen.BELOW | RailPen.SIDES)
		for q: float in [4.9, 6.3]:
			p.box(things, side, m + 0.785, m + 0.815, q - 0.012, q + 0.012, 3.57, vault_at(q) + 0.02, IRON, plain, RailPen.SIDES | RailPen.ENDS)


## One of Joseph-André Motte's shells, on the beam that carries five of them.
static func _seat(p: RailPen, things: MeshBuilder, side: float, m: float, tint: Color) -> void:
	tint.a = 0.75
	var plain := Vector2(RailStation.PLAIN, 0.0)
	# From the top of the back to the front edge: away from the wall, up from the platform.
	const LINE: Array[Vector2] = [Vector2(0.17, 0.80), Vector2(0.21, 0.60), Vector2(0.29, 0.455), Vector2(0.44, 0.415), Vector2(0.60, 0.425), Vector2(0.655, 0.40)]
	const ACROSS: Array[float] = [-0.255, -0.20, 0.0, 0.20, 0.255]
	const LIFT: Array[float] = [0.075, 0.018, 0.0, 0.018, 0.075]
	for a in LINE.size() - 1:
		var way := (LINE[a + 1] - LINE[a]).normalized()
		var up := Vector2(-way.y, way.x)      # out of the shell, to whoever sits in it
		if up.y < 0.0:
			up = -up
		for b in ACROSS.size() - 1:
			var c: Array[Vector3] = []
			for q: Vector2i in [Vector2i(a, b), Vector2i(a, b + 1), Vector2i(a + 1, b + 1), Vector2i(a + 1, b)]:
				var lift := up * LIFT[q.y] * (0.55 if q.x == 0 or q.x == LINE.size() - 1 else 1.0)
				c.append(Vector3(m + ACROSS[q.y] * (0.90 if q.x == 0 else 1.0), LEVEL + LINE[q.x].y + lift.y, side * (INSIDE - LINE[q.x].x - lift.x)))
			var shade := Color(tint.r, tint.g, tint.b, tint.a * (0.8 + 0.2 * up.y))
			p.quad(things, c[0], c[1], c[2], c[3], Vector3(0.0, up.y, -side * maxf(up.x, 0.05)), shade, plain)
			if b == 0 or b == ACROSS.size() - 2 or a == LINE.size() - 2 or a >= 2:
				p.quad(things, c[0], c[1], c[2], c[3], Vector3(0.0, -up.y, side * maxf(up.x, 0.05)), Color(tint.r, tint.g, tint.b, 0.35), plain)


## Where people sit, for Passengers: as RailStation.seats.
static func seats() -> PackedVector3Array:
	var out := PackedVector3Array()
	for k in RailStation.BAYS:
		if (k + 1) % 3 == 0:
			for side: float in [-1.0, 1.0]:
				for q: float in [SEATS[0], SEATS[2], SEATS[4]]:
					out.append(Vector3(-LONG + (k + 0.5) * RailStation.BAY + q * 0.60, side * (INSIDE - 0.44), side))
	return out


## Pieces of the cross-section along both platforms, seen and solid.
static func _sweep(p: RailPen, skin: UnderSkin, steps: int, shape: PackedVector2Array, looks: PackedVector2Array, tint: Color, part: int) -> void:
	var at := PackedVector3Array()
	var normals := PackedVector3Array()
	var uv := PackedVector2Array()
	var rows := PackedFloat32Array([shape[0].y])
	for k in range(1, shape.size()):
		rows.append(rows[-1] + shape[k].distance_to(shape[k - 1]))
	for j in steps + 1:
		var x := lerpf(-LONG, LONG, float(j) / steps)
		var left := (p.at(x, 0.0, 1.0) - p.at(x, 0.0, 0.0)).normalized()
		for q in shape.size():
			at.append(p.at(x, shape[q].y, shape[q].x))
			normals.append(left * looks[q].x + Vector3.UP * looks[q].y)
			uv.append(Vector2(x + LONG, rows[q]))
	skin.sheet(at, normals, uv, shape.size(), tint, part)
	var wide := shape.size()
	for j in range(0, steps, 2):
		for q in wide - 1:
			var a := j * wide + q
			skin.wall(at[a], at[a + 2 * wide], at[a + 2 * wide + 1], at[a + 1], normals[a] + normals[a + 1])


static func _beam(p: RailPen, skin: UnderSkin, l: float, r: float, foot: float, top: float, tint: Color) -> void:
	var steps := RailStation.BAYS
	for face: Array in [[Vector2(r, foot), Vector2(r, top), Vector2(1.0, 0.0)], [Vector2(r, top), Vector2(l, top), Vector2(0.0, 1.0)], [Vector2(l, top), Vector2(l, foot), Vector2(-1.0, 0.0)]]:
		var at := PackedVector3Array()
		var normals := PackedVector3Array()
		var uv := PackedVector2Array()
		for j in steps + 1:
			var x := lerpf(-LONG, LONG, float(j) / steps)
			var left := (p.at(x, 0.0, 1.0) - p.at(x, 0.0, 0.0)).normalized()
			for q: Vector2 in [face[0], face[1]]:
				at.append(p.at(x, q.y, q.x))
				normals.append(left * face[2].x + Vector3.UP * face[2].y)
				uv.append(Vector2(x + LONG, q.x + q.y))
		skin.sheet(at, normals, uv, 2, tint, UnderSkin.STEEL)


## The walls at both ends, around the tunnel, with the doors to the stairs in one of them.
static func _draw_ends(p: RailPen, out: Layout, look: Dictionary, skin: UnderSkin, things: MeshBuilder) -> void:
	for end: float in [-1.0, 1.0]:
		var foot := p.at(end * LONG, LEVEL, -INSIDE)
		var left := (p.at(end * LONG, 0.0, 1.0) - p.at(end * LONG, 0.0, 0.0)).normalized()
		var hint := (p.at(end * (LONG - 1.0), 0.0, 0.0) - p.at(end * LONG, 0.0, 0.0)).normalized()
		var top := func(t: float) -> float: return vault_at(t - INSIDE) - LEVEL + 0.15      # a little into the vault, which has corners
		var holes := [[INSIDE, RailCut.HALF, 0.0, 0.0, 0.0]]
		if out != null and end > 0.0:
			for w in out.ways:
				if w.to[0] == "platform":
					# As wide as the end of the stairs, which may meet the wall at an angle.
					var on := w.path[-1] - w.path[-2]
					on.y = 0.0
					holes.append([INSIDE + w.to[1] * STAIRS_AT, w.half / maxf(absf(on.normalized().dot(Vector3(left.z, 0.0, -left.x).normalized())), 0.35), 0.0, w.half, 0.0])
		# The tunnel's opening has a vault of its own.
		var around := holes.slice(1)
		around.append([INSIDE, RailCut.HALF, 0.0, -1.0, 0.0])
		_pierced_end(skin, foot, left, top, hint, around, look["ends"])
		for side: float in [-1.0, 1.0]:
			# The ends of the platforms in the opening of the tunnel.
			var a := p.at(end * LONG, RailBed.TOP, side * EDGE)
			var b := p.at(end * LONG, RailBed.TOP, side * RailCut.HALF)
			var h := Vector3.UP * (LEVEL - RailBed.TOP)
			skin.both(a, b, b + h, a + h, -hint, FRONT, UnderSkin.PLAIN, PackedVector2Array([Vector2.ZERO, Vector2.RIGHT, Vector2.ONE, Vector2.DOWN]))
			p.sign_at(things, "PASSAGE INTERDIT", end * (LONG - 0.03), LEVEL + 1.55, side * 4.08, 0.62, 0.15, Vector2(-end, 0.0), 0.8, RailStation.SIGN)
			if out != null and end > 0.0:
				p.sign_at(things, "SORTIE", LONG - 0.03, LEVEL + 2.62, side * STAIRS_AT, 1.10, 0.265, Vector2(-1.0, 0.0), 0.9, RailStation.SIGN)


## UnderSkin.pierced for the end of a station: half of -1 stands for the opening of the tunnel, whose vault counts from the rails.
static func _pierced_end(skin: UnderSkin, foot: Vector3, left: Vector3, top: Callable, hint: Vector3, holes: Array, finish: Array) -> void:
	var doors := []
	var strips: Array[Vector2] = []
	var from := 0.0
	var sorted := holes.duplicate()
	sorted.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	for h: Array in sorted:
		if h[3] < 0.0:
			strips.append(Vector2(from, h[0] - h[1]))
			from = h[0] + h[1]
		else:
			doors.append(h)
	strips.append(Vector2(from, 2.0 * INSIDE))
	for s in strips:
		var here := []
		for d: Array in doors:
			if d[0] > s.x and d[0] < s.y:
				here.append([d[0] - s.x, d[1], d[2], d[3], d[4]])
		skin.pierced(foot + left * s.x, left, s.y - s.x, func(t: float) -> float: return top.call(t + s.x), hint, here, finish[0], finish[1])
	# Above the tunnel.
	for k in 12:
		var a := -RailCut.HALF * cos(PI * k / 12.0)
		var b := -RailCut.HALF * cos(PI * (k + 1) / 12.0)
		var low := Vector2(RailTunnel._arch(a) - LEVEL, RailTunnel._arch(b) - LEVEL)
		skin._upright(foot + left * INSIDE, left, a, b, low, Vector2(top.call(a + INSIDE), top.call(b + INSIDE)), hint, finish[0], finish[1])


# --- The gate at the foot of the stairs in the sidewalk ------------------------------------------

## Takes the gate of the open stairs out of what a chunk's file holds: what stops people there, and the dark box behind it. `shift`: from the city to the chunk.
static func open_gates(d: Dictionary, those: Array, shift: Vector3) -> void:
	var v: PackedVector3Array = d["v"]
	var index: PackedInt32Array = d["i"]
	var out := index.slice(0, int(d["ground"]) * 3)
	for k in range(int(d["ground"]) * 3, index.size(), 3):
		if not _behind(those, shift, v[index[k]], v[index[k + 1]], v[index[k + 2]], 0.01):
			out.append(index[k])
			out.append(index[k + 1])
			out.append(index[k + 2])
	d["i"] = out
	var hits: PackedVector3Array = d["hit"]
	var left := PackedVector3Array()
	for k in range(0, hits.size(), 3):
		if not _behind(those, shift, hits[k], hits[k + 1], hits[k + 2], -0.03):
			left.append(hits[k])
			left.append(hits[k + 1])
			left.append(hits[k + 2])
	d["hit"] = left


## The folding gates themselves, out of the list of what stands in a chunk.
static func without_gates(things: PackedFloat32Array, origin: Vector3, those: Array) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	var grille := ParisDetail.KINDS.find("metro_grille")
	for i in range(0, things.size(), ParisDetail.THING):
		var free := true
		if int(things[i]) == grille:
			var p := Vector3(things[i + 1], things[i + 2], things[i + 3]) + origin
			for door: RailLine.Door in those:
				free = free and p.distance_to(door.foot()) > door.half + 0.5
		if free:
			out.append_array(things.slice(i, i + ParisDetail.THING))
	return out


## Whether a triangle lies wholly behind the foot of the stairs, `more` metres further on.
static func _behind(those: Array, shift: Vector3, a: Vector3, b: Vector3, c: Vector3, more: float) -> bool:
	for door: RailLine.Door in those:
		var all_ := true
		var flat := true
		for q: Vector3 in [a, b, c]:
			var o := q - shift - door.top
			var u := o.x * door.down.x + o.z * door.down.z
			var z := o.x * door.down.z - o.z * door.down.x
			var y := q.y - door.floor
			all_ = all_ and u > door.end + (more if more < 0.0 else -0.005) and u < door.end + 2.2 and absf(z) < door.half + 0.12 and y > -0.15 and y < door.ceiling - door.floor + 0.1
			flat = flat and u < door.end + more
		if all_ and not (more > 0.0 and flat):
			return true
	return false
