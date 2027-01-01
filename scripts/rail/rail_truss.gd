class_name RailTruss
## The two great bridges of line 2 (1902): it crosses the tracks of the Gare du Nord in two spans of 74 m and those of the Gare de l'Est in one, between girders of steel whose upper edge is bowed. Where they begin and end
## stand four towers of stone with a round gable and the arms of the city, where they meet two piers. Drawn after photos (research folder, Metro/Stations of line 2/Bridges over the railways). The baked map has the plain deck of the
## viaduct there, on columns, which RailDeck takes away, and the towers as houses (RailPlots).
## Everything is counted along the line itself, with the pen of RailDeck.

## For each line: the first and the last metre of a bridge, and how many spans it has. The deck begins inside the towers, where a piece of the baked one ends (`DECK`: from, to).
const BRIDGES := {"2": [Vector3(6669.0, 6816.6, 2.0), Vector3(7128.0, 7199.8, 1.0)]}
const DECK := {"2": [Vector2(6665.9, 6816.8), Vector2(7127.0, 7199.1)]}
const TOWERS := {"2": [Vector2(6664.6, 6820.9), Vector2(7123.7, 7204.3)]}          ## Their middles.

const PANELS := 17
const NEAR := 4.30                        ## The girders, from the middle of the line,
const FAR := 4.78
const LOW := -1.35                        ## from here
const FOOT := 0.28                        ## (the upper edge of their lower chord)
const END := 5.0                          ## to here at both ends of a span,
const CROWN := 8.8                        ## and to here in the middle of it.
const CHORD := 0.44
const POST := 0.17
const PIER := Vector2(1.0, 4.55)          ## Half its width, and how far its middle is from that of the line.

const STREET := -7.2                      ## It lies so far below the rails here, give or take half a metre.
const DEEP := -8.6

const TOWER_IN := 2.35                    ## The base of a tower reaches below the deck.
const TOWER_OUT := 7.25
const BASE := 3.9                         ## Half as long as it is along the line.
const PLINTH := 3.15                      ## The same of what stands on it,
const SHAFT := 1.95                       ## and of the tower itself.
const SHAFT_IN := 4.98
const SHAFT_TOP := 8.7
const GABLE := 1.75                       ## The round part above it.
const STRIPS := 10
const STONE := RailCanopy.STONE
const LIME := RailCanopy.LIME

enum { FLOOR = 10, FRAME, TOWER, MIDDLE }


## What there is to draw, as RailDeck has it: what, from where to where, and which side.
static func parts(line: RailLine) -> Array[Vector4]:
	var out: Array[Vector4] = []
	for d: Vector2 in DECK.get(line.name, []):
		for piece in line.pieces(d.x, d.y, RailDeck.LONGEST):
			out.append(Vector4(FLOOR, piece.x, piece.y, 0.0))
	for b: Vector3 in BRIDGES.get(line.name, []):
		var one := (b.y - b.x) / b.z
		for k in int(b.z):
			for i in PANELS:
				out.append(Vector4(FRAME, b.x + one * (k + float(i) / PANELS), b.x + one * (k + float(i + 1) / PANELS), i))
			if k > 0:
				for side: float in [-1.0, 1.0]:
					out.append(Vector4(MIDDLE, b.x + one * k, b.x + one * k, side))
	for t: Vector2 in TOWERS.get(line.name, []):
		for s: float in [t.x, t.y]:
			for side: float in [-1.0, 1.0]:
				out.append(Vector4(TOWER, s, s, side))
	return out


## How far beside the middle of the line these need the room, and from how far below the rails, or nothing where there is none of them.
static func room(line: RailLine, s: float) -> Vector2:
	for t: Vector2 in TOWERS.get(line.name, []):
		if absf(s - t.x) < BASE + 1.0 or absf(s - t.y) < BASE + 1.0:
			return Vector2(TOWER_OUT + 0.3, 8.0)
		if s > t.x and s < t.y:
			return Vector2(FAR + 0.3, 1.6)
	return Vector2.ZERO


## The piers in the middle: nothing else stands there.
static func boxes(line: RailLine) -> Array[RailRoom.Box]:
	var out: Array[RailRoom.Box] = []
	for part in parts(line):
		if int(part.x) == MIDDLE:
			out.append(RailRoom.Box.new(line.at(part.y - PIER.x - 0.2, part.w * PIER.y), line.at(part.y + PIER.x + 0.2, part.w * PIER.y), PIER.x + 0.2, false))
	return out


static func add(line: RailLine, part: Vector4, shift: Vector3, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var p := RailDeck.pen(line, shift)
	match int(part.x):
		FLOOR:
			_floor(p, part.y, part.z, seen)
		FRAME:
			_panel(p, part.y, part.z, int(part.w), seen)
		MIDDLE:
			_pier(p, part.y, part.w, seen, solid)
		TOWER:
			_tower(p, part.y, part.w, seen, solid)


static func _floor(p: RailPen, a: float, b: float, seen: MeshBuilder) -> void:
	var around := RailPen.TOP | RailPen.BELOW | RailPen.SIDES
	p.box(seen, 1.0, a, b, -NEAR, NEAR, -1.12, -0.16, RailDeck.STEEL, RailDeck.PAINT, RailPen.TOP | RailPen.BELOW)
	for side: float in [-1.0, 1.0]:
		p.box(seen, side, a, b, 4.02, 4.22, 1.06, 1.16, RailDeck.STEEL, RailDeck.PAINT, around)
		p.box(seen, side, a, a + 0.09, 4.03, 4.21, -0.16, 1.12, RailDeck.STEEL, RailDeck.PAINT, RailPen.SIDES | RailPen.ENDS)
	p.box(seen, 1.0, a - 0.15, a + 0.15, -NEAR, NEAR, -1.42, -1.10, RailDeck.RIM, RailDeck.PAINT, RailPen.BELOW | RailPen.ENDS)


## How high the girders are at the i-th post of a span.
static func top(i: int) -> float:
	var t := 2.0 * i / PANELS - 1.0
	return CROWN - (CROWN - END) * t * t


static func _panel(p: RailPen, a: float, b: float, i: int, seen: MeshBuilder) -> void:
	var around := RailPen.TOP | RailPen.BELOW | RailPen.SIDES
	var paint := RailDeck.PAINT
	var from := top(i)
	var to := top(i + 1)
	var ends := (RailPen.START if i == 0 else 0) | (RailPen.END if i == PANELS - 1 else 0)
	for side: float in [-1.0, 1.0]:
		p.box(seen, side, a, b, NEAR, FAR, LOW, FOOT, RailDeck.RIM, paint, around | ends)
		p.slant(seen, side, a, b, NEAR, FAR, from - CHORD, from, to - CHORD, to, RailDeck.RIM, paint, around | ends)
		var posts := [Vector2(a if i > 0 else a + POST, from)]
		if i == PANELS - 1:
			posts.append(Vector2(b - POST, to))
		for q: Vector2 in posts:
			p.box(seen, side, q.x - POST, q.x + POST, NEAR + 0.05, FAR - 0.05, FOOT, q.y - CHORD * 0.5, RailDeck.RIM, paint, RailPen.SIDES | RailPen.ENDS)
		# The braces lean towards the ends of the span. Both ways in the middle.
		var thick := 0.17 * Vector2(b - a, from - CHORD - FOOT).length() / (b - a)
		for way: float in [-1.0, 1.0]:
			if (way < 0.0 and i <= PANELS / 2 + 1) or (way > 0.0 and i >= PANELS / 2 - 1):
				var low := FOOT + thick
				var here := (from if way < 0.0 else to) - CHORD - thick
				p.slant(seen, side, a, b, NEAR + (0.10 if way < 0.0 else 0.22), FAR - (0.22 if way < 0.0 else 0.10), (here if way < 0.0 else low) - thick, (here if way < 0.0 else low) + thick,
					(low if way < 0.0 else here) - thick, (low if way < 0.0 else here) + thick, RailDeck.RIM, paint, around)
	# What holds both girders upright, above the trains.
	var across := [Vector2(a, from)]
	if i == PANELS - 1:
		across.append(Vector2(b - POST, to))
	for q: Vector2 in across:
		p.box(seen, 1.0, q.x - 0.13, q.x + 0.13, -NEAR, NEAR, q.y - CHORD, q.y - 0.12, RailDeck.RIM, paint, RailPen.ALL)
	var w := NEAR * (1.0 if i % 2 == 0 else -1.0)
	for up: bool in [true, false]:
		var y := 0.16 if up else 0.24
		p.quad(seen, Vector3(a, from - y, -w), Vector3(a + 0.3, from - y, -w), Vector3(b, to - y, w), Vector3(b - 0.3, to - y, w), Vector3.UP if up else Vector3.DOWN, RailDeck.RIM, paint)


static func _pier(p: RailPen, s: float, side: float, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var near := PIER.y - PIER.x
	var far := PIER.y + PIER.x
	RailCanopy._courses(p, side, s, PIER.x, near, far, STREET + 0.75, -2.3, seen)
	p.box(seen, side, s - PIER.x - 0.22, s + PIER.x + 0.22, near - 0.22, far + 0.22, DEEP, STREET + 0.75, STONE, LIME, RailPen.SIDES | RailPen.ENDS | RailPen.TOP)
	p.box(seen, side, s - PIER.x - 0.2, s + PIER.x + 0.2, near - 0.2, far + 0.2, -2.3, -1.75, STONE, LIME, RailPen.ALL)
	p.box(seen, side, s - 0.45, s + 0.45, NEAR - 0.1, FAR + 0.1, -1.75, LOW, RailDeck.RIM, RailDeck.PAINT, RailPen.SIDES | RailPen.ENDS)
	p.box(solid, side, s - PIER.x - 0.2, s + PIER.x + 0.2, near - 0.2, far + 0.2, DEEP, -1.75, STONE, LIME, RailPen.SIDES | RailPen.ENDS | RailPen.TOP)


static func _tower(p: RailPen, s: float, side: float, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var walls := RailPen.SIDES | RailPen.ENDS
	# The base, in rounded courses, reaches below the deck and carries it.
	p.box(seen, side, s - BASE - 0.12, s + BASE + 0.12, TOWER_IN - 0.12, TOWER_OUT + 0.12, DEEP, STREET + 0.8, STONE, LIME, walls | RailPen.TOP)
	RailCanopy._courses(p, side, s, BASE, TOWER_IN, TOWER_OUT, STREET + 0.8, -2.05, seen)
	p.box(seen, side, s - BASE - 0.14, s + BASE + 0.14, TOWER_IN - 0.14, TOWER_OUT + 0.14, -2.05, -1.70, STONE, LIME, RailPen.ALL)
	p.box(solid, side, s - BASE, s + BASE, TOWER_IN, TOWER_OUT, DEEP, -1.70, STONE, LIME, walls | RailPen.TOP)
	# Above the deck it stands beside it: a plinth, and a shaft that two scrolls lean against.
	var far := TOWER_OUT - 0.15
	p.box(seen, side, s - PLINTH, s + PLINTH, SHAFT_IN, far, -1.70, 1.05, STONE, LIME, walls)
	p.box(seen, side, s - PLINTH - 0.1, s + PLINTH + 0.1, SHAFT_IN - 0.06, far + 0.1, 1.05, 1.30, STONE, LIME, RailPen.ALL)
	p.box(solid, side, s - PLINTH, s + PLINTH, SHAFT_IN, far, -1.70, 1.30, STONE, LIME, walls | RailPen.TOP)
	p.box(seen, side, s - SHAFT, s + SHAFT, SHAFT_IN, far, 1.30, SHAFT_TOP, STONE, LIME, walls)
	p.box(solid, side, s - SHAFT, s + SHAFT, SHAFT_IN, far, 1.30, SHAFT_TOP + GABLE, STONE, LIME, walls | RailPen.TOP)
	for way: float in [-1.0, 1.0]:
		for k in 5:
			var a := _scroll(k)
			var b := _scroll(k + 1)
			p.quad(seen, Vector3(s + way * a.x, a.y, side * (SHAFT_IN + 0.3)), Vector3(s + way * b.x, b.y, side * (SHAFT_IN + 0.3)), Vector3(s + way * b.x, b.y, side * (far - 0.3)), Vector3(s + way * a.x, a.y, side * (far - 0.3)), Vector3(way, 0.4, 0.0), STONE, LIME)
			for z: float in [SHAFT_IN + 0.3, far - 0.3]:
				p.quad(seen, Vector3(s + way * a.x, a.y, side * z), Vector3(s + way * b.x, b.y, side * z), Vector3(s + way * SHAFT, b.y, side * z), Vector3(s + way * SHAFT, a.y, side * z), Vector3(0.0, 0.0, side if z > 6.0 else -side), STONE, LIME)
	for row: Array in [[SHAFT_TOP - 0.55, SHAFT_TOP - 0.42, 0.05], [SHAFT_TOP, SHAFT_TOP + 0.22, 0.12], [SHAFT_TOP + 0.22, SHAFT_TOP + 0.5, 0.28]]:
		p.box(seen, side, s - SHAFT - row[2], s + SHAFT + row[2], SHAFT_IN - row[2], far + row[2], row[0], row[1], STONE, LIME, RailPen.ALL)
	# The round gable, with the arms of the city below it.
	var y := SHAFT_TOP + 0.5
	for k in STRIPS:
		var u := Vector2.from_angle(PI * k / STRIPS) * Vector2(SHAFT + 0.1, GABLE - 0.5)
		var v := Vector2.from_angle(PI * (k + 1) / STRIPS) * Vector2(SHAFT + 0.1, GABLE - 0.5)
		for z: float in [SHAFT_IN - 0.05, far + 0.05]:
			p.quad(seen, Vector3(s + u.x, y, side * z), Vector3(s + v.x, y, side * z), Vector3(s + v.x, y + v.y, side * z), Vector3(s + u.x, y + u.y, side * z), Vector3(0.0, 0.0, side if z > 6.0 else -side), STONE, LIME)
		p.quad(seen, Vector3(s + u.x, y + u.y, side * (SHAFT_IN - 0.05)), Vector3(s + v.x, y + v.y, side * (SHAFT_IN - 0.05)), Vector3(s + v.x, y + v.y, side * (far + 0.05)), Vector3(s + u.x, y + u.y, side * (far + 0.05)), Vector3(u.x + v.x, 2.0, 0.0), STONE, LIME)
	_arms(p, s, side, far, seen)


static func _scroll(k: int) -> Vector2:
	var t := k / 5.0
	return Vector2(SHAFT + (PLINTH - 0.15 - SHAFT) * (1.0 - t) * (1.0 - t) + 0.02, 1.30 + 3.4 * t)


## An oval shield with a crown above it and leaves around its foot.
static func _arms(p: RailPen, s: float, side: float, z: float, seen: MeshBuilder) -> void:
	var c := Vector2(s, 6.55)
	var looks := Vector3(0.0, 0.0, side)
	for k in 12:
		var a := Vector2.from_angle(TAU * k / 12.0) * Vector2(0.78, 0.92)
		var b := Vector2.from_angle(TAU * (k + 1) / 12.0) * Vector2(0.78, 0.92)
		var at := func(q: Vector2, out: float) -> Vector3: return Vector3(c.x + q.x, c.y + q.y, side * (z + out))
		p.quad(seen, at.call(Vector2.ZERO, 0.22), at.call(a * 0.78, 0.13), at.call(b * 0.78, 0.13), at.call(Vector2.ZERO, 0.22), looks, STONE, LIME)
		p.quad(seen, at.call(a * 0.78, 0.13), at.call(b * 0.78, 0.13), at.call(b * 0.86, 0.24), at.call(a * 0.86, 0.24), looks, STONE * 0.8, LIME)
		p.quad(seen, at.call(a * 0.86, 0.24), at.call(b * 0.86, 0.24), at.call(b, 0.0), at.call(a, 0.0), looks + Vector3(a.x, a.y, 0.0), STONE, LIME)
		if k >= 6:
			# The leaves hang from both sides of it and meet below.
			var u := a * Vector2(1.45, 1.55)
			var v := b * Vector2(1.45, 1.55)
			p.quad(seen, at.call(a * 1.06, 0.0), at.call(b * 1.06, 0.0), at.call((b * 1.06 + v) * 0.5, 0.20), at.call((a * 1.06 + u) * 0.5, 0.20), looks + Vector3(-a.x, -a.y, 0.0), STONE * 0.92, LIME)
			p.quad(seen, at.call((a * 1.06 + u) * 0.5, 0.20), at.call((b * 1.06 + v) * 0.5, 0.20), at.call(v, 0.0), at.call(u, 0.0), looks + Vector3(a.x, a.y, 0.0), STONE * 0.92, LIME)
	p.slant(seen, side, s - 0.42, s + 0.42, z - 0.02, z + 0.24, 7.62, 7.95, 7.62, 7.95, STONE, LIME, RailPen.ALL)
	for x: float in [-0.34, 0.0, 0.34]:
		p.box(seen, side, s + x - 0.08, s + x + 0.08, z - 0.02, z + 0.2, 7.95, 8.1, STONE, LIME, RailPen.ALL)
	p.box(seen, side, s - 0.13, s + 0.13, z - 0.02, z + 0.15, 4.35, 5.2, STONE * 0.92, LIME, RailPen.ALL)
