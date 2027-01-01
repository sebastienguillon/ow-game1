class_name RailTrench
## The open trench of line 6 in the middle of Boulevard de Picpus, with the station Bel-Air in it. The baked map has nothing of it: neither metro.py nor the street survey knows it, there is only a house of 100 m
## where the station stands. rails.py gives the trench by hand, RailCut digs it out, and this draws what is around it: a low wall with a railing on both sides, a footbridge, the paving that is left beside the station, and
## the two covered passages (`wing`) that lead from the Nation end of its platforms to the street, with a ticket office in each. The platforms themselves are RailStation's.
##
## After the IGN's photos from the air and the outline of that house (research folder, Metro/Stations below ground of line 6). The wall towards the street and
## the height of the railing are those of photos of 2011 to 2025 (there too, with their addresses): nothing in the wall looks younger than 1984 but the lettering on it, and the sheets behind the bars, which are left out.
## How the passages look from the street is made up.
## Like all of a station it is counted along RailPen's axes, but the street falls by 1.7 m along it: what follows the street has its height in the game (`rel` turns it into one above the rails).

const NEAR := 4.66                        ## The low wall along the trench: from here
const FAR := 5.02                         ## to there, beside the middle of the line,
const HIGH := 0.35                        ## so high above the street,
const RAILING := 1.65                     ## and the railing on it.
const STOPS := 2.0                        ## Nobody climbs over it (m above the street).
const BED := 4.45                         ## The gravel ends there beside the station: inside the walls of the passages.
const REACH := 8.0                        ## The ground is dug out to there beside the station (Way.ours in rails.py),
const FROM := -39.4                       ## from here
const TO := 64.6                          ## to there (from its middle).
const BRIDGE := 194.1                     ## The footbridge, from the middle of the station,
const BRIDGE_HALF := 1.5                  ## and half its width.

const IN := 4.60                          ## A passage inside: from this wall
const OUT := 7.30                         ## to that one,
const SHELL := 7.50                       ## and its outer face.
const CEILING := 2.62                     ## Its height above the platforms,
const INDOORS := 3.15                     ## and where the steps are behind one, above the floor.
const DOOR := Vector2(5.75, 7.05)
const DOOR_HIGH := 2.25
const OFFICE := Vector2(43.4, 45.6)       ## The ticket office, along the passage,
const OFFICE_TO := 5.45                   ## and as deep as this.
const PIECE := 4.4

const PAVING := Color(0.117, 0.115, 0.11, 0.0)            ## As bake.py has the sidewalks.
const PAVED := Vector2(6.0, 0.0)
const STONE := Vector2(ParisLook.LIMESTONE, ParisDetail.SURFACE)
const BASE := Color(0.25, 0.235, 0.20, 0.35)
const STEEL := Color(0.30, 0.32, 0.33, 0.35)

enum { RIM, APRON, WING, END, DECK }


## How far from the middle of the station a passage ends: the one on the left of the line is shorter.
static func wing(side: float) -> float:
	return 51.0 if side > 0.0 else 64.0


## The stations of a line that lie in such a trench: the number of each. (Quai de la Rapée lies in one too, but RailQuay draws all of that.)
static func stations(line: RailLine) -> PackedInt32Array:
	var out := PackedInt32Array()
	for t in line.trenches:
		for i in line.stations.size():
			if line.station_open[i] == 1 and line.station_at[i] > t.x and line.station_at[i] < t.y and RailStation.PLAN[line.stations[i]][0] == RailStation.WINGS:
				out.append(i)
	return out


## What there is to draw for a station and its trench, in pieces: what, on which side, from where to where (from the middle of the station).
static func parts(line: RailLine, station: int) -> Array[Vector4]:
	var out: Array[Vector4] = []
	var middle := line.station_at[station]
	var trench := Vector2.ZERO
	for t in line.trenches:
		if middle > t.x and middle < t.y:
			trench = t - Vector2(middle, middle)
	for side: float in [-1.0, 1.0]:
		for run: Vector2 in [Vector2(trench.x, FROM), Vector2(FROM, -RailStation.LONG), Vector2(wing(side), TO), Vector2(TO, BRIDGE - BRIDGE_HALF), Vector2(BRIDGE + BRIDGE_HALF, trench.y)]:
			_cut(out, RIM, side, run.x, run.y, 6.0)
		for run: Vector2 in [Vector2(FROM, -RailStation.LONG), Vector2(-RailStation.LONG, RailStation.LONG), Vector2(RailStation.LONG, wing(side)), Vector2(wing(side), TO)]:
			_cut(out, APRON, side, run.x, run.y, PIECE)
		_cut(out, WING, side, RailStation.LONG, wing(side), PIECE)
		out.append(Vector4(END, side, wing(side) - 0.25, wing(side)))
	out.append(Vector4(DECK, 0.0, BRIDGE - BRIDGE_HALF, BRIDGE + BRIDGE_HALF))
	return out


static func _cut(out: Array[Vector4], what: int, side: float, a: float, b: float, longest: float) -> void:
	var n := ceili((b - a) / longest - 0.001)
	for k in n:
		out.append(Vector4(what, side, lerpf(a, b, float(k) / n), lerpf(a, b, float(k + 1) / n)))


static func pen(line: RailLine, station: int, shift: Vector3) -> RailPen:
	return RailPen.new(line, line.station_at[station], 1.0, shift)


## The height of the street beside the trench, in the game: `z` metres to the left of the line.
static func street(p: RailPen, x: float, z: float) -> float:
	return p.line.street_over(p.middle + p.way * x, z)


## A height in the game as one above the rails.
static func rel(p: RailPen, x: float, y: float) -> float:
	return y - p.line.at(p.middle + p.way * x, 0.0).y


## The top of the low wall beside the tracks, in the game. Before the platforms these lie higher than the street, and the wall holds their bed.
static func crest(p: RailPen, x: float, side: float) -> float:
	return maxf(street(p, x, side * 5.0) + HIGH, p.line.at(p.middle + p.way * x, 0.0).y + 0.30)


static func platform(p: RailPen) -> float:
	return p.line.at(p.middle, 0.0).y + RailStation.LEVEL


## The floor of a passage goes down with the street, and out at its door on a level with that.
static func floor_at(p: RailPen, side: float, x: float) -> float:
	return lerpf(street(p, RailStation.LONG, side * 8.1), street(p, wing(side) + 0.5, side * 6.4), (x - RailStation.LONG) / (wing(side) - RailStation.LONG)) + 0.02


## The roof of a passage, in the game: over the steps as high as beside the platform, then as low as the passage lies.
static func roof(p: RailPen, side: float, first: bool) -> float:
	return platform(p) + CEILING if first else floor_at(p, side, RailStation.LONG + PIECE) + INDOORS


## Where the steps from a platform end: x and the height above the rails.
static func foot(p: RailPen, side: float) -> Vector2:
	var y := floor_at(p, side, RailStation.LONG + 0.5)
	var x := RailStation.LONG + absf(y - platform(p)) / RailStation.SLOPE
	return Vector2(x, rel(p, x, y))


## A box along the line between heights in the game, which may change from its one end to the other.
static func _box(p: RailPen, mb: MeshBuilder, side: float, a: float, b: float, near: float, far: float, low: Vector2, high: Vector2, tint: Color, finish: Vector2, faces: int) -> void:
	p.slant(mb, side, a, b, near, far, rel(p, a, low.x), rel(p, a, high.x), rel(p, b, low.y), rel(p, b, high.y), tint, finish, faces)


static func add(line: RailLine, station: int, part: Vector4, shift: Vector3, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var p := pen(line, station, shift)
	match int(part.x):
		RIM:
			_rim(p, part.y, part.z, part.w, seen, solid)
		APRON:
			_apron(p, part.y, part.z, part.w, seen, solid)
		WING:
			_wing(p, part.y, part.z, part.w, seen, solid)
		END:
			_door(p, part.y, part.z, part.w, seen, solid)
		DECK:
			_deck(p, part.z, part.w, seen, solid)


## The low wall. Beside the station, where more is dug out, it is the wall of the trench as well.
static func _rim(p: RailPen, side: float, a: float, b: float, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var y := Vector2(street(p, a, side * 5.0), street(p, b, side * 5.0)) - Vector2.ONE * 0.12
	var top := Vector2(crest(p, a, side), crest(p, b, side))
	var wide := p.line.dug_at(p.middle + p.way * (a + b) * 0.5) > RailCut.HALF + 2.0
	_box(p, seen, side, a, b, NEAR, FAR, y, top, RailCut.WALL, STONE, RailPen.TOP | RailPen.SIDES | RailPen.BELOW | (RailPen.ENDS if wide else 0))
	_box(p, solid, side, a, b, NEAR, FAR, y, top + Vector2.ONE * (STOPS - HIGH), RailCut.WALL, STONE, RailPen.TOP | RailPen.SIDES | RailPen.ENDS)
	if wide:
		for mb: MeshBuilder in [seen, solid]:
			p.box(mb, side, a, b, BED, NEAR + 0.1, RailBed.TOP, RailBed.TOP, RailBed.STONES, Vector2(ParisLook.GRAVEL, ParisDetail.SURFACE), RailPen.TOP)
	if wide and maxf(rel(p, a, y.x), rel(p, b, y.y)) > RailCut.FLOOR:
		for mb: MeshBuilder in [seen, solid]:
			p.slant(mb, side, a, b, NEAR + 0.04, NEAR + 0.14, RailCut.FLOOR, maxf(rel(p, a, y.x), RailCut.FLOOR), RailCut.FLOOR, maxf(rel(p, b, y.y), RailCut.FLOOR), RailCut.WALL, STONE, RailPen.NEAR | RailPen.ENDS)


## The railings on it: rows of a chunk's "rails".
static func railing(line: RailLine, station: int, part: Vector4, shift: Vector3) -> PackedFloat32Array:
	var p := pen(line, station, shift)
	if int(part.x) == RIM:
		return rim_railing(p, part.y, part.z, part.w)
	var out := PackedFloat32Array()
	for side: float in [-1.0, 1.0]:
		var x := BRIDGE + side * (BRIDGE_HALF - 0.08)
		_rail(out, p.at(x, rel(p, x, street(p, x, -FAR) + 0.10), -FAR), p.at(x, rel(p, x, street(p, x, FAR) + 0.10), FAR), 1.15)
	return out


static func rim_railing(p: RailPen, side: float, a: float, b: float) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	_rail(out, p.at(a, rel(p, a, crest(p, a, side)), side * (NEAR + 0.18)), p.at(b, rel(p, b, crest(p, b, side)), side * (NEAR + 0.18)), RAILING)
	return out


static func _rail(out: PackedFloat32Array, a: Vector3, b: Vector3, high: float) -> void:
	out.append_array([a.x, a.y, a.z, b.x, b.y, b.z, high])


## The sidewalk that is left between the station and the curb.
static func _apron(p: RailPen, side: float, a: float, b: float, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var m := (a + b) * 0.5
	var inner := RailStation.OUTSIDE - 0.05 if absf(m) < RailStation.LONG else SHELL - 0.05 if m > 0.0 and m < wing(side) else FAR - 0.05
	var strips := PackedFloat32Array([inner, REACH]) if inner > 6.0 else PackedFloat32Array([inner, 6.0, REACH])
	for k in strips.size() - 1:
		var z0 := strips[k] * side
		var z1 := strips[k + 1] * side
		for mb: MeshBuilder in [seen, solid]:
			p.quad(mb, Vector3(a, rel(p, a, street(p, a, z0)), z0), Vector3(b, rel(p, b, street(p, b, z0)), z0), Vector3(b, rel(p, b, street(p, b, z1)), z1), Vector3(a, rel(p, a, street(p, a, z1)), z1), Vector3.UP, PAVING, PAVED)


## What one sees of the platforms' walls from the street: stone up to the platform with a moulding on it, then yellow brick with a red lozenge in every bay between steel posts, and a strip of sheet metal on top.
static func outer_wall(p: RailPen, side: float, a: float, b: float, seen: MeshBuilder) -> void:
	var far := RailStation.OUTSIDE
	var brick := Vector2(ParisLook.BRICK, ParisDetail.SURFACE)
	var low := Vector2(rel(p, a, street(p, a, side * 8.0)), rel(p, b, street(p, b, side * 8.0)))
	var foot_ := maxf(RailStation.LEVEL - 0.1, maxf(low.x, low.y) + 0.45)      # where the street lies high, there is a hand's breadth of stone all the same
	p.slant(seen, side, a, b, far - 0.1, far + 0.03, low.x - 0.3, foot_ - 0.12, low.y - 0.3, foot_ - 0.12, BASE, STONE, RailPen.FAR | RailPen.ENDS)
	p.box(seen, side, a, b, far - 0.1, far + 0.12, foot_ - 0.12, foot_ + 0.10, RailStation.PALE, STONE, RailPen.TOP | RailPen.BELOW | RailPen.FAR | RailPen.ENDS)
	p.box(seen, side, a, b, far - 0.1, far, foot_ + 0.10, 3.95, PassyStation.BUFF, brick, RailPen.FAR | RailPen.ENDS)
	var m := (a + b) * 0.5
	var y := (foot_ + 3.8) * 0.5 + 0.08
	var tall := (3.7 - foot_) * 0.5 - 0.12
	for band: Array in [[1.0, 0.010, PassyStation.RED], [0.72, 0.015, PassyStation.BUFF], [0.30, 0.020, PassyStation.RED]]:
		var z: float = side * (far + band[1])
		var w: float = band[0] * (b - a) * 0.36
		var h: float = band[0] * tall
		p.quad(seen, Vector3(m - w, y, z), Vector3(m, y - h, z), Vector3(m + w, y, z), Vector3(m, y + h, z), Vector3(0.0, 0.0, side), band[2], brick)
	for row: Vector2 in [Vector2(foot_ + 0.10, foot_ + 0.26), Vector2(3.72, 3.95)]:
		p.box(seen, side, a, b, far, far + 0.008, row.x, row.y, PassyStation.RED, brick, RailPen.FAR)
	p.box(seen, side, a - 0.04, a + 0.04, far, far + 0.035, foot_ + 0.10, 3.95, STEEL, RailStation.PAINT, RailPen.SIDES | RailPen.ENDS)
	p.box(seen, side, a, b, far - 0.2, far + 0.10, 3.95, 4.24, STEEL, RailStation.PAINT, RailPen.BELOW | RailPen.FAR | RailPen.TOP | RailPen.ENDS)
	if a < 0.01 - RailStation.LONG:
		# The end without a passage.
		p.box(seen, side, a - 0.04, a + 0.1, RailStation.NEAR, far, RailStation.LEVEL - 0.1, 4.5, RailStation.BRICK, Vector2(ParisLook.BRICK, ParisDetail.SURFACE), RailPen.START | RailPen.SIDES)


## A piece of a covered passage: the floor, both walls and the roof. The first one has the steps.
static func _wing(p: RailPen, side: float, a: float, b: float, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var brick := Vector2(ParisLook.BRICK, ParisDetail.SURFACE)
	var zinc := Vector2(ParisLook.ZINC, ParisDetail.SURFACE)
	var one := Vector2.ONE
	var first := a < RailStation.LONG + 0.01
	var top := one * roof(p, side, first)
	var from := a
	if first:
		var f := foot(p, side)
		from = f.x
		RailStation._steps(p, side, IN, OUT, RailStation.LONG, RailStation.LEVEL, f.x, f.y, seen, solid)
		# The gap between its roof and the higher one over the platform.
		p.box(seen, side, a - 0.02, a + 0.06, OUT, RailStation.OUTSIDE, -1.4, 4.5, RailStation.TILES, RailStation.TILED, RailPen.ENDS)
		p.box(seen, side, a - 0.02, a, OUT, RailStation.OUTSIDE, -1.4, 4.5, RailStation.TILES, RailStation.TILED, RailPen.NEAR)
		p.box(solid, side, a - 0.02, a + 0.06, OUT, RailStation.OUTSIDE, -1.4, 4.5, RailStation.TILES, STONE, RailPen.ENDS | RailPen.NEAR)
		# Its wall over the lower roof behind the steps.
		var low := one * (roof(p, side, false) - 0.02)
		for mb: MeshBuilder in [seen, solid]:
			_box(p, mb, side, b - 0.12, b, 4.3, SHELL, low, top, RailStation.TILES, RailStation.TILED if mb == seen else STONE, RailPen.START | RailPen.BELOW)
			_box(p, mb, side, b - 0.12, b, 4.3, SHELL, low, top, RailStation.BRICK, brick, RailPen.END)
		p.box(seen, side, a, a + 0.06, RailStation.NEAR - 0.14, RailStation.INSIDE, RailStation.LEVEL + CEILING, 4.5, RailStation.PANEL, RailStation.PAINT, RailPen.ENDS)
	var y := Vector2(floor_at(p, side, from), floor_at(p, side, b))
	for mb: MeshBuilder in [seen, solid]:
		_box(p, mb, side, from, b, IN, OUT, y, y, RailStation.FLOOR_TINT, RailStation.LIT if mb == seen else STONE, RailPen.TOP)
	y = Vector2(floor_at(p, side, a + 0.01), y.y) if not first else Vector2(minf(y.x, platform(p)), y.y)
	var out := Vector2(street(p, a, side * 8.0), street(p, b, side * 8.0))
	# The wall towards the trench: stone up to the street, then brick, tiles inside.
	var stone := Vector2(maxf(rel(p, a, y.x), RailCut.FLOOR + 0.3), maxf(rel(p, b, y.y), RailCut.FLOOR + 0.3))
	var under := Vector2(minf(rel(p, a, y.x) - 0.3, RailCut.FLOOR), minf(rel(p, b, y.y) - 0.3, RailCut.FLOOR))
	p.slant(seen, side, a, b, 4.28, IN, RailCut.FLOOR, stone.x, RailCut.FLOOR, stone.y, RailCut.WALL, STONE, RailPen.NEAR | (RailPen.START if first else 0))
	_box(p, seen, side, a, b, 4.3, IN, y, top, RailStation.BRICK, brick, RailPen.NEAR | (RailPen.START if first else 0))
	_box(p, seen, side, a, b, 4.3, IN, y - one * 0.1, top, RailStation.TILES, RailStation.TILED, RailPen.FAR)
	p.slant(solid, side, a, b, 4.3, IN, under.x, rel(p, a, top.x), under.y, rel(p, b, top.y), RailStation.TILES, STONE, RailPen.SIDES | (RailPen.START if first else 0))
	# The wall towards the street.
	_box(p, seen, side, a, b, OUT, SHELL + 0.05, out - one * 0.3, out + one * 0.45, RailStation.PALE, STONE, RailPen.TOP | RailPen.FAR)
	_box(p, seen, side, a, b, OUT, SHELL, out + one * 0.45, top, RailStation.BRICK, brick, RailPen.FAR)
	_box(p, seen, side, a, b, OUT, SHELL, y - one * 0.1, top, RailStation.TILES, RailStation.TILED, RailPen.NEAR)
	_box(p, solid, side, a, b, OUT, SHELL, Vector2(minf(out.x, y.x), minf(out.y, y.y)) - one * 0.3, top, RailStation.TILES, STONE, RailPen.SIDES)
	# A window high up, with an iron frame.
	var m := (a + b) * 0.5
	var sill := top - one
	for z: Vector2 in [Vector2(OUT - 0.02, OUT), Vector2(SHELL, SHELL + 0.02)]:
		var face := RailPen.NEAR if z.x < OUT else RailPen.FAR
		_box(p, seen, side, m - 1.0, m + 1.0, z.x, z.y, sill, sill + one * 0.72, RailStation.PANES, RailStation.SHEER, face)
		for x: float in [-1.0, 0.0, 1.0]:
			_box(p, seen, side, m + x - 0.035, m + x + 0.035, z.x - 0.015, z.y + 0.015, sill, sill + one * 0.72, RailStation.IRON, RailStation.LIT, face | RailPen.ENDS)
		for h: float in [-0.05, 0.70]:
			_box(p, seen, side, m - 1.05, m + 1.05, z.x - 0.03, z.y + 0.03, sill + one * h, sill + one * (h + 0.07), RailStation.IRON, RailStation.LIT, face | RailPen.TOP | RailPen.BELOW | RailPen.ENDS)
	# The roof.
	var last := b > wing(side) - 0.01
	var over := b + (0.35 if last else 0.2 if first else 0.0)
	var end := RailPen.END if last or first else 0
	_box(p, seen, side, a, over, 4.1, SHELL + 0.25, top, top + one * 0.2, RailStation.ROOF, zinc, RailPen.TOP)
	_box(p, seen, side, a, over, 4.1, SHELL + 0.25, top, top + one * 0.2, RailStation.IRON, RailStation.PAINT, RailPen.SIDES | end | (RailPen.START if first else 0))
	_box(p, seen, side, a, over, 4.1, SHELL + 0.25, top, top, RailStation.BOARDS, RailStation.LIT, RailPen.BELOW)
	_box(p, solid, side, a, over, 4.1, SHELL + 0.25, top, top + one * 0.2, RailStation.ROOF, STONE, RailPen.TOP | RailPen.BELOW | RailPen.SIDES | end)
	if a <= OFFICE.x and b > OFFICE.x:
		_office(p, side, seen, solid)


## The ticket office stands against the wall towards the trench.
static func _office(p: RailPen, side: float, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var a := OFFICE.x
	var b := OFFICE.y
	var y := Vector2(floor_at(p, side, a), floor_at(p, side, b))
	var one := Vector2.ONE
	var level := one * y.x
	var green := Color(0.055, 0.105, 0.075, 0.5)
	var faces := RailPen.FAR | RailPen.ENDS
	_box(p, seen, side, a, b, IN, OFFICE_TO, y - one * 0.05, level + one * 1.02, green, RailStation.LIT, faces)
	_box(p, seen, side, a, b, IN, OFFICE_TO, level + one * 1.02, level + one * 1.95, Color(0.34, 0.36, 0.30, 1.0), RailStation.SHEER, faces)
	_box(p, seen, side, a - 0.05, b + 0.05, IN, OFFICE_TO + 0.05, level + one * 1.95, level + one * 2.32, green, RailStation.LIT, faces | RailPen.TOP | RailPen.BELOW)
	_box(p, seen, side, a + 0.2, b - 0.2, OFFICE_TO, OFFICE_TO + 0.2, level + one * 0.98, level + one * 1.03, Color(0.10, 0.055, 0.03, 0.5), RailStation.LIT, faces | RailPen.TOP | RailPen.BELOW)
	for x: float in [a + 0.62, b - 0.62]:
		_box(p, seen, side, x - 0.38, x + 0.38, OFFICE_TO, OFFICE_TO + 0.012, level + one * 1.08, level + one * 1.82, Color(0.04, 0.045, 0.045, 0.9), RailStation.LIT, RailPen.FAR)
	_box(p, solid, side, a, b, IN, OFFICE_TO, y - one * 0.05, level + one * 2.9, RailStation.PANEL, STONE, faces)


## The front of a passage, with its door.
static func _door(p: RailPen, side: float, a: float, b: float, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var one := Vector2.ONE
	var brick := Vector2(ParisLook.BRICK, ParisDetail.SURFACE)
	var y := one * floor_at(p, side, b)
	var top := one * roof(p, side, false)
	var low := minf(rel(p, b, y.y) - 0.3, RailCut.FLOOR)
	p.slant(seen, side, a, b, 4.3, IN, low, maxf(rel(p, a, y.x), RailCut.FLOOR), low, maxf(rel(p, b, y.y), RailCut.FLOOR), RailCut.WALL, STONE, RailPen.NEAR | RailPen.END)
	p.slant(solid, side, a, b, 4.3, IN, low, maxf(rel(p, a, y.x), RailCut.FLOOR), low, maxf(rel(p, b, y.y), RailCut.FLOOR), RailCut.WALL, STONE, RailPen.NEAR | RailPen.END)
	for part: Array in [[4.3, DOOR.x, y], [DOOR.y, SHELL, y - one * 0.4], [DOOR.x, DOOR.y, y + one * DOOR_HIGH]]:
		var sides := RailPen.SIDES if part[2] != y + one * DOOR_HIGH else RailPen.BELOW
		for mb: MeshBuilder in [seen, solid]:
			_box(p, mb, side, a, b, part[0], part[1], part[2], top, RailStation.BRICK, brick, RailPen.END | sides)
			_box(p, mb, side, a, b, part[0], part[1], part[2], top, RailStation.TILES, RailStation.TILED, RailPen.START)
		if sides == RailPen.SIDES:
			_box(p, seen, side, b - 0.02, b + 0.05, part[0], part[1], y - one * 0.4, y + one * 0.45, RailStation.PALE, STONE, RailPen.END | RailPen.TOP | RailPen.SIDES)
	for z: float in [DOOR.x - 0.02, DOOR.y - 0.08]:
		_box(p, seen, side, a - 0.03, b + 0.06, z, z + 0.10, y - one * 0.1, y + one * DOOR_HIGH, RailStation.IRON, RailStation.LIT, RailPen.SIDES | RailPen.ENDS)
	_box(p, seen, side, a - 0.03, b + 0.06, DOOR.x - 0.02, DOOR.y + 0.02, y + one * (DOOR_HIGH - 0.08), y + one * DOOR_HIGH, RailStation.IRON, RailStation.LIT, RailPen.BELOW | RailPen.ENDS)


## A footbridge over the trench, as high as the street.
static func _deck(p: RailPen, a: float, b: float, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var z := FAR + 0.35
	var c := PackedVector3Array()
	for q: Vector2 in [Vector2(a, -z), Vector2(b, -z), Vector2(b, z), Vector2(a, z)]:
		c.append(Vector3(q.x, rel(p, q.x, street(p, q.x, q.y)), q.y))
	var up := Vector3(0.0, 0.03, 0.0)
	var down := Vector3(0.0, -0.34, 0.0)
	for mb: MeshBuilder in [seen, solid]:
		p.quad(mb, c[0] + up, c[1] + up, c[2] + up, c[3] + up, Vector3.UP, PAVING, PAVED)
		p.quad(mb, c[0] + down, c[1] + down, c[2] + down, c[3] + down, Vector3.DOWN, RailStation.IRON, RailStation.PAINT)
		p.quad(mb, c[0] + down, c[3] + down, c[3] + up, c[0] + up, Vector3.LEFT, RailStation.IRON, RailStation.PAINT)
		p.quad(mb, c[1] + down, c[2] + down, c[2] + up, c[1] + up, Vector3.RIGHT, RailStation.IRON, RailStation.PAINT)
	# Its railings, for whoever runs against them.
	var high := Vector3(0.0, STOPS, 0.0)
	for e: Array in [[c[0], c[3], 0.08], [c[1], c[2], -0.08]]:
		var in_ := Vector3(e[2], 0.0, 0.0)
		for looks: float in [-1.0, 1.0]:
			p.quad(solid, e[0] + in_, e[1] + in_, e[1] + in_ + high, e[0] + in_ + high, Vector3(looks, 0.0, 0.0), RailStation.IRON, STONE)
	# The low walls end at posts.
	for side: float in [-1.0, 1.0]:
		for x: float in [a, b]:
			var y := Vector2.ONE * street(p, x, side * 5.0)
			for mb: MeshBuilder in [seen, solid]:
				_box(p, mb, side, x - 0.16, x + 0.16, NEAR - 0.03, FAR + 0.03, y - Vector2.ONE * 0.12, y + Vector2.ONE * 1.3, RailStation.PALE, STONE, RailPen.ALL)


## Lamps and signs of the passages. `mb` gets the shader station.gdshader.
static func add_fittings(line: RailLine, station: int, part: Vector4, shift: Vector3, mb: MeshBuilder) -> void:
	if int(part.x) != WING and int(part.x) != END:
		return
	var p := pen(line, station, shift)
	var side := part.y
	var top := roof(p, side, part.z < RailStation.LONG + 0.01)
	var at := func(x: float, y: float) -> float: return rel(p, x, y)
	if int(part.x) == WING:
		var m := (part.z + part.w) * 0.5
		RailStation._tube(p, mb, m, at.call(m, top - 0.12), side * 6.3, false)
		if part.z < RailStation.LONG + 0.01:
			var x := RailStation.LONG
			p.sign_at(mb, "SORTIE", x - 0.02, at.call(x, top + 0.42), side * 6.0, 1.30, 0.31, Vector2(-1.0, 0.0), 0.8, RailStation.SIGN)
			p.sign_at(mb, "PASSAGE INTERDIT", x - 0.07, RailStation.LEVEL + 1.28, side * 3.85, 0.95, 0.23, Vector2(-1.0, 0.0), 0.8, RailStation.SIGN)
			p.sign_at(mb, RailStation._bound_for(p, side), x + 0.62, at.call(x, top - 0.24), side * 5.95, 1.75, 0.32, Vector2(1.0, 0.0), 0.8, RailStation.SIGN)
			p.sign_at(mb, "GUICHET", (OFFICE.x + OFFICE.y) * 0.5, at.call(OFFICE.x, floor_at(p, side, OFFICE.x) + 2.135), side * (OFFICE_TO + 0.062), 1.2, 0.29, Vector2(0.0, side), 0.8, RailStation.SIGN)
			p.sign_at(mb, "plan " + p.line.name, OFFICE.x - 0.2, at.call(OFFICE.x, floor_at(p, side, OFFICE.x) + 1.35), side * (OUT - 0.02), 3.6, 0.226, Vector2(0.0, -side), 0.9, RailStation.SIGN)
		return
	var x := part.w
	var y := floor_at(p, side, x)
	p.sign_at(mb, "METROPOLITAIN", x + 0.03, at.call(x, y + DOOR_HIGH + 0.62), side * 5.9, 2.5, 0.227, Vector2(1.0, 0.0), 0.7, RailStation.SIGN)
	p.sign_at(mb, line.stations[station], x + 0.03, at.call(x, y + DOOR_HIGH + 0.27), side * 5.9, 1.9, 0.347, Vector2(1.0, 0.0), 0.7, RailStation.SIGN)
	p.sign_at(mb, "SORTIE", part.z - 0.03, at.call(x, y + DOOR_HIGH + 0.30), side * 6.4, 1.3, 0.31, Vector2(-1.0, 0.0), 0.8, RailStation.SIGN)


## The street heights are for the light (city_covered): it must know that the trench lies in the open. `bytes`: one sheet of the picture, a pixel per metre, height and lamp light in half floats.
static func lighten(corner: Vector2, size: Vector2i, bytes: PackedByteArray, lines: Array[RailLine]) -> void:
	for line in lines:
		for t in line.trenches:
			for k in int((t.y - t.x) * 2.0):
				if line.dug_at(t.x + k * 0.5) == 0.0:
					continue              # a street passes below
				var m := line.at(t.x + k * 0.5, 0.0)
				var left := (line.at(t.x + k * 0.5, 1.0) - m) * 0.5
				for j in range(-10, 11):
					var x := int(floorf(m.x + left.x * j - corner.x))
					var z := int(floorf(m.z + left.z * j - corner.y))
					if x >= 0 and z >= 0 and x < size.x and z < size.y:
						bytes.encode_half((z * size.x + x) * 4, m.y)
