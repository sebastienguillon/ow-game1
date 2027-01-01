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
var _vcount := 0
var _vcap := 0
var _icount := 0
var _icap := 0

## Width of a window cell for the wall styles City.S_OFFICE to S_HOUSE, as in city.gdshader.
const WINDOW_WIDTHS := [3.0, 3.4, 6.0, 3.6]


## How many points it has so far.
func size() -> int:
	return _vcount


func is_empty() -> bool:
	return _vcount == 0


func _ensure_verts(need: int) -> void:
	if need <= _vcap:
		return
	var cap := maxi(256, _vcap * 2)
	while cap < need:
		cap *= 2
	_vcap = cap
	verts.resize(cap)
	normals.resize(cap)
	colors.resize(cap)
	uvs.resize(cap)
	uv2s.resize(cap)


func _ensure_indices(need: int) -> void:
	if need <= _icap:
		return
	var cap := maxi(512, _icap * 2)
	while cap < need:
		cap *= 2
	_icap = cap
	indices.resize(cap)


func add_tri(a: Vector3, b: Vector3, c: Vector3, n: Vector3, col: Color,
		uva := Vector2.ZERO, uvb := Vector2.ZERO, uvc := Vector2.ZERO, uv2 := Vector2.ZERO) -> void:
	var i := _vcount
	var nv := i + 3
	if nv > _vcap:
		_ensure_verts(nv)
	verts[i] = a; normals[i] = n; colors[i] = col; uvs[i] = uva; uv2s[i] = uv2
	verts[i + 1] = b; normals[i + 1] = n; colors[i + 1] = col; uvs[i + 1] = uvb; uv2s[i + 1] = uv2
	verts[i + 2] = c; normals[i + 2] = n; colors[i + 2] = col; uvs[i + 2] = uvc; uv2s[i + 2] = uv2
	_vcount = nv
	var j := _icount
	var ni := j + 3
	if ni > _icap:
		_ensure_indices(ni)
	if (b - a).cross(c - a).dot(n) < 0.0:
		indices[j] = i; indices[j + 1] = i + 1; indices[j + 2] = i + 2
	else:
		indices[j] = i; indices[j + 1] = i + 2; indices[j + 2] = i + 1
	_icount = ni


## Fast quad with zero UVs (already zero-initialized in `uvs`) and caller-known winding `cw`.
func add_quad_uv0(a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3, col: Color, uv2: Vector2, cw: bool) -> void:
	var i := _vcount
	var nv := i + 4
	if nv > _vcap:
		_ensure_verts(nv)
	verts[i] = a; normals[i] = n; colors[i] = col; uv2s[i] = uv2
	verts[i + 1] = b; normals[i + 1] = n; colors[i + 1] = col; uv2s[i + 1] = uv2
	verts[i + 2] = c; normals[i + 2] = n; colors[i + 2] = col; uv2s[i + 2] = uv2
	verts[i + 3] = d; normals[i + 3] = n; colors[i + 3] = col; uv2s[i + 3] = uv2
	_vcount = nv
	var j := _icount
	var ni := j + 6
	if ni > _icap:
		_ensure_indices(ni)
	if cw:
		indices[j] = i; indices[j + 1] = i + 1; indices[j + 2] = i + 2
		indices[j + 3] = i; indices[j + 4] = i + 2; indices[j + 5] = i + 3
	else:
		indices[j] = i; indices[j + 1] = i + 2; indices[j + 2] = i + 1
		indices[j + 3] = i; indices[j + 4] = i + 3; indices[j + 5] = i + 2
	_icount = ni


## A quad; a, b, c, d go around its perimeter.
func add_quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3, col: Color,
		uva := Vector2.ZERO, uvb := Vector2.ZERO, uvc := Vector2.ZERO, uvd := Vector2.ZERO,
		uv2 := Vector2.ZERO) -> void:
	var i := _vcount
	var nv := i + 4
	if nv > _vcap:
		_ensure_verts(nv)
	verts[i] = a; normals[i] = n; colors[i] = col; uvs[i] = uva; uv2s[i] = uv2
	verts[i + 1] = b; normals[i + 1] = n; colors[i + 1] = col; uvs[i + 1] = uvb; uv2s[i + 1] = uv2
	verts[i + 2] = c; normals[i + 2] = n; colors[i + 2] = col; uvs[i + 2] = uvc; uv2s[i + 2] = uv2
	verts[i + 3] = d; normals[i + 3] = n; colors[i + 3] = col; uvs[i + 3] = uvd; uv2s[i + 3] = uv2
	_vcount = nv
	var j := _icount
	var ni := j + 6
	if ni > _icap:
		_ensure_indices(ni)
	var e1x := b.x - a.x; var e1y := b.y - a.y; var e1z := b.z - a.z
	var e2x := c.x - a.x; var e2y := c.y - a.y; var e2z := c.z - a.z
	if (e1y * e2z - e1z * e2y) * n.x + (e1z * e2x - e1x * e2z) * n.y + (e1x * e2y - e1y * e2x) * n.z < 0.0:
		indices[j] = i; indices[j + 1] = i + 1; indices[j + 2] = i + 2
		indices[j + 3] = i; indices[j + 4] = i + 2; indices[j + 5] = i + 3
	else:
		indices[j] = i; indices[j + 1] = i + 2; indices[j + 2] = i + 1
		indices[j + 3] = i; indices[j + 4] = i + 3; indices[j + 5] = i + 2
	_icount = ni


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
	if _vcount != _vcap:
		verts.resize(_vcount)
		normals.resize(_vcount)
		colors.resize(_vcount)
		uvs.resize(_vcount)
		uv2s.resize(_vcount)
		_vcap = _vcount
	if _icount != _icap:
		indices.resize(_icount)
		_icap = _icount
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


## Adds the collected triangles to those of a chunk's file, which has no UVs (Paris).
func add_to_chunk(d: Dictionary) -> void:
	var first: int = d["v"].size()
	d["v"].append_array(verts.slice(0, _vcount))
	d["n"].append_array(normals.slice(0, _vcount))
	d["c"].append_array(colors.slice(0, _vcount))
	d["u"].append_array(uv2s.slice(0, _vcount))
	for k in _icount:
		d["i"].append(first + indices[k])


## Adds them to triangles to collide with, three points each.
func add_to_hits(hits: PackedVector3Array) -> void:
	for k in _icount:
		hits.append(verts[indices[k]])
