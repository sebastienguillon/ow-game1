class_name SpatialGrid
extends RefCounted
## Flat CSR 2D spatial grid: stores integer item IDs bucketed into square cells using only
## two PackedInt32Arrays (`at` offsets + `items`), avoiding Dictionary and Variant overhead.

var cell_size := 50.0
var inv_cell := 0.02
var x0 := 0
var z0 := 0
var cols := 0
var rows := 0
var at := PackedInt32Array()      ## Cell index -> start offset in `items` (size cols * rows + 1).
var items := PackedInt32Array()   ## Flat item IDs grouped contiguously by cell.


## Builds a grid from precomputed cell indices (`cx`, `cz`) and parallel `ids` (all same length).
static func build(cx: PackedInt32Array, cz: PackedInt32Array, ids: PackedInt32Array, cell: float) -> SpatialGrid:
	var g := SpatialGrid.new()
	g.cell_size = cell
	g.inv_cell = 1.0 / cell
	var n := ids.size()
	if n == 0:
		return g
	var min_x := cx[0]
	var max_x := cx[0]
	var min_z := cz[0]
	var max_z := cz[0]
	for i in range(1, n):
		var x := cx[i]
		var z := cz[i]
		if x < min_x: min_x = x
		elif x > max_x: max_x = x
		if z < min_z: min_z = z
		elif z > max_z: max_z = z
	g.x0 = min_x
	g.z0 = min_z
	g.cols = max_x - min_x + 1
	g.rows = max_z - min_z + 1
	var cells := g.cols * g.rows
	var offsets := PackedInt32Array()
	offsets.resize(cells + 1)
	var cols_ := g.cols
	for i in n:
		offsets[(cz[i] - min_z) * cols_ + (cx[i] - min_x) + 1] += 1
	for c in range(1, cells + 1):
		offsets[c] += offsets[c - 1]
	var cursor := offsets.duplicate()
	var out := PackedInt32Array()
	out.resize(n)
	for i in n:
		var ci := (cz[i] - min_z) * cols_ + (cx[i] - min_x)
		var pos := cursor[ci]
		out[pos] = ids[i]
		cursor[ci] = pos + 1
	g.at = offsets
	g.items = out
	return g


## Builds a grid from PackedVector3Array positions; item IDs are 0..points.size() - 1.
static func from_vec3(points: PackedVector3Array, cell: float) -> SpatialGrid:
	var n := points.size()
	if n == 0:
		return build(PackedInt32Array(), PackedInt32Array(), PackedInt32Array(), cell)
	var inv := 1.0 / cell
	var cx := PackedInt32Array()
	var cz := PackedInt32Array()
	var ids := PackedInt32Array()
	cx.resize(n)
	cz.resize(n)
	ids.resize(n)
	for i in n:
		var p := points[i]
		cx[i] = floori(p.x * inv)
		cz[i] = floori(p.z * inv)
		ids[i] = i
	return build(cx, cz, ids, cell)


## Builds a grid from strided PackedFloat32Array rows (x at row + x_off, z at row + z_off).
## Item IDs are row indices (0..n-1) when `store_float_offset` is false, else `i * stride`.
static func from_floats(rows_data: PackedFloat32Array, stride: int, x_off: int, z_off: int, cell: float, store_float_offset := false) -> SpatialGrid:
	var n := rows_data.size() / stride
	if n == 0:
		return build(PackedInt32Array(), PackedInt32Array(), PackedInt32Array(), cell)
	var inv := 1.0 / cell
	var cx := PackedInt32Array()
	var cz := PackedInt32Array()
	var ids := PackedInt32Array()
	cx.resize(n)
	cz.resize(n)
	ids.resize(n)
	for i in n:
		var k := i * stride
		cx[i] = floori(rows_data[k + x_off] * inv)
		cz[i] = floori(rows_data[k + z_off] * inv)
		ids[i] = k if store_float_offset else i
	return build(cx, cz, ids, cell)


## Cell index for grid coordinates (cx, cz), or -1 if outside the grid.
func cell_index(cx: int, cz: int) -> int:
	var lx := cx - x0
	var lz := cz - z0
	if lx < 0 or lx >= cols or lz < 0 or lz >= rows:
		return -1
	return lz * cols + lx


## Clamped cell box [gx0, gx1, gz0, gz1] overlapping circle of `reach` around (x, z). Empty when gx0 > gx1.
func range_for(x: float, z: float, reach: float) -> Vector4i:
	if cols == 0:
		return Vector4i(1, 0, 1, 0)
	var gx0 := maxi(floori((x - reach) * inv_cell) - x0, 0)
	var gx1 := mini(floori((x + reach) * inv_cell) - x0, cols - 1)
	var gz0 := maxi(floori((z - reach) * inv_cell) - z0, 0)
	var gz1 := mini(floori((z + reach) * inv_cell) - z0, rows - 1)
	return Vector4i(gx0, gx1, gz0, gz1)
