class_name RailCanopy
## What the stations of line 2 above the streets have of their own: they were built in 1903, three years before those of line 6, with a flat roof of glass over each platform and the sky above the tracks. The roof hangs on
## arms of riveted iron that grow out of the outer wall. This has a row of arched windows over a sill of white tiles, and towards the tracks a curtain of glass with a scalloped edge keeps the rain off. Below it all stand
## piers of stone, wherever the street has room for them (`piers` in rails.py), and a tall one with a rounded top at each corner. Drawn after photos (research folder, Metro/Stations of line 2).
## Platforms, stairs, halls and lamps are those of RailStation, whose axes are used here.

const SILL := RailStation.LEVEL + 1.0     ## Below the windows (m above the rails).
const SPRING := 3.20                      ## Where their arches begin,
const CROWN := 4.22                       ## and end.
const WIDE := 1.70                        ## Half a window.
const STRIPS := 8
const TOP := 4.66                         ## Of the wall.
const GUTTER := Vector2(8.0, 4.68)        ## The roof: distance from the middle of the line, height,
const LIP := Vector2(3.24, 4.92)          ## and its edge over the tracks.
const ARM := 4.36                         ## The lower edge of an arm, and how high it is.
const ARM_HIGH := 0.30
const CURTAIN := 3.98                     ## The panes over the tracks end here,
const FRINGE := 3.70                      ## and the scallops below them there. A train is 3.5 m high.
const SCALLOP := 0.5
const WALL_IN := RailStation.INSIDE
const WALL_OUT := RailStation.OUTSIDE - 0.05
const PIER_HALF := 1.2                    ## Half a pier, along the line (HALF_PIER in rails.py).
const CORNER := 36.9                      ## Where those at the corners stand (CORNER there),
const HEAD := Vector2(7.5, 8.7)           ## and from where to where beside the line what rises above the roof.
const HEAD_TOP := 6.9
const COURSE := 0.56                      ## A course of the stone.

const IRON := Color(0.135, 0.162, 0.170, 0.42)
const PALE_IRON := Color(0.27, 0.29, 0.285, 0.42)
const STONE := Color(0.60, 0.55, 0.44, 0.35)
const LIME := Vector2(ParisLook.LIMESTONE, ParisDetail.SURFACE)


## The piers as further pieces of a station, along x.
static func pieces(line: RailLine, station: int) -> PackedVector2Array:
	var out := PackedVector2Array()
	var way: float = RailStation.PLAN[line.stations[station]][1]
	for pier in line.piers_of(station):
		out.append(Vector2(pier.x * way - PIER_HALF, pier.x * way + PIER_HALF))
	return out


# --- What one sees from afar and runs into ---

static func add_bay(p: RailPen, i: int, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var a := -RailStation.LONG + i * RailStation.BAY
	var b := a + RailStation.BAY
	var first := i == 0
	var last := i == RailStation.BAYS - 1
	var ends := (RailPen.START if first else 0) | (RailPen.END if last else 0)
	var lit := RailStation.LIT
	var paint := RailStation.PAINT
	var brick := Vector2(ParisLook.BRICK, ParisDetail.SURFACE)
	for side: float in [-1.0, 1.0]:
		RailStation.platform(p, side, a, b, ends, seen, solid)
		RailStation.girders(p, side, a, b, ends, IRON, seen)
		# Below the windows: tiles inside, brick outside.
		p.box(seen, side, a, b, WALL_IN, WALL_OUT, RailStation.LEVEL, RailStation.LEVEL + 0.18, RailStation.PLINTH, lit, RailPen.NEAR)
		p.box(seen, side, a, b, WALL_IN, WALL_OUT, RailStation.LEVEL + 0.18, SILL - 0.08, RailStation.TILES, RailStation.TILED, RailPen.NEAR)
		p.box(seen, side, a, b, WALL_IN - 0.05, WALL_OUT + 0.05, SILL - 0.08, SILL, IRON, lit, RailPen.SIDES | RailPen.TOP | RailPen.BELOW | ends)
		p.box(seen, side, a, b, WALL_OUT - 0.02, WALL_OUT, -0.30, SILL - 0.08, RailStation.BRICK, brick, RailPen.FAR | ends)
		p.box(seen, side, a, b, WALL_OUT - 0.4, WALL_OUT + 0.10, -0.62, -0.30, IRON, paint, RailPen.TOP | RailPen.BELOW | RailPen.FAR | ends)
		p.box(solid, side, a, b, WALL_IN, RailStation.OUTSIDE, RailStation.LEVEL, TOP, RailStation.TILES, LIME, RailPen.SIDES | ends)
		var m := (a + b) * 0.5
		for inside: bool in [true, false]:
			var z := side * (WALL_IN if inside else WALL_OUT)
			var place := func(u: float, y: float) -> Vector3: return Vector3(m + u, y, z)
			_wall(p, seen, place, RailStation.BAY * 0.5, WIDE if not first and not last else 0.0, Vector3(0.0, 0.0, -side if inside else side), lit if inside else paint)
		# The iron posts between them, and what the gutter lies on.
		for x: float in ([a, b] if last else [a]):
			p.box(seen, side, x - 0.11, x + 0.11, WALL_OUT, WALL_OUT + 0.10, -0.30, TOP - 0.18, IRON, paint, RailPen.FAR | RailPen.ENDS)
		p.box(seen, side, a, b, WALL_OUT, GUTTER.x + 0.06, TOP - 0.20, TOP + 0.10, IRON, paint, RailPen.TOP | RailPen.BELOW | RailPen.FAR | ends)
		# The roof.
		p.slope(seen, side, a, b, GUTTER, LIP, true, RailStation.PANES, RailStation.SHEER)
		for upper: bool in [true, false]:
			p.slope(solid, side, a, b, GUTTER, LIP, upper, RailStation.ROOF, LIME)
		p.box(seen, side, a, b, LIP.x - 0.05, LIP.x + 0.16, LIP.y - 0.40, LIP.y + 0.05, IRON, paint, RailPen.TOP | RailPen.BELOW | RailPen.SIDES | ends)
		for looks: int in [RailPen.NEAR, RailPen.FAR]:
			p.box(seen, side, a, b, LIP.x + 0.03, LIP.x + 0.07, CURTAIN, LIP.y - 0.40, RailStation.PANES, RailStation.SHEER, looks)
			p.box(seen, side, a, b, LIP.x + 0.02, LIP.x + 0.08, CURTAIN - 0.12, CURTAIN, PALE_IRON, paint, looks | RailPen.BELOW | ends)
		if first or last:
			_end(p, side, a if first else b, last, seen, solid)
			_pylon(p, side, CORNER if last else -CORNER, seen, solid)


## A piece of the wall above the sill, u from -half to half: iron with an arched window in it. `place` says where a point of it lies.
static func _wall(p: RailPen, mb: MeshBuilder, place: Callable, half: float, wide: float, hint: Vector3, finish: Vector2) -> void:
	if wide == 0.0:
		p.quad(mb, place.call(-half, SILL), place.call(half, SILL), place.call(half, TOP), place.call(-half, TOP), hint, IRON, finish)
		return
	for s: float in [-1.0, 1.0]:
		p.quad(mb, place.call(s * wide, SILL), place.call(s * half, SILL), place.call(s * half, TOP), place.call(s * wide, TOP), hint, IRON, finish)
	for k in STRIPS:
		var u := arch(k, wide)
		var v := arch(k + 1, wide)
		p.quad(mb, place.call(u.x, SILL), place.call(v.x, SILL), place.call(v.x, v.y), place.call(u.x, u.y), hint, RailStation.PANES, RailStation.SHEER)
		p.quad(mb, place.call(u.x, u.y), place.call(v.x, v.y), place.call(v.x, TOP), place.call(u.x, TOP), hint, IRON, finish)


## The corners of a window's arch, from one side to the other: how far from its middle, and the height.
static func arch(k: int, wide: float) -> Vector2:
	var angle := PI * (1.0 - float(k) / STRIPS)
	return Vector2(cos(angle) * wide, SPRING + sin(angle) * (CROWN - SPRING))


## The end of a platform: a wall with a window, or the way to the stairs with a sheet of iron above it.
static func _end(p: RailPen, side: float, x: float, stairs: bool, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var out := 1.0 if stairs else -1.0
	var near := RailStation.NEAR
	RailStation._barrier(p, side, x, seen, solid)
	for mb: MeshBuilder in [seen, solid]:
		p.box(mb, side, x - 0.09, x + 0.09, near - 0.16, near, RailStation.LEVEL, TOP, IRON, RailStation.LIT, RailPen.SIDES | RailPen.ENDS)
	if stairs:
		var low := RailStation.LEVEL + RailStation.HEAD
		for mb: MeshBuilder in [seen, solid]:
			p.box(mb, side, x - 0.05, x + 0.05, near, WALL_OUT, low, TOP, IRON, RailStation.LIT, RailPen.ENDS | RailPen.BELOW)
		return
	var m := (near + WALL_IN) * 0.5
	var half := (WALL_IN - near) * 0.5
	p.box(seen, side, x, x + 0.1, near, WALL_IN, RailStation.LEVEL, SILL, RailStation.TILES, RailStation.TILED, RailPen.END)
	p.box(seen, side, x, x + 0.1, near, WALL_OUT, RailStation.LEVEL - 0.3, SILL, RailStation.BRICK, Vector2(ParisLook.BRICK, ParisDetail.SURFACE), RailPen.START)
	for inside: bool in [true, false]:
		var place := func(u: float, y: float) -> Vector3: return Vector3(x + (0.1 if inside else 0.0), y, side * (m + u))
		_wall(p, seen, place, half, half - 0.25, Vector3(-out if inside else out, 0.0, 0.0), RailStation.LIT if inside else RailStation.PAINT)
	p.box(solid, side, x, x + 0.1, near, RailStation.OUTSIDE, RailStation.LEVEL - 0.1, TOP, IRON, LIME, RailPen.ENDS | RailPen.NEAR)


## What rises at a corner: a shaft beside the wall of the platform, a cornice, and a rounded gable with a shield.
static func _pylon(p: RailPen, side: float, x: float, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var near := HEAD.x
	var far := HEAD.y
	var half := PIER_HALF
	_courses(p, side, x, half, near, far, -1.6, 5.0, seen)
	p.box(solid, side, x - half, x + half, near, far, -1.6, HEAD_TOP, STONE, LIME, RailPen.SIDES | RailPen.ENDS | RailPen.BELOW | RailPen.TOP)
	# Where the pier below it stands further in, it rests on a corbel.
	p.quad(seen, Vector3(x - half, -1.6, side * far), Vector3(x + half, -1.6, side * far), Vector3(x + half, -2.7, side * near), Vector3(x - half, -2.7, side * near), Vector3(0.0, -1.0, side), STONE, LIME)
	for s: float in [-1.0, 1.0]:
		p.quad(seen, Vector3(x + s * half, -1.6, side * near), Vector3(x + s * half, -1.6, side * far), Vector3(x + s * half, -2.7, side * near), Vector3(x + s * half, -2.7, side * near), Vector3(s, 0.0, 0.0), STONE, LIME)
	p.quad(seen, Vector3(x - half, -1.6, side * near), Vector3(x + half, -1.6, side * near), Vector3(x + half, -2.7, side * near), Vector3(x - half, -2.7, side * near), Vector3(0.0, 0.0, -side), STONE, LIME)
	for row: Array in [[5.0, 5.18, 0.10], [5.18, 5.42, 0.22]]:
		p.box(seen, side, x - half - row[2], x + half + row[2], near - row[2], far + row[2], row[0], row[1], STONE, LIME, RailPen.ALL)
	p.box(seen, side, x - half + 0.12, x + half - 0.12, near + 0.08, far - 0.08, 5.42, HEAD_TOP - 0.55, STONE, LIME, RailPen.SIDES | RailPen.ENDS)
	# The gable is round and looks to both sides.
	var r := half - 0.02
	var y := HEAD_TOP - 0.55
	for k in STRIPS:
		var u := Vector2.from_angle(PI * k / STRIPS) * r
		var v := Vector2.from_angle(PI * (k + 1) / STRIPS) * r
		for face: float in [near + 0.02, far - 0.02]:
			p.quad(seen, Vector3(x + u.x, y, side * face), Vector3(x + v.x, y, side * face), Vector3(x + v.x, y + v.y, side * face), Vector3(x + u.x, y + u.y, side * face), Vector3(0.0, 0.0, side if face > 8.0 else -side), STONE, LIME)
		p.quad(seen, Vector3(x + u.x, y + u.y, side * near), Vector3(x + v.x, y + v.y, side * near), Vector3(x + v.x, y + v.y, side * far), Vector3(x + u.x, y + u.y, side * far), Vector3(u.x + v.x, u.y + v.y, 0.0), STONE, LIME)
		# The shield.
		var c := Vector2.from_angle(TAU * k / STRIPS) * 0.62
		var d := Vector2.from_angle(TAU * (k + 1) / STRIPS) * 0.62
		p.quad(seen, Vector3(x, y + 0.12, side * (far + 0.14)), Vector3(x + c.x, y + 0.12 + c.y, side * (far + 0.05)), Vector3(x + d.x, y + 0.12 + d.y, side * (far + 0.05)), Vector3(x, y + 0.12, side * (far + 0.14)), Vector3(0.0, 0.0, side), STONE * 0.92, LIME)
		p.quad(seen, Vector3(x + c.x, y + 0.12 + c.y, side * (far + 0.05)), Vector3(x + d.x, y + 0.12 + d.y, side * (far + 0.05)), Vector3(x + d.x, y + 0.12 + d.y, side * (far - 0.1)), Vector3(x + c.x, y + 0.12 + c.y, side * (far - 0.1)), Vector3(c.x + d.x, c.y + d.y, 0.0), STONE * 0.92, LIME)


## A shaft with a groove between its courses.
static func _courses(p: RailPen, side: float, x: float, half: float, near: float, far: float, low: float, high: float, seen: MeshBuilder) -> void:
	p.box(seen, side, x - half + 0.05, x + half - 0.05, near + 0.05, far - 0.05, low, high, STONE * 0.62, LIME, RailPen.SIDES | RailPen.ENDS)
	var n := maxi(roundi((high - low) / COURSE), 1)
	var one := (high - low) / n
	for k in n:
		p.box(seen, side, x - half, x + half, near, far, low + k * one + 0.035, low + (k + 1) * one - 0.035, STONE, LIME, RailPen.ALL)


## A pier below the platforms. Its foot goes 0.6 m into the ground, which may slope.
static func add_stone(p: RailPen, station: int, which: int, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var row := p.line.piers_of(station)[which]
	var x := row.x * p.way
	var side := signf(row.y)
	var near := absf(row.y)
	var far := absf(row.z)
	var top := -1.35
	p.box(seen, side, x - PIER_HALF, x + PIER_HALF, near, far, row.w - 0.6, row.w + 0.75, STONE * 0.85, LIME, RailPen.TOP | RailPen.SIDES | RailPen.ENDS)
	_courses(p, side, x, PIER_HALF - 0.09, near + 0.09, far - 0.09, row.w + 0.75, top - 0.45, seen)
	p.box(seen, side, x - PIER_HALF, x + PIER_HALF, near, far, top - 0.45, top - 0.25, STONE, LIME, RailPen.ALL)
	p.box(seen, side, x - PIER_HALF - 0.12, x + PIER_HALF + 0.12, near - 0.12, far + 0.12, top - 0.25, top + 0.02, STONE, LIME, RailPen.ALL)
	p.box(solid, side, x - PIER_HALF, x + PIER_HALF, near, far, row.w - 0.6, top, STONE, LIME, RailPen.SIDES | RailPen.ENDS)


# --- What one sees from close by ---

static func fit_bay(p: RailPen, i: int, title: String, mb: MeshBuilder) -> void:
	var a := -RailStation.LONG + i * RailStation.BAY
	var b := a + RailStation.BAY
	var m := (a + b) * 0.5
	var plain := Vector2(RailStation.PLAIN, 0.0)
	var glass := Vector2(RailStation.WIRED, 0.0)
	var last := i == RailStation.BAYS - 1
	for side: float in [-1.0, 1.0]:
		# The panes of the roof from below, and those of the curtain, which let the daylight in.
		var from := GUTTER + Vector2(-0.4, -0.03)
		var to := LIP + Vector2(0.16, -0.05)
		var long := from.distance_to(to)
		p.slope(mb, side, a, b, from, to, false, Color.WHITE, glass, PackedVector2Array([Vector2(a, 0.0), Vector2(b, 0.0), Vector2(b, long), Vector2(a, long)]))
		for looks: float in [-1.0, 1.0]:
			var z := side * (LIP.x + (0.02 if looks < 0.0 else 0.08))
			p.quad(mb, Vector3(a, CURTAIN, z), Vector3(b, CURTAIN, z), Vector3(b, LIP.y - 0.40, z), Vector3(a, LIP.y - 0.40, z), Vector3(0.0, 0.0, side * looks), Color.WHITE, glass,
				PackedVector2Array([Vector2(a, 0.1), Vector2(b, 0.1), Vector2(b, 0.6), Vector2(a, 0.6)]))
		_fringe(p, mb, side, a, b, plain)
		for x: float in ([a + 0.08, b - 0.08] if last else [a if i > 0 else a + 0.08]):
			_arm(p, mb, side, x, plain)
		# A bar along the roof carries the lamps.
		p.box(mb, side, a, b, 4.56, 4.64, ARM - 0.02, ARM + 0.06, IRON, plain, RailPen.BELOW | RailPen.SIDES)
		if i > 0 and not last:
			_panes(p, mb, side, m)
		RailStation.furnish(p, i, RailStation.BAYS, m, side, ARM + 0.4, title, mb, RailStation.BAY, true, 4)


## The scallops below the curtain, bent out of sheet iron.
static func _fringe(p: RailPen, mb: MeshBuilder, side: float, a: float, b: float, finish: Vector2) -> void:
	var n := roundi((b - a) / SCALLOP)
	var one := (b - a) / n
	var top := CURTAIN - 0.10
	var z := side * (LIP.x + 0.05)
	for k in n:
		var x := a + k * one
		var shape: Array[Vector2] = [Vector2(x, top - 0.02), Vector2(x + one * 0.14, FRINGE + 0.05), Vector2(x + one * 0.5, FRINGE), Vector2(x + one * 0.86, FRINGE + 0.05), Vector2(x + one, top - 0.02)]
		for j in 4:
			var tint := PALE_IRON * (1.0 if j == 1 or j == 2 else 0.8)
			for looks: float in [-1.0, 1.0]:
				p.quad(mb, Vector3(shape[j].x, shape[j].y, z), Vector3(shape[j + 1].x, shape[j + 1].y, z), Vector3(shape[j + 1].x, top, z), Vector3(shape[j].x, top, z), Vector3(0.0, 0.0, looks), tint, finish)


## An arm: from the foot of the wall up its inner side, around the corner and out to the edge of the roof.
static func _arm(p: RailPen, mb: MeshBuilder, side: float, x: float, finish: Vector2) -> void:
	var n := 9
	var inner: Array[Vector2] = [Vector2(WALL_IN - 0.16, RailStation.LEVEL)]
	var outer: Array[Vector2] = [Vector2(WALL_IN, RailStation.LEVEL)]
	for k in n + 1:
		var t := float(k) / n
		inner.append(Vector2(WALL_IN - 0.18, 2.75).bezier_interpolate(Vector2(WALL_IN - 0.20, 3.75), Vector2(6.85, ARM), Vector2(5.75, ARM), t))
		outer.append(Vector2(WALL_IN, lerpf(2.75, ARM + ARM_HIGH, minf(t * 2.0, 1.0))) if t <= 0.5 else Vector2(lerpf(WALL_IN, 5.75, t * 2.0 - 1.0), ARM + ARM_HIGH))
	inner.append(Vector2(LIP.x + 0.16, ARM + 0.04))
	outer.append(Vector2(LIP.x + 0.16, ARM + ARM_HIGH))
	for k in inner.size() - 1:
		for looks: float in [-1.0, 1.0]:
			var at := x + looks * 0.02
			p.quad(mb, Vector3(at, inner[k].y, side * inner[k].x), Vector3(at, inner[k + 1].y, side * inner[k + 1].x), Vector3(at, outer[k + 1].y, side * outer[k + 1].x), Vector3(at, outer[k].y, side * outer[k].x),
				Vector3(looks, 0.0, 0.0), IRON, finish)
		# The flange, which one looks at from the platform.
		p.quad(mb, Vector3(x - 0.09, inner[k].y, side * inner[k].x), Vector3(x - 0.09, inner[k + 1].y, side * inner[k + 1].x), Vector3(x + 0.09, inner[k + 1].y, side * inner[k + 1].x), Vector3(x + 0.09, inner[k].y, side * inner[k].x),
			Vector3(0.0, -0.6 if k > 0 else 0.0, -side), IRON * 1.15, finish)
	# A flower cut out of its corner.
	for looks: float in [-1.0, 1.0]:
		var c := Vector3(x + looks * 0.024, ARM - 0.02, side * (WALL_IN - 0.30))
		for k in 6:
			var u := Vector2.from_angle(TAU * k / 6.0) * 0.10
			var v := Vector2.from_angle(TAU * (k + 1) / 6.0) * 0.10
			p.quad(mb, c, c + Vector3(0.0, u.y, u.x), c + Vector3(0.0, v.y, v.x), c, Vector3(looks, 0.0, 0.0), RailStation.DARK, finish)


## The iron of a window: bright panes between its bars from inside, the bars alone from outside.
static func _panes(p: RailPen, mb: MeshBuilder, side: float, m: float) -> void:
	var plain := Vector2(RailStation.PLAIN, 0.0)
	var glass := Vector2(RailStation.WIRED, 0.0)
	var z := side * (WALL_IN - 0.012)
	var tall := 1.9 / 0.78                # The bars across lie closer to each other than those of a roof.
	for k in STRIPS:
		var u := arch(k, WIDE - 0.02)
		var v := arch(k + 1, WIDE - 0.02)
		p.quad(mb, Vector3(m + u.x, SILL, z), Vector3(m + v.x, SILL, z), Vector3(m + v.x, v.y, z), Vector3(m + u.x, u.y, z), Vector3(0.0, 0.0, -side), Color.WHITE, glass,
			PackedVector2Array([Vector2(u.x, 0.0), Vector2(v.x, 0.0), Vector2(v.x, (v.y - SILL) * tall), Vector2(u.x, (u.y - SILL) * tall)]))
		# The frame of the arch, on both sides of the wall.
		var o := Vector2(u.x / WIDE, (u.y - SPRING) / (CROWN - SPRING)) * 0.08
		var q := Vector2(v.x / WIDE, (v.y - SPRING) / (CROWN - SPRING)) * 0.08
		for inside: bool in [true, false]:
			var at := side * (WALL_IN - 0.035 if inside else WALL_OUT + 0.035)
			p.quad(mb, Vector3(m + u.x, u.y, at), Vector3(m + v.x, v.y, at), Vector3(m + v.x + q.x, v.y + q.y, at), Vector3(m + u.x + o.x, u.y + o.y, at), Vector3(0.0, 0.0, -side if inside else side), IRON * 1.25, plain)
	var out := side * (WALL_OUT + 0.02)
	for k in range(-3, 4):
		var u := k * 0.45
		var high := SPRING + sqrt(1.0 - pow(u / WIDE, 2.0)) * (CROWN - SPRING)
		p.quad(mb, Vector3(m + u - 0.02, SILL, out), Vector3(m + u + 0.02, SILL, out), Vector3(m + u + 0.02, high, out), Vector3(m + u - 0.02, high, out), Vector3(0.0, 0.0, side), IRON, plain)
	for y: float in [SILL + 0.78, SILL + 1.56]:
		var half := WIDE if y < SPRING else WIDE * sqrt(1.0 - pow((y - SPRING) / (CROWN - SPRING), 2.0))
		p.quad(mb, Vector3(m - half, y - 0.02, out), Vector3(m + half, y - 0.02, out), Vector3(m + half, y + 0.02, out), Vector3(m - half, y + 0.02, out), Vector3(0.0, 0.0, side), IRON, plain)
