class_name MeshBuilder
extends RefCounted
## Collects triangles for one mesh surface: positions, normals, vertex colors and two UV sets.
##
## Godot treats clockwise triangles as front faces. add_tri() and add_quad() choose
## the winding from the normal you pass, so callers only describe geometry.

## Stretch the window grid of a wall so that it holds a whole number of windows (Realistic).
static var fit_windows := false

var verts := PackedVector3Array()
var normals := PackedVector3Array()
var colors := PackedColorArray()
var uvs := PackedVector2Array()
var uv2s := PackedVector2Array()
var indices := PackedInt32Array()

## Width of a window cell for the wall styles City.S_OFFICE to S_HOUSE, as in the city shaders.
const WINDOW_WIDTHS := [3.0, 3.4, 6.0, 3.6]


func is_empty() -> bool:
	return verts.is_empty()


func _push(p: Vector3, n: Vector3, c: Color, uv: Vector2, uv2: Vector2) -> void:
	verts.append(p)
	normals.append(n)
	colors.append(c)
	uvs.append(uv)
	uv2s.append(uv2)


func add_tri(a: Vector3, b: Vector3, c: Vector3, n: Vector3, col: Color,
		uva := Vector2.ZERO, uvb := Vector2.ZERO, uvc := Vector2.ZERO, uv2 := Vector2.ZERO) -> void:
	var i := verts.size()
	_push(a, n, col, uva, uv2)
	_push(b, n, col, uvb, uv2)
	_push(c, n, col, uvc, uv2)
	if (b - a).cross(c - a).dot(n) < 0.0:
		indices.append(i); indices.append(i + 1); indices.append(i + 2)
	else:
		indices.append(i); indices.append(i + 2); indices.append(i + 1)


## A quad; a, b, c, d go around its perimeter.
func add_quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3, col: Color,
		uva := Vector2.ZERO, uvb := Vector2.ZERO, uvc := Vector2.ZERO, uvd := Vector2.ZERO,
		uv2 := Vector2.ZERO) -> void:
	var i := verts.size()
	_push(a, n, col, uva, uv2)
	_push(b, n, col, uvb, uv2)
	_push(c, n, col, uvc, uv2)
	_push(d, n, col, uvd, uv2)
	if (b - a).cross(c - a).dot(n) < 0.0:
		indices.append(i); indices.append(i + 1); indices.append(i + 2)
		indices.append(i); indices.append(i + 2); indices.append(i + 3)
	else:
		indices.append(i); indices.append(i + 2); indices.append(i + 1)
		indices.append(i); indices.append(i + 3); indices.append(i + 2)


## An axis-aligned box. Wall UVs are in meters (u along the wall, v = height above v0)
## so a shader can draw windows; UV2.y carries the style. A negative style skips
## those faces. COLOR.a carries `seed_value`.
func add_box(mn: Vector3, mx: Vector3, col: Color, wall_style: float, top_style: float,
		seed_value := 0.0, top_col := Color(-1.0, 0.0, 0.0), v0 := 0.0, layer := 0.0) -> void:
	var c := Color(col.r, col.g, col.b, seed_value)
	var tc := c if top_col.r < 0.0 else Color(top_col.r, top_col.g, top_col.b, seed_value)
	var w2 := Vector2(layer, wall_style)
	if wall_style >= 0.0:
		_wall(Vector3(mx.x, mn.y, mn.z), Vector3(mn.x, mn.y, mn.z), mx.y, Vector3.FORWARD, c, w2, v0)
		_wall(Vector3(mn.x, mn.y, mx.z), Vector3(mx.x, mn.y, mx.z), mx.y, Vector3.BACK, c, w2, v0)
		_wall(Vector3(mn.x, mn.y, mn.z), Vector3(mn.x, mn.y, mx.z), mx.y, Vector3.LEFT, c, w2, v0)
		_wall(Vector3(mx.x, mn.y, mx.z), Vector3(mx.x, mn.y, mn.z), mx.y, Vector3.RIGHT, c, w2, v0)
	if top_style >= 0.0:
		add_quad(Vector3(mn.x, mx.y, mn.z), Vector3(mx.x, mx.y, mn.z), Vector3(mx.x, mx.y, mx.z),
			Vector3(mn.x, mx.y, mx.z), Vector3.UP, tc,
			Vector2(mn.x, mn.z), Vector2(mx.x, mn.z), Vector2(mx.x, mx.z), Vector2(mn.x, mx.z),
			Vector2(layer, top_style))


func _wall(a: Vector3, b: Vector3, top: float, n: Vector3, c: Color, uv2: Vector2, v0: float) -> void:
	var length := Vector2(b.x - a.x, b.z - a.z).length()
	if fit_windows and uv2.y < WINDOW_WIDTHS.size():
		var w: float = WINDOW_WIDTHS[int(uv2.y)]
		length = maxf(roundf(length / w), 1.0) * w
	add_quad(a, b, Vector3(b.x, top, b.z), Vector3(a.x, top, a.z), n, c,
		Vector2(0.0, a.y - v0), Vector2(length, b.y - v0), Vector2(length, top - v0), Vector2(0.0, top - v0), uv2)


## A gable roof on top of the box mn..mx, `rise` meters high. The ridge runs
## along X when ridge_x is true. Slopes overhang the walls a little.
func add_gable(mn: Vector3, mx: Vector3, rise: float, ridge_x: bool, wall_col: Color, roof_col: Color,
		wall_style: float, seed_value: float, v0: float) -> void:
	var wc := Color(wall_col.r, wall_col.g, wall_col.b, seed_value)
	var rc := Color(roof_col.r, roof_col.g, roof_col.b, seed_value)
	var y := mx.y
	var yr := y + rise
	var oh := 0.45
	var roof2 := Vector2(0.0, City.S_ROOF_TILES)
	var wall2 := Vector2(0.0, wall_style)
	if ridge_x:
		var zm := (mn.z + mx.z) * 0.5
		var drop := rise / ((mx.z - mn.z) * 0.5) * oh
		var lx := mx.x - mn.x + 2.0 * oh
		_slope(Vector3(mn.x - oh, y - drop, mn.z - oh), Vector3(mx.x + oh, y - drop, mn.z - oh),
			Vector3(mx.x + oh, yr, zm), Vector3(mn.x - oh, yr, zm), rc, roof2, lx)
		_slope(Vector3(mx.x + oh, y - drop, mx.z + oh), Vector3(mn.x - oh, y - drop, mx.z + oh),
			Vector3(mn.x - oh, yr, zm), Vector3(mx.x + oh, yr, zm), rc, roof2, lx)
		var w := mx.z - mn.z
		add_tri(Vector3(mn.x, y, mn.z), Vector3(mn.x, y, mx.z), Vector3(mn.x, yr, zm), Vector3.LEFT, wc,
			Vector2(0.0, y - v0), Vector2(w, y - v0), Vector2(w * 0.5, yr - v0), wall2)
		add_tri(Vector3(mx.x, y, mx.z), Vector3(mx.x, y, mn.z), Vector3(mx.x, yr, zm), Vector3.RIGHT, wc,
			Vector2(0.0, y - v0), Vector2(w, y - v0), Vector2(w * 0.5, yr - v0), wall2)
	else:
		var xm := (mn.x + mx.x) * 0.5
		var drop := rise / ((mx.x - mn.x) * 0.5) * oh
		var lz := mx.z - mn.z + 2.0 * oh
		_slope(Vector3(mn.x - oh, y - drop, mx.z + oh), Vector3(mn.x - oh, y - drop, mn.z - oh),
			Vector3(xm, yr, mn.z - oh), Vector3(xm, yr, mx.z + oh), rc, roof2, lz)
		_slope(Vector3(mx.x + oh, y - drop, mn.z - oh), Vector3(mx.x + oh, y - drop, mx.z + oh),
			Vector3(xm, yr, mx.z + oh), Vector3(xm, yr, mn.z - oh), rc, roof2, lz)
		var w := mx.x - mn.x
		add_tri(Vector3(mx.x, y, mn.z), Vector3(mn.x, y, mn.z), Vector3(xm, yr, mn.z), Vector3.FORWARD, wc,
			Vector2(0.0, y - v0), Vector2(w, y - v0), Vector2(w * 0.5, yr - v0), wall2)
		add_tri(Vector3(mn.x, y, mx.z), Vector3(mx.x, y, mx.z), Vector3(xm, yr, mx.z), Vector3.BACK, wc,
			Vector2(0.0, y - v0), Vector2(w, y - v0), Vector2(w * 0.5, yr - v0), wall2)


## One roof slope (a: eave start, b: eave end, c: ridge end, d: ridge start), plus its underside.
func _slope(a: Vector3, b: Vector3, c: Vector3, d: Vector3, col: Color, uv2: Vector2, length: float) -> void:
	var n := (b - a).cross(d - a).normalized()
	if n.y < 0.0:
		n = -n
	var s := a.distance_to(d)
	add_quad(a, b, c, d, n, col, Vector2(0.0, 0.0), Vector2(length, 0.0), Vector2(length, s), Vector2(0.0, s), uv2)
	add_quad(a, b, c, d, -n, col.darkened(0.4), Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, uv2)


## The 8 corners of a box whose top face is inset: top_dx on both sides, and
## top_front / top_back along Z (front is -Z). Bottom corners first.
static func corners(mn: Vector3, mx: Vector3, top_dx := 0.0, top_front := 0.0, top_back := 0.0) -> Array:
	return [
		Vector3(mn.x, mn.y, mn.z), Vector3(mx.x, mn.y, mn.z), Vector3(mx.x, mn.y, mx.z), Vector3(mn.x, mn.y, mx.z),
		Vector3(mn.x + top_dx, mx.y, mn.z + top_front), Vector3(mx.x - top_dx, mx.y, mn.z + top_front),
		Vector3(mx.x - top_dx, mx.y, mx.z - top_back), Vector3(mn.x + top_dx, mx.y, mx.z - top_back),
	]


## A six-faced solid from 8 corners (see corners()). Every vertex gets `uv`
## (shaders use it as a material id).
func add_hexa(p: Array, col: Color, uv := Vector2.ZERO, skip_bottom := false) -> void:
	var center := Vector3.ZERO
	for v: Vector3 in p:
		center += v
	center /= 8.0
	var faces := [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
	for fi in faces.size():
		if skip_bottom and fi == 0:
			continue
		var f: Array = faces[fi]
		var a: Vector3 = p[f[0]]
		var b: Vector3 = p[f[1]]
		var c: Vector3 = p[f[2]]
		var d: Vector3 = p[f[3]]
		var n := (c - a).cross(d - b)
		if n.length_squared() < 1e-10:
			continue
		n = n.normalized()
		if n.dot((a + b + c + d) * 0.25 - center) < 0.0:
			n = -n
		add_quad(a, b, c, d, n, col, uv, uv, uv, uv)


## A wheel: a cylinder around the X axis with a two-tone rim on both sides,
## so spinning is visible.
func add_wheel(radius: float, width: float, segments: int, tire_col: Color, rim_col: Color,
		tire_uv: Vector2, rim_uv: Vector2) -> void:
	var hw := width * 0.5
	var r_in := radius * 0.62
	for i in segments:
		var a0 := TAU * i / segments
		var a1 := TAU * (i + 1) / segments
		var am := (a0 + a1) * 0.5
		var c0 := Vector2(cos(a0), sin(a0))
		var c1 := Vector2(cos(a1), sin(a1))
		add_quad(Vector3(-hw, c0.x * radius, c0.y * radius), Vector3(hw, c0.x * radius, c0.y * radius),
			Vector3(hw, c1.x * radius, c1.y * radius), Vector3(-hw, c1.x * radius, c1.y * radius),
			Vector3(0.0, cos(am), sin(am)), tire_col, tire_uv, tire_uv, tire_uv, tire_uv)
		var rc := rim_col if i % 2 == 0 else rim_col.darkened(0.45)
		for side in [-1.0, 1.0]:
			var x: float = hw * side
			var xr: float = hw * 0.7 * side
			var nn := Vector3(side, 0.0, 0.0)
			add_tri(Vector3(xr, 0.0, 0.0), Vector3(xr, c0.x * r_in, c0.y * r_in), Vector3(xr, c1.x * r_in, c1.y * r_in),
				nn, rc, rim_uv, rim_uv, rim_uv)
			add_quad(Vector3(xr, c0.x * r_in, c0.y * r_in), Vector3(x, c0.x * radius, c0.y * radius),
				Vector3(x, c1.x * radius, c1.y * radius), Vector3(xr, c1.x * r_in, c1.y * r_in),
				nn, tire_col, tire_uv, tire_uv, tire_uv, tire_uv)


## A built-in primitive, moved by `offset`; every vertex gets `col` and `uv`.
func add_primitive(m: PrimitiveMesh, offset: Vector3, col: Color, uv: Vector2) -> void:
	var a := m.get_mesh_arrays()
	var base := verts.size()
	for p: Vector3 in a[Mesh.ARRAY_VERTEX]:
		verts.append(p + offset)
		colors.append(col)
		uvs.append(uv)
		uv2s.append(Vector2.ZERO)
	normals.append_array(a[Mesh.ARRAY_NORMAL])
	for i: int in a[Mesh.ARRAY_INDEX]:
		indices.append(base + i)


## Turns the collected triangles into a surface of `mesh` (a new ArrayMesh if null).
func commit(mesh: ArrayMesh = null, material: Material = null) -> ArrayMesh:
	if mesh == null:
		mesh = ArrayMesh.new()
	if is_empty():
		return mesh
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_COLOR] = colors
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	arrays[Mesh.ARRAY_TEX_UV2] = uv2s
	arrays[Mesh.ARRAY_INDEX] = indices
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	if material != null:
		mesh.surface_set_material(mesh.get_surface_count() - 1, material)
	return mesh
