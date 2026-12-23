class_name WallBuilder
extends RefCounted
## Base of the classes that model realistic buildings: draws parts on the wall set by
## _set_wall(), in meters from its lower left corner. Read by city_real.gdshader.
##
## Runs on worker threads: one instance per block, no shared state.

# Styles added to City.S_* (UV2.y). UV2.x is the layer, the roughness or the room number.
const P_SURFACE := 20.0     ## Photographed surface; UV2.x = layer, COLOR = linear tint / 3.
const P_GLASS := 21.0       ## Window pane with a room behind it.
const P_METAL := 22.0       ## Painted parts; UV2.x = roughness.
const P_CLOTH := 23.0       ## Awnings; UV2.x = 1 for stripes.
const P_SIGN := 24.0        ## Lit at night.
const P_TACTILE := 25.0     ## Bumpy paving at crossings.
const P_NAME := 26.0        ## Lettering from the sign sheet, see SignNames.

## The layers of the surface textures: the files of Realistic.SURFACES, in this order.
enum { BRICK_RED, BRICK_BROWN, PLASTER, CONCRETE, PAVING, GRAVEL, ASPHALT, SIDING, SHINGLES, STEEL, GRASS }
const TILE_SIZES := [1.0, 1.5, 2.0, 2.71, 1.8, 2.1, 4.04, 2.0, 2.4, 2.0, 1.6]   ## Real size of each texture (m).

const NONE := Vector2.ZERO

var mb: MeshBuilder
var rg: RandomNumberGenerator
# The wall being built: lower left corner seen from outside, direction to the right, outward normal.
var _a := Vector3.ZERO
var _t := Vector3.ZERO
var _n := Vector3.ZERO
var _len := 0.0
var _seed := 0.0
var _room := 1


func _init(builder: MeshBuilder, random: RandomNumberGenerator) -> void:
	mb = builder
	rg = random


func _set_wall(a: Vector3, t: Vector3, n: Vector3, length: float) -> void:
	_a = a
	_t = t
	_n = n
	_len = length


## Stands before one side of a box: 0 north, 1 south, 2 west, 3 east.
func _set_side(side: int, mn: Vector3, mx: Vector3) -> void:
	match side:
		0:
			_set_wall(Vector3(mx.x, mn.y, mn.z), Vector3.LEFT, Vector3.FORWARD, mx.x - mn.x)
		1:
			_set_wall(Vector3(mn.x, mn.y, mx.z), Vector3.RIGHT, Vector3.BACK, mx.x - mn.x)
		2:
			_set_wall(Vector3(mn.x, mn.y, mn.z), Vector3.BACK, Vector3.LEFT, mx.z - mn.z)
		3:
			_set_wall(Vector3(mx.x, mn.y, mx.z), Vector3.FORWARD, Vector3.RIGHT, mx.z - mn.z)


## Distance from a side of the box to the edge of the lot.
static func _gap(side: int, mn: Vector3, mx: Vector3, lot: Rect2) -> float:
	match side:
		0:
			return mn.z - lot.position.y
		1:
			return lot.end.y - mx.z
		2:
			return mn.x - lot.position.x
	return lot.end.x - mx.x


# --- Drawing on the current wall: u to the right, v up, d outward -------------------------------

func _p(u: float, v: float, d: float) -> Vector3:
	return _a + _t * u + _n * d + Vector3(0.0, v, 0.0)


func _face(u0: float, v0: float, u1: float, v1: float, d: float, c: Color, uv2: Vector2) -> void:
	if u1 - u0 > 0.001 and v1 - v0 > 0.001:
		mb.add_quad(_p(u0, v0, d), _p(u1, v0, d), _p(u1, v1, d), _p(u0, v1, d), _n, c, NONE, NONE, NONE, NONE, uv2)


## A level face at height v, seen from above (or from below).
func _level(u0: float, u1: float, v: float, d0: float, d1: float, c: Color, uv2: Vector2, up := true) -> void:
	mb.add_quad(_p(u0, v, d0), _p(u1, v, d0), _p(u1, v, d1), _p(u0, v, d1), Vector3.UP if up else Vector3.DOWN, c, NONE, NONE, NONE, NONE, uv2)


## A block standing out of the wall from depth d0 to d1. `sides` also draws its ends.
func _slab(u0: float, v0: float, u1: float, v1: float, d0: float, d1: float, c: Color, uv2: Vector2,
		sides := true, top := true, bottom := true) -> void:
	_face(u0, v0, u1, v1, d1, c, uv2)
	if top:
		_level(u0, u1, v1, d0, d1, c, uv2)
	if bottom:
		_level(u0, u1, v0, d0, d1, c, uv2, false)
	if sides:
		mb.add_quad(_p(u0, v0, d0), _p(u0, v1, d0), _p(u0, v1, d1), _p(u0, v0, d1), -_t, c, NONE, NONE, NONE, NONE, uv2)
		mb.add_quad(_p(u1, v0, d0), _p(u1, v1, d0), _p(u1, v1, d1), _p(u1, v0, d1), _t, c, NONE, NONE, NONE, NONE, uv2)


## The four inner sides of an opening that goes from the wall (d = 0) back to -depth.
func _reveal(u0: float, v0: float, u1: float, v1: float, depth: float, c: Color, uv2: Vector2, d := 0.0) -> void:
	mb.add_quad(_p(u0, v0, d), _p(u0, v1, d), _p(u0, v1, -depth), _p(u0, v0, -depth), _t, c, NONE, NONE, NONE, NONE, uv2)
	mb.add_quad(_p(u1, v0, d), _p(u1, v1, d), _p(u1, v1, -depth), _p(u1, v0, -depth), -_t, c, NONE, NONE, NONE, NONE, uv2)
	_level(u0, u1, v1, d, -depth, c, uv2, false)
	_level(u0, u1, v0, d, -depth, c, uv2)


## Glass looking into a room of the given size. (ru, rv) is the lower left corner of the room on the wall.
func _pane(u0: float, v0: float, u1: float, v1: float, d: float, ru: float, rv: float, size: Vector2, kind: int, room: int) -> void:
	mb.add_quad(_p(u0, v0, d), _p(u1, v0, d), _p(u1, v1, d), _p(u0, v1, d), _n, Color(size.x * 0.1, size.y * 0.1, 0.0, _seed),
		Vector2(u0 - ru, v0 - rv), Vector2(u1 - ru, v0 - rv), Vector2(u1 - ru, v1 - rv), Vector2(u0 - ru, v1 - rv),
		Vector2(room * 4 + kind, P_GLASS))


## A plain box anywhere, with one finish on all sides but the bottom.
func _box(mn: Vector3, mx: Vector3, c: Color, uv2: Vector2) -> void:
	for side in 4:
		_set_side(side, mn, mx)
		_face(0.0, 0.0, _len, mx.y - mn.y, 0.0, c, uv2)
	mb.add_quad(Vector3(mn.x, mx.y, mn.z), Vector3(mx.x, mx.y, mn.z), Vector3(mx.x, mx.y, mx.z), Vector3(mn.x, mx.y, mx.z),
		Vector3.UP, c, NONE, NONE, NONE, NONE, uv2)


## Color of a P_SURFACE part, from a linear tint (1 = as photographed).
func _tint(c: Color) -> Color:
	return tint_of(c, _seed)


static func tint_of(c: Color, seed_ := 0.0) -> Color:
	return Color(minf(c.r / 3.0, 1.0), minf(c.g / 3.0, 1.0), minf(c.b / 3.0, 1.0), seed_)


func _paint(c: Color) -> Color:
	return Color(c.r, c.g, c.b, _seed)


static func _linear(c: Color) -> Color:
	return Color(pow(c.r, 2.2), pow(c.g, 2.2), pow(c.b, 2.2))
