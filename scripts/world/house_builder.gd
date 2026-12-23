class_name HouseBuilder
extends WallBuilder
## Realistic family houses and warehouses, made from the same data as the plain ones
## (City.block_buildings). A house gets siding, sash windows, a porch, a shingle roof, a path
## to the sidewalk and often a garage; a warehouse gets steel walls and roll-up doors.
##
## `far` versions have the same shape and colors, with the windows drawn by the shader.

const BASE := 0.35                ## Concrete foundation showing under the walls (m).
const HOUSE_CELL := Vector2(3.6, 3.0)
const EAVES := 0.5                ## How far the roof reaches over the walls.
const RAKE := 0.3                 ## The same at the gable ends.
const ROOF_T := 0.16
const WHITE := Color(0.88, 0.87, 0.84)
const DOOR_COLORS := [Color(0.42, 0.09, 0.08), Color(0.10, 0.20, 0.30), Color(0.13, 0.26, 0.18), Color(0.30, 0.17, 0.09), Color(0.12, 0.12, 0.13), Color(0.68, 0.5, 0.18)]
const SHUTTER_COLORS := [Color(0.13, 0.17, 0.2), Color(0.12, 0.2, 0.15), Color(0.28, 0.1, 0.09), Color(0.1, 0.1, 0.1)]
const TRIM := Vector2(0.45, P_METAL)

var things: Array = []            ## Plants: [kind, Transform3D], in the same coordinates as the walls.
var _wall_color := Color.WHITE
var _wall_uv := Vector2.ZERO


## The surface of a house's walls. Also in city_real.gdshader.
static func house_layer(seed_: float) -> int:
	var code := floorf(seed_ * 255.0 + 0.5)
	return SIDING if code < 165.0 else (BRICK_RED if code < 205.0 else PLASTER)


static func house_tint(layer: int, paint: Color) -> Color:
	var lin := _linear(paint)
	return Color.WHITE.lerp(lin * 1.5, 0.35) if layer == BRICK_RED else lin * (1.5 if layer == SIDING else 1.9)


static func floors(height: float) -> int:
	return 2 if height > 4.5 else 1


# --- Houses -------------------------------------------------------------------------------------

func add_house(bd: Dictionary, mn: Vector3, mx: Vector3, lot: Rect2, far := false) -> void:
	_seed = bd["seed"]
	var h := mx.y - mn.y
	var rows := floors(h)
	var fh := (h - BASE) / rows
	var layer := house_layer(_seed)
	_wall_color = _tint(house_tint(layer, bd["color"]))
	_wall_uv = Vector2(layer, P_SURFACE)
	# The street is on the side where the yard is short.
	var front := 0 if bd["ridge_x"] else 2
	if _gap(front + 1, mn, mx, lot) < _gap(front, mn, mx, lot):
		front += 1
	var concrete := _tint(Color(0.85, 0.84, 0.8))
	for side in 4:
		_set_side(side, mn, mx)
		var cells := maxi(roundi(_len / HOUSE_CELL.x), 1)
		if far:
			_face(0.0, 0.0, _len, BASE, 0.0, concrete, Vector2(CONCRETE, P_SURFACE))
			mb.add_quad(_p(0.0, BASE, 0.0), _p(_len, BASE, 0.0), _p(_len, h, 0.0), _p(0.0, h, 0.0), _n, _paint(bd["color"]),
				Vector2.ZERO, Vector2(cells * HOUSE_CELL.x, 0.0), Vector2(cells * HOUSE_CELL.x, rows * HOUSE_CELL.y), Vector2(0.0, rows * HOUSE_CELL.y),
				Vector2(0.0, City.S_HOUSE))
		else:
			_house_wall(cells, rows, fh, h, side == front, layer == SIDING, _gap(side, mn, mx, lot), concrete)
		if (side < 2) != bool(bd["ridge_x"]):
			_gable(h, bd["rise"], far)
	_set_side(front, mn, mx)
	_house_roof(h, bd["rise"], (mx.z - mn.z) if front < 2 else (mx.x - mn.x), bd["roof_color"], far)


func _house_wall(cells: int, rows: int, fh: float, h: float, front: bool, boards: bool, gap: float, concrete: Color) -> void:
	var cw := _len / cells
	var pick := int(_seed * 9973.0)
	var garage := -1
	var door := -1
	if front:
		if cells >= 3 and pick % 5 < 3:
			garage = 0 if pick % 2 == 0 else cells - 1
		door = cells / 2 if garage != cells / 2 else 0
		if garage < 0 and cells == 2:
			door = pick % 2
	var cuv := Vector2(CONCRETE, P_SURFACE)
	if garage < 0:
		_slab(-0.03, 0.0, _len + 0.03, BASE, 0.0, 0.03, concrete, cuv, false, true, false)
	else:
		var w := minf(cw - 0.5, 2.7) * 0.5
		var m := (garage + 0.5) * cw
		_slab(-0.03, 0.0, m - w, BASE, 0.0, 0.03, concrete, cuv, false, true, false)
		_slab(m + w, 0.0, _len + 0.03, BASE, 0.0, 0.03, concrete, cuv, false, true, false)
	var shutters := front and pick % 3 == 0
	var shutter := _tint(_linear(SHUTTER_COLORS[pick % SHUTTER_COLORS.size()]) * 1.8)
	for r in rows:
		var y := BASE + r * fh
		for k in cells:
			var u := k * cw
			var hole := Rect2(u + cw * 0.3, y + fh * 0.36, cw * 0.4, fh * 0.44)
			if r == 0 and k == garage:
				var w := minf(cw - 0.5, 2.7)
				hole = Rect2(u + (cw - w) * 0.5, 0.06, w, 2.25)
			elif r == 0 and k == door:
				hole = Rect2(u + cw * 0.5 - 0.5, BASE, 1.0, 2.1)
			_around_hole(u, y, u + cw, y + fh, hole)
			if r == 0 and k == garage:
				_garage(hole, gap)
			elif r == 0 and k == door:
				_front_door(hole, cw, fh, gap)
			else:
				_window(hole, u, y, Vector2(cw, fh), front, shutters, shutter)
	var white := _paint(WHITE)
	if boards:
		# Corner boards and a frieze under the roof.
		_slab(0.0, BASE, 0.12, h, 0.0, 0.022, white, TRIM, true, false, true)
		_slab(_len - 0.12, BASE, _len, h, 0.0, 0.022, white, TRIM, true, false, true)
		_slab(0.12, h - 0.2, _len - 0.12, h, 0.0, 0.022, white, TRIM, false, false, true)
	if front:
		_plant(cells, cw, garage, door)


## The wall of one window cell, except for the hole in it.
func _around_hole(u0: float, v0: float, u1: float, v1: float, hole: Rect2) -> void:
	_face(u0, v0, hole.position.x, v1, 0.0, _wall_color, _wall_uv)
	_face(hole.end.x, v0, u1, v1, 0.0, _wall_color, _wall_uv)
	_face(hole.position.x, v0, hole.end.x, hole.position.y, 0.0, _wall_color, _wall_uv)
	_face(hole.position.x, hole.end.y, hole.end.x, v1, 0.0, _wall_color, _wall_uv)


func _window(w: Rect2, ru: float, rv: float, room: Vector2, fine: bool, shutters: bool, shutter: Color) -> void:
	var u0 := w.position.x
	var v0 := w.position.y
	var u1 := w.end.x
	var v1 := w.end.y
	var white := _paint(WHITE)
	_room += 1
	_reveal(u0, v0, u1, v1, 0.09, white, TRIM)
	_pane(u0, v0, u1, v1, -0.08, ru, rv, room, 0, _room)
	var d := -0.045
	var f := 0.05
	_face(u0, v0, u0 + f, v1, d, white, TRIM)
	_face(u1 - f, v0, u1, v1, d, white, TRIM)
	_face(u0 + f, v1 - f, u1 - f, v1, d, white, TRIM)
	_face(u0 + f, v0, u1 - f, v0 + f, d, white, TRIM)
	var mid := (v0 + v1) * 0.5
	_face(u0 + f, mid - 0.025, u1 - f, mid + 0.025, d + 0.01, white, TRIM)
	if fine:
		var c := (u0 + u1) * 0.5
		_face(c - 0.012, v0 + f, c + 0.012, v1 - f, d - 0.01, white, TRIM)
	# Casing around the window, and a sill.
	var e := 0.09
	_slab(u0 - e, v0, u0, v1 + e, 0.0, 0.025, white, TRIM, fine, false, false)
	_slab(u1, v0, u1 + e, v1 + e, 0.0, 0.025, white, TRIM, fine, false, false)
	_slab(u0, v1, u1, v1 + e, 0.0, 0.025, white, TRIM, false, true, true)
	_slab(u0 - e - 0.03, v0 - 0.06, u1 + e + 0.03, v0, 0.0, 0.07, white, TRIM)
	if shutters:
		var sw := (u1 - u0) * 0.42
		for u: float in [u0 - e - sw - 0.02, u1 + e + 0.02]:
			_slab(u, v0 - 0.04, u + sw, v1 + 0.04, 0.0, 0.04, shutter, Vector2(SIDING, P_SURFACE))


func _front_door(w: Rect2, cw: float, fh: float, gap: float) -> void:
	var u0 := w.position.x
	var v0 := w.position.y
	var u1 := w.end.x
	var v1 := w.end.y
	var pick := int(_seed * 7919.0)
	var white := _paint(WHITE)
	var paint := _paint(DOOR_COLORS[pick % DOOR_COLORS.size()])
	var puv := Vector2(0.35, P_METAL)
	_reveal(u0, v0, u1, v1, 0.12, white, TRIM)
	_face(u0, v0, u1, v1, -0.11, paint, puv)
	# Four panels, the upper two of glass.
	_room += 1
	for i in 2:
		var l := u0 + 0.13 + i * 0.4
		_slab(l, v0 + 0.2, l + 0.34, v0 + 0.95, -0.11, -0.095, paint, puv)
		_pane(l, v0 + 1.15, l + 0.34, v0 + 1.9, -0.1, u0 - 1.0, BASE, Vector2(3.0, 2.8), 0, _room)
	_slab(u0 + 0.05, v0 + 0.98, u0 + 0.1, v0 + 1.08, -0.11, -0.04, _paint(Color(0.6, 0.52, 0.35)), Vector2(0.25, P_METAL))
	_slab(u0 - 0.12, v0, u0, v1 + 0.12, 0.0, 0.03, white, TRIM, true, false, false)
	_slab(u1, v0, u1 + 0.12, v1 + 0.12, 0.0, 0.03, white, TRIM, true, false, false)
	_slab(u0, v1, u1, v1 + 0.12, 0.0, 0.03, white, TRIM, false)
	# A lamp beside the door.
	_slab(u1 + 0.3, v0 + 1.62, u1 + 0.42, v0 + 1.86, 0.0, 0.12, _paint(Color(1.0, 0.86, 0.62)), Vector2(0.0, P_SIGN))
	_slab(u1 + 0.28, v0 + 1.86, u1 + 0.44, v0 + 1.9, 0.0, 0.14, _paint(Color(0.1, 0.1, 0.1)), TRIM)
	# Porch and steps.
	var stone := _tint(Color(0.95, 0.94, 0.9))
	var suv := Vector2(CONCRETE, P_SURFACE)
	var mid := (u0 + u1) * 0.5
	var half := minf(1.35, cw * 0.5)
	_slab(mid - half, 0.0, mid + half, BASE - 0.02, 0.0, 1.5, stone, suv, true, true, false)
	_slab(mid - 0.7, 0.0, mid + 0.7, BASE * 0.5, 1.5, 1.82, stone, suv, true, true, false)
	if fh > 2.6 and pick % 10 < 7:
		var beam := minf(BASE + 2.45, BASE + fh - 0.25)
		for u: float in [mid - half + 0.12, mid + half - 0.12]:
			_post(u, BASE - 0.02, beam, 1.36, 0.06, white)
		_slab(mid - half, beam, mid + half, beam + 0.16, 0.0, 1.46, white, TRIM, true, false, true)
		var a := beam + 0.16
		var roof := _tint(Color(0.9, 0.9, 0.92))
		var out := 1.62
		var top := minf(a + 0.55, BASE + fh + 0.3)
		var n := (_n * (top - a) + Vector3.UP * out).normalized()
		mb.add_quad(_p(mid - half - 0.12, a, out), _p(mid + half + 0.12, a, out), _p(mid + half + 0.12, top, 0.0), _p(mid - half - 0.12, top, 0.0),
			n, roof, NONE, NONE, NONE, NONE, Vector2(SHINGLES, P_SURFACE))
		for s: float in [-1.0, 1.0]:
			var u := mid + s * (half + 0.12)
			mb.add_tri(_p(u, a, out), _p(u, a, 0.0), _p(u, top, 0.0), _t * s, white, NONE, NONE, NONE, TRIM)
		_level(mid - half - 0.12, mid + half + 0.12, a, 0.0, out, white, TRIM, false)
	_way(mid - 0.55, mid + 0.55, 1.8, gap)


func _post(u: float, v0: float, v1: float, d: float, r: float, c: Color) -> void:
	_slab(u - r, v0, u + r, v1, d - r, d + r, c, TRIM, true, false, false)
	mb.add_quad(_p(u - r, v0, d - r), _p(u + r, v0, d - r), _p(u + r, v1, d - r), _p(u - r, v1, d - r), -_n, c, NONE, NONE, NONE, NONE, TRIM)


## Concrete path from the house to the sidewalk.
func _way(u0: float, u1: float, from: float, gap: float) -> void:
	_slab(u0, 0.0, u1, 0.055, from, gap, _tint(Color(1.0, 0.98, 0.93)), Vector2(CONCRETE, P_SURFACE), true, true, false)


func _garage(w: Rect2, gap: float) -> void:
	var white := _paint(WHITE)
	var u0 := w.position.x
	var u1 := w.end.x
	var v1 := w.end.y
	_reveal(u0, w.position.y, u1, v1, 0.16, white, TRIM)
	# A door of four rows of panels.
	var rows := 4
	var ph := w.size.y / rows
	var cols := 4
	var pw := w.size.x / cols
	_face(u0, w.position.y, u1, v1, -0.15, white, TRIM)
	for r in rows:
		_face(u0, w.position.y + r * ph - 0.006, u1, w.position.y + r * ph + 0.006, -0.146, _paint(Color(0.3, 0.3, 0.3)), TRIM)
		for c in cols:
			_slab(u0 + c * pw + 0.07, w.position.y + r * ph + 0.09, u0 + (c + 1) * pw - 0.07, w.position.y + (r + 1) * ph - 0.09, -0.15, -0.135, white, TRIM)
	_slab(u0 - 0.12, 0.0, u0, v1 + 0.14, 0.0, 0.03, white, TRIM, true, false, false)
	_slab(u1, 0.0, u1 + 0.12, v1 + 0.14, 0.0, 0.03, white, TRIM, true, false, false)
	_slab(u0, v1, u1, v1 + 0.14, 0.0, 0.03, white, TRIM, false)
	_way(u0 - 0.1, u1 + 0.1, 0.03, gap)


## Shrubs along the front wall.
func _plant(cells: int, cw: float, garage: int, door: int) -> void:
	for k in cells:
		if k == garage or k == door:
			continue
		for i in rg.randi_range(1, 3):
			var s := rg.randf_range(0.65, 1.15)
			var u := (k + rg.randf_range(0.15, 0.85)) * cw
			things.append(["bush", Transform3D(Basis(Vector3.UP, rg.randf() * TAU).scaled(Vector3(s, s * rg.randf_range(0.8, 1.1), s)), _p(u, 0.0, rg.randf_range(0.65, 0.95)))])


func _gable(h: float, rise: float, far: bool) -> void:
	var m := _len * 0.5
	mb.add_tri(_p(0.0, h, 0.0), _p(_len, h, 0.0), _p(m, h + rise, 0.0), _n, _wall_color, NONE, NONE, NONE, _wall_uv)
	if not far and rise > 1.9:
		# An attic vent.
		var v := h + rise * 0.32
		var white := _paint(WHITE)
		_slab(m - 0.36, v - 0.06, m + 0.36, v + 0.66, 0.0, 0.025, white, TRIM)
		_face(m - 0.28, v + 0.02, m + 0.28, v + 0.58, 0.03, _paint(Color(0.12, 0.12, 0.12)), TRIM)
		for i in 5:
			_face(m - 0.28, v + 0.04 + i * 0.11, m + 0.28, v + 0.1 + i * 0.11, 0.035, white, TRIM)


## `depth`: of the house, from the front wall (the current one) to the back.
func _house_roof(h: float, rise: float, depth: float, col: Color, far: bool) -> void:
	var c := _tint(_linear(col) * 5.0)
	var suv := Vector2(SHINGLES, P_SURFACE)
	var white := _paint(WHITE)
	var half := depth * 0.5
	var drop := rise / half * EAVES
	var u0 := -RAKE
	var u1 := _len + RAKE
	var top := h + rise + ROOF_T
	var low := h - drop + ROOF_T
	for s: float in [1.0, -1.0]:
		var eave := EAVES if s > 0.0 else -depth - EAVES
		var n := (_n * s * rise + Vector3.UP * half).normalized()
		mb.add_quad(_p(u0, low, eave), _p(u1, low, eave), _p(u1, top, -half), _p(u0, top, -half), n, c, NONE, NONE, NONE, NONE, suv)
		mb.add_quad(_p(u0, low - ROOF_T, eave), _p(u1, low - ROOF_T, eave), _p(u1, top - ROOF_T, -half), _p(u0, top - ROOF_T, -half), -n, white, NONE, NONE, NONE, NONE, TRIM)
		if far:
			continue
		# Fascia with a gutter, and rake boards along the gable.
		mb.add_quad(_p(u0, low - ROOF_T, eave), _p(u1, low - ROOF_T, eave), _p(u1, low, eave), _p(u0, low, eave), _n * s, white, NONE, NONE, NONE, NONE, TRIM)
		var out := eave + s * 0.11
		mb.add_quad(_p(u0, low - 0.13, out), _p(u1, low - 0.13, out), _p(u1, low - 0.01, out), _p(u0, low - 0.01, out), _n * s, white, NONE, NONE, NONE, NONE, TRIM)
		mb.add_quad(_p(u0, low - 0.13, eave), _p(u1, low - 0.13, eave), _p(u1, low - 0.13, out), _p(u0, low - 0.13, out), Vector3.DOWN, white, NONE, NONE, NONE, NONE, TRIM)
		for q: float in [-1.0, 1.0]:
			var u := u0 if q < 0.0 else u1
			mb.add_quad(_p(u, low - ROOF_T, eave), _p(u, top - ROOF_T, -half), _p(u, top, -half), _p(u, low, eave), _t * q, white, NONE, NONE, NONE, NONE, TRIM)
	if far:
		return
	# Ridge caps, and a chimney on every other house.
	for s: float in [1.0, -1.0]:
		var n := (_n * s * rise + Vector3.UP * half).normalized()
		var v := top + 0.03 - rise / half * 0.16
		mb.add_quad(_p(u0, v, -half + s * 0.16), _p(u1, v, -half + s * 0.16), _p(u1, top + 0.03, -half), _p(u0, top + 0.03, -half), n, c, NONE, NONE, NONE, NONE, suv)
	if int(_seed * 6151.0) % 2 == 0:
		var u := _len * (0.25 if int(_seed * 3571.0) % 2 == 0 else 0.75)
		var a := _p(u - 0.42, h, -half - 0.9)
		var b := _p(u + 0.42, top + 0.55, -half - 0.35)
		var mn := Vector3(minf(a.x, b.x), a.y, minf(a.z, b.z))
		var mx := Vector3(maxf(a.x, b.x), b.y, maxf(a.z, b.z))
		_box(mn, mx, _tint(Color(0.9, 0.9, 0.9)), Vector2(BRICK_RED, P_SURFACE))
		_box(Vector3(mn.x - 0.06, mx.y, mn.z - 0.06), Vector3(mx.x + 0.06, mx.y + 0.1, mx.z + 0.06), _tint(Color(1.0, 1.0, 0.96)), Vector2(CONCRETE, P_SURFACE))


# --- Warehouses ---------------------------------------------------------------------------------

const BAY := Vector2(6.0, 4.5)
const EDGE := 0.45                ## Height of the wall above the flat roof.


func add_warehouse(bd: Dictionary, mn: Vector3, mx: Vector3, lot: Rect2, far := false) -> void:
	_seed = bd["seed"]
	var h := mx.y - mn.y
	var col: Color = bd["color"]
	_wall_color = _tint(_linear(col) * 2.1)
	_wall_uv = Vector2(STEEL, P_SURFACE)
	var concrete := _tint(Color(0.95, 0.94, 0.9))
	var cuv := Vector2(CONCRETE, P_SURFACE)
	var v := h - BAY.y
	for side in 4:
		_set_side(side, mn, mx)
		var cells := maxi(roundi(_len / BAY.x), 1)
		if far or _gap(side, mn, mx, lot) > 10.0:
			_face(0.0, 0.0, _len, 1.0, 0.0, concrete, cuv)
			_face(0.0, 1.0, _len, v, 0.0, _wall_color, _wall_uv)
			mb.add_quad(_p(0.0, v, 0.0), _p(_len, v, 0.0), _p(_len, h, 0.0), _p(0.0, h, 0.0), _n, _paint(col),
				Vector2(0.0, BAY.y), Vector2(cells * BAY.x, BAY.y), Vector2(cells * BAY.x, BAY.y * 2.0), Vector2(0.0, BAY.y * 2.0), Vector2(0.0, City.S_INDUSTRIAL))
		else:
			_warehouse_wall(cells, h, concrete, cuv)
		if not far:
			var trim := _paint(col.darkened(0.45))
			_slab(-0.05, h - 0.22, _len + 0.05, h + 0.02, 0.0, 0.06, trim, TRIM, false)
			for u: float in [0.0, _len - 0.16]:
				_slab(u, 0.0, u + 0.16, h - 0.22, 0.0, 0.05, trim, TRIM, true, false, false)
	var y := mx.y - (0.0 if far else EDGE)
	var roof: Color = bd["roof_color"]
	mb.add_quad(Vector3(mn.x, y, mn.z), Vector3(mx.x, y, mn.z), Vector3(mx.x, y, mx.z), Vector3(mn.x, y, mx.z), Vector3.UP,
		_paint(roof), NONE, NONE, NONE, NONE, Vector2(0.0, City.S_ROOF))
	if not far:
		for side in 4:
			_set_side(side, mn, mx)
			mb.add_quad(_p(0.0, h - EDGE, -0.02), _p(_len, h - EDGE, -0.02), _p(_len, h, -0.02), _p(0.0, h, -0.02), -_n, _wall_color, NONE, NONE, NONE, NONE, _wall_uv)


func _warehouse_wall(cells: int, h: float, concrete: Color, cuv: Vector2) -> void:
	var cw := _len / cells
	var v := h - BAY.y
	var pick := int(_seed * 9973.0)
	var dark := _paint(Color(0.07, 0.07, 0.075))
	var muv := Vector2(0.45, P_METAL)
	var office := pick % cells
	for k in cells:
		var u := k * cw
		# Strip windows under the roof, where the shader has them.
		var win := Rect2(u + cw * 0.08, v + BAY.y * 0.62, cw * 0.84, BAY.y * 0.26)
		var top := h - 0.2
		_around_hole(u, minf(4.0, v + BAY.y * 0.55), u + cw, top, win)
		_reveal(win.position.x, win.position.y, win.end.x, win.end.y, 0.1, _wall_color, _wall_uv)
		_room += 1
		_pane(win.position.x, win.position.y, win.end.x, win.end.y, -0.09, u, v, Vector2(cw, BAY.y), 1, _room)
		var panes := 4
		for i in panes + 1:
			var x := lerpf(win.position.x + 0.03, win.end.x - 0.03, float(i) / panes)
			_face(x - 0.03, win.position.y, x + 0.03, win.end.y, -0.06, dark, muv)
		_face(win.position.x, win.position.y, win.end.x, win.position.y + 0.05, -0.055, dark, muv)
		_face(win.position.x, win.end.y - 0.05, win.end.x, win.end.y, -0.055, dark, muv)
		var low := minf(4.0, v + BAY.y * 0.55)
		if k == office:
			_staff_door(u, cw, low, concrete, cuv)
		elif (k + pick) % 3 != 0 and low > 3.5:
			_roller_door(u, cw, low, concrete, cuv)
		else:
			_plain_bay(u, u + cw, low, concrete, cuv)


func _plain_bay(u0: float, u1: float, top: float, concrete: Color, cuv: Vector2) -> void:
	_slab(u0, 0.0, u1, 1.0, 0.0, 0.05, concrete, cuv, false, true, false)
	_face(u0, 1.0, u1, top, 0.0, _wall_color, _wall_uv)


func _roller_door(u: float, cw: float, top: float, concrete: Color, cuv: Vector2) -> void:
	var w := minf(3.4, cw - 1.0)
	var a := u + (cw - w) * 0.5
	var b := a + w
	var head := 3.4
	_plain_bay(u, a, top, concrete, cuv)
	_plain_bay(b, u + cw, top, concrete, cuv)
	_face(a, head, b, top, 0.0, _wall_color, _wall_uv)
	var frame := _paint(Color(0.32, 0.33, 0.34))
	var muv := Vector2(0.5, P_METAL)
	_reveal(a, 0.0, b, head, 0.3, frame, muv)
	var paint: Color = [Color(0.72, 0.72, 0.7), Color(0.3, 0.38, 0.45), Color(0.55, 0.52, 0.45)][int(_seed * 331.0) % 3]
	_face(a, 0.0, b, head, -0.28, _tint(_linear(paint) * 1.9), Vector2(SIDING, P_SURFACE))
	# Yellow posts keep the trucks off the wall.
	for x: float in [a - 0.28, b + 0.12]:
		_slab(x, 0.0, x + 0.16, 1.05, 0.35, 0.51, _paint(Color(0.78, 0.58, 0.1)), muv, true, true, false)
	_slab(a - 0.12, head, b + 0.12, head + 0.14, 0.0, 0.1, frame, muv)
	_slab((a + b) * 0.5 - 0.2, head + 0.42, (a + b) * 0.5 + 0.2, head + 0.54, 0.0, 0.2, _paint(Color(1.0, 0.92, 0.78)), Vector2(0.0, P_SIGN))


func _staff_door(u: float, cw: float, top: float, concrete: Color, cuv: Vector2) -> void:
	var a := u + cw * 0.5 - 0.5
	var b := a + 1.0
	_plain_bay(u, a, top, concrete, cuv)
	_plain_bay(b, u + cw, top, concrete, cuv)
	_face(a, 2.1, b, top, 0.0, _wall_color, _wall_uv)
	var grey := _paint(Color(0.28, 0.32, 0.36))
	var muv := Vector2(0.45, P_METAL)
	_reveal(a, 0.0, b, 2.1, 0.1, grey, muv)
	_face(a, 0.0, b, 2.1, -0.09, grey, muv)
	_slab(a + 0.08, 0.98, a + 0.2, 1.02, -0.09, -0.03, _paint(Color(0.6, 0.6, 0.58)), Vector2(0.3, P_METAL))
	_slab(a - 0.2, 2.35, b + 0.2, 2.43, 0.0, 0.8, grey, muv)
	_slab((a + b) * 0.5 - 0.15, 2.55, (a + b) * 0.5 + 0.15, 2.65, 0.0, 0.16, _paint(Color(1.0, 0.92, 0.78)), Vector2(0.0, P_SIGN))
