class_name MeshBuilder
extends RefCounted
## Collects triangles for one mesh surface: positions, normals, vertex colors and two UV sets.
##
## Godot treats clockwise triangles as front faces. add_tri() and add_quad() choose
## the winding from the normal you pass, so callers only describe geometry.

var verts := PackedVector3Array()
var normals := PackedVector3Array()
var colors := PackedColorArray()
var uvs := PackedVector2Array()
var uv2s := PackedVector2Array()
var indices := PackedInt32Array()

## Width of a window cell for the wall styles City.S_OFFICE to S_HOUSE, as in city.gdshader.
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
	if uv2.y < WINDOW_WIDTHS.size():      # stretch the grid, so that the wall holds a whole number of windows
		var w: float = WINDOW_WIDTHS[int(uv2.y)]
		length = maxf(roundf(length / w), 1.0) * w
	add_quad(a, b, Vector3(b.x, top, b.z), Vector3(a.x, top, a.z), n, c,
		Vector2(0.0, a.y - v0), Vector2(length, b.y - v0), Vector2(length, top - v0), Vector2(0.0, top - v0), uv2)


## Turns the collected triangles into a surface of `mesh` (a new ArrayMesh if null).
func commit(mesh: ArrayMesh = null, material: Material = null, compress := false) -> ArrayMesh:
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
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {}, Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES if compress else 0)
	if material != null:
		mesh.surface_set_material(mesh.get_surface_count() - 1, material)
	return mesh
