class_name PassyStation
## The station Passy, where line 6 comes out of the hill of Trocadéro: two platforms between walls of red and yellow brick, on a base of stone where the ground still falls away
## and on the viaduct beyond it, with a roof of ribbed metal over each. It lies between the two flights of stairs of Rue de l'Alboni, and its tunnel begins below the terrace.
## metro.py has no station here (it was beyond the map then), only a lawn that the rails ran into. Drawn after photos (research folder, Metro/Passy station).
##
## It goes into the chunks when they are read, like all that RailBed adds. Heights count from the top of the rails.

const BAY := 3.0
const REACH := 37.6                       ## From the middle of the platforms to their end (m).
const BASE := 4.5                         ## So far east of the middle the base of stone ends, and the girders begin.
const EDGE := 3.1                         ## Of a platform, from the middle between the tracks,
const INSIDE := 7.46                      ## its wall,
const OUTSIDE := 7.75
const LEVEL := 0.91                       ## and its height.
const FOOT := -9.5                        ## The base reaches down into the ground.
const EAVES := Vector2(7.98, 4.42)        ## The roof: outer edge, ridge and inner edge (from the middle, height).
const RIDGE := Vector2(5.55, 5.28)
const LIP := Vector2(2.75, 4.66)
const DOOR := 5                           ## The bay with the doors, one in each wall: the stairs of the street beside it are as high as the platforms there.
const DOOR_HALF := 1.1
const DOOR_TOP := 3.25
const RAILING := 12.5                     ## The railing of the viaduct comes in pieces of up to 12 m, which don't end where the platforms do: so much of it is drawn anew.
const KEEP_OFF := 8.0                     ## No footpath comes closer to the middle of the line (RailRoom).

const STONE := Color(0.27, 0.25, 0.215, 0.35)
const RED := Color(0.40, 0.34, 0.33, 0.2)
const BUFF := Color(0.95, 1.0, 0.60, 0.7)
const IRON := Color(0.17, 0.20, 0.21)
const PALE := Color(0.42, 0.43, 0.41)
const KERB := Color(0.36, 0.35, 0.33, 0.8)
const METAL := Color(0.155, 0.165, 0.18, 0.5)

enum { TOP = 1, BELOW = 2, NEAR = 4, FAR = 8, START = 16, END = 32 }


## From where to where it lies on its line, or nothing if that has no such station.
static func extent(line: RailLine) -> Vector2:
	var i := line.stations.find("Passy")
	if line.name != "6" or i < 0 or line.station_open[i] == 0:
		return Vector2.ZERO
	return Vector2(line.mouths[0].x, line.station_at[i] + REACH)


## Whether this mouth of a tunnel is the one that its platforms end at.
static func has_mouth(line: RailLine, mouth: Vector4) -> bool:
	return extent(line) != Vector2.ZERO and line.in_station(mouth.x - mouth.y * 6.0)


static func bays(line: RailLine) -> PackedVector2Array:
	var from := extent(line)
	var out := PackedVector2Array()
	var count := roundi((from.y - from.x) / BAY)
	for i in count:
		out.append(Vector2(lerpf(from.x, from.y, float(i) / count), lerpf(from.x, from.y, float(i + 1) / count)))
	return out


static func add_bay(line: RailLine, i: int, shift: Vector3, seen: MeshBuilder, solid: MeshBuilder) -> void:
	var all := bays(line)
	var a := all[i].x
	var b := all[i].y
	var middle := line.station_at[line.stations.find("Passy")]
	var on_stone := (a + b) * 0.5 < middle + BASE
	var last_stone := on_stone and (a + b) * 0.5 + BAY >= middle + BASE
	var last := i == all.size() - 1
	var paint := Vector2(0.55, ParisDetail.PAINTED)
	var lime := Vector2(ParisLook.LIMESTONE, ParisDetail.SURFACE)
	var brick := Vector2(ParisLook.BRICK, ParisDetail.SURFACE)
	var end := (END if last else 0) | (START if i == 0 else 0)      # the platforms end at the mouth of the tunnel, which goes on as wide as they are
	var m := (a + b) * 0.5
	for side: float in [-1.0, 1.0]:
		var box := func(mb: MeshBuilder, near: float, far: float, low: float, high: float, tint: Color, finish: Vector2, faces: int, from := a, to := b) -> void:
			_box(mb, line, shift, from, to, side, near, far, low, high, tint, finish, faces)
		# The platform, with an edge of pale stone.
		box.call(seen, EDGE + 0.35, INSIDE, LEVEL - 1.0, LEVEL, RailStation.FLOOR_TINT, RailStation.LIT, TOP)
		box.call(seen, EDGE, EDGE + 0.35, -0.16, LEVEL, KERB, Vector2(ParisLook.GRANITE, ParisDetail.SURFACE), TOP | NEAR | end)
		box.call(solid, EDGE, INSIDE, -0.16, LEVEL, KERB, lime, TOP | NEAR | end)
		# Its wall: brick outside, tiles inside.
		for mb: MeshBuilder in [seen, solid]:
			for part: Array in ([[a, b, 0.1, 4.25]] if i != DOOR else [[a, m - DOOR_HALF, 0.1, 4.25], [m + DOOR_HALF, b, 0.1, 4.25], [m - DOOR_HALF, m + DOOR_HALF, DOOR_TOP, 4.25], [m - DOOR_HALF, m + DOOR_HALF, 0.1, LEVEL]]):
				box.call(mb, INSIDE, OUTSIDE, part[2], part[3], RED, brick, FAR | end, part[0], part[1])
				if part[3] > LEVEL:
					box.call(mb, INSIDE, OUTSIDE, maxf(part[2], LEVEL), part[3], RailStation.TILES, RailStation.TILED, NEAR, part[0], part[1])
					box.call(seen, INSIDE - 0.012, INSIDE, LEVEL, LEVEL + 0.24, RailStation.PLINTH, RailStation.LIT, TOP | NEAR, part[0], part[1])
			if i == DOOR:
				# One walks in from the stairs in the street, which are as high as the platform here.
				box.call(mb, INSIDE, OUTSIDE + 0.04, LEVEL - 0.1, LEVEL, RailStation.FLOOR_TINT, RailStation.LIT, TOP | FAR, m - DOOR_HALF, m + DOOR_HALF)
				box.call(mb, INSIDE - 0.03, OUTSIDE + 0.05, LEVEL, DOOR_TOP, IRON, paint, NEAR | FAR | START | END, m - DOOR_HALF - 0.08, m - DOOR_HALF)
				box.call(mb, INSIDE - 0.03, OUTSIDE + 0.05, LEVEL, DOOR_TOP, IRON, paint, NEAR | FAR | START | END, m + DOOR_HALF, m + DOOR_HALF + 0.08)
				box.call(mb, INSIDE - 0.03, OUTSIDE + 0.05, DOOR_TOP, DOOR_TOP + 0.12, IRON, paint, NEAR | FAR | BELOW | TOP, m - DOOR_HALF - 0.08, m + DOOR_HALF + 0.08)
		if i != DOOR:
			_diamonds(seen, line, shift, a, b, side, brick)
		box.call(seen, OUTSIDE - 0.02, OUTSIDE + 0.07, 0.12, 4.22, IRON, paint, NEAR | FAR | START | END, a - 0.05, a + 0.05)
		box.call(seen, INSIDE, OUTSIDE + 0.12, 4.22, 4.42, PALE, paint, BELOW | FAR | end)
		box.call(seen, INSIDE, OUTSIDE + 0.10, -0.42, 0.12, STONE, lime, TOP | BELOW | FAR | end)
		if on_stone:
			for mb: MeshBuilder in [seen, solid]:
				box.call(mb, INSIDE - 0.2, OUTSIDE, FOOT, -0.4, STONE, lime, FAR)
			if i % 2 == 1:
				_window(seen, line, shift, m, side)
		else:
			# Girders below, on brackets that reach out from the viaduct.
			box.call(seen, 4.1, OUTSIDE, -1.05, -0.2, IRON, paint, BELOW | end)
			box.call(seen, OUTSIDE - 0.22, OUTSIDE + 0.03, -1.30, -0.4, IRON, paint, BELOW | NEAR | FAR | end)
			for s: float in [a, m]:
				box.call(seen, 4.2, OUTSIDE - 0.1, -1.55, -1.05, IRON, paint, BELOW | START | END | FAR, s, s + 0.12)
				box.call(seen, 4.2, 5.6, -1.95, -1.55, IRON, paint, BELOW | START | END | FAR, s, s + 0.12)
		# The roof, on a column in every other bay.
		_slope(seen, line, shift, a, b, side, EAVES, RIDGE, METAL, Vector2(ParisLook.ZINC, ParisDetail.SURFACE), true)
		_slope(seen, line, shift, a, b, side, RIDGE, LIP, METAL, Vector2(ParisLook.ZINC, ParisDetail.SURFACE), true)
		_slope(solid, line, shift, a, b, side, EAVES, RIDGE, METAL, lime, true)
		_slope(solid, line, shift, a, b, side, RIDGE, LIP, METAL, lime, true)
		var under := Vector2(0.0, -0.09)
		_slope(seen, line, shift, a, b, side, EAVES + under, RIDGE + under, RailStation.BOARDS, RailStation.LIT, false)
		_slope(seen, line, shift, a, b, side, RIDGE + under, LIP + under, RailStation.BOARDS, RailStation.LIT, false)
		box.call(seen, LIP.x, LIP.x + 0.05, LIP.y - 0.24, LIP.y + 0.02, PALE, paint, BELOW | NEAR | FAR | end)
		box.call(seen, EAVES.x - 0.04, EAVES.x + 0.05, EAVES.y - 0.12, EAVES.y + 0.02, PALE, paint, BELOW | FAR | end)
		if i % 2 == 0:
			for mb: MeshBuilder in [seen, solid]:
				box.call(mb, 4.68, 4.82, LEVEL, 5.0, IRON, paint, NEAR | FAR | START | END, a + 0.4, a + 0.54)
			box.call(seen, 2.9, 7.4, 4.42, 4.54, IRON, paint, BELOW | START | END, a + 0.42, a + 0.52)
		if last or i == 0:
			_gable(seen, line, shift, b - 0.05 if last else a + 0.05, side, 1.0 if last else -1.0)
	if last:
		_viaduct_railing(seen, line, shift, b, b + RAILING)
	if last_stone:
		# The end of the base, below the viaduct.
		for mb: MeshBuilder in [seen, solid]:
			_quad(mb, _at(line, b, -OUTSIDE, FOOT, shift), _at(line, b, OUTSIDE, FOOT, shift), _at(line, b, OUTSIDE, -0.2, shift), _at(line, b, -OUTSIDE, -0.2, shift),
				_ahead(line, b), STONE, lime)


## Lamps, benches, plates and posters, as in the other stations. `mb` gets the shader station.gdshader.
static func add_fittings(line: RailLine, i: int, shift: Vector3, mb: MeshBuilder) -> void:
	var all := bays(line)
	var p := RailPen.new(line, line.station_at[line.stations.find("Passy")], 1.0, shift)
	var m := (all[i].x + all[i].y) * 0.5 - p.middle
	for side: float in [-1.0, 1.0]:
		RailStation.furnish(p, i + 1, all.size() + 1, m, side, 4.95, "Passy", mb, BAY, i != DOOR)
		if i == DOOR:
			p.sign_at(mb, "SORTIE", m, 3.62, side * (INSIDE - 0.02), 1.6, 0.384, Vector2(0.0, -side), 0.85, RailStation.SIGN)
			p.sign_at(mb, "METROPOLITAIN", m, 3.92, side * (OUTSIDE + 0.03), 2.9, 0.263, Vector2(0.0, side), 0.6, RailStation.SIGN)
			p.sign_at(mb, "Passy", m, 3.56, side * (OUTSIDE + 0.03), 1.9, 0.347, Vector2(0.0, side), 0.6, RailStation.SIGN)


## The parapet and the hand rail that metro.py gives the viaduct.
static func _viaduct_railing(mb: MeshBuilder, line: RailLine, shift: Vector3, from: float, to: float) -> void:
	var finish := Vector2(0.5, ParisDetail.PAINTED)
	var rim := Color(0.18, 0.24, 0.21)
	var steel := Color(0.085, 0.145, 0.131)
	for piece in line.pieces(from, to):
		for side: float in [-1.0, 1.0]:
			_box(mb, line, shift, piece.x, piece.y, side, 3.96, 4.28, -1.31, 0.45, rim, finish, TOP | BELOW | NEAR | FAR | START)
			_box(mb, line, shift, piece.x, piece.y, side, 4.02, 4.22, 1.06, 1.16, steel, finish, TOP | BELOW | NEAR | FAR | START)
	for side: float in [-1.0, 1.0]:
		_box(mb, line, shift, from, from + 0.09, side, 4.03, 4.21, 0.40, 1.12, steel, finish, NEAR | FAR | START | END)


## The railing on the terrace above the tunnel: a row of a chunk's "rails".
static func railing(line: RailLine, m: Vector4, shift: Vector3) -> PackedFloat32Array:
	var a := _at(line, m.x + 0.2 * m.y, -OUTSIDE, m.w + 0.18, shift)
	var b := _at(line, m.x + 0.2 * m.y, OUTSIDE, m.w + 0.18, shift)
	return PackedFloat32Array([a.x, a.y, a.z, b.x, b.y, b.z, 1.0])


static func _at(line: RailLine, s: float, o: float, y: float, shift: Vector3) -> Vector3:
	return line.at(s, o) + Vector3.UP * y + shift


static func _ahead(line: RailLine, s: float) -> Vector3:
	return (line.at(s + 0.5, 0.0) - line.at(s - 0.5, 0.0)).normalized()


## A box along the line on one of its sides, from `near` to `far` metres beside its middle.
static func _box(mb: MeshBuilder, line: RailLine, shift: Vector3, a: float, b: float, side: float, near: float, far: float, low: float, high: float, tint: Color, finish: Vector2, faces: int) -> void:
	var an := _at(line, a, side * near, 0.0, shift)
	var af := _at(line, a, side * far, 0.0, shift)
	var bn := _at(line, b, side * near, 0.0, shift)
	var bf := _at(line, b, side * far, 0.0, shift)
	var up := Vector3.UP * high
	var foot := Vector3.UP * low
	var aside := (af - an).normalized()
	var ahead := (bn - an).normalized()
	if faces & TOP:
		_quad(mb, an + up, bn + up, bf + up, af + up, Vector3.UP, tint, finish)
	if faces & BELOW:
		_quad(mb, an + foot, bn + foot, bf + foot, af + foot, Vector3.DOWN, tint, finish)
	if faces & NEAR:
		_quad(mb, an + foot, bn + foot, bn + up, an + up, -aside, tint, finish)
	if faces & FAR:
		_quad(mb, af + foot, bf + foot, bf + up, af + up, aside, tint, finish)
	if faces & START:
		_quad(mb, an + foot, af + foot, af + up, an + up, -ahead, tint, finish)
	if faces & END:
		_quad(mb, bn + foot, bf + foot, bf + up, bn + up, ahead, tint, finish)


static func _slope(mb: MeshBuilder, line: RailLine, shift: Vector3, a: float, b: float, side: float, p: Vector2, q: Vector2, tint: Color, finish: Vector2, upper: bool) -> void:
	var c := [_at(line, a, side * p.x, p.y, shift), _at(line, b, side * p.x, p.y, shift), _at(line, b, side * q.x, q.y, shift), _at(line, a, side * q.x, q.y, shift)]
	var n := ((c[1] - c[0]) as Vector3).cross(c[3] - c[0]).normalized()
	if (n.y > 0.0) != upper:
		n = -n
	_quad(mb, c[0], c[1], c[2], c[3], n, tint, finish)


## The pattern in the brick: yellow diamonds, large and small in turn, with a red one inside.
static func _diamonds(mb: MeshBuilder, line: RailLine, shift: Vector3, a: float, b: float, side: float, finish: Vector2) -> void:
	var out := (line.at((a + b) * 0.5, side * 8.0) - line.at((a + b) * 0.5, side * 7.0)).normalized()
	var m := (a + b) * 0.5
	for band: Array in [[1.32, 1.55, 0.012, BUFF], [0.78, 0.92, 0.018, RED], [0.36, 0.42, 0.024, BUFF]]:
		var o: float = side * (OUTSIDE + band[2])
		_quad(mb, _at(line, m - band[0], o, 2.17, shift), _at(line, m, o, 2.17 + band[1], shift), _at(line, m + band[0], o, 2.17, shift), _at(line, m, o, 2.17 - band[1], shift), out, band[3], finish)
	for y: float in [0.3, 3.95]:
		var o := side * (OUTSIDE + 0.012)
		_quad(mb, _at(line, a, o, y - 0.09, shift), _at(line, b, o, y - 0.09, shift), _at(line, b, o, y + 0.09, shift), _at(line, a, o, y + 0.09, shift), out, BUFF, finish)


## One of the barred windows in the base.
static func _window(mb: MeshBuilder, line: RailLine, shift: Vector3, s: float, side: float) -> void:
	var out := (line.at(s, side * 8.0) - line.at(s, side * 7.0)).normalized()
	var o := side * (OUTSIDE + 0.015)
	var last := Vector2(0.42, -2.0)
	for k in range(1, 7):
		var angle := PI * k / 6.0
		var p := Vector2(0.42 * cos(angle), -2.0 + 0.42 * sin(angle))
		_quad(mb, _at(line, s + last.x, o, -3.3, shift), _at(line, s + p.x, o, -3.3, shift), _at(line, s + p.x, o, p.y, shift), _at(line, s + last.x, o, last.y, shift), out,
			Color(0.012, 0.013, 0.014), Vector2(0.4, ParisDetail.PAINTED))
		last = p


## What closes a roof at its end: a pane under the ridge.
static func _gable(mb: MeshBuilder, line: RailLine, shift: Vector3, s: float, side: float, way: float) -> void:
	var n := _ahead(line, s) * way
	for q: Array in [[EAVES, RIDGE], [RIDGE, LIP]]:
		var low: float = LIP.y - 0.24
		_quad(mb, _at(line, s, side * q[0].x, minf(low, q[0].y - 0.05), shift), _at(line, s, side * q[1].x, minf(low, q[1].y - 0.05), shift), _at(line, s, side * q[1].x, q[1].y - 0.05, shift),
			_at(line, s, side * q[0].x, q[0].y - 0.05, shift), n, IRON * 0.7, Vector2(0.3, ParisDetail.PAINTED))


static func _quad(mb: MeshBuilder, a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3, tint: Color, finish: Vector2) -> void:
	mb.add_quad(a, b, c, d, n, tint, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, finish)
