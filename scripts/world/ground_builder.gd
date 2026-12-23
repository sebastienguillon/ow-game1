class_name GroundBuilder
extends WallBuilder
## The ground of a realistic block: sidewalk with rounded corners, curb and gutter, lawns,
## park paths, factory yards with containers, and the street names on the stop signs.
##
## Coordinates are relative to the block's north-west corner, moved by `o`.

const CORNER_RADIUS := 2.4
const CURB_W := 0.3
const LAWN := City.CURB_H + 0.03
const LAWN_COLOR := Color(0.3, 0.42, 0.2)

var o := Vector3.ZERO


func add_ground(b: Vector2i, origin: Vector3) -> void:
	o = Vector3(b.x * City.BLOCK, 0.0, b.y * City.BLOCK) - origin
	_sidewalk()
	var g := City.LOT_INSET
	var e := City.BLOCK - g
	match City.block_zone(b):
		City.Zone.RESIDENTIAL:
			_lawn(g, e)
		City.Zone.PARK:
			_lawn(g, e)
			_park(b)
		City.Zone.INDUSTRIAL:
			_flat(Vector2(g, g), Vector2(e, e), City.CURB_H + 0.012, _tint(Color(0.34, 0.34, 0.34)), ASPHALT)
			for c: Array in StreetLayout.containers(b):
				_container(c[0] - origin, c[1] - origin, c[2], c[3])
	for edge in 4:
		_street_names(b, edge, origin)


## Grass between `lo` and `hi`, sloping down to the sidewalk along its edges.
func _lawn(lo: float, hi: float) -> void:
	var uv2 := Vector2(0.0, City.S_GRASS)
	var w := 0.06
	var i := [Vector2(lo + w, lo + w), Vector2(hi - w, lo + w), Vector2(hi - w, hi - w), Vector2(lo + w, hi - w)]
	var e := [Vector2(lo, lo), Vector2(hi, lo), Vector2(hi, hi), Vector2(lo, hi)]
	mb.add_quad(_g(i[0], LAWN), _g(i[1], LAWN), _g(i[2], LAWN), _g(i[3], LAWN), Vector3.UP, LAWN_COLOR, NONE, NONE, NONE, NONE, uv2)
	for k in 4:
		var n := (k + 1) % 4
		mb.add_quad(_g(e[k], City.CURB_H), _g(e[n], City.CURB_H), _g(i[n], LAWN), _g(i[k], LAWN), Vector3.UP, LAWN_COLOR, NONE, NONE, NONE, NONE, uv2)


## A level rectangle, seen from above.
func _flat(from: Vector2, to: Vector2, y: float, c: Color, layer: int) -> void:
	mb.add_quad(_g(from, y), _g(Vector2(to.x, from.y), y), _g(to, y), _g(Vector2(from.x, to.y), y), Vector3.UP, c,
		NONE, NONE, NONE, NONE, Vector2(layer, P_SURFACE))


# --- Sidewalk -----------------------------------------------------------------------------------

## The paved block: rounded corners, a stone curb, a concrete gutter and tactile paving at the crossings.
func _sidewalk() -> void:
	var lo := City.ROAD_HALF
	var hi := City.BLOCK - lo
	var ring := PackedVector2Array()
	var centers := [Vector2(lo, lo), Vector2(hi, lo), Vector2(hi, hi), Vector2(lo, hi)]
	var r := CORNER_RADIUS
	for k in 4:
		var c: Vector2 = centers[k]
		var m := Vector2(c.x + (r if k == 0 or k == 3 else -r), c.y + (r if k < 2 else -r))
		for i in 9:
			var ang := PI + k * PI * 0.5 + i * PI / 16.0
			ring.append(m + Vector2(cos(ang), sin(ang)) * r)
	var n := ring.size()
	var h := City.CURB_H
	var mid := Vector2(City.BLOCK, City.BLOCK) * 0.5
	var pave := Color(0.43, 0.426, 0.415, 0.0)       # / 3: see P_SURFACE
	var puv := Vector2(PAVING, P_SURFACE)
	var curb := Color(0.45, 0.445, 0.425, 0.0)
	var gutter := Color(0.20, 0.196, 0.187, 0.0)
	var cuv := Vector2(CONCRETE, P_SURFACE)
	var z := NONE
	for i in n:
		var a := ring[i]
		var b := ring[(i + 1) % n]
		var out := (b - a).orthogonal().normalized()
		if out.dot((a + b) * 0.5 - mid) < 0.0:
			out = -out
		var ia := _inside(ring, i, -CURB_W)
		var ib := _inside(ring, (i + 1) % n, -CURB_W)
		var ga := _inside(ring, i, 0.4)
		var gb := _inside(ring, (i + 1) % n, 0.4)
		var out3 := Vector3(out.x, 0.0, out.y)
		mb.add_quad(_g(a, 0.0), _g(b, 0.0), _g(b, h - 0.02), _g(a, h - 0.02), out3, curb, z, z, z, z, cuv)
		# A small bevel catches the light along the edge.
		var ba := _inside(ring, i, -0.025)
		var bb := _inside(ring, (i + 1) % n, -0.025)
		mb.add_quad(_g(a, h - 0.02), _g(b, h - 0.02), _g(bb, h), _g(ba, h), (out3 + Vector3.UP).normalized(), curb, z, z, z, z, cuv)
		mb.add_quad(_g(ba, h), _g(bb, h), _g(ib, h), _g(ia, h), Vector3.UP, curb, z, z, z, z, cuv)
		mb.add_quad(_g(a, 0.012), _g(b, 0.012), _g(gb, 0.006), _g(ga, 0.006), Vector3.UP, gutter, z, z, z, z, cuv)
		mb.add_tri(_g(ia, h), _g(ib, h), _g(mid, h), Vector3.UP, pave, z, z, z, puv)
	# Tactile paving where the crosswalks land.
	var yellow := Color(0.60, 0.47, 0.13, 0.0)
	var y := h + 0.006
	for k in 4:
		var c: Vector2 = centers[k]
		var sx := 1.0 if k == 0 or k == 3 else -1.0
		var sz := 1.0 if k < 2 else -1.0
		_tile(c + Vector2(sx * CURB_W, sz * 2.6), c + Vector2(sx * (CURB_W + 0.7), sz * 4.1), y, yellow)
		_tile(c + Vector2(sx * 2.6, sz * CURB_W), c + Vector2(sx * 4.1, sz * (CURB_W + 0.7)), y, yellow)


func _tile(p: Vector2, q: Vector2, y: float, c: Color) -> void:
	mb.add_quad(_g(p, y), _g(Vector2(q.x, p.y), y), _g(q, y), _g(Vector2(p.x, q.y), y), Vector3.UP, c, NONE, NONE, NONE, NONE, Vector2(0.0, P_TACTILE))


func _g(p: Vector2, y: float) -> Vector3:
	return Vector3(o.x + p.x, y, o.z + p.y)


## Ring point `i` moved outward by `d` (inward if negative).
static func _inside(ring: PackedVector2Array, i: int, d: float) -> Vector2:
	var n := ring.size()
	var a := (ring[i] - ring[(i + n - 1) % n]).normalized().orthogonal()
	var b := (ring[(i + 1) % n] - ring[i]).normalized().orthogonal()
	var m := (a + b).normalized()
	if m.dot(ring[i] - Vector2(City.BLOCK, City.BLOCK) * 0.5) < 0.0:
		m = -m
	return ring[i] + m * d


## Two green blades on top of each stop sign: this street's name, and the one it crosses.
func _street_names(b: Vector2i, edge: int, origin: Vector3) -> void:
	var foot := StreetLayout.spot(b, edge, StreetLayout.STOP_AT, 7.55) - origin
	var dir := StreetLayout.along(edge)
	var side := StreetLayout.inward(edge)
	var here := SignNames.of_road(b, edge)
	var crossing := SignNames.of_road(b, (edge + 1) % 4)
	var w := 0.46
	var h := 0.17
	for i in 2:
		var t := dir if i == 0 else side
		var n := side if i == 0 else dir
		var cell := here if i == 0 else crossing
		var y := 2.845 + i * 0.2
		for s: float in [1.0, -1.0]:
			# Text runs to the right as seen from outside.
			var right := n.cross(Vector3.UP) * -s
			var at := foot + n * (0.007 * s)
			var u := w / (h * 0.86 * SignNames.ASPECT)
			mb.add_quad(at - right * w + Vector3(0.0, y, 0.0), at + right * w + Vector3(0.0, y, 0.0),
				at + right * w + Vector3(0.0, y + h, 0.0), at - right * w + Vector3(0.0, y + h, 0.0), n * s, Color(0.05, 0.43, 0.27, 0.0),
				Vector2(0.5 - u, -0.08), Vector2(0.5 + u, -0.08), Vector2(0.5 + u, 1.08), Vector2(0.5 - u, 1.08), Vector2(cell, P_NAME))


# --- Parks --------------------------------------------------------------------------------------

func _park(b: Vector2i) -> void:
	var stone := _tint(Color(1.05, 1.0, 0.9))
	var y := LAWN + 0.008
	for p: Array in StreetLayout.paths(b):
		var from: Vector2 = p[0]
		var to: Vector2 = p[1]
		var t := (to - from).normalized()
		var n := t.orthogonal() * float(p[2]) * 0.5
		mb.add_quad(_g(from - n, y), _g(to - n, y), _g(to + n, y), _g(from + n, y), Vector3.UP, _tint(Color(1.5, 1.38, 1.15)),
			NONE, NONE, NONE, NONE, Vector2(GRAVEL, P_SURFACE))
		if absf(t.x) > 0.1 and absf(t.y) > 0.1:
			mb.add_tri(_g(to - n, y), _g(to + n, y), _g(to + t * float(p[2]) * 0.5, y), Vector3.UP, _tint(Color(1.5, 1.38, 1.15)),
				NONE, NONE, NONE, Vector2(GRAVEL, P_SURFACE))      # into the corner of the lot
		for s: float in [-1.0, 1.0]:
			# Edging stones.
			var a := from + n * s
			var c := to + n * s
			var w := n.normalized() * s * 0.1
			var top := y + 0.035
			mb.add_quad(_g(a, top), _g(c, top), _g(c + w, top), _g(a + w, top), Vector3.UP, stone, NONE, NONE, NONE, NONE, Vector2(CONCRETE, P_SURFACE))
			for q: Array in [[a, c, -s], [a + w, c + w, s]]:
				var out: Vector2 = n.normalized() * float(q[2])
				mb.add_quad(_g(q[0], LAWN), _g(q[1], LAWN), _g(q[1], top), _g(q[0], top), Vector3(out.x, 0.0, out.y), stone, NONE, NONE, NONE, NONE, Vector2(CONCRETE, P_SURFACE))
	var c := Vector2.ONE * City.BLOCK * 0.5
	var r := StreetLayout.PLAZA
	_disc(c, r, y + 0.006, _tint(Color(1.35, 1.25, 1.08)), Vector2(PAVING, P_SURFACE))
	_ring(c, r, r + 0.14, y, y + 0.02, stone, Vector2(CONCRETE, P_SURFACE))
	# A fountain in the middle, or a bed of plants with a stone edge.
	var basin := StreetLayout.BASIN
	var rim := _tint(Color(1.3, 1.25, 1.15))
	var suv := Vector2(CONCRETE, P_SURFACE)
	_ring(c, basin - 0.35, basin, y, City.CURB_H + 0.5, rim, suv)
	if StreetLayout.has_fountain(b):
		var water := Vector2(0.03, P_METAL)
		_disc(c, basin - 0.35, City.CURB_H + 0.36, Color(0.12, 0.22, 0.2, 0.0), water)
		_ring(c, 0.0, 0.32, City.CURB_H + 0.3, City.CURB_H + 1.25, rim, suv)
		_ring(c, 0.95, 1.15, City.CURB_H + 1.2, City.CURB_H + 1.38, rim, suv)
		_disc(c, 1.0, City.CURB_H + 1.33, Color(0.12, 0.22, 0.2, 0.0), water)
		_ring(c, 0.0, 0.13, City.CURB_H + 1.2, City.CURB_H + 1.9, rim, suv)
	else:
		_disc(c, basin - 0.35, City.CURB_H + 0.44, LAWN_COLOR, Vector2(0.0, City.S_GRASS))


const SIDES := 28


static func _around(i: int) -> Vector2:
	return Vector2.from_angle(TAU * i / SIDES)


func _disc(c: Vector2, r: float, y: float, col: Color, uv2: Vector2) -> void:
	for i in SIDES:
		mb.add_tri(_g(c, y), _g(c + _around(i) * r, y), _g(c + _around(i + 1) * r, y), Vector3.UP, col, NONE, NONE, NONE, uv2)


## A round wall between two radii, from height y0 to y1.
func _ring(c: Vector2, r0: float, r1: float, y0: float, y1: float, col: Color, uv2: Vector2) -> void:
	for i in SIDES:
		var a := _around(i)
		var b := _around(i + 1)
		var m := (a + b).normalized()
		var out := Vector3(m.x, 0.0, m.y)
		mb.add_quad(_g(c + a * r1, y0), _g(c + b * r1, y0), _g(c + b * r1, y1), _g(c + a * r1, y1), out, col, NONE, NONE, NONE, NONE, uv2)
		if r0 > 0.0:
			mb.add_quad(_g(c + a * r0, y0), _g(c + b * r0, y0), _g(c + b * r0, y1), _g(c + a * r0, y1), -out, col, NONE, NONE, NONE, NONE, uv2)
		mb.add_quad(_g(c + a * r0, y1), _g(c + b * r0, y1), _g(c + b * r1, y1), _g(c + a * r1, y1), Vector3.UP, col, NONE, NONE, NONE, NONE, uv2)


# --- Shipping containers ------------------------------------------------------------------------

func _container(mn: Vector3, mx: Vector3, c: Color, seed_: float) -> void:
	_seed = seed_
	var steel := _tint(_linear(c) * 2.1)
	var suv := Vector2(STEEL, P_SURFACE)
	var frame := _paint(c.darkened(0.12))
	var fuv := Vector2(0.55, P_METAL)
	var h := mx.y - mn.y
	var w := 0.09
	for side in 4:
		_set_side(side, mn, mx)
		_face(w, w * 1.6, _len - w, h - w, -0.035, steel, suv)
		_slab(0.0, 0.0, _len, w * 1.6, -0.05, 0.0, frame, fuv, false)
		_slab(0.0, h - w, _len, h, -0.05, 0.0, frame, fuv, false, false)
		_face(0.0, w * 1.6, w, h - w, 0.0, frame, fuv)
		_face(_len - w, w * 1.6, _len, h - w, 0.0, frame, fuv)
		if _len < 3.0 and side % 2 == 0:
			# Doors, with their locking bars.
			_face(w, w * 1.6, _len - w, h - w, -0.03, frame, fuv)
			_slab(_len * 0.5 - 0.02, w * 1.6, _len * 0.5 + 0.02, h - w, -0.03, -0.01, frame, fuv, true, false, false)
			for u: float in [0.24, 0.42, 0.58, 0.76]:
				_slab(_len * u - 0.018, 0.12, _len * u + 0.018, h - 0.1, -0.03, 0.015, _paint(Color(0.6, 0.6, 0.58)), Vector2(0.4, P_METAL), true, false, false)
	mb.add_quad(Vector3(mn.x, mx.y - 0.01, mn.z), Vector3(mx.x, mx.y - 0.01, mn.z), Vector3(mx.x, mx.y - 0.01, mx.z), Vector3(mn.x, mx.y - 0.01, mx.z),
		Vector3.UP, steel, NONE, NONE, NONE, NONE, suv)
