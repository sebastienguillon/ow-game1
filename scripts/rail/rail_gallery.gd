class_name RailGallery
## Gare d'Austerlitz, the station of line 5 that crosses the great hall of the railway: from 1906 to 2024 a closed gallery without windows. White tiles between pairs of green pilasters with shells for capitals, a green frieze and
## a coved ceiling of cream plaster. At the end towards the river a landing beyond each platform, and stairs that lead back beside it, down to a ticket hall between the feet of the hall. From there a door leads out under the viaduct.
##
## After photos (research folder, Metro/Stations of line 5), which show the walls, the ceiling and the doors. No picture shows the ways down from the platforms: where the stairs lie is made up, and so is the hall below.
## Nobody sees any of it from outside, so the walls have no outer side. Everything is counted along RailPen's axes (x towards the river), and the rails are level here.
##
## The walls of the great hall have an opening for the trains at both ends, but not for the physics, and none for the door: `open` cuts them.

const FLOOR := -6.72                      ## Of the ticket hall, 3 cm above the street,
const CEILING := -3.60
const HALL := Vector2(22.6, 43.6)         ## from here to there,
const WIDE := 4.40                        ## and half its width.
const CROSS := Vector2(18.6, 22.6)        ## The corridor at its end, from one flight of stairs to the other.
const NEAR := 7.58                        ## The stairs:
const FAR := 9.02
const FOOT := 22.7
const LANDING := Vector2(38.0, 41.0)
const TRACK := 4.50                       ## The wall beside the tracks beyond the platforms.
const OVER := 3.80                        ## The ceiling there.
const DOOR := 1.60                        ## Half the width of the door,
const DOOR_TOP := -4.25
const WALL := 44.12                       ## and where it stands in the wall of the great hall.
const GATES := 31.4
const OFFICE := Vector2(35.2, 39.4)
const OFFICE_Z := 3.05
const BEFORE := Vector2(46.5, 0.0)        ## One steps out there.

const TOP := 5.60                         ## The ceiling over the platforms: its flat part,
const COVE := 5.90                        ## how far that reaches,
const FRIEZE := Vector2(3.55, 3.95)       ## and what the cove stands on.

const OPENINGS := [                       ## In the walls of the great hall: from x, y, z to x, y, z. The first two are there to be seen already.
	[Vector3(42.5, -2.4, -4.4), Vector3(46.0, 6.4, 6.7)],
	[Vector3(-46.5, -2.4, -4.2), Vector3(-43.5, 3.9, 6.9)],
	[Vector3(42.5, FLOOR - 0.02, -DOOR), Vector3(46.0, DOOR_TOP, DOOR)],
]

const REACH := [Vector3(-46.0, -7.0, -9.2), Vector3(46.0, 6.4, 9.2)]          ## All of the station lies in there.
const STEPS_OF := 8                       ## Boxes that make up the shaft of a flight of stairs.

const GREEN := Color(0.055, 0.150, 0.062, 0.55)
const CREAM := Color(0.60, 0.545, 0.40, 0.4)
const MOULDING := Color(0.47, 0.42, 0.29, 0.4)
const YELLOW := Color(0.72, 0.36, 0.012, 0.6)
const STEEL := Color(0.33, 0.335, 0.33, 0.6)
const DOWN_TINT := Color(0.57, 0.56, 0.52, 0.6)
const STONE := Vector2(ParisLook.LIMESTONE, ParisDetail.SURFACE)
const LIT := Vector2(6.0, 14.0)           ## As LIT and TILED of RailStation, but the lamps are on all day.
const TILED := Vector2(5.0, 14.0)

enum { UP = RailStation.BAYS, BELOW, SOUTH, NORTH }


static func pieces() -> PackedVector2Array:
	var out := PackedVector2Array()
	for i in RailStation.BAYS:
		out.append(Vector2(-RailStation.LONG + i * RailStation.BAY, -RailStation.LONG + (i + 1) * RailStation.BAY))
	out.append(Vector2(FOOT, LANDING.y))
	out.append(Vector2(CROSS.x, HALL.y))
	out.append(Vector2(-44.3, -RailStation.LONG))
	out.append(Vector2(LANDING.y, 43.0))
	return out


static func add(p: RailPen, piece: int, seen: MeshBuilder, solid: MeshBuilder) -> void:
	match piece:
		UP:
			_ways_up(p, seen, solid)
		BELOW:
			_hall(p, seen, solid)
		SOUTH:
			_sleeve(p, -RailStation.LONG, -44.3, -4.2, 6.9, 3.9, seen, solid)
		NORTH:
			_sleeve(p, LANDING.y, 43.0, -4.4, 6.7, 6.4, seen, solid)
		_:
			_bay(p, piece, seen, solid)


## A flat piece of a wall, a floor or a ceiling: to be seen, and to run into.
static func _face(p: RailPen, to: Array[MeshBuilder], a: Vector3, b: Vector3, c: Vector3, d: Vector3, hint: Vector3, tint: Color, finish: Vector2) -> void:
	for k in to.size():
		p.quad(to[k], a, b, c, d, hint, tint, finish if k == 0 else STONE)


static func _wall(p: RailPen, to: Array[MeshBuilder], a: Vector2, b: Vector2, low: float, high: float, hint: Vector3, tint := RailStation.TILES, finish := TILED) -> void:
	_face(p, to, Vector3(a.x, low, a.y), Vector3(b.x, low, b.y), Vector3(b.x, high, b.y), Vector3(a.x, high, a.y), hint, tint, finish)


static func _flat(p: RailPen, to: Array[MeshBuilder], x0: float, x1: float, z0: float, z1: float, y: float, up: bool, tint: Color, finish := LIT) -> void:
	_face(p, to, Vector3(x0, y, z0), Vector3(x1, y, z0), Vector3(x1, y, z1), Vector3(x0, y, z1), Vector3.UP if up else Vector3.DOWN, tint, finish)


## White tiles on a dark plinth.
static func _tiles(p: RailPen, to: Array[MeshBuilder], a: Vector2, b: Vector2, low: float, high: float, hint: Vector3) -> void:
	_wall(p, to, a, b, low, high, hint)
	var out := Vector2(hint.x, hint.z).normalized() * 0.012
	var on := (b - a).normalized() * 0.012              # so that two of them meet around a corner
	_wall(p, [to[0]], a - on + out, b + on + out, low, low + 0.2, hint, RailStation.PLINTH, LIT)


## The outer side of a room or a flight of stairs. Nobody sees it, but what is drawn from the inside only throws no shadow: the sun lay on the steps. Its floor and its ceiling may lie elsewhere at x1.
static func _shell(p: RailPen, seen: MeshBuilder, side: float, x: Vector2, near: float, far: float, low: Vector2, high: Vector2, faces: int) -> void:
	const OUT := 0.05
	p.slant(seen, side, x.x - (OUT if faces & RailPen.START else 0.0), x.y + (OUT if faces & RailPen.END else 0.0), near, far + OUT, low.x, high.x + OUT, low.y, high.y + OUT, RailStation.PALE, STONE, faces)


## Half of the ceiling across: distance from the middle and height, from the wall to the flat part.
static func profile() -> PackedVector2Array:
	var out := PackedVector2Array()
	for k in 5:
		var a := PI * 0.5 * k / 4.0
		out.append(Vector2(COVE + (RailStation.INSIDE - COVE) * cos(a), FRIEZE.y + (TOP - FRIEZE.y) * sin(a)))
	out.append(Vector2(0.0, TOP))
	return out


static func _bay(p: RailPen, i: int, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var a := -RailStation.LONG + i * RailStation.BAY
	var b := a + RailStation.BAY
	var first := i == 0
	var last := i == RailStation.BAYS - 1
	var both: Array[MeshBuilder] = [seen, solid]
	var from := seen.size()
	var inside := RailStation.INSIDE
	var level := RailStation.LEVEL
	var over := profile()
	for side: float in [-1.0, 1.0]:
		var inwards := Vector3(0.0, 0.0, -side)
		RailStation.platform(p, side, a, b, (RailPen.START if first else 0) | (RailPen.END if last else 0), seen, solid)
		_tiles(p, both, Vector2(a, side * inside), Vector2(b, side * inside), level, FRIEZE.x, inwards)
		_wall(p, both, Vector2(a, side * inside), Vector2(b, side * inside), FRIEZE.x, FRIEZE.y, inwards, GREEN, LIT)
		_shell(p, seen, side, Vector2(a, b), 0.0, inside, Vector2.ONE * level, Vector2.ONE * TOP, RailPen.TOP | RailPen.FAR)
		for k in over.size() - 1:
			for n in 2:
				p.slope(both[n], side, a, b, over[k], over[k + 1], false, CREAM, LIT if n == 0 else STONE)
		if not first and not last:
			continue
		# What closes the gallery above the tracks and at the end of the platform. Towards the river one goes on to the landing.
		var x := a if first else b
		var hint := Vector3.RIGHT if first else Vector3.LEFT
		var door := HEAD_AT if last else level - 0.2
		for k in over.size() - 1:
			var u := over[k]
			var v := over[k + 1]
			if v.x < TRACK and u.x > TRACK:
				_face(p, both, Vector3(x, OVER, side * v.x), Vector3(x, OVER, side * TRACK), Vector3(x, TOP, side * TRACK), Vector3(x, TOP, side * v.x), hint, CREAM, LIT)
				v = Vector2(TRACK, TOP)
			_face(p, both, Vector3(x, door, side * v.x), Vector3(x, door, side * u.x), Vector3(x, u.y, side * u.x), Vector3(x, v.y, side * v.x), hint, RailStation.TILES, TILED)
		RailStation._barrier(p, side, x, seen, solid)
	RailStation.indoors(seen, from)


const HEAD_AT := RailStation.LEVEL + RailStation.HEAD       ## The ceiling over a landing.


## The landings and the stairs.
static func _ways_up(p: RailPen, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var both: Array[MeshBuilder] = [seen, solid]
	var level := RailStation.LEVEL
	var head := RailStation.HEAD
	var a := LANDING.x
	var b := LANDING.y
	for side: float in [-1.0, 1.0]:
		var inwards := Vector3(0.0, 0.0, -side)
		var outwards := Vector3(0.0, 0.0, side)
		_flat(p, both, a, b, side * TRACK, side * FAR, level, true, RailStation.FLOOR_TINT)
		_flat(p, both, a, b, side * TRACK, side * FAR, HEAD_AT, false, DOWN_TINT)
		_tiles(p, both, Vector2(a, side * TRACK), Vector2(b, side * TRACK), level, HEAD_AT, outwards)
		_tiles(p, both, Vector2(b, side * TRACK), Vector2(b, side * FAR), level, HEAD_AT, Vector3.LEFT)
		_tiles(p, both, Vector2(a, side * FAR), Vector2(b, side * FAR), level, HEAD_AT, inwards)
		_tiles(p, both, Vector2(a, side * RailStation.INSIDE), Vector2(a, side * NEAR), level, HEAD_AT, Vector3.RIGHT)
		# Beside the tracks.
		_wall(p, both, Vector2(a, side * TRACK), Vector2(b, side * TRACK), -1.4, OVER, inwards, RailStation.PANEL, LIT)
		_flat(p, both, a, b, 0.0, side * TRACK, OVER, false, RailStation.PANEL)
		_shell(p, seen, side, Vector2(a, b), TRACK, FAR, Vector2.ONE * level, Vector2.ONE * HEAD_AT, RailPen.TOP | RailPen.FAR | RailPen.END)
		_shell(p, seen, side, Vector2(FOOT, a), NEAR, FAR, Vector2(FLOOR, level) - Vector2.ONE * 0.3, Vector2(FLOOR, level) + Vector2.ONE * head, RailPen.TOP | RailPen.FAR)
		# The flight.
		var steps := seen.size()
		RailStation._steps(p, side, NEAR - 0.05, FAR + 0.05, a, level, FOOT, FLOOR, seen, solid)
		RailStation.indoors(seen, steps)
		for z: float in [NEAR, FAR]:
			_face(p, both, Vector3(a, level - 0.3, side * z), Vector3(FOOT, FLOOR - 0.3, side * z), Vector3(FOOT, FLOOR + head, side * z), Vector3(a, level + head, side * z), outwards if z == NEAR else inwards, RailStation.TILES, TILED)
			var out := side * (0.07 if z == NEAR else -0.07)
			p.slant(seen, 1.0, FOOT, a, side * z + out - 0.025, side * z + out + 0.025, FLOOR + 0.90, FLOOR + 0.95, level + 0.90, level + 0.95, RailStation.IRON, LIT, RailPen.ALL)
		_face(p, both, Vector3(a, level + head, side * NEAR), Vector3(FOOT, FLOOR + head, side * NEAR), Vector3(FOOT, FLOOR + head, side * FAR), Vector3(a, level + head, side * FAR), Vector3.DOWN, DOWN_TINT, LIT)


## The corridor from one flight to the other, the ticket hall and the door.
static func _hall(p: RailPen, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var both: Array[MeshBuilder] = [seen, solid]
	var a := CROSS.x
	var b := FOOT
	_flat(p, both, a, b, -FAR, FAR, FLOOR, true, RailStation.FLOOR_TINT)
	_flat(p, both, a, b, -FAR, FAR, CEILING, false, DOWN_TINT)
	_flat(p, both, b, HALL.y, -WIDE, WIDE, FLOOR, true, RailStation.FLOOR_TINT)
	_flat(p, both, b, HALL.y, -WIDE, WIDE, CEILING, false, DOWN_TINT)
	_tiles(p, both, Vector2(a, -FAR), Vector2(a, FAR), FLOOR, CEILING, Vector3.RIGHT)
	for side: float in [-1.0, 1.0]:
		var inwards := Vector3(0.0, 0.0, -side)
		_shell(p, seen, side, Vector2(a, b), 0.0, FAR, Vector2.ONE * FLOOR, Vector2.ONE * CEILING, RailPen.TOP | RailPen.FAR | RailPen.START)
		_shell(p, seen, side, Vector2(b, HALL.y), 0.0, WIDE, Vector2.ONE * FLOOR, Vector2.ONE * CEILING, RailPen.TOP | RailPen.FAR)
		_tiles(p, both, Vector2(a, side * FAR), Vector2(b, side * FAR), FLOOR, CEILING, inwards)
		_tiles(p, both, Vector2(b, side * WIDE), Vector2(b, side * NEAR), FLOOR, CEILING, Vector3.LEFT)
		_wall(p, both, Vector2(b, side * NEAR), Vector2(b, side * FAR), FLOOR + RailStation.HEAD, CEILING, Vector3.LEFT)
		_tiles(p, both, Vector2(b, side * WIDE), Vector2(HALL.y, side * WIDE), FLOOR, CEILING, inwards)
		# The wall with the door, its sides and a leaf of glass that stands open in front of each.
		_tiles(p, both, Vector2(HALL.y, side * DOOR), Vector2(HALL.y, side * WIDE), FLOOR, CEILING, Vector3.LEFT)
		_wall(p, both, Vector2(HALL.y, side * DOOR), Vector2(WALL, side * DOOR), FLOOR - 0.3, DOOR_TOP, inwards, RailStation.PALE, STONE)
		var z := side * (DOOR + 0.03)
		for q: Array in [[0.0, 0.06, 0.0, 2.2], [0.94, 1.0, 0.0, 2.2], [0.06, 0.94, 0.0, 0.22], [0.06, 0.94, 0.94, 1.0], [0.06, 0.94, 2.12, 2.2]]:
			p.box(seen, 1.0, HALL.y - q[1], HALL.y - q[0], z - 0.03, z + 0.03, FLOOR + q[2], FLOOR + q[3], STEEL, LIT, RailPen.ALL)
		p.box(seen, 1.0, HALL.y - 0.94, HALL.y - 0.06, z - 0.006, z + 0.006, FLOOR + 0.22, FLOOR + 2.12, RailStation.PANES, RailStation.SHEER, RailPen.SIDES)
		p.box(solid, 1.0, HALL.y - 1.0, HALL.y, z - 0.03, z + 0.03, FLOOR, FLOOR + 2.2, STEEL, STONE, RailPen.SIDES | RailPen.ENDS)
	_wall(p, both, Vector2(HALL.y, -DOOR), Vector2(HALL.y, DOOR), DOOR_TOP, CEILING, Vector3.LEFT)
	_flat(p, both, HALL.y, WALL, -DOOR, DOOR, DOOR_TOP, false, RailStation.PALE, STONE)
	_flat(p, both, HALL.y, WALL + 0.12, -DOOR, DOOR, FLOOR, true, RailStation.EDGE_TINT)
	# The gates, and the ticket office before them.
	for z in gates():
		p.box(seen, 1.0, GATES - 0.5, GATES + 0.5, z - 0.11, z + 0.11, FLOOR, FLOOR + 0.98, STEEL, LIT, RailPen.TOP | RailPen.SIDES | RailPen.ENDS)
		p.box(seen, 1.0, GATES - 0.51, GATES + 0.51, z - 0.12, z + 0.12, FLOOR + 0.80, FLOOR + 0.88, Color(0.42, 0.18, 0.02, 0.6), LIT, RailPen.SIDES | RailPen.ENDS)
		p.pointed(solid, GATES, z, 0.52, 0.12, false, FLOOR - 0.05, FLOOR + 1.5, STEEL, STONE)
	var green := Color(0.055, 0.105, 0.075, 0.5)
	var faces := RailPen.NEAR | RailPen.ENDS
	p.box(seen, -1.0, OFFICE.x, OFFICE.y, OFFICE_Z, WIDE, FLOOR, FLOOR + 1.02, green, LIT, faces)
	p.box(seen, -1.0, OFFICE.x, OFFICE.y, OFFICE_Z, WIDE, FLOOR + 1.02, FLOOR + 1.95, Color(0.34, 0.36, 0.30, 1.0), LIT, faces)
	p.box(seen, -1.0, OFFICE.x - 0.05, OFFICE.y + 0.05, OFFICE_Z - 0.05, WIDE, FLOOR + 1.95, FLOOR + 2.32, green, LIT, faces | RailPen.TOP | RailPen.BELOW)
	p.box(seen, -1.0, OFFICE.x + 0.3, OFFICE.y - 0.3, OFFICE_Z - 0.22, OFFICE_Z, FLOOR + 0.98, FLOOR + 1.03, Color(0.10, 0.055, 0.03, 0.5), LIT, faces | RailPen.TOP | RailPen.BELOW)
	for x: float in [OFFICE.x + 1.1, OFFICE.y - 1.1]:
		p.box(seen, -1.0, x - 0.42, x + 0.42, OFFICE_Z - 0.012, OFFICE_Z, FLOOR + 1.08, FLOOR + 1.82, Color(0.04, 0.045, 0.045, 0.9), LIT, RailPen.NEAR)
	p.box(solid, -1.0, OFFICE.x, OFFICE.y, OFFICE_Z, WIDE, FLOOR, FLOOR + 2.6, green, STONE, faces)


## Where the boxes between the gates stand (z). One goes through between them.
static func gates() -> PackedFloat32Array:
	return PackedFloat32Array([-3.66, -2.44, -1.22, 0.0, 1.22, 2.44, 3.66])


## The way of the trains from the end of the platforms (or of the landings) to the opening in the wall of the great hall, which is wider than the tracks and lies a little to one side: from z0 to z1 and up to `high`.
static func _sleeve(p: RailPen, from: float, to: float, z0: float, z1: float, high: float, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var both: Array[MeshBuilder] = [seen, solid]
	var out := Vector3(signf(to - from), 0.0, 0.0)
	var left := minf(TRACK, z1)
	var right := maxf(-TRACK, z0)
	_wall(p, both, Vector2(from, left), Vector2(to, left), -1.4, OVER, Vector3.FORWARD, RailStation.PANEL, LIT)
	_wall(p, both, Vector2(from, -TRACK), Vector2(to, right), -1.4, OVER, Vector3.BACK, RailStation.PANEL, LIT)
	_flat(p, both, from, to, -TRACK, TRACK, OVER, false, RailStation.PANEL)
	# What one sees of the gallery through the opening.
	for q: Vector4 in [Vector4(left, z1 + 0.1, -2.5, high + 0.1), Vector4(right, left, -2.5, -1.1), Vector4(right, left, OVER, high + 0.1)]:
		if q.w > q.z + 0.02:
			_wall(p, both, Vector2(to, q.x), Vector2(to, q.y), q.z, q.w, out, RailStation.PANEL, RailStation.PAINT)


# --- What one sees from close by, and on foot ---

static func add_fittings(p: RailPen, title: String, piece: int, mb: MeshBuilder) -> void:
	const SIGN := RailStation.SIGN
	var before := mb.size()
	if piece < UP:
		_fit_bay(p, title, piece, mb)
	elif piece == UP:
		for side: float in [-1.0, 1.0]:
			RailStation._tube(p, mb, 39.6, HEAD_AT - 0.11, side * 6.4, true, -100.0)
			p.sign_at(mb, "SORTIE", LANDING.y - 0.02, HEAD_AT - 0.50, side * 6.6, 1.30, 0.31, Vector2(-1.0, 0.0), 0.8, SIGN)
			for k in 4:
				var x := LANDING.x - 2.0 - k * 3.8
				RailStation._tube(p, mb, x, RailStation.LEVEL - (LANDING.x - x) * RailStation.SLOPE + RailStation.HEAD - 0.12, side * 8.3, true, -100.0)
	elif piece == BELOW:
		var plain := Vector2(RailStation.PLAIN, 0.0)
		for q: Vector2 in [Vector2(20.6, -6.8), Vector2(20.6, 0.0), Vector2(20.6, 6.8), Vector2(26.0, -2.0), Vector2(26.0, 2.0), Vector2(31.4, -2.0), Vector2(31.4, 2.0), Vector2(36.8, -1.6), Vector2(36.8, 2.0), Vector2(41.6, 0.0)]:
			RailStation._tube(p, mb, q.x, CEILING - 0.08, q.y, q.x < 22.0, -100.0)
		for side: float in [-1.0, 1.0]:
			# Up to which train, over the foot of the stairs; and on the way there.
			p.sign_at(mb, RailStation._bound_for(p, side), FOOT - 0.03, FLOOR + RailStation.HEAD + 0.22, side * 8.3, 1.35, 0.247, Vector2(-1.0, 0.0), 0.8, SIGN)
			p.sign_at(mb, RailStation._bound_for(p, side), CROSS.x + 0.03, FLOOR + 2.35, side * 2.6, 1.9, 0.347, Vector2(1.0, 0.0), 0.8, SIGN)
			p.sign_at(mb, "poster_%d" % posmod(hash(title) + int(side) * 3, StationSigns.POSTERS), 27.4, FLOOR + 1.62, side * (WIDE - 0.03), 2.9, 2.04, Vector2(0.0, -side), 0.85, RailStation.PAPER)
		p.sign_at(mb, "SORTIE", HALL.y - 0.03, DOOR_TOP + 0.33, 0.0, 1.5, 0.36, Vector2(-1.0, 0.0), 0.8, SIGN)
		p.sign_at(mb, "SORTIE", FOOT + 0.1, CEILING - 0.28, 0.0, 1.5, 0.36, Vector2(-1.0, 0.0), 0.8, SIGN)
		p.sign_at(mb, "GUICHET", (OFFICE.x + OFFICE.y) * 0.5, FLOOR + 2.135, -OFFICE_Z + 0.07, 1.2, 0.29, Vector2(0.0, 1.0), 0.8, SIGN)
		p.sign_at(mb, "plan " + p.line.name, 37.3, FLOOR + 1.65, WIDE - 0.03, 3.6, 0.226, Vector2(0.0, -1.0), 0.9, SIGN)
		# Outside, over the door.
		var outside := mb.size()
		p.box(mb, 1.0, WALL + 0.02, WALL + 0.16, -1.75, 1.75, DOOR_TOP + 0.05, DOOR_TOP + 0.72, RailStation.IRON, plain, RailPen.ALL)
		p.sign_at(mb, "METROPOLITAIN", WALL + 0.17, DOOR_TOP + 0.55, 0.0, 3.0, 0.272, Vector2(1.0, 0.0), 0.7, SIGN)
		p.sign_at(mb, title, WALL + 0.17, DOOR_TOP + 0.22, 0.0, 1.6, 0.292, Vector2(1.0, 0.0), 0.7, SIGN)
		RailStation.lamps_on(mb, before)
		for i in range(outside, mb.size()):
			mb.uv2s[i].y = 0.0
		return
	RailStation.lamps_on(mb, before)


## Lamps, plates, benches and posters as everywhere. Between the bays pairs of pilasters, whose capitals reach over the frieze, and the mouldings of the ceiling.
static func _fit_bay(p: RailPen, title: String, i: int, mb: MeshBuilder) -> void:
	const PLAIN := RailStation.PLAIN
	var a := -RailStation.LONG + i * RailStation.BAY
	var b := a + RailStation.BAY
	var plain := Vector2(PLAIN, 0.0)
	var z := RailStation.INSIDE
	var over := profile()
	for side: float in [-1.0, 1.0]:
		RailStation.furnish(p, i, RailStation.BAYS, (a + b) * 0.5, side, TOP, title, mb)
		p.box(mb, side, a, b, z - 0.05, z, FRIEZE.x, FRIEZE.x + 0.06, GREEN, plain, RailPen.TOP | RailPen.BELOW | RailPen.NEAR)
		p.box(mb, side, a, b, z - 0.09, z, FRIEZE.y - 0.07, FRIEZE.y, GREEN, plain, RailPen.TOP | RailPen.BELOW | RailPen.NEAR)
		p.box(mb, side, a, b, COVE - 0.12, COVE - 0.04, TOP - 0.05, TOP, MOULDING, plain, RailPen.BELOW | RailPen.SIDES)
		if i > 0:
			for k: float in [-0.21, 0.21]:
				_pilaster(p, side, a + k, mb)
			# The ceiling has a rib over each pair.
			for k in over.size() - 1:
				var u := over[k]
				var v := over[k + 1]
				var d := Vector3(0.0, -0.03, 0.0)
				p.quad(mb, Vector3(a - 0.3, u.y, side * u.x) + d, Vector3(a + 0.3, u.y, side * u.x) + d, Vector3(a + 0.3, v.y, side * v.x) + d, Vector3(a - 0.3, v.y, side * v.x) + d, Vector3(0.0, -1.0, -side * 0.5), MOULDING, plain)
		if i % 6 == 3:
			var m := a + 0.72
			p.box(mb, side, m - 0.17, m + 0.17, z - 0.22, z, RailStation.LEVEL + 0.52, RailStation.LEVEL + 1.05, YELLOW, plain, RailPen.ALL)
			p.box(mb, side, m - 0.13, m + 0.13, z - 0.225, z - 0.22, RailStation.LEVEL + 0.86, RailStation.LEVEL + 0.98, RailStation.DARK, plain, RailPen.NEAR)


static func _pilaster(p: RailPen, side: float, x: float, mb: MeshBuilder) -> void:
	var plain := Vector2(RailStation.PLAIN, 0.0)
	var z := RailStation.INSIDE
	var faces := RailPen.NEAR | RailPen.ENDS
	p.box(mb, side, x - 0.15, x + 0.15, z - 0.09, z, RailStation.LEVEL, RailStation.LEVEL + 0.28, GREEN * 0.7, plain, faces | RailPen.TOP)
	p.box(mb, side, x - 0.12, x + 0.12, z - 0.05, z, RailStation.LEVEL + 0.28, 3.42, GREEN, plain, faces)
	for k: float in [-0.055, 0.055]:
		p.box(mb, side, x + k - 0.022, x + k + 0.022, z - 0.07, z - 0.05, RailStation.LEVEL + 0.4, 3.34, GREEN * 1.35, plain, faces)
	p.box(mb, side, x - 0.15, x + 0.15, z - 0.10, z, 3.42, 3.50, GREEN * 1.2, plain, faces | RailPen.TOP | RailPen.BELOW)
	# A shell: seven ribs like a fan that leans into the room.
	var foot := Vector3(x, 3.50, side * (z - 0.07))
	const RIBS := 7
	for k in RIBS:
		var u := Vector2.from_angle(lerpf(PI * 0.93, PI * 0.07, float(k) / RIBS))
		var v := Vector2.from_angle(lerpf(PI * 0.93, PI * 0.07, float(k + 1) / RIBS))
		var m := (u + v) * 0.5
		var lean := -side * 0.16
		var tip := foot + Vector3(m.x * 0.19, m.y * 0.50, lean * 1.25)
		p.quad(mb, foot, foot + Vector3(u.x * 0.17, u.y * 0.43, lean * u.y), tip, foot + Vector3(m.x * 0.06, 0.05, lean * 0.4), Vector3(u.x, 0.3, -side), GREEN * 1.25, plain)
		p.quad(mb, foot, foot + Vector3(v.x * 0.17, v.y * 0.43, lean * v.y), tip, foot + Vector3(m.x * 0.06, 0.05, lean * 0.4), Vector3(v.x, 0.3, -side), GREEN * 0.95, plain)


## From before the door to the end of a platform.
static func way_up(side: float) -> Array[Vector3]:
	var level := RailStation.LEVEL
	var z := side * (NEAR + FAR) * 0.5
	return [Vector3(BEFORE.x, FLOOR, BEFORE.y), Vector3(HALL.y, FLOOR, 0.0), Vector3(GATES + 1.5, FLOOR, side * 0.61), Vector3(GATES - 1.0, FLOOR, side * 0.61), Vector3(FOOT + 0.8, FLOOR, side * 2.6), Vector3(20.6, FLOOR, side * 5.2),
		Vector3(FOOT - 1.4, FLOOR, z), Vector3(FOOT, FLOOR, z), Vector3(LANDING.x, level, z), Vector3(LANDING.x + 1.3, level, z), Vector3(LANDING.x + 1.3, level, side * 6.1), Vector3(LANDING.x - 1.0, level, side * 6.0)]


## The ground that it takes inside the great hall, where nobody walks anyway.
static func footprints() -> Array[Vector4]:
	return [Vector4(CROSS.x, HALL.y, 0.0, FAR)]


# --- The walls of the great hall ---

## Where this station is, or an empty transform. Its axes: x along, y up, z to the left.
static func place(line: RailLine) -> Transform3D:
	for i in line.stations.size():
		if RailStation.has(line, i) and RailStation.PLAN[line.stations[i]][0] == RailStation.GALLERY:
			var p := RailStation.pen(line, i, Vector3.ZERO)
			var ahead := p.at(44.0, 0.0, 0.0) - p.at(-44.0, 0.0, 0.0)
			ahead.y = 0.0
			ahead = ahead.normalized()
			return Transform3D(Basis(ahead, Vector3.UP, ahead.cross(Vector3.UP)), p.at(0.0, 0.0, 0.0))
	return Transform3D(Basis(), Vector3.INF)


## The rooms in here, as boxes: some walls and windows on the inner side of the great hall stand in them.
static func rooms() -> Array:
	# Each reaches a little into the next and past its own walls, which have no outer side, or slivers of a wall stay in the corners.
	var more := Vector3(0.2, 0.0, 0.1)
	var out := [OPENINGS[2], [Vector3(HALL.x, FLOOR - 0.02, -WIDE) - more, Vector3(HALL.y, CEILING + 0.02, WIDE)], [Vector3(CROSS.x, FLOOR - 0.02, -FAR) - more, Vector3(HALL.x, CEILING + 0.02, FAR) + more],
		[Vector3(-LANDING.y, -1.2, -RailStation.INSIDE), Vector3(LANDING.y, TOP, RailStation.INSIDE)]]
	var step := (LANDING.x - FOOT) / STEPS_OF
	for side: float in [-1.0, 1.0]:
		var z := Vector2(minf(side * NEAR, side * FAR), maxf(side * NEAR, side * FAR))
		out.append([Vector3(LANDING.x, RailStation.LEVEL - 0.02, minf(side * TRACK, side * FAR)) - more, Vector3(LANDING.y, OVER, maxf(side * TRACK, side * FAR)) + more])
		for k in STEPS_OF:
			var a := FOOT + k * step
			out.append([Vector3(a, lerpf(FLOOR, RailStation.LEVEL, float(k) / STEPS_OF) - 0.3, z.x) - more, Vector3(a + step, lerpf(CEILING, OVER, float(k + 1) / STEPS_OF) + 0.1, z.y) + more])
	return out


## Opens the door in the mesh of a landmark, if it is this one, and takes out what stands in the station.
static func open(line: RailLine, d: Dictionary) -> void:
	var at := place(line)
	var origin: Vector3 = d["origin"][0]
	if at.origin == Vector3.INF or (d["v"] as PackedVector3Array).is_empty() or Vector2(at.origin.x - origin.x, at.origin.z - origin.z).length() > 250.0:
		return
	at.origin -= origin
	var back := at.affine_inverse()
	var v: PackedVector3Array = d["v"]
	var n: PackedVector3Array = d["n"]
	var c: PackedColorArray = d["c"]
	var u: PackedVector2Array = d["u"]
	var index: PackedInt32Array = d["i"]
	var left := PackedInt32Array()
	var those := rooms()
	var is_open := false
	for i in range(0, index.size(), 3):
		var t := PackedVector3Array([back * v[index[i]], back * v[index[i + 1]], back * v[index[i + 2]]])
		var parts: Array[PackedVector3Array] = [t]
		var is_cut := false
		if _touches(t, REACH):
			for box: Array in those:
				var next: Array[PackedVector3Array] = []
				for q in parts:
					if _touches(q, box):
						next.append_array(_without(q, box))
						is_cut = true
					else:
						next.append(q)
				parts = next
		if not is_cut:
			left.append_array([index[i], index[i + 1], index[i + 2]])
			continue
		is_open = true
		for q in parts:
			var first := v.size()
			for k in q.size():
				var w := RailCut._shares(q[k], t[0], t[1], t[2])
				v.append(at * q[k])
				n.append((n[index[i]] * w.x + n[index[i + 1]] * w.y + n[index[i + 2]] * w.z).normalized())
				c.append(c[index[i]] * w.x + c[index[i + 1]] * w.y + c[index[i + 2]] * w.z)
				u.append(u[index[i]])
				if k > 1 and (q[k] - q[0]).cross(q[k - 1] - q[0]).length_squared() > 0.000004:
					left.append_array([first, first + k - 1, first + k])
	if is_open:
		d["v"] = v
		d["n"] = n
		d["c"] = c
		d["u"] = u
		d["i"] = left


## Opens the same walls for the physics, in what a chunk holds.
static func open_hits(line: RailLine, d: Dictionary, shift: Vector3) -> void:
	var at := place(line)
	if at.origin == Vector3.INF:
		return
	at.origin += shift
	var back := at.affine_inverse()
	var hits: PackedVector3Array = d["hit"]
	var left := PackedVector3Array()
	for i in range(0, hits.size(), 3):
		var pieces_: Array[PackedVector3Array] = [PackedVector3Array([back * hits[i], back * hits[i + 1], back * hits[i + 2]])]
		var was_cut := false
		for box: Array in OPENINGS:
			var next: Array[PackedVector3Array] = []
			for t in pieces_:
				if _touches(t, box):
					next.append_array(_without(t, box))
					was_cut = true
				else:
					next.append(t)
			pieces_ = next
		if not was_cut:
			left.append_array(hits.slice(i, i + 3))
			continue
		for q in pieces_:
			for k in range(1, q.size() - 1):
				left.append_array([at * q[0], at * q[k], at * q[k + 1]])
	d["hit"] = left


static func _touches(t: PackedVector3Array, box: Array) -> bool:
	var low := t[0]
	var high := t[0]
	for q in t:
		low = low.min(q)
		high = high.max(q)
	var a: Vector3 = box[0]
	var b: Vector3 = box[1]
	return high.x > a.x and low.x < b.x and high.y > a.y and low.y < b.y and high.z > a.z and low.z < b.z


## What of a flat piece lies outside a box.
static func _without(t: PackedVector3Array, box: Array) -> Array[PackedVector3Array]:
	var out: Array[PackedVector3Array] = []
	var rest := t
	for axis: int in [Vector3.AXIS_Z, Vector3.AXIS_Y, Vector3.AXIS_X]:
		for k in 2:
			var edge: float = box[k][axis]
			var sign_ := 1.0 if k == 0 else -1.0
			var within := PackedVector3Array()
			var beyond := PackedVector3Array()
			var last := rest[-1]
			for q in rest:
				var was := (last[axis] - edge) * sign_
				var is_ := (q[axis] - edge) * sign_
				if (was > 0.0) != (is_ > 0.0):
					var m := last.lerp(q, was / (was - is_))
					within.append(m)
					beyond.append(m)
				if is_ > 0.0:
					within.append(q)
				else:
					beyond.append(q)
				last = q
			if beyond.size() > 2:
				out.append(beyond)
			if within.size() < 3:
				return out
			rest = within
	return out
