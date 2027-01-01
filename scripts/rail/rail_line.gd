class_name RailLine
extends RefCounted
## A line that trains run on, with its timetable: what tools/paris/rails.py has worked out, and how to look things up in it. Nothing here moves or is drawn.
##
## A place on the line is how many metres it lies along its middle, from its first station's side. Its direction 0 runs that way, 1 the other.
##
## Some lines end in a ring that trains go around one way only (`ring`: behind Botzaris on line 7bis). It belongs to direction 0 from the fork to where it comes back there, and the line goes on behind that for a while, over
## its own points in the opposite order: such a place `s` is the place `mirror(s)`, too. There a train goes over from direction 0 to 1 at full speed (`ride` ends, and nobody turns round).
##
## Others part, and every second train goes to the other end (`fork`: line 7 behind Maison Blanche). The way there, the limb, has places of its own behind the end of the line (`limb`). It begins `TAIL` before the fork, on the tracks
## that both ways share, and there, where all of the train is still on them, a train goes over from one count to the other (`GOES_OVER`). `counted` gives places on both ways as one meets them on a trip from the first station.
## Line 10 has a tunnel for each direction between Mirabeau and Boulogne (`fork`, `eye`). Direction 0 stays on the line itself, and the way back is a limb as well, which comes back to the line at its other end. There everybody goes over
## from one count to the other, too. Places on the way back count from the first station along that way (`counted` with `back`), which is `longer` less than along the line once both are one again.
## A `ride` is a direction, and 2 more on the way to and from that other end. All rides of a line take the same time with what a train waits behind their ends, or two trains would meet on the tracks they share.

const CELL := 8.0                         ## `_first` has an entry for each so many metres.
const BESIDE := Vector2i(30, 90)          ## What rails.py measured around the ends of the stations: from here to there (m from the middle),
const RIMS: Array[float] = [-8.1, -6.0, -5.0, 5.0, 6.0, 8.1]          ## and beside the trenches: so far to the left of the line.
const DEEP := 3.3                         ## From the street down to the foot of the stairs (metro_entrances.py).
const GOES_OVER := 47.0                   ## See above (m before the fork). The same as in rails.py,
const TAIL := 120.0                       ## and this too.
const ASIDE := 6.0                        ## on the right of the line, along it, and on the left.

var name := ""
var points: PackedVector3Array            ## The middle between the two tracks, at the height of the rails.
var along: PackedFloat32Array             ## How far along each point lies (m).
var open_air: PackedVector2Array          ## From where to where one can see the trains, with the pieces of tunnel that one sees into.
var in_sight: PackedVector2Array          ## The same for a train in each of them: between two that lie closer together than it is long, it is seen in both at once (before the Quai de la Rapée).
var edge := 0.0                           ## Where the line comes from beyond the map under the open sky (line 13 at Malakoff), or 0.
var mouths: Array[Vector4]                ## Where the tunnels begin: how far along, 1 if the tunnel lies towards the end of the line or else -1, how far one sees in, height of the street.
var boards: PackedFloat32Array            ## Where metro.py has put a black board before each of them.
var dug: PackedVector3Array               ## What is dug out of the ground: from, to, half its width.
var trenches: PackedVector2Array          ## Where one of these cuttings has no other sign on the map: from, to (RailTrench).
var stations: PackedStringArray
var station_at: PackedFloat32Array        ## The middle of each station,
var station_open: PackedInt32Array        ## and 1 if it is one in the open air, 2 if it lies below ground and one gets in (UnderStation), 0 if it is shut.
var doors: Array[Door]                    ## The stairs in the sidewalks around the stations below ground.
var plans: PackedFloat32Array             ## The rooms and corridors of the stations below the ground (UnderStation.open),
var rooms: PackedStringArray              ## and what these rooms are called.
var stairs: Array[RailStairs] = []        ## Those in the sidewalk that the baked map lacks.
var side: float                           ## Where a train runs, seen in its direction: -1 on the right, 1 on the left.
var apart: float                          ## From the middle to that of a track (m).
var train_long: float
var cars := 5                             ## Of each of its trains.
var stay: float                           ## In each station (s).
var turn: float                           ## So long it stands in the loop behind each end of the line (s), where nobody sees it. The way there and back is part of `rides`.
var length: float                         ## As far as there are points,
var end: float                            ## and where its tunnel ends. Only a line with a ring has points behind that.
var ring := Vector2.ZERO                  ## Where the tracks part before the ring, and where they are back there: on the way around it is only the length of the ring from one to the other.
var fork := 0.0                           ## Where the tracks part for good, or 0 on most lines: up to here all trains share them.
var limb := Vector2.ZERO                  ## Where the way to the other end begins behind `end`, and how much further that is than the place before the fork that it begins at.
var eye := 0.0                            ## Where the tunnels of both directions come together again behind the fork, or 0 on all lines but one: then that limb is the way back,
var limb_end := 0.0                       ## and here on the limb is that same place.
var longer := 0.0                         ## So much further is the way there than the way back (m).
var wait := 0.0                           ## So long the trains that go there stand behind their end, instead of `turn`.
var rides: PackedFloat32Array             ## How long a train takes for each ride, from one loop to the other (s),
var whole: float                          ## and for the round trip.
var bound := ""                           ## What the signs name as the end of the line, if that is not its last station here: it goes on beyond the map, or around a ring (until one gets there),
var other := ""                           ## as the end behind the fork,
var origin := ""                          ## and as the end where the line begins.
var firsts: PackedInt32Array              ## The first station of each ride, where trains come in empty from their loop, or -1 if they come from beyond the map,
var lasts: PackedInt32Array               ## and the last one, where everybody gets out,
var last_but_one: PackedFloat32Array      ## and when the train leaves the one before that (s, INF without a last one).

var train := "mp73"                       ## The trains that run here: a model in assets/trains,
var kind: TrainKind                       ## and its sizes.
var middles := PackedFloat32Array()       ## Where its cars are, from the middle of the train towards its front (m),
var turned := PackedByteArray()           ## which of them run backwards,
var models := PackedInt32Array()          ## and which model each is (TrainKind.MOTOR...).
var shown: PackedInt32Array               ## What the blind of a train says on each ride: a place in Trains.ENDS, 0 also if none fits.
var half := RailStation.LONG              ## Half as long are the platforms of its stations (m; those in the open air go by RailStation.LONG),
var bays := RailStation.BAYS              ## in so many bays of RailStation.BAY.
var slots := 40                           ## So many of them share the round trip in the rush hour.
var on_tyres := true                      ## Or on steel wheels, and then there are rails to run on and nothing else.
var bars: Array[PackedFloat32Array]       ## The steel that lies along it: RailBed.bars_of.
var again: PackedVector3Array             ## Where the baked viaduct is wrong and RailDeck draws it anew: from, to, 1 for the ramp between two walls.
var posts: PackedVector3Array             ## The columns below it: how far along, and how high the street lies on the right and on the left.
var columns: PackedFloat32Array           ## How far along each pair of columns of the whole viaduct stands, or a pier in the place of one,
var stones: PackedFloat32Array            ## and which of these are piers of stone.
var hanging: PackedFloat32Array           ## The walls of houses that reach down into its tunnel: the two numbers of a chunk, the wall's own, and below which height nothing of it may be (ParisFacades.lift).
var over: PackedVector2Array              ## From where to where the baked map has another viaduct high above the line: it goes.

var _piers: PackedFloat32Array            ## See piers_of.
var _beside: PackedFloat32Array           ## See street_beside.
var _rims: Array[PackedFloat32Array]      ## See street_over: a row for every metre of a trench.
var _step: float
var _where: Array[PackedFloat32Array]     ## For each ride, where the middle of the train is after each _step (`counted`),
var _speed: Array[PackedFloat32Array]     ## and how fast it is.
var _stops: Array[PackedVector2Array]     ## Arrival and departure (s), in the order of `stations`.
var _left: PackedVector2Array             ## The way to the left at each point (xz).
var _first: PackedInt32Array
var _in_view: PackedVector3Array          ## Some places in the open air, 120 m apart.


## Stairs in the sidewalk that lead down to a gate (metro_entrances.py).
class Door:
	var station := 0
	var top := Vector3.ZERO               ## The middle of the first step.
	var down := Vector3.ZERO              ## The way down, level.
	var floor := 0.0                      ## The height of the corridor at their foot,
	var ceiling := 0.0
	var half := 0.0                       ## half its width,
	var end := 0.0                        ## and how far from the first step it ends at a wall (m),
	var gate := 0.0                       ## with an opening that is half as wide as this.

	## The middle of the opening, on the floor.
	func foot() -> Vector3:
		return Vector3(top.x + down.x * end, floor, top.z + down.z * end)


static func read_all() -> Array[RailLine]:
	var out: Array[RailLine] = []
	var d := ParisMap.read("rails.bin")
	for title: String in String(d.get("lines", "")).split(" ", false):
		out.append(RailLine.new(title, d[title]))
	return out


static func named(lines: Array[RailLine], title: String) -> RailLine:
	for line in lines:
		if line.name == title:
			return line
	return null


func _init(title: String, d: Dictionary) -> void:
	name = title
	points = d["x"]
	along = d["s"]
	open_air = d["open"]
	dug = d["dug"]
	var m: PackedFloat32Array = d["mouths"]
	for i in range(0, m.size(), 5):
		mouths.append(Vector4(m[i], m[i + 1], m[i + 2], m[i + 3]))
		boards.append(m[i + 4])
	if not open_air.is_empty() and not mouths.any(func(q: Vector4) -> bool: return q.y < 0.0 and q.x < open_air[0].y):
		edge = open_air[0].x
	_beside = d.get("beside", PackedFloat32Array())
	var rims: PackedFloat32Array = d.get("trench", PackedFloat32Array())
	var from := 0
	while from < rims.size():
		var count := int(rims[from + 1])
		trenches.append(Vector2(rims[from], rims[from] + count - 1.0))
		_rims.append(rims.slice(from + 2, from + 2 + count * RIMS.size()))
		from += 2 + count * RIMS.size()
	for m_ in mouths:
		# They end at a mouth, between two metres.
		for i in trenches.size():
			if absf(trenches[i].y - m_.x) < 1.01 and m_.y > 0.0:
				trenches[i].y = m_.x
	var rows: PackedFloat32Array = d.get("doors", PackedFloat32Array())
	for i in range(0, rows.size(), 10):
		var door := Door.new()
		door.station = int(rows[i])
		door.floor = rows[i + 5]
		door.top = Vector3(rows[i + 1], door.floor + DEEP, rows[i + 2])
		door.down = Vector3(rows[i + 3], 0.0, rows[i + 4])
		door.ceiling = rows[i + 6]
		door.half = rows[i + 7]
		door.end = rows[i + 8]
		door.gate = rows[i + 9]
		doors.append(door)
	stairs = RailStairs.read(d)
	plans = d.get("plans", PackedFloat32Array())
	rooms = String(d.get("rooms", "")).split(" ", false)
	stations = String(d["stops"]).split("\n")
	bound = d.get("bound", "")
	other = d.get("other", "")
	origin = d.get("origin", "")
	station_at = d["stop_at"]
	station_open = d["stop_open"]
	var shape: PackedFloat32Array = d["shape"]
	side = shape[0]
	apart = shape[1]
	train_long = shape[2]
	_step = shape[3]
	stay = shape[4]
	turn = shape[5]
	slots = int(shape[6])
	half = shape[7]
	bays = roundi(2.0 * half / RailStation.BAY)
	train = d["train"]
	kind = TrainKind.of(train)
	cars = kind.cars_in(train_long)
	for c in cars:
		middles.append(kind.middle_of(c, cars))
		turned.append(1 if kind.is_turned(c, cars) else 0)
		models.append(kind.model_of(c, cars))
	on_tyres = train.begins_with("mp")
	again = d["again"]
	posts = d["posts"]
	columns = d["columns"]
	stones = d["stones"]
	over = d["over"]
	hanging = d.get("hanging", hanging)
	_piers = d["piers"]
	_where = [d["there"], d["back"]]
	_speed = [d["there_speed"], d["back_speed"]]
	_stops = [d["there_stops"], d["back_stops"]]
	length = along[-1]
	end = length
	var around: PackedFloat32Array = d.get("ring", PackedFloat32Array())
	if not around.is_empty():
		ring = Vector2(around[0], around[1])
		end = ring.y
	var apart_at: PackedFloat32Array = d.get("limb", PackedFloat32Array())
	if not apart_at.is_empty():
		fork = apart_at[0]
		limb = Vector2(apart_at[1], apart_at[2])
		wait = apart_at[3]
		end = along[along.bsearch(limb.x - 1.0) - 1]
		if apart_at.size() > 4:
			eye = apart_at[4]
			limb_end = apart_at[5]
			longer = eye - limb_end + limb.y
		else:
			for key: String in ["there_2", "back_2"]:
				_where.append(d[key])
				_speed.append(d[key + "_speed"])
				_stops.append(d[key + "_stops"])
	for i in _where.size():
		rides.append((_where[i].size() - 1) * _step)
		var first := -1
		var to := -1
		var left := 0.0
		for k in stations.size():
			var n_ := k if i % 2 == 0 else stations.size() - 1 - k
			if stops_at(i, n_):
				first = n_ if first < 0 else first
				left = stop(i, to).y if to >= 0 else 0.0
				to = n_
		# Around a ring they come and go with everybody in them, and to an end beyond the map without a station of its own here.
		firsts.append(-1 if i == 1 and has_ring() or i == 3 and _is_beyond() or i % 2 == 0 and edge > 0.0 else first)
		lasts.append(-1 if i == 0 and has_ring() or i == 2 and _is_beyond() or i % 2 == 1 and edge > 0.0 else to)
		last_but_one.append(left if lasts[-1] >= 0 else INF)
		shown.append(maxi(Trains.ENDS.find(goes_to(i)), 0))
	whole = begin(1) + rides[1] + turn
	var n := points.size()
	_left.resize(n)
	for i in n:
		var way := Vector2.ZERO
		for k: int in [i - 1, i]:
			if k >= 0 and k + 1 < n and not (has_limb() and along[k] < limb.x - 1.0 and along[k + 1] > end + 1.0):
				way += Vector2(points[k + 1].x - points[k].x, points[k + 1].z - points[k].z).normalized()
		way = way.normalized()
		_left[i] = Vector2(way.y, -way.x)
	if has_ring():
		# Where the ring comes back to the fork it is one point of the tracks for both directions, or they would lie 0.2 m apart there.
		_left[along.bsearch(ring.y - 0.01)] = -_left[along.bsearch(ring.x - 0.01)]
	var at := 0
	for c in ceili(length / CELL) + 1:
		while at + 2 < n and along[at + 1] <= c * CELL:
			at += 1
		_first.append(at)
	for i in open_air.size():
		var all := open_air[i]
		for k in range(i - 1, -1, -1):
			if all.x - open_air[k].y < train_long + 20.0:
				all.x = open_air[k].x
		for k in range(i + 1, open_air.size()):
			if open_air[k].x - all.y < train_long + 20.0:
				all.y = open_air[k].y
		in_sight.append(all)
	for piece in open_air:
		var some := ceili((piece.y - piece.x) / 120.0)
		for k in some + 1:
			_in_view.append(self.at(lerpf(piece.x, piece.y, float(k) / some), 0.0))


## The point of a track `s` metres along: `off` metres to the left of the middle (seen in direction 0).
func at(s: float, off: float) -> Vector3:
	s = clampf(s, 0.0, length)
	if fork > 0.0 and s > end and s < limb.x:
		s = end if s < (end + limb.x) * 0.5 else limb.x      # there is nothing in between
	var i := _first[int(s / CELL)]
	while i + 2 < along.size() and along[i + 1] < s:
		i += 1
	var k := (s - along[i]) / maxf(along[i + 1] - along[i], 0.001)
	var p := points[i].lerp(points[i + 1], k)
	var l := _left[i].lerp(_left[i + 1], k).normalized() * off
	return Vector3(p.x + l.x, p.y, p.z + l.y)


## From one point of the line to the next between two places, in pieces no longer than `longest`.
func pieces(from: float, to: float, longest := INF) -> PackedVector2Array:
	var out := PackedVector2Array()
	for i in along.size() - 1:
		var a := maxf(along[i], from)
		var b := minf(along[i + 1], to)
		if b - a < 0.01 or has_limb() and a > end - 0.1 and b < limb.x + 0.1:
			continue
		var parts := 1 if longest == INF else ceili((b - a) / longest)
		for k in parts:
			out.append(Vector2(lerpf(a, b, float(k) / parts), lerpf(a, b, float(k + 1) / parts)))
	return out


## Half the width of the cutting at `s`, or 0 where there is none.
func dug_at(s: float) -> float:
	for d in dug:
		if s >= d.x and s <= d.y:
			return d.z
	return 0.0


## How high the street lies above the rails, `x` metres from the middle of a station in the open air towards one of its ends (`way`: 1 or -1). side: -1 on the right of the
## line, 0 below it, 1 on its left. The sheets of the map are not loaded yet when the stations are laid out.
func street_beside(station: int, way: float, side: int, x: float) -> float:
	var n := 0
	for i in station:
		n += int(station_open[i] == 1)
	var row := (n * 6 + (3 if way > 0.0 else 0) + side + 1) * (BESIDE.y - BESIDE.x + 1)
	var k := clampf(x - BESIDE.x, 0.0, BESIDE.y - BESIDE.x - 0.001)
	return lerpf(_beside[row + int(k)], _beside[row + int(k) + 1], k - int(k))


## The stone below a station: how far along from its middle, from where to where beside the line (m to the left), and how high the street lies there, counted from the rails.
func piers_of(station: int) -> Array[Vector4]:
	var out: Array[Vector4] = []
	for i in range(0, _piers.size(), 6):
		if int(_piers[i]) == station:
			out.append(Vector4(_piers[i + 1], _piers[i + 2], _piers[i + 3], _piers[i + 4]))
	return out


## How high the street lies beside a trench (in the game), `off` metres to the left of the line.
func street_over(s: float, off: float) -> float:
	var n := 0
	while n + 1 < trenches.size() and s > trenches[n].y:
		n += 1
	var row := _rims[n]
	var wide := RIMS.size()
	var k := clampf(s - trenches[n].x, 0.0, row.size() / wide - 1.001)
	var i := 0
	while i + 2 < wide and off > RIMS[i + 1]:
		i += 1
	var f := clampf((off - RIMS[i]) / (RIMS[i + 1] - RIMS[i]), 0.0, 1.0)
	var at_ := int(k) * wide + i
	return lerpf(lerpf(row[at_], row[at_ + 1], f), lerpf(row[at_ + wide], row[at_ + wide + 1], f), k - int(k))


## How far along the line the place next to p is, starting from a place that is not further away than some 60 m, and how far to the left of the middle p lies.
func beside(p: Vector3, s: float) -> Vector2:
	var off := 0.0
	for k in 4:
		var m := at(s, 0.0)
		var way := at(s + 1.0, 0.0) - at(s - 1.0, 0.0)
		way = Vector3(way.x, 0.0, way.z).normalized()
		off = (p - m).dot(Vector3(way.z, 0.0, -way.x))
		s = clampf(s + (p - m).dot(way), 0.0, length)
	return Vector2(s, off)


## How far to the left of the middle the trains of a direction run.
func track(direction: int) -> float:
	return side * apart * (1.0 if direction == 0 else -1.0)


## Where the middle of a train is `t` seconds after it has set out on a ride.
func where(ride: int, t: float) -> float:
	var w := _where[ride]
	var v := _speed[ride]
	var x := clampf(t / _step, 0.0, w.size() - 1.001)
	var i := int(x)
	var f := x - i
	# Smooth between two lines of the timetable: with its speed at both.
	var way := (1.0 if ride % 2 == 0 else -1.0) * _step
	var g := 1.0 - f
	var out := w[i] * (1.0 + 2.0 * f) * g * g + w[i + 1] * (3.0 - 2.0 * f) * f * f + (v[i] * g - v[i + 1] * f) * f * g * way
	if out < fork - GOES_OVER or ride < 2 and not (eye > 0.0 and ride == 1):
		return out
	return out + longer if eye > 0.0 and out > limb_end - limb.y + GOES_OVER else out + limb.y


func speed(ride: int, t: float) -> float:
	var v := _speed[ride]
	var x := clampf(t / _step, 0.0, v.size() - 1.001)
	return lerpf(v[int(x)], v[int(x) + 1], x - int(x))


func has_ring() -> bool:
	return ring.y > 0.0


## Whether its tracks part somewhere.
func has_limb() -> bool:
	return fork > 0.0


## Whether every second train goes to another end.
func parts() -> bool:
	return fork > 0.0 and eye == 0.0


## Whether that other end lies beyond the map, and all stations on the way there too.
func _is_beyond() -> bool:
	return station_at[-1] < limb.x


## Which way the train in a slot goes: 1 for the other end. In turns, whether all of the slots are in service, every second, or every fourth (the digits of the number are counted: at most two in a row go the same way).
func route_of(slot: int) -> int:
	if not parts():
		return 0
	var ones := 0
	while slot > 0:
		ones += slot & 1
		slot >>= 1
	return ones & 1


## When a train sets out on a ride, counted from when it set out from the first station (s).
func begin(ride: int) -> float:
	return 0.0 if ride % 2 == 0 else rides[ride - 1] + turn_after(ride - 1)


## So long a train stands in the loop after this ride (s).
func turn_after(ride: int) -> float:
	return wait if ride == 2 else (0.0 if ride == 0 and has_ring() else turn)


## The same place on the tracks before the ring, counted from the other side of it.
func mirror(s: float) -> float:
	return ring.x + ring.y - s


## The place on the line itself, for one behind the end of its ring, or for one at the beginning of its limb, where that is still the line before the fork. The same at the end of a limb that comes back to it.
func real(s: float) -> float:
	if s <= end:
		return s
	if has_ring():
		return mirror(s)
	if has_limb() and s < limb.x + TAIL:
		return s - limb.y
	return s + eye - limb_end if eye > 0.0 and s > limb_end else s


## How far from the beginning of the line a place on it is, by whichever way one gets there. On the limb that is not the same as `s`. back: by the way back, where each direction has its own.
func counted(s: float, back := false) -> float:
	if has_limb() and s > end + 1.0:
		return s - limb.y
	return s - longer if back and eye > 0.0 and s > eye - 0.01 else s


## The other way round: the place on the line, or on its limb behind the fork if one goes by that.
func placed(count: float, by_limb: bool) -> float:
	if not has_limb():
		return real(count)
	if not by_limb or count < fork + 0.5:
		return count
	return count + longer if eye > 0.0 and count > limb_end - limb.y - 0.01 else count + limb.y


## Whether a place lies on the way to the other end behind the fork, or on a way back of its own.
func on_limb(s: float) -> bool:
	return has_limb() and s > limb.x + TAIL and not (eye > 0.0 and s > limb_end)


## Whether both ways lead through a place.
func is_shared(s: float) -> bool:
	return not has_limb() or s < fork or eye > 0.0 and s > eye and s <= end or s > end and not on_limb(s)


## Whether a train on this ride stops at a station.
func stops_at(ride: int, station: int) -> bool:
	return _stops[ride][station].y > _stops[ride][station].x


## Whether any trains of a direction do. On a ring there is only one, and the other platform is out of use.
func serves(direction: int, station: int) -> bool:
	return stops_at(direction, station) or parts() and stops_at(direction + 2, station)


## A ride of this direction that stops at a station.
func ride_to(direction: int, station: int) -> int:
	return direction if stops_at(direction, station) or not parts() else direction + 2


## The end of the line that a ride leads to, as the signs name it.
func goes_to(ride: int) -> String:
	if ride % 2 == 1:
		return stations[0] if origin.is_empty() else origin
	if ride == 2:
		return stations[-1] if other.is_empty() else other
	return stations[-1] if bound.is_empty() else bound


## What the signs at a platform say about where its trains go: before a fork that is to both ends.
func towards(direction: int, station: int) -> String:
	if has_ring() and station >= stations.find(bound):
		return goes_to(1)
	if direction == 0 and parts():
		if not stops_at(0, station):
			return goes_to(2)
		if stops_at(2, station):
			return goes_to(0) + " / " + goes_to(2)
	return goes_to(direction)


## The next station of a train, or the one it stands in. -1 after the last.
func next_station(ride: int, t: float) -> int:
	var stops := _stops[ride]
	var n := stops.size()
	var lo := 0
	var hi := n
	while lo < hi:
		var m := (lo + hi) >> 1
		if stops[m if ride % 2 == 0 else n - 1 - m].y < t:
			lo = m + 1
		else:
			hi = m
	return -1 if lo == n else (lo if ride % 2 == 0 else n - 1 - lo)


## Whether a station is the last one of a direction: everybody gets out there, and the train goes around a loop to the other platform.
func is_last(direction: int, station: int) -> bool:
	return lasts[direction] == station or parts() and lasts[direction + 2] == station


## When a train arrives there and leaves again (s, as `t` above). Both are the same where it doesn't stop.
func stop(ride: int, station: int) -> Vector2:
	return _stops[ride][station]


## How far away its next place in the open air is, to some 60 m.
func distance_to(p: Vector3) -> float:
	var best := INF
	for q in _in_view:
		best = minf(best, p.distance_squared_to(q))
	return sqrt(best)


## Whether a place on the line lies in a station in the open air, or up to `more` beyond its ends (m).
func in_station(s: float, more := 1.5) -> bool:
	for i in station_at.size():
		if station_open[i] == 1 and absf(station_at[i] - s) < half + more:
			return true
	return false


func in_trench(s: float) -> bool:
	for t in trenches:
		if s > t.x and s < t.y:
			return true
	return false


## The piece in the open air that a train is in if its middle is at `s`, or -1. A train sticks out of a tunnel by half its length.
func open_at(s: float) -> int:
	var half := train_long * 0.5 + 2.0
	for i in open_air.size():
		if s > open_air[i].x - half and s < open_air[i].y + half:
			return i
	return -1


## Whether a place on the line has the sky above it, and no tunnel around it.
func is_open(s: float) -> bool:
	for i in open_air.size():
		if s > open_air[i].x and s < open_air[i].y:
			for m in mouths:
				if (s - m.x) * m.y > -2.0 and (s - m.x) * m.y < m.z + 5.0:
					return false
			return true
	return false
