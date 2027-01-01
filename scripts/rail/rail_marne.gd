class_name RailMarne
## Line 8's bridge over the Marne (1970), the only place where it sees the sky: from the mouth of its tunnel at Charenton over a bank, the Quai des Carrières, both roadways of the motorway and the river to its other mouth at
## Maisons-Alfort, always downhill. Two plates of steel stand between the tracks and carry a slab of concrete to both sides; where they rest on the pier on the bank they are twice as deep.
## Drawn after a section of 1970 and photos (research folder, Metro/Viaduct over the Marne). It was grey-blue then, and is green only since 2010.
## The baked map has a plain deck there, up to 1.8 m too high (overpasses.py, with the register's heights): `gone` says what of it RailBed takes away.
## Everything is counted along the line itself, with the pen of RailDeck.

const LINE := "8"
## Places in the city (x, z), so that they stay where they are if the line gets longer somewhere else.
const BANK := Vector2(5236.8, 4101.4)     ## Here the bank ends before the sidewalk of the quay,
const NORTH := Vector2(5249.8, 4123.2)    ## and here the slab over it, and the bridge begins.
const PIERS: Array[Vector2] = [Vector2(5264.2, 4147.2), Vector2(5293.6, 4196.1), Vector2(5322.4, 4244.1)]          ## Between the roadways of the motorway, on the bank of the river (`DEEP`) and in it.
const DEEP := 1
const SOUTH := Vector2(5337.6, 4269.6)

const PLATE := Vector2(0.27, 0.33)        ## The two plates, beside the middle of the line: a train passes 0.25 m beside them.
const TOP := 0.92                         ## Their upper edge (m above the rails),
const FOOT := -2.45                       ## their lower one,
const FOOT_DEEP := -4.90                  ## and that on the pier where they are deepest,
const GROWS := 15.0                       ## from so far on both sides of it.
const SLAB := Vector2(-0.62, -0.16)       ## From here to there.
const EDGE := Vector2(4.02, 4.22)         ## The beam along its edges,
const EDGE_HIGH := Vector2(-1.35, 0.42)   ## and how high that is.
const WIDE := 4.60                        ## Half as wide are the bank and the slab over the quay.
const LOW := -8.6                         ## The ground beside the bank lies less far below the rails,
const LOWEST := -14.5                     ## and so does the bed of the river.
const BLOCK := Vector2(4.30, 5.35)        ## The blocks of concrete on both sides of its ends,
const BLOCK_HIGH := 1.30
const HALF := 1.75                        ## and half as long as they are.
const LEG := [Vector2(0.12, 1.62), Vector2(0.48, 1.22)]          ## A leg of a pier at its upper and at its lower end: from here to there beside the middle of the line,
const LEG_HALF := Vector2(0.62, 0.45)     ## and half its length along it.

const STEEL := Color(0.150, 0.205, 0.255, 0.0)
const DARK := Color(0.105, 0.145, 0.180, 0.0)
const PAINT := RailDeck.PAINT
const CONCRETE := Color(0.50, 0.49, 0.455, 0.3)
const STONE := Vector2(ParisLook.LIMESTONE, ParisDetail.SURFACE)

enum { EARTH = 20, QUAY, BRIDGE, PIER, END, COVER }

## The ground before the second tunnel rises to the street on one side only, and a house stands right behind. So the tunnel begins before that house, below a slab of concrete (Way.covered in rails.py).
const COVER_HALF := 5.15                  ## Half its width,
const COVER_HIGH := Vector2(4.72, 5.10)   ## and how high it lies at both ends: a little above the street.
const VAULT := 4.25                       ## Its lower side, right above the vault.
const FEET := 4.6                         ## The walls of the house stand on it, and not in the tunnel,
const INTO := 4.45                        ## and end in the middle of it.
## The survey has the parapet of the quay lead across the tracks: what goes, counted from the end of the bridge.
const ACROSS := [Vector3(-4.4, -0.75, -4.28), Vector3(0.3, 1.7, 4.28)]


## Where all of it lies on the line: the end of the first cutting, that of the bank, both ends of the bridge, the beginning of the second cutting, then the piers. Nothing on another line.
static func places(line: RailLine) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	if line.name != LINE or line.dug.size() < 2:
		return out
	var from := line.dug[0].y
	out.append(from)
	for p: Vector2 in [BANK, NORTH, SOUTH]:
		out.append(line.beside(Vector3(p.x, 0.0, p.y), from + 120.0).x)
	out.append(line.dug[1].x)
	for p in PIERS:
		out.append(line.beside(Vector3(p.x, 0.0, p.y), from + 120.0).x)
	return out


## What there is to draw, as RailDeck has it: what, from where to where, and which side or pier.
static func parts(line: RailLine) -> Array[Vector4]:
	var out: Array[Vector4] = []
	var at := places(line)
	if at.is_empty():
		return out
	for row: Array in [[EARTH, at[0], at[1], 12.0], [QUAY, at[1], at[2], 12.0], [BRIDGE, at[2], at[3], 4.0], [EARTH, at[3], at[4], 12.0]]:
		for piece in line.pieces(row[1], row[2], row[3]):
			out.append(Vector4(row[0], piece.x, piece.y, 0.0))
	for k in PIERS.size():
		out.append(Vector4(PIER, at[5 + k], at[5 + k], k))
	out.append(Vector4(END, at[2], at[2], 0.0))
	out.append(Vector4(END, at[3], at[3], 1.0))
	var lid := cover(line)
	out.append(Vector4(COVER, lid.x, lid.y, 0.0))
	return out


## Where the slab over the second tunnel lies.
static func cover(line: RailLine) -> Vector2:
	return Vector2(line.mouths[-1].x + 0.38, line.dug[-1].y + 0.35)


## How far beside the middle of the line it needs the room, and from how far below the rails, or nothing elsewhere.
static func room(line: RailLine, s: float) -> Vector2:
	var at := places(line) if line.name == LINE else PackedFloat32Array()
	if at.is_empty() or s < at[0] or s > at[4]:
		return Vector2.ZERO
	return Vector2(BLOCK.y + 0.3, -LOW if s < at[2] or s > at[3] else 3.0)


## Nobody walks through the bank or a pier.
static func boxes(line: RailLine) -> Array[RailRoom.Box]:
	var out: Array[RailRoom.Box] = []
	var at := places(line)
	if at.is_empty():
		return out
	for row: Vector2 in [Vector2(at[0], at[1]), Vector2(at[2] - HALF, at[2] + HALF), Vector2(at[3] - HALF, at[4])]:
		for piece in line.pieces(row.x, row.y, 24.0):
			out.append(RailRoom.Box.new(line.at(piece.x, 0.0), line.at(piece.y, 0.0), BLOCK.y + 0.2, true))
	for k in PIERS.size():
		out.append(RailRoom.Box.new(line.at(at[5 + k] - 0.8, 0.0), line.at(at[5 + k] + 0.8, 0.0), LEG[0].y + 0.2, false))
	return out


## What of the baked map goes: rows for RailCut.clear without the number of the line, and what is solid of it goes, too. The gravel that it has in both cuttings lies above our rails.
static func gone(line: RailLine) -> Array[Array]:
	var out: Array[Array] = []
	if places(line).is_empty():
		return out
	var at := places(line)
	out.append([line.mouths[0].x - 0.5, at[0] + 2.0, -1.0, 6.4, -0.6, 5.2, true])
	out.append([at[0] + 2.0, at[4] + 20.0, -1.0, 6.4, -3.2, 4.4, true])
	out.append([at[4] + 20.0, line.mouths[-1].x + 0.5, -1.0, 6.4, -0.6, 5.2, true])
	for s in line.columns:
		if s > at[0] and s < at[4] + 20.0:
			out.append([s - 1.8, s + 1.8, -1.0, 6.4, LOWEST - 1.0, -1.0, true])
	return out


static func add(line: RailLine, part: Vector4, shift: Vector3, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var p := RailDeck.pen(line, shift)
	match int(part.x):
		EARTH:
			_earth(p, part.y, part.z, seen, solid)
		QUAY:
			_quay(p, part.y, part.z, seen)
		BRIDGE:
			_bridge(p, part.y, part.z, places(line), seen)
		PIER:
			_pier(p, part.y, foot(part.y, places(line)), seen, solid)
		END:
			_end(p, part.y, part.w > 0.5, seen, solid)
		COVER:
			_cover(p, part.y, part.z, seen, solid)


## Takes the parapet of the quay off the tracks. It is part of a chunk's ground.
static func clear(line: RailLine, part: Vector4, d: Dictionary, shift: Vector3) -> void:
	if int(part.x) != END or part.w < 0.5:
		return
	var p := RailDeck.pen(line, shift)
	var ahead := p.at(part.y + 2.0, 0.0, 0.0) - p.at(part.y - 2.0, 0.0, 0.0)
	ahead.y = 0.0
	ahead = ahead.normalized()
	RailCut.open(d, Transform3D(Basis(ahead, Vector3.UP, ahead.cross(Vector3.UP)), p.at(part.y, 0.0, 0.0)), ACROSS)


## The walls of a chunk's houses end above the slab. One that only reaches over it is parted at its edge: the other half is a new wall, and all others keep their numbers.
static func lift(line: RailLine, part: Vector4, d: Dictionary, origin: Vector3) -> void:
	if int(part.x) != COVER:
		return
	var walls: PackedFloat32Array = d["walls"]
	var on_it: Array[Vector2] = []
	for i in range(0, walls.size(), ParisFacades.WALL):
		var a := Vector3(walls[i], walls[i + 1], walls[i + 2])
		var b := Vector3(walls[i + 3], walls[i + 4], walls[i + 5])
		var middle := line.at((part.y + part.z) * 0.5, 0.0) - origin
		if Vector2(a.x - middle.x, a.z - middle.z).length() > 60.0:
			continue
		var on := [line.beside(a + origin, part.y), line.beside(b + origin, part.y)]
		var over := on.map(func(q: Vector2) -> bool: return q.x > part.y and q.x < part.z and absf(q.y) < COVER_HALF)
		if not (over[0] or over[1]):
			continue
		if over[0] != over[1]:
			var off := Vector2(on[0].y, on[1].y)
			var share := (signf(off.y if over[0] else off.x) * COVER_HALF - off.x) / (off.y - off.x)
			if share > 0.05 and share < 0.95:
				var m := a.lerp(b, share)
				var more := walls.slice(i, i + ParisFacades.WALL)
				for k in 3:
					more[k + (0 if over[0] else 3)] = m[k]
					walls[i + k + (3 if over[0] else 0)] = m[k]
				walls.append_array(more)
				over = [true, true]
				on = [line.beside(Vector3(walls[i], 0.0, walls[i + 2]) + origin, part.y), line.beside(Vector3(walls[i + 3], 0.0, walls[i + 5]) + origin, part.y)]
		for k in 2:
			if over[k]:
				walls[i + k * 3 + 1] = maxf(walls[i + k * 3 + 1], line.at(on[k].x, 0.0).y - origin.y + FEET)
		if over[0] and over[1]:
			on_it.append(Vector2(i / ParisFacades.WALL, maxf(line.at(on[0].x, 0.0).y, line.at(on[1].x, 0.0).y) - origin.y + INTO))
	d["walls"] = walls
	# The floor of the house lies lower than the slab, and its walls reach down below that.
	for one in on_it:
		ParisFacades.lift(d, int(one.x), one.y)


## The fence along the bank and the slab: rows of a chunk's "rails".
static func railing(line: RailLine, part: Vector4, shift: Vector3) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	if int(part.x) == EARTH or int(part.x) == QUAY:
		var p := RailDeck.pen(line, shift)
		for side: float in [-1.0, 1.0]:
			RailTrench._rail(out, p.at(part.y, 0.12, side * (WIDE - 0.02)), p.at(part.z, 0.12, side * (WIDE - 0.02)), 1.25)
	return out


## The lower edge of the plates.
static func foot(s: float, at: PackedFloat32Array) -> float:
	var near := 1.0 - absf(s - at[5 + DEEP]) / GROWS
	return FOOT if near <= 0.0 else lerpf(FOOT, FOOT_DEEP, near * near * (1.6 - 0.6 * near))


## A bank between two walls.
static func _earth(p: RailPen, a: float, b: float, seen: MeshBuilder, solid: MeshBuilder) -> void:
	for mb: MeshBuilder in [seen, solid]:
		p.box(mb, 1.0, a, b, -WIDE, WIDE, LOW, -0.12, CONCRETE, STONE, RailPen.TOP | RailPen.SIDES | RailPen.ENDS)
	for side: float in [-1.0, 1.0]:
		p.box(seen, side, a, b, WIDE - 0.14, WIDE + 0.10, -0.22, 0.12, CONCRETE * 1.08, STONE, RailPen.ALL)


static func _quay(p: RailPen, a: float, b: float, seen: MeshBuilder) -> void:
	p.box(seen, 1.0, a, b, -WIDE, WIDE, -1.05, -0.12, CONCRETE, STONE, RailPen.TOP | RailPen.BELOW)
	for side: float in [-1.0, 1.0]:
		p.box(seen, side, a, b, WIDE - 0.14, WIDE + 0.10, -1.15, 0.12, CONCRETE * 1.08, STONE, RailPen.TOP | RailPen.BELOW | RailPen.SIDES)


static func _bridge(p: RailPen, a: float, b: float, at: PackedFloat32Array, seen: MeshBuilder) -> void:
	var along := RailPen.TOP | RailPen.BELOW | RailPen.SIDES
	var from := foot(a, at)
	var to := foot(b, at)
	p.box(seen, 1.0, a, b, -EDGE.x, EDGE.x, SLAB.x, SLAB.y, CONCRETE, STONE, RailPen.BELOW)
	for side: float in [-1.0, 1.0]:
		# The plate with its flanges.
		p.slant(seen, side, a, b, PLATE.x, PLATE.y, from, TOP, to, TOP, STEEL, PAINT, RailPen.SIDES)
		p.box(seen, side, a, b, PLATE.x - 0.12, PLATE.y + 0.09, TOP - 0.03, TOP + 0.02, STEEL, PAINT, along)
		p.slant(seen, side, a, b, PLATE.x - 0.16, PLATE.y + 0.20, from - 0.05, from, to - 0.05, to, STEEL, PAINT, along)
		# What carries the slab: a rib on the plate and a beam from there to the edge.
		p.box(seen, side, a - 0.02, a + 0.02, PLATE.y, PLATE.y + 0.16, from, SLAB.x, DARK, PAINT, RailPen.ENDS | RailPen.FAR)
		p.box(seen, side, a - 0.11, a + 0.11, PLATE.y, EDGE.x, EDGE_HIGH.x + 0.12, SLAB.x, DARK, PAINT, RailPen.ENDS | RailPen.BELOW)
		# The edge, with a handrail on it.
		p.box(seen, side, a, b, EDGE.x, EDGE.y, EDGE_HIGH.x, EDGE_HIGH.y, STEEL, PAINT, along)
		p.box(seen, side, a, b, EDGE.x - 0.10, EDGE.y + 0.10, EDGE_HIGH.x - 0.05, EDGE_HIGH.x, STEEL, PAINT, along)
		p.box(seen, side, a, b, EDGE.x + 0.07, EDGE.y - 0.07, 1.04, 1.10, DARK, PAINT, along)
		for x: float in [a, (a + b) * 0.5]:
			p.box(seen, side, x, x + 0.06, EDGE.x + 0.07, EDGE.y - 0.07, EDGE_HIGH.y, 1.05, DARK, PAINT, RailPen.SIDES | RailPen.ENDS)


## Two legs that get wider towards the top, on which the plates rest.
static func _pier(p: RailPen, s: float, high: float, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var top := high - 0.18
	for side: float in [-1.0, 1.0]:
		var up: Vector2 = LEG[0] * side
		var low: Vector2 = LEG[1] * side
		var u: Array[Vector3] = [Vector3(s - LEG_HALF.x, top, up.x), Vector3(s + LEG_HALF.x, top, up.x), Vector3(s + LEG_HALF.x, top, up.y), Vector3(s - LEG_HALF.x, top, up.y)]
		var d: Array[Vector3] = [Vector3(s - LEG_HALF.y, LOWEST, low.x), Vector3(s + LEG_HALF.y, LOWEST, low.x), Vector3(s + LEG_HALF.y, LOWEST, low.y), Vector3(s - LEG_HALF.y, LOWEST, low.y)]
		var looks: Array[Vector3] = [Vector3(0.0, 0.0, -side), Vector3.RIGHT, Vector3(0.0, 0.0, side), Vector3.LEFT]
		for mb: MeshBuilder in [seen, solid]:
			for k in 4:
				p.quad(mb, d[k], d[(k + 1) % 4], u[(k + 1) % 4], u[k], looks[k], CONCRETE, STONE)
			p.quad(mb, u[0], u[1], u[2], u[3], Vector3.UP, CONCRETE, STONE)
		p.box(seen, side, s - 0.28, s + 0.28, PLATE.x - 0.14, PLATE.y + 0.18, top, high - 0.05, DARK, PAINT, RailPen.SIDES | RailPen.ENDS)


## An end of the bridge: a wall across, and a block on each side that rises above the rails.
static func _end(p: RailPen, s: float, south: bool, seen: MeshBuilder, solid: MeshBuilder) -> void:
	for mb: MeshBuilder in [seen, solid]:
		p.box(mb, 1.0, s - HALF + (0.0 if south else 0.02), s + HALF - 0.4, -BLOCK.x - 0.05, BLOCK.x + 0.05, LOWEST, -1.42, CONCRETE, STONE, RailPen.TOP | RailPen.SIDES | RailPen.ENDS)
		for side: float in [-1.0, 1.0]:
			p.box(mb, side, s - HALF, s + HALF, BLOCK.x, BLOCK.y, LOWEST, BLOCK_HIGH, CONCRETE, STONE, RailPen.TOP | RailPen.SIDES | RailPen.ENDS)
	# Behind the end of the plates and the slab there is concrete up to the gravel.
	var x := s + (0.35 if south else -0.35)
	p.box(seen, 1.0, minf(x, s), maxf(x, s), -BLOCK.x - 0.05, BLOCK.x + 0.05, -1.42, -0.12, CONCRETE, STONE, RailPen.ENDS | RailPen.TOP)


static func _cover(p: RailPen, a: float, b: float, seen: MeshBuilder, solid: MeshBuilder) -> void:
	for mb: MeshBuilder in [seen, solid]:
		p.slant(mb, 1.0, a, b, -COVER_HALF, COVER_HALF, VAULT, COVER_HIGH.x, VAULT, COVER_HIGH.y, CONCRETE, STONE, RailPen.TOP | RailPen.FAR | RailPen.ENDS)
		p.slant(mb, -1.0, a, b, COVER_HALF - 0.4, COVER_HALF, -0.2, COVER_HIGH.x, -0.2, COVER_HIGH.y, CONCRETE, STONE, RailPen.FAR | RailPen.ENDS)
