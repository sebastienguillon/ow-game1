class_name ParisDetail
extends WallBuilder
## Models the facades on the street near the player: walls with real openings, windows set back in them,
## balconies, shop fronts, dormers and chimney pots. Courtyards keep their flat walls.
##
## Everything that repeats (windows, railings, shutters...) is a small mesh from modules(), drawn many
## times through a MultiMesh: a chunk with 4000 windows takes well under 0.1 s to build, on a worker thread.
## The measures must match paris_wall.gdshader, which draws the same facades from afar.

# Styles of paris.gdshader (UV2.y). UV2.x is the layer of the surface unless noted.
const SURFACE := 0.0
const PANE := 2.0           ## A window; UV in meters, COLOR.rg = its size / 10, UV2.x: 0 home, 1 office.
const PAINTED := 3.0        ## COLOR = linear colour, UV2.x = roughness.
const LOUVERS := 4.0        ## The same, with slats.
const SHOP_GLASS := 5.0     ## UV in meters, COLOR.rg = size / 10, COLOR.b = which shop, UV2.x = the kind of room behind it.
const GROOVED := 6.0        ## Stone with deep joints; UV.y = height above the ground floor.
const CLOTH := 7.0          ## Awnings; UV2.x = 1 for stripes.
const LETTERS := 8.0        ## Signs; UV2.x = number of the name.

## Openings by style: width, foot above the floor, gap below the next floor, stone around it.
const OPENING := [[1.05, 0.50, 0.55, 0.0], [1.12, 0.28, 0.55, 0.12], [1.22, 0.16, 0.55, 0.16],
	[1.90, 0.85, 0.35, 0.0], [1.70, 0.90, 0.90, 0.25], [1.45, 0.35, 0.50, 0.0]]
const DEPTH := [0.24, 0.24, 0.30, 0.14, 0.40, 0.22]       ## How far the windows are set back (m).
const NOMINAL := Vector2(1.2, 2.4)                        ## Size of the opening in the window meshes (m).
const RAIL_WIDTH := 1.3
const RAIL_HEIGHT := 1.0

const IRON_COLOR := Color(0.012, 0.012, 0.013)

## Street furniture, as in tools/paris/street_things.py.
const KINDS := ["lantern", "mast", "wall_lamp", "signal", "bench", "morris", "kiosk", "books", "books_shut", "plate", "cafe", "wallace",
	"planter", "menu", "graves", "graves_b", "graves_c", "flowers", "shrub"]
const THING := 8                                          ## Numbers per thing in a chunk's file: kind, place, angle, number, size.
const GRAVES := 14                                        ## From this one on: rows of tombs, in different stone.
const PLANTS := 17                                        ## From this one on: sizes and colours differ.
const CAFE := 6                                           ## Numbers per cafe: wall, first bay, bays, name, colour, depth of the terrace.
const AWNINGS := [Color(0.30, 0.03, 0.03), Color(0.02, 0.10, 0.06), Color(0.03, 0.05, 0.18), Color(0.42, 0.30, 0.12), Color(0.45, 0.42, 0.36)]
const RAIL := 7                                           ## Numbers per railing: both ends of its foot, height.
const BLOSSOMS := [Color(0.30, 0.004, 0.006), Color(0.32, 0.03, 0.09), Color(0.40, 0.37, 0.28), Color(0.40, 0.19, 0.004),
	Color(0.34, 0.05, 0.002), Color(0.075, 0.018, 0.20)]

## Granite and sandstone, and what a hundred years of rain make of them.
const TOMBSTONES := [Color(0.62, 0.62, 0.62), Color(0.24, 0.24, 0.26), Color(0.66, 0.58, 0.48), Color(0.42, 0.42, 0.38)]

## The colours of a cafe: wood, awning, and the seats of its chairs.
const CAFES := [[Color(0.085, 0.012, 0.012), Color(0.26, 0.018, 0.02), Color(0.27, 0.02, 0.015)], [Color(0.018, 0.045, 0.030), Color(0.012, 0.085, 0.045), Color(0.015, 0.12, 0.05)],
	[Color(0.10, 0.045, 0.018), Color(0.42, 0.31, 0.14), Color(0.38, 0.27, 0.10)], [Color(0.012, 0.022, 0.060), Color(0.02, 0.04, 0.17), Color(0.03, 0.06, 0.20)],
	[Color(0.016, 0.016, 0.016), Color(0.20, 0.02, 0.035), Color(0.03, 0.03, 0.03)]]

static var _modules := {}
static var _shade_material: StandardMaterial3D


## The copies of one module inside one quadrant: 12 transform floats + 4 custom floats each, and tight bounds.
class Batch:
	var data := PackedFloat32Array()
	var bounds := AABB()
	var empty := true


var _batches := {}             ## Module name -> Array of 4 quadrant Batches (2 x 2 of 100 m).
var _iron: MeshBuilder         ## Railings along whole floors.
var _f: ParisFacades
var _stone := NONE             ## UV2 of the wall's surface...
var _tone := Color.WHITE       ## ...its colour...
var _trim := Color.WHITE       ## ...and that of the smooth stone around things.
var _cafes: Array = []         ## Those in the wall: [first bay, bays, name, colour, depth of the terrace].


## Runs on worker threads.
static func build(k: Vector2i) -> ChunkDetail:
	var d := ChunkDetail.new()
	d.key = k
	d.origin = Vector3(k.x, 0.0, k.y) * City.CHUNK
	var data := ParisMap.read_chunk(k)
	var walls: PackedFloat32Array = data["walls"]
	var homes: PackedFloat32Array = data["homes"]
	var b := ParisDetail.new(MeshBuilder.new(), RandomNumberGenerator.new())
	b._iron = MeshBuilder.new()
	b._f = ParisFacades.new()
	var cafes := {}                    # number of a wall -> its cafes
	var c: PackedFloat32Array = data["cafes"]
	for i in range(0, c.size(), CAFE):
		(cafes.get_or_add(int(c[i]), []) as Array).append([int(c[i + 1]), int(c[i + 2]), int(c[i + 3]), int(c[i + 4]), c[i + 5]])
	var shade := PackedVector3Array()
	for i in walls.size() / ParisFacades.WALL:
		b._f.read(walls, i, homes)
		if b._f.street:
			b._stop_the_sun(shade)
			b.rg.seed = hash(Vector3i(k.x, k.y, i))
			b._cafes = cafes.get(i, [])
			b._facade()
	for p: Vector3 in data["pots"]:
		b._put("pot", Transform3D(Basis.from_scale(Vector3.ONE * (0.9 + 0.3 * fposmod(p.x * 7.3 + p.z, 1.0))), p), Color(0.0, 0.0, 0.0, 0.5))
	if not b.mb.is_empty():
		d.blocks.append(b.mb.commit(null, ParisLook.material(), true))
	if not shade.is_empty():
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = shade
		d.shade = ArrayMesh.new()
		d.shade.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		d.shade.surface_set_material(0, _shade_material)
	var rails: PackedFloat32Array = data["rails"]
	for i in range(0, rails.size(), RAIL):
		b._railing(Vector3(rails[i], rails[i + 1], rails[i + 2]), Vector3(rails[i + 3], rails[i + 4], rails[i + 5]), rails[i + 6])
	if not b._iron.is_empty():
		d.blocks.append(b._iron.commit(null, ParisLook.iron_material(), true))
	var things: PackedFloat32Array = data["things"]
	for i in range(0, things.size(), THING):
		var what := int(things[i])
		var number := int(things[i + 5])
		var place := standing(Vector3(things[i + 1], things[i + 2], things[i + 3]), things[i + 4])
		var own := Color((number % 256) / 255.0, (number / 256) / 255.0, 0.0, 1.0)
		if what >= PLANTS:
			own = BLOSSOMS[number % BLOSSOMS.size()]
			place = place.scaled_local(Vector3.ONE * things[i + 6])
		elif what >= GRAVES:
			own = TOMBSTONES[number]
		elif KINDS[what] == "cafe":
			own = CAFES[number][2]
		b._put(KINDS[what], place, own)
	for which: String in b._batches:
		var casts := CASTS.has(which)
		var max_r: float = BATCH_RANGE.get(which, 0.0)
		var qs: Array = b._batches[which]
		var total := 0
		for batch: Batch in qs:
			total += batch.data.size() / 16
		if total == 0:
			continue
		if total <= 24:
			# Sparse modules stay in one MultiMesh instead of 2-4 tiny 1-6 instance draw calls.
			var merged := Batch.new()
			for batch: Batch in qs:
				if batch.empty:
					continue
				merged.bounds = batch.bounds if merged.empty else merged.bounds.merge(batch.bounds)
				merged.empty = false
				merged.data.append_array(batch.data)
			d.batches.append([b._multimesh(which, merged), casts, 0.0, max_r])
		else:
			for batch: Batch in qs:
				if not batch.empty:
					d.batches.append([b._multimesh(which, batch), casts, 0.0, max_r])
	_batch_trees(data["trees"], d)
	return d


const CASTS := {"dormer": true, "shutters": true, "lantern": true, "mast": true, "wall_lamp": true, "bench": true, "morris": true, "kiosk": true,
	"books": true, "books_shut": true, "wallace": true, "cafe": true,
	"graves": true, "graves_b": true, "graves_c": true}      ## Modules that cast shadows (shrub uses alpha-cutout leaves: excluded).

const BATCH_RANGE := {
	"plate": 105.0, "menu": 115.0, "flowers": 130.0, "planter": 145.0,
	"cafe": 160.0, "books": 150.0, "books_shut": 150.0, "bench": 155.0,
	"wallace": 160.0, "shrub": 160.0, "graves": 150.0, "graves_b": 170.0, "graves_c": 170.0, "bracket": 145.0, "pot": 165.0,
}

const TREE_CELL := 67.0        ## 3 x 3 cells per chunk: 44% fewer draw calls while keeping crisp culling & LOD swaps.
## 3-level Paris detail tree LODs (cell-center ranges already account for ~30 m cell half-extent).
const PARIS_TREES := {
	"tree": [["near", 0.0, 58.0, ChunkDetail.OFF], ["far", 58.0, 138.0, ChunkDetail.OFF], ["tiny", 138.0, 0.0, ChunkDetail.OFF],
		["shade", 0.0, 46.0, ChunkDetail.ONLY], ["far_shade", 46.0, 120.0, ChunkDetail.ONLY]],
	"round_tree": [["round_near", 0.0, 64.0, ChunkDetail.OFF], ["round_far", 64.0, 142.0, ChunkDetail.OFF], ["round_tiny", 142.0, 0.0, ChunkDetail.OFF],
		["round_shade", 0.0, 46.0, ChunkDetail.ONLY], ["round_far_shade", 46.0, 120.0, ChunkDetail.ONLY]],
	"plane_tree": [["plane_near", 0.0, 68.0, ChunkDetail.OFF], ["plane_far", 68.0, 146.0, ChunkDetail.OFF], ["plane_tiny", 146.0, 0.0, ChunkDetail.OFF],
		["plane_shade", 0.0, 46.0, ChunkDetail.ONLY], ["plane_far_shade", 46.0, 120.0, ChunkDetail.ONLY]],
}


class TreeCell:
	var data := PackedFloat32Array()
	var bounds := AABB()


## Groups detail trees into 3 x 3 cell MultiMeshes with near -> far -> tiny LODs.
static func _batch_trees(rows: PackedFloat32Array, d: ChunkDetail) -> void:
	if rows.is_empty():
		return
	var groups := {}           ## Vector3i(cx, cz, kind) -> TreeCell
	for i in range(0, rows.size(), ParisChunks.TREE):
		var t := ParisChunks.tree_at(rows, i, d.origin)
		var p: Vector3 = t["pos"] - d.origin
		var kind: int = t["kind"]
		var key := Vector3i(clampi(int(p.x / TREE_CELL), 0, 2), clampi(int(p.z / TREE_CELL), 0, 2), kind)
		var cell: TreeCell = groups.get(key)
		if cell == null:
			cell = TreeCell.new()
			cell.bounds = AABB(p, Vector3.ZERO)
			groups[key] = cell
		else:
			cell.bounds = cell.bounds.expand(p)
		var c := cos(t["yaw"]) * float(t["wide"])
		var sn := sin(t["yaw"]) * float(t["wide"])
		var s: float = t["scale"]
		cell.data.append_array([c, 0.0, sn, p.x, 0.0, s, 0.0, p.y, -sn, 0.0, c, p.z])
	for key: Vector3i in groups:
		var cell: TreeCell = groups[key]
		var bounds := cell.bounds.grow(7.0)
		bounds = bounds.expand(bounds.end + Vector3.UP * 22.0)
		var n := cell.data.size() / 12
		var tree_key: String = ChunkBuilder.TREES[key.z] + "tree"
		for lod: Array in PARIS_TREES[tree_key]:
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = Look.thing_mesh(lod[0])
			mm.instance_count = n
			mm.custom_aabb = bounds
			mm.buffer = cell.data
			d.batches.append([mm, lod[3], float(lod[1]), float(lod[2])])


static func thing(which: String) -> Mesh:
	return _modules[which]


## The windows are holes, and houses are hollow: without this the sun would shine through one from side to side.
func _stop_the_sun(into: PackedVector3Array) -> void:
	var f := _f
	if f.length < 1.2:
		return
	var back := f.out * -0.5
	var a := f.a + f.along * 0.4 + back
	var b := f.b - f.along * 0.4 + back
	var a1 := Vector3(a.x, f.eave - 0.1, a.z)
	var b1 := Vector3(b.x, f.eave - 0.1, b.z)
	into.append_array([a, a1, b1, a, b1, b])


## The railing of a park.
func _railing(p: Vector3, q: Vector3, h: float) -> void:
	var l := p.distance_to(q)
	var up := Vector3(0.0, h, 0.0)
	_iron.add_quad(p, q, q + up, p + up, (q - p).cross(up).normalized(), Color.BLACK,
		Vector2.ZERO, Vector2(l, 0.0), Vector2(l, h), Vector2(0.0, h), Vector2(h, 2.0))


## A thing at p that looks towards `angle` (from the east, counterclockwise from above).
static func standing(p: Vector3, angle: float) -> Transform3D:
	return Transform3D(Basis(Vector3.UP, angle + PI * 0.5), p)


## A street name plate: its picture needs coordinates that the other models do not have.
static func _plate() -> ArrayMesh:
	var b := _module()
	var c := Color(0.02, 0.05, 0.03, 1.0)
	b._slab(-0.30, -0.16, 0.30, 0.16, 0.0, 0.012, c, Vector2(0.4, PAINTED))
	b.mb.add_quad(Vector3(-0.30, -0.16, 0.014), Vector3(0.30, -0.16, 0.014), Vector3(0.30, 0.16, 0.014), Vector3(-0.30, 0.16, 0.014), Vector3.BACK, c,
		Vector2(0.0, 1.0), Vector2(1.0, 1.0), Vector2(1.0, 0.0), Vector2(0.0, 0.0), Vector2(0.0, 13.0))
	return b.mb.commit(null, ParisLook.material())


func _multimesh(which: String, batch: Batch) -> MultiMesh:
	var data := batch.data
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = _modules[which]
	mm.instance_count = data.size() / 16
	var pad := 9.0 if which in ["mast", "lantern", "wall_lamp", "kiosk", "morris"] else 4.0
	mm.custom_aabb = batch.bounds.grow(pad)
	mm.buffer = data
	return mm


func _put(which: String, xf: Transform3D, custom: Color) -> void:
	var qs: Array = _batches.get(which, [])
	if qs.is_empty():
		qs = [Batch.new(), Batch.new(), Batch.new(), Batch.new()]
		_batches[which] = qs
	var q := (1 if xf.origin.x >= 100.0 else 0) + (2 if xf.origin.z >= 100.0 else 0)
	var batch: Batch = qs[q]
	if batch.empty:
		batch.bounds = AABB(xf.origin, Vector3.ZERO)
		batch.empty = false
	else:
		batch.bounds = batch.bounds.expand(xf.origin)
	var b := xf.basis
	batch.data.append_array([b.x.x, b.y.x, b.z.x, xf.origin.x, b.x.y, b.y.y, b.z.y, xf.origin.y,
		b.x.z, b.y.z, b.z.z, xf.origin.z, custom.r, custom.g, custom.b, custom.a])


## A module on the current wall, its foot at (u, v), stretched by sx and sy.
func _hang(which: String, u: float, v: float, sx: float, sy: float, d := 0.0, custom := Color(0.0, 0.0, 0.0, 0.0)) -> void:
	_put(which, Transform3D(Basis(_t * sx, Vector3(0.0, sy, 0.0), _n), _p(u, v, d)), custom if custom.a > 0.0 else Color(_trim.r, _trim.g, _trim.b, _seed))


# --- One facade -----------------------------------------------------------------------------------

func _facade() -> void:
	var f := _f
	_set_wall(Vector3(f.a.x, f.base, f.a.z), f.along, f.out, f.length)
	_seed = maxf(f.seed_, 1.0) / 255.0
	var layer: float = [ParisLook.PLASTER, ParisLook.PLASTER, ParisLook.LIMESTONE, ParisLook.CONCRETE, ParisLook.LIMESTONE,
		ParisLook.BRICK if f.seed_ < 120 else ParisLook.LIMESTONE][f.style]
	_stone = Vector2(layer, SURFACE)
	_tone = _tint(f.tint)
	_trim = _tint(f.tint * (1.10 if layer == ParisLook.LIMESTONE else 0.85))
	var top := f.eave - f.base
	var foot := minf(minf(f.a.y, f.b.y), f.base) - f.base - ParisFacades.FOUNDATION
	if f.bays == 0:
		_face(0.0, foot, _len, top, 0.0, _tone, _stone)
		return
	_ground_floor(foot)
	var o: Array = OPENING[f.style]
	var w := minf(o[0], f.bay - 0.5)
	for i in f.floors:
		var y := f.first + f.each * i
		_row(y, y + f.each, y + float(o[1]), y + f.each - float(o[2]), w)
		_windows(i, y, w, o)
	if f.floors == 0:
		_face(0.0, f.first, _len, top, 0.0, _tone, _stone)
	_mouldings(top)
	_roof_line(top)


## The wall of one floor: whole below and above the openings, piers between them.
func _row(y0: float, y1: float, foot: float, head: float, w: float, skip := {}) -> void:
	var f := _f
	_face(0.0, y0, _len, foot, 0.0, _tone, _stone)
	_face(0.0, head, _len, y1, 0.0, _tone, _stone)
	var from := 0.0
	for i in f.bays:
		if skip.has(i):
			continue
		var c := (i + 0.5) * f.bay
		_face(from, foot, c - w * 0.5, head, 0.0, _tone, _stone)
		from = c + w * 0.5
	_face(from, foot, _len, head, 0.0, _tone, _stone)


func _windows(i: int, y: float, w: float, o: Array) -> void:
	var f := _f
	var foot := y + float(o[1])
	var h := f.each - float(o[1]) - float(o[2])
	var which: String = ["win_plain", "win_stone", "win_stone", "win_modern", "win_grand", "win_plain"][f.style]
	var shutters := f.style <= ParisFacades.RESTORATION and fmod(f.seed_ * 0.093, 1.0) < 0.55 and f.bay > 2.0 * w - 0.2
	var paint := Color(0.42, 0.41, 0.38, 1.0)
	var pick := fmod(f.seed_ * 0.31, 1.0)
	if pick >= 0.6:
		paint = Color(0.23, 0.26, 0.24, 1.0) if pick < 0.8 else Color(0.17, 0.12, 0.08, 1.0)
	var whole := _has_balcony(i)
	for k in f.bays:
		var c := (k + 0.5) * f.bay
		_hang(which, c, foot, w / NOMINAL.x, h / NOMINAL.y)
		if shutters and rg.randf() < 0.93:
			_hang("shutters", c, foot, w / NOMINAL.x, h / NOMINAL.y, 0.0, Color(paint.r, paint.g, paint.b, 1.0))
		if not whole and f.style != ParisFacades.MODERN and f.style != ParisFacades.MONUMENT:
			var fancy := f.style == ParisFacades.HAUSSMANN
			_hang("rail_fancy" if fancy else "rail_plain", c, foot, (w + 0.06) / RAIL_WIDTH, (1.0 - float(o[1]) * 0.8) / RAIL_HEIGHT)
	if whole:
		_balcony(y, 0.72 if i == 1 else 0.58)


func _has_balcony(i: int) -> bool:
	return _f.style == ParisFacades.HAUSSMANN and _f.floors >= 4 and (i == 1 or i == _f.floors - 1)


## A stone slab along the whole facade on carved brackets, with an iron railing.
func _balcony(y: float, reach: float) -> void:
	var f := _f
	var v := y + 0.02
	_slab(0.02, v - 0.17, _len - 0.02, v, 0.0, reach, _trim, _stone)
	_slab(0.02, v - 0.27, _len - 0.02, v - 0.17, 0.0, reach - 0.12, _trim, _stone, true, false)
	for k in f.bays + 1:
		var u := clampf(k * f.bay, 0.35, _len - 0.35)
		_hang("bracket", u, v - 0.27, 1.0, 1.0)
	var r := reach - 0.08
	var uv := Vector2(0.0, 0.0)
	var c := Color.BLACK
	var kind := Vector2(1.0, 1.0)      # height, fancy
	_iron.add_quad(_p(0.06, v, r), _p(_len - 0.06, v, r), _p(_len - 0.06, v + 1.0, r), _p(0.06, v + 1.0, r), _n, c,
		uv, Vector2(_len, 0.0), Vector2(_len, 1.0), Vector2(0.0, 1.0), kind)
	for u: float in [0.06, _len - 0.06]:
		_iron.add_quad(_p(u, v, 0.0), _p(u, v, r), _p(u, v + 1.0, r), _p(u, v + 1.0, 0.0), _t, c,
			uv, Vector2(r, 0.0), Vector2(r, 1.0), Vector2(0.0, 1.0), kind)
	_slab(0.06, v + 0.985, _len - 0.06, v + 1.02, r - 0.03, r + 0.03, IRON_COLOR, Vector2(0.5, PAINTED), false)


## Bands between the floors, and the cornice under the gutter.
func _mouldings(top: float) -> void:
	var f := _f
	match f.style:
		ParisFacades.HAUSSMANN, ParisFacades.MONUMENT:
			_slab(0.0, f.first - 0.24, _len, f.first, 0.0, 0.14, _trim, _stone)
			_slab(0.0, f.first - 0.34, _len, f.first - 0.24, 0.0, 0.07, _trim, _stone, true, false)
			for i in range(1, f.floors):
				if not _has_balcony(i):
					var y := f.first + i * f.each
					_slab(0.0, y - 0.13, _len, y + 0.02, 0.0, 0.08, _trim, _stone)
		ParisFacades.RESTORATION:
			_slab(0.0, f.first - 0.16, _len, f.first, 0.0, 0.09, _trim, _stone)
			for i in range(1, f.floors):
				_slab(0.0, f.first + i * f.each - 0.08, _len, f.first + i * f.each + 0.02, 0.0, 0.05, _trim, _stone)
		ParisFacades.INTERWAR:
			_slab(0.0, f.first - 0.2, _len, f.first, 0.0, 0.06, _trim, _stone)
	if f.floors == 0:
		return
	if f.style == ParisFacades.MODERN:
		_slab(0.0, top - 0.18, _len, top + 0.02, 0.0, 0.06, _trim, _stone)
	elif f.style == ParisFacades.OLD:
		_slab(0.0, top - 0.16, _len, top + 0.02, 0.0, 0.22, _trim, _stone)
	else:
		_slab(0.0, top - 0.16, _len, top + 0.03, 0.0, 0.42, _trim, _stone)
		_slab(0.0, top - 0.30, _len, top - 0.16, 0.0, 0.28, _trim, _stone, true, false)
		_slab(0.0, top - 0.44, _len, top - 0.30, 0.0, 0.10, _trim, _stone, true, false)


## Dormers in the steep part of the attic.
func _roof_line(top: float) -> void:
	var f := _f
	if f.rise < 2.4 or f.roof == 3 or f.style == ParisFacades.OLD or f.style == ParisFacades.MODERN or f.style == ParisFacades.MONUMENT:
		return
	var roof := ParisLook.zinc_color(f.seed_)
	for k in f.bays:
		var u := (k + 0.5) * f.bay
		if u > 1.3 and u < _len - 1.3:
			_hang("dormer", u, top + 0.10, 1.0, 1.0, -0.42, Color(roof.r, roof.g, roof.b, _seed))


# --- Ground floors --------------------------------------------------------------------------------

func _ground_floor(foot: float) -> void:
	var f := _f
	var h := f.first
	var plain := _stone
	if f.style == ParisFacades.HAUSSMANN:
		_stone = Vector2(ParisLook.LIMESTONE, GROOVED)
	if not f.shops:
		var skip := {}
		if f.door >= 0:
			skip[f.door] = true
		var w := minf(float(OPENING[f.style][0]), f.bay - 0.5)
		if f.door >= 0:
			_low_row(foot, w, f.door)
		else:
			_row(foot, h, 1.0, h - 0.8, w)
		for k in f.bays:
			if k != f.door:
				_hang(["win_plain", "win_stone", "win_stone", "win_modern", "win_grand", "win_plain"][f.style], (k + 0.5) * f.bay, 1.0,
					w / NOMINAL.x, (h - 1.8) / NOMINAL.y)
	else:
		# Shops between the door and the ends of the facade.
		var runs: Array = []
		if f.door >= 0:
			runs = [[0, f.door], [f.door + 1, f.bays]]
			_low_row(foot, -1.0, f.door)
		else:
			runs = [[0, f.bays]]
			_face(0.0, foot, _len, 0.0, 0.0, _tone, _stone)
			_face(0.0, h - 0.35, _len, h, 0.0, _tone, _stone)
		for r: Array in runs:
			var from: int = r[0]
			while from < r[1]:
				var to: int = r[1]
				var cafe: Array = []
				for c: Array in _cafes:
					if c[0] == from:
						cafe = c
					elif c[0] > from:
						to = mini(to, c[0])
				if not cafe.is_empty():
					_shop(from * f.bay, (from + cafe[1]) * f.bay, h - 0.35, cafe)
					from += cafe[1]
					continue
				var n := mini(rg.randi_range(2, 3), to - from)
				if to - from - n == 1:
					n += 1
				_shop(from * f.bay, (from + n) * f.bay, h - 0.35)
				from += n
	_stone = plain


## The ground floor's wall around a door in bay `door`, and the windows (w > 0) or shops beside it.
func _low_row(foot: float, w: float, door: int) -> void:
	var f := _f
	var h := f.first
	var c := (door + 0.5) * f.bay
	var dw := minf(1.3 if f.style == ParisFacades.OLD else 2.1, f.bay - 0.4)
	var dh := minf(h - 0.5, 3.3)
	var l := door * f.bay
	var r := l + f.bay
	_face(l, foot, c - dw * 0.5, dh, 0.0, _tone, _stone)
	_face(c + dw * 0.5, foot, r, dh, 0.0, _tone, _stone)
	_face(l, dh, r, h, 0.0, _tone, _stone)
	_door(c, dw, dh, foot)
	for side: Array in [[0.0, l, 0, door], [r, _len, door + 1, f.bays]]:
		if side[1] - side[0] < 0.01:
			continue
		if w <= 0.0:
			_face(side[0], foot, side[1], 0.0, 0.0, _tone, _stone)
			_face(side[0], h - 0.35, side[1], h, 0.0, _tone, _stone)
			continue
		_face(side[0], foot, side[1], 1.0, 0.0, _tone, _stone)
		_face(side[0], h - 0.8, side[1], h, 0.0, _tone, _stone)
		var from: float = side[0]
		for k in range(side[2], side[3]):
			var m := (k + 0.5) * f.bay
			_face(from, 1.0, m - w * 0.5, h - 0.8, 0.0, _tone, _stone)
			from = m + w * 0.5
		_face(from, 1.0, side[1], h - 0.8, 0.0, _tone, _stone)


## A pair of tall wooden doors with panels, set back in the wall.
func _door(c: float, w: float, h: float, foot: float) -> void:
	var l := c - w * 0.5
	var r := c + w * 0.5
	var paint := _door_paint(_f.seed_)
	var uv2 := Vector2(0.35, PAINTED)
	_reveal(l, foot, r, h, 0.34, _tone, _stone)
	_face(l, foot, r, h, -0.34, paint * 0.6, uv2)
	for s: float in [-1.0, 1.0]:
		var m := c + s * w * 0.25
		var half := w * 0.25 - 0.10
		for p: Array in [[0.18, 0.95], [1.10, h - 1.0], [h - 0.85, h - 0.14]]:
			_slab(m - half, p[0], m + half, p[1], -0.34, -0.30, paint, uv2)
	_slab(c - 0.05, 0.0, c + 0.05, h, -0.34, -0.29, paint, uv2)
	_slab(c + 0.09, 1.02, c + 0.14, 1.10, -0.30, -0.23, Color(0.45, 0.30, 0.10), Vector2(0.25, PAINTED))
	_slab(l - 0.05, foot, r + 0.05, 0.02, -0.34, 0.03, Color(0.32, 0.31, 0.30, _seed), Vector2(ParisLook.GRANITE, SURFACE))
	if _f.style != ParisFacades.OLD:
		_slab(l - 0.2, h, r + 0.2, h + 0.2, 0.0, 0.10, _trim, _stone)
		_slab(l - 0.2, 0.0, l, h, 0.0, 0.06, _trim, _stone)
		_slab(r, 0.0, r + 0.2, h, 0.0, 0.06, _trim, _stone)


static func _door_paint(seed_: int) -> Color:
	var k := fmod(seed_ * 0.217, 1.0)
	return Color(0.015, 0.040, 0.030) if k < 0.35 else (Color(0.012, 0.020, 0.045) if k < 0.6 else
		(Color(0.070, 0.030, 0.014) if k < 0.85 else Color(0.06, 0.06, 0.055)))


## A wooden shop front from u0 to u1, h high: posts, a panel below the glass, a sign board, often an awning.
## cafe: as in _cafes. The door of one is in the middle, where cafes.py leaves a way between the tables.
func _shop(u0: float, u1: float, h: float, cafe: Array = []) -> void:
	var paint := _shop_paint(rg.randi())
	if not cafe.is_empty():
		paint = CAFES[cafe[3]][0]
	var dark := paint * 0.7
	var uv2 := Vector2(0.42, PAINTED)
	var kind: int = rg.randi_range(0, 63) if cafe.is_empty() else cafe[2]
	var sign_foot := h - 0.62
	var l := u0 + 0.10
	var r := u1 - 0.10
	for side: Array in [[u0, l], [r, u1]]:
		_face(side[0], 0.0, side[1], h, 0.0, _tone, _stone)
	# The wood around: two posts, the board with the name, a small roof over it.
	for u: float in [l, r - 0.24]:
		_slab(u, 0.0, u + 0.24, sign_foot, -0.12, 0.08, paint, uv2)
		_slab(u + 0.05, 0.7, u + 0.19, sign_foot - 0.15, 0.08, 0.10, dark, uv2)
	_slab(l - 0.04, sign_foot, r + 0.04, h - 0.10, -0.12, 0.12, paint, uv2)
	_slab(l - 0.08, h - 0.10, r + 0.08, h, -0.12, 0.24, paint, uv2)
	# The door: at one end or in the middle.
	var width := r - l - 0.48
	var at: float = l + 0.24 + (0.5 if not cafe.is_empty() else [0.0, 0.5, 1.0][rg.randi_range(0, 2)]) * (width - 1.0)
	# What you see inside is one room, or several behind a wide front: COLOR can only hold 10 m.
	var room := (u1 - u0) / ceilf((u1 - u0) / 9.5)
	var room_at := func(u: float) -> float: return u0 + floorf((u - u0) / room) * room
	var glass := Color(room * 0.1, h * 0.1, kind / 64.0, _seed)
	for span: Array in [[l + 0.24, at], [at + 1.0, r - 0.24]]:
		if span[1] - span[0] < 0.3:
			continue
		_slab(span[0], 0.0, span[1], 0.5, -0.12, 0.05, paint, uv2)
		_slab(span[0] + 0.08, 0.10, span[1] - 0.08, 0.42, 0.05, 0.07, dark, uv2)
		var n := maxi(roundi((span[1] - span[0]) / 1.5), 1)
		var step: float = (span[1] - span[0]) / n
		for i in n:
			var a: float = span[0] + i * step
			_glass(a, 0.5, a + step, sign_foot, -0.05, room_at.call(a + step * 0.5), glass)
			if i > 0:
				_slab(a - 0.03, 0.5, a + 0.03, sign_foot, -0.05, 0.0, paint, uv2, true, false, false)
		_slab(span[0], sign_foot - 0.55, span[1], sign_foot - 0.49, -0.05, 0.0, paint, uv2, false)
	_glass(at + 0.10, 0.32, at + 0.90, sign_foot - 0.5, -0.10, room_at.call(at + 0.5), glass)
	for q: Array in [[at, 0.0, at + 0.10, sign_foot], [at + 0.90, 0.0, at + 1.0, sign_foot], [at + 0.10, 0.0, at + 0.90, 0.32], [at + 0.10, sign_foot - 0.5, at + 0.90, sign_foot]]:
		_slab(q[0], q[1], q[2], q[3], -0.10, -0.04, paint, uv2, true, false, false)
	# The name.
	var mid := (l + r) * 0.5
	var half := minf((r - l) * 0.42, 1.55)
	mb.add_quad(_p(mid - half, sign_foot + 0.06, 0.125), _p(mid + half, sign_foot + 0.06, 0.125), _p(mid + half, h - 0.14, 0.125), _p(mid - half, h - 0.14, 0.125),
		_n, Color(paint.r, paint.g, paint.b, _seed), Vector2(0.0, 0.0), Vector2(1.0, 0.0), Vector2(1.0, 1.0), Vector2(0.0, 1.0), Vector2(kind, LETTERS))
	if not cafe.is_empty():
		_awning(l, r, sign_foot - 0.02, minf(cafe[4] + 0.15, 3.1), CAFES[cafe[3]][1], kind)
	elif rg.randf() < 0.45:
		_awning(l, r, sign_foot - 0.02, rg.randf_range(0.9, 1.5), AWNINGS[rg.randi_range(0, AWNINGS.size() - 1)])


func _glass(u0: float, v0: float, u1: float, v1: float, d: float, from: float, c: Color) -> void:
	mb.add_quad(_p(u0, v0, d), _p(u1, v0, d), _p(u1, v1, d), _p(u0, v1, d), _n, c,
		Vector2(u0 - from, v0), Vector2(u1 - from, v0), Vector2(u1 - from, v1), Vector2(u0 - from, v1), Vector2(3.0 if roundi(c.b * 64.0) in ParisNames.WITH_BAR else 2.0, SHOP_GLASS))


## name_: what is written along its edge, or -1.
func _awning(l: float, r: float, v: float, reach: float, c: Color, name_ := -1) -> void:
	c.a = _seed
	var uv2 := Vector2(1.0 if name_ < 0 and rg.randf() < 0.4 else 0.0, CLOTH)
	var edge := 0.22 if name_ < 0 else 0.30
	var drop := reach * 0.42 if name_ < 0 else clampf(v - edge - 2.2, 0.15, reach * 0.42)      # people walk under it
	var n := (_n * drop + Vector3.UP * reach).normalized()
	var a := _p(l, v, 0.13)
	var b := _p(r, v, 0.13)
	var p := _p(l, v - drop, 0.13 + reach)
	var q := _p(r, v - drop, 0.13 + reach)
	var down := Vector3(0.0, -edge, 0.0)
	var w := r - l
	for s: float in [1.0, -1.0]:
		mb.add_quad(a, b, q, p, n * s, c, Vector2(0.0, 0.0), Vector2(w, 0.0), Vector2(w, 1.0), Vector2(0.0, 1.0), uv2)
		mb.add_quad(p, q, q + down, p + down, _n * s, c, Vector2(0.0, 1.0), Vector2(w, 1.0), Vector2(w, 1.2), Vector2(0.0, 1.2), uv2)
	if name_ < 0:
		return
	for i in maxi(roundi(w / 4.0), 1):
		var u := l + w * (i + 0.5) / maxi(roundi(w / 4.0), 1)
		var y := v - drop - edge * 0.5
		mb.add_quad(_p(u - 0.6, y - 0.115, 0.135 + reach), _p(u + 0.6, y - 0.115, 0.135 + reach), _p(u + 0.6, y + 0.115, 0.135 + reach), _p(u - 0.6, y + 0.115, 0.135 + reach),
			_n, c, Vector2(0.0, 0.0), Vector2(1.0, 0.0), Vector2(1.0, 1.0), Vector2(0.0, 1.0), Vector2(name_, LETTERS))


static func _shop_paint(seed_: int) -> Color:
	var colors := [Color(0.018, 0.045, 0.030), Color(0.085, 0.012, 0.012), Color(0.012, 0.022, 0.060), Color(0.016, 0.016, 0.016),
		Color(0.10, 0.045, 0.018), Color(0.30, 0.27, 0.20), Color(0.22, 0.05, 0.02), Color(0.03, 0.09, 0.10)]
	return colors[absi(seed_) % colors.size()]


# --- The meshes that repeat -----------------------------------------------------------------------

## Makes them; call it on the main thread first. In all of them x runs along the wall, y up from the foot
## of the opening, z out of the wall. COLOR.a = 0: takes the colour of the instance (custom data).
static func make_modules() -> void:
	_shade_material = StandardMaterial3D.new()
	_shade_material.cull_mode = BaseMaterial3D.CULL_DISABLED
	if not _modules.is_empty():
		return
	var made := {}
	var models := ParisMap.read("things.bin")
	for i in KINDS.size() - 1:
		made[KINDS[i]] = ParisChunks.static_mesh(models, str(i))
	made["shrub"] = Look.thing_mesh("bush")
	made["plate"] = _plate()
	for depth: Array in [["win_plain", 0.24], ["win_stone", 0.29], ["win_modern", 0.14], ["win_grand", 0.40]]:
		var b := _module()
		var w := NOMINAL.x * 0.5
		var h := NOMINAL.y
		var own := Color(0.333, 0.333, 0.333, 0.0)
		var stone := Vector2(ParisLook.CONCRETE if depth[0] == "win_modern" else (ParisLook.PLASTER if depth[0] == "win_plain" else ParisLook.LIMESTONE), SURFACE)
		b._reveal(-w, 0.0, w, h, depth[1], own, stone)
		b.mb.add_quad(b._p(-w, 0.0, -depth[1]), b._p(w, 0.0, -depth[1]), b._p(w, h, -depth[1]), b._p(-w, h, -depth[1]), Vector3.BACK,
			Color(NOMINAL.x * 0.1, NOMINAL.y * 0.1, 0.0, 1.0), Vector2.ZERO, Vector2(NOMINAL.x, 0.0), NOMINAL, Vector2(0.0, NOMINAL.y),
			Vector2(1.0 if depth[0] == "win_modern" else 0.0, PANE))
		b._slab(-w - 0.06, -0.09, w + 0.06, 0.0, 0.0, 0.10, own, stone)
		if depth[0] == "win_stone" or depth[0] == "win_grand":
			var rim := 0.16 if depth[0] == "win_stone" else 0.25
			b._slab(-w - rim, 0.0, -w, h, 0.0, 0.05, own, stone, true, false, false)
			b._slab(w, 0.0, w + rim, h, 0.0, 0.05, own, stone, true, false, false)
			b._slab(-w - rim, h, w + rim, h + rim, 0.0, 0.05, own, stone, true, false, false)
			b._slab(-w - rim - 0.08, h + rim, w + rim + 0.08, h + rim + 0.12, 0.0, 0.17, own, stone)
			b._slab(-0.10, h - 0.02, 0.10, h + rim, 0.05, 0.09, own, stone)
		made[depth[0]] = b.mb.commit(null, ParisLook.material())

	var s := _module()
	for side: float in [-1.0, 1.0]:
		var c := side * NOMINAL.x
		s._slab(c - NOMINAL.x * 0.5 + 0.04, 0.02, c + NOMINAL.x * 0.5 - 0.04, NOMINAL.y - 0.02, 0.03, 0.07, Color(1.0, 1.0, 1.0, 0.0), Vector2(0.7, LOUVERS))
	made["shutters"] = s.mb.commit(null, ParisLook.material())

	var k := _module()
	var own_ := Color(0.333, 0.333, 0.333, 0.0)
	var lime := Vector2(ParisLook.LIMESTONE, SURFACE)
	k._slab(-0.11, -0.16, 0.11, 0.0, 0.0, 0.52, own_, lime, true, false)
	k._slab(-0.11, -0.34, 0.11, -0.16, 0.0, 0.34, own_, lime, true, false)
	k._slab(-0.10, -0.55, 0.10, -0.34, 0.0, 0.17, own_, lime, true, false)
	made["bracket"] = k.mb.commit(null, ParisLook.material())

	for fancy in 2:
		var r := _module()
		var w := RAIL_WIDTH * 0.5
		var kind := Vector2(RAIL_HEIGHT, fancy)
		r.mb.add_quad(Vector3(-w, 0.0, 0.11), Vector3(w, 0.0, 0.11), Vector3(w, RAIL_HEIGHT, 0.11), Vector3(-w, RAIL_HEIGHT, 0.11), Vector3.BACK, Color.BLACK,
			Vector2(0.0, 0.0), Vector2(RAIL_WIDTH, 0.0), Vector2(RAIL_WIDTH, RAIL_HEIGHT), Vector2(0.0, RAIL_HEIGHT), kind)
		for x: float in [-w, w]:
			r.mb.add_quad(Vector3(x, 0.0, 0.0), Vector3(x, 0.0, 0.11), Vector3(x, RAIL_HEIGHT, 0.11), Vector3(x, RAIL_HEIGHT, 0.0), Vector3.RIGHT, Color.BLACK,
				Vector2(0.0, 0.0), Vector2(0.11, 0.0), Vector2(0.11, RAIL_HEIGHT), Vector2(0.0, RAIL_HEIGHT), kind)
		made["rail_fancy" if fancy == 1 else "rail_plain"] = r.mb.commit(null, ParisLook.iron_material())

	# A dormer: a window in a zinc box that reaches back into the slope.
	var d := _module()
	var zinc := Color(0.333, 0.333, 0.333, 0.0)
	var sheet := Vector2(ParisLook.ZINC, SURFACE)
	var dw := 0.62
	var dh := 1.85
	var white := Color(0.40, 0.39, 0.36, 1.0)
	var paint := Vector2(0.6, PAINTED)
	d._slab(-dw, 0.0, dw, dh, -1.5, -0.06, zinc, sheet, true, false, false)
	d._slab(-dw - 0.10, dh, dw + 0.10, dh + 0.10, -1.6, 0.10, zinc, sheet)
	d._slab(-dw - 0.02, 0.0, -dw + 0.14, dh, -0.10, 0.0, white, paint)
	d._slab(dw - 0.14, 0.0, dw + 0.02, dh, -0.10, 0.0, white, paint)
	d._slab(-dw, dh - 0.16, dw, dh, -0.10, 0.0, white, paint)
	d._slab(-dw - 0.05, 0.0, dw + 0.05, 0.10, -0.10, 0.06, zinc, sheet)
	var pw := dw - 0.14
	d.mb.add_quad(d._p(-pw, 0.10, -0.045), d._p(pw, 0.10, -0.045), d._p(pw, dh - 0.16, -0.045), d._p(-pw, dh - 0.16, -0.045), Vector3.BACK,
		Color(pw * 0.2, (dh - 0.26) * 0.1, 0.0, 1.0), Vector2.ZERO, Vector2(pw * 2.0, 0.0), Vector2(pw * 2.0, dh - 0.26), Vector2(0.0, dh - 0.26), Vector2(0.0, PANE))
	made["dormer"] = d.mb.commit(null, ParisLook.material())

	# A chimney pot of red clay.
	var p := MeshBuilder.new()
	var clay := Color(0.30, 0.115, 0.055, 1.0)
	for i in 8:
		var a0 := i * TAU / 8.0
		var a1 := (i + 1) * TAU / 8.0
		var d0 := Vector3(cos(a0), 0.0, sin(a0))
		var d1 := Vector3(cos(a1), 0.0, sin(a1))
		var n := (d0 + d1).normalized()
		p.add_quad(d0 * 0.13, d1 * 0.13, d1 * 0.10 + Vector3.UP * 0.55, d0 * 0.10 + Vector3.UP * 0.55, n, clay, NONE, NONE, NONE, NONE, Vector2(0.9, PAINTED))
		p.add_tri(d0 * 0.10 + Vector3.UP * 0.55, d1 * 0.10 + Vector3.UP * 0.55, Vector3(0.0, 0.5, 0.0), Vector3.UP, clay * 0.15, NONE, NONE, NONE, Vector2(0.9, PAINTED))
	made["pot"] = p.commit(null, ParisLook.material())
	_modules = made


static func _module() -> ParisDetail:
	var b := ParisDetail.new(MeshBuilder.new(), null)
	b._set_wall(Vector3.ZERO, Vector3.RIGHT, Vector3.BACK, 1.0)
	return b
