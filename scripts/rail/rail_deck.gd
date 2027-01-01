class_name RailDeck
## What a line needs where it comes out of the ground between two streets and climbs onto its viaduct, on line 2 at Barbès and behind Jaurès: the low walls with their railings along both cuttings, and those pieces of the
## viaduct that the baked map has at the wrong height. Until 2026-12-31 metro.py had the rails there as the register has them, up to 3.4 m too high (`first` in its LINES).
## rails.py compares the chunks with the line and says which pieces these are (RailLine.again) and where their columns stand (RailLine.posts). A bake with the new heights leaves nothing of that, and this draws only the walls.
## It also gives the whole viaduct its girders (`_bow`), on line 6 as well: between two pairs of columns they rise in a low bow above the deck. metro.py only has a railing there.
## Like all that RailBed adds it goes into the chunks when they are read, on worker threads. The shapes and colours of the viaduct are those of metro.py: change both.

const LONGEST := 12.0
const REACH := 5.2                        ## Nothing of the viaduct lies further from the middle of the line (m),
const LOW := -13.0                        ## or lower below the rails,
const HIGH := 5.0                         ## or higher: the rails that the baked map has are up to 3.4 m above ours.
const OVER := Vector2(1.5, 30.0)          ## Another viaduct above the line (RailLine.over) reaches up to there, and each of its triangles higher than anything of ours does.
const SOLIDS: Array[Vector2] = [Vector2(4.1, 4.1), Vector2(2.79, 3.51)]          ## What of it stops the player: the masonry of a ramp and the columns, by the places of their faces.
const PAINT := Vector2(0.50, ParisDetail.PAINTED)
const STEEL := Color(0.085, 0.145, 0.131, 0.0)
const RIM := Color(0.18, 0.24, 0.21, 0.0)
const STONE := Color(0.47, 0.425, 0.35, 0.0)

const GIRDER := Vector2(4.29, 4.45)       ## From here to there beside the middle of the line.
const FOOT := -1.31                       ## Its lower edge (m above the rails),
const TOE := 0.62                         ## its upper one at the columns,
const CROWN := 1.92                       ## and in the middle of a span of LONG m. Shorter ones are lower.
const LONG := 24.0
const CHORD := 0.17
const PANEL := 1.95                       ## From one upright to the next, about.

enum { WALL, SPAN, RAMP, POST, BOW, STONES }


static func pen(line: RailLine, shift: Vector3) -> RailPen:
	return RailPen.new(line, 0.0, 1.0, shift)


## What there is to draw: what, from where to where along the line, and on which side. The number of a post instead of a place.
static func parts(line: RailLine) -> Array[Vector4]:
	var out: Array[Vector4] = []
	for t in walls(line):
		for side: float in [-1.0, 1.0]:
			RailTrench._cut(out, WALL, side, t.x, t.y, 6.0)
	for k in out.size():
		out[k] = Vector4(WALL, out[k].z, out[k].w, out[k].y)
	for row in line.again:
		var from := row.x
		var to := row.y
		for d in line.dug:
			# In the cutting there is no viaduct.
			if d.x <= from + 0.2 and d.y > from:
				from = d.y
			if d.y >= to - 0.2 and d.x < to:
				to = d.x
		if to > from:
			for piece in line.pieces(from, to, LONGEST):
				out.append(Vector4(RAMP if row.z > 0.5 else SPAN, piece.x, piece.y, 0.0))
	for k in line.posts.size():
		if RailTruss.room(line, line.posts[k].x) == Vector2.ZERO:
			out.append(Vector4(POST, line.posts[k].x, line.posts[k].x, k))
	for s in line.stones:
		out.append(Vector4(STONES, s, s, 0.0))
	for k in line.columns.size() - 1:
		var a := line.columns[k]
		var b := line.columns[k + 1]
		if b - a > 9.0 and b - a < 36.0 and _is_plain(line, a, b):
			for half in 2:
				out.append(Vector4(BOW, lerpf(a, b, half * 0.5), lerpf(a, b, half * 0.5 + 0.5), k))
	out.append_array(RailTruss.parts(line))
	out.append_array(RailMarne.parts(line))
	out.append_array(RailBank.parts(line))
	return out


## Whether nothing but the ordinary viaduct lies between two places.
static func _is_plain(line: RailLine, a: float, b: float) -> bool:
	for s in line.station_at:
		if a < s + RailStation.LONG + 1.5 and b > s - RailStation.LONG - 1.5:
			return false
	for d in line.dug:
		if a < d.y and b > d.x:
			return false
	var passy := PassyStation.extent(line)
	return (a > passy.y or b < passy.x) and RailMarne.room(line, (a + b) * 0.5) == Vector2.ZERO and RailTruss.room(line, a) == Vector2.ZERO and RailTruss.room(line, (a + b) * 0.5) == Vector2.ZERO and RailTruss.room(line, b) == Vector2.ZERO


## The cuttings that no other sign on the map knows of, and that have no station either.
static func walls(line: RailLine) -> Array[Vector2]:
	var out: Array[Vector2] = []
	if RailBank.has(line):
		return out
	var those := RailTrench.stations(line)
	var quay := RailQuay.span(line)
	for t in line.trenches:
		if Array(those).any(func(i: int) -> bool: return line.station_at[i] > t.x and line.station_at[i] < t.y):
			continue
		if quay.x > t.x and quay.x < t.y:
			out.append(Vector2(t.x, quay.x))
			if quay.y < t.y - 0.5:
				out.append(Vector2(quay.y, t.y))
		else:
			out.append(t)
	return out


static func add(line: RailLine, part: Vector4, shift: Vector3, seen: MeshBuilder, solid: MeshBuilder) -> void:
	if part.x >= RailBank.WALL:
		RailBank.add(line, part, shift, seen, solid)
		return
	if part.x >= RailMarne.EARTH:
		RailMarne.add(line, part, shift, seen, solid)
		return
	if part.x >= RailTruss.FLOOR:
		RailTruss.add(line, part, shift, seen, solid)
		return
	var p := pen(line, shift)
	match int(part.x):
		WALL:
			RailTrench._rim(p, part.w, part.y, part.z, seen, solid)
		POST:
			_post(p, line.posts[int(part.w)], seen, solid)
		STONES:
			_stone(p, part.y, seen, solid)
		BOW:
			var a := line.columns[int(part.w)]
			var b := line.columns[int(part.w) + 1]
			# The baked deck is made of straight pieces, whose corners stick out in a bend.
			var bend := (line.at(a + 1.0, 0.0) - line.at(a, 0.0)).angle_to(line.at(b, 0.0) - line.at(b - 1.0, 0.0))
			_bow(p, a, b, part.y, part.z, minf(bend * 0.4, 0.16), seen)
		_:
			_span(p, part.y, part.z, int(part.x) == RAMP, seen, solid)


## The railing on a low wall: rows of a chunk's "rails", or none.
static func railing(line: RailLine, part: Vector4, shift: Vector3) -> PackedFloat32Array:
	if part.x >= RailBank.WALL:
		return RailBank.railing(line, part, shift)
	if part.x >= RailMarne.EARTH:
		return RailMarne.railing(line, part, shift)
	if int(part.x) != WALL:
		return PackedFloat32Array()
	return RailTrench.rim_railing(pen(line, shift), part.w, part.y, part.z)


static func _span(p: RailPen, a: float, b: float, ramp: bool, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var around := RailPen.TOP | RailPen.BELOW | RailPen.SIDES
	p.box(seen, 1.0, a, b, -4.25, 4.25, -1.12, -0.16, STEEL, PAINT, around)
	if ramp:
		for mb: MeshBuilder in [seen, solid]:
			p.box(mb, 1.0, a, b, -4.1, 4.1, -8.0, -1.11, STONE, PAINT, RailPen.SIDES | RailPen.ENDS)
	for side: float in [-1.0, 1.0]:
		p.box(seen, side, a, b, 3.96, 4.28, -1.31, 0.45, RIM, PAINT, around)
		p.box(seen, side, a, b, 4.02, 4.22, 1.06, 1.16, STEEL, PAINT, around)
		p.box(seen, side, a, minf(a + 0.09, b), 4.03, 4.21, 0.40, 1.12, STEEL, PAINT, RailPen.SIDES | RailPen.ENDS)


## Half of the two girders between the columns at `a` and `b`: a bowed upper edge, uprights, and braces that lean towards the middle. Drawn after photos (research folder, Metro/Stations of line 2/Bridges over the railways).
static func _bow(p: RailPen, a: float, b: float, from: float, to: float, further: float, seen: MeshBuilder) -> void:
	var girder := GIRDER + Vector2(further, further)
	var around := RailPen.TOP | RailPen.BELOW | RailPen.SIDES
	var n := maxi(roundi((to - from) / PANEL), 2)
	var rise := (CROWN - TOE) * minf((b - a) / LONG, 1.15)
	var top := func(x: float) -> float: return TOE + rise * (1.0 - pow(2.0 * (x - a) / (b - a) - 1.0, 2.0))
	var first := from < (a + b) * 0.5 - 0.5
	for side: float in [-1.0, 1.0]:
		# In pieces of two panels, or it leaves the deck in a bend.
		for i in range(0, n, 2):
			p.box(seen, side, lerpf(from, to, float(i) / n), lerpf(from, to, minf(float(i + 2) / n, 1.0)), girder.x, girder.y + 0.02, FOOT, FOOT + 0.42, RIM, PAINT, around)
		for i in n:
			var x := lerpf(from, to, float(i) / n)
			var y := lerpf(from, to, float(i + 1) / n)
			var u: float = top.call(x)
			var v: float = top.call(y)
			p.slant(seen, side, x, y, girder.x - 0.03, girder.y + 0.05, u - CHORD, u, v - CHORD, v, RIM, PAINT, around)
			# At the columns two spans stand side by side.
			var post := 0.13 if first and i == 0 else 0.05
			p.box(seen, side, x if first and i == 0 else x - post, x + post, girder.x, girder.y, FOOT + 0.42, u - CHORD, STEEL, PAINT, RailPen.SIDES | RailPen.ENDS)
			if not first and i == n - 1:
				p.box(seen, side, y - 0.13, y, girder.x, girder.y, FOOT + 0.42, v - CHORD, STEEL, PAINT, RailPen.SIDES | RailPen.ENDS)
			var low := FOOT + 0.42
			if first:
				p.slant(seen, side, x, y, girder.x + 0.04, girder.y - 0.03, u - CHORD - 0.24, u - CHORD, low, low + 0.24, STEEL, PAINT, RailPen.SIDES)
			else:
				p.slant(seen, side, x, y, girder.x + 0.04, girder.y - 0.03, low, low + 0.24, v - CHORD - 0.24, v - CHORD, STEEL, PAINT, RailPen.SIDES)


## A pair of columns with the beam across them.
static func _post(p: RailPen, row: Vector3, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var s := row.x
	var rails := p.line.at(s, 0.0).y
	var faces := RailPen.TOP | RailPen.SIDES | RailPen.ENDS
	for side: float in [-1.0, 1.0]:
		var foot := (row.y if side < 0.0 else row.z) - rails
		for mb: MeshBuilder in [seen, solid]:
			p.box(mb, side, s - 0.36, s + 0.36, 2.79, 3.51, foot - 0.65, -1.06, STEEL, PAINT, faces)
		p.box(seen, side, s - 0.58, s + 0.58, 2.57, 3.73, foot - 0.6, foot + 0.87, STONE, PAINT, faces)
		p.box(seen, side, s - 0.74, s + 0.74, 2.41, 3.89, -1.88, -1.05, RIM, PAINT, RailPen.ALL)
	p.box(seen, 1.0, s - 0.43, s + 0.43, -4.44, 4.44, -1.53, -1.05, RIM, PAINT, RailPen.ALL)


## A pier of stone across the line, in the place of two columns.
static func _stone(p: RailPen, s: float, seen: MeshBuilder, solid: MeshBuilder) -> void:
	const HALF := 1.5
	for mb: MeshBuilder in [seen, solid]:
		p.box(mb, 1.0, s - HALF, s + HALF, -3.55, 3.55, -8.5, -1.75, RailStation.PALE, RailCut.STONE, RailPen.SIDES | RailPen.ENDS)
	p.box(seen, 1.0, s - HALF - 0.28, s + HALF + 0.28, -3.83, 3.83, -8.5, -4.9, RailStation.PALE, RailCut.STONE, RailPen.SIDES | RailPen.ENDS | RailPen.TOP)
	p.box(seen, 1.0, s - HALF - 0.22, s + HALF + 0.22, -4.44, 4.44, -1.75, -1.11, RailStation.PALE, RailCut.STONE, RailPen.ALL)


## Takes what metro.py has drawn out of a chunk, between two places on a line: the finish of its paint tells it from all else there. `where`: line, from, to, and whether it means the other viaduct above it.
static func clear(d: Dictionary, where: Array, lines: Array[RailLine], shift: Vector3) -> void:
	for above: bool in [false, true]:
		var pieces: Array[PackedFloat32Array] = []
		for w: Array in where:
			if w[3] == above:
				pieces.append_array(RailCut.boxes_of(lines[w[0]], w[1], w[2], PackedFloat32Array([-1.0, REACH, LOW, OVER.y if above else HIGH]), shift))
		if not pieces.is_empty():
			_clear(d, pieces, above)


static func _clear(d: Dictionary, pieces: Array[PackedFloat32Array], above: bool) -> void:
	var v: PackedVector3Array = d["v"]
	var u: PackedVector2Array = d["u"]
	var index: PackedInt32Array = d["i"]
	var out := index.slice(0, int(d["ground"]) * 3)
	for i in range(int(d["ground"]) * 3, index.size(), 3):
		if u[index[i]].distance_squared_to(PAINT) < 0.0001 and RailCut._in_one(v[index[i]], pieces) != 0 and RailCut._in_one(v[index[i + 1]], pieces) != 0 and RailCut._in_one(v[index[i + 2]], pieces) != 0 \
				and (not above or _is_over(v[index[i]], pieces) or _is_over(v[index[i + 1]], pieces) or _is_over(v[index[i + 2]], pieces)):
			continue
		out.append(index[i])
		out.append(index[i + 1])
		out.append(index[i + 2])
	d["i"] = out
	var hits: PackedVector3Array = d["hit"]
	var left := PackedVector3Array()
	for i in range(0, hits.size(), 3):
		var its := 0
		var high := not above
		for k in 3:
			its += int(_is_its(hits[i + k], pieces))
			high = high or _is_over(hits[i + k], pieces)
		if its < 3 or not high:
			left.append_array(hits.slice(i, i + 3))
	d["hit"] = left


## Whether a corner lies higher above the rails than anything of a viaduct does on which they run.
static func _is_over(q: Vector3, pieces: Array[PackedFloat32Array]) -> bool:
	for p in pieces:
		var on := RailCut.place_in(q, p)
		if on.x > -0.3 / p[6] and on.x < 1.0 + 0.3 / p[6] and on.z > OVER.x:
			return true
	return false


## Whether a corner of something solid lies where the ramp and the columns have theirs.
static func _is_its(q: Vector3, pieces: Array[PackedFloat32Array]) -> bool:
	for p in pieces:
		var on := RailCut.place_in(q, p)
		if on.x > -0.3 / p[6] and on.x < 1.0 + 0.3 / p[6] and on.z > LOW and on.z < p[10]:
			for face in SOLIDS:
				if absf(absf(on.y) - face.x) < 0.05 or absf(absf(on.y) - face.y) < 0.05:
					return true
	return false
