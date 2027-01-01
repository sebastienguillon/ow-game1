class_name RailBed
## What lies on the viaducts below the trains, and on the floor of their cuttings: ballast, sleepers, and for trains on tyres the steel treads that these run on, and the bars at the sides that guide them. Trains on steel
## wheels have two rails for each track, and beside them a third one that they take their current from.
## The baked map has only the decks and the old rails (tools/paris/metro.py). Like the roof over the ring road (RingRoof), all this goes into the chunks when they are read, on
## worker threads. It also keeps the trees out of the stations: the survey has them where they stand, but crowns of the usual width reach through walls and platforms.
## RailCut digs the cuttings and opens the tunnels, RailDeck draws the walls along some of them, RailStation draws the stations anew with the stairs that lead there, and PassyStation the one that metro.py has not.

const HALF := 4.02                        ## The ballast lies between the parapets (m from the middle of the line).
const TOP := -0.10                        ## Its height; all heights count from the top of the rails.
const TREAD := 0.99                       ## From the middle of a track to that of a tread,
const TREAD_HALF := 0.14
const TREAD_TOP := Trains.TREAD
const BAR := 1.25                         ## and to the face of the bar that a guide wheel leans on.
const BAR_WIDE := 0.10
const BAR_FOOT := 0.13
const BAR_TOP := 0.31
const RAIL := 0.735                       ## From the middle of a track to that of a rail,
const RAIL_HALF := 0.034
const HEAD := 0.03                        ## and how deep down the wheels have polished it.
const THIRD := 1.10                       ## The rail with the current stands there, on the side of the other track,
const THIRD_HALF := 0.045
const THIRD_FOOT := 0.03
const THIRD_TOP := 0.13
const OLD_RAILS := Vector2(0.9, 2.65)     ## Those of metro.py, a hand wide.
const OLD_FEET: Array[float] = [2.4, 3.9, -5.0, 1.6]        ## The stones below the columns of metro.py, in a cutting.
const OLD_BRACES: Array[float] = [3.86, 4.40, -1.2, 0.27]   ## The slanted strips that metro.py had on both sides of the deck until 2026-12-31, where the girders of RailDeck are now: from where to where beside the line, and above the rails.
const SLEEPERS := 0.75                    ## From one to the next (m).
const FEET := 2.25                        ## From one foot of a bar to the next.
const DECK := Vector2(4.8, 1.4)           ## So far from the middle of the line no tree may reach (m), but what stays so far below the rails passes under the deck. Stations need more (RailStation.room).
const PARAPET := 1.35                     ## Nobody climbs over the railing of a viaduct (m above the rails).
const SPAN := 9                           ## Numbers per piece in _spans.
const NARROWEST := 0.55                   ## A crown with less than this part of its width looks silly: then the tree goes.

const STONES := Color(0.62, 0.55, 0.49, 1.0)
const STEEL := Color(0.30, 0.295, 0.28, 1.0)
const RUST := Color(0.060, 0.042, 0.034, 1.0)
const WOOD := Color(0.050, 0.038, 0.030, 1.0)

static var _lines: Array[RailLine] = []
static var _pieces := {}                  ## Of each chunk: line, from, to, line... (m along it).
static var _near := {}                    ## The same with those beside the chunk, for the trees.
static var _holes := {}                   ## What to dig out of it (RailCut.Hole).
static var _clear := {}                   ## What to take away, see RailCut.clear.
static var _cut := {}                     ## What to cut off, see RailCut.split.
static var _mouths := {}                  ## Line and mouth.
static var _bays := {}                    ## Line and bay of the station Passy.
static var _great_halls := {}             ## The line whose station lies in the hall of the Gare d'Austerlitz: its walls are opened there (RailGallery).
static var _quays := {}                   ## Line and station where more of the map stands in the way than the cutting takes: the quay's walls by the canal (RailQuay), the ground below the bank (RailMalakoff).
static var _floors := {}                  ## Where that station has a floor of its own, and no pavement may be laid.
static var _parts := {}                   ## Line, station and piece of the others.
static var _gates := {}                   ## The stairs in its sidewalks that lead to a station below ground (RailLine.Door).
static var _rooms := {}                   ## Where nothing may stand on the sidewalk: RailRoom.Box.
static var _ways := {}                    ## And the ways to the stairs of the stations below the ground.
static var _trench := {}                  ## Line, station and part of an open trench (RailTrench).
static var _stairs := {}                  ## Stairs in the sidewalk that the baked map lacks (RailStairs).
static var _plots := {}                   ## The same for RailPlots.
static var _decks := {}                   ## Line and what to draw of its viaduct and its walls (RailDeck),
static var _wrong := {}                   ## and what the baked map has in its place: line, from, to, and whether that hangs high above it.
static var _hanging := {}                 ## Walls of houses that hang into a tunnel: see RailLine.hanging.
static var _homes := {}                   ## Where houses of the baked map must go: RailRoom.Box.


static func lines() -> Array[RailLine]:
	return _lines


## Before the first chunk is read.
static func lay(lines: Array[RailLine]) -> void:
	_lines = lines
	for table: Dictionary in [_pieces, _near, _holes, _clear, _cut, _mouths, _bays, _parts, _gates, _rooms, _trench, _stairs, _homes, _plots, _decks, _wrong, _great_halls, _quays, _floors, _hanging]:
		table.clear()
	for n in lines.size():
		var line := lines[n]
		line.bars = bars_of(line)
		for k in range(0, line.hanging.size(), 4):
			_list(_hanging, Vector2i(int(line.hanging[k]), int(line.hanging[k + 1])), Vector2(line.hanging[k + 2], line.hanging[k + 3]))
		for room in line.open_air:
			var from := room.x
			for d in line.dug + PackedVector3Array([Vector3(room.y, room.y, 0.0)]):
				if d.x >= room.x and d.x <= room.y:
					if d.x > from + 0.5:
						_take_away([n, from, d.x, OLD_BRACES[0], OLD_BRACES[1], OLD_BRACES[2], OLD_BRACES[3]])
					from = maxf(from, d.y)
		if not line.on_tyres:
			for room in line.open_air:
				_take_away([n, room.x, room.y, OLD_RAILS.x, OLD_RAILS.y, -0.3, 0.1])
		for row in RailMarne.gone(line) + RailBank.gone(line):
			_take_away([n] + row)
		for row in RailBank.cut(line):
			_take_away([n] + row, _cut, 12.0)
		for part in RailDeck.parts(line):
			_list(_decks, City.chunk_of(line.at((part.y + part.z) * 0.5, 0.0)), [n, part])
		var wrong: Array[Vector2] = []
		for row in line.again:
			wrong.append(Vector2(row.x, row.y))
		wrong.append_array(RailTruss.DECK.get(line.name, []))
		for row in wrong:
			for piece in line.pieces(row.x, row.y, 20.0):
				for key: Vector2i in _around(line, piece.x, piece.y, RailDeck.REACH):
					_list(_wrong, key, [n, piece.x, piece.y, false])
		for row in line.over:
			for d in line.dug:
				if d.x < row.y and d.y > row.x:
					# The stones below its columns, which stand no higher than our own things: they were in the trains' way in the cutting.
					_take_away([n, maxf(d.x, row.x), minf(d.y, row.y), OLD_FEET[0], OLD_FEET[1], OLD_FEET[2], OLD_FEET[3]])
			for piece in line.pieces(row.x, row.y, 20.0):
				for key: Vector2i in _around(line, piece.x, piece.y, RailDeck.REACH):
					_list(_wrong, key, [n, piece.x, piece.y, true])
		for room in line.open_air:
			for piece in _parted(line, line.pieces(room.x, room.y, 4.0)):
				# What reaches over the edge of the map lies in the last chunk.
				_add(_pieces, City.chunk_of(line.at((piece.x + piece.y) * 0.5 if piece.x > line.edge + 4.0 or line.edge == 0.0 else line.edge + 4.0, 0.0)), n, piece.x, piece.y)
				if RailCut.light(line, (piece.x + piece.y) * 0.5) == 1.0:
					for key: Vector2i in _around(line, piece.x, piece.y, 14.0):
						_add(_near, key, n, piece.x, piece.y)
		for h in RailCut.holes(line):
			for x in range(floori(h.box.position.x / City.CHUNK), floori(h.box.end.x / City.CHUNK) + 1):
				for z in range(floori(h.box.position.y / City.CHUNK), floori(h.box.end.y / City.CHUNK) + 1):
					if not _holes.has(Vector2i(x, z)):
						_holes[Vector2i(x, z)] = [] as Array[RailCut.Hole]
					_holes[Vector2i(x, z)].append(h)
		for layout: UnderStation.Layout in UnderStation.all(line):
			for d in layout.doors:
				var keys := {}
				for more: float in [-0.5 * d.end, 0.0, 2.0]:      # all of it is in the chunk of the stairs, even if their foot is in the next one
					for side: float in [-1.0, 1.0]:
						keys[City.chunk_of(d.foot() + d.down * more + Vector3(d.down.z, 0.0, -d.down.x) * d.half * side)] = true
				for key: Vector2i in keys:
					_list(_gates, key, d)
		for i in line.stations.size():
			if line.station_open[i] == 1:
				var s := line.station_at[i]
				# The railing of the viaduct, before the edges of the platforms.
				_take_away([n, s - 38.2, s + 38.2 + (PassyStation.RAILING if line.stations[i] == "Passy" else 0.0), 3.85, 4.45, -1.4, 1.25])
			if RailStation.has(line, i):
				for row: Array in RailStation.in_the_way(line, n, i):
					_take_away(row)
				if RailStation.PLAN[line.stations[i]][0] == RailStation.QUAY:
					var middle := RailStation.pen(line, i, Vector3.ZERO)
					for x: float in [RailQuay.BRIDGE.x, RailQuay.BRIDGE.y]:
						for z: float in [-5.0, 16.0]:
							var there: Array = _quays.get_or_add(City.chunk_of(middle.at(x, 0.0, z)), [])
							if not there.has([n, i]):
								there.append([n, i])
				elif RailStation.PLAN[line.stations[i]][0] == RailStation.BANK:
					var middle := RailStation.pen(line, i, Vector3.ZERO)
					for q in RailMalakoff.corners():
						var there: Array = _quays.get_or_add(City.chunk_of(middle.at(q.x, 0.0, q.y)), [])
						if not there.has([n, i]):
							there.append([n, i])
				for h in RailStation.floors(line, i):
					for q in h.corners:
						var there: Array = _floors.get_or_add(City.chunk_of(Vector3(q.x, 0.0, q.y)), [])
						if not there.has(h):
							there.append(h)
				var parts := RailStation.pieces(line, i)
				var pen := RailStation.pen(line, i, Vector3.ZERO)
				for k in parts.size():
					_list(_parts, City.chunk_of(pen.at((parts[k].x + parts[k].y) * 0.5, 0.0, 0.0)), [n, i, k])
		for one in line.stairs:
			_list(_stairs, one.chunk(), one)
		for i in RailTrench.stations(line):
			var pen := RailTrench.pen(line, i, Vector3.ZERO)
			for part in RailTrench.parts(line, i):
				_list(_trench, City.chunk_of(pen.at((part.z + part.w) * 0.5, 0.0, 0.0)), [n, i, part])
			var from := pen.at(RailTrench.FROM - 1.5, 0.0, 0.0)
			var to := pen.at(RailTrench.TO, 0.0, 0.0)
			var box := RailRoom.Box.new(from, to, RailTrench.REACH + 0.5, true)
			for key: Vector2i in {City.chunk_of(from): true, City.chunk_of(to): true}:
				_list(_homes, key, box)
		for box in RailPlots.boxes(line):
			var there := {}
			for at: float in [0.0, 1.0]:
				for aside: float in [-box.half, box.half]:
					var p := box.from + box.way * box.long * at + box.way.orthogonal() * aside
					there[City.chunk_of(Vector3(p.x, 0.0, p.y))] = true
			for key: Vector2i in there:
				_list(_plots, key, box)
		var hall := RailGallery.place(line)
		if hall.origin != Vector3.INF:
			for x: float in [-60.0, 0.0, 60.0]:
				for z: float in [-60.0, 0.0, 60.0]:
					_great_halls[City.chunk_of(hall * Vector3(x, 0.0, z))] = line
		for board in line.boards:
			_take_away([n, board - 0.1, board + 0.1, -1.0, 3.75, -0.25, 4.0])
		for m in line.mouths:
			_list(_mouths, City.chunk_of(line.at(m.x, 0.0)), [n, m])
		if PassyStation.extent(line) != Vector2.ZERO:
			var bays := PassyStation.bays(line)
			for i in bays.size():
				_list(_bays, City.chunk_of(line.at((bays[i].x + bays[i].y) * 0.5, 0.0)), [n, i])
	for box in RailRoom.boxes(lines):
		var there := {}
		for at: float in [0.0, 0.5, 1.0]:
			for aside: float in [-box.half, box.half]:
				var p := box.from + box.way * box.long * at + box.way.orthogonal() * aside
				there[City.chunk_of(Vector3(p.x, 0.0, p.y))] = true
		for key: Vector2i in there:
			_list(_rooms, key, box)


## The second half of it, once there are footpaths. Before any chunk is read.
static func lay_ways(roads: ParisRoads) -> void:
	_ways.clear()
	for line in _lines:
		for box in RailRoom.ways(line, roads):
			var there := {}
			for at: float in [0.0, 0.5, 1.0]:
				for aside: float in [-1.0, 1.0]:
					var p := box.from + box.way * box.long * at + box.way.orthogonal() * aside
					there[City.chunk_of(Vector3(p.x, 0.0, p.y))] = true
			for key: Vector2i in there:
				_list(_ways, key, box)


## Whether a place on the street, with so much room around it, lies clear of the stations and their stairs.
static func is_clear(p: Vector3, room: float) -> bool:
	for box: RailRoom.Box in _rooms.get(City.chunk_of(p), []):
		if box.has(p.x, p.z, room):
			return false
	return true


## The same of the ways that people take to the stairs of a station from the nearest footpath. Once these are there (lay_ways).
static func is_off_ways(p: Vector3, room: float) -> bool:
	for box: RailRoom.Box in _ways.get(City.chunk_of(p), []):
		if box.has(p.x, p.z, room):
			return false
	return true


## Pieces that end where a cutting does. Its floor would begin up to 2 m too late otherwise, with nothing at all below one's feet.
static func _parted(line: RailLine, pieces: PackedVector2Array) -> PackedVector2Array:
	var out := PackedVector2Array()
	for piece in pieces:
		var from := piece.x
		for row in line.dug:
			for edge: float in [row.x, row.y]:
				if edge > from + 0.005 and edge < piece.y - 0.005:
					out.append(Vector2(from, edge))
					from = edge
		out.append(Vector2(from, piece.y))
	return out


static func _around(line: RailLine, a: float, b: float, reach: float) -> Array:
	var keys := {}
	for x: float in [-reach, reach]:
		for z: float in [-reach, reach]:
			for end: float in [a, b]:
				keys[City.chunk_of(line.at(end, 0.0) + Vector3(x, 0.0, z))] = true
	return keys.keys()


static func _take_away(what: Array, to := _clear, reach := -1.0) -> void:
	var keys := {}
	for piece in _lines[what[0]].pieces(what[1], what[2]):
		for key: Vector2i in _around(_lines[what[0]], piece.x, piece.y, what[4] if reach < 0.0 else reach):
			keys[key] = true
	for key: Vector2i in keys:
		_list(to, key, what)


static func _list(to: Dictionary, key: Vector2i, what: Variant) -> void:
	if not to.has(key):
		to[key] = []
	to[key].append(what)


static func _add(to: Dictionary, key: Vector2i, n: int, a: float, b: float) -> void:
	var row: PackedFloat32Array = to.get(key, PackedFloat32Array())
	row.append_array([n, a, b])
	to[key] = row


## Puts what belongs to this chunk into what its file holds.
static func stand_in(key: Vector2i, d: Dictionary) -> void:
	var row: PackedFloat32Array = _pieces.get(key, PackedFloat32Array())
	var mb := MeshBuilder.new()
	var solid := MeshBuilder.new()
	var shift := Vector3(key.x, 0.0, key.y) * -City.CHUNK
	if _plots.has(key):                   # before the stairs, over which one of them may have stood
		RailPlots.clear(d, _plots[key], shift)
		RailPlots.pave(d["plots"] + RailPlots.open_lids(d, _plots[key], shift), _holes.get(key, []) + _floors.get(key, []) + _stairs.get(key, []).map(func(one: RailStairs) -> RailCut.Hole: return one.hole()), shift, mb, solid)
	for one: RailStairs in _stairs.get(key, []):
		one.stand_in(d, shift)
	if _gates.has(key):
		UnderStation.open_gates(d, _gates[key], shift)
	if _holes.has(key):
		RailCut.dig(d, _holes[key], shift, [mb, solid])
	for part: Array in _decks.get(key, []):
		if part[1].x == RailMarne.END:
			RailMarne.clear(_lines[part[0]], part[1], d, shift)
	for place: Array in _quays.get(key, []):
		if RailStation.PLAN[_lines[place[0]].stations[place[1]]][0] == RailStation.BANK:
			RailMalakoff.clear(_lines[place[0]], place[1], d, shift)
		else:
			RailQuay.clear(_lines[place[0]], place[1], d, shift)
	if _great_halls.has(key):
		RailGallery.open_hits(_great_halls[key], d, shift)
	if _wrong.has(key):
		RailDeck.clear(d, _wrong[key], _lines, shift)
	if _clear.has(key):
		RailCut.clear(d, _clear[key], _lines, shift)
	if _cut.has(key):
		RailCut.split(d, _cut[key], _lines, shift)
	for part: Array in _decks.get(key, []):
		RailDeck.add(_lines[part[0]], part[1], shift, mb, solid)
	for m: Array in _mouths.get(key, []):
		RailCut.add_mouth(_lines[m[0]], m[1], shift, mb, solid)
	for bay: Array in _bays.get(key, []):
		PassyStation.add_bay(_lines[bay[0]], bay[1], shift, mb, solid)
	for part: Array in _parts.get(key, []):
		RailStation.add(_lines[part[0]], part[1], part[2], shift, mb, solid)
	for part: Array in _trench.get(key, []):
		RailTrench.add(_lines[part[0]], part[1], part[2], shift, mb, solid)
	for i in range(0, row.size(), 3):
		var line := _lines[int(row[i])]
		var a := row[i + 1]
		var b := row[i + 2]
		var light := RailCut.light(line, (a + b) * 0.5)
		var wide := line.dug_at((a + b) * 0.5)
		var half := maxf(HALF, wide) if light == 1.0 else RailCut.half_at(line, (a + b) * 0.5)
		if wide > RailCut.HALF + 2.0 and line.in_trench((a + b) * 0.5):
			half = RailTrench.BED              # the street beside it can lie lower than the rails
		_strip(mb, line, shift, a, b, -half, half, TOP, TOP, STONES * light, Vector2(ParisLook.GRAVEL, ParisDetail.SURFACE))
		if wide > 0.0:
			_strip(solid, line, shift, a, b, -half, half, TOP, TOP, STONES, Vector2.ZERO)
		elif light == 1.0:
			# Whoever climbs down from a platform walks on the viaduct, between its railings.
			_strip(solid, line, shift, a, b, -half, half, TOP, TOP, STONES, Vector2.ZERO)
			if not line.in_station((a + b) * 0.5, 0.0):
				for side: float in [-1.0, 1.0]:
					_beam(solid, line, shift, a, b, minf(side * 3.98, side * 4.26), maxf(side * 3.98, side * 4.26), -1.3, PARAPET, STONES, Vector2.ZERO)
		for bar in line.bars:
			_beam(mb, line, shift, a, b, bar[0], bar[1], bar[2], bar[3], (RUST if bar[4] > 0.0 else STEEL) * light, Vector2(0.5 if bar[4] > 0.0 else 0.32, ParisDetail.PAINTED))
	if not mb.is_empty():
		mb.add_to_chunk(d)
	if not solid.is_empty():
		solid.add_to_hits(d["hit"])


## The steel beside the middle of a line: from where to where (m to the left), its lower and upper edge, and 1 if it is rusty and not worn bright.
static func bars_of(line: RailLine) -> Array[PackedFloat32Array]:
	var out: Array[PackedFloat32Array] = []
	for track: float in [-line.apart, line.apart]:
		for side: float in [-1.0, 1.0]:
			if line.on_tyres:
				var c := track + side * TREAD
				out.append(PackedFloat32Array([c - TREAD_HALF, c + TREAD_HALF, TOP, TREAD_TOP, 0.0]))
				var from := track + side * BAR
				var to := from + side * BAR_WIDE
				out.append(PackedFloat32Array([minf(from, to), maxf(from, to), BAR_FOOT, BAR_TOP, 1.0]))
			else:
				var c := track + side * RAIL
				out.append(PackedFloat32Array([c - RAIL_HALF * 0.5, c + RAIL_HALF * 0.5, TOP, TREAD_TOP - HEAD, 1.0]))
				out.append(PackedFloat32Array([c - RAIL_HALF, c + RAIL_HALF, TREAD_TOP - HEAD, TREAD_TOP, 0.0]))
		if not line.on_tyres:
			var c := track - signf(track) * THIRD
			out.append(PackedFloat32Array([c - THIRD_HALF, c + THIRD_HALF, THIRD_FOOT, THIRD_TOP, 1.0]))
	return out


## What one sees of the stations from close by only, or null.
static func fittings(key: Vector2i) -> ArrayMesh:
	if not _parts.has(key) and not _bays.has(key) and not _trench.has(key):
		return null
	var mb := MeshBuilder.new()
	var shift := Vector3(key.x, 0.0, key.y) * -City.CHUNK
	for part: Array in _parts.get(key, []):
		RailStation.add_fittings(_lines[part[0]], part[1], part[2], shift, mb)
	for bay: Array in _bays.get(key, []):
		PassyStation.add_fittings(_lines[bay[0]], bay[1], shift, mb)
	for part: Array in _trench.get(key, []):
		RailTrench.add_fittings(_lines[part[0]], part[1], part[2], shift, mb)
	return null if mb.is_empty() else mb.commit(null, RailStation.material())


## What one sees from close by only: sleepers, and the feet of the bars.
static func add_detail(key: Vector2i, mb: MeshBuilder) -> void:
	if not _pieces.has(key):
		return
	var row: PackedFloat32Array = _pieces[key]
	var shift := Vector3(key.x, 0.0, key.y) * -City.CHUNK
	var wood := Vector2(0.9, ParisDetail.PAINTED)
	for i in range(0, row.size(), 3):
		var line := _lines[int(row[i])]
		if RailCut.light(line, (row[i + 1] + row[i + 2]) * 0.5) < 0.1:
			continue
		for track: float in [-line.apart, line.apart]:
			for k in range(ceili(row[i + 1] / SLEEPERS), ceili(row[i + 2] / SLEEPERS)):
				var s := k * SLEEPERS
				_beam(mb, line, shift, s - 0.11, s + 0.11, track - 1.2, track + 1.2, TOP, TOP + 0.045, WOOD, wood, true)
		for bar in line.bars:
			if bar[2] > TOP and bar[4] > 0.0:
				var c := (bar[0] + bar[1]) * 0.5
				for k in range(ceili(row[i + 1] / FEET), ceili(row[i + 2] / FEET)):
					_beam(mb, line, shift, k * FEET - 0.07, k * FEET + 0.07, c - 0.045, c + 0.045, TOP, bar[2], WOOD, wood, true)


static func _strip(mb: MeshBuilder, line: RailLine, shift: Vector3, a: float, b: float, l: float, r: float, zl: float, zr: float, tint: Color, finish: Vector2) -> void:
	var p := [line.at(a, l), line.at(b, l), line.at(b, r), line.at(a, r)]
	var up := Vector3.UP
	if zl != zr:
		up = (p[1] - p[0]).cross(Vector3.UP).normalized() * signf(zl - zr) * (1.0 if r >= l else -1.0)
	mb.add_quad(p[0] + shift + Vector3.UP * zl, p[1] + shift + Vector3.UP * zl, p[2] + shift + Vector3.UP * zr, p[3] + shift + Vector3.UP * zr, up, tint,
		Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, finish)


## A bar along the line, from l to r beside its middle: its top and both sides, and its ends too if they show.
static func _beam(mb: MeshBuilder, line: RailLine, shift: Vector3, a: float, b: float, l: float, r: float, foot: float, top: float, tint: Color, finish: Vector2, ends := false) -> void:
	var la := line.at(a, l) + shift
	var lb := line.at(b, l) + shift
	var ra := line.at(a, r) + shift
	var rb := line.at(b, r) + shift
	var up := Vector3.UP * top
	var low := Vector3.UP * foot
	var aside := (la - ra).normalized()
	var ahead := (lb - la).normalized()
	_quad(mb, la + up, lb + up, rb + up, ra + up, Vector3.UP, tint, finish)
	_quad(mb, la + low, lb + low, lb + up, la + up, aside, tint, finish)
	_quad(mb, ra + low, rb + low, rb + up, ra + up, -aside, tint, finish)
	if ends:
		_quad(mb, la + low, ra + low, ra + up, la + up, -ahead, tint, finish)
		_quad(mb, lb + low, rb + low, rb + up, lb + up, ahead, tint, finish)


static func _quad(mb: MeshBuilder, a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3, tint: Color, finish: Vector2) -> void:
	mb.add_quad(a, b, c, d, n, tint, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, finish)


## Takes the trees and what else stands in the way out of what a chunk's file holds, and puts the railing of the terrace at Passy in.
static func tidy(key: Vector2i, d: Dictionary) -> void:
	var origin := Vector3(key.x, 0.0, key.y) * City.CHUNK
	d["trees"] = clear_trees(d["trees"], origin)
	for one: Vector2 in _hanging.get(key, []):           # first of all: it knows the walls by their numbers in the file
		ParisFacades.lift(d, int(one.x), one.y)
	if _holes.has(key):
		var things: PackedFloat32Array = d["things"]
		var out := PackedFloat32Array()
		for i in range(0, things.size(), ParisDetail.THING):
			var p := Vector3(things[i + 1], things[i + 2], things[i + 3]) + origin
			var free := true
			for h: RailCut.Hole in _holes[key]:
				free = free and not (h.box.has_point(Vector2(p.x, p.z)) and Geometry2D.is_point_in_polygon(Vector2(p.x, p.z), h.corners) and p.y > h.bottom.x - 1.5)
			if free:
				out.append_array(things.slice(i, i + ParisDetail.THING))
		d["things"] = out
	if _gates.has(key):
		d["things"] = UnderStation.without_gates(d["things"], origin, _gates[key])
	if _rooms.has(key):
		d["things"] = RailRoom.without_things(d["things"], origin, _rooms[key])
		RailRoom.without_terraces(d, origin, _rooms[key])
	if _ways.has(key):
		RailRoom.open_ways(d, origin, _ways[key])
	if _homes.has(key):
		RailRoom.without_house(d, origin, _homes[key])
	if _plots.has(key):
		d["plots"] = RailPlots.outlines(d, _plots[key], -origin)
		for line in _lines:
			d["things"] = RailRoom.without_things(d["things"], origin, RailPlots.lids(line))
		RailRoom.without_house(d, origin, _plots[key])
	for one: RailStairs in _stairs.get(key, []):        # after the lids: one right beside some stairs took their railing along
		var things: PackedFloat32Array = d["things"]
		things.append_array(UnderStation.without_gates(one.things(origin), origin, _gates.get(key, [])))
		d["things"] = things
	for part: Array in _trench.get(key, []):
		if int(part[2].x) == RailTrench.RIM or int(part[2].x) == RailTrench.DECK:
			var rails: PackedFloat32Array = d["rails"]
			rails.append_array(RailTrench.railing(_lines[part[0]], part[1], part[2], -origin))
			d["rails"] = rails
	for part: Array in _parts.get(key, []):
		var line := _lines[part[0]]
		if RailStation.PLAN[line.stations[part[1]]][0] == RailStation.QUAY:
			var rails: PackedFloat32Array = d["rails"]
			rails.append_array(RailQuay.railing(RailStation.pen(line, part[1], -origin), part[2]))
			d["rails"] = rails
		elif RailStation.PLAN[line.stations[part[1]]][0] == RailStation.BASIN:
			var rails: PackedFloat32Array = d["rails"]
			rails.append_array(RailBastille.railing(RailStation.pen(line, part[1], -origin), part[2]))
			d["rails"] = rails
	for part: Array in _decks.get(key, []):
		if part[1].x == RailMarne.COVER:
			RailMarne.lift(_lines[part[0]], part[1], d, origin)
		var row := RailDeck.railing(_lines[part[0]], part[1], -origin)
		if not row.is_empty():
			var rails: PackedFloat32Array = d["rails"]
			rails.append_array(row)
			d["rails"] = rails
	for m: Array in _mouths.get(key, []):
		if PassyStation.has_mouth(_lines[m[0]], m[1]):
			var row: PackedFloat32Array = PassyStation.railing(_lines[m[0]], m[1], -origin)
			var rails: PackedFloat32Array = d["rails"]
			rails.append_array(row)
			d["rails"] = rails


## The pieces of `near` as numbers to reckon with: where each begins (3), its way (3), 1 / its length squared, how much room it needs to each side,
## and how far below the rails that begins.
static func _spans(near: PackedFloat32Array) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	for k in range(0, near.size(), 3):
		var line := _lines[int(near[k])]
		var a := line.at(near[k + 1], 0.0)
		var way := line.at(near[k + 2], 0.0) - a
		out.append(a.x)
		out.append(a.y)
		out.append(a.z)
		out.append(way.x)
		out.append(way.y)
		out.append(way.z)
		out.append(1.0 / maxf(way.x * way.x + way.z * way.z, 0.0001))
		var room := RailStation.room(line, (near[k + 1] + near[k + 2]) * 0.5)
		out.append(room.x)
		out.append(room.y)
	return out


## Narrows the crowns that reach into the viaducts, or takes the tree away. `rows`: ParisChunks.TREE numbers for each, from `origin`. With `keep`, trees that go
## are only made too small to see: others count them.
static func clear_trees(rows: PackedFloat32Array, origin: Vector3, keep := false) -> PackedFloat32Array:
	var gone := PackedInt32Array()
	var known := {}
	for i in range(0, rows.size(), ParisChunks.TREE):
		var p := Vector3(rows[i], rows[i + 1], rows[i + 2]) + origin
		var key := City.chunk_of(p)
		if _rooms.has(key) and (_rooms[key] as Array).any(func(box: RailRoom.Box) -> bool: return box.trees and box.has(p.x, p.z, RailRoom.BENCH)):
			gone.append(i)
			continue
		if _ways.has(key) and (_ways[key] as Array).any(func(box: RailRoom.Box) -> bool: return box.has(p.x, p.z, 0.25)):
			gone.append(i)
			continue
		if not _near.has(key):
			continue
		if not known.has(key):
			known[key] = _spans(_near[key])
		var spans: PackedFloat32Array = known[key]
		var room := INF
		for k in range(0, spans.size(), SPAN):
			var dx := p.x - spans[k]
			var dz := p.z - spans[k + 2]
			var way := Vector2(spans[k + 3], spans[k + 5])
			var f := clampf((dx * way.x + dz * way.y) * spans[k + 6], 0.0, 1.0)
			if p.y + rows[i + 3] > spans[k + 1] + spans[k + 4] * f - spans[k + 8]:
				room = minf(room, Vector2(dx - way.x * f, dz - way.y * f).length() - spans[k + 7])
		if room < rows[i + 4]:
			if room >= rows[i + 4] * NARROWEST:
				rows[i + 4] = room
			else:
				gone.append(i)
	if gone.is_empty():
		return rows
	if keep:
		for i in gone:
			rows[i + 3] = 0.01
			rows[i + 4] = 0.01
		return rows
	var out := PackedFloat32Array()
	var from := 0
	for i in gone:
		out.append_array(rows.slice(from, i))
		from = i + ParisChunks.TREE
	out.append_array(rows.slice(from))
	return out
