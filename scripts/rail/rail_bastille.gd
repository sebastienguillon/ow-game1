class_name RailBastille
## Bastille on line 1, the only station of that line which sees the sky: two platforms in a cutting at the end of the Bassin de l'Arsenal, across the Canal Saint-Martin. Its western half lies in a bend of 57 m, its eastern end goes under
## the Place. Over each platform hangs a roof of thin sheet metal, the wall towards the basin has a long row of windows, and the one towards the Place holds the street. From the Boulevard Bourdon's side one looks down on all of it over a fence.
##
## After photos of 1903 to 2012 and the IGN's from the air (research folder, Metro/Stations of line 1). The walls wear the sheet metal of the 1960s, with red seats, as they did until 1988. What no picture shows is made up: both ticket halls with their
## stairs (the real ones come from the halls of lines 5 and 8 below the Place), and the grey girder between the tracks is only the one that one sees.
## Everything is counted along RailPen's axes: x towards the east, z to the left of the line (the basin) and to the right (the Place). The rails are level here; whatever belongs to the street or the quay has its height in the game.

const ENDS := Vector2(-46.0, 46.0)        ## The platforms. Until
const SLAB := 19.2                        ## here they lie under the sky.
const BREAK := 19.0
const OPEN_BAYS := 16
const BAYS := 23
const BEND := -29.0                       ## The bend begins there,
const SPARE := 0.15                       ## and the cars of a train swing out: the edge of the platform keeps so much further away (m).
const PIT := 7.88                         ## The wall that holds the street,
const COPING := 8.25                      ## and the outer side of the stone on top of it.
const HIGH := 0.35                        ## That is so high above the street.
const STOPS := 2.0                        ## Nobody climbs over the fence on it.
const NARROW := Vector2(-62.2, -46.05)    ## West of the platforms the cutting is as wide as the tracks.
const NARROW_WALL := 4.68
const FRIEZE := 3.40
const WALL_TOP := 4.10
const CEILING := 4.55                     ## Under the Place.
const ROOF := [Vector2(7.86, 4.10), Vector2(2.72, 4.55)]        ## Of a platform: distance from the middle and height, at the wall and over the tracks.
const SILL := RailStation.LEVEL + 0.95
const WINDOWS := Vector2i(4, 11)          ## These bays have them.
const DOOR_BAY := 11
const DOOR := Vector2(0.2, 2.2)
const DOOR_HIGH := 2.3

const HALL := Vector2(-1.2, 7.6)          ## A ticket hall, beside each platform and on a level with it:
const LID := 9.5                          ## under a ceiling up to here,
const TOP := 19.2                         ## with its stairs up to here.
const NEAR := 8.15
const FAR := 11.1
const SHELL := 11.3
const HALL_CEILING := 4.35
const HALL_ROOF := 4.65
const GATE := Vector2(4.5, 8.87)
const OFFICE := Vector2(3.4, 5.6)
const OFFICE_FROM := 10.0

const QUAY := 2.2                         ## The walls begin there, below the quay (in the game).
const WATER := 1.8                        ## Of the canal,
const CANAL := Vector2(-24.3, -10.2)      ## which passes below the tracks from here to there,
const ARCH := 3.3                         ## up to this height.
const GIRDER := Vector2(-26.0, -12.0)
const PIER := Vector2(-30.6, -29.75)      ## Where the terrace ends and the windows begin.
## The quay ends at a straight wall, beside which the tracks begin their bend.
const BASIN_WALL := [Vector2(1629.7, 279.7), Vector2(1693.4, 299.2)]
## The corner between the bend, that wall and the Boulevard Bourdon is a terrace. The last three of its corners lie in the cutting.
const TERRACE := [Vector3(1656.79, 10.0, 287.99), Vector3(1629.7, 9.79, 279.7), Vector3(1628.2, 9.80, 279.4), Vector3(1633.7, 10.29, 262.7), Vector3(1634.2, 10.45, 259.8), Vector3(1641.3, 10.55, 256.3), Vector3(1638.9, 10.5, 260.2), Vector3(1664.5, 10.5, 281.6)]

const BOURDON := Vector3(1641.6, 10.55, 255.7)
const HIGH_WALL := 14.03

const CREAM := Color(0.60, 0.585, 0.50, 0.50)
const DARK_BLUE := Color(0.050, 0.075, 0.105, 0.45)
const BAR := Color(0.27, 0.032, 0.022, 0.5)
const WHITE := Color(0.60, 0.61, 0.58, 0.4)
const BLUE_STEEL := Color(0.085, 0.135, 0.180, 0.35)
const SHEET := Color(0.30, 0.32, 0.33, 0.35)
const RIVETED := Color(0.105, 0.120, 0.098, 0.35)
const MILLSTONE := Color(0.265, 0.215, 0.150, 0.3)
const STONE := Vector2(ParisLook.LIMESTONE, ParisDetail.SURFACE)
const ZINC := Vector2(ParisLook.ZINC, ParisDetail.SURFACE)

enum { NORTH_HALL = BAYS, SOUTH_HALL, PLACE, TRENCH, BASIN }


static func pieces() -> PackedVector2Array:
	var out := PackedVector2Array()
	for i in BAYS:
		out.append(bay(i))
	for k in 2:
		out.append(Vector2(HALL.x, TOP))
	out.append(Vector2(ENDS.x, SLAB))
	out.append(NARROW)
	out.append(Vector2(PIER.x, HALL.x))
	return out


static func bay(i: int) -> Vector2:
	if i < OPEN_BAYS:
		return Vector2(lerpf(ENDS.x, BREAK, float(i) / OPEN_BAYS), lerpf(ENDS.x, BREAK, float(i + 1) / OPEN_BAYS))
	var n := BAYS - OPEN_BAYS
	return Vector2(lerpf(BREAK, ENDS.y, float(i - OPEN_BAYS) / n), lerpf(BREAK, ENDS.y, float(i + 1 - OPEN_BAYS) / n))


static func edge(x: float) -> float:
	return RailStation.EDGE + SPARE * smoothstep(BEND, BEND - 8.0, x)


## The height of the street or the terrace beside the cutting, in the game.
static func street(p: RailPen, x: float, z: float) -> float:
	if z < 0.0 or x > PIER.x:
		return RailTrench.street(p, x, z)
	var at := p.at(x, 0.0, z) - p.shift
	return RailPlots._height(Vector2(at.x, at.z), PackedVector3Array(TERRACE.slice(0, 6)))


## The same above the rails.
static func rel(p: RailPen, x: float, z: float) -> float:
	return RailTrench.rel(p, x, street(p, x, z))


## Whether its platforms go on below the Place where a cutting ends at `s`.
static func goes_on(line: RailLine, s: float) -> bool:
	for i in line.stations.size():
		if RailStation.has(line, i) and RailStation.PLAN[line.stations[i]][0] == RailStation.BASIN and absf(absf(line.station_at[i] - s) - SLAB) < 0.5:
			return true
	return false


## How far from the middle of the line the wall towards the quay stands.
static func basin(p: RailPen, x: float) -> float:
	var from := p.at(x, 0.0, 0.0) - p.shift
	var to := p.at(x, 0.0, 20.0) - p.shift
	var q: Variant = Geometry2D.line_intersects_line(Vector2(from.x, from.z), Vector2(to.x, to.z) - Vector2(from.x, from.z), BASIN_WALL[0], BASIN_WALL[1] - BASIN_WALL[0])
	return maxf(Vector2(from.x, from.z).distance_to(q) + 0.02, 7.9)


## From a to b in short pieces where the line bends.
static func cut(a: float, b: float, longest := 5.0) -> PackedVector2Array:
	var out := PackedVector2Array()
	var n := maxi(ceili((b - a) / (2.1 if a < BEND else longest) - 0.01), 1)
	for k in n:
		out.append(Vector2(lerpf(a, b, float(k) / n), lerpf(a, b, float(k + 1) / n)))
	return out


static func add(p: RailPen, piece: int, seen: MeshBuilder, solid: MeshBuilder) -> void:
	match piece:
		NORTH_HALL:
			_hall(p, -1.0, seen, solid)
		SOUTH_HALL:
			_hall(p, 1.0, seen, solid)
		PLACE:
			_place(p, seen, solid)
		TRENCH:
			_trench(p, seen, solid)
		BASIN:
			_basin(p, seen, solid)
		_:
			_bay(p, piece, seen, solid)


## An upright piece from a to b (x and z) between heights above the rails, seen from the side that `hint` looks to.
static func _face(p: RailPen, to: Array[MeshBuilder], a: Vector2, b: Vector2, low: float, high: float, hint: Vector3, tint: Color, finish: Vector2, high_b := INF) -> void:
	for k in to.size():
		p.quad(to[k], Vector3(a.x, low, a.y), Vector3(b.x, low, b.y), Vector3(b.x, high if high_b == INF else high_b, b.y), Vector3(a.x, high, a.y), hint, tint, finish if k == 0 else STONE)


static func _flat(p: RailPen, to: Array[MeshBuilder], x0: float, x1: float, z0: float, z1: float, y: float, up: bool, tint: Color, finish: Vector2) -> void:
	for k in to.size():
		p.quad(to[k], Vector3(x0, y, z0), Vector3(x1, y, z0), Vector3(x1, y, z1), Vector3(x0, y, z1), Vector3.UP if up else Vector3.DOWN, tint, finish if k == 0 else STONE)


# --- The platforms ---

static func _bay(p: RailPen, i: int, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var x := bay(i)
	var first := i == 0
	var last := i == BAYS - 1
	var covered := i >= OPEN_BAYS
	var from := seen.size()
	var top := CEILING if covered else WALL_TOP
	for side: float in [-1.0, 1.0]:
		for q in cut(x.x, x.y):
			var ends := (RailPen.START if first and q.x == x.x else 0) | (RailPen.END if last and q.y == x.y else 0)
			_platform(p, side, q.x, q.y, ends, seen, solid)
			if i == DOOR_BAY:
				for w: Vector2 in [Vector2(q.x, DOOR.x), Vector2(DOOR.y, q.y)]:
					_wall(p, side, w.x, w.y, top, seen, solid)
				_door(p, side, top, seen, solid)
			elif side > 0.0 and i >= WINDOWS.x and i < WINDOWS.y:
				_windows(p, q.x, q.y, seen, solid)
			else:
				_wall(p, side, q.x, q.y, top, seen, solid)
			if not covered:
				_awning(p, side, q.x, q.y, seen, solid)
		if not covered and i % 2 == 0:
			for mb: MeshBuilder in [seen, solid]:
				p.box(mb, side, x.x + 0.34, x.x + 0.46, 4.69, 4.81, RailStation.LEVEL, 4.34, BLUE_STEEL, RailStation.PAINT, RailPen.SIDES | RailPen.ENDS)
		if first:
			_west_end(p, side, seen, solid)
		if last:
			_east_end(p, side, seen, solid)
	if covered:
		var a := maxf(x.x, SLAB)
		_flat(p, [seen, solid], a, x.y, -RailStation.INSIDE - 0.05, RailStation.INSIDE + 0.05, CEILING, false, WHITE * Color(0.9, 0.9, 0.9, 0.8), RailStation.LIT)
		p.box(seen, 1.0, a, a + 0.34, -RailStation.INSIDE, RailStation.INSIDE, 4.18, CEILING, WHITE, RailStation.LIT, RailPen.BELOW | RailPen.ENDS)
		RailStation.indoors(seen, from)


static func _platform(p: RailPen, side: float, a: float, b: float, ends: int, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var level := RailStation.LEVEL
	var inside := RailStation.INSIDE
	var e := Vector2(edge(a), edge(b))
	for row: Array in [[seen, 0.42, INF, RailStation.FLOOR_TINT], [seen, 0.0, 0.42, RailStation.EDGE_TINT], [solid, 0.0, INF, RailStation.IRON]]:
		var far: Vector2 = Vector2(inside, inside) if row[2] == INF else e + Vector2.ONE * row[2]
		p.quad(row[0], Vector3(a, level, side * (e.x + row[1])), Vector3(b, level, side * (e.y + row[1])), Vector3(b, level, side * far.y), Vector3(a, level, side * far.x), Vector3.UP, row[3], RailStation.LIT if row[0] == seen else STONE)
	var out := Vector3(0.0, 0.0, -side)
	_face(p, [seen], Vector2(a, side * e.x), Vector2(b, side * e.y), level - 0.2, level, out, RailStation.EDGE_TINT, RailStation.LIT)
	_face(p, [seen], Vector2(a, side * (e.x + 0.10)), Vector2(b, side * (e.y + 0.10)), -0.16, level - 0.2, out, RailStation.DARK, RailStation.LIT)
	_face(p, [solid], Vector2(a, side * e.x), Vector2(b, side * e.y), -0.16, level, out, RailStation.IRON, STONE)
	if ends != 0:
		for mb: MeshBuilder in [seen, solid]:
			p.box(mb, side, a, b, maxf(e.x, e.y), inside, -0.16, level, RailCut.WALL, STONE, ends)


## The wall behind a platform: sheets of cream metal between bars, on a dark foot, with a dark strip on top.
static func _wall(p: RailPen, side: float, a: float, b: float, top: float, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var level := RailStation.LEVEL
	var inside := RailStation.INSIDE
	var outside := RailStation.OUTSIDE
	var lit := RailStation.LIT
	p.box(seen, side, a, b, inside, outside, level, level + 0.24, RailStation.PLINTH, lit, RailPen.NEAR)
	p.box(seen, side, a, b, inside, outside, level + 0.24, FRIEZE, CREAM, lit, RailPen.NEAR)
	p.box(seen, side, a, b, inside - 0.03, outside, FRIEZE, top, DARK_BLUE, lit, RailPen.NEAR | RailPen.BELOW)
	for y: float in [level + 0.26, FRIEZE - 0.06]:
		p.box(seen, side, a, b, inside - 0.022, inside, y, y + 0.035, BAR, lit, RailPen.NEAR | RailPen.TOP | RailPen.BELOW)
	var n := maxi(roundi((b - a) / 1.02), 1)
	for k in n:
		var x := lerpf(a, b, (k + 0.5) / n)
		p.box(seen, side, x - 0.014, x + 0.014, inside - 0.014, inside, level + 0.30, FRIEZE - 0.06, SHEET, lit, RailPen.NEAR | RailPen.ENDS)
	p.box(solid, side, a, b, inside, outside, level - 0.1, top, CREAM, STONE, RailPen.SIDES | RailPen.TOP)


## What a door leaves of it: the piece above, and the sides of the opening.
static func _door(p: RailPen, side: float, top: float, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var high := RailStation.LEVEL + DOOR_HIGH
	for mb: MeshBuilder in [seen, solid]:
		p.box(mb, side, DOOR.x, DOOR.y, RailStation.INSIDE, RailStation.OUTSIDE, high, top, DARK_BLUE, RailStation.LIT if mb == seen else STONE, RailPen.SIDES | RailPen.BELOW)
		for x: float in [DOOR.x, DOOR.y]:
			_face(p, [mb], Vector2(x, side * RailStation.INSIDE), Vector2(x, side * RailStation.OUTSIDE), RailStation.LEVEL - 0.1, high, Vector3.RIGHT if x == DOOR.x else Vector3.LEFT, WHITE, RailStation.LIT if mb == seen else STONE)
		_flat(p, [mb], DOOR.x, DOOR.y, side * RailStation.INSIDE, side * RailStation.NEAR, RailStation.LEVEL, true, RailStation.FLOOR_TINT, RailStation.LIT if mb == seen else STONE)
		_flat(p, [mb], DOOR.x, DOOR.y, side * RailStation.INSIDE, side * RailStation.OUTSIDE, RailStation.LEVEL, true, RailStation.FLOOR_TINT, RailStation.LIT if mb == seen else STONE)
	for x: float in [DOOR.x - 0.06, DOOR.y]:
		p.box(seen, side, x, x + 0.06, RailStation.INSIDE - 0.04, RailStation.OUTSIDE + 0.03, RailStation.LEVEL, high + 0.06, BLUE_STEEL, RailStation.LIT, RailPen.SIDES | RailPen.ENDS)
	p.box(seen, side, DOOR.x - 0.06, DOOR.y + 0.06, RailStation.INSIDE - 0.04, RailStation.OUTSIDE + 0.03, high, high + 0.06, BLUE_STEEL, RailStation.LIT, RailPen.SIDES | RailPen.ENDS | RailPen.BELOW | RailPen.TOP)


## Towards the basin: a wall up to the hip, above it frames of steel. They stand open, as in summer, or one would see nothing of the boats: our panes shine but don't let one look through.
static func _windows(p: RailPen, a: float, b: float, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var level := RailStation.LEVEL
	var inside := RailStation.INSIDE
	var lit := RailStation.LIT
	p.box(seen, 1.0, a, b, inside, 7.64, level, level + 0.24, RailStation.PLINTH, lit, RailPen.NEAR)
	p.box(seen, 1.0, a, b, inside, 7.64, level + 0.24, SILL, CREAM, lit, RailPen.NEAR)
	p.box(seen, 1.0, a, b, inside - 0.03, 7.68, SILL, SILL + 0.06, SHEET, lit, RailPen.NEAR | RailPen.TOP | RailPen.BELOW | RailPen.FAR)
	p.box(seen, 1.0, a, b, inside - 0.03, RailStation.OUTSIDE, FRIEZE, WALL_TOP, DARK_BLUE, lit, RailPen.NEAR | RailPen.BELOW | RailPen.FAR)
	for y: float in [FRIEZE - 0.06, 2.72]:
		p.box(seen, 1.0, a, b, 7.56, 7.62, y, y + 0.06, BLUE_STEEL, lit, RailPen.TOP | RailPen.BELOW | RailPen.SIDES)
	var n := maxi(roundi((b - a) / 1.02), 1)
	for k in n:
		var x := lerpf(a, b, float(k) / n)
		var half := 0.07 if k == 0 else 0.022
		p.box(seen, 1.0, x - half, x + half, 7.54 if k == 0 else 7.565, 7.66 if k == 0 else 7.615, SILL, FRIEZE, BLUE_STEEL, lit, RailPen.SIDES | RailPen.ENDS)
	p.box(solid, 1.0, a, b, inside, RailStation.OUTSIDE, level - 0.1, WALL_TOP, CREAM, STONE, RailPen.SIDES | RailPen.TOP)


static func _awning(p: RailPen, side: float, a: float, b: float, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var wall: Vector2 = ROOF[0]
	var lip: Vector2 = ROOF[1]
	var under := Vector2(0.0, -0.05)
	p.slope(seen, side, a, b, wall, lip, true, SHEET, ZINC)
	p.slope(seen, side, a, b, wall + under, lip + under, false, WHITE, RailStation.LIT)
	for upper: bool in [true, false]:
		p.slope(solid, side, a, b, wall, lip, upper, SHEET, STONE)
	p.box(seen, side, a, b, lip.x, lip.x + 0.04, lip.y - 0.26, lip.y + 0.03, WHITE, RailStation.PAINT, RailPen.BELOW | RailPen.SIDES | (RailPen.START if a == ENDS.x else 0) | (RailPen.END if b == BREAK else 0))
	p.box(seen, side, a, b, lip.x - 0.006, lip.x + 0.04, lip.y - 0.20, lip.y - 0.12, BLUE_STEEL, RailStation.PAINT, RailPen.NEAR)
	if a == ENDS.x:
		for looks: float in [-1.0, 1.0]:
			p.quad(seen, Vector3(a, lip.y - 0.26, side * lip.x), Vector3(a, wall.y - 0.05, side * wall.x), Vector3(a, wall.y, side * wall.x), Vector3(a, lip.y, side * lip.x), Vector3(looks, 0.0, 0.0), WHITE, RailStation.PAINT)


## Where the platforms end in the bend: rooms of the staff, white tiles with barred windows, and a gate to the tracks.
static func _west_end(p: RailPen, side: float, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var x := ENDS.x
	var level := RailStation.LEVEL
	RailStation._barrier(p, side, x + 0.06, seen, solid)
	var wide := RailStation.NEAR
	for mb: MeshBuilder in [seen, solid]:
		p.box(mb, side, x, x + 0.12, wide, PIT, level - 0.1, 4.2, RailStation.TILES, RailStation.TILED if mb == seen else STONE, RailPen.END | RailPen.NEAR)
		p.box(mb, side, x, x + 0.12, wide, PIT, -0.16, 4.2, RailCut.WALL, STONE, RailPen.START | RailPen.NEAR)
	if side < 0.0:
		for mb: MeshBuilder in [seen, solid]:
			p.box(mb, side, x + 0.12, x + 2.6, 5.7, RailStation.INSIDE, level, 3.8 if mb == seen else 4.1, RailStation.TILES, RailStation.TILED if mb == seen else STONE, RailPen.NEAR | RailPen.END | RailPen.TOP)
		p.box(seen, side, x + 1.5, x + 2.3, 5.68, 5.7, level, level + 2.05, BLUE_STEEL, RailStation.LIT, RailPen.NEAR | RailPen.TOP | RailPen.ENDS)
		_barred(p, side, x + 0.3, x + 1.2, 5.7, seen)
	else:
		p.box(seen, side, x + 0.12, x + 0.14, 5.0, 5.8, level, level + 2.05, BLUE_STEEL, RailStation.LIT, RailPen.END | RailPen.TOP | RailPen.SIDES)


static func _barred(p: RailPen, side: float, a: float, b: float, z: float, seen: MeshBuilder) -> void:
	var y := RailStation.LEVEL + 1.15
	p.box(seen, side, a, b, z - 0.012, z, y, y + 0.9, RailStation.DARK, RailStation.LIT, RailPen.NEAR)
	p.box(seen, side, a - 0.05, b + 0.05, z - 0.05, z, y - 0.06, y, SHEET, RailStation.LIT, RailPen.NEAR | RailPen.TOP | RailPen.BELOW | RailPen.ENDS)
	for k in 7:
		var x := lerpf(a + 0.06, b - 0.06, k / 6.0)
		p.box(seen, side, x - 0.010, x + 0.010, z - 0.045, z - 0.025, y, y + 0.9, SHEET, RailStation.LIT, RailPen.NEAR | RailPen.ENDS)


## Under the Place the tunnel goes on through a wall of the same sheets.
static func _east_end(p: RailPen, side: float, seen: MeshBuilder, _solid: MeshBuilder) -> void:
	var x := ENDS.y + 0.04
	var level := RailStation.LEVEL
	RailStation._barrier(p, side, ENDS.y - 0.1, seen, _solid)
	_face(p, [seen], Vector2(x, side * RailCut.HALF), Vector2(x, side * RailStation.INSIDE), level - 0.02, FRIEZE, Vector3.LEFT, CREAM, RailStation.LIT)
	_face(p, [seen], Vector2(x, side * RailCut.HALF), Vector2(x, side * RailStation.INSIDE), FRIEZE, CEILING, Vector3.LEFT, DARK_BLUE, RailStation.LIT)
	for k in 6:
		var a := Vector2.from_angle(PI * 0.5 * k / 6.0)
		var b := Vector2.from_angle(PI * 0.5 * (k + 1) / 6.0)
		p.quad(seen, Vector3(x, RailCut.SPRING + RailCut.RISE * a.y, side * RailCut.HALF * a.x), Vector3(x, RailCut.SPRING + RailCut.RISE * b.y, side * RailCut.HALF * b.x), Vector3(x, CEILING, side * RailCut.HALF * b.x), Vector3(x, CEILING, side * RailCut.HALF * a.x),
			Vector3.LEFT, DARK_BLUE, RailStation.LIT)


# --- What holds the street ---

## The wall beside the cutting from `low` up (above the rails), with a stone on it that carries the fence.
static func _rim(p: RailPen, side: float, a: float, b: float, near: float, far: float, low: float, seen: MeshBuilder, solid: MeshBuilder) -> void:
	for q in cut(a, b):
		var y := Vector2(rel(p, q.x, side * far), rel(p, q.y, side * far))
		p.slant(seen, side, q.x, q.y, near, far, low, y.x + 0.10, low, y.y + 0.10, RailCut.WALL, STONE, RailPen.NEAR | RailPen.BELOW)
		p.slant(seen, side, q.x, q.y, near - 0.05, far, y.x + 0.10, y.x + HIGH, y.y + 0.10, y.y + HIGH, RailStation.PALE, STONE, RailPen.TOP | RailPen.NEAR | RailPen.BELOW)
		p.slant(seen, side, q.x, q.y, near, far, y.x - 0.3, y.x + HIGH, y.y - 0.3, y.y + HIGH, RailStation.PALE, STONE, RailPen.FAR)
		p.slant(solid, side, q.x, q.y, near, far, low, y.x + STOPS, low, y.y + STOPS, RailCut.WALL, STONE, RailPen.SIDES | RailPen.TOP | RailPen.ENDS)


## The same across the line, at x: from z0 to z1 beside its middle. `looks`: to which side the cutting lies.
static func _cross(p: RailPen, side: float, x: float, looks: float, z0: float, z1: float, low: float, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var back := x - looks * (COPING - PIT)
	var y := Vector2(rel(p, x, side * z0), rel(p, x, side * z1))
	var towards := Vector3(looks, 0.0, 0.0)
	_face(p, [seen], Vector2(x, side * z0), Vector2(x, side * z1), low, y.x + 0.10, towards, RailCut.WALL, STONE, y.y + 0.10)
	_face(p, [solid], Vector2(x, side * z0), Vector2(x, side * z1), low, y.x + STOPS, towards, RailCut.WALL, STONE, y.y + STOPS)
	_face(p, [solid], Vector2(back, side * z0), Vector2(back, side * z1), y.x - 0.3, y.x + STOPS, -towards, RailCut.WALL, STONE, y.y + STOPS)
	for z: float in [z0, z1]:
		_face(p, [seen, solid], Vector2(x + looks * 0.05, side * z), Vector2(back, side * z), rel(p, x, side * z) - 0.3, rel(p, x, side * z) + HIGH, Vector3(0.0, 0.0, -side if z == z0 else side), RailStation.PALE, STONE)
	_face(p, [seen], Vector2(x + looks * 0.05, side * z0), Vector2(x + looks * 0.05, side * z1), y.x + 0.10, y.x + HIGH, towards, RailStation.PALE, STONE, y.y + HIGH)
	_face(p, [seen], Vector2(back, side * z0), Vector2(back, side * z1), y.x - 0.3, y.x + HIGH, -towards, RailStation.PALE, STONE, y.y + HIGH)
	p.quad(seen, Vector3(x + looks * 0.05, y.x + HIGH, side * z0), Vector3(x + looks * 0.05, y.y + HIGH, side * z1), Vector3(back, y.y + HIGH, side * z1), Vector3(back, y.x + HIGH, side * z0), Vector3.UP, RailStation.PALE, STONE)


static func _block(mb: MeshBuilder, foot: Vector3, along: Vector3, long: float, wide: float, high: float) -> void:
	var x := (along * Vector3(1.0, 0.0, 1.0)).normalized()
	var z := x.cross(Vector3.UP)
	for k in 4:
		var n := x if k % 2 == 0 else z
		var o := z if k % 2 == 0 else x
		if k > 1:
			n = -n
		var at := foot + n * (long if k % 2 == 0 else wide)
		var e := o * (wide if k % 2 == 0 else long)
		mb.add_quad(at - e - Vector3.UP * 0.4, at + e - Vector3.UP * 0.4, at + e + Vector3.UP * high, at - e + Vector3.UP * high, n, RailStation.PALE, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, STONE)
	var top := foot + Vector3.UP * high
	mb.add_quad(top - x * long - z * wide, top + x * long - z * wide, top + x * long + z * wide, top - x * long + z * wide, Vector3.UP, RailStation.PALE, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, STONE)


## The wall towards the Place, and the slab under which the platforms go on.
static func _place(p: RailPen, seen: MeshBuilder, solid: MeshBuilder) -> void:
	_rim(p, -1.0, ENDS.x - 0.05, HALL.x, PIT, COPING, RailCut.FLOOR, seen, solid)
	_rim(p, -1.0, HALL.x, LID - 0.25, PIT, COPING, HALL_CEILING, seen, solid)
	_rim(p, 1.0, ENDS.x - 0.05, PIER.x, PIT, COPING, RailCut.FLOOR, seen, solid)
	for side: float in [-1.0, 1.0]:
		_cross(p, side, SLAB, -1.0, 0.0, NEAR - 0.02, CEILING - 0.2, seen, solid)
		for mb: MeshBuilder in [seen, solid]:
			p.box(mb, side, SLAB, SLAB + 0.02, 0.0, NEAR - 0.02, CEILING - 0.2, CEILING, RailCut.WALL, STONE, RailPen.BELOW | RailPen.END)
	# Where the walls of the map end now that stood on what is gone: along the Boulevard Bourdon a low one, and by the basin one as high as a storey.
	var post := BOURDON + p.shift
	for mb: MeshBuilder in [seen, solid]:
		_block(mb, post, p.at(1.0, 0.0, 0.0) - p.at(0.0, 0.0, 0.0), 0.34, 0.34, 1.35)
		p.box(mb, 1.0, SLAB + 0.05, SLAB + 1.35, SHELL + 0.1, SHELL + 0.75, RailTrench.rel(p, SLAB, QUAY), RailTrench.rel(p, SLAB, HIGH_WALL + 0.12), MILLSTONE, STONE, RailPen.ALL)


## West of the platforms.
static func _trench(p: RailPen, seen: MeshBuilder, solid: MeshBuilder) -> void:
	for side: float in [-1.0, 1.0]:
		_rim(p, side, NARROW.x, NARROW.y - (COPING - PIT) + 0.02, NARROW_WALL, NARROW_WALL + COPING - PIT, RailCut.FLOOR, seen, solid)
		_cross(p, side, NARROW.y + 0.02, 1.0, NARROW_WALL, COPING, RailCut.FLOOR, seen, solid)


## The girder between the tracks over the canal, the wall towards the basin, and the terrace in the corner behind it.
static func _basin(p: RailPen, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var both: Array[MeshBuilder] = [seen, solid]
	var quay := RailTrench.rel(p, 0.0, QUAY)
	var water := RailTrench.rel(p, 0.0, WATER)
	var arch := RailTrench.rel(p, 0.0, ARCH)
	var out := Vector3.BACK
	# Two plates with angles along their edges, and a lid: riveted every two metres.
	p.box(seen, 1.0, GIRDER.x, GIRDER.y, -0.14, 0.14, RailCut.FLOOR, 0.92, RIVETED, RailStation.PAINT, RailPen.SIDES | RailPen.ENDS)
	for y: float in [0.06, 0.86]:
		p.box(seen, 1.0, GIRDER.x - 0.02, GIRDER.y + 0.02, -0.19, 0.19, y, y + 0.08, RIVETED, RailStation.PAINT, RailPen.ALL)
	for k in 15:
		var x := lerpf(GIRDER.x + 0.05, GIRDER.y - 0.05, k / 14.0)
		p.box(seen, 1.0, x - 0.04, x + 0.04, -0.17, 0.17, 0.0, 0.9, RIVETED, RailStation.PAINT, RailPen.SIDES | RailPen.ENDS)
	# The wall below the windows: rough stone from the quay up, open where the canal passes.
	var at := PackedFloat32Array([PIER.x, PIER.y, -27.0, CANAL.x, -19.6, -14.9, CANAL.y, -5.7, HALL.x - 0.2])
	for k in at.size() - 1:
		var a := at[k]
		var b := at[k + 1]
		var low := arch if a >= CANAL.x and b <= CANAL.y else quay
		var za := basin(p, a)
		var zb := basin(p, b)
		_face(p, both, Vector2(a, za), Vector2(b, zb), low, SILL - 0.16, out, MILLSTONE, STONE)
		_face(p, [seen], Vector2(a, za + 0.05), Vector2(b, zb + 0.05), SILL - 0.16, SILL, out, RailStation.PALE, STONE)
		for mb in both:
			p.quad(mb, Vector3(a, SILL, 7.6), Vector3(b, SILL, 7.6), Vector3(b, SILL, zb + 0.05), Vector3(a, SILL, za + 0.05), Vector3.UP, RailStation.PALE, STONE)
		p.quad(seen, Vector3(a, SILL - 0.16, za), Vector3(b, SILL - 0.16, zb), Vector3(b, SILL - 0.16, zb + 0.05), Vector3(a, SILL - 0.16, za + 0.05), Vector3.DOWN, RailStation.PALE, STONE)
	# The mouth of the canal: one sees a few metres of black water, which the map has.
	var z := Vector2(basin(p, CANAL.x), basin(p, CANAL.y))
	_flat(p, both, CANAL.x, CANAL.y, -2.0, 8.0, arch, false, RailCut.WALL * Color(0.2, 0.2, 0.2, 1.0), STONE)
	_face(p, both, Vector2(CANAL.x, -2.0), Vector2(CANAL.y, -2.0), water - 1.5, arch, out, RailStation.DARK * Color(0.2, 0.2, 0.2, 1.0), STONE)
	_face(p, both, Vector2(CANAL.x, -2.0), Vector2(CANAL.x, z.x), water - 2.5, arch, Vector3.RIGHT, MILLSTONE * Color(0.35, 0.35, 0.35, 1.0), STONE)
	_face(p, both, Vector2(CANAL.y, -2.0), Vector2(CANAL.y, z.y), water - 2.5, arch, Vector3.LEFT, MILLSTONE * Color(0.35, 0.35, 0.35, 1.0), STONE)
	p.box(seen, 1.0, CANAL.x, CANAL.y, 7.9, 8.14, arch, arch + 0.32, RIVETED, RailStation.PAINT, RailPen.FAR | RailPen.BELOW | RailPen.TOP)
	_terrace(p, seen, solid)


static func _terrace(p: RailPen, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var ring := PackedVector3Array()
	for q: Vector3 in TERRACE:
		ring.append(q + p.shift)
	# Its wall towards the basin, with a parapet. The ground itself comes from RailPlots.FILLED.
	for k in 2:
		var a := ring[k]
		var b := ring[k + 1]
		var n := maxi(roundi(Vector2(a.x - b.x, a.z - b.z).length() / 7.0), 1)
		for m in n:
			_parapet(a.lerp(b, float(m) / n), a.lerp(b, float(m + 1) / n), p.shift.y + QUAY, seen, solid)
	# Where it ends, beside the first window.
	var high := rel(p, PIER.x, 8.0) + 1.05
	for mb: MeshBuilder in [seen, solid]:
		p.box(mb, 1.0, PIER.x - 0.02, PIER.y, RailStation.INSIDE + 0.02, basin(p, PIER.x) + 0.05, RailStation.LEVEL, high, MILLSTONE, STONE, RailPen.SIDES | RailPen.ENDS | RailPen.TOP)
	p.box(seen, 1.0, PIER.x - 0.10, PIER.y + 0.08, RailStation.INSIDE - 0.04, basin(p, PIER.x) + 0.13, high, high + 0.16, RailStation.PALE, STONE, RailPen.ALL)


static func _parapet(a: Vector3, b: Vector3, foot: float, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var way := (b - a) * Vector3(1.0, 0.0, 1.0)
	var out := way.cross(Vector3.UP).normalized()
	if out.z < 0.0:
		out = -out
	var up := Vector3.UP * 1.0
	var thick := -out * 0.32
	var low := Vector3(a.x, foot, a.z)
	var low_b := Vector3(b.x, foot, b.z)
	for mb: MeshBuilder in [seen, solid]:
		mb.add_quad(low, low_b, b + up, a + up, out, MILLSTONE, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, STONE)
		mb.add_quad(a + thick - up * 0.1, b + thick - up * 0.1, b + thick + up, a + thick + up, -out, MILLSTONE, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, STONE)
		mb.add_quad(a + up, b + up, b + up + thick, a + up + thick, Vector3.UP, RailStation.PALE, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, STONE)
	for side: float in [-1.0, 1.0]:
		var o := thick * 0.5 + out * side * 0.21 + up
		var h := Vector3.UP * 0.12
		seen.add_quad(a + o - h, b + o - h, b + o + h * 0.4, a + o + h * 0.4, out * side, RailStation.PALE, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, STONE)
	seen.add_quad(a + up + Vector3.UP * 0.048 + out * 0.05, b + up + Vector3.UP * 0.048 + out * 0.05, b + up + Vector3.UP * 0.048 + thick - out * 0.05, a + up + Vector3.UP * 0.048 + thick - out * 0.05, Vector3.UP, RailStation.PALE, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, STONE)


# --- The ticket halls ---

## How high the steps are at a place, above the rails.
static func step_at(p: RailPen, side: float, x: float) -> float:
	return lerpf(RailStation.LEVEL, top_of(p, side), clampf((x - HALL.y) / (TOP - HALL.y), 0.0, 1.0))


static func top_of(p: RailPen, side: float) -> float:
	return rel(p, TOP + 0.8, side * 9.6) + 0.01


## On the side of the Place it lies below the street, by the basin it stands on the quay.
static func _hall(p: RailPen, side: float, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var both: Array[MeshBuilder] = [seen, solid]
	var level := RailStation.LEVEL
	var tiles := RailStation.TILES
	var tiled := RailStation.TILED
	var outside := RailStation.OUTSIDE
	var inwards := Vector3(0.0, 0.0, -side)
	var outwards := Vector3(0.0, 0.0, side)
	var top := top_of(p, side)
	var rim := top + 1.0
	var from := seen.size()
	_flat(p, both, HALL.x, HALL.y, side * outside, side * FAR, level, true, RailStation.FLOOR_TINT, RailStation.LIT)
	_flat(p, both, HALL.x, LID, side * outside, side * FAR, HALL_CEILING, false, WHITE * Color(0.9, 0.9, 0.9, 0.8), RailStation.LIT)
	_face(p, both, Vector2(HALL.x, side * outside), Vector2(HALL.x, side * FAR), level, HALL_CEILING, Vector3.RIGHT, tiles, tiled)
	_face(p, both, Vector2(HALL.x, side * FAR), Vector2(LID, side * FAR), level, HALL_CEILING, inwards, tiles, tiled)
	# Towards the platform, beside and above the door; from the foot of the stairs on this wall is thicker.
	for w: Array in [[HALL.x, DOOR.x, level], [DOOR.y, HALL.y, level], [DOOR.x, DOOR.y, level + DOOR_HIGH]]:
		_face(p, [seen], Vector2(w[0], side * (outside + 0.01)), Vector2(w[1], side * (outside + 0.01)), w[2], HALL_CEILING, outwards, tiles, tiled)
	_face(p, both, Vector2(HALL.y, side * outside), Vector2(HALL.y, side * NEAR), level, HALL_CEILING, Vector3.LEFT, tiles, tiled)
	_face(p, both, Vector2(HALL.y, side * NEAR), Vector2(LID, side * NEAR), level, HALL_CEILING, outwards, tiles, tiled)
	for w: Array in [[HALL.x, DOOR.x], [DOOR.y, HALL.y]]:
		p.box(seen, side, w[0], w[1], outside, outside + 0.03, level, level + 0.2, RailStation.PLINTH, RailStation.LIT, RailPen.FAR | RailPen.ENDS)
	p.box(seen, side, HALL.x, HALL.y, FAR - 0.02, FAR, level, level + 0.2, RailStation.PLINTH, RailStation.LIT, RailPen.NEAR)
	_counters(p, side, seen, solid)
	RailStation.indoors(seen, from)
	RailStation._steps(p, side, NEAR, FAR, HALL.y, level, TOP, top, seen, solid)
	# The stairs under the sky.
	if side < 0.0:
		_face(p, both, Vector2(LID, side * FAR), Vector2(TOP, side * FAR), level, rim, inwards, tiles, tiled)
		_face(p, both, Vector2(LID, side * NEAR), Vector2(TOP, side * NEAR), level, rim, outwards, tiles, tiled)
		_face(p, both, Vector2(LID, side * PIT), Vector2(TOP, side * PIT), RailCut.FLOOR, rim, inwards, RailCut.WALL, STONE)
		_face(p, both, Vector2(LID, side * (FAR + 0.25)), Vector2(TOP, side * (FAR + 0.25)), top - 0.5, rim, outwards, RailStation.PALE, STONE)
		_face(p, both, Vector2(LID, side * PIT), Vector2(LID, side * (FAR + 0.25)), HALL_CEILING, rim, Vector3.RIGHT, tiles, tiled)
		_face(p, both, Vector2(LID - 0.25, side * PIT), Vector2(LID - 0.25, side * (FAR + 0.25)), top - 0.5, rim, Vector3.LEFT, RailStation.PALE, STONE)
		for z: Vector2 in [Vector2(PIT, NEAR), Vector2(FAR, FAR + 0.25)]:
			for mb in both:
				p.box(mb, side, LID, TOP, z.x, z.y, rim - 0.4, rim, RailStation.PALE, STONE, RailPen.TOP)
				p.box(mb, side, LID, TOP, z.x, z.y, RailCut.FLOOR if z.x == PIT else top - 0.5, rim, RailStation.PALE, STONE, RailPen.END)
		for mb in both:
			p.box(mb, side, LID - 0.25, LID, PIT, FAR + 0.25, rim - 0.4, rim, RailStation.PALE, STONE, RailPen.TOP)
	else:
		_pavilion(p, top, seen, solid)
	# A frame of iron around the first step tells from afar where one goes down.
	for z: float in [NEAR - 0.14, FAR + 0.02]:
		for mb in both:
			p.box(mb, side, TOP - 0.16, TOP - 0.02, z, z + 0.14, top - 0.4, top + 3.1, RailStation.IRON, RailStation.LIT if mb == seen else STONE, RailPen.SIDES | RailPen.ENDS | RailPen.TOP)
	p.box(seen, side, TOP - 0.15, TOP - 0.03, NEAR, FAR + 0.02, top + 2.55, top + 3.08, RailStation.IRON, RailStation.LIT, RailPen.ENDS | RailPen.TOP | RailPen.BELOW)
	for z: float in [NEAR + 0.07, FAR - 0.07]:
		p.slant(seen, side, HALL.y, TOP - 0.2, z - 0.025, z + 0.025, level + 0.88, level + 0.93, top + 0.78, top + 0.83, RailStation.IRON, RailStation.LIT, RailPen.ALL)


## The one by the basin from outside: rough stone up to its floor, above it pale render under a flat roof.
static func _pavilion(p: RailPen, top: float, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var both: Array[MeshBuilder] = [seen, solid]
	var quay := RailTrench.rel(p, 0.0, QUAY)
	var level := RailStation.LEVEL
	var a := HALL.x - 0.2
	var render := RailStation.PALE * Color(1.25, 1.25, 1.22, 1.0)
	var out := Vector3.BACK
	for w: Array in [[quay, level, MILLSTONE], [level, HALL_ROOF, render]]:
		_face(p, both, Vector2(a, SHELL), Vector2(LID, SHELL), w[0], w[1], out, w[2], STONE)
		_face(p, both, Vector2(a, RailStation.OUTSIDE - 0.1), Vector2(a, SHELL), w[0], w[1], Vector3.LEFT, w[2], STONE)
	p.box(seen, 1.0, a - 0.04, LID, RailStation.OUTSIDE, SHELL + 0.05, level - 0.14, level + 0.06, RailStation.PALE, STONE, RailPen.FAR | RailPen.START | RailPen.TOP | RailPen.BELOW)
	# Windows high up towards the boats.
	for k in 3:
		var x := -0.1 + k * 2.5
		p.box(seen, 1.0, x, x + 1.9, SHELL, SHELL + 0.02, level + 1.9, level + 2.9, RailStation.PANES, RailStation.SHEER, RailPen.FAR)
		for e: float in [x - 0.05, x + 0.60, x + 1.25, x + 1.90]:
			p.box(seen, 1.0, e, e + 0.05, SHELL, SHELL + 0.05, level + 1.85, level + 2.95, BLUE_STEEL, RailStation.PAINT, RailPen.FAR | RailPen.ENDS)
		for y: float in [level + 1.85, level + 2.9]:
			p.box(seen, 1.0, x - 0.05, x + 1.95, SHELL, SHELL + 0.05, y, y + 0.05, BLUE_STEEL, RailStation.PAINT, RailPen.FAR | RailPen.TOP | RailPen.BELOW | RailPen.ENDS)
	p.box(seen, 1.0, a - 0.25, LID, RailStation.OUTSIDE - 0.05, SHELL + 0.25, HALL_ROOF - 0.16, HALL_ROOF, render, STONE, RailPen.FAR | RailPen.ENDS | RailPen.BELOW | RailPen.NEAR)
	_flat(p, both, a - 0.25, LID, RailStation.OUTSIDE - 0.05, SHELL + 0.25, HALL_ROOF, true, SHEET, ZINC)
	# Beside the stairs: both walls climb with them.
	var rise := Vector2(step_at(p, 1.0, LID), top) + Vector2.ONE * 1.0
	for w: Array in [[NEAR, out, RailStation.TILES, RailStation.TILED, level], [FAR, Vector3.FORWARD, RailStation.TILES, RailStation.TILED, level], [SHELL, out, MILLSTONE, STONE, quay], [RailStation.OUTSIDE, Vector3.FORWARD, MILLSTONE, STONE, RailCut.FLOOR]]:
		_face(p, [seen], Vector2(LID, w[0]), Vector2(TOP, w[0]), w[4], rise.x, w[1], w[2], w[3], rise.y)
		_face(p, [solid], Vector2(LID, w[0]), Vector2(TOP, w[0]), w[4], rise.x + 1.0, w[1], w[2], STONE, rise.y + 1.0)
	for z: Vector2 in [Vector2(RailStation.OUTSIDE - 0.04, NEAR + 0.04), Vector2(FAR - 0.04, SHELL + 0.04)]:
		p.slant(seen, 1.0, LID, TOP, z.x, z.y, rise.x - 0.02, rise.x + 0.08, rise.y - 0.02, rise.y + 0.08, RailStation.PALE, STONE, RailPen.ALL)
		p.box(seen, 1.0, TOP - 0.02, TOP, z.x + 0.04, z.y - 0.04, quay, rise.y, MILLSTONE, STONE, RailPen.END)
		p.box(solid, 1.0, TOP - 0.02, TOP, z.x + 0.04, z.y - 0.04, quay, rise.y + 1.0, MILLSTONE, STONE, RailPen.END)
		for mb in both:
			p.box(mb, 1.0, LID - 0.02, LID, z.x + 0.04, z.y - 0.04, rise.x - 0.5, HALL_ROOF, render, STONE, RailPen.END)
	for mb in both:
		_face(p, [mb], Vector2(LID, NEAR), Vector2(LID, FAR), HALL_CEILING, HALL_ROOF, Vector3.RIGHT, render, STONE)


## One box between two ways through, and the ticket office against the outer wall.
static func _counters(p: RailPen, side: float, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var y := RailStation.LEVEL
	var lit := RailStation.LIT
	var steel := Color(0.33, 0.335, 0.33, 0.6)
	p.box(seen, side, GATE.x - 0.5, GATE.x + 0.5, GATE.y - 0.11, GATE.y + 0.11, y, y + 0.98, steel, lit, RailPen.TOP | RailPen.SIDES | RailPen.ENDS)
	p.box(seen, side, GATE.x - 0.51, GATE.x + 0.51, GATE.y - 0.12, GATE.y + 0.12, y + 0.80, y + 0.88, Color(0.42, 0.18, 0.02, 0.6), lit, RailPen.SIDES | RailPen.ENDS)
	p.pointed(solid, GATE.x, side * GATE.y, 0.52, 0.12, false, y - 0.05, y + 1.5, steel, STONE)
	var green := Color(0.055, 0.105, 0.075, 0.5)
	var faces := RailPen.NEAR | RailPen.ENDS
	p.box(seen, side, OFFICE.x, OFFICE.y, OFFICE_FROM, FAR, y, y + 1.02, green, lit, faces)
	p.box(seen, side, OFFICE.x, OFFICE.y, OFFICE_FROM, FAR, y + 1.02, y + 1.95, Color(0.34, 0.36, 0.30, 1.0), lit, faces)
	p.box(seen, side, OFFICE.x - 0.05, OFFICE.y + 0.05, OFFICE_FROM - 0.05, FAR, y + 1.95, y + 2.32, green, lit, faces | RailPen.TOP | RailPen.BELOW)
	p.box(seen, side, OFFICE.x + 0.2, OFFICE.y - 0.2, OFFICE_FROM - 0.2, OFFICE_FROM, y + 0.98, y + 1.03, Color(0.10, 0.055, 0.03, 0.5), lit, faces | RailPen.TOP | RailPen.BELOW)
	p.box(seen, side, OFFICE.x + 0.62, OFFICE.y - 0.62, OFFICE_FROM - 0.012, OFFICE_FROM, y + 1.08, y + 1.82, Color(0.04, 0.045, 0.045, 0.9), lit, RailPen.NEAR)
	p.box(solid, side, OFFICE.x, OFFICE.y, OFFICE_FROM, FAR, y - 0.05, y + 2.6, green, STONE, faces)


# --- What one sees from close by ---

static func add_fittings(p: RailPen, title: String, piece: int, mb: MeshBuilder) -> void:
	var plain := Vector2(RailStation.PLAIN, 0.0)
	var level := RailStation.LEVEL
	var from := mb.size()
	if piece < BAYS:
		var x := bay(piece)
		var m := (x.x + x.y) * 0.5
		var covered := piece >= OPEN_BAYS
		for side: float in [-1.0, 1.0]:
			var window := side > 0.0 and piece >= WINDOWS.x and piece < WINDOWS.y
			var staff := piece == 0 and side < 0.0
			RailStation.furnish(p, piece, BAYS, m, side, CEILING if covered else 4.36, title, mb, x.y - x.x, piece != DOOR_BAY and not staff, 99 if window else 1)
			if not covered:
				RailStation._rafter(p, mb, side, x.x + 0.40, Vector2(7.46, 4.10), Vector2(2.78, 4.51), BLUE_STEEL, plain)
				if piece % 2 == 0:
					for to: Vector2 in [Vector2(3.55, 4.36), Vector2(5.95, 4.16)]:
						RailStation._rafter(p, mb, side, x.x + 0.40, Vector2(4.75, 3.45), to, BLUE_STEEL, plain)
		if piece == 0 or piece == BAYS - 1:
			for side: float in [-1.0, 1.0]:
				p.sign_at(mb, "PASSAGE INTERDIT", ENDS.x + 0.12 if piece == 0 else ENDS.y - 0.16, level + 1.28, side * 3.85, 0.95, 0.23, Vector2(1.0 if piece == 0 else -1.0, 0.0), 0.8, RailStation.SIGN)
		if covered:
			RailStation.lamps_on(mb, from)
		return
	if piece > SOUTH_HALL:
		return
	var side := -1.0 if piece == NORTH_HALL else 1.0
	var wall := side * (RailStation.OUTSIDE + 0.03)
	var high := level + DOOR_HIGH
	p.sign_at(mb, "SORTIE", (DOOR.x + DOOR.y) * 0.5, 3.74, side * (RailStation.INSIDE - 0.045), 1.5, 0.36, Vector2(0.0, -side), 0.8, RailStation.SIGN)
	p.sign_at(mb, RailStation._bound_for(p, side), (DOOR.x + DOOR.y) * 0.5, high + 0.32, wall, 1.75, 0.32, Vector2(0.0, side), 0.8, RailStation.SIGN)
	p.sign_at(mb, "GUICHET", (OFFICE.x + OFFICE.y) * 0.5, level + 2.135, side * (OFFICE_FROM - 0.062), 1.2, 0.29, Vector2(0.0, -side), 0.8, RailStation.SIGN)
	p.sign_at(mb, "plan " + p.line.name, 4.9, level + 1.75, wall, 3.6, 0.226, Vector2(0.0, side), 0.9, RailStation.SIGN)
	for x: float in [0.9, 3.3, 6.6]:
		RailStation._tube(p, mb, x, HALL_CEILING - 0.12, side * 9.3, x < 1.0)
	RailStation.lamps_on(mb, from)
	var top := top_of(p, side)
	p.sign_at(mb, title, TOP - 0.02, top + 2.81, side * (NEAR + FAR) * 0.5, 2.4, 0.438, Vector2(1.0, 0.0), 0.8, RailStation.SIGN)
	p.sign_at(mb, "SORTIE", LID - 0.01 if side > 0.0 else LID - 0.01, HALL_CEILING - 0.30, side * 9.6, 1.5, 0.36, Vector2(-1.0, 0.0), 0.8, RailStation.SIGN)
	p.box(mb, side, LID, LID + 0.03, 8.8, 10.4, HALL_CEILING - 0.52, HALL_CEILING - 0.08, RailStation.IRON, plain, RailPen.ENDS | RailPen.SIDES | RailPen.BELOW)
	p.sign_at(mb, "METROPOLITAIN", LID + 0.012 if side < 0.0 else LID + 0.012, HALL_CEILING + (0.5 if side < 0.0 else 0.16), side * 9.6, 2.5 if side < 0.0 else 2.2, 0.227 if side < 0.0 else 0.2, Vector2(1.0, 0.0), 0.8, RailStation.SIGN)


## The fence on those stones: rows of a chunk's "rails".
static func railing(p: RailPen, piece: int) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	var on := (PIT + COPING) * 0.5
	var along := func(side: float, a: float, b: float, z: float) -> void:
		for q in cut(a, b):
			RailTrench._rail(out, p.at(q.x, rel(p, q.x, side * (z + 0.2)) + HIGH, side * z), p.at(q.y, rel(p, q.y, side * (z + 0.2)) + HIGH, side * z), RailTrench.RAILING)
	var across := func(x: float, z0: float, z1: float) -> void:
		RailTrench._rail(out, p.at(x, rel(p, x, z0) + HIGH, z0), p.at(x, rel(p, x, z1) + HIGH, z1), RailTrench.RAILING)
	if piece == PLACE:
		along.call(-1.0, ENDS.x - 0.2, LID - 0.25, on)
		along.call(1.0, ENDS.x - 0.2, PIER.x, on)
		across.call(SLAB + 0.18, -NEAR + 0.05, 0.0)
		across.call(SLAB + 0.18, 0.0, NEAR - 0.05)
	elif piece == TRENCH:
		for side: float in [-1.0, 1.0]:
			along.call(side, NARROW.x, NARROW.y - 0.18, NARROW_WALL + 0.18)
			across.call(NARROW.y - 0.18, side * (NARROW_WALL + 0.18), side * on)
	return out


# --- What must keep out of the way ---

## The stairs on the side of the Place are open to the sky: no paving there.
static func floors(line: RailLine, station: int) -> Array[RailCut.Hole]:
	var p := RailStation.pen(line, station, Vector3.ZERO)
	var h := RailCut.Hole.new()
	for q: Vector2 in [Vector2(LID - 0.05, -PIT), Vector2(TOP, -PIT), Vector2(TOP, -FAR - 0.05), Vector2(LID - 0.05, -FAR - 0.05)]:
		var at := p.at(q.x, 0.0, q.y)
		h.corners.append(Vector2(at.x, at.z))
	return [h]


static func way_up(p: RailPen, side: float) -> Array[Vector3]:
	var level := RailStation.LEVEL
	var top := top_of(p, side)
	var z := side * 8.28
	return [Vector3(TOP + 2.0, rel(p, TOP + 2.0, side * 9.6), side * 9.6), Vector3(TOP, top, side * 9.6), Vector3(HALL.y, level, side * 9.6), Vector3(HALL.y - 1.0, level, side * 9.3), Vector3(GATE.x + 1.0, level, z), Vector3(GATE.x - 1.0, level, z),
		Vector3(1.2, level, z), Vector3(1.2, level, side * 6.6), Vector3(1.2, level, side * 6.0)]


static func before() -> Vector2:
	return Vector2(TOP + 2.0, 9.6)


static func footprints() -> Array[Vector4]:
	return [Vector4(LID - 0.3, TOP + 0.3, -9.6, 1.95), Vector4(HALL.x - 0.3, TOP + 0.3, 9.6, 1.95)]


static func seats() -> PackedVector3Array:
	var out := PackedVector3Array()
	for i in BAYS:
		if (i + 1) % 3 == 0 and i != DOOR_BAY:
			for side: float in [-1.0, 1.0]:
				for k: float in [-1.0, 0.0, 1.0]:
					out.append(Vector3((bay(i).x + bay(i).y) * 0.5 + k, side * (RailStation.INSIDE - 0.42), side))
	return out


static func lamps() -> PackedVector3Array:
	return PackedVector3Array([Vector3(3.3, HALL_CEILING - 0.3, -9.3), Vector3(3.3, HALL_CEILING - 0.3, 9.3), Vector3(24.0, 4.2, -5.2), Vector3(24.0, 4.2, 5.2), Vector3(33.0, 4.2, -5.2), Vector3(33.0, 4.2, 5.2), Vector3(42.0, 4.2, -5.2), Vector3(42.0, 4.2, 5.2)])


## For RailStation.room.
static func room(x: float) -> Vector2:
	if x < NARROW.x - 1.0 or x > TOP + 1.5:
		return Vector2(-50.0, 0.0)
	return Vector2(11.9, 1.6) if x > HALL.x - 0.5 else Vector2(8.7, 1.6)
