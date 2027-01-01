class_name RailBank
## Line 13 through Malakoff (1976), from behind the edge of the map to the mouth of its tunnel: a bank beside the railway to Versailles, with a wall along both sides, and a bridge of concrete wherever a street passes below.
## The baked map has the railway's gravel and a slope there, and over each street a plain deck at the height that the register gives, 0.4 to 1.8 m too high: `gone` says what of it RailBed takes away.
## rails.py hands the whole stretch over as one cutting between each two streets (RailLine.dug), so RailCut takes the ground out all along. Its walls stand where that ends.
## Beside the railway the ground is a little higher than the tracks, on the other side it falls away by up to 8 m. So each wall reaches from below the ground beside it to a little above whichever is higher.
## Everything is counted along the line itself, with the pen of RailDeck. The station on the bank is RailMalakoff.

const LINE := "13"
const NEAR := 4.66                        ## A wall, from here
const FAR := 5.02                         ## to there beside the middle of the line.
const STEP := 6.0
const ABOVE := 1.35                       ## So high is the railing on it.
const BURIED := 0.5                       ## It begins so far below the ground,
const DEEPER := 0.9                       ## and the wall under the end of a bridge so far below the street.
const THICK := 0.7                        ## That wall.

const SLAB := Vector2(-1.02, -0.16)       ## The bridges: the lower and the upper side of the slab (m above the rails),
const BEAM := Vector2(4.02, 4.34)         ## the beam along their edges,
const BEAM_HIGH := Vector2(-1.38, 0.52)   ## and how high that is.
const RAIL_HIGH := 1.14
const POST := Vector2(4.0, 5.14)          ## Where a wall begins behind a bridge stands a block, so wide
const POST_HALF := 0.42
const POST_HIGH := 1.16

const DECKS := Vector3(-2.9, 4.6, 4.78)   ## Of the baked decks goes what lies between these heights and no further from the middle of the line,
const TRACKS := 5.2                       ## Of its tracks what lies no higher than this above ours.
const INNER := 4.85                       ## What reaches across a wall is cut there,
const UNDER := -1.30                      ## on a bridge down to here: the railway's stands on a wall of its own that goes on below ours.
const BEYOND := 24.0                      ## up to so far behind the street.

const CONCRETE := Color(0.50, 0.49, 0.455, 0.3)
const PALE := Color(0.56, 0.55, 0.515, 0.3)
const STEEL := Color(0.16, 0.19, 0.20, 0.0)
const PAINT := RailDeck.PAINT
const STONE := Vector2(ParisLook.LIMESTONE, ParisDetail.SURFACE)

enum { WALL = 30, END, SPAN }


static func has(line: RailLine) -> bool:
	return line.name == LINE and line.dug.size() > 1


## The streets below it: from where to where along the line.
static func streets(line: RailLine) -> PackedVector2Array:
	var out := PackedVector2Array()
	if has(line):
		for n in line.dug.size() - 1:
			if line.dug[n + 1].x > line.dug[n].y + 1.0:
				out.append(Vector2(line.dug[n].y, line.dug[n + 1].x))
	return out


## Whether a cutting ends there because a street begins: the sidewalks below the bridge are for everybody.
static func is_over_street(line: RailLine, s: float) -> bool:
	return has(line) and Array(streets(line)).any(func(t: Vector2) -> bool: return s > t.x - 0.5 and s < t.y + 0.5)


## What there is to draw, as RailDeck has it: what, from where to where, and which side (or which end of a bridge).
static func parts(line: RailLine) -> Array[Vector4]:
	var out: Array[Vector4] = []
	if not has(line):
		return out
	for row in line.dug:
		if row.z > RailCut.HALF + 2.0:
			continue                      # RailMalakoff
		for side: float in [-1.0, 1.0]:
			var n := ceili((row.y - row.x) / STEP - 0.001)
			for k in n:
				out.append(Vector4(WALL, lerpf(row.x, row.y, float(k) / n), lerpf(row.x, row.y, float(k + 1) / n), side))
	for t in streets(line):
		out.append(Vector4(END, t.x, t.x, 1.0))
		out.append(Vector4(END, t.y, t.y, -1.0))
		for piece in line.pieces(t.x, t.y, 5.0):
			out.append(Vector4(SPAN, piece.x, piece.y, 0.0))
	return out


## What of the baked map goes: rows for RailCut.clear without the number of the line, and what is solid of it goes, too.
static func gone(line: RailLine) -> Array[Array]:
	var out: Array[Array] = []
	for t in streets(line):
		out.append([t.x - BEYOND, t.y + BEYOND, -1.0, DECKS.z, DECKS.x, DECKS.y, true])
	if has(line):
		# What carried the end of the plain deck over Rue Guy Môquet: two walls along the line, which stood in the passage below the station.
		out.append([line.dug[3].x - 0.6, line.dug[3].x + 8.0, -1.0, 8.0, -8.5, -0.3, true])
		# The tracks that the map has on its gravel: they hung in the air above ours.
		for row in line.dug:
			out.append([row.x, row.y, -1.0, row.z - 0.04, -0.6, TRACKS, true])
	return out


## And what is cut off along the walls, because it goes on behind them: the deck that carries the railway over the same street, and tracks of it that come close to ours. Rows for RailCut.split without the number of the line.
static func cut(line: RailLine) -> Array[Array]:
	var out: Array[Array] = []
	for t in streets(line):
		out.append([t.x - BEYOND, t.y + BEYOND, INNER, UNDER, DECKS.y])
	if has(line):
		for row in line.dug:
			if row.z < RailCut.HALF + 2.0:
				out.append([row.x, row.y, INNER, -0.6, TRACKS])
	return out


static func add(line: RailLine, part: Vector4, shift: Vector3, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var p := RailDeck.pen(line, shift)
	match int(part.x):
		WALL:
			_wall(p, part.w, part.y, part.z, seen, solid)
		END:
			_end(p, part.y, part.w, seen, solid)
		SPAN:
			_span(p, part.y, part.z, seen)


## The railings: rows of a chunk's "rails".
static func railing(line: RailLine, part: Vector4, shift: Vector3) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	if int(part.x) == WALL:
		var p := RailDeck.pen(line, shift)
		var z := part.w * (NEAR + 0.18)
		RailTrench._rail(out, p.at(part.y, crest(p, part.y, part.w), z), p.at(part.z, crest(p, part.z, part.w), z), ABOVE)
	return out


## The height of the ground beside the line above the rails: z metres to the left, at the lowest place between a and b.
static func lowest(p: RailPen, a: float, b: float, z: float) -> float:
	var out := INF
	for k in ceili(b - a) + 1:
		var s := minf(a + k, b)
		out = minf(out, RailTrench.rel(p, s, RailTrench.street(p, s, z)))
	return out


## The top of a wall above the rails. Close to a street the ground falls away, and the wall stays with the tracks.
static func crest(p: RailPen, s: float, side: float) -> float:
	return maxf(RailTrench.rel(p, s, RailTrench.street(p, s, side * 5.0)) + 0.25, 0.32)


static func _wall(p: RailPen, side: float, a: float, b: float, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var foot := minf(minf(lowest(p, a, b, side * 5.0), lowest(p, a, b, side * 6.0)) - BURIED, RailCut.FLOOR - 0.2)
	var u := crest(p, a, side)
	var v := crest(p, b, side)
	p.slant(seen, side, a, b, NEAR, FAR, foot, u, foot, v, CONCRETE, STONE, RailPen.TOP | RailPen.SIDES)
	p.slant(seen, side, a, b, NEAR - 0.05, FAR + 0.05, u - 0.16, u + 0.02, v - 0.16, v + 0.02, PALE, STONE, RailPen.TOP | RailPen.BELOW | RailPen.SIDES)
	p.slant(solid, side, a, b, NEAR, FAR, foot, u + ABOVE, foot, v + ABOVE, CONCRETE, STONE, RailPen.TOP | RailPen.SIDES)


## The end of the bank at a street, with the bridge ahead (way 1) or behind (-1): a wall across, and a block on each side where the walls begin.
static func _end(p: RailPen, s: float, way: float, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var street := INF
	for k in 5:
		for z: float in [-5.0, 5.0]:
			street = minf(street, RailTrench.rel(p, s, RailTrench.street(p, s + way * k * 1.5, z)))
	var foot := street - DEEPER
	var a := minf(s, s - way * THICK)
	var b := maxf(s, s - way * THICK)
	var out := RailPen.END if way > 0.0 else RailPen.START
	var wide := p.line.dug_at(s - way * 0.5)
	wide = RailStation.OUTSIDE if wide > RailCut.HALF + 2.0 else FAR
	for mb: MeshBuilder in [seen, solid]:
		p.box(mb, 1.0, a, b, -wide, wide, foot, SLAB.x, CONCRETE, STONE, RailPen.ENDS | RailPen.SIDES | RailPen.TOP)
		for side: float in [-1.0, 1.0]:
			p.box(mb, side, a, b, POST.x, wide, SLAB.x - 0.01, 0.34, CONCRETE, STONE, RailPen.ENDS | RailPen.SIDES | RailPen.TOP)
	# Behind the end of the slab there is concrete up to the gravel, and the slab rests on a ledge.
	p.box(seen, 1.0, a, b, -POST.x - 0.05, POST.x + 0.05, SLAB.x, SLAB.y + 0.03, CONCRETE, STONE, RailPen.ENDS | RailPen.TOP)
	p.box(seen, 1.0, minf(s, s + way * 0.3), maxf(s, s + way * 0.3), -BEAM.y, BEAM.y, SLAB.x - 0.62, SLAB.x - 0.02, PALE, STONE, out | RailPen.SIDES | RailPen.BELOW)
	if wide != FAR:
		return
	for side: float in [-1.0, 1.0]:
		for mb: MeshBuilder in [seen, solid]:
			p.box(mb, side, s - way * POST_HALF - POST_HALF, s - way * POST_HALF + POST_HALF, POST.x, POST.y, foot, POST_HIGH, PALE, STONE, RailPen.ENDS | RailPen.SIDES | RailPen.TOP)


static func _span(p: RailPen, a: float, b: float, seen: MeshBuilder) -> void:
	var around := RailPen.TOP | RailPen.BELOW | RailPen.SIDES
	p.box(seen, 1.0, a, b, -BEAM.x - 0.05, BEAM.x + 0.05, SLAB.x, SLAB.y, CONCRETE, STONE, RailPen.BELOW | RailPen.TOP)
	# Three ribs under the slab.
	for z: float in [-2.4, 0.0, 2.4]:
		p.box(seen, 1.0, a, b, z - 0.35, z + 0.35, BEAM_HIGH.x, SLAB.x, CONCRETE, STONE, RailPen.BELOW | RailPen.SIDES)
	for side: float in [-1.0, 1.0]:
		p.box(seen, side, a, b, BEAM.x, BEAM.y, BEAM_HIGH.x, BEAM_HIGH.y, PALE, STONE, around)
		for y: float in [RAIL_HIGH - 0.30, RAIL_HIGH]:
			p.box(seen, side, a, b, BEAM.x + 0.13, BEAM.y - 0.13, y - 0.05, y, STEEL, PAINT, around)
		for k in 2:
			var x := lerpf(a, b, k * 0.5)
			p.box(seen, side, x, x + 0.07, BEAM.x + 0.12, BEAM.y - 0.12, BEAM_HIGH.y, RAIL_HIGH - 0.02, STEEL, PAINT, RailPen.SIDES | RailPen.ENDS)
