class_name RailTunnel
extends Node3D
## What lies below the ground: the tunnels, the stations in them, and the ways down there from the street (UnderStation). All of it exists around the player only, in a train, on foot or in a car, and is
## built piece by piece on worker threads. One walks and drives on it too: each piece brings its floor and its walls for the physics.
##
## `below` says from where to where the tunnel is there now. Other trains than the player's run in it (Trains.BELOW), and at both ends of it hangs a black board that they come out of.
##
## The city goes on being drawn above, but the tunnel is closed all around: nothing of it is seen from in here. The first metres behind each mouth belong to the city's own mesh (RailCut.add_mouth). Where
## they end hangs a black board, so that nobody looks into nothing from outside. Behind it stands a wall for the physics. Both make way as soon as the tunnel is there: while the train of the player passes, and for whoever comes
## along the tracks on foot or in a car (_comes_to_mouth).

const PIECE := 38.0                       ## Of a tunnel (m).
const REACH := 170.0                      ## So far before and behind the middle of the train.
const STEP := 2.0
const BULBS := 14.0                       ## From one to the next, the same as in tunnel.gdshader.
const NEAR_MOUTH := 30.0                  ## So far behind a mouth the bulbs have their full light: nobody sees them from outside.
const FAR := RailStation.INSIDE
const COMES := 34.0                       ## Whoever is so close to the stairs of a station has it built (m),
const AT_ONCE := 7.0                      ## and here at the latest it must be there.
const LEAVES := 30.0                      ## It stays so much longer.
const SQUARE := 160.0                     ## The stations are looked up by squares of this size (m), however many lines there are.
const FROM_TRAIN := 110.0                 ## Whoever rides has its hall and its corridors this far before and behind the middle of a station: one looks into them from the train.
const LINKED := 45.0                      ## The station of another line at the end of a corridor is built after what is so far away (m).
const PARTING := 60.0                     ## Where the tracks part, for a ring or for good, one on foot sees the tunnel behind the fork only from this close (m). Until then a black board hangs there.
const APPROACH := 90.0                    ## Whoever is on the tracks so far before a mouth has the tunnel behind it built (m),
const ASIDE := 7.5                        ## and no further than that from the middle of the line.
const PATIENCE := 20.0                    ## It stays so much longer.
const SOON := 0.8                         ## What a car gets to in this time has to be there (s).
const DAWN := 7.0                         ## The daylight reaches so far into a corridor.
const ON_STAIRS := 0.7                    ## On the stairs in the street one is no further than that from a straight line between their ends (m).
const WALLS := Color(0.27, 0.245, 0.205)
const STEEL := Color(0.30, 0.295, 0.28)
const RUST := Color(0.10, 0.07, 0.055)
const BALLAST := Color(0.17, 0.15, 0.13)
const CABLE := Color(0.045, 0.045, 0.045)
const BROWN := Vector3(0.30, 0.205, 0.115)      ## The light on whoever is in a tunnel,
const WHITE := Vector3(0.62, 0.60, 0.53)        ## or in a station.

enum { WALL, STEEL_PART, STONES, BULB }      ## Parts of tunnel.gdshader.

var trains: Trains
var dark := 0.0                           ## 1 deep in a tunnel, 0 in the open.
var on_foot := true                       ## The player is, and not in a car.
var car: Vehicle                          ## The one that they drive. Not one that flies: it has no business down here.
var line: RailLine                        ## The one whose tunnel is there,
var s := 0.0                              ## where along it the player is,
var by := 0.0                             ## the same as `below` counts it (_count),
var below := Vector2.ZERO                 ## and from where to where it goes without a gap.
var on_limb := false                      ## On a line whose tracks part (RailLine.fork) the tunnel to the other end is there behind the fork, or the one of the way back, and not the one along the line itself.
var inside := false                       ## The player is down here, on foot or in a car,
var under: UnderStation.Layout            ## Near this station, whatever they go by.
var _pieces: Array[Piece]                 ## Of all lines. In play only the shorter lists are gone through:
var _of_line := {}                        ## those of each line, in their order along it,
var _close: Array[Piece]                  ## those that can be near the player (_choose),
var _there: Array[Piece]                  ## the ones that are built,
var _at_work: Array[Piece]                ## and those that a worker is busy with.
var _close_line: RailLine                 ## The line and the station that _close was put together for.
var _close_under: UnderStation.Layout
var _caps: Array[MeshInstance3D]
var _cap_at: Array[Vector2]               ## Line and place of each.
var _mouths: Array[Vector4]               ## The mouth that it hangs in,
var _gates: Array[StaticBody3D]           ## and the wall behind it.
var _before := {}                         ## Those that somebody in a square may come to.
var _cars := {}                           ## The cars that stand in a tunnel, with their lines: see _look_after_cars.
var _material: ShaderMaterial
var _skin: ShaderMaterial
var _signs: ShaderMaterial
var _boards: Array[MeshInstance3D]       ## At both ends of `below`.
var _was := 0.0
var _is := 0.0
var _clock := 0
var _solid_at := 0                        ## See give_way.
var _room := Vector2(-INF, INF)           ## No piece of the line outside of this is there: see _count.
var _on_line := false                     ## On the platforms or the tracks, not in the corridors.
var _beam := 0.0                          ## How bright the headlamps of the player's car shine in here.
var _tubes := -1.0                        ## How white the light is, see _tint.
var _near := {}                           ## The stations (UnderStation.Layout) that somebody in a square may be in or come to.


class Piece:
	var line: RailLine
	var from := 0.0
	var to := 0.0
	var station := -1
	var ways: UnderStation.Layout         ## Its corridors and its hall, and not a piece of the tunnel.
	var task := -1
	var mesh: ArrayMesh
	var skin: ArrayMesh                   ## The same for under.gdshader.
	var things: ArrayMesh
	var hits: PackedVector3Array
	var between: PackedVector3Array       ## The same of a wall between the two tracks,
	var gives_way: StaticBody3D           ## which is no obstacle while a train pushes somebody through it.
	var origin := Vector3.ZERO
	var node: Node3D
	var tube: MeshInstance3D              ## What tunnel.gdshader draws of it.


class Sheath:
	var base := 0.0                       ## Subtracted from every place along the line: with 13,000 m in them the joints of the tiles would tremble.
	var v := PackedVector3Array()
	var c := PackedColorArray()
	var uv := PackedVector2Array()
	var uv2 := PackedVector2Array()
	var i := PackedInt32Array()


func _init(of: Trains) -> void:
	trains = of
	name = "Tunnel"
	for n in trains.lines.size():
		var line := trains.lines[n]
		var from := 0.0
		for k in line.open_air.size() + 1:
			var to := line.open_air[k].x if k < line.open_air.size() else line.end
			for cut: float in [line.ring.x, line.fork, line.eye]:
				if cut > from and cut < to:
					_cut_up(line, from, cut)
					from = cut
			_cut_up(line, from, to)
			if k < line.open_air.size():
				from = line.open_air[k].y
		if line.has_limb():
			_cut_up(line, line.limb.x + RailLine.TAIL, line.limb_end if line.eye > 0.0 else line.length)
		for m in line.mouths:
			var front := line.at(m.x, 0.0)
			var far := APPROACH + PATIENCE + m.z
			for x in range(floori((front.x - far) / SQUARE), floori((front.x + far) / SQUARE) + 1):
				for z in range(floori((front.z - far) / SQUARE), floori((front.z + far) / SQUARE) + 1):
					if not _before.has(Vector2i(x, z)):
						_before[Vector2i(x, z)] = []
					_before[Vector2i(x, z)].append(_mouths.size())
			_mouths.append(m)
			_cap_at.append(Vector2(n, m.x + m.y * m.z))
		for layout: UnderStation.Layout in UnderStation.all(line):
			var p := Piece.new()
			p.line = line
			p.station = layout.station
			p.ways = layout
			p.from = line.station_at[layout.station]
			p.to = p.from
			_keep(p)
			var box := layout.box.grow(COMES + LEAVES)
			for x in range(floori(box.position.x / SQUARE), floori(box.end.x / SQUARE) + 1):
				for z in range(floori(box.position.z / SQUARE), floori(box.end.z / SQUARE) + 1):
					if not _near.has(Vector2i(x, z)):
						_near[Vector2i(x, z)] = []
					_near[Vector2i(x, z)].append(layout)


## From one end of a tunnel to the other, with the stations as pieces of their own.
func _cut_up(line: RailLine, from: float, to: float) -> void:
	var at := from
	for i in line.stations.size() + 1:
		var s := line.station_at[i] if i < line.stations.size() else INF
		if i < line.stations.size() and (line.station_open[i] == 1 or s < from or s > to):
			continue
		var end := minf(s - line.half, to)
		if end - at > 0.1:
			var parts := ceili((end - at) / PIECE)
			for k in parts:
				_add(line, lerpf(at, end, float(k) / parts), lerpf(at, end, float(k + 1) / parts), -1)
		if s == INF:
			return
		_add(line, maxf(s - line.half, from), minf(s + line.half, to), i)
		at = minf(s + line.half, to)


func _add(line: RailLine, from: float, to: float, station: int) -> void:
	var p := Piece.new()
	p.line = line
	p.from = from
	p.to = to
	p.station = station
	_keep(p)


func _keep(p: Piece) -> void:
	_pieces.append(p)
	if not _of_line.has(p.line):
		_of_line[p.line] = [] as Array[Piece]
	_of_line[p.line].append(p)


func _ready() -> void:
	_material = ShaderMaterial.new()
	_material.shader = load("res://shaders/tunnel.gdshader")
	_skin = ShaderMaterial.new()
	_skin.shader = load("res://shaders/under.gdshader")
	RailStation.warm_up()
	_signs = RailStation.material().duplicate()
	_signs.set_shader_parameter("night", 1.0)
	var black := StandardMaterial3D.new()
	black.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	black.albedo_color = Color(0.0015, 0.0014, 0.0012)
	black.cull_mode = BaseMaterial3D.CULL_DISABLED
	for i in _cap_at.size():
		var at := _cap_at[i]
		var line := trains.lines[int(at.x)]
		var mb := MeshBuilder.new()
		var way := line.at(at.y + 1.0, 0.0) - line.at(at.y - 1.0, 0.0)
		mb.add_quad(line.at(at.y, -FAR) + Vector3.UP * RailCut.FLOOR, line.at(at.y, FAR) + Vector3.UP * RailCut.FLOOR, line.at(at.y, FAR) + Vector3.UP * RailCut.CEILING,
				line.at(at.y, -FAR) + Vector3.UP * RailCut.CEILING, way.normalized(), Color.BLACK, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO)
		var cap := MeshInstance3D.new()
		cap.mesh = mb.commit(null, black)
		cap.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		cap.visibility_range_end = 900.0
		add_child(cap)
		_caps.append(cap)
		# Where the tunnel behind it isn't there nobody gets any further.
		var wall := BoxShape3D.new()
		wall.size = Vector3(2.0 * FAR + 0.6, RailCut.CEILING + 1.0, 0.4)
		var holds := CollisionShape3D.new()
		holds.shape = wall
		var gate := StaticBody3D.new()
		gate.collision_layer = Layers.WORLD
		gate.collision_mask = 0
		gate.add_child(holds)
		gate.position = line.at(at.y, 0.0) + Vector3.UP * (RailCut.FLOOR + wall.size.y * 0.5) + way.normalized() * _mouths[i].y * 0.2
		gate.rotation.y = atan2(way.x, way.z)
		add_child(gate)
		_gates.append(gate)
	for k in 2:
		var board := MeshInstance3D.new()
		var quad := QuadMesh.new()
		quad.size = Vector2(2.0 * FAR + 0.4, UnderStation.CROWN + 0.6)
		quad.center_offset = Vector3(0.0, quad.size.y * 0.5 - 0.3, 0.0)
		quad.material = black
		board.mesh = quad
		board.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		board.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		board.visible = false
		add_child(board)
		_boards.append(board)


func _exit_tree() -> void:
	for p in _at_work:
		WorkerThreadPool.wait_for_task_completion(p.task)
		p.task = -1
	_at_work.clear()


## After the trains have moved.
func step() -> void:
	_clock += 1
	var train := trains.ridden
	if train != null:
		line = train.line
		_count(train.s)
		under = _passed(line, s)
		inside = false
		dark = darkness(line, TrainRide.place_of(train, trains.ridden_car))
	elif not _find(trains.focus):
		if line != null:
			line = null
			under = null
			dark = 0.0
			below = Vector2.ZERO
			_put_away()
			_open_mouths()
			_look_after_cars()
			for board in _boards:
				board.visible = false
		return
	else:
		_count(s)
	_was = _is if absf(by - _is) < 5.0 else by
	_is = by
	_tint()
	if car != null and _on_line:
		if inside:
			_cars[car] = line
			car.tunnel_at = s
		if _clock % 5 == 0:
			_be_there(clampf(absf(_is - _was) * 60.0 * SOON, 6.0, PIECE))
	if _clock % 10 == 1:
		_put_away()
	for p in _there:
		if p.gives_way != null and p.node != null:
			p.gives_way.collision_layer = Layers.WORLD if _clock >= _solid_at else 0
	for p in _at_work:
		if WorkerThreadPool.is_task_completed(p.task):
			WorkerThreadPool.wait_for_task_completion(p.task)
			p.task = -1
			_at_work.erase(p)
			_show(p)
			break                         # one per tick
	if _clock % 10 == 1:
		_find_ends()
		_open_mouths()
		_look_after_cars()


## Works out `s` and `by` for a place on the line. Where a ring begins and ends, three tunnels meet, and its two are in each other's way: only one of them is there at a time. So the places go on behind the end of the ring, over the line
## before it (RailLine.mirror), for whoever comes from there, and `below` and the pieces around the player follow. On foot there is either the line before the fork or the ring.
## The same goes for a line that parts: the places on both ways count from its beginning (RailLine.counted), and only one of the ways is there (`on_limb`), the one that the player's train takes or that they came from.
func _count(at: float) -> void:
	by = line.counted(at)
	s = line.real(at)
	_room = Vector2(-INF, INF)
	if line.eye > 0.0:
		_count_eye()
		return
	if line.parts():
		if trains.ridden != null:
			on_limb = trains.ridden.route == 1
		elif s > line.fork:
			on_limb = line.on_limb(s)
		elif s < line.fork - PARTING:
			on_limb = false
			_room.y = line.fork
		return
	on_limb = false
	if not line.has_ring():
		return
	if trains.ridden != null:
		if trains.ridden.direction == 1 and s > line.ring.x - 2.0 * REACH:
			by = line.mirror(s)
	else:
		by = s
		if s < line.ring.x - PARTING:
			_room.y = line.ring.x
		elif s > line.ring.x + PARTING and s < line.end - PARTING:
			_room = Vector2(line.ring.x, line.end)


## The same where each direction has a tunnel of its own for a while (RailLine.eye). Behind that, places count differently for who comes along the one or the other.
func _count_eye() -> void:
	var was := on_limb
	if trains.ridden != null:
		on_limb = trains.ridden.direction == 1
	elif not line.is_shared(s):
		on_limb = line.on_limb(s)
	elif s < line.fork - PARTING:
		on_limb = false
		_room.y = line.fork
	elif s > line.eye + PARTING:
		on_limb = false
		_room.x = line.eye
	by = line.counted(s, on_limb)
	if on_limb != was:
		for p in _there:
			if p.line == line and p.node != null and p.tube != null:
				p.tube.set_instance_shader_parameter("base", _base(p) + _shift(p))


## From a place along the line to the one that `by` and `below` count, for a piece of tunnel (m).
func _shift(p: Piece) -> float:
	var middle := (p.from + p.to) * 0.5
	return p.line.counted(middle, on_limb) - middle


## Whether the tunnel is there at a station.
func has(on: RailLine, station: int) -> bool:
	if on != line:
		return false
	var at := on.counted(on.station_at[station], on_limb)
	if not on.is_shared(on.station_at[station]) and on.on_limb(on.station_at[station]) != on_limb:
		return false
	return below.x < at and below.y > at or on.has_ring() and at < on.ring.x and below.x < on.mirror(at) and below.y > on.mirror(at)


## From where to where the tunnel is there for a train whose middle is at `at`, as its line counts the places there: on the limb, or on the other side of a ring. y < x if none of it is.
func below_for(at: float) -> Vector2:
	if line.eye > 0.0:
		return _below_eye(at)
	if line.parts():
		var there := at > line.end + 1.0
		var out := below
		if there != on_limb:
			out.y = minf(out.y, line.fork)      # it goes the other way
		return out + Vector2.ONE * line.limb.y if there else out
	var half := 0.5 * line.train_long
	if line.has_ring() and (at < below.x - half or at > below.y + half):
		return _mirrored(at)
	return below


## The same where each direction has a tunnel of its own for a while. A train on the other way is there as far as both are one, at the end that it is nearer to.
func _below_eye(at: float) -> Vector2:
	var there := at > line.end + 1.0
	var far := at > (0.5 * (line.limb.x + RailLine.TAIL + line.limb_end) if there else 0.5 * (line.fork + line.eye))
	if there and on_limb:
		return below + Vector2.ONE * line.limb.y
	# As places on the line itself:
	var out := below + Vector2.ONE * line.longer if on_limb and far else below
	if there or on_limb:
		out = Vector2(maxf(out.x, line.eye), out.y) if far else Vector2(out.x, minf(out.y, line.fork))
	return out + Vector2.ONE * (line.limb_end - line.eye if far else line.limb.y) if there else out


## The same for a train that comes from the other side of the ring.
func _mirrored(at: float) -> Vector2:
	var out := Vector2(line.mirror(below.y), line.mirror(below.x))
	return Vector2(maxf(out.x, line.end), out.y) if at > line.end else Vector2(out.x, minf(out.y, line.ring.x))


## Whether the player is below the ground, on foot or in a train: what the street above is called doesn't matter there.
func is_below() -> bool:
	return inside or line != null and trains.ridden != null and not line.is_open(s)


## The station they are in, or "" between two.
func station_here() -> String:
	if inside and not _on_line and under != null:
		return line.stations[under.station]
	if line != null:
		for i in line.station_at.size():
			if absf(line.station_at[i] - s) < line.half + 0.3:
				return line.stations[i]
	return ""


## Whether somebody who wasn't there a moment ago is below the ground now. Whoever has just left a train is on the platform before our next tick, and until 2027-01-01 the game put them back in the street if that lay deep enough.
func finds(p: Vector3) -> bool:
	_find(p)
	return inside


## Where the player is, on foot or in a car: `inside`, or near the stairs of a station that is open or before the mouth of a tunnel (then `line` is set too). False if there is nothing of ours anywhere near.
func _find(p: Vector3) -> bool:
	var was := inside
	inside = false
	if not on_foot and car == null:
		return false
	# On the platforms and the tracks: on from where they were.
	if was and _on_line:
		var from := s
		if on_limb and s < line.fork and s > line.fork - PARTING - 10.0:
			from += line.limb.y           # beside the tracks that lead that way
		elif on_limb and line.eye > 0.0 and s > line.eye and s < line.eye + PARTING + 10.0:
			from += line.limb_end - line.eye
		var at := line.beside(p, from)
		if line.has_ring() and at.x > line.end:               # all around the ring
			at = Vector2(line.mirror(at.x), -at.y)
		if _is_in(line, at, p, _high()):
			var jumped := absf(at.x - from) > 5.0
			inside = true
			s = at.x
			dark = darkness(line, s)
			if not on_foot:
				under = _passed(line, s)
			elif under == null or absf(line.station_at[under.station] - s) > 200.0:
				under = _nearest(line, s)
			if jumped:
				_be_there()
			return true
	_on_line = false
	var those: Array = _near.get(Vector2i(floori(p.x / SQUARE), floori(p.z / SQUARE)), [])
	# Where the stations of two lines meet, the one they are in counts, and of two they are in the one they have been in.
	if under != null and not those.is_empty() and _is_inside(under, p):
		return true
	for layout: UnderStation.Layout in those:
		if layout != under and _is_inside(layout, p):
			return true
	if _comes_to_mouth(p):
		return true
	if those.is_empty() or not on_foot:
		return false
	# Outside, the one with the nearest stairs, and with a little patience for the one that is there already.
	var next: UnderStation.Layout = null
	var best := COMES
	for layout: UnderStation.Layout in those:
		var near := INF
		for d in layout.doors:
			near = minf(near, d.top.distance_to(p))
		if layout == under:
			near -= 5.0 if near < COMES else LEAVES
		if near < best:
			best = near
			next = layout
	if next == null:
		return false
	line = next.line
	under = next
	s = line.station_at[next.station]
	dark = 0.0
	if best < AT_ONCE and p.y < next.doors[0].top.y + 1.0:
		_be_there()
	return true


## Whether they are on the tracks before the mouth of a tunnel, or already in it. Then all is set as it is there. What lies under the open sky and in the mouths is the city's.
func _comes_to_mouth(p: Vector3) -> bool:
	for i: int in _before.get(Vector2i(floori(p.x / SQUARE), floori(p.z / SQUARE)), []):
		var l := trains.lines[int(_cap_at[i].x)]
		var m := _mouths[i]
		var more := 1.0 if l == line else 0.0
		var at := l.beside(p, m.x)
		var before := (m.x - at.x) * m.y
		if before > APPROACH + PATIENCE * more or before < -m.z - 3.0 or absf(at.y) > ASIDE + 2.0 * more:
			continue
		var y := p.y - l.at(at.x, 0.0).y
		if y < -1.5 or y > 3.5 + more:
			continue
		line = l
		s = at.x
		_on_line = true
		inside = _is_in(l, at, p, _high())
		dark = darkness(l, s)
		under = _passed(l, s)
		_be_there()
		return true
	return false


## Whether the player is in this station, on its platforms or in its corridors. Then all is set as it is there.
func _is_inside(layout: UnderStation.Layout, p: Vector3) -> bool:
	var l := layout.line
	var middle := l.station_at[layout.station]
	var at := l.beside(p, middle) if absf(p.x - layout.middle.x) < 60.0 and absf(p.z - layout.middle.z) < 60.0 else Vector2(INF, 0.0)
	if at.x != INF and _is_in(l, at, p, _high()):
		_on_line = true
		s = at.x
		dark = darkness(l, s)
	elif layout.holds(p):
		s = middle
		var away := INF
		var doors := layout.doors.duplicate()
		for other in layout.linked:
			doors.append_array(other.doors)
		for d: RailLine.Door in doors:
			# From the stairs themselves, not from their foot: where a corridor turns back beside them or passes below, the light changed from one step to the next.
			var off := p - d.foot()
			var on := Vector2(off.dot(d.down), off.y)
			var aside := maxf(absf(off.x * d.down.z - off.z * d.down.x) - d.half, 0.0)
			var near := Geometry2D.get_closest_point_to_segment(on, Vector2.ZERO, Vector2(-d.end, d.top.y - d.floor)).distance_to(on)
			away = minf(away, Vector2(maxf(near - ON_STAIRS, 0.0), aside).length())
		# Where the platforms lie right behind the stairs, it has to be as dark as on them by then.
		dark = minf(away / minf(DAWN, away + _to_platform(l, middle, at, p) + 0.01), 1.0)
	else:
		return false
	inside = true
	line = l
	under = layout
	_be_there()
	return true


## How far it is to the platforms of a station from somewhere in its corridors.
static func _to_platform(l: RailLine, middle: float, at: Vector2, p: Vector3) -> float:
	if at.x == INF:
		return INF
	var y := p.y - l.at(middle, 0.0).y
	return Vector3(maxf(absf(at.x - middle) - l.half - 0.3, 0.0), maxf(y - 3.2, maxf(-1.0 - y, 0.0)), maxf(absf(at.y) - FAR - 0.2, 0.0)).length()


## How high above the rails the player can be in a tunnel (m). On foot no higher, because the corridors pass above. Cars don't get into those, but they do get off the ground.
func _high() -> float:
	return 3.2 if on_foot else UnderStation.CROWN


## Whether a place lies in the tube of the line, where that is a tunnel.
static func _is_in(l: RailLine, at: Vector2, p: Vector3, high := 3.2) -> bool:
	var y := p.y - l.at(at.x, 0.0).y
	if y < -1.0 or y > high or absf(at.y) > FAR + 0.2:
		return false
	for i in l.station_at.size():
		if absf(at.x - l.station_at[i]) < l.half + 0.3:
			return l.station_open[i] == 2
	return absf(at.y) < RailCut.half_at(l, at.x) + 0.2 and darkness(l, at.x) > 0.0


func _nearest(l: RailLine, at: float) -> UnderStation.Layout:
	var best: UnderStation.Layout = null
	for layout: UnderStation.Layout in UnderStation.all(l):
		if best == null or absf(l.station_at[layout.station] - at) < absf(l.station_at[best.station] - at):
			best = layout
	return best


## The station that a train at `at` stands in, or comes to, or leaves.
func _passed(l: RailLine, at: float) -> UnderStation.Layout:
	var layout := _nearest(l, at)
	return layout if layout != null and absf(l.station_at[layout.station] - at) < FROM_TRAIN else null


## The light that falls on people and trains: brown in a tunnel, white in a station.
func _tint() -> void:
	var white := 1.0
	if trains.ridden != null or _on_line:
		white = 0.0
		for i in line.station_at.size():
			if line.station_open[i] != 1:
				white = maxf(white, 1.0 - smoothstep(line.half - 4.0, line.half + 14.0, absf(line.station_at[i] - s)))
	if absf(white - _tubes) > 0.004:
		_tubes = white
		RenderingServer.global_shader_parameter_set("city_tunnel", BROWN.lerp(WHITE, white))


## The piece that somebody stands on may not be missing, nor what lies so close before and behind it (m).
func _be_there(around := 6.0) -> void:
	_count(s)
	_choose()
	var missing := false
	for p in _close:
		if p.line == line and p.node == null and (on_foot and p.ways == under if p.ways != null else _on_line and _is_ours(p) and s > p.from - around and s < p.to + around):
			_finish(p)
			missing = true
	if missing:
		_find_ends()
		_open_mouths()


## Takes away the boards before the tunnels that are there, with the walls behind them: for a train those that it passes, and for everybody else those that have a piece of tunnel behind them by now.
func _open_mouths() -> void:
	for i in _caps.size():
		var at := _cap_at[i].y
		var open := line != null and trains.lines[int(_cap_at[i].x)] == line
		if open and trains.ridden != null:
			open = absf(at - s) <= 60.0
		elif open:
			at = line.counted(at, on_limb)
			open = at > below.x + 1.0 and at < below.y - 1.0
		if _caps[i].visible == open:
			_caps[i].visible = not open
			_gates[i].collision_layer = 0 if open else Layers.WORLD


## A car that somebody has left in a tunnel has no floor below it once they are gone. So it is put away with the tunnel, and stands there again when somebody comes back.
func _look_after_cars() -> void:
	for one: Variant in _cars.keys():
		if not is_instance_valid(one) or not one.is_inside_tree():
			_cars.erase(one)
			continue
		var v: Vehicle = one
		if v == car:
			continue
		var l: RailLine = _cars[v]
		var at := l.beside(v.global_position, maxf(v.tunnel_at, 0.0))
		var y := v.global_position.y - l.at(at.x, 0.0).y
		if v.tunnel_at < 0.0 or absf(at.y) > FAR + 1.0 or y < -2.0 or y > UnderStation.CROWN or l.is_open(at.x):      # in the pool, or somewhere else by now
			_store(v, false)
			_cars.erase(v)
			continue
		v.tunnel_at = at.x
		_store(v, not (_holds(l, at.x - v.half_extents.z) and _holds(l, at.x) and _holds(l, at.x + v.half_extents.z)))


static func _store(v: Vehicle, away: bool) -> void:
	if v.stored == away:
		return
	v.stored = away
	v.visible = not away
	v.process_mode = Node.PROCESS_MODE_DISABLED if away else Node.PROCESS_MODE_INHERIT
	if not away:
		v.reset_physics_interpolation()


## Whether there is a floor at a place on a line.
func _holds(l: RailLine, at: float) -> bool:
	for room in l.open_air:
		if at > room.x - 0.01 and at < room.y + 0.01:
			return true
	for p in _there:
		if p.line == l and p.ways == null and p.node != null and at > p.from - 0.01 and at < p.to + 0.01:
			return true
	return false


func _finish(p: Piece) -> void:
	if p.task >= 0:
		WorkerThreadPool.wait_for_task_completion(p.task)
		p.task = -1
		_at_work.erase(p)
	else:
		_build(p)
	_show(p)


## Which pieces can be near the player now: those of the line, and of the stations that one gets to on foot from this one.
func _choose() -> void:
	if _close_line == line and _close_under == under:
		return
	_close_line = line
	_close_under = under
	_close.clear()
	if line == null:
		return
	_close.assign(_of_line[line])
	if under != null:
		for other in under.linked:
			for p: Piece in _of_line[other.line]:
				if p.station == other.station:
					_close.append(p)
		# And their corridors, where a third line comes into the same hall: its door was a black hole.
		for other in under.beyond():
			for p: Piece in _of_line[other.line]:
				if p.ways == other:
					_close.append(p)


## How far away a piece is from the player, along the line.
func _off(p: Piece) -> float:
	# From a train or a car one sees the tunnel ahead first.
	var there := absf(line.station_at[under.station] - s) if under != null and not (on_foot and trains.ridden == null) else 0.0
	if p.ways != null and p.ways == under:
		return there
	# One looks through a corridor into the station of another line, and down its stairs.
	if under != null and p.station >= 0 and p.line != line:
		for other in under.linked:
			if p.line == other.line and p.station == other.station:
				return there + LINKED
		if p.ways != null and p.ways in under.beyond():
			return there + LINKED * 2.0
	if p.line != line or p.ways != null or not _is_ours(p):
		return INF
	var off := maxf(maxf(line.counted(p.from, on_limb) - by, by - line.counted(p.to, on_limb)), 0.0)
	return minf(off, maxf(maxf(line.mirror(p.to) - by, by - line.mirror(p.from)), 0.0)) if _is_shared(p) else off


## Whether a piece of this line belongs to the tunnels that may be there now, where three of them meet.
func _is_ours(p: Piece) -> bool:
	var middle := (p.from + p.to) * 0.5
	if not line.is_shared(middle) and line.on_limb(middle) != on_limb:
		return false
	return p.to > _room.x + 0.1 and line.counted(p.from) < _room.y - 0.1


## Whether trains come through a piece from both ends of a ring.
static func _is_shared(p: Piece) -> bool:
	return p.line.has_ring() and p.to < p.line.ring.x + 0.1


## Drops the pieces that are too far away, and has the others built, the nearest first.
func _put_away() -> void:
	_choose()
	for k in range(_there.size() - 1, -1, -1):
		var p := _there[k]
		if p.node != null and _off(p) > REACH + 20.0:
			p.node.queue_free()
			p.node = null
		if p.node == null:
			_there.remove_at(k)
	var best: Piece = null
	var near := REACH
	for p in _close:
		if p.node == null and p.task < 0:
			var off := _off(p)
			if off < near:
				near = off
				best = p
	if best != null:
		_at_work.append(best)
		best.task = WorkerThreadPool.add_task(_build.bind(best), false, "tunnel")


## Finds out how far the tunnel goes now, and hangs a board before each end of it that lies in the dark.
func _find_ends() -> void:
	below = Vector2(by, by)
	var there := false
	var more := true
	while more:
		more = false
		for p in _there:
			if p.line != line or p.ways != null or p.node == null or not _is_ours(p):
				continue
			for k in 2 if _is_shared(p) else 1:
				var from := line.counted(p.from, on_limb) if k == 0 else line.mirror(p.to)
				var to := line.counted(p.to, on_limb) if k == 0 else line.mirror(p.from)
				there = there or from < below.y + 0.1 and to > below.x - 0.1
				more = _join(from, to) or more
		# Under the open sky and in the mouths there is a way at all times.
		if trains.ridden == null:
			for room in line.open_air:
				more = _join(line.counted(room.x, on_limb), line.counted(room.y, on_limb)) or more
	for k in 2:
		var at := below.x if k == 0 else below.y
		var goes_on := at > 0.5 and (at < line.counted(line.length if on_limb and line.eye == 0.0 else line.end, on_limb) - 0.5 or line.has_ring())
		at = line.placed(at, on_limb)
		_boards[k].visible = there and goes_on and line.open_at(at) < 0
		if _boards[k].visible:
			_boards[k].global_position = line.at(at, 0.0)
			var way := line.at(at + 1.0, 0.0) - line.at(at - 1.0, 0.0)
			_boards[k].rotation = Vector3(0.0, atan2(way.x, way.z), 0.0)


## Adds a stretch to `below` if it touches that. False if nothing has changed.
func _join(from: float, to: float) -> bool:
	if from > below.y + 0.1 or to < below.x - 0.1 or from > below.x - 0.01 and to < below.y + 0.01:
		return false
	below = Vector2(minf(below.x, from), maxf(below.y, to))
	return true


## All pieces around a place at once, for somebody who has jumped there.
func build_now(on: RailLine, at: float) -> void:
	line = on
	_count(at)
	under = _nearest(on, s) if trains.ridden == null else _passed(on, s)
	_choose()
	for p in _close:
		if _off(p) <= REACH and p.node == null:
			_finish(p)
	_find_ends()
	_open_mouths()


static func _base(p: Piece) -> float:
	return floorf(p.from / (2.0 * BULBS)) * 2.0 * BULBS


func _show(p: Piece) -> void:
	p.node = Node3D.new()
	_there.append(p)
	add_child(p.node)
	p.node.position = p.origin
	for mesh: ArrayMesh in [p.mesh, p.skin, p.things]:
		if mesh == null:
			continue
		var mi := MeshInstance3D.new()
		mi.mesh = mesh
		mi.material_override = _material if mesh == p.mesh else (_skin if mesh == p.skin else _signs)
		if mesh == p.mesh:
			p.tube = mi
			mi.set_instance_shader_parameter("base", _base(p) + _shift(p))
			mi.set_instance_shader_parameter("shared", 1.0 if _is_shared(p) else 0.0)
		# No sun gets in, whatever the city above looks like from below.
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED if mesh != p.things else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		p.node.add_child(mi)
	if not p.hits.is_empty():
		_add_solid(p, p.hits)
	p.gives_way = _add_solid(p, p.between) if not p.between.is_empty() else null
	p.hits = PackedVector3Array()
	p.between = PackedVector3Array()
	p.mesh = null
	p.skin = null
	p.things = null


func _add_solid(p: Piece, faces: PackedVector3Array) -> StaticBody3D:
	var shape := ConcavePolygonShape3D.new()
	shape.set_faces(faces)
	var holds := CollisionShape3D.new()
	holds.shape = shape
	var body := StaticBody3D.new()
	body.collision_layer = Layers.WORLD
	body.collision_mask = 0
	body.add_child(holds)
	p.node.add_child(body)
	return body


## A train pushes the player towards the middle of the tracks: the wall that stands there in some stations is no obstacle for the next second, or they are caught between the two. Whoever stands in it afterwards walks out.
func give_way() -> void:
	_solid_at = _clock + 60


## Whether somebody stands in the wall between the two tracks while it gives way. They have to be out of it before it is solid again.
func is_in_wall(p: Vector3) -> bool:
	if _clock >= _solid_at or line == null:
		return false
	for q in _there:
		if q.gives_way != null and q.line == line:
			var at := line.beside(p, line.station_at[q.station])
			if absf(at.x - line.station_at[q.station]) < line.half + 0.3 and absf(at.y) < UnderStation.BETWEEN + 0.34:
				return true
	return false


func _process(_delta: float) -> void:
	if line == null:
		return
	var train := trains.ridden
	if train != null:
		var back := line.has_ring() and by > line.end - REACH
		_material.set_shader_parameter("train", Vector3(lerpf(_was, _is, Engine.get_physics_interpolation_fraction()), line.track(0 if back else train.direction), 1.0))
		_material.set_shader_parameter("back", line.mirror(0.0) if back else 0.0)
		_material.set_shader_parameter("half_long", 0.5 * line.train_long)
		return
	# The windows of the train that is nearest to whoever stands there.
	for other in trains.awake:
		if other.piece == Trains.BELOW and other.in_service and (train == null or other.distance < train.distance):
			train = other
	if train != null:
		_material.set_shader_parameter("train", Vector3(line.counted(line.real(train.s), on_limb), line.track(train.direction) * (1.0 if train.s <= line.end or line.has_limb() else -1.0), 1.0))
		_material.set_shader_parameter("back", 0.0)
		_material.set_shader_parameter("half_long", 0.5 * line.train_long)


## The headlamps of the player's car, which are `apart` from the middle of it (m), with their light `bright`: 0 if they are off. Their place is between both.
func shine(from: Transform3D, apart: float, bright: float) -> void:
	if bright == 0.0 and _beam == 0.0:
		return
	_beam = bright
	var way := -from.basis.z.normalized()
	for m: ShaderMaterial in [_material, _skin]:
		m.set_shader_parameter("beam_from", Vector4(from.origin.x, from.origin.y, from.origin.z, bright))
		m.set_shader_parameter("beam_way", Vector4(way.x, way.y, way.z, apart))


## How far a place on the line is in a tunnel: 0 in the open, 1 from where the mouths end.
static func darkness(line: RailLine, s: float) -> float:
	if s < line.edge:
		return smoothstep(0.0, 22.0, line.edge - s)
	for room in line.open_air:
		if s > room.x and s < room.y:
			for m in line.mouths:
				var deep := (s - m.x) * m.y
				if deep > 0.0 and deep <= m.z + 0.5:
					return smoothstep(0.0, m.z, deep)
			return 0.0
	return 1.0


# --- Built on a worker thread --------------------------------------------------------------------

func _build(p: Piece) -> void:
	if p.ways != null or p.station >= 0:
		_build_station(p)
		return
	var skin := Sheath.new()
	skin.base = _base(p)
	var origin := p.line.at(p.from, 0.0)
	p.origin = origin
	var steps := PackedFloat32Array()
	var n := maxi(ceili((p.to - p.from) / STEP), 1)
	for k in n + 1:
		steps.append(lerpf(p.from, p.to, float(k) / n))
	var outline := PackedVector2Array([Vector2(-RailCut.HALF, RailBed.TOP)])
	for k in 13:
		var angle := PI * (1.0 - k / 12.0)
		outline.append(Vector2(RailCut.HALF * cos(angle), RailCut.SPRING + RailCut.RISE * sin(angle)))
	outline.append(Vector2(RailCut.HALF, RailBed.TOP))
	# Somebody may walk in there.
	for a in range(0, n, 4):
		var b := mini(a + 4, n)
		for k in outline.size():
			var q := outline[k]
			var r := outline[(k + 1) % outline.size()]
			var c := [p.line.at(steps[a], q.x) - origin + Vector3.UP * q.y, p.line.at(steps[b], q.x) - origin + Vector3.UP * q.y, p.line.at(steps[b], r.x) - origin + Vector3.UP * r.y,
				p.line.at(steps[a], r.x) - origin + Vector3.UP * r.y]
			UnderSkin.solid(p.hits, c[0], c[1], c[2], c[3], (p.line.at((steps[a] + steps[b]) * 0.5, 0.0) - origin + Vector3.UP * 1.8) - (c[0] + c[2]) * 0.5)
	for k in outline.size() - 1:
		_run(skin, p.line, origin, steps, outline[k], outline[k + 1], WALLS, WALL)
	for side: float in [-1.0, 1.0]:
		for y: float in [1.55, 1.70, 1.85, 3.05]:
			_bar(skin, p.line, origin, steps, side * (RailCut.HALF - 0.09), side * (RailCut.HALF - 0.03), y, y + 0.05, CABLE, STEEL_PART)
	for k in range(ceili(p.from / BULBS), floori(p.to / BULBS) + 1):
		var side := 1.0 if posmod(k, 2) == 1 else -1.0
		_bar(skin, p.line, origin, PackedFloat32Array([k * BULBS - 0.16, k * BULBS + 0.16]), side * (RailCut.HALF - 0.20), side * (RailCut.HALF - 0.05), 2.50, 2.62, Color.WHITE, BULB)
		for end: float in [-1.0, 1.0]:
			_wall(skin, PackedVector3Array(), p.line, origin, k * BULBS + end * 0.16, end, side * (RailCut.HALF - 0.20), side * (RailCut.HALF - 0.05), Vector2.ONE * 2.50, Vector2.ONE * 2.62, Color.WHITE, BULB)
	for m in p.line.mouths:
		for end: float in [p.from, p.to]:
			if absf(m.x + m.y * m.z - end) < 0.1:
				# The first metres are wider where platforms reach into them.
				_front(skin, p.hits, p.line, origin, end, -m.y, outline, RailCut.FLOOR, func(_z: float) -> float: return 4.6, WALLS, WALL)
	# Behind the last stations the tunnel ends at a wall. Until 2027-01-01 one could walk out of it there, into nothing.
	if p.from < 0.1 and p.line.edge <= 0.0:
		_end(skin, p.hits, p.line, origin, p.from, 1.0, outline)
	if p.to > p.line.end - 0.1 and p.to < p.line.end + 0.1 and not p.line.has_ring() or p.to > p.line.length - 0.1 and p.line.parts():
		_end(skin, p.hits, p.line, origin, p.to, -1.0, outline)
	_run(skin, p.line, origin, steps, Vector2(RailCut.HALF, RailBed.TOP), Vector2(-RailCut.HALF, RailBed.TOP), BALLAST, STONES)
	for bar in p.line.bars:
		_bar(skin, p.line, origin, steps, bar[0], bar[1], bar[2], bar[3], RUST if bar[4] > 0.0 else STEEL, STEEL_PART)
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = skin.v
	arrays[Mesh.ARRAY_COLOR] = skin.c
	arrays[Mesh.ARRAY_TEX_UV] = skin.uv
	arrays[Mesh.ARRAY_TEX_UV2] = skin.uv2
	arrays[Mesh.ARRAY_INDEX] = skin.i
	p.mesh = ArrayMesh.new()
	p.mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)


func _build_station(p: Piece) -> void:
	var skin := UnderSkin.new()
	var things := MeshBuilder.new()
	if p.ways != null:
		p.origin = p.ways.middle
		UnderStation.draw_ways(p.ways, p.origin, skin, things)
	else:
		p.origin = p.line.at(p.from, 0.0)
		UnderStation.draw_platforms(p.line, p.station, p.origin, skin, things)
		p.between = UnderStation.draw_between(p.line, p.station, p.origin, skin)
	p.skin = skin.commit()
	p.things = things.commit()
	p.hits = skin.hits


## The wall at the end of a tunnel. One sees it from where `way` points.
func _end(skin: Sheath, hits: PackedVector3Array, line: RailLine, origin: Vector3, s: float, way: float, tube: PackedVector2Array) -> void:
	for k in range(1, tube.size() - 2):
		_wall(skin, hits, line, origin, s, way, tube[k].x, tube[k + 1].x, Vector2.ONE * RailBed.TOP, Vector2(tube[k].y, tube[k + 1].y), WALLS, WALL)


## A wall across the line with the opening of the tunnel in it.
func _front(skin: Sheath, hits: PackedVector3Array, line: RailLine, origin: Vector3, s: float, way: float, tube: PackedVector2Array, foot: float, top: Callable, tint: Color, part: int) -> void:
	var strips := PackedFloat32Array([-FAR, -6.4, -5.2, -4.4])
	for q in tube.slice(1, tube.size() - 1):
		strips.append(q.x)
	strips.append_array([4.4, 5.2, 6.4, FAR])
	for k in strips.size() - 1:
		var a := strips[k]
		var b := strips[k + 1]
		var low := Vector2(foot, foot)
		if absf(a + b) * 0.5 < RailCut.HALF:
			low = Vector2(_arch(a), _arch(b))
		_wall(skin, hits, line, origin, s, way, a, b, low, Vector2(top.call(a), top.call(b)), tint, part)


static func _arch(z: float) -> float:
	return RailCut.SPRING + RailCut.RISE * sqrt(maxf(1.0 - z * z / (RailCut.HALF * RailCut.HALF), 0.0))


## A piece of a wall across the line, from z = a to b. One sees it from where `way` points.
func _wall(skin: Sheath, hits: PackedVector3Array, line: RailLine, origin: Vector3, s: float, way: float, a: float, b: float, low: Vector2, high: Vector2, tint: Color, part: int) -> void:
	var first: int = skin.v.size()
	var l := line.at(s, a) - origin
	var r := line.at(s, b) - origin
	UnderSkin.solid(hits, l + Vector3.UP * low.x, r + Vector3.UP * low.y, r + Vector3.UP * high.y, l + Vector3.UP * high.x, (line.at(s + way, 0.0) - line.at(s - way, 0.0)) * 0.5)
	for q: Vector2 in [Vector2(a, low.x), Vector2(b, low.y), Vector2(b, high.y), Vector2(a, high.x)]:
		_point(skin, line, origin, s, q, tint, part, _bright(line, s), q.y)
	for q: int in ([0, 1, 2, 0, 2, 3] if (way < 0.0) == (a < b) else [0, 2, 1, 0, 3, 2]):
		skin.i.append(first + q)


## A strip along the line between two points of its cross-section. Whoever stands inside sees its front if the points go around them from the right over the top to the left.
func _run(skin: Sheath, line: RailLine, origin: Vector3, steps: PackedFloat32Array, a: Vector2, b: Vector2, tint: Color, part: int, rows := Vector2.INF) -> void:
	var first: int = skin.v.size()
	for s in steps:
		var bright := _bright(line, s)
		_point(skin, line, origin, s, a, tint, part, bright, a.y if rows.x == INF else rows.x)
		_point(skin, line, origin, s, b, tint, part, bright, b.y if rows.x == INF else rows.y)
	for k in steps.size() - 1:
		var i := first + k * 2
		for q: int in [0, 2, 1, 1, 2, 3]:
			skin.i.append(i + q)


## A bar along the line: its top and both sides.
func _bar(skin: Sheath, line: RailLine, origin: Vector3, steps: PackedFloat32Array, l: float, r: float, low: float, high: float, tint: Color, part: int) -> void:
	var a := minf(l, r)
	var b := maxf(l, r)
	_run(skin, line, origin, steps, Vector2(b, low), Vector2(b, high), tint, part)
	_run(skin, line, origin, steps, Vector2(b, high), Vector2(a, high), tint, part)
	_run(skin, line, origin, steps, Vector2(a, high), Vector2(a, low), tint, part)
	if low > 1.0:
		_run(skin, line, origin, steps, Vector2(a, low), Vector2(b, low), tint, part)


func _point(skin: Sheath, line: RailLine, origin: Vector3, s: float, q: Vector2, tint: Color, part: int, bright: float, row: float) -> void:
	skin.v.append(line.at(s, q.x) - origin + Vector3.UP * q.y)
	skin.c.append(Color(tint.r, tint.g, tint.b, bright))
	skin.uv.append(Vector2(s - skin.base, q.x))
	skin.uv2.append(Vector2(part, row))


## How bright the bulbs are: not yet right behind a mouth.
static func _bright(line: RailLine, s: float) -> float:
	var out := clampf((line.edge - s) / NEAR_MOUTH, 0.0, 1.0) if s < line.edge else 1.0
	for m in line.mouths:
		var deep := (s - m.x) * m.y - m.z
		if deep > -1.0 and deep < NEAR_MOUTH:
			out = clampf(deep / NEAR_MOUTH, 0.0, 1.0)
	return out
