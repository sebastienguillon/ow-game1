class_name CanalYard
extends RefCounted
## The Mustang's yard in Le Marginal. The layout follows the start of the chase in the owner's clip.
## Approximate location: the cobbled apron off rue Louis Girard in Aubervilliers, beside the canal.
## Everything fits in one chunk. Its existing paving rises 25 cm from the flats to the far end.

const KEY := Vector2i(12, -27)
const NUMBER := (KEY.y + 500) * 1000 + KEY.x + 500     # number_of in bake.py
const PARK := Vector3(2430.0, 15.24, -5383.0)         # nose west, driver's door to the south
const LAMP := Vector3(2431.3, 19.47, -5388.1)         # under the shade over the garage
const BASE := 15.2
const RED := Color(0.119, 0.033, 0.032)
const DARK := Color(0.045, 0.030, 0.028)
const IRON := Color(0.095, 0.099, 0.102)
const GLASS := Color(0.049, 0.066, 0.076)
const WHITE := Color(0.59, 0.56, 0.50)
const STONE := Color(0.72, 0.69, 0.64)
const RUST := Color(0.175, 0.061, 0.032)
const BRICK := Color(0.87, 0.69, 0.60)
const ROOF := Color(0.39, 0.41, 0.43)

var _mesh := MeshBuilder.new()
var _solid := MeshBuilder.new()
var _offset := Vector3(0, BASE, 0)
var _far := false


## The same three silhouettes in the far sheet, with the same chunk mask as the warehouses around them.
func build(d: Dictionary, distant := false) -> void:
	_far = distant
	if _far:
		_offset += Vector3(KEY.x, 0, KEY.y) * City.CHUNK - d["origin"][0]
	else:
		_apron(d)
	_flats(d)
	_workshop()
	_dock()
	_mesh.add_to_chunk(d)
	if _far:
		var of := PackedFloat32Array()
		of.resize(_mesh.size())
		of.fill(NUMBER)
		d["of"].append_array(of)
	else:
		_solid.add_to_hits(d["hit"])


## Darken the worn cobbles around the garage without covering the sloping ground with a second floor.
func _apron(d: Dictionary) -> void:
	var points: PackedVector3Array = d["v"]
	var kinds: PackedVector2Array = d["u"]
	var colours: PackedColorArray = d["c"]
	for i in points.size():
		if kinds[i].x != ParisLook.COBBLES:
			continue
		var p := points[i]
		var wear := 1.0 - smoothstep(4.0, 16.0, Vector2(p.x - 30.0, p.z - 16.0).length())
		colours[i] *= 1.0 - wear * 0.57


## Local metres east, south, then up. Surface tints are stored at a third strength in the Paris shader.
func _box(x: float, z: float, w: float, depth: float, bottom: float, top: float, tint: Color, layer := -1, solid := false) -> void:
	var lo := _offset + Vector3(x, bottom, z)
	var hi := _offset + Vector3(x + w, top, z + depth)
	var style := ParisDetail.SURFACE if layer >= 0 else ParisDetail.PAINTED
	_mesh.add_box(lo, hi, tint / 3.0 if layer >= 0 else tint, style, style, 0.0, Color(-1, 0, 0), 0.0, float(layer) if layer >= 0 else 0.72)
	if solid and not _far:
		_solid.add_box(lo, hi, Color.WHITE, 0, 0)


## A board or iron bar across a door, a sloping handrail or a roof brace.
func _bar(a: Vector3, b: Vector3, width: float, tint: Color) -> void:
	var axis := (b - a).normalized()
	var side := axis.cross(Vector3.UP if absf(axis.z) > 0.9 else Vector3.BACK).normalized()
	var up := side.cross(axis)
	var corners := [side + up, up - side, -side - up, side - up]
	for i in 4:
		var p: Vector3 = _offset + corners[i] * (width * 0.5)
		var q: Vector3 = _offset + corners[(i + 1) % 4] * (width * 0.5)
		_mesh.add_quad(p + a, q + a, q + b, p + b, (p + q - 2.0 * _offset).normalized(), tint,
			Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2(0.72, ParisDetail.PAINTED))


## Roof sheets, the underside of the loading canopy and the inclined boards up to the sliding door.
func _slope(x: float, width: float, z0: float, y0: float, z1: float, y1: float, tint: Color, layer: int, solid := false) -> void:
	var a := _offset + Vector3(x, y0, z0)
	var b := _offset + Vector3(x, y1, z1)
	var along := Vector3.RIGHT * width
	var n := Vector3(0, z1 - z0, y0 - y1).normalized()
	_mesh.add_quad(a, a + along, b + along, b, n, tint / 3.0, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2(layer, ParisDetail.SURFACE))
	if solid and not _far:
		_solid.add_quad(a, a + along, b + along, b, n, Color.WHITE)


## Use the normal window shader, including its lights at night. The darker ground floor has a separate entrance.
func _flats(d: Dictionary) -> void:
	var home: int = d["homes"].size() / ParisFacades.HOME
	d["homes"].append_array(PackedFloat32Array([_offset.y, _offset.y + 11.6, 2.9, 3, 2.9, ParisFacades.MODERN, 87, 0, 0.98, 0.96, 0.89, 0]))
	var plan := [Vector2(0.5, 4), Vector2(0.5, 34), Vector2(7.7, 34), Vector2(7.7, 4)]
	for i in 4:
		var a: Vector2 = plan[i]
		var b: Vector2 = plan[(i + 1) % 4]
		d["walls"].append_array(PackedFloat32Array([a.x + _offset.x, _offset.y, a.y + _offset.z,
			b.x + _offset.x, _offset.y, b.y + _offset.z, 0, home]))
		if _far:
			d["wall_of"].append(NUMBER)
	_box(0.35, 3.85, 7.5, 30.3, 11.56, 11.84, STONE, ParisLook.CONCRETE, true)
	if _far:
		return
	_box(7.69, 4, 0.08, 30, -0.45, 2.85, Color(0.43, 0.42, 0.40), ParisLook.CONCRETE)
	_box(7.68, 4, 0.15, 30, 2.81, 2.93, STONE, ParisLook.CONCRETE)
	for j in 10:
		var z := 5.5 + 3.0 * j
		if j != 3:
			_box(7.76, z - 0.77, 0.05, 1.54, 0.77, 2.19, WHITE)
			_box(7.81, z - 0.71, 0.025, 1.42, 0.83, 2.13, GLASS * (0.58 + 0.17 * (j % 4)))
			_box(7.83, z - 0.03, 0.035, 0.06, 0.83, 2.13, WHITE)
			_box(7.77, z - 0.84, 0.22, 1.68, 0.70, 0.78, STONE, ParisLook.CONCRETE)
	for z: float in [10.0, 19.0, 31.0]:
		_box(7.77, z, 0.11, 0.11, -0.22, 11.61, IRON)
	_box(7.77, 13.21, 0.08, 2.58, -0.24, 2.31, IRON)
	for z: float in [13.32, 14.54]:
		_box(7.85, z, 0.03, 1.12, 0.33, 2.16, DARK)
		_box(7.88, z + 0.08, 0.05, 0.05, 0.84, 1.18, WHITE)
	_box(7.68, 12.85, 1.55, 3.3, 2.31, 2.47, IRON, -1, true)
	_slope(7.7, 1.53, 16.15, 2.31, 12.85, 2.31, STONE, ParisLook.CONCRETE)
	for z: float in [13.0, 16.0]:
		_bar(Vector3(7.8, 1.56, z), Vector3(9.0, 2.31, z), 0.07, IRON)
	_box(7.76, 17.7, 1.36, 11.2, -0.28, 0.28, STONE, ParisLook.CONCRETE, true)
	_box(7.83, 17.8, 1.18, 11.0, 0.28, 0.31, Color(0.26, 0.32, 0.16), ParisLook.GRASS)
	for i in 8:
		d["things"].append_array(PackedFloat32Array([ParisDetail.PLANTS + 1, 8.45, BASE + 0.29, 18.35 + i * 1.37,
			i * 2.3, i % 3, 1.0 + 0.26 * (i % 3), 0]))


## The clerestory lights and the barred windows of the workshop, seen from the yard and from the street.
func _lights(x: float, z: float, w: float, y: float, h: float, bars: int, frame: Color, back := false) -> void:
	_box(x, z - 0.025, w, 0.05, y, y + h, frame)
	_box(x + 0.055, z - 0.04, w - 0.11, 0.08, y + 0.06, y + h - 0.06, GLASS * 0.62)
	# A few dirty or replaced panes in the industrial glazing.
	for i in range(int(x * 3) % 3, bars, 3):
		_box(x + w * i / bars + 0.055, z - 0.05, w / bars - 0.11, 0.10, y + 0.06, y + h - 0.06, GLASS * (0.35 if i % 2 else 1.24))
	for i in range(1, bars):
		_box(x + w * i / bars - 0.02, z - 0.06, 0.04, 0.12, y, y + h, frame)
	_box(x - 0.04, z - (0.18 if back else 0.03), w + 0.08, 0.21, y - 0.08, y, STONE, ParisLook.CONCRETE)


## The workshop faces south. One pair of doors is open, with room to walk inside.
func _workshop() -> void:
	_box(16, 1, 26, 4.0, -0.4, 5.95, BRICK, ParisLook.BRICK, true)
	_box(16, 5, 13.1, 6, -0.4, 5.95, BRICK, ParisLook.BRICK, true)
	_box(33.5, 5, 8.5, 6, -0.4, 5.95, BRICK, ParisLook.BRICK, true)
	_box(29.1, 5, 4.4, 6, 3.35, 5.95, BRICK, ParisLook.BRICK, true)
	_slope(15.8, 26.4, 0.7, 5.92, 6, 7.25, ROOF, ParisLook.ZINC, true)
	_slope(15.8, 26.4, 6, 7.25, 11.3, 5.92, ROOF, ParisLook.ZINC, true)
	for x: float in [16.0, 42.0]:
		var n := Vector3.LEFT if x == 16.0 else Vector3.RIGHT
		var a := _offset + Vector3(x, 5.93, 1)
		var b := _offset + Vector3(x, 7.25, 6)
		var c := _offset + Vector3(x, 5.93, 11)
		_mesh.add_tri(a, b, c, n, BRICK / 3.0, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2(ParisLook.BRICK, 0))
		if not _far:
			_solid.add_tri(a, b, c, n, Color.WHITE)
	if _far:
		return
	# Painted masonry and a lintel above the garage. Close the soffit as seen from inside.
	_slope(29.1, 4.4, 11, 3.35, 5, 3.35, STONE, ParisLook.CONCRETE)
	_box(29.1, 4.99, 4.4, 0.03, -0.3, 3.35, Color(0.19, 0.17, 0.15), ParisLook.BRICK)
	var lamp := LAMP - Vector3(KEY.x, 0, KEY.y) * City.CHUNK
	_box(lamp.x - 0.04, 11, 0.08, 0.95, 4.55, 4.63, IRON)
	_box(lamp.x - 0.31, lamp.z - 0.20, 0.62, 0.40, 4.46, 4.55, DARK)
	_mesh.add_box(lamp + Vector3(-0.25, 0.07, -0.16), lamp + Vector3(0.25, 0.19, 0.16), WHITE, 11, -1)
	# Workbench, tools on a board and a stack of timber cases just inside the bay.
	_box(29.15, 5.05, 4.3, 0.68, 0.0, 0.92, IRON, -1, true)
	_box(29.14, 5.03, 4.32, 0.78, 0.9, 1.01, Color(0.25, 0.15, 0.08))
	_box(29.5, 5.04, 2.65, 0.1, 1.28, 2.45, RUST)
	for j in 8:
		var x := 29.7 + j * 0.31
		_box(x, 5.15, 0.05, 0.04, 1.53 + (j % 3) * 0.11, 2.17, IRON)
		_box(x - 0.07, 5.15, 0.19, 0.05, 2.17, 2.26, ROOF)
	_cases(32.36, 7.25, 0.06, 3)
	_box(23.7, 11, 5.4, 0.025, -0.24, 4.22, Color(0.69, 0.42, 0.44), ParisLook.BRICK)
	_box(33.5, 11, 8.5, 0.025, -0.24, 4.22, Color(0.69, 0.42, 0.44), ParisLook.BRICK)
	for z: float in [0.8, 11.19]:
		_box(15.8, z, 26.4, 0.10, 5.82, 5.97, IRON)
	for x: float in [16.1, 23.45, 41.8]:
		_box(x, 11.04, 0.12, 0.15, -0.24, 5.86, IRON)
		for y in [0.42, 2.3, 4.21]:
			_box(x - 0.04, 11.0, 0.2, 0.21, y, y + 0.045, DARK)
	for i in 5:
		_lights(16.8 + i * 5, 0.97, 3.9, 1.06, 2.02, 7, IRON, true)
		_lights(17.1 + i * 5, 11.035, 2.9 if i != 1 else 1.26, 4.53, 0.91, 3, DARK)
	# The white-framed office at the corner, with its outside steps and cream handrail.
	_box(16.02, 11, 0.18, 0.1, -0.35, 5.86, WHITE)
	_box(16.02, 11, 3.72, 0.1, 0.0, 0.52, WHITE)
	_box(16.02, 11, 3.72, 0.1, 3.05, 3.25, WHITE)
	_lights(16.32, 11.02, 2.1, 0.96, 1.80, 9, WHITE)
	_box(18.63, 11.01, 1.04, 0.09, 0.5, 2.93, DARK)
	_box(18.72, 11.11, 0.88, 0.04, 0.57, 2.83, RED)
	for i in 4:
		_box(17.36 + 0.32 * i, 11.0, 0.32 if i < 3 else 1.35, 1.18, -0.25, 0.09 + i * 0.16, STONE, ParisLook.CONCRETE, true)
	for i in 4:
		_box(17.47 + i * 0.32, 12.11, 0.04, 0.04, 0.09 + i * 0.16, 1.03 + i * 0.16, WHITE)
	_bar(Vector3(17.4, 1.0, 12.13), Vector3(18.48, 1.54, 12.13), 0.06, WHITE)
	_box(18.47, 12.10, 1.42, 0.06, 1.51, 1.57, WHITE)
	_box(19.84, 12.11, 0.04, 0.04, 0.56, 1.54, WHITE)
	# Rusty double slider and three weathered planks on the approach.
	_box(20.12, 11.02, 3.13, 0.08, 0.32, 3.57, DARK)
	for x: float in [20.17, 21.70]:
		_box(x, 11.1, 1.49, 0.06, 0.35, 3.52, RUST)
	_box(20.02, 11.16, 3.32, 0.12, 3.51, 3.63, IRON)
	_box(21.79, 11.16, 0.09, 0.1, 1.24, 1.39, DARK)
	_slope(20.22, 2.89, 11.0, 0.37, 13.15, -0.04, ROOF, ParisLook.CONCRETE, true)
	for x: float in [20.24, 21.2, 22.16]:
		_slope(x, 0.93, 11.0, 0.39, 13.15, -0.02, Color(0.43, 0.34, 0.25), ParisLook.CONCRETE)
	for x: float in [20.23, 23.03]:
		_box(x, 11.04, 0.08, 1.08, -0.14, 0.18, DARK, -1, true)
		_box(x, 11.04, 0.08, 0.55, 0.18, 0.28, DARK)
	# Framed pairs of doors, fanlights and the two open leaves folded back against the brick.
	for x: float in [24.25, 35.15, 38.55]:
		_box(x, 11.04, 3.14, 0.08, -0.25, 3.37, DARK)
		for i in 2:
			_leaf(x + 0.03 + 1.55 * i, 1.52, i == 1)
		_lights(x, 11.09, 3.14, 3.43, 0.66, 8, RED)
	_lights(29.06, 11.04, 4.48, 3.43, 0.66, 10, RED)
	_leaf(27.58, 1.50, true)
	_leaf(33.52, 1.50, false)


func _leaf(x: float, w: float, reverse: bool) -> void:
	_box(x, 11.12, w, 0.08, -0.05, 3.31, RED)
	_box(x + 0.09, 11.19, w - 0.18, 0.025, 0.18, 3.16, Color(0.097, 0.028, 0.029))
	_bar(Vector3(x + 0.10, 3.12 if reverse else 0.21, 11.22), Vector3(x + w - 0.1, 0.21 if reverse else 3.12, 11.22), 0.075, RED)
	for y: float in [0.33, 2.82]:
		_box(x + (w - 0.19 if reverse else 0.0), 11.2, 0.19, 0.05, y, y + 0.08, IRON)
	_box(x + (0.08 if reverse else w - 0.17), 11.22, 0.09, 0.07, 1.08, 1.27, DARK)


func _cases(x: float, z: float, foot: float, count: int) -> void:
	for i in count:
		var y := foot + 0.62 * i
		_box(x, z, 1.04, 0.86, y, y + 0.61, Color(0.25, 0.14, 0.066), -1, true)
		for u: float in [x + 0.1, x + 0.85]:
			_box(u, z - 0.02, 0.08, 0.90, y, y + 0.62, Color(0.37, 0.24, 0.115))


## Across the yard, a raised concrete loading dock under a shallow awning.
func _dock() -> void:
	_box(16.5, 26, 24, 10, -0.4, 5.05, STONE, ParisLook.PLASTER, true)
	_box(16.3, 25.8, 24.4, 10.4, 5.04, 5.24, ROOF, ParisLook.ZINC)
	if _far:
		return
	_cases(17.1, 24.55, 0.89, 2)
	_cases(18.26, 24.47, 0.89, 1)
	_cases(34.7, 24.42, 0.89, 3)
	_box(16.5, 23.7, 24, 2.3, -0.4, 0.81, STONE, ParisLook.CONCRETE, true)
	_box(16.49, 23.65, 24.02, 2.35, 0.77, 0.89, Color(0.5, 0.48, 0.45), ParisLook.CONCRETE)
	_slope(16.25, 24.5, 23.18, 3.74, 26, 4.22, STONE, ParisLook.CONCRETE, true)
	_slope(16.25, 24.5, 26, 4.16, 23.18, 3.68, STONE, ParisLook.CONCRETE, true)
	_box(16.25, 23.15, 24.5, 0.08, 3.63, 3.76, ROOF, ParisLook.ZINC)
	for i in 6:
		var x := 16.5 + 4.0 * i
		_box(x + 0.24, 25.89, 3.52, 0.11, 0.88, 3.6, DARK)
		for j in 2:
			var u := x + 0.31 + 1.71 * j
			_box(u, 25.82, 1.67, 0.09, 0.92, 3.53, Color(0.135, 0.103, 0.079))
			_bar(Vector3(u, 1.0, 25.78), Vector3(u + 1.67, 3.4, 25.78), 0.095, IRON)
		_box(x + 0.08, 23.43, 0.10, 2.57, 3.52, 3.68, IRON)
		_box(x + 0.08, 25.83, 0.10, 0.15, 0.89, 3.64, IRON)
		_bar(Vector3(x + 0.13, 2.68, 25.85), Vector3(x + 0.13, 3.57, 24.61), 0.08, IRON)
		_box(x + 0.84, 23.59, 0.36, 0.12, 0.31, 0.79, DARK)
		_lights(x + 0.55, 36.02, 2.9, 2.68, 1.14, 5, IRON)
	for i in 7:
		_box(39.22, 21.48 + 0.32 * i, 1.26, 0.32, -0.12, 0.17 + 0.12 * i, STONE, ParisLook.CONCRETE, true)
