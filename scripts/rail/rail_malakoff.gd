class_name RailMalakoff
## Malakoff-Rue Étienne Dolet, the last station of line 13 on our map (1976): two platforms on the bank beside the railway, 7 m above the street, each under a roof of white slats that hangs over from the wall behind it. One goes in
## at the corner of Rue Guy Môquet, by a hall at the foot of the bank. From there a passage leads below both tracks, and stairs come up through each platform.
## Drawn after photos of today (research folder, Metro/Malakoff-Rue Étienne Dolet): the walls of upright white tiles, the blue benches with Motte's seats, the blue beam with the ochre board along the roofs and the hall with
## its dark ceiling look like those of the seventies. The turquoise of the walls on the street is younger: the sheets with the narrow ribs were blue. What is made up: where the gates and the ticket office stand.
## Everything is counted along RailPen's axes, with x towards Châtillon, where the street passes below the line. The hall is on the right of the line. The rails lie level here, so all heights count from them.

const INSIDE := RailStation.INSIDE
const OUTSIDE := RailStation.OUTSIDE
const LEVEL := RailStation.LEVEL
const LONG := RailStation.LONG
const BAY := 4.0

const FLOOR := -7.12                      ## Of the hall and of the passage.
const PASSAGE := Vector2(36.20, 39.35)    ## The passage below the tracks, from where to where along the line,
const LOW := -4.62                        ## and its ceiling.
const WELL := Vector2(5.95, 7.45)         ## The stairs in both platforms, beside the middle of the line.
const NARROW := 18.0                      ## The platforms are narrow from here on.
const HALL := Vector2(23.1, 39.35)
const BLOCK := 10.0                       ## The building goes on behind the hall, up to here: rooms for the staff.
const HALL_IN := 7.50                     ## From this wall of the hall
const HALL_OUT := 12.20                   ## to that one.
const SHELL := 0.28                       ## So thick are its outer walls.
const CEILING := -4.18
const SHEETS := -4.0                      ## Up to there the ribbed sheets go, and bright ones from there
const ROOF := 4.30                        ## to the roof.
const DOOR := Vector2(9.75, 11.85)
const DOOR_HIGH := 2.20
const AWNING := Vector3(3.6, 9.1, 13.1)   ## The roof over the door: how far it stands out, and from where to where.
const GATES := 8.55                       ## The gates stand before the passage,
const OFFICE := Vector2(29.0, 34.2)       ## and the ticket office beside them,
const OFFICE_DEEP := 9.15
const ENDS := Vector2(-39.5, 41.9)        ## Here the walls of the bank begin again, and there is the bridge.

const LIP := 3.02                         ## The edge of a roof above the platform's own,
const SLATS := Vector2(3.46, 3.80)        ## the height of its lower side at the wall and there,
const TOP := Vector2(4.08, 4.46)          ## and of its upper side.

const TILES := Color(0.66, 0.655, 0.62, 0.75)
const PLINTH := Color(0.035, 0.038, 0.042, 0.6)
const BLUE := Color(0.022, 0.038, 0.155, 0.45)
const BEAM := Color(0.030, 0.055, 0.17, 0.35)
const OCHRE := Color(0.46, 0.185, 0.060, 0.4)
const BRIGHT := Color(0.34, 0.35, 0.355, 0.0)
const AWNING_TINT := Color(0.21, 0.215, 0.22, 0.4)
const WHITE := Color(0.60, 0.60, 0.575, 0.30)
const SHELL_SEAT := Color(0.035, 0.085, 0.24, 0.6)
const DARK_CEILING := Color(0.055, 0.056, 0.060, 0.35)
const STEEL := Color(0.33, 0.335, 0.33, 0.6)
const STONE := Vector2(ParisLook.LIMESTONE, ParisDetail.SURFACE)
const ZINC := Vector2(ParisLook.ZINC, ParisDetail.SURFACE)
const LIT := RailQuay.LIT                 ## Lit by its lamps all day.
const TILED := RailQuay.TILED

enum { HOUSE = RailStation.BAYS, UNDER, NORTH, SOUTH }


static func pieces() -> PackedVector2Array:
	var out := PackedVector2Array()
	for i in RailStation.BAYS:
		out.append(Vector2(-LONG + i * BAY, -LONG + (i + 1) * BAY))
	out.append(Vector2(BLOCK, HALL.y))
	out.append(Vector2(well().x, PASSAGE.y))
	out.append(Vector2(ENDS.x, -LONG))
	out.append(Vector2(LONG, ENDS.y))
	return out


## Where the stairs come up through a platform: from their first step to their foot.
static func well() -> Vector2:
	return Vector2(PASSAGE.x - (LEVEL - FLOOR) / RailStation.SLOPE, PASSAGE.x)


static func add(p: RailPen, piece: int, seen: MeshBuilder, solid: MeshBuilder) -> void:
	match piece:
		HOUSE:
			_house(p, seen, solid)
		UNDER:
			_passage(p, seen, solid)
		NORTH, SOUTH:
			_end(p, piece == SOUTH, seen, solid)
		_:
			_bay(p, piece, seen, solid)


## The building on the plan.
static func corners() -> PackedVector2Array:
	return [Vector2(BLOCK, -HALL_IN), Vector2(HALL.y + SHELL, -HALL_IN), Vector2(HALL.y + SHELL, -HALL_OUT - SHELL), Vector2(BLOCK, -HALL_OUT - SHELL)]


## Where no pavement may be laid.
static func floors(line: RailLine, station: int) -> Array[RailCut.Hole]:
	var h := RailCut.Hole.new()
	var p := RailStation.pen(line, station, Vector3.ZERO)
	for q in corners():
		var at := p.at(q.x, 0.0, q.y)
		h.corners.append(Vector2(at.x, at.z))
	return [h]


## Takes the ground out of the building: the bank reached into it.
static func clear(line: RailLine, station: int, d: Dictionary, shift: Vector3) -> void:
	var p := RailStation.pen(line, station, shift)
	var from := p.at(BLOCK, 0.0, -HALL_IN)
	var ahead := p.at(HALL.y + SHELL, 0.0, -HALL_IN) - from
	ahead.y = 0.0
	var long := ahead.length()
	ahead = ahead.normalized()
	var away := p.at(BLOCK, 0.0, -HALL_OUT) - p.at(BLOCK, 0.0, 0.0)
	var deep := Vector3(-ahead.z, 0.0, ahead.x)
	var turned := signf(deep.dot(away))
	RailCut.open(d, Transform3D(Basis(ahead, Vector3.UP, ahead.cross(Vector3.UP)), from), [Vector3(0.0, FLOOR - 3.0, minf(turned * -0.5, turned * (HALL_OUT + SHELL - HALL_IN))), Vector3(long, ROOF, maxf(turned * -0.5, turned * (HALL_OUT + SHELL - HALL_IN)))])


## How far from the middle of the line no tree may reach, and how far below the rails that begins (RailStation.room).
static func room(x: float) -> Vector2:
	if x > BLOCK - 1.0 and x < HALL.y + AWNING.x + 1.0:
		return Vector2(AWNING.z + 0.5, -FLOOR + 0.5)
	return Vector2(8.4, 1.6) if x > ENDS.x and x < ENDS.y else RailBed.DECK


## What the hall takes of the street, as RailStation.footprints has it.
static func footprints() -> Array[Vector4]:
	# The second one is the railway's ground on the other side: the map has footpaths along the wall there.
	return [Vector4(BLOCK, HALL.y + SHELL + 0.1, -(HALL_OUT + SHELL) * 0.5 - 2.0, (HALL_OUT + SHELL) * 0.5 - 1.8), Vector4(-46.5, 39.0, 20.0, 12.8)]


static func lamps() -> Array[Vector3]:
	return [Vector3(27.0, CEILING - 0.2, -9.9), Vector3(34.5, CEILING - 0.2, -9.9), Vector3((PASSAGE.x + PASSAGE.y) * 0.5, LOW - 0.2, 0.0)]


## Where one stands before its door.
static func before() -> Vector2:
	return Vector2(HALL.y + 2.4, -(DOOR.x + DOOR.y) * 0.5)


## An upright face between two places (x and z), seen from the side that `hint` looks to: also what one runs into.
static func _face(p: RailPen, to: Array[MeshBuilder], a: Vector2, b: Vector2, low: float, high: float, hint: Vector3, tint: Color, finish: Vector2) -> void:
	for k in to.size():
		p.quad(to[k], Vector3(a.x, low, a.y), Vector3(b.x, low, b.y), Vector3(b.x, high, b.y), Vector3(a.x, high, a.y), hint, tint, finish if k == 0 else STONE)


static func _flat(p: RailPen, to: Array[MeshBuilder], x0: float, x1: float, z0: float, z1: float, y: float, up: bool, tint: Color, finish: Vector2) -> void:
	for k in to.size():
		p.quad(to[k], Vector3(x0, y, z0), Vector3(x1, y, z0), Vector3(x1, y, z1), Vector3(x0, y, z1), Vector3.UP if up else Vector3.DOWN, tint, finish if k == 0 else STONE)


static func _tiles(p: RailPen, to: Array[MeshBuilder], a: Vector2, b: Vector2, low: float, high: float, hint: Vector3, plinth := true) -> void:
	_face(p, to, a, b, low, high, hint, TILES, TILED)
	if plinth:
		var out := Vector2(hint.x, hint.z).normalized() * 0.012
		var on := (b - a).normalized() * 0.012          # so that two of them meet around a corner
		_face(p, [to[0]], a - on + out, b + on + out, low, low + 0.2, hint, PLINTH, LIT)


# --- On the bank ---

static func _bay(p: RailPen, i: int, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var a := -LONG + i * BAY
	var b := a + BAY
	var first := i == 0
	var last := i == RailStation.BAYS - 1
	var ends := (RailPen.START if first else 0) | (RailPen.END if last else 0)
	for side: float in [-1.0, 1.0]:
		if b > NARROW:
			_beside_well(p, side, a, b, ends, seen, solid)
		else:
			RailStation.platform(p, side, a, b, ends, seen, solid)
		# The wall, on the inside.
		p.box(seen, side, a, b, INSIDE, OUTSIDE, LEVEL, LEVEL + 0.18, PLINTH, RailStation.LIT, RailPen.NEAR)
		p.box(seen, side, a, b, INSIDE, OUTSIDE, LEVEL + 0.18, SLATS.x, TILES, RailStation.TILED, RailPen.NEAR)
		# And on the outside: concrete up to the platform, bright sheets above it. The hall stands before a part of it.
		var low := minf(RailBank.lowest(p, a, b, side * 8.0) - 0.5, LEVEL)
		var hall := side < 0.0 and b > BLOCK + 0.1
		if hall:
			low = CEILING                 # the hall has walls of its own, and the passage opens into it
		p.box(solid, side, a, b, INSIDE, OUTSIDE, minf(low, LEVEL), TOP.x, TILES, STONE, RailPen.NEAR | RailPen.FAR | ends)
		p.box(seen, side, a, b, INSIDE, OUTSIDE, low, LEVEL, RailBank.CONCRETE, STONE, RailPen.FAR | ends)
		if not hall or a < BLOCK:
			var to := minf(b, BLOCK) if hall else b
			p.box(seen, side, a, to, INSIDE, OUTSIDE + 0.03, LEVEL, TOP.x, BRIGHT, ZINC, RailPen.FAR | RailPen.BELOW | ends)
			for x: float in [a, a + BAY * 0.5]:
				if x < to:
					p.box(seen, side, x - 0.02, x + 0.02, OUTSIDE + 0.03, OUTSIDE + 0.05, LEVEL, TOP.x, BRIGHT * 0.8, ZINC, RailPen.FAR | RailPen.ENDS)
		# The roof.
		p.slope(seen, side, a, b, Vector2(OUTSIDE + 0.10, TOP.x), Vector2(LIP, TOP.y), true, RailStation.ROOF, ZINC)
		p.slope(seen, side, a, b, Vector2(INSIDE, SLATS.x), Vector2(LIP + 0.10, SLATS.y), false, WHITE, RailStation.LIT)
		for upper: bool in [true, false]:
			p.slope(solid, side, a, b, Vector2(OUTSIDE, TOP.x) if upper else Vector2(OUTSIDE, SLATS.x), Vector2(LIP, TOP.y if upper else SLATS.y), upper, RailStation.ROOF, STONE)
		p.box(solid, side, a, b, LIP, LIP + 0.1, SLATS.y, TOP.y, RailStation.ROOF, STONE, RailPen.NEAR | ends)
		p.box(seen, side, a, b, LIP + 0.10, LIP + 0.24, SLATS.y - 0.14, SLATS.y + 0.16, BEAM, RailStation.LIT, RailPen.NEAR | RailPen.BELOW | RailPen.FAR | ends)
		p.box(seen, side, a, b, LIP, LIP + 0.10, SLATS.y + 0.12, TOP.y + 0.03, OCHRE, RailStation.LIT, RailPen.NEAR | RailPen.BELOW | RailPen.TOP | ends)
		p.box(seen, side, a, b, OUTSIDE, OUTSIDE + 0.12, TOP.x - 0.14, TOP.x + 0.02, BEAM, RailStation.PAINT, RailPen.FAR | RailPen.BELOW | ends)
		if first or last:
			var x := a if first else b
			var out := RailPen.START if first else RailPen.END
			var in_ := RailPen.END if first else RailPen.START
			var u := x - 0.12 if first else x
			p.box(seen, side, u, u + 0.12, RailStation.NEAR, INSIDE, LEVEL - 0.1, SLATS.x + 0.2, TILES, RailStation.TILED, in_)
			p.box(seen, side, u, u + 0.12, RailStation.NEAR, OUTSIDE, LEVEL - 0.1, SLATS.x + 0.2, BRIGHT, ZINC, out | RailPen.NEAR)
			p.box(solid, side, u, u + 0.12, RailStation.NEAR, OUTSIDE, LEVEL - 0.1, SLATS.x + 0.2, TILES, STONE, RailPen.ENDS | RailPen.NEAR)
			# The gable of the roof.
			p.quad(seen, Vector3(x, SLATS.x, side * (OUTSIDE + 0.1)), Vector3(x, SLATS.y, side * (LIP + 0.1)), Vector3(x, TOP.y, side * (LIP + 0.1)), Vector3(x, TOP.x, side * (OUTSIDE + 0.1)), Vector3(-1.0 if first else 1.0, 0.0, 0.0), BRIGHT, ZINC)
			RailStation._barrier(p, side, x, seen, solid)


## A platform where the stairs come up in it, with a tiled parapet along them.
static func _beside_well(p: RailPen, side: float, a: float, b: float, ends: int, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var open := well()
	var from := clampf(open.x, a, b)
	var to := clampf(open.y, a, b)
	var edge := RailStation.EDGE
	p.box(seen, side, a, b, edge, edge + 0.42, LEVEL - 0.2, LEVEL, RailStation.EDGE_TINT, RailStation.LIT, RailPen.TOP | RailPen.NEAR | ends)
	p.box(seen, side, a, b, edge + 0.10, edge + 0.42, -0.16, LEVEL - 0.2, RailStation.DARK, RailStation.LIT, RailPen.NEAR | ends)
	p.box(solid, side, a, b, edge, WELL.x, -0.16, LEVEL, RailStation.IRON, STONE, RailPen.NEAR | ends)
	for part: Array in [[a, b, edge, WELL.x], [a, from, WELL.x, INSIDE], [to, b, WELL.x, INSIDE]]:
		if part[1] > part[0] + 0.001:
			p.box(solid, side, part[0], part[1], part[2], part[3], 0.0, LEVEL, RailStation.IRON, STONE, RailPen.TOP)
			p.box(seen, side, part[0], part[1], maxf(part[2], edge + 0.42), part[3], 0.0, LEVEL, RailStation.FLOOR_TINT, RailStation.LIT, RailPen.TOP)
	var start := RailPen.START if from > a and to > from else 0
	if to > from:
		for mb: MeshBuilder in [seen, solid]:
			p.box(mb, side, from, to, WELL.x - 0.14, WELL.x, LEVEL, LEVEL + 1.0, TILES, RailStation.TILED if mb == seen else STONE, RailPen.SIDES | start)
		p.box(seen, side, from, to, WELL.x - 0.17, WELL.x + 0.03, LEVEL + 1.0, LEVEL + 1.05, RailStation.EDGE_TINT, RailStation.LIT, RailPen.TOP | RailPen.BELOW | RailPen.SIDES | start)
	if open.y >= a and open.y < b:
		for mb: MeshBuilder in [seen, solid]:
			p.box(mb, side, open.y, open.y + 0.14, WELL.x - 0.14, INSIDE, LEVEL, LEVEL + 1.0, TILES, RailStation.TILED if mb == seen else STONE, RailPen.ENDS | RailPen.NEAR)
		p.box(seen, side, open.y - 0.03, open.y + 0.17, WELL.x - 0.17, INSIDE, LEVEL + 1.0, LEVEL + 1.05, RailStation.EDGE_TINT, RailStation.LIT, RailPen.TOP | RailPen.BELOW | RailPen.NEAR | RailPen.ENDS)


## What is left between the platforms and the walls of the bank, or the bridge: a block beside the gravel with a parapet on its outer side.
static func _end(p: RailPen, south: bool, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var a := LONG if south else ENDS.x
	var b := ENDS.y if south else -LONG
	var across := RailPen.START if not south else 0
	for side: float in [-1.0, 1.0]:
		var low := RailBank.lowest(p, a, b, side * 8.0) - 0.6
		for mb: MeshBuilder in [seen, solid]:
			p.box(mb, side, a, b, RailTrench.BED, OUTSIDE, RailCut.FLOOR, 0.35, RailBank.CONCRETE, STONE, RailPen.TOP | RailPen.NEAR | across)
			p.box(mb, side, a, b, INSIDE, OUTSIDE, minf(low, 0.3), 1.45 if mb == seen else 2.4, RailBank.CONCRETE, STONE, RailPen.SIDES | RailPen.TOP | RailPen.ENDS)
			if across != 0:
				p.box(mb, side, a, a + 0.3, RailBank.NEAR, OUTSIDE, minf(low, 0.3), 1.45 if mb == seen else 2.4, RailBank.CONCRETE, STONE, RailPen.ENDS | RailPen.TOP | RailPen.NEAR)
			else:
				p.box(mb, side, b - 0.3, b, RailBank.POST.x + 0.1, OUTSIDE, 0.3, 1.45 if mb == seen else 2.4, RailBank.CONCRETE, STONE, RailPen.ENDS | RailPen.TOP | RailPen.NEAR)


# --- Below it ---

static func _passage(p: RailPen, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var both: Array[MeshBuilder] = [seen, solid]
	var a := PASSAGE.x
	var b := PASSAGE.y
	var near := -HALL_IN
	var far := WELL.y
	_flat(p, both, a, b, near, far, FLOOR, true, RailStation.FLOOR_TINT, LIT)
	_flat(p, both, a, b, near, far, LOW, false, WHITE * Color(0.8, 0.8, 0.8, 1.0), LIT)
	_tiles(p, both, Vector2(b, near), Vector2(b, far), FLOOR, LOW, Vector3.LEFT)
	_tiles(p, both, Vector2(a, -WELL.x), Vector2(a, WELL.x), FLOOR, LOW, Vector3.RIGHT)
	_tiles(p, both, Vector2(a, near), Vector2(a, -WELL.y), FLOOR, LOW, Vector3.RIGHT)
	_tiles(p, both, Vector2(a, far), Vector2(b, far), FLOOR, LOW, Vector3.FORWARD)
	var open := well()
	for side: float in [-1.0, 1.0]:
		var steps := seen.size()
		RailStation._steps(p, side, WELL.x, WELL.y, open.y, FLOOR, open.x, LEVEL, seen, solid)
		RailStation.indoors(seen, steps)
		for q: Array in [[WELL.x, Vector3(0.0, 0.0, side)], [WELL.y, Vector3(0.0, 0.0, -side)]]:
			for mb in both:
				p.quad(mb, Vector3(open.x, LEVEL - 0.3, side * q[0]), Vector3(open.y, FLOOR - 0.1, side * q[0]), Vector3(open.y, LEVEL, side * q[0]), Vector3(open.x, LEVEL, side * q[0]), q[1], TILES, TILED if mb == seen else STONE)
		# The wall above the passage, under the parapet at its end.
		_face(p, both, Vector2(open.y, side * WELL.x), Vector2(open.y, side * WELL.y), LOW, LEVEL - 0.2, Vector3.LEFT, TILES, TILED)
		for z: float in [WELL.x + 0.07, WELL.y - 0.07]:
			p.slant(seen, side, open.x, open.y, z - 0.025, z + 0.025, LEVEL + 0.88, LEVEL + 0.93, FLOOR + 0.90, FLOOR + 0.95, STEEL, LIT, RailPen.ALL)


static func _house(p: RailPen, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var both: Array[MeshBuilder] = [seen, solid]
	var a := HALL.x
	var b := HALL.y
	var near := -HALL_IN
	var far := -HALL_OUT
	var street := Vector3.RIGHT
	var back := Vector3.LEFT
	var left := Vector3.BACK               # to the tracks
	var right := Vector3.FORWARD           # away from them
	_flat(p, both, a, b, near, far, FLOOR, true, RailStation.FLOOR_TINT, LIT)
	_flat(p, both, b, b + SHELL + 0.5, -DOOR.x, -DOOR.y, FLOOR - 0.004, true, RailStation.EDGE_TINT, STONE)
	_flat(p, both, a, b, near, far, CEILING, false, DARK_CEILING, LIT)
	_tiles(p, both, Vector2(a, near), Vector2(PASSAGE.x, near), FLOOR, CEILING, right)
	_tiles(p, both, Vector2(PASSAGE.x, near), Vector2(b, near), LOW, CEILING, right, false)
	_tiles(p, both, Vector2(a, near), Vector2(a, far), FLOOR, CEILING, street)
	_tiles(p, both, Vector2(a, far), Vector2(b, far), FLOOR, CEILING, left)
	_tiles(p, both, Vector2(b, near), Vector2(b, -DOOR.x), FLOOR, CEILING, back)
	_tiles(p, both, Vector2(b, -DOOR.y), Vector2(b, far), FLOOR, CEILING, back)
	_tiles(p, both, Vector2(b, -DOOR.x), Vector2(b, -DOOR.y), FLOOR + DOOR_HIGH, CEILING, back, false)
	# The outside: narrow ribs up to the height of the ceiling, bright sheets from there to the roof.
	var x1 := b + SHELL
	var z1 := far - SHELL
	_outside(p, both, Vector2(x1, -OUTSIDE), Vector2(x1, -DOOR.x), FLOOR - 0.6, street)
	_outside(p, both, Vector2(x1, -DOOR.y), Vector2(x1, z1), FLOOR - 0.6, street)
	_outside(p, both, Vector2(x1, -DOOR.x), Vector2(x1, -DOOR.y), FLOOR + DOOR_HIGH, street)
	_outside(p, both, Vector2(BLOCK, z1), Vector2(x1, z1), FLOOR - 0.8, right)
	_outside(p, both, Vector2(BLOCK, -OUTSIDE), Vector2(BLOCK, z1), FLOOR - 0.8, back)
	_flat(p, both, BLOCK, x1, -OUTSIDE + 0.1, z1, ROOF, true, RailStation.ROOF, ZINC)
	_face(p, both, Vector2(BLOCK, -OUTSIDE + 0.1), Vector2(x1, -OUTSIDE + 0.1), TOP.x - 0.2, ROOF, left, BRIGHT, ZINC)
	for x: float in [-DOOR.x, -DOOR.y]:
		_face(p, both, Vector2(b, x), Vector2(x1, x), FLOOR - 0.1, FLOOR + DOOR_HIGH, right if x == -DOOR.x else left, STEEL, LIT)
	_flat(p, both, b, x1, -DOOR.x, -DOOR.y, FLOOR + DOOR_HIGH, false, STEEL, LIT)
	# Its roof over the door, thick at the wall and thin at its edge.
	var w := AWNING
	var y := FLOOR + DOOR_HIGH + 0.35
	for mb in both:
		var finish := RailStation.PAINT if mb == seen else STONE
		p.slant(mb, -1.0, x1, x1 + w.x, w.y, w.z, y, y + 1.35, y + 0.55, y + 1.25, AWNING_TINT, finish, RailPen.TOP | RailPen.SIDES | RailPen.END)
		p.slant(mb, -1.0, x1, x1 + w.x, w.y, w.z, y, y, y + 0.55, y + 0.55, WHITE, finish, RailPen.BELOW)
	_counters(p, seen, solid)


## A piece of the outer wall, in both kinds of sheets.
static func _outside(p: RailPen, to: Array[MeshBuilder], a: Vector2, b: Vector2, low: float, hint: Vector3) -> void:
	_face(p, to, a, b, low, SHEETS, hint, BLUE, RailStation.PAINT)
	_face(p, to, a, b, SHEETS, ROOF, hint, BRIGHT, ZINC)
	var way := (b - a).normalized()
	var long := a.distance_to(b)
	var out := Vector2(hint.x, hint.z).normalized()
	var n := maxi(roundi(long / 0.34), 1)
	for k in n:
		var q := a + (b - a) * ((k + 0.2) / n)
		var r := a + (b - a) * ((k + 0.8) / n)
		_face(p, [to[0]], q + out * 0.05, r + out * 0.05, low, SHEETS, hint, BLUE * 1.15, RailStation.PAINT)
		_face(p, [to[0]], q, q + out * 0.05, low, SHEETS, -Vector3(way.x, 0.0, way.y), BLUE * 0.8, RailStation.PAINT)
		_face(p, [to[0]], r, r + out * 0.05, low, SHEETS, Vector3(way.x, 0.0, way.y), BLUE * 0.8, RailStation.PAINT)
	n = maxi(roundi(long / 1.5), 1)
	for k in range(1, n):
		var q := a + (b - a) * (float(k) / n)
		_face(p, [to[0]], q - way * 0.02 + out * 0.02, q + way * 0.02 + out * 0.02, SHEETS, ROOF, hint, BRIGHT * 0.75, ZINC)
	_face(p, [to[0]], a + out * 0.06, b + out * 0.06, SHEETS - 0.06, SHEETS + 0.06, hint, AWNING_TINT, RailStation.PAINT)
	_face(p, [to[0]], a + out * 0.06, b + out * 0.06, ROOF - 0.14, ROOF + 0.04, hint, AWNING_TINT, RailStation.PAINT)


## The gates before the passage, with a screen beside them, and the ticket office.
static func _counters(p: RailPen, seen: MeshBuilder, solid: MeshBuilder) -> void:
	for x in gates():
		p.box(seen, -1.0, x - 0.11, x + 0.11, GATES - 0.5, GATES + 0.5, FLOOR - 0.02, FLOOR + 0.98, STEEL, LIT, RailPen.TOP | RailPen.SIDES | RailPen.ENDS)
		p.box(seen, -1.0, x - 0.12, x + 0.12, GATES - 0.51, GATES + 0.51, FLOOR + 0.80, FLOOR + 0.88, OCHRE, LIT, RailPen.SIDES | RailPen.ENDS)
		p.pointed(solid, x, -GATES, 0.52, 0.12, true, FLOOR - 0.05, FLOOR + 1.5, STEEL, STONE)
	var x0 := PASSAGE.x - 0.12
	for mb: MeshBuilder in [seen, solid]:
		p.box(mb, -1.0, x0, PASSAGE.x, HALL_IN, GATES + 0.55, FLOOR, FLOOR + (1.05 if mb == seen else 2.1), TILES, TILED if mb == seen else STONE, RailPen.ENDS | RailPen.FAR | RailPen.TOP)
	p.box(seen, -1.0, x0 + 0.04, PASSAGE.x - 0.04, HALL_IN, GATES + 0.5, FLOOR + 1.05, FLOOR + 2.1, RailStation.PANES, RailStation.SHEER, RailPen.ENDS | RailPen.FAR)
	var faces := RailPen.ENDS | RailPen.FAR
	p.box(seen, -1.0, OFFICE.x, OFFICE.y, HALL_IN, OFFICE_DEEP, FLOOR, FLOOR + 1.02, PLINTH, LIT, faces)
	p.box(seen, -1.0, OFFICE.x, OFFICE.y, HALL_IN, OFFICE_DEEP, FLOOR + 1.02, FLOOR + 1.95, Color(0.34, 0.36, 0.30, 1.0), LIT, faces)
	p.box(seen, -1.0, OFFICE.x - 0.05, OFFICE.y + 0.05, HALL_IN, OFFICE_DEEP + 0.05, FLOOR + 1.95, FLOOR + 2.35, BEAM, LIT, faces | RailPen.TOP | RailPen.BELOW)
	p.box(seen, -1.0, OFFICE.x + 0.3, OFFICE.y - 0.3, OFFICE_DEEP, OFFICE_DEEP + 0.22, FLOOR + 0.98, FLOOR + 1.03, STEEL, LIT, faces | RailPen.TOP | RailPen.BELOW)
	for x: float in [OFFICE.x + 1.1, (OFFICE.x + OFFICE.y) * 0.5, OFFICE.y - 1.1]:
		p.box(seen, -1.0, x - 0.44, x + 0.44, OFFICE_DEEP, OFFICE_DEEP + 0.012, FLOOR + 1.08, FLOOR + 1.82, Color(0.04, 0.045, 0.045, 0.9), LIT, RailPen.FAR)
	p.box(solid, -1.0, OFFICE.x, OFFICE.y, HALL_IN, OFFICE_DEEP, FLOOR, FLOOR + 2.8, PLINTH, STONE, faces)
	# Two doors of the staff.
	for x: float in [25.0, 26.6]:
		p.box(seen, -1.0, x - 0.45, x + 0.45, HALL_IN, HALL_IN + 0.02, FLOOR, FLOOR + 2.05, Color(0.16, 0.165, 0.17, 0.5), LIT, RailPen.FAR | RailPen.TOP | RailPen.ENDS)


## Where the boxes between the gates stand (x). One goes through between them.
static func gates() -> PackedFloat32Array:
	return PackedFloat32Array([36.32, 37.30, 38.28, 39.23])


# --- What one sees from close by, and on foot ---

static func add_fittings(p: RailPen, title: String, piece: int, mb: MeshBuilder) -> void:
	const SIGN := RailStation.SIGN
	if piece < HOUSE:
		for side: float in [-1.0, 1.0]:
			_fit_bay(p, piece, side, title, mb)
		return
	var before := mb.size()
	var plain := Vector2(RailStation.PLAIN, 0.0)
	if piece == HOUSE:
		var x := HALL.y + SHELL
		var y := FLOOR + DOOR_HIGH + 1.10
		p.sign_at(mb, "METROPOLITAIN", x + AWNING.x + 0.02, y + 0.12, -(AWNING.y + AWNING.z) * 0.5, 3.4, 0.309, Vector2(1.0, 0.0), 0.7, SIGN)
		p.sign_at(mb, title, x + 0.07, FLOOR + 1.75, -8.85, 1.35, 0.246, Vector2(1.0, 0.0), 0.7, SIGN)
		p.sign_at(mb, "SORTIE", HALL.y - 0.03, FLOOR + 2.48, -(DOOR.x + DOOR.y) * 0.5, 1.3, 0.31, Vector2(-1.0, 0.0), 0.8, SIGN)
		p.sign_at(mb, "GUICHET", (OFFICE.x + OFFICE.y) * 0.5, FLOOR + 2.15, -OFFICE_DEEP - 0.065, 1.2, 0.29, Vector2(0.0, -1.0), 0.8, SIGN)
		p.sign_at(mb, "plan " + p.line.name, 31.5, FLOOR + 1.65, -HALL_OUT + 0.03, 3.6, 0.226, Vector2(0.0, 1.0), 0.9, SIGN)
		for k in 2:
			p.sign_at(mb, "poster_%d" % ((hash(title) + k * 5) % StationSigns.POSTERS), 25.3 + k * 11.6, FLOOR + 1.55, -HALL_OUT + 0.03, 2.9, 2.04, Vector2(0.0, 1.0), 0.85, RailStation.PAPER)
		# Panels of light in the dark ceiling.
		for i in 6:
			for k in 3:
				var at := Vector2(24.6 + i * 2.5, -8.35 - k * 1.5)
				p.box(mb, 1.0, at.x, at.x + 1.2, at.y - 0.3, at.y + 0.3, CEILING - 0.02, CEILING + 0.01, Color.WHITE, Vector2(RailStation.GLOW, 0.0), RailPen.BELOW)
	elif piece == UNDER:
		var x := PASSAGE.y - 0.03
		for z: float in [-5.4, -2.0, 1.4, 4.8]:
			RailStation._tube(p, mb, (PASSAGE.x + PASSAGE.y) * 0.5, LOW - 0.11, z, true, -100.0)
		p.sign_at(mb, RailStation._bound_for(p, 1.0), x, LOW - 0.52, 6.6, 1.6, 0.292, Vector2(-1.0, 0.0), 0.8, SIGN)
		p.sign_at(mb, RailStation._bound_for(p, -1.0), x, LOW - 0.52, -6.5, 1.6, 0.292, Vector2(-1.0, 0.0), 0.8, SIGN)
		p.sign_at(mb, "SORTIE", PASSAGE.x + 0.03, LOW - 0.5, -4.9, 1.30, 0.31, Vector2(1.0, 0.0), 0.8, SIGN)
		p.sign_at(mb, "poster_%d" % ((hash(title) + 3) % StationSigns.POSTERS), PASSAGE.x + 0.03, FLOOR + 1.45, 0.6, 2.9, 2.04, Vector2(1.0, 0.0), 0.85, RailStation.PAPER)
		for side: float in [-1.0, 1.0]:
			for k in 3:
				var at := well().y - 3.4 - k * 3.6
				p.box(mb, side, at - 0.6, at + 0.6, WELL.y - 0.06, WELL.y - 0.01, LEVEL - 1.25 - k * 0.0, LEVEL - 1.13, Color.WHITE, Vector2(RailStation.GLOW, 0.0), RailPen.NEAR | RailPen.BELOW | RailPen.TOP)
	else:
		return
	for i in range(before, mb.size()):
		if mb.uv2s[i] == plain or mb.uv2s[i].x != RailStation.PLAIN:
			mb.uv2s[i] = Vector2(mb.uv2s[i].x, 1.0)


static func _fit_bay(p: RailPen, i: int, side: float, title: String, mb: MeshBuilder) -> void:
	const SIGN := RailStation.SIGN
	var plain := Vector2(RailStation.PLAIN, 0.0)
	var a := -LONG + i * BAY
	var b := a + BAY
	var m := (a + b) * 0.5
	var iron := Color(RailStation.IRON.r, RailStation.IRON.g, RailStation.IRON.b, 0.5)
	# A band of light along the edge of the roof.
	var y := lerpf(SLATS.y, SLATS.x, 0.12)
	p.box(mb, side, a + 0.12, b - 0.12, LIP + 0.42, LIP + 0.62, y - 0.07, y + 0.03, Color(0.45, 0.45, 0.42, 0.6), plain, RailPen.SIDES | RailPen.ENDS)
	p.box(mb, side, a + 0.16, b - 0.16, LIP + 0.46, LIP + 0.58, y - 0.10, y - 0.07, Color.WHITE, Vector2(RailStation.GLOW, 0.0), RailPen.BELOW | RailPen.SIDES | RailPen.ENDS)
	# Joints between the slats.
	for k in 9:
		var t := (k + 0.5) / 9.0
		var z := lerpf(LIP + 0.75, INSIDE - 0.1, t)
		var h := lerpf(SLATS.y, SLATS.x, (z - LIP) / (INSIDE - LIP)) - 0.004
		p.box(mb, side, a, b, z - 0.012, z + 0.012, h, h, Color(0.12, 0.12, 0.115, 0.3), plain, RailPen.BELOW)
	if b > well().x - 1.0:
		if i == RailStation.BAYS - 1:
			p.sign_at(mb, "PASSAGE INTERDIT", LONG - 0.07, LEVEL + 1.28, side * 3.85, 0.95, 0.23, Vector2(-1.0, 0.0), 0.8, SIGN)
		elif i == int((well().x + LONG) / BAY):
			p.sign_at(mb, "SORTIE", well().x + 0.1, SLATS.x - 0.32, side * 6.7, 1.30, 0.31, Vector2(-1.0, 0.0), 0.8, SIGN)
			for z: float in [6.15, 7.2]:
				p.box(mb, side, well().x + 0.1, well().x + 0.13, z - 0.012, z + 0.012, SLATS.x - 0.2, SLATS.x + 0.05, iron, plain, RailPen.SIDES | RailPen.ENDS)
		return
	if i == 0:
		p.sign_at(mb, "PASSAGE INTERDIT", -LONG + 0.07, LEVEL + 1.28, side * 3.85, 0.95, 0.23, Vector2(1.0, 0.0), 0.8, SIGN)
	if (i + 1) % 3 == 0:
		p.box(mb, side, m - 1.29, m + 1.29, INSIDE - 0.05, INSIDE - 0.012, 2.52, 3.00, iron, plain, RailPen.TOP | RailPen.BELOW | RailPen.ENDS)
		p.sign_at(mb, title, m, 2.76, side * (INSIDE - 0.052), 2.55, 0.466, Vector2(0.0, -side), 0.85, SIGN)
		_bench(p, mb, side, m)
	elif i > 0:
		# Posters in frames of white sheet metal, bent forward at the top. Maps in dark frames on the other platform.
		var which := posmod(i * 5 + (3 if side > 0.0 else 0) + hash(title) % 8, StationSigns.POSTERS)
		var half := 1.56 if side > 0.0 or i % 3 == 0 else 0.95
		var frame := WHITE if side > 0.0 else iron
		var z := INSIDE - 0.14
		var low := LEVEL + 0.34
		var high := 2.0 * half * 0.7027 + low
		p.box(mb, side, m - half - 0.09, m + half + 0.09, z, INSIDE, low - 0.09, high + 0.09, Color(frame.r, frame.g, frame.b, 0.6), plain, RailPen.NEAR | RailPen.TOP | RailPen.BELOW | RailPen.ENDS)
		p.sign_at(mb, "poster_%d" % which, m, (low + high) * 0.5, side * (z - 0.006), 2.0 * half, high - low, Vector2(0.0, -side), 0.85, RailStation.PAPER)
	if i == 4 or i == 9:
		for looks: float in [-1.0, 1.0]:
			p.sign_at(mb, RailStation._bound_for(p, side), m + looks * 0.03, 3.06, side * 5.3, 1.9, 0.347, Vector2(looks, 0.0), 0.8, SIGN)
		p.box(mb, side, m - 0.03, m + 0.03, 4.33, 6.27, 2.87, 3.25, iron, plain, RailPen.TOP | RailPen.BELOW | RailPen.SIDES)
		for z: float in [4.6, 6.0]:
			p.box(mb, side, m - 0.015, m + 0.015, z - 0.012, z + 0.012, 3.25, SLATS.x + 0.2, iron, plain, RailPen.SIDES | RailPen.ENDS)


## A ledge of blue tiles with three shells on it, where RailStation.seats has people sit.
static func _bench(p: RailPen, mb: MeshBuilder, side: float, m: float) -> void:
	var plain := Vector2(RailStation.PLAIN, 0.0)
	var blue := Color(BLUE.r, BLUE.g, BLUE.b, 0.6)
	p.box(mb, side, m - 1.8, m + 1.8, INSIDE - 0.62, INSIDE, LEVEL, LEVEL + 0.30, blue, plain, RailPen.TOP | RailPen.NEAR | RailPen.ENDS)
	for k: float in [-1.0, 0.0, 1.0]:
		var x := m + k
		p.box(mb, side, x - 0.05, x + 0.05, INSIDE - 0.46, INSIDE - 0.30, LEVEL + 0.30, LEVEL + 0.41, RailStation.DARK, plain, RailPen.SIDES | RailPen.ENDS)
		# The seat, a little hollow, and the back.
		for part: Array in [[-0.23, -0.14, 0.470, 0.430], [-0.14, 0.14, 0.430, 0.430], [0.14, 0.23, 0.430, 0.470]]:
			p.slant(mb, side, x + part[0], x + part[1], INSIDE - 0.63, INSIDE - 0.22, LEVEL + part[2] - 0.02, LEVEL + part[2], LEVEL + part[3] - 0.02, LEVEL + part[3], SHELL_SEAT, plain, RailPen.TOP | RailPen.BELOW | RailPen.NEAR)
		p.quad(mb, Vector3(x - 0.21, LEVEL + 0.43, side * (INSIDE - 0.24)), Vector3(x + 0.21, LEVEL + 0.43, side * (INSIDE - 0.24)), Vector3(x + 0.17, LEVEL + 0.86, side * (INSIDE - 0.13)), Vector3(x - 0.17, LEVEL + 0.86, side * (INSIDE - 0.13)),
			Vector3(0.0, 0.2, -side), SHELL_SEAT, plain)


## From before the door to where a platform is wide again.
static func way_up(side: float) -> Array[Vector3]:
	var door := -(DOOR.x + DOOR.y) * 0.5
	var gate := (gates()[1] + gates()[2]) * 0.5
	var top := well().x
	return [Vector3(HALL.y + 2.4, FLOOR, door), Vector3(HALL.y - 0.7, FLOOR, door), Vector3(gate, FLOOR, -GATES - 0.9), Vector3(gate, FLOOR, -GATES + 0.9), Vector3(gate, FLOOR, side * 6.70), Vector3(PASSAGE.x, FLOOR, side * 6.70),
		Vector3(top, LEVEL, side * 6.70), Vector3(top - 1.2, LEVEL, side * 6.3), Vector3(NARROW - 1.8, LEVEL, side * 5.35)]
