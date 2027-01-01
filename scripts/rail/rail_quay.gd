class_name RailQuay
## Quai de la Rapée, where line 5 comes up for 200 m between two tunnels: two platforms in a cutting between Place Mazas and the Seine, with a roof of sheet metal over each. The ticket hall is a flat house of ribbed concrete
## beside the tracks, on a level with the square. A few steps lead down from it to the platform next to it, and a longer flight to a passage below the rails, which comes up through the floor of the platform by the river.
## North of the station the line crosses the mouth of the Canal Saint-Martin on a bridge between two girders, with posts of stone at its ends.
##
## After photos of 1995 to 2025 and the IGN's from the air (research folder, Metro/Stations of line 5). Of the passage no picture shows more than the stairs that lead down to it, so its place and its size are made up, and so is what the
## hall held in 1984 (its tiles, the signs over both ways and the window over the stairs are those of a photo of 2025).
## Everything is counted along RailPen's axes: x towards the south, where the hall is, z to the left (the Seine) and to the right (the square). But the square is level and the rails are not: what belongs to it has its height in the game.

const SQUARE := 9.06                      ## Place Mazas, in the game.
const FLOOR := 9.12                       ## The hall:
const CEILING := 11.72
const ROOF := 12.08
const HALL := Vector2(45.0, 58.0)         ## from here to there,
const NECK := 38.0                        ## and with its narrow part from the end of the platforms on.
const TRACK := 4.20                       ## The wall towards the tracks,
const IN := 4.35                          ## and its inner side.
const OUT := 10.30                        ## The wall towards the square,
const SHELL := 10.50
const DOOR := Vector2(52.6, 55.4)
const DOOR_HIGH := 2.30
const DIVIDE := Vector2(5.75, 5.90)       ## Between the stairs to the passage and the way to the platform.
const GATES := 50.9
const OFFICE := Vector2(56.2, 57.9)
const OFFICE_Z := Vector2(5.0, 8.4)

const DEEP := 3.90                        ## The passage below the rails, in the game: its floor,
const LOW := 6.08                         ## its ceiling,
const PASSAGE := Vector2(36.60, 38.95)    ## and from where to where along the line.
const DOWN := 49.4                        ## Where the stairs to it begin in the hall.
const WELL := Vector2(5.95, 7.45)         ## The stairs in the platform by the river,
const NARROW := 28.0                      ## which is narrow from here on.

const BRIDGE := Vector2(-73.0, -41.0)     ## Over the canal.
const BAY := 4.0
const SPANS := 8                          ## Pieces of the bridge,
const SKIRTS := 5                         ## and of the walls and the ground beside the hall.
const GIRDER := Vector2(4.32, 4.62)
const CHORDS := Vector2(-2.15, 0.56)      ## Of a girder: its lower and its upper edge.
const OVER := [Vector3(-34.0, -2.4, -4.75), Vector3(0.0, 8.0, 4.75)]            ## What stands above the canal's side of the bridge goes, counted from its end at the station.
const QUAY_WALLS := [Vector3(-34.0, -9.0, 4.0), Vector3(0.0, 9.0, 16.0)]        ## The wall of the quay beside it is no higher than
const PARAPET := 9.5                      ## this, in the game: the scan has a tree or a lorry there, and the wall climbed up to 3 m above the road.
const APRON := 10.4                       ## The square is paved anew up to there: the scan has a hollow beside the station.
const PAVED := Vector2(-22.0, 45.0)

const CONCRETE := Color(0.58, 0.575, 0.54, 0.3)
const RIB := Color(0.66, 0.655, 0.62, 0.3)
const RIM := Color(0.62, 0.62, 0.59, 0.35)
const RED := Color(0.125, 0.052, 0.040, 0.5)
const TURQUOISE := Color(0.030, 0.175, 0.190, 1.0)
const GREY := Color(0.225, 0.245, 0.250, 0.0)
const STONE := Vector2(ParisLook.LIMESTONE, ParisDetail.SURFACE)
const LIT := Vector2(6.0, 14.0)           ## As LIT and TILED of RailStation, but the lamps are on all day.
const TILED := Vector2(5.0, 14.0)

enum { HOUSE = RailStation.BAYS, UNDER, END, BESIDE, SPAN = BESIDE + SKIRTS }


## From where to where along the line all this reaches: nobody else draws anything beside the tracks there.
static func span(line: RailLine) -> Vector2:
	for i in line.stations.size():
		if RailStation.has(line, i) and RailStation.PLAN[line.stations[i]][0] == RailStation.QUAY:
			var way: float = RailStation.PLAN[line.stations[i]][1]
			var a := line.station_at[i] + way * HALL.y
			var b := line.station_at[i] + way * BRIDGE.y
			return Vector2(minf(a, b), maxf(a, b))
	return Vector2.ZERO


static func pieces() -> PackedVector2Array:
	var out := PackedVector2Array()
	for i in RailStation.BAYS:
		out.append(Vector2(-RailStation.LONG + i * BAY, -RailStation.LONG + (i + 1) * BAY))
	out.append(HALL)
	out.append(Vector2(NARROW, DOWN))
	out.append(Vector2(BRIDGE.y, -RailStation.LONG))
	for k in SKIRTS:
		out.append(Vector2(lerpf(NECK, HALL.y, float(k) / SKIRTS), lerpf(NECK, HALL.y, float(k + 1) / SKIRTS)))
	for k in SPANS:
		out.append(Vector2(lerpf(BRIDGE.x, BRIDGE.y, float(k) / SPANS), lerpf(BRIDGE.x, BRIDGE.y, float(k + 1) / SPANS)))
	return out


static func add(p: RailPen, piece: int, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var x := pieces()[piece]
	match piece:
		HOUSE:
			_house(p, seen, solid)
		UNDER:
			_passage(p, seen, solid)
		END:
			_abutment(p, x.x, x.y, seen, solid)
		_:
			if piece < HOUSE:
				_bay(p, piece, seen, solid)
			elif piece < SPAN:
				RailTrench._rim(p, 1.0, x.x, x.y, seen, solid)
				_ground(p, 1.0, x.x, x.y, RailTrench.FAR - 0.05, seen, solid)
			else:
				_bridge(p, x.x, x.y, piece - SPAN, seen, solid)


## The survey's quay walls lead across the tracks of the bridge, because it only knows walls from above. They are part of a chunk's ground.
static func clear(line: RailLine, station: int, d: Dictionary, shift: Vector3) -> void:
	var p := RailStation.pen(line, station, shift)
	var ahead := p.at(BRIDGE.y, 0.0, 0.0) - p.at(BRIDGE.x, 0.0, 0.0)
	ahead.y = 0.0
	ahead = ahead.normalized()
	var at := Transform3D(Basis(ahead, Vector3.UP, ahead.cross(Vector3.UP)), p.at(BRIDGE.y, 0.0, 0.0))
	var back := at.affine_inverse()
	var v: PackedVector3Array = d["v"]
	var index: PackedInt32Array = d["i"]
	for i in int(d["ground"]) * 3:
		var q := back * v[index[i]]
		if v[index[i]].y > PARAPET and _within(q, QUAY_WALLS):
			v[index[i]].y = PARAPET
	d["v"] = v
	RailCut.open(d, at, OVER)


## Where the hall has a floor of its own: the pavement that RailPlots lays in place of the survey's house came through it.
static func floors(line: RailLine, station: int) -> Array[RailCut.Hole]:
	var out: Array[RailCut.Hole] = []
	var p := RailStation.pen(line, station, Vector3.ZERO)
	for x: Vector2 in [HALL, Vector2(NECK, HALL.x)]:
		var h := RailCut.Hole.new()
		for q: Vector2 in [Vector2(x.x, -TRACK), Vector2(x.y, -TRACK), Vector2(x.y, -OUT), Vector2(x.x, -OUT)]:
			var at := p.at(q.x, 0.0, q.y)
			h.corners.append(Vector2(at.x, at.z))
		out.append(h)
	return out


static func _within(q: Vector3, box: Array) -> bool:
	return q.clamp(box[0], box[1]) == q


## The fence on the wall beside the hall, on the side of the river: rows of a chunk's "rails".
static func railing(p: RailPen, piece: int) -> PackedFloat32Array:
	if piece >= BESIDE and piece < SPAN:
		var x := pieces()[piece]
		return RailTrench.rim_railing(p, 1.0, x.x, x.y)
	return PackedFloat32Array()


## Where the way comes up through the platform by the river.
static func well(p: RailPen) -> Vector2:
	return Vector2(PASSAGE.x - (RailStation.LEVEL - RailTrench.rel(p, PASSAGE.x, DEEP)) / RailStation.SLOPE, PASSAGE.x)


## Where the steps from the platform by the square end in the hall.
static func top(p: RailPen) -> float:
	return NECK + (RailTrench.rel(p, NECK + 2.6, FLOOR) - RailStation.LEVEL) / RailStation.SLOPE


## A wall from a to b (x and z) between heights in the game, seen from the side that `hint` looks to: also what one runs into.
static func _face(p: RailPen, to: Array[MeshBuilder], a: Vector2, b: Vector2, low: float, high: float, hint: Vector3, tint: Color, finish: Vector2) -> void:
	for k in to.size():
		p.quad(to[k], Vector3(a.x, RailTrench.rel(p, a.x, low), a.y), Vector3(b.x, RailTrench.rel(p, b.x, low), b.y), Vector3(b.x, RailTrench.rel(p, b.x, high), b.y), Vector3(a.x, RailTrench.rel(p, a.x, high), a.y),
			hint, tint, finish if k == 0 else STONE)


## A level floor or ceiling from x0 to x1 and from z0 to z1.
static func _flat(p: RailPen, to: Array[MeshBuilder], x0: float, x1: float, z0: float, z1: float, y: float, up: bool, tint: Color, finish: Vector2) -> void:
	for k in to.size():
		p.quad(to[k], Vector3(x0, RailTrench.rel(p, x0, y), z0), Vector3(x1, RailTrench.rel(p, x1, y), z0), Vector3(x1, RailTrench.rel(p, x1, y), z1), Vector3(x0, RailTrench.rel(p, x0, y), z1),
			Vector3.UP if up else Vector3.DOWN, tint, finish if k == 0 else STONE)


## Tiles with a dark plinth where they stand on a floor.
static func _tiles(p: RailPen, to: Array[MeshBuilder], a: Vector2, b: Vector2, low: float, high: float, hint: Vector3, plinth := true) -> void:
	_face(p, to, a, b, low, high, hint, RailStation.TILES, TILED)
	if plinth:
		var out := Vector2(hint.x, hint.z).normalized() * 0.012
		var on := (b - a).normalized() * 0.012          # so that two of them meet around a corner
		_face(p, [to[0]], a - on + out, b + on + out, low, low + 0.2, hint, RailStation.PLINTH, LIT)


static func _bay(p: RailPen, i: int, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var a := -RailStation.LONG + i * BAY
	var b := a + BAY
	var first := i == 0
	var last := i == RailStation.BAYS - 1
	var ends := (RailPen.START if first else 0) | (RailPen.END if last else 0)
	var inside := RailStation.INSIDE
	var outside := RailStation.OUTSIDE
	var level := RailStation.LEVEL
	for side: float in [-1.0, 1.0]:
		if side > 0.0 and b > NARROW:
			_beside_well(p, a, b, ends, seen, solid)
		else:
			RailStation.platform(p, side, a, b, ends, seen, solid)
		p.box(seen, side, a, b, inside, outside, level, level + 0.24, RailStation.PLINTH, RailStation.LIT, RailPen.NEAR)
		p.box(seen, side, a, b, inside, outside, level + 0.24, 3.42, RailStation.TILES, RailStation.TILED, RailPen.NEAR)
		p.box(seen, side, a, b, inside, outside, 3.42, RailStation.WALL_TOP, RailStation.PANEL, RailStation.LIT, RailPen.NEAR)
		p.box(solid, side, a, b, inside, outside, level, RailStation.WALL_TOP, RailStation.TILES, STONE, RailPen.NEAR | ends)
		# Outside: stone up to the platform, concrete above it.
		var low := minf(RailTrench.rel(p, a, RailTrench.street(p, a, side * 8.1)), RailTrench.rel(p, b, RailTrench.street(p, b, side * 8.1))) - 0.6
		p.box(solid, side, a, b, inside, outside, minf(low, level), RailStation.WALL_TOP, RailStation.TILES, STONE, RailPen.FAR | ends)
		if low < level:
			p.box(seen, side, a, b, inside, outside + 0.04, low, level, RailCut.WALL, STONE, RailPen.FAR | RailPen.TOP | ends)
		p.box(seen, side, a, b, inside, outside, maxf(low, level), 3.95, CONCRETE, STONE, RailPen.FAR | ends)
		p.box(seen, side, a - 0.09, a + 0.09, outside, outside + 0.07, maxf(low, level), 3.95, RIB, STONE, RailPen.FAR | RailPen.ENDS)
		p.box(seen, side, a, b, inside, outside + 0.06, 3.95, 4.24, RIM, RailStation.PAINT, RailPen.TOP | RailPen.BELOW | RailPen.FAR | ends)
		RailStation._platform_roof(p, side, a, b, i, first or last, seen, solid)
		_ground(p, side, a, b, outside - 0.05, seen, solid)
		if first:
			# The end towards the canal.
			for mb: MeshBuilder in [seen, solid]:
				p.box(mb, side, a - 0.12, a, RailStation.EDGE + 0.1, outside, level, level + 1.1, RIM, STONE, RailPen.TOP | RailPen.SIDES | RailPen.ENDS)
			p.box(seen, side, a - 0.10, a, 4.6, outside, level + 1.1, RailStation.WALL_TOP, RailStation.PANES, RailStation.SHEER, RailPen.ENDS)
			p.box(solid, side, a - 0.10, a, RailStation.EDGE + 0.1, outside, level + 1.1, RailStation.WALL_TOP, RailStation.PANES, STONE, RailPen.ENDS)
			for z: float in [4.6, 6.1, outside - 0.06]:
				p.box(seen, side, a - 0.13, a + 0.02, z - 0.04, z + 0.04, level + 1.1, RailStation.WALL_TOP, RailStation.IRON, RailStation.LIT, RailPen.SIDES | RailPen.ENDS)
		elif last and side > 0.0:
			for mb: MeshBuilder in [seen, solid]:
				p.box(mb, side, b, b + 0.12, 4.55, outside, -0.5, RailStation.WALL_TOP, RailStation.TILES if mb == seen else RIM, RailStation.TILED if mb == seen else STONE, RailPen.START)
				p.box(mb, side, b, b + 0.12, 4.55, outside, -0.5, RailStation.WALL_TOP, CONCRETE, STONE, RailPen.END | RailPen.NEAR)
			RailStation._barrier(p, side, b, seen, solid)
		elif last:
			RailStation._barrier(p, side, b, seen, solid)


## The platform by the river where the stairs come up in it.
static func _beside_well(p: RailPen, a: float, b: float, ends: int, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var open := well(p)
	var from := clampf(open.x, a, b)
	var to := clampf(open.y, a, b)
	var level := RailStation.LEVEL
	var edge := RailStation.EDGE
	p.box(seen, 1.0, a, b, edge, edge + 0.42, level - 0.2, level, RailStation.EDGE_TINT, RailStation.LIT, RailPen.TOP | RailPen.NEAR | ends)
	p.box(seen, 1.0, a, b, edge + 0.10, edge + 0.42, -0.16, level - 0.2, RailStation.DARK, RailStation.LIT, RailPen.NEAR | ends)
	p.box(solid, 1.0, a, b, edge, WELL.x, -0.16, level, RailStation.IRON, STONE, RailPen.NEAR | ends)
	for part: Array in [[a, b, edge, WELL.x], [a, from, WELL.x, RailStation.INSIDE], [to, b, WELL.x, RailStation.INSIDE]]:
		if part[1] > part[0] + 0.001:
			p.box(solid, 1.0, part[0], part[1], part[2], part[3], 0.0, level, RailStation.IRON, STONE, RailPen.TOP)
			p.box(seen, 1.0, part[0], part[1], maxf(part[2], edge + 0.42), part[3], 0.0, level, RailStation.FLOOR_TINT, RailStation.LIT, RailPen.TOP)
	if to > from:
		# A parapet along it.
		for mb: MeshBuilder in [seen, solid]:
			p.box(mb, 1.0, from, to, WELL.x - 0.12, WELL.x, level, level + 1.0, RailStation.TILES, RailStation.TILED if mb == seen else STONE, RailPen.SIDES | (RailPen.START if from > a else 0))
		p.box(seen, 1.0, from, to, WELL.x - 0.15, WELL.x + 0.03, level + 1.0, level + 1.06, RailStation.EDGE_TINT, RailStation.LIT, RailPen.TOP | RailPen.BELOW | RailPen.SIDES | (RailPen.START if from > a else 0))
	if open.y >= a and open.y < b:
		for mb: MeshBuilder in [seen, solid]:
			p.box(mb, 1.0, open.y, open.y + 0.12, WELL.x - 0.12, RailStation.INSIDE, level, level + 1.0, RailStation.TILES, RailStation.TILED if mb == seen else STONE, RailPen.ENDS | RailPen.NEAR)
		p.box(seen, 1.0, open.y - 0.03, open.y + 0.15, WELL.x - 0.15, RailStation.INSIDE, level + 1.0, level + 1.06, RailStation.EDGE_TINT, RailStation.LIT, RailPen.TOP | RailPen.BELOW | RailPen.NEAR | RailPen.ENDS)


## What closes the gap between a wall and the ground that is left: on the side of the square its paving, and by the river the slope as it is.
static func _ground(p: RailPen, side: float, a: float, b: float, near: float, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var square := side < 0.0 and a > PAVED.x - 0.01
	var far := APRON if square else 8.15
	for mb: MeshBuilder in [seen, solid]:
		var c: Array[Vector3] = []
		for q: Vector2 in [Vector2(a, near), Vector2(b, near), Vector2(b, far), Vector2(a, far)]:
			c.append(Vector3(q.x, RailTrench.rel(p, q.x, _square(q.x) + 0.02 if square else RailTrench.street(p, q.x, side * minf(q.y, 8.1)) + 0.01), side * q.y))
		p.quad(mb, c[0], c[1], c[2], c[3], Vector3.UP, RailTrench.PAVING, RailTrench.PAVED)


## The height of the square along the station: it rises by a hand or two in its middle.
static func _square(x: float) -> float:
	return SQUARE + 0.27 * maxf(0.0, 1.0 - absf(x - 13.0) / 22.0) + 0.10 * clampf(-x / 10.0, 0.0, 1.0)


# --- The hall ---

static func _house(p: RailPen, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var both: Array[MeshBuilder] = [seen, solid]
	var a := HALL.x
	var b := HALL.y
	var neck := NECK
	var inner := RailStation.INSIDE
	var outer := RailStation.OUTSIDE
	var up := top(p)
	var floor_tint := RailStation.FLOOR_TINT
	# The floor, open over the stairs. Pieces that meet have the same corners, or there is a hairline between them.
	var rows := [IN, DIVIDE.x, DIVIDE.y, inner, OUT]
	for k in 4:
		for x: Vector2 in [Vector2(DOWN, b), Vector2(a, DOWN), Vector2(up, a)].slice(0, [1, 2, 3, 2][k]):
			_flat(p, both, x.x, x.y, -rows[k], -rows[k + 1], FLOOR, true, floor_tint, LIT)
	_flat(p, both, DOOR.x, DOOR.y, -OUT + 0.04, -SHELL - 0.25, FLOOR - 0.002, true, RailStation.EDGE_TINT, LIT)
	var steps := seen.size()
	RailStation._steps(p, -1.0, DIVIDE.y, inner, neck, RailStation.LEVEL, up, RailTrench.rel(p, up, FLOOR), seen, solid)
	RailStation._steps(p, -1.0, IN, DIVIDE.x, DOWN, RailTrench.rel(p, DOWN, FLOOR), PASSAGE.y, RailTrench.rel(p, PASSAGE.y, DEEP), seen, solid)
	RailStation.indoors(seen, steps)
	# The ceiling.
	_flat(p, both, a, b, -IN, -OUT, CEILING, false, RailStation.TILES * Color(0.92, 0.92, 0.92, 0.8), LIT)
	_flat(p, both, neck, a, -IN, -inner, CEILING, false, RailStation.TILES * Color(0.92, 0.92, 0.92, 0.8), LIT)
	# Inner walls.
	var south := Vector3.RIGHT
	var north := Vector3.LEFT
	var left := Vector3.BACK               # to the tracks
	var right := Vector3.FORWARD           # to the square
	_tiles(p, both, Vector2(PASSAGE.y, -IN), Vector2(DOWN, -IN), DEEP - 0.1, CEILING, right, false)
	_tiles(p, both, Vector2(DOWN, -IN), Vector2(b, -IN), FLOOR, CEILING, right)
	_tiles(p, both, Vector2(b, -IN), Vector2(b, -OUT), FLOOR, CEILING, north)
	_tiles(p, both, Vector2(a, -outer), Vector2(a, -OUT), FLOOR, CEILING, south)
	_tiles(p, both, Vector2(a, -inner), Vector2(a, -outer), FLOOR, CEILING, south)
	_tiles(p, both, Vector2(a, -OUT), Vector2(DOOR.x, -OUT), FLOOR, CEILING, left)
	_tiles(p, both, Vector2(DOOR.y, -OUT), Vector2(b, -OUT), FLOOR, CEILING, left)
	_tiles(p, both, Vector2(DOOR.x, -OUT), Vector2(DOOR.y, -OUT), FLOOR + DOOR_HIGH, CEILING, left, false)
	_tiles(p, both, Vector2(neck, -inner), Vector2(a, -inner), SQUARE - 1.5, CEILING, left, false)
	# Between the stairs and the way to the platform: a wall in the narrow part, a parapet in the hall.
	_tiles(p, both, Vector2(PASSAGE.y, -DIVIDE.x), Vector2(a, -DIVIDE.x), DEEP - 0.1, CEILING, left, false)
	_tiles(p, both, Vector2(neck, -DIVIDE.y), Vector2(a, -DIVIDE.y), SQUARE - 1.5, CEILING, right, false)
	_tiles(p, both, Vector2(a, -DIVIDE.x), Vector2(a, -DIVIDE.y), FLOOR, CEILING, south, false)
	_tiles(p, both, Vector2(a, -DIVIDE.x), Vector2(DOWN, -DIVIDE.x), DEEP - 0.1, FLOOR + 1.0, left, false)
	_tiles(p, both, Vector2(a, -DIVIDE.y), Vector2(DOWN, -DIVIDE.y), FLOOR, FLOOR + 1.0, right)
	_tiles(p, both, Vector2(DOWN, -DIVIDE.x), Vector2(DOWN, -DIVIDE.y), FLOOR, FLOOR + 1.0, south)
	_flat(p, [seen], a, DOWN, -DIVIDE.x + 0.02, -DIVIDE.y - 0.02, FLOOR + 1.0, true, RailStation.EDGE_TINT, LIT)
	# Over the foot of the stairs, with a window through which one sees the platform.
	for k in 4:
		var row: Array = [[-IN, -DIVIDE.x, LOW, FLOOR - 0.3], [-IN, -4.55, FLOOR - 0.3, FLOOR + 1.4], [-5.60, -DIVIDE.x, FLOOR - 0.3, FLOOR + 1.4], [-IN, -DIVIDE.x, FLOOR + 1.4, CEILING]][k]
		_tiles(p, [seen], Vector2(PASSAGE.y, row[0]), Vector2(PASSAGE.y, row[1]), row[2], row[3], south, false)
	_face(p, [seen], Vector2(PASSAGE.y - 0.05, -4.55), Vector2(PASSAGE.y - 0.05, -5.60), FLOOR - 0.3, FLOOR + 1.4, south, RailStation.PANES, RailStation.SHEER)
	_face(p, [solid], Vector2(PASSAGE.y, -IN), Vector2(PASSAGE.y, -DIVIDE.x), LOW, CEILING, south, RailStation.TILES, STONE)
	# The end of the platform: a wall beside the steps.
	var platform := RailTrench.platform(p) - 0.6
	_face(p, both, Vector2(neck, -4.50), Vector2(neck, -DIVIDE.y), platform, FLOOR - 0.3, north, RailStation.TILES, RailStation.TILED)
	_face(p, both, Vector2(neck, -4.50), Vector2(neck, -DIVIDE.y), FLOOR + 1.4, ROOF, north, RailStation.TILES, RailStation.TILED)
	_face(p, both, Vector2(neck, -4.50), Vector2(neck, -DIVIDE.y), FLOOR - 0.3, FLOOR + 1.4, north, RailStation.PANES, RailStation.SHEER)
	_face(p, both, Vector2(neck, -DIVIDE.y), Vector2(neck, -outer), CEILING - 0.02, ROOF, north, RailStation.PANEL, RailStation.PAINT)
	# The outer walls: ribs of concrete from the tracks up.
	_ribbed(p, both, Vector2(neck, -TRACK), Vector2(b, -TRACK), RailTrench.platform(p) - RailStation.LEVEL - 1.3, left)
	_ribbed(p, both, Vector2(b, -TRACK), Vector2(b, -SHELL), SQUARE - 3.6, south)
	_ribbed(p, both, Vector2(a, -outer), Vector2(a, -SHELL), SQUARE - 1.0, north)
	_ribbed(p, both, Vector2(neck, -outer), Vector2(a, -outer), SQUARE - 1.0, right)
	_ribbed(p, both, Vector2(a, -SHELL), Vector2(DOOR.x, -SHELL), SQUARE - 0.5, right)
	_ribbed(p, both, Vector2(DOOR.y, -SHELL), Vector2(b, -SHELL), SQUARE - 0.5, right)
	_ribbed(p, both, Vector2(DOOR.x, -SHELL), Vector2(DOOR.y, -SHELL), FLOOR + DOOR_HIGH, right)
	_face(p, both, Vector2(neck, -TRACK), Vector2(neck, -4.55), platform + 0.6, ROOF, north, CONCRETE, STONE)
	# The door: its sides, and what hangs over it.
	for x: float in [DOOR.x, DOOR.y]:
		_face(p, both, Vector2(x, -OUT), Vector2(x, -SHELL), FLOOR - 0.1, FLOOR + DOOR_HIGH, south if x == DOOR.x else north, RIM, STONE)
	_flat(p, both, DOOR.x, DOOR.y, -OUT, -SHELL, FLOOR + DOOR_HIGH, false, RIM, STONE)
	# Three tall panes in turquoise beside it.
	for k in 3:
		var x := 47.9 + k * 1.35
		_face(p, [seen], Vector2(x, -SHELL - 0.11), Vector2(x + 1.05, -SHELL - 0.11), FLOOR + 0.35, CEILING - 0.35, right, TURQUOISE, RailStation.SHEER)
		for e: float in [x - 0.05, x + 1.05]:
			p.box(seen, -1.0, e, e + 0.05, SHELL, SHELL + 0.13, RailTrench.rel(p, e, FLOOR + 0.30), RailTrench.rel(p, e, CEILING - 0.30), RIM, RailStation.PAINT, RailPen.FAR | RailPen.ENDS)
	# The roof, red-brown with a white rim.
	for q: Vector4 in [Vector4(neck - 0.1, a, TRACK - 0.25, outer + 0.3), Vector4(a, b + 0.35, TRACK - 0.25, SHELL + 0.45)]:
		_flat(p, both, q.x, q.y, -q.z, -q.w, ROOF, true, RED, Vector2(ParisLook.ZINC, ParisDetail.SURFACE))
		_flat(p, [seen], q.x, q.y, -q.z, -q.w, CEILING + 0.03, false, RIM, STONE)
		for z: float in [q.z, q.w]:
			_face(p, both, Vector2(q.x, -z), Vector2(q.y, -z), CEILING + 0.03, ROOF + 0.03, left if z == q.z else right, RIM, RailStation.PAINT)
		_face(p, both, Vector2(q.y, -q.z), Vector2(q.y, -q.w), CEILING + 0.03, ROOF + 0.03, south, RIM, RailStation.PAINT)
		_face(p, both, Vector2(q.x, -q.z), Vector2(q.x, -q.w), CEILING + 0.03, ROOF + 0.03, north, RIM, RailStation.PAINT)
	_counters(p, seen, solid)


## The gates across the hall, and the ticket office with its back to the south wall.
static func _counters(p: RailPen, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var y := RailTrench.rel(p, GATES, FLOOR)
	var steel := Color(0.33, 0.335, 0.33, 0.6)
	for z in gates():
		p.box(seen, -1.0, GATES - 0.5, GATES + 0.5, z - 0.11, z + 0.11, y - 0.02, y + 0.98, steel, LIT, RailPen.TOP | RailPen.SIDES | RailPen.ENDS)
		p.box(seen, -1.0, GATES - 0.51, GATES + 0.51, z - 0.12, z + 0.12, y + 0.80, y + 0.88, Color(0.42, 0.18, 0.02, 0.6), LIT, RailPen.SIDES | RailPen.ENDS)
		p.pointed(solid, GATES, -z, 0.52, 0.12, false, y - 0.05, y + 1.5, steel, STONE)
	y = RailTrench.rel(p, OFFICE.x, FLOOR)
	var green := Color(0.055, 0.105, 0.075, 0.5)
	var faces := RailPen.SIDES | RailPen.START
	p.box(seen, -1.0, OFFICE.x, OFFICE.y, OFFICE_Z.x, OFFICE_Z.y, y - 0.05, y + 1.02, green, LIT, faces)
	p.box(seen, -1.0, OFFICE.x, OFFICE.y, OFFICE_Z.x, OFFICE_Z.y, y + 1.02, y + 1.95, Color(0.34, 0.36, 0.30, 1.0), LIT, faces)
	p.box(seen, -1.0, OFFICE.x - 0.05, OFFICE.y, OFFICE_Z.x - 0.05, OFFICE_Z.y + 0.05, y + 1.95, y + 2.32, green, LIT, faces | RailPen.TOP | RailPen.BELOW)
	p.box(seen, -1.0, OFFICE.x - 0.22, OFFICE.x, OFFICE_Z.x + 0.3, OFFICE_Z.y - 0.3, y + 0.98, y + 1.03, Color(0.10, 0.055, 0.03, 0.5), LIT, faces | RailPen.TOP | RailPen.BELOW)
	for z: float in [OFFICE_Z.x + 0.95, OFFICE_Z.y - 0.95]:
		p.box(seen, -1.0, OFFICE.x - 0.012, OFFICE.x, z - 0.42, z + 0.42, y + 1.08, y + 1.82, Color(0.04, 0.045, 0.045, 0.9), LIT, RailPen.START)
	p.box(solid, -1.0, OFFICE.x, OFFICE.y, OFFICE_Z.x, OFFICE_Z.y, y - 0.05, y + 2.6, green, STONE, faces)
	# Two doors of the staff in the wall that one passes on the way to the trains.
	for x: float in [46.3, 48.1]:
		p.box(seen, -1.0, x - 0.45, x + 0.45, OUT - 0.02, OUT, RailTrench.rel(p, x, FLOOR), RailTrench.rel(p, x, FLOOR + 2.05), Color(0.10, 0.165, 0.15, 0.5), LIT, RailPen.NEAR | RailPen.TOP | RailPen.ENDS)


## Where the boxes between the gates stand (z). One goes through between them.
static func gates() -> PackedFloat32Array:
	return PackedFloat32Array([5.60, 6.82, 8.04, 9.26])


## A wall of concrete with upright ribs up to the roof.
static func _ribbed(p: RailPen, to: Array[MeshBuilder], a: Vector2, b: Vector2, low: float, hint: Vector3) -> void:
	_face(p, to, a, b, low, CEILING + 0.05, hint, CONCRETE, STONE)
	var n := maxi(roundi(a.distance_to(b) / 0.46), 1)
	var way := (b - a) / n
	var out := Vector2(hint.x, hint.z).normalized() * 0.07
	var from := maxf(low, SQUARE + 0.1)
	for k in n:
		var q := a + way * (k + 0.24)
		var r := a + way * (k + 0.76)
		_face(p, [to[0]], q + out, r + out, from, CEILING + 0.05, hint, RIB, STONE)
		_face(p, [to[0]], q, q + out, from, CEILING + 0.05, -Vector3(way.x, 0.0, way.y), CONCRETE, STONE)
		_face(p, [to[0]], r, r + out, from, CEILING + 0.05, Vector3(way.x, 0.0, way.y), CONCRETE, STONE)


# --- Below the rails ---

static func _passage(p: RailPen, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var both: Array[MeshBuilder] = [seen, solid]
	var a := PASSAGE.x
	var b := PASSAGE.y
	var near := -DIVIDE.x
	var far := WELL.y
	_flat(p, both, a, b, near, far, DEEP, true, RailStation.FLOOR_TINT, LIT)
	_flat(p, both, a, b, near, far, LOW, false, RailStation.TILES * Color(0.92, 0.92, 0.92, 0.8), LIT)
	_tiles(p, both, Vector2(b, -IN), Vector2(b, far), DEEP, LOW, Vector3.LEFT)
	_tiles(p, both, Vector2(a, near), Vector2(a, WELL.x), DEEP, LOW, Vector3.RIGHT)
	_tiles(p, both, Vector2(a, near), Vector2(b, near), DEEP, LOW, Vector3.BACK)
	_tiles(p, both, Vector2(a, far), Vector2(b, far), DEEP, LOW, Vector3.FORWARD)
	# Up to the platform by the river.
	var open := well(p)
	var steps := seen.size()
	RailStation._steps(p, 1.0, WELL.x, WELL.y, open.y, RailTrench.rel(p, open.y, DEEP), open.x, RailStation.LEVEL, seen, solid)
	RailStation.indoors(seen, steps)
	var level := RailStation.LEVEL
	for q: Array in [[WELL.x, Vector3.BACK], [WELL.y, Vector3.FORWARD]]:
		for mb in both:
			p.quad(mb, Vector3(open.x, level - 0.3, q[0]), Vector3(open.y, RailTrench.rel(p, open.y, DEEP - 0.1), q[0]), Vector3(open.y, level, q[0]), Vector3(open.x, level, q[0]), q[1], RailStation.TILES, TILED if mb == seen else STONE)
	# The wall above the passage, under the parapet at its end.
	_face(p, both, Vector2(open.y, WELL.x), Vector2(open.y, WELL.y), LOW, RailTrench.platform(p) - 0.2, Vector3.LEFT, RailStation.TILES, TILED)
	# Rails for the hands.
	for z: float in [WELL.x + 0.07, WELL.y - 0.07]:
		p.slant(seen, 1.0, open.x, open.y, z - 0.025, z + 0.025, level + 0.88, level + 0.93, RailTrench.rel(p, open.y, DEEP + 0.90), RailTrench.rel(p, open.y, DEEP + 0.95), RailStation.IRON, LIT, RailPen.ALL)
	for z: float in [IN + 0.07, DIVIDE.x - 0.07]:
		p.slant(seen, -1.0, b, DOWN, z - 0.025, z + 0.025, RailTrench.rel(p, b, DEEP + 0.90), RailTrench.rel(p, b, DEEP + 0.95), RailTrench.rel(p, DOWN, FLOOR + 0.90), RailTrench.rel(p, DOWN, FLOOR + 0.95), RailStation.IRON, LIT, RailPen.ALL)


# --- The bridge ---

## The wall of the quay below the end of the platforms, with the posts at the beginning of the bridge.
static func _abutment(p: RailPen, a: float, b: float, seen: MeshBuilder, solid: MeshBuilder) -> void:
	for mb: MeshBuilder in [seen, solid]:
		p.box(mb, 1.0, a, b, -RailStation.OUTSIDE - 0.2, RailStation.OUTSIDE + 0.2, -11.5, RailCut.FLOOR, RailCut.WALL, STONE, RailPen.START | RailPen.SIDES)
		for side: float in [-1.0, 1.0]:
			p.box(mb, side, a, b, RailTrench.BED, RailStation.OUTSIDE + 0.2, RailCut.FLOOR, 0.35, RailCut.WALL, STONE, RailPen.TOP | RailPen.SIDES | RailPen.START)
	for side: float in [-1.0, 1.0]:
		_post(p, side, a + 0.65, seen, solid)
		_post(p, side, BRIDGE.x - 0.65, seen, solid)
	# And the other end of it.
	var x := BRIDGE.x
	for mb: MeshBuilder in [seen, solid]:
		p.box(mb, 1.0, x - 2.0, x, -5.4, 5.4, -9.5, -1.0, RailCut.WALL, STONE, RailPen.END | RailPen.SIDES | RailPen.TOP)
		for side: float in [-1.0, 1.0]:
			p.box(mb, side, x - 2.0, x, 4.3, 5.4, -1.0, 0.35, RailCut.WALL, STONE, RailPen.ALL & ~RailPen.BELOW)


## A post of dressed stone with a ball on it.
static func _post(p: RailPen, side: float, x: float, seen: MeshBuilder, solid: MeshBuilder) -> void:
	const Z := 5.05
	for mb: MeshBuilder in [seen, solid]:
		p.box(mb, side, x - 0.44, x + 0.44, Z - 0.44, Z + 0.44, 0.3, 3.05, RailStation.PALE, STONE, RailPen.SIDES | RailPen.ENDS | RailPen.TOP)
	for row: Array in [[0.54, 0.3, 0.75], [0.50, 2.30, 2.42], [0.58, 3.05, 3.24], [0.36, 3.24, 3.40]]:
		p.box(seen, side, x - row[0], x + row[0], Z - row[0], Z + row[0], row[1], row[2], RailStation.PALE, STONE, RailPen.ALL)
	const RINGS := 4
	const PARTS := 8
	for r in RINGS:
		var u := Vector2.from_angle(-PI * 0.5 + PI * r / RINGS) * 0.27
		var v := Vector2.from_angle(-PI * 0.5 + PI * (r + 1) / RINGS) * 0.27
		for k in PARTS:
			var c0 := Vector2.from_angle(TAU * k / PARTS)
			var c1 := Vector2.from_angle(TAU * (k + 1) / PARTS)
			var m := (c0 + c1) * 0.5
			var at := Vector3(x, 3.64, side * Z)
			p.quad(seen, at + Vector3(c0.x * u.x, u.y, c0.y * u.x), at + Vector3(c1.x * u.x, u.y, c1.y * u.x), at + Vector3(c1.x * v.x, v.y, c1.y * v.x), at + Vector3(c0.x * v.x, v.y, c0.y * v.x),
				Vector3(m.x, (u.y + v.y) * 2.0, m.y), RailStation.PALE, STONE)


## A piece of the bridge between two uprights of its girders.
static func _bridge(p: RailPen, a: float, b: float, k: int, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var paint := RailStation.PAINT
	var around := RailPen.TOP | RailPen.BELOW | RailPen.SIDES
	p.box(seen, 1.0, a, b, -GIRDER.x, GIRDER.x, -0.55, RailCut.FLOOR, GREY, paint, RailPen.TOP | RailPen.BELOW)
	p.box(solid, 1.0, a, b, -GIRDER.y, GIRDER.y, CHORDS.x, RailCut.FLOOR, GREY, STONE, RailPen.TOP | RailPen.BELOW | RailPen.SIDES)
	for x: float in [a + 0.5, a + 2.5]:
		p.box(seen, 1.0, x - 0.09, x + 0.09, -GIRDER.x, GIRDER.x, -1.15, -0.55, GREY, paint, RailPen.BELOW | RailPen.ENDS)
	for side: float in [-1.0, 1.0]:
		var near := GIRDER.x
		var far := GIRDER.y
		p.box(seen, side, a, b, near - 0.10, far + 0.10, CHORDS.y - 0.13, CHORDS.y, GREY, paint, around)
		p.box(seen, side, a, b, near + 0.05, far - 0.05, CHORDS.y - 0.46, CHORDS.y - 0.13, GREY * 0.85, paint, RailPen.SIDES)
		p.box(seen, side, a, b, near - 0.10, far + 0.10, CHORDS.x, CHORDS.x + 0.13, GREY, paint, around)
		p.box(seen, side, a, b, near + 0.05, far - 0.05, CHORDS.x + 0.13, CHORDS.x + 0.46, GREY * 0.85, paint, RailPen.SIDES)
		var low := CHORDS.x + 0.42
		var high := CHORDS.y - 0.42
		for half in 2:
			var u := lerpf(a, b, half * 0.5)
			var v := lerpf(a, b, half * 0.5 + 0.5)
			p.box(seen, side, u, u + 0.24, near, far, low, high, GREY, paint, RailPen.SIDES | RailPen.ENDS)
			# The braces lean towards the middle of the bridge, and cross there.
			var first := k * 2 + half < SPANS
			if first or k * 2 + half == SPANS:
				p.slant(seen, side, u + 0.24, v, near + 0.07, near + 0.13, high - 0.26, high, low, low + 0.26, GREY, paint, around)
			if not first or k * 2 + half == SPANS - 1:
				p.slant(seen, side, u + 0.24, v, far - 0.13, far - 0.07, low, low + 0.26, high - 0.26, high, GREY, paint, around)
	if k == SPANS - 1:
		for side: float in [-1.0, 1.0]:
			p.box(seen, side, b - 0.2, b, GIRDER.x, GIRDER.y, CHORDS.x + 0.42, CHORDS.y - 0.42, GREY, paint, RailPen.SIDES | RailPen.ENDS)


# --- What one sees from close by, and on foot ---

static func add_fittings(p: RailPen, title: String, piece: int, mb: MeshBuilder) -> void:
	const SIGN := RailStation.SIGN
	if piece < HOUSE:
		var a := -RailStation.LONG + piece * BAY
		for side: float in [-1.0, 1.0]:
			RailStation.furnish(p, piece, RailStation.BAYS, a + BAY * 0.5, side, 4.95, title, mb, BAY, side < 0.0 or a + BAY < NARROW)
		if piece == RailStation.BAYS - 1:
			var y := RailTrench.rel(p, NECK, CEILING - 0.3)
			p.sign_at(mb, "SORTIE", NECK - 0.03, y, -6.7, 1.30, 0.31, Vector2(-1.0, 0.0), 0.8, SIGN)
			p.sign_at(mb, "SORTIE", NECK - 0.03, 3.05, 6.6, 1.30, 0.31, Vector2(-1.0, 0.0), 0.8, SIGN)
			for side: float in [-1.0, 1.0]:
				p.sign_at(mb, "PASSAGE INTERDIT", NECK - 0.07, RailStation.LEVEL + 1.28, side * 3.85, 0.95, 0.23, Vector2(-1.0, 0.0), 0.8, SIGN)
		return
	var before := mb.size()
	if piece == HOUSE:
		var over := func(x: float, y: float) -> float: return RailTrench.rel(p, x, FLOOR + y)
		p.sign_at(mb, "METROPOLITAIN", 54.0, over.call(54.0, 2.72), -SHELL - 0.12, 2.5, 0.227, Vector2(0.0, -1.0), 0.7, SIGN)
		p.sign_at(mb, title, 54.0, over.call(54.0, 2.47), -SHELL - 0.12, 1.35, 0.246, Vector2(0.0, -1.0), 0.7, SIGN)
		p.sign_at(mb, "SORTIE", 54.0, over.call(54.0, 2.44), -OUT + 0.03, 1.0, 0.24, Vector2(0.0, 1.0), 0.8, SIGN)
		p.sign_at(mb, "GUICHET", OFFICE.x - 0.07, over.call(OFFICE.x, 2.135), -(OFFICE_Z.x + OFFICE_Z.y) * 0.5, 1.2, 0.29, Vector2(-1.0, 0.0), 0.8, SIGN)
		p.sign_at(mb, RailStation._bound_for(p, 1.0), 46.4, over.call(46.4, 2.35), -5.05, 1.35, 0.247, Vector2(1.0, 0.0), 0.8, SIGN)
		p.sign_at(mb, RailStation._bound_for(p, -1.0), 46.4, over.call(46.4, 2.35), -6.70, 1.35, 0.247, Vector2(1.0, 0.0), 0.8, SIGN)
		p.sign_at(mb, "plan " + p.line.name, 52.4, over.call(52.4, 1.65), -IN - 0.03, 3.6, 0.226, Vector2(0.0, -1.0), 0.9, SIGN)
		p.sign_at(mb, "poster_%d" % (hash(title) % StationSigns.POSTERS), 46.9, over.call(46.9, 1.45), -IN - 0.03, 2.9, 2.04, Vector2(0.0, -1.0), 0.85, RailStation.PAPER)
		for q: Vector2 in [Vector2(47.4, 8.3), Vector2(47.4, 5.05), Vector2(52.2, 7.2), Vector2(54.8, 7.2), Vector2(52.2, 9.4), Vector2(54.8, 5.2), Vector2(43.0, 6.7), Vector2(40.0, 6.7), Vector2(42.4, 5.05)]:
			RailStation._tube(p, mb, q.x, over.call(q.x, CEILING - FLOOR - 0.11), -q.y, q.x > 45.0, -100.0)
	elif piece == UNDER:
		var y := RailTrench.rel(p, 37.7, LOW - 0.11)
		for z: float in [-4.4, -1.5, 1.5, 4.4, 6.7]:
			RailStation._tube(p, mb, 37.7, y, z, true, -100.0)
		p.sign_at(mb, RailStation._bound_for(p, 1.0), PASSAGE.y - 0.03, y - 0.45, 6.6, 1.6, 0.292, Vector2(-1.0, 0.0), 0.8, SIGN)
		p.sign_at(mb, "SORTIE", PASSAGE.x + 0.03, y - 0.45, -5.0, 1.30, 0.31, Vector2(1.0, 0.0), 0.8, SIGN)
		p.sign_at(mb, "poster_%d" % ((hash(title) + 3) % StationSigns.POSTERS), PASSAGE.x + 0.03, y - 0.98, 0.0, 2.2, 1.55, Vector2(1.0, 0.0), 0.85, RailStation.PAPER)
	RailStation.lamps_on(mb, before)


## From before the door to the end of a platform.
static func way_up(p: RailPen, side: float) -> Array[Vector3]:
	var at: Array[Vector3] = []
	var on := func(x: float, y: float, z: float) -> Vector3: return Vector3(x, RailTrench.rel(p, x, y), z)
	at.append(on.call(54.0, SQUARE, -SHELL - 2.0))
	at.append(on.call(54.0, FLOOR, -OUT + 0.4))
	if side < 0.0:
		var up := top(p)
		at.append(on.call(GATES + 1.0, FLOOR, -7.43))
		at.append(on.call(GATES - 1.0, FLOOR, -7.43))
		at.append(on.call(HALL.x, FLOOR, -6.68))
		at.append(on.call(up, FLOOR, -6.68))
		at.append(Vector3(NECK, RailStation.LEVEL, -6.68))
		at.append(Vector3(NECK - 1.2, RailStation.LEVEL, -6.0))
		return at
	var open := well(p)
	at.append(on.call(GATES + 1.0, FLOOR, -5.02))
	at.append(on.call(DOWN, FLOOR, -5.05))
	at.append(on.call(PASSAGE.y, DEEP, -5.05))
	at.append(on.call(PASSAGE.x + 1.1, DEEP, -5.0))
	at.append(on.call(PASSAGE.x + 1.1, DEEP, 6.65))
	at.append(on.call(PASSAGE.x, DEEP, 6.70))
	at.append(Vector3(open.x, RailStation.LEVEL, 6.70))
	at.append(Vector3(open.x - 1.2, RailStation.LEVEL, 6.3))
	at.append(Vector3(NARROW - 1.8, RailStation.LEVEL, 5.35))
	return at
