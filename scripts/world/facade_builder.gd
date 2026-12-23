class_name FacadeBuilder
extends RefCounted
## Realistic buildings and sidewalks for a block, made from the same data as the plain
## ones (City.block_buildings): recessed windows, sills, ledges, cornices, shop fronts,
## awnings, rounded curbs. Drawn by city_real.gdshader, in the chunk's single mesh.
##
## Only walls that face a street get geometry, up to DETAIL_HEIGHT. Above that and in
## the gaps between buildings, the shader draws the same windows on a flat wall.
##
## Runs on worker threads: one instance per block, no shared state.

# Styles added to City.S_* (UV2.y). UV2.x is the layer, the roughness or the room number.
const P_SURFACE := 20.0     ## Photographed surface; UV2.x = layer, COLOR = linear tint / 3.
const P_GLASS := 21.0       ## Window pane with a room behind it.
const P_METAL := 22.0       ## Painted parts; UV2.x = roughness.
const P_CLOTH := 23.0       ## Awnings; UV2.x = 1 for stripes.
const P_SIGN := 24.0        ## Lit at night.
const P_TACTILE := 25.0     ## Bumpy paving at crossings.

enum { BRICK_RED, BRICK_BROWN, PLASTER, CONCRETE, PAVING, GRAVEL, ASPHALT }
const TILE_SIZES := [1.0, 1.5, 2.0, 2.71, 1.8, 2.1, 4.04]   ## Real size of each texture (m).

const DETAIL_HEIGHT := 46.0
const PARAPET := 1.0
const CORNER_RADIUS := 2.4
const CURB_W := 0.3

const SHOP_COLORS := [Color(0.09, 0.17, 0.13), Color(0.32, 0.07, 0.07), Color(0.08, 0.12, 0.22), Color(0.1, 0.1, 0.1),
	Color(0.27, 0.17, 0.09), Color(0.2, 0.25, 0.27), Color(0.42, 0.38, 0.3)]
const SHOP_NAMES := ["CORNER DELI", "HARDWARE", "BOOKS", "PHARMACY", "BARBER", "FLOWERS", "COFFEE", "BAKERY",
	"LAUNDRY", "NOODLE BAR", "RECORDS", "OPTICIAN", "SHOE REPAIR", "GROCERY", "TAILOR", "PIZZA"]

var mb: MeshBuilder
var rg: RandomNumberGenerator
var signs: Array = []        ## {"text", "at": Transform3D, "width", "color"}: shop names.
# The wall being built: lower left corner seen from outside, direction to the right, outward normal.
var _a := Vector3.ZERO
var _t := Vector3.ZERO
var _n := Vector3.ZERO
var _len := 0.0
var _seed := 0.0
var _room := 1
var _next_name := 0


## Adds everything that stands on block `b`, relative to `origin`.
static func add_block(builder: MeshBuilder, b: Vector2i, origin: Vector3) -> Array:
	var f := FacadeBuilder.new()
	f.mb = builder
	f.rg = City.rng(b.x, b.y, 77)
	f._next_name = f.rg.randi_range(0, 999)
	f._sidewalk(Vector3(b.x * City.BLOCK, 0.0, b.y * City.BLOCK) - origin)
	var lot := Rect2(b.x * City.BLOCK + City.LOT_INSET - origin.x, b.y * City.BLOCK + City.LOT_INSET - origin.z, City.LOT_SIZE, City.LOT_SIZE)
	for bd: Dictionary in City.block_buildings(b):
		f._building(bd, bd["min"] - origin, bd["max"] - origin, lot)
	return f.signs


# --- Drawing on the current wall: u to the right, v up, d outward -------------------------------

func _p(u: float, v: float, d: float) -> Vector3:
	return _a + _t * u + _n * d + Vector3(0.0, v, 0.0)


func _face(u0: float, v0: float, u1: float, v1: float, d: float, c: Color, uv2: Vector2) -> void:
	if u1 - u0 > 0.001 and v1 - v0 > 0.001:
		mb.add_quad(_p(u0, v0, d), _p(u1, v0, d), _p(u1, v1, d), _p(u0, v1, d), _n, c,
			Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, uv2)


## A block standing out of the wall from depth d0 to d1. `sides` also draws its ends.
func _slab(u0: float, v0: float, u1: float, v1: float, d0: float, d1: float, c: Color, uv2: Vector2,
		sides := true, top := true, bottom := true) -> void:
	_face(u0, v0, u1, v1, d1, c, uv2)
	var z := Vector2.ZERO
	if top:
		mb.add_quad(_p(u0, v1, d0), _p(u1, v1, d0), _p(u1, v1, d1), _p(u0, v1, d1), Vector3.UP, c, z, z, z, z, uv2)
	if bottom:
		mb.add_quad(_p(u0, v0, d0), _p(u1, v0, d0), _p(u1, v0, d1), _p(u0, v0, d1), Vector3.DOWN, c, z, z, z, z, uv2)
	if sides:
		mb.add_quad(_p(u0, v0, d0), _p(u0, v1, d0), _p(u0, v1, d1), _p(u0, v0, d1), -_t, c, z, z, z, z, uv2)
		mb.add_quad(_p(u1, v0, d0), _p(u1, v1, d0), _p(u1, v1, d1), _p(u1, v0, d1), _t, c, z, z, z, z, uv2)


## The four inner sides of an opening that goes from the wall (d = 0) back to -depth.
func _reveal(u0: float, v0: float, u1: float, v1: float, depth: float, c: Color, uv2: Vector2, d := 0.0) -> void:
	var z := Vector2.ZERO
	mb.add_quad(_p(u0, v0, d), _p(u0, v1, d), _p(u0, v1, -depth), _p(u0, v0, -depth), _t, c, z, z, z, z, uv2)
	mb.add_quad(_p(u1, v0, d), _p(u1, v1, d), _p(u1, v1, -depth), _p(u1, v0, -depth), -_t, c, z, z, z, z, uv2)
	mb.add_quad(_p(u0, v1, d), _p(u1, v1, d), _p(u1, v1, -depth), _p(u0, v1, -depth), Vector3.DOWN, c, z, z, z, z, uv2)
	mb.add_quad(_p(u0, v0, d), _p(u1, v0, d), _p(u1, v0, -depth), _p(u0, v0, -depth), Vector3.UP, c, z, z, z, z, uv2)


## Glass looking into a room of the given size. (ru, rv) is the lower left corner of the room on the wall.
func _pane(u0: float, v0: float, u1: float, v1: float, d: float, ru: float, rv: float, size: Vector2, kind: int, room: int) -> void:
	mb.add_quad(_p(u0, v0, d), _p(u1, v0, d), _p(u1, v1, d), _p(u0, v1, d), _n, Color(size.x * 0.1, size.y * 0.1, 0.0, _seed),
		Vector2(u0 - ru, v0 - rv), Vector2(u1 - ru, v0 - rv), Vector2(u1 - ru, v1 - rv), Vector2(u0 - ru, v1 - rv),
		Vector2(room * 4 + kind, P_GLASS))


func _tint(c: Color) -> Color:
	return Color(minf(c.r / 3.0, 1.0), minf(c.g / 3.0, 1.0), minf(c.b / 3.0, 1.0), _seed)


func _paint(c: Color) -> Color:
	return Color(c.r, c.g, c.b, _seed)


# --- Buildings ----------------------------------------------------------------------------------

func _building(bd: Dictionary, mn: Vector3, mx: Vector3, lot: Rect2) -> void:
	var style: float = bd["style"]
	var col: Color = bd["color"]
	_seed = bd["seed"]
	if style != City.S_OFFICE and style != City.S_APARTMENT:
		if not bd["collide"]:
			mn.y -= PARAPET      # rooftop machinery stands on the roof, behind the parapet
		if int(bd["roof"]) == 1:
			mb.add_box(mn, mx, col, style, -1.0, _seed, Color(-1.0, 0.0, 0.0), City.CURB_H)
			mb.add_gable(mn, mx, bd["rise"], bd["ridge_x"], col, bd["roof_color"], style, _seed, City.CURB_H)
		else:
			mb.add_box(mn, mx, col, style, City.S_ROOF if style != City.S_CONCRETE else style, _seed, bd["roof_color"], City.CURB_H)
		return
	var office := style == City.S_OFFICE
	var code := floorf(_seed * 255.0 + 0.5)
	# The same choice as in city_real.gdshader, for the walls it draws alone.
	var layer := (PLASTER if code < 90.0 else CONCRETE) if office else (BRICK_RED if code < 115.0 else (BRICK_BROWN if code < 200.0 else PLASTER))
	var lin := Color(pow(col.r, 2.2), pow(col.g, 2.2), pow(col.b, 2.2))
	var grey := (lin.r + lin.g + lin.b) / 3.0
	var wall := lin * 1.9 + Color(0.25, 0.25, 0.25) if office else Color(grey, grey, grey).lerp(lin, 0.5) * 2.3
	if layer <= BRICK_BROWN:
		wall = Color.WHITE.lerp(lin * 2.2, 0.35)
	var street := mn.y <= City.CURB_H + 0.01
	if not street:
		mn.y -= PARAPET      # it stands on the roof below, behind the parapet
	var height := mx.y - mn.y
	for side in 4:
		var gap := 0.0
		match side:
			0:
				_set_wall(Vector3(mx.x, mn.y, mn.z), Vector3.LEFT, Vector3.FORWARD, mx.x - mn.x)
				gap = mn.z - lot.position.y
			1:
				_set_wall(Vector3(mn.x, mn.y, mx.z), Vector3.RIGHT, Vector3.BACK, mx.x - mn.x)
				gap = lot.end.y - mx.z
			2:
				_set_wall(Vector3(mn.x, mn.y, mn.z), Vector3.BACK, Vector3.LEFT, mx.z - mn.z)
				gap = mn.x - lot.position.x
			3:
				_set_wall(Vector3(mx.x, mn.y, mx.z), Vector3.FORWARD, Vector3.RIGHT, mx.z - mn.z)
				gap = lot.end.x - mx.x
		if office:
			_office_wall(height, street, gap < 10.0, layer, wall, col)
		else:
			_apartment_wall(height, street, gap < 10.0, layer, wall, col)
	_roof(mn, mx, layer, wall, bd["roof_color"])


func _set_wall(a: Vector3, t: Vector3, n: Vector3, length: float) -> void:
	_a = a
	_t = t
	_n = n
	_len = length


## Windows drawn by the shader, for `rows` floors starting at height v. It tints `col` itself.
func _flat_rows(v: float, rows: int, floor_h: float, first: int, cells: int, style: float, spacing: Vector2, col: Color) -> void:
	if rows <= 0:
		return
	var top := v + rows * floor_h
	mb.add_quad(_p(0.0, v, 0.0), _p(_len, v, 0.0), _p(_len, top, 0.0), _p(0.0, top, 0.0), _n, col,
		Vector2(0.0, first * spacing.y), Vector2(cells * spacing.x, first * spacing.y),
		Vector2(cells * spacing.x, (first + rows) * spacing.y), Vector2(0.0, (first + rows) * spacing.y), Vector2(0.0, style))


func _roof(mn: Vector3, mx: Vector3, layer: int, wall: Color, roof_col: Color) -> void:
	var w := 0.35
	var y := mx.y - PARAPET
	var uv2 := Vector2(layer, P_SURFACE)
	var z := Vector2.ZERO
	var c := _tint(wall)
	var cap := _tint(Color(1.0, 0.97, 0.9))
	var cuv := Vector2(PLASTER, P_SURFACE)
	mb.add_quad(Vector3(mn.x, y, mn.z), Vector3(mx.x, y, mn.z), Vector3(mx.x, y, mx.z), Vector3(mn.x, y, mx.z), Vector3.UP,
		Color(roof_col.r, roof_col.g, roof_col.b, _seed), z, z, z, z, Vector2(0.0, City.S_ROOF))
	var i0 := mn + Vector3(w, 0.0, w)
	var i1 := mx - Vector3(w, 0.0, w)
	var h := mx.y
	mb.add_quad(Vector3(i0.x, y, i0.z), Vector3(i1.x, y, i0.z), Vector3(i1.x, h, i0.z), Vector3(i0.x, h, i0.z), Vector3.BACK, c, z, z, z, z, uv2)
	mb.add_quad(Vector3(i0.x, y, i1.z), Vector3(i1.x, y, i1.z), Vector3(i1.x, h, i1.z), Vector3(i0.x, h, i1.z), Vector3.FORWARD, c, z, z, z, z, uv2)
	mb.add_quad(Vector3(i0.x, y, i0.z), Vector3(i0.x, y, i1.z), Vector3(i0.x, h, i1.z), Vector3(i0.x, h, i0.z), Vector3.RIGHT, c, z, z, z, z, uv2)
	mb.add_quad(Vector3(i1.x, y, i0.z), Vector3(i1.x, y, i1.z), Vector3(i1.x, h, i1.z), Vector3(i1.x, h, i0.z), Vector3.LEFT, c, z, z, z, z, uv2)
	mb.add_quad(Vector3(mn.x, h, mn.z), Vector3(mx.x, h, mn.z), Vector3(i1.x, h, i0.z), Vector3(i0.x, h, i0.z), Vector3.UP, cap, z, z, z, z, cuv)
	mb.add_quad(Vector3(mn.x, h, mx.z), Vector3(mx.x, h, mx.z), Vector3(i1.x, h, i1.z), Vector3(i0.x, h, i1.z), Vector3.UP, cap, z, z, z, z, cuv)
	mb.add_quad(Vector3(mn.x, h, mn.z), Vector3(mn.x, h, mx.z), Vector3(i0.x, h, i1.z), Vector3(i0.x, h, i0.z), Vector3.UP, cap, z, z, z, z, cuv)
	mb.add_quad(Vector3(mx.x, h, mn.z), Vector3(mx.x, h, mx.z), Vector3(i1.x, h, i1.z), Vector3(i1.x, h, i0.z), Vector3.UP, cap, z, z, z, z, cuv)


# --- Brick and plaster apartment houses -----------------------------------------------------------

func _apartment_wall(height: float, street: bool, seen: bool, layer: int, wall: Color, col: Color) -> void:
	var spacing := Vector2(3.4, 3.1)
	var ground := 4.3 if street else PARAPET      # a tower hides behind the parapet below it
	var rows := maxi(roundi((height - ground - PARAPET) / spacing.y), 1)
	var fh := (height - ground - PARAPET) / rows
	var cells := maxi(roundi(_len / spacing.x), 1)
	var cw := _len / cells
	var uv2 := Vector2(layer, P_SURFACE)
	var c := _tint(wall)
	var stone := _tint(Color(1.25, 1.18, 1.05) if layer != PLASTER else wall.lerp(Color.WHITE, 0.4) * 1.1)
	var suv := Vector2(PLASTER, P_SURFACE)
	if not seen:
		_face(0.0, 0.0, _len, ground, 0.0, c, uv2)
		_flat_rows(ground, rows, fh, 1, cells, City.S_APARTMENT, spacing, _paint(col))
		_face(0.0, height - PARAPET, _len, height, 0.0, c, uv2)
		return
	if street:
		_shops(ground, cw, cells, stone, suv, 2 if cells % 2 == 0 else 3)
	else:
		_face(0.0, 0.0, _len, ground, 0.0, c, uv2)
	var detailed := clampi(floori((DETAIL_HEIGHT - _a.y - ground) / fh), 0, rows)
	var frame := _paint([Color(0.55, 0.53, 0.48), Color(0.05, 0.05, 0.055), Color(0.12, 0.1, 0.08)][int(_seed * 97.0) % 3])
	var ou0 := cw * 0.29
	var ou1 := cw * 0.71
	var ov0 := fh * 0.27
	var ov1 := fh * 0.83
	var below := ground
	for r in detailed:
		var y := ground + r * fh
		_face(0.0, below, _len, y + ov0, 0.0, c, uv2)
		below = y + ov1
		for k in cells + 1:
			_face(0.0 if k == 0 else (k - 1) * cw + ou1, y + ov0, _len if k == cells else k * cw + ou0, y + ov1, 0.0, c, uv2)
		for k in cells:
			_sash_window(k * cw + ou0, y + ov0, k * cw + ou1, y + ov1, k * cw, y, Vector2(cw, fh), frame, c, uv2, stone, suv, _a.y + y < 16.0)
	_face(0.0, below, _len, ground + detailed * fh, 0.0, c, uv2)
	_flat_rows(ground + detailed * fh, rows - detailed, fh, 1 + detailed, cells, City.S_APARTMENT, spacing, _paint(col))
	# Cornice.
	_face(0.0, height - PARAPET, _len, height, 0.0, c, uv2)
	if _a.y + height < 70.0:
		var e := 0.42
		_slab(-0.1, height - 1.25, _len + 0.1, height - 1.05, 0.0, 0.10, stone, suv)
		_slab(-0.24, height - 0.62, _len + 0.24, height - 0.36, 0.0, 0.24, stone, suv)
		_slab(-e, height - 0.36, _len + e, height + 0.02, 0.0, e, stone, suv)
		if _a.y + height < 34.0:
			var brackets := cells * 3
			for k in brackets:
				var u := (k + 0.5) * _len / brackets
				_slab(u - 0.08, height - 1.05, u + 0.08, height - 0.36, 0.0, 0.33, stone, suv, true, false, true)


func _sash_window(u0: float, v0: float, u1: float, v1: float, ru: float, rv: float, size: Vector2, frame: Color,
		wall: Color, wuv: Vector2, stone: Color, suv: Vector2, near: bool) -> void:
	var depth := 0.17
	_room += 1
	_reveal(u0, v0, u1, v1, depth, wall, wuv)
	_pane(u0, v0, u1, v1, -depth + 0.02, ru, rv, size, 0, _room)
	# Sill and lintel.
	_slab(u0 - 0.1, v0 - 0.13, u1 + 0.1, v0, 0.0, 0.09, stone, suv, near)
	_slab(u0 - 0.12, v1, u1 + 0.12, v1 + 0.22, 0.0, 0.035, stone, suv, near, false)
	var fuv := Vector2(0.5, P_METAL)
	var d := -depth + 0.055
	var w := 0.055
	_face(u0, v0, u0 + w, v1, d, frame, fuv)
	_face(u1 - w, v0, u1, v1, d, frame, fuv)
	_face(u0 + w, v1 - w, u1 - w, v1, d, frame, fuv)
	_face(u0 + w, v0, u1 - w, v0 + w, d, frame, fuv)
	var mid := (v0 + v1) * 0.5
	if near:
		_slab(u0 + w, mid - 0.03, u1 - w, mid + 0.03, -depth + 0.02, d + 0.01, frame, fuv, false)
	else:
		_face(u0 + w, mid - 0.03, u1 - w, mid + 0.03, d, frame, fuv)
	if rg.randf() < 0.1:
		# An air conditioner in the lower sash.
		var u := (u0 + u1) * 0.5
		var grey := _paint(Color(0.42, 0.41, 0.38))
		_slab(u - 0.3, v0 + 0.02, u + 0.3, v0 + 0.42, -0.1, 0.26, grey, Vector2(0.6, P_METAL))
		if near:
			for k in 5:
				_face(u - 0.26, v0 + 0.07 + k * 0.065, u + 0.26, v0 + 0.095 + k * 0.065, 0.263, _paint(Color(0.06, 0.06, 0.06)), Vector2(0.8, P_METAL))


# --- Office buildings --------------------------------------------------------------------------------

func _office_wall(height: float, street: bool, seen: bool, layer: int, wall: Color, col: Color) -> void:
	var spacing := Vector2(3.0, 3.8)
	var ground := 5.2 if street else PARAPET
	var rows := maxi(roundi((height - ground - PARAPET) / spacing.y), 1)
	var fh := (height - ground - PARAPET) / rows
	var cells := maxi(roundi(_len / spacing.x), 1)
	var cw := _len / cells
	var uv2 := Vector2(layer, P_SURFACE)
	var c := _tint(wall)
	if not seen:
		_face(0.0, 0.0, _len, ground, 0.0, c, uv2)
		_flat_rows(ground, rows, fh, 1, cells, City.S_OFFICE, spacing, _paint(col))
		_face(0.0, height - PARAPET, _len, height, 0.0, c, uv2)
		return
	if street:
		if int(_seed * 53.0) % 3 == 0:
			_shops(ground, cw, cells, c, uv2, 3)
		else:
			_lobby(ground, cw, cells, c, uv2)
	else:
		_face(0.0, 0.0, _len, ground, 0.0, c, uv2)
	var detailed := clampi(floori((DETAIL_HEIGHT - _a.y - ground) / fh), 0, rows)
	var ou0 := cw * 0.07
	var ou1 := cw * 0.93
	var ov0 := fh * 0.2
	var ov1 := fh * 0.93
	var metal := _paint(Color(0.05, 0.052, 0.055))
	var muv := Vector2(0.4, P_METAL)
	var below := ground
	var depth := 0.28
	for r in detailed:
		var y := ground + r * fh
		_face(0.0, below, _len, y + ov0, 0.0, c, uv2)
		below = y + ov1
		for k in cells + 1:
			_face(0.0 if k == 0 else (k - 1) * cw + ou1, y + ov0, _len if k == cells else k * cw + ou0, y + ov1, 0.0, c, uv2)
		for k in cells:
			var u0 := k * cw + ou0
			var u1 := k * cw + ou1
			_room += 1
			_reveal(u0, y + ov0, u1, y + ov1, depth, c, uv2)
			_pane(u0, y + ov0, u1, y + ov1, -depth + 0.02, k * cw, y, Vector2(cw, fh), 1, _room)
			var d := -depth + 0.07
			var m := (u0 + u1) * 0.5
			_face(u0, y + ov0, u0 + 0.05, y + ov1, d, metal, muv)
			_face(u1 - 0.05, y + ov0, u1, y + ov1, d, metal, muv)
			_face(m - 0.03, y + ov0, m + 0.03, y + ov1, d, metal, muv)
			_face(u0, y + ov0, u1, y + ov0 + 0.06, d, metal, muv)
			_face(u0, y + ov1 - 0.06, u1, y + ov1, d, metal, muv)
			_face(u0, y + ov0 + 0.75, u1, y + ov0 + 0.8, d, metal, muv)
	_face(0.0, below, _len, ground + detailed * fh, 0.0, c, uv2)
	_flat_rows(ground + detailed * fh, rows - detailed, fh, 1 + detailed, cells, City.S_OFFICE, spacing, _paint(col))
	_face(0.0, height - PARAPET, _len, height, 0.0, c, uv2)
	var top := ground + rows * fh
	if int(_seed * 31.0) % 2 == 0:
		# Upright fins from the ground floor to the roof.
		for k in cells + 1:
			var u := clampf(k * cw, 0.14, _len - 0.14)
			_slab(u - 0.14, ground, u + 0.14, top + PARAPET, 0.0, 0.26, c, uv2)
	else:
		for r in detailed + 1:
			var y := ground + r * fh
			_slab(-0.14, y - 0.16, _len + 0.14, y + 0.16, 0.0, 0.14, c, uv2)
	_slab(-0.16, height - 0.3, _len + 0.16, height + 0.02, 0.0, 0.16, c, uv2)


func _lobby(ground: float, cw: float, cells: int, c: Color, uv2: Vector2) -> void:
	var metal := _paint(Color(0.035, 0.036, 0.04))
	var muv := Vector2(0.35, P_METAL)
	var top := ground - 1.0
	var room := Vector2(minf(cw * 2.0, 9.5), top)
	var door := cells / 2
	_face(0.0, top, _len, ground, 0.0, c, uv2)
	var none := Vector2.ZERO
	mb.add_quad(_p(0.0, top, -0.5), _p(_len, top, -0.5), _p(_len, top, 0.0), _p(0.0, top, 0.0), Vector3.DOWN, c, none, none, none, none, uv2)
	_slab(-0.12, ground - 0.35, _len + 0.12, ground, 0.0, 0.12, c, uv2)
	for k in cells + 1:
		var u := clampf(k * cw, 0.3, _len - 0.3)
		if k % 2 == 0 or k == cells:
			_slab(u - 0.3, 0.0, u + 0.3, top, -0.5, 0.0, c, uv2, true, false, false)
	for k in cells:
		var u0 := k * cw
		if k % 2 == 0:
			_room += 1
		_pane(u0, 0.12, u0 + cw, top, -0.42, u0 - (k % 2) * cw, 0.0, room, 1, _room)
		_face(u0, 0.0, u0 + cw, 0.14, -0.38, metal, muv)
		_face(u0, 2.75, u0 + cw, 2.85, -0.38, metal, muv)
		for q in 2:
			_face(u0 + cw * 0.5 * q - 0.035, 0.0, u0 + cw * 0.5 * q + 0.035, top, -0.38, metal, muv)
		if k == door:
			# Pull handles, and a canopy above the way in.
			for s: float in [-0.12, 0.12]:
				var u: float = u0 + cw * 0.5 + s
				_slab(u - 0.02, 0.85, u + 0.02, 1.75, -0.38, -0.31, _paint(Color(0.5, 0.48, 0.45)), Vector2(0.25, P_METAL))
			_slab(u0 - 0.9, 3.15, u0 + cw + 0.9, 3.42, -0.4, 2.1, metal, muv)
			_face(u0 - 0.7, 3.143, u0 + cw + 0.7, 3.143, 0.0, metal, muv)
			var z := Vector2.ZERO
			mb.add_quad(_p(u0 - 0.6, 3.14, 0.1), _p(u0 + cw + 0.6, 3.14, 0.1), _p(u0 + cw + 0.6, 3.14, 1.9), _p(u0 - 0.6, 3.14, 1.9),
				Vector3.DOWN, _paint(Color(1.0, 0.9, 0.75)), z, z, z, z, Vector2(0.0, P_SIGN))


# --- Shop fronts -------------------------------------------------------------------------------------

## The ground floor: units of `per` window widths, each with its own colour, name and door.
func _shops(ground: float, cw: float, cells: int, stone: Color, suv: Vector2, per: int) -> void:
	var k := 0
	while k < cells:
		var w := per if cells - k >= per * 2 or cells - k == per else cells - k
		w = mini(w, 4)
		_shop(k * cw, (k + w) * cw, ground, cw, w, stone, suv)
		k += w
	_slab(-0.2, ground - 0.28, _len + 0.2, ground, 0.0, 0.2, stone, suv)
	_slab(-0.1, ground - 0.4, _len + 0.1, ground - 0.28, 0.0, 0.1, stone, suv)


func _shop(u0: float, u1: float, ground: float, cw: float, w: int, stone: Color, suv: Vector2) -> void:
	var pier := 0.28
	var a := u0 + pier
	var b := u1 - pier
	var glass_top := 2.95
	var band := 3.72
	var depth := 0.3
	var col := _paint(SHOP_COLORS[rg.randi_range(0, SHOP_COLORS.size() - 1)])
	var puv := Vector2(0.45, P_METAL)
	# Stone piers with a base and a cap.
	for u: float in [u0, b]:
		_face(u, 0.0, u + pier, ground - 0.28, 0.0, stone, suv)
	for u: float in [u0, u1]:
		var l := maxf(u - pier, 0.0)
		var r := minf(u + pier, _len)
		_slab(l, 0.0, r, 0.45, 0.0, 0.05, stone, suv, true, true, false)
		_slab(l, band + 0.02, r, band + 0.16, 0.0, 0.07, stone, suv)
	_face(a, band, b, ground - 0.28, 0.0, stone, suv)
	_reveal(a, 0.0, b, band, depth, stone, suv)
	# Name board.
	_slab(a, glass_top, b, band, -depth, 0.07, col, puv)
	_slab(a, band - 0.06, b, band, 0.07, 0.13, col, puv)
	_slab(a, glass_top, b, glass_top + 0.05, 0.07, 0.11, col, puv)
	var shop_name: String = SHOP_NAMES[_next_name % SHOP_NAMES.size()]
	_next_name += 7      # not a divisor: every name comes up before one returns
	var light := Color(0.93, 0.88, 0.74)
	signs.append({"text": shop_name, "width": b - a - 0.5, "color": light,
		"at": Transform3D(Basis(_t, Vector3.UP, _n), _p((a + b) * 0.5, (glass_top + band) * 0.5, 0.085))})
	# Windows and a recessed door.
	_room += 1
	var room := Vector2(minf(b - a, 9.9), 3.4)
	var door_cell := rg.randi_range(0, w - 1)
	var n := w
	var step := (b - a) / n
	for i in n:
		var l := a + i * step
		var r := l + step
		if i == door_cell:
			var dw := 1.05
			var dl := (l + r - dw) * 0.5
			var back := -1.05
			# Slanted panes lead to the door.
			_pane(dl, 0.12, dl + dw, 2.3, back, a, 0.0, room, 2, _room)
			_pane(dl, 2.38, dl + dw, glass_top, back, a, 0.0, room, 2, _room)
			_side_pane(l, dl, back, glass_top, room, col, puv, a)
			_side_pane(r, dl + dw, back, glass_top, room, col, puv, a)
			for q: Array in [[dl, dl + 0.07, 0.0, glass_top], [dl + dw - 0.07, dl + dw, 0.0, glass_top], [dl, dl + dw, 2.3, 2.38], [dl, dl + dw, 0.0, 0.24]]:
				_face(q[0], q[2], q[1], q[3], back + 0.03, col, puv)
			_slab(dl + dw - 0.2, 0.95, dl + dw - 0.16, 1.4, back + 0.03, back + 0.09, _paint(Color(0.55, 0.5, 0.4)), Vector2(0.25, P_METAL))
			var z := Vector2.ZERO
			mb.add_quad(_p(l, 0.02, -depth), _p(r, 0.02, -depth), _p(dl + dw, 0.02, back), _p(dl, 0.02, back), Vector3.UP,
				_tint(Color(1.2, 1.2, 1.2)), z, z, z, z, Vector2(PAVING, P_SURFACE))
			mb.add_quad(_p(l, glass_top, -depth), _p(r, glass_top, -depth), _p(dl + dw, glass_top, back), _p(dl, glass_top, back), Vector3.DOWN,
				_paint(Color(0.4, 0.38, 0.34)), z, z, z, z, Vector2(0.8, P_METAL))
		else:
			_slab(l, 0.0, r, 0.52, -depth, -depth + 0.1, col, puv, true, true, false)
			_slab(l + 0.12, 0.1, r - 0.12, 0.42, -depth + 0.1, -depth + 0.12, col, puv)
			_pane(l, 0.52, r, glass_top, -depth + 0.02, a, 0.0, room, 2, _room)
			for u: float in [l + 0.035, r - 0.035]:
				_slab(u - 0.035, 0.52, u + 0.035, glass_top, -depth, -depth + 0.08, col, puv, true, false, false)
			_slab(l, 2.42, r, 2.48, -depth, -depth + 0.07, col, puv, false)
	if rg.randf() < 0.55:
		_awning(a, b, glass_top - 0.02, 1.25, 0.62, rg.randf() < 0.5)


## A pane at an angle, from the shop window (u, front) to the door (door_u, back).
func _side_pane(u: float, door_u: float, back: float, top: float, room: Vector2, col: Color, puv: Vector2, ru: float) -> void:
	var front := -0.28
	var p0 := _p(u, 0.0, front)
	var p1 := _p(door_u, 0.0, back)
	var along := (p1 - p0).normalized()
	var n := along.cross(Vector3.UP)
	if n.dot(_n) < 0.0:
		n = -n
	var up := Vector3.UP
	var z := Vector2.ZERO
	mb.add_quad(p0, p1, p1 + up * 0.52, p0 + up * 0.52, n, col, z, z, z, z, puv)
	var a := absf(u - ru)
	var b := absf(door_u - ru)
	mb.add_quad(p0 + up * 0.52, p1 + up * 0.52, p1 + up * top, p0 + up * top, n, Color(room.x * 0.1, room.y * 0.1, 0.0, _seed),
		Vector2(a, 0.52), Vector2(b, 0.52), Vector2(b, top), Vector2(a, top), Vector2(_room * 4 + 2, P_GLASS))


func _awning(u0: float, u1: float, v: float, out: float, drop: float, striped: bool) -> void:
	var c := _paint(SHOP_COLORS[rg.randi_range(0, SHOP_COLORS.size() - 1)].lightened(0.12))
	var uv2 := Vector2(1.0 if striped else 0.0, P_CLOTH)
	var w := u1 - u0
	var a := _p(u0, v, 0.08)
	var b := _p(u1, v, 0.08)
	var e := _p(u1, v - drop, out)
	var d := _p(u0, v - drop, out)
	var n := (_n * drop + Vector3.UP * out).normalized()
	var low := Vector3(0.0, -0.22, 0.0)
	var ua := Vector2(0.0, 0.0)
	var ub := Vector2(w, 0.0)
	for s: float in [1.0, -1.0]:
		mb.add_quad(a, b, e, d, n * s, c, ua, ub, ub, ua, uv2)
		mb.add_quad(d, e, e + low, d + low, _n * s, c, ua, ub, ub, ua, uv2)
		mb.add_tri(a, d, _p(u0, v - drop, 0.08), -_t * s, c, ua, ua, ua, uv2)
		mb.add_tri(b, e, _p(u1, v - drop, 0.08), _t * s, c, ua, ua, ua, uv2)


# --- Sidewalk ------------------------------------------------------------------------------------------

## The paved block: rounded corners, a stone curb, a concrete gutter and tactile paving at the crossings.
func _sidewalk(o: Vector3) -> void:
	var e := City.ROAD_HALF
	var lo := e
	var hi := City.BLOCK - e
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
	var z := Vector2.ZERO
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
		mb.add_quad(_g(o, a, 0.0), _g(o, b, 0.0), _g(o, b, h - 0.02), _g(o, a, h - 0.02), out3, curb, z, z, z, z, cuv)
		# A small bevel catches the light along the edge.
		var ba := _inside(ring, i, -0.025)
		var bb := _inside(ring, (i + 1) % n, -0.025)
		mb.add_quad(_g(o, a, h - 0.02), _g(o, b, h - 0.02), _g(o, bb, h), _g(o, ba, h), (out3 + Vector3.UP).normalized(), curb, z, z, z, z, cuv)
		mb.add_quad(_g(o, ba, h), _g(o, bb, h), _g(o, ib, h), _g(o, ia, h), Vector3.UP, curb, z, z, z, z, cuv)
		mb.add_quad(_g(o, a, 0.012), _g(o, b, 0.012), _g(o, gb, 0.006), _g(o, ga, 0.006), Vector3.UP, gutter, z, z, z, z, cuv)
		mb.add_tri(_g(o, ia, h), _g(o, ib, h), _g(o, mid, h), Vector3.UP, pave, z, z, z, puv)
	# Tactile paving where the crosswalks land.
	var yellow := Color(0.60, 0.47, 0.13, 0.0)
	var y := h + 0.006
	for k in 4:
		var c: Vector2 = centers[k]
		var sx := 1.0 if k == 0 or k == 3 else -1.0
		var sz := 1.0 if k < 2 else -1.0
		var p := c + Vector2(sx * CURB_W, sz * 2.6)
		var q := c + Vector2(sx * (CURB_W + 0.7), sz * 4.1)
		_tile(o, p, q, y, yellow)
		p = c + Vector2(sx * 2.6, sz * CURB_W)
		q = c + Vector2(sx * 4.1, sz * (CURB_W + 0.7))
		_tile(o, p, q, y, yellow)


func _tile(o: Vector3, p: Vector2, q: Vector2, y: float, c: Color) -> void:
	var z := Vector2.ZERO
	mb.add_quad(_g(o, p, y), _g(o, Vector2(q.x, p.y), y), _g(o, q, y), _g(o, Vector2(p.x, q.y), y), Vector3.UP, c, z, z, z, z, Vector2(0.0, P_TACTILE))


static func _g(o: Vector3, p: Vector2, y: float) -> Vector3:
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
