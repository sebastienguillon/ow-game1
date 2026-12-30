class_name City
extends RefCounted
## Deterministic city layout: roads, zones, buildings and trees.
##
## Everything is computed from grid coordinates and SEED. A chunk that streams back
## in is rebuilt identically, which is what lets the map grow very large. The only
## stored thing is one byte per block (its zone). World axes: +X east, +Z south,
## +Y up. Roads run along every multiple of BLOCK on both axes; the squares between
## them are city blocks. Traffic drives on the right.
##
## Chunks are built on worker threads, so nothing here may write to shared state
## once configure() has run.

enum Zone { DOWNTOWN, MIDTOWN, RESIDENTIAL, INDUSTRIAL, PARK }

const SEED := 20261221

const BLOCK := 100.0                       ## Distance between road centerlines (m).
const ROAD_HALF := 7.0                     ## Half road width: two 3.5 m lanes each way.
const LANE_W := 3.5
const SIDEWALK := 4.0
const CURB_H := 0.15
const DEFAULT_HALF_BLOCKS := 20            ## Map size: blocks from the center to the coast (20 = 4 x 4 km).
const CENTER_HALF_BLOCKS := 20             ## The hand-placed part of the city; stays the same on any map.
const PROMENADE := 24.0                    ## From the outer ring road to the sea.
const CHUNK := 200.0                       ## Streaming chunk: 2 x 2 blocks.
const LOT_INSET := ROAD_HALF + SIDEWALK    ## Road centerline to building lot.
const LOT_SIZE := BLOCK - 2.0 * LOT_INSET  ## 78 m.

## Surface styles, read by city.gdshader from UV2.y.
const S_OFFICE := 0.0
const S_APARTMENT := 1.0
const S_INDUSTRIAL := 2.0
const S_HOUSE := 3.0
const S_ROOF := 4.0
const S_ROOF_TILES := 5.0
const S_SIDEWALK := 6.0
const S_GRASS := 7.0
const S_CONCRETE := 8.0

## Hand-placed dense centers: [x, z, radius, strength]. Maps larger than the default
## get more of them, see _extra_cores().
const CORES := [
	[-350.0, -450.0, 650.0, 1.0],    # downtown
	[950.0, 750.0, 420.0, 0.8],      # uptown
	[-1100.0, 900.0, 450.0, 0.45],   # old town
]
const CENTRAL_PARK := Rect2i(2, -8, 3, 4)

const OFFICE_COLORS := [
	Color(0.55, 0.6, 0.66), Color(0.42, 0.47, 0.52), Color(0.72, 0.72, 0.7),
	Color(0.32, 0.38, 0.45), Color(0.62, 0.57, 0.5), Color(0.5, 0.56, 0.6),
]
const APT_COLORS := [
	Color(0.62, 0.38, 0.3), Color(0.74, 0.64, 0.52), Color(0.56, 0.5, 0.46),
	Color(0.82, 0.78, 0.7), Color(0.5, 0.32, 0.27), Color(0.68, 0.68, 0.64),
]
const HOUSE_COLORS := [
	Color(0.9, 0.86, 0.76), Color(0.72, 0.8, 0.86), Color(0.92, 0.84, 0.6),
	Color(0.78, 0.84, 0.72), Color(0.88, 0.7, 0.62), Color(0.95, 0.95, 0.92),
]
const ROOF_COLORS := [
	Color(0.48, 0.2, 0.15), Color(0.3, 0.3, 0.33), Color(0.4, 0.28, 0.22), Color(0.24, 0.27, 0.32),
]
const INDUSTRIAL_COLORS := [
	Color(0.6, 0.62, 0.6), Color(0.45, 0.52, 0.58), Color(0.66, 0.6, 0.5), Color(0.52, 0.5, 0.48),
]
const TREE_COLORS := [
	Color(0.24, 0.42, 0.16), Color(0.3, 0.48, 0.18), Color(0.2, 0.36, 0.17), Color(0.36, 0.5, 0.2),
]

static var paris: ParisMap                 ## The real Paris instead of the city below; null for the latter.
static var half_blocks := DEFAULT_HALF_BLOCKS
static var half_extent := DEFAULT_HALF_BLOCKS * BLOCK        ## The outer ring road.
static var coast := DEFAULT_HALF_BLOCKS * BLOCK + PROMENADE  ## The land ends here; then the sea.
static var _cores: Array = CORES
static var _zones := PackedByteArray()     ## Zone of every block, row by row.


## Sets the map size and computes the zone map. Call before building any chunk
## (block_zone() does it with the default size if nobody has).
static func configure(blocks := DEFAULT_HALF_BLOCKS) -> void:
	half_blocks = blocks
	half_extent = blocks * BLOCK
	coast = half_extent + PROMENADE
	_cores = CORES + _extra_cores()
	var rows: Array[PackedByteArray] = []
	rows.resize(blocks * 2)
	var job := WorkerThreadPool.add_group_task(func(i: int) -> void: rows[i] = _zone_row(i - blocks),
		rows.size(), -1, true, "City zones")
	WorkerThreadPool.wait_for_group_task_completion(job)
	var zones := PackedByteArray()
	for row in rows:
		zones.append_array(row)
	_zones = zones


static func _zone_row(z: int) -> PackedByteArray:
	var row := PackedByteArray()
	row.resize(half_blocks * 2)
	for i in half_blocks * 2:
		row[i] = _compute_zone(Vector2i(i - half_blocks, z))
	return row


## District centers for maps larger than the hand-placed area: about one per
## 2.5 x 2.5 km, kept far enough out to leave the original city untouched.
static func _extra_cores() -> Array:
	var out: Array = []
	var cell := 2500.0
	var n := ceili(half_extent / cell)
	for cz in range(-n, n):
		for cx in range(-n, n):
			var r := rng(cx, cz, 77)
			var x := (cx + r.randf_range(0.25, 0.75)) * cell
			var z := (cz + r.randf_range(0.25, 0.75)) * cell
			var radius := r.randf_range(350.0, 800.0)
			var strength := r.randf_range(0.4, 1.0)
			var from_center := maxf(absf(x), absf(z))
			if from_center > CENTER_HALF_BLOCKS * BLOCK + radius * 2.2 and from_center < half_extent:
				out.append([x, z, radius, strength])
	return out


## The zone map: one byte per block, half_blocks * 2 per row.
static func zone_map() -> PackedByteArray:
	if _zones.is_empty():
		configure(half_blocks)
	return _zones


# --- Hashing ---------------------------------------------------------------

static func _mix(x: int) -> int:
	x &= 0xFFFFFFFF
	x = ((x ^ (x >> 16)) * 0x45D9F3B) & 0xFFFFFFFF
	x = ((x ^ (x >> 16)) * 0x45D9F3B) & 0xFFFFFFFF
	return (x ^ (x >> 16)) & 0xFFFFFFFF


static func hash3(a: int, b: int, c: int) -> int:
	var h := _mix(SEED)
	h = _mix(h ^ (a & 0xFFFFFFFF))
	h = _mix(h ^ (b & 0xFFFFFFFF))
	h = _mix(h ^ (c & 0xFFFFFFFF))
	return h


## A random generator that always gives the same sequence for the same inputs.
static func rng(a: int, b: int, c: int) -> RandomNumberGenerator:
	var r := RandomNumberGenerator.new()
	r.seed = hash3(a, b, c)
	return r


## Smooth value noise in [0, 1] with 300 m cells.
static func noise2(x: float, z: float) -> float:
	var gx := x / 300.0
	var gz := z / 300.0
	var ix := floori(gx)
	var iz := floori(gz)
	var fx := gx - ix
	var fz := gz - iz
	fx = fx * fx * (3.0 - 2.0 * fx)
	fz = fz * fz * (3.0 - 2.0 * fz)
	var a := hash3(ix, iz, 99) / 4294967295.0
	var b := hash3(ix + 1, iz, 99) / 4294967295.0
	var c := hash3(ix, iz + 1, 99) / 4294967295.0
	var d := hash3(ix + 1, iz + 1, 99) / 4294967295.0
	return lerpf(lerpf(a, b, fx), lerpf(c, d, fx), fz)


# --- Grid ------------------------------------------------------------------

static func block_valid(b: Vector2i) -> bool:
	return b.x >= -half_blocks and b.x < half_blocks and b.y >= -half_blocks and b.y < half_blocks


static func intersection_valid(i: Vector2i) -> bool:
	return absi(i.x) <= half_blocks and absi(i.y) <= half_blocks


static func intersection_pos(i: Vector2i) -> Vector3:
	return Vector3(i.x * BLOCK, 0.0, i.y * BLOCK)


static func block_of(p: Vector3) -> Vector2i:
	return Vector2i(floori(p.x / BLOCK), floori(p.z / BLOCK))


static func block_center(b: Vector2i) -> Vector3:
	return Vector3((b.x + 0.5) * BLOCK, 0.0, (b.y + 0.5) * BLOCK)


static func chunk_of(p: Vector3) -> Vector2i:
	return Vector2i(floori(p.x / CHUNK), floori(p.z / CHUNK))


static func chunk_has_land(c: Vector2i) -> bool:
	if paris != null:
		return paris.has_chunk(c)
	var x0 := c.x * CHUNK
	var z0 := c.y * CHUNK
	return x0 < coast and x0 + CHUNK > -coast and z0 < coast and z0 + CHUNK > -coast


## Lane 0 is next to the centerline, lane 1 next to the curb.
static func lane_offset(lane: int) -> float:
	return LANE_W * (0.5 + lane)


static func dir3(d: Vector2i) -> Vector3:
	return Vector3(d.x, 0.0, d.y)


## The right-hand side when driving along `d` (traffic keeps right).
static func right3(d: Vector2i) -> Vector3:
	return Vector3(-d.y, 0.0, d.x)


static func right_of(d: Vector2i) -> Vector2i:
	return Vector2i(-d.y, d.x)


static func left_of(d: Vector2i) -> Vector2i:
	return Vector2i(d.y, -d.x)


## The whole map, x and z.
static func area() -> Rect2:
	return Rect2(paris.corner, paris.size) if paris != null else Rect2(-coast, -coast, coast * 2.0, coast * 2.0)


static func is_on_land(x: float, z: float) -> bool:
	return absf(x) < coast and absf(z) < coast


## Height of the walkable surface (roads at 0, sidewalks at CURB_H).
static func ground_height(x: float, z: float) -> float:
	if paris != null:
		return paris.ground_height(x, z)
	if not is_on_land(x, z):
		return -1.2
	if absf(x) > half_extent + ROAD_HALF or absf(z) > half_extent + ROAD_HALF:
		return CURB_H  # coastal promenade
	var lx := x - floorf(x / BLOCK) * BLOCK
	var lz := z - floorf(z / BLOCK) * BLOCK
	var on_slab := lx > ROAD_HALF and lx < BLOCK - ROAD_HALF and lz > ROAD_HALF and lz < BLOCK - ROAD_HALF
	return CURB_H if on_slab else 0.0


## The nearest drivable lane: {"pos": Vector3, "dir": Vector3, "sidewalk": Vector3}.
static func nearest_lane(p: Vector3) -> Dictionary:
	if paris != null:
		return paris.nearest_lane(p)
	var cx := clampf(p.x, -half_extent, half_extent)
	var cz := clampf(p.z, -half_extent, half_extent)
	var ix := clampi(roundi(cx / BLOCK), -half_blocks, half_blocks)
	var iz := clampi(roundi(cz / BLOCK), -half_blocks, half_blocks)
	if absf(cx - ix * BLOCK) < absf(cz - iz * BLOCK):
		# Road along Z: drive south, whose right-hand side is -X.
		var x := ix * BLOCK
		return {
			"pos": Vector3(x - lane_offset(1), 0.0, cz),
			"dir": Vector3.BACK,
			"sidewalk": Vector3(x - (ROAD_HALF + SIDEWALK * 0.6), CURB_H, cz),
		}
	var z := iz * BLOCK
	return {
		"pos": Vector3(cx, 0.0, z + lane_offset(1)),
		"dir": Vector3.RIGHT,
		"sidewalk": Vector3(cx, CURB_H, z + ROAD_HALF + SIDEWALK * 0.6),
	}


## Where people walk, as close to `p` as possible.
static func nearest_sidewalk(p: Vector3) -> Vector3:
	if paris != null:
		return paris.nearest_sidewalk(p)
	return nearest_lane(p)["sidewalk"]


# --- Zoning ----------------------------------------------------------------

static func density(x: float, z: float) -> float:
	var d := 0.0
	for c in _cores:
		var dist := Vector2(x - c[0], z - c[1]).length() / float(c[2])
		d = maxf(d, exp(-dist * dist) * float(c[3]))
	return d + (noise2(x, z) - 0.5) * 0.18


static func block_zone(b: Vector2i) -> int:
	if not block_valid(b):
		return -1
	if _zones.is_empty():
		configure(half_blocks)
	return _zones[(b.y + half_blocks) * half_blocks * 2 + b.x + half_blocks]


static func _compute_zone(b: Vector2i) -> int:
	if CENTRAL_PARK.has_point(b):
		return Zone.PARK
	var r := rng(b.x, b.y, 11)
	var c := block_center(b)
	var d := density(c.x, c.z)
	if r.randf() < 0.045 and d < 0.7:
		return Zone.PARK
	if b.x <= 4 - half_blocks and d < 0.35:
		return Zone.INDUSTRIAL  # docks on the west coast
	if b.y >= half_blocks - 4 and b.x < 2 and d < 0.35:
		return Zone.INDUSTRIAL  # and along the south-west shore
	if d > 0.52:
		return Zone.DOWNTOWN
	if d > 0.2:
		return Zone.MIDTOWN
	return Zone.RESIDENTIAL


# --- Buildings ---------------------------------------------------------------

## The buildings of a block. Each is a Dictionary:
## min, max (Vector3 world-space box), style, color, seed, rise (of a house's gable roof, 0 if
## flat), roof_color, ridge_x, collide.
static func block_buildings(b: Vector2i) -> Array:
	var out: Array = []
	var zone := block_zone(b)
	if zone < 0 or zone == Zone.PARK:
		return out
	var rg := rng(b.x, b.y, 23)
	var lot := Rect2(b.x * BLOCK + LOT_INSET, b.y * BLOCK + LOT_INSET, LOT_SIZE, LOT_SIZE)
	var c := lot.get_center()
	var dens := clampf(density(c.x, c.y), 0.0, 1.0)
	match zone:
		Zone.DOWNTOWN:
			_downtown(lot, dens, rg, out)
		Zone.MIDTOWN:
			_midtown(lot, dens, rg, out)
		Zone.INDUSTRIAL:
			_industrial(lot, rg, out)
		Zone.RESIDENTIAL:
			if rg.randf() < 0.18:
				_midtown(lot, 0.0, rg, out)
			else:
				_houses(lot, rg, out)
	return out


static func _pick(arr: Array, rg: RandomNumberGenerator) -> Color:
	return arr[rg.randi_range(0, arr.size() - 1)]


static func _box(r: Rect2, y0: float, y1: float, style: float, col: Color, rg: RandomNumberGenerator,
		collide := true) -> Dictionary:
	return {
		"min": Vector3(r.position.x, y0, r.position.y),
		"max": Vector3(r.end.x, y1, r.end.y),
		"style": style, "color": col, "seed": rg.randf(),
		"rise": 0.0, "roof_color": col.darkened(0.35), "ridge_x": true,
		"collide": collide,
	}


## Binary space partition of a lot into parcels.
static func _split(r: Rect2, min_size: float, depth: int, rg: RandomNumberGenerator, out: Array) -> void:
	var can_x := r.size.x >= min_size * 2.0
	var can_z := r.size.y >= min_size * 2.0
	if depth <= 0 or not (can_x or can_z):
		out.append(r)
		return
	var split_x := can_x and (not can_z or r.size.x > r.size.y or (r.size.x == r.size.y and rg.randf() < 0.5))
	var t := rg.randf_range(0.35, 0.65)
	if split_x:
		var w := clampf(r.size.x * t, min_size, r.size.x - min_size)
		_split(Rect2(r.position, Vector2(w, r.size.y)), min_size, depth - 1, rg, out)
		_split(Rect2(r.position + Vector2(w, 0.0), Vector2(r.size.x - w, r.size.y)), min_size, depth - 1, rg, out)
	else:
		var h := clampf(r.size.y * t, min_size, r.size.y - min_size)
		_split(Rect2(r.position, Vector2(r.size.x, h)), min_size, depth - 1, rg, out)
		_split(Rect2(r.position + Vector2(0.0, h), Vector2(r.size.x, r.size.y - h)), min_size, depth - 1, rg, out)


static func _rooftop(r: Rect2, y: float, rg: RandomNumberGenerator, out: Array) -> void:
	if r.size.x < 8.0 or r.size.y < 8.0:
		return
	for i in rg.randi_range(0, 3):
		var w := rg.randf_range(2.0, minf(6.0, r.size.x * 0.4))
		var d := rg.randf_range(2.0, minf(6.0, r.size.y * 0.4))
		var x := rg.randf_range(r.position.x + 1.0, r.end.x - 1.0 - w)
		var z := rg.randf_range(r.position.y + 1.0, r.end.y - 1.0 - d)
		var col := Color(0.62, 0.62, 0.6) if rg.randf() < 0.7 else Color(0.45, 0.42, 0.38)
		out.append(_box(Rect2(x, z, w, d), y, y + rg.randf_range(1.2, 3.2), S_CONCRETE, col, rg, false))


static func _downtown(lot: Rect2, dens: float, rg: RandomNumberGenerator, out: Array) -> void:
	var parcels: Array = []
	_split(lot, 24.0, 2, rg, parcels)
	for p: Rect2 in parcels:
		var r := p.grow(-rg.randf_range(1.0, 3.0))
		var h := rg.randf_range(28.0, 70.0) + 150.0 * pow(rg.randf(), 2.0) * dens
		var style := S_OFFICE if rg.randf() < 0.75 else S_APARTMENT
		var col := _pick(OFFICE_COLORS if style == S_OFFICE else APT_COLORS, rg)
		if h > 55.0 and rg.randf() < 0.6 and minf(r.size.x, r.size.y) > 18.0:
			var podium := rg.randf_range(8.0, 16.0)
			out.append(_box(r, CURB_H, CURB_H + podium, style, col.darkened(0.1), rg))
			var tower := r.grow(-rg.randf_range(3.0, 6.0))
			out.append(_box(tower, CURB_H + podium, CURB_H + h, style, col, rg))
			_rooftop(tower, CURB_H + h, rg, out)
		else:
			out.append(_box(r, CURB_H, CURB_H + h, style, col, rg))
			_rooftop(r, CURB_H + h, rg, out)


static func _midtown(lot: Rect2, dens: float, rg: RandomNumberGenerator, out: Array) -> void:
	var parcels: Array = []
	_split(lot, 15.0, 3, rg, parcels)
	for p: Rect2 in parcels:
		var r := p.grow(-rg.randf_range(0.3, 1.5))
		var h := rg.randf_range(9.0, 24.0) + 28.0 * dens * rg.randf()
		var style := S_APARTMENT if rg.randf() < 0.7 else S_OFFICE
		var col := _pick(APT_COLORS if style == S_APARTMENT else OFFICE_COLORS, rg)
		out.append(_box(r, CURB_H, CURB_H + h, style, col, rg))
		if rg.randf() < 0.5:
			_rooftop(r, CURB_H + h, rg, out)


static func _industrial(lot: Rect2, rg: RandomNumberGenerator, out: Array) -> void:
	var parcels: Array = []
	_split(lot, 24.0, 2, rg, parcels)
	for p: Rect2 in parcels:
		var r := p.grow(-rg.randf_range(3.0, 7.0))
		var h := rg.randf_range(6.0, 13.0)
		out.append(_box(r, CURB_H, CURB_H + h, S_INDUSTRIAL, _pick(INDUSTRIAL_COLORS, rg), rg))
		_rooftop(r, CURB_H + h, rg, out)


static func _houses(lot: Rect2, rg: RandomNumberGenerator, out: Array) -> void:
	var depth := 24.0
	var x0 := lot.position.x
	var z0 := lot.position.y
	var x1 := lot.end.x
	var z1 := lot.end.y
	var mid := lot.size.y - 2.0 * depth
	_house_row(Vector2(x0, z0), Vector2.RIGHT, Vector2.DOWN, lot.size.x, depth, rg, out)  # north edge
	_house_row(Vector2(x0, z1), Vector2.RIGHT, Vector2.UP, lot.size.x, depth, rg, out)    # south edge
	_house_row(Vector2(x0, z0 + depth), Vector2.DOWN, Vector2.RIGHT, mid, depth, rg, out)  # west edge
	_house_row(Vector2(x1, z0 + depth), Vector2.DOWN, Vector2.LEFT, mid, depth, rg, out)   # east edge


## Houses side by side along a street edge, set back behind a front yard.
static func _house_row(start: Vector2, along: Vector2, inward: Vector2, length: float, depth: float,
		rg: RandomNumberGenerator, out: Array) -> void:
	var pos := 0.0
	while pos + 11.0 <= length:
		var w := minf(rg.randf_range(12.0, 17.0), length - pos)
		var hw := w - rg.randf_range(2.5, 4.0)
		var hd := rg.randf_range(8.0, 11.0)
		var setback := rg.randf_range(3.5, 6.0)
		var center := pos + w * 0.5
		var a := start + along * (center - hw * 0.5) + inward * setback
		var b := start + along * (center + hw * 0.5) + inward * (setback + hd)
		var r := Rect2(Vector2(minf(a.x, b.x), minf(a.y, b.y)), (a - b).abs())
		var walls := rg.randf_range(3.0, 6.2)
		var house := _box(r, CURB_H, CURB_H + walls, S_HOUSE, _pick(HOUSE_COLORS, rg), rg)
		house["rise"] = rg.randf_range(1.8, 3.0)
		house["roof_color"] = _pick(ROOF_COLORS, rg)
		house["ridge_x"] = absf(along.x) > 0.5  # ridge parallel to the street
		out.append(house)
		pos += w


# --- Trees -----------------------------------------------------------------

## Trees of a block: Array of {"pos": Vector3, "scale": float, "yaw": float, "color": Color}.
## Those along the street also have "edge" and "u", see StreetLayout.
static func block_trees(b: Vector2i) -> Array:
	var out: Array = []
	var zone := block_zone(b)
	if zone < 0:
		return out
	var rg := rng(b.x, b.y, 31)
	var x0 := b.x * BLOCK
	var z0 := b.y * BLOCK
	if zone == Zone.MIDTOWN or zone == Zone.RESIDENTIAL or zone == Zone.PARK:
		var spacing := rg.randf_range(13.0, 18.0)
		var s := ROAD_HALF + 8.0
		while s < BLOCK - ROAD_HALF - 8.0:
			for spot: Array in [[0, s], [2, BLOCK - s], [3, BLOCK - s], [1, s]]:
				var edge: int = spot[0]
				var u := StreetLayout.clear_of_posts(spot[1])
				var t := _tree(StreetLayout.spot(b, edge, u, StreetLayout.TREE_SIDE), rg)
				t["edge"] = edge
				t["u"] = u
				out.append(t)
			s += spacing
	if zone == Zone.PARK:
		var placed: Array = []
		for i in rg.randi_range(28, 45):
			var p := Vector3(rg.randf_range(x0 + LOT_INSET + 3.0, x0 + BLOCK - LOT_INSET - 3.0), CURB_H,
				rg.randf_range(z0 + LOT_INSET + 3.0, z0 + BLOCK - LOT_INSET - 3.0))
			var ok := StreetLayout.off_the_paths(b, p, 2.4)
			for q: Vector3 in placed:
				if q.distance_to(p) < 5.5:
					ok = false
					break
			if ok:
				placed.append(p)
				out.append(_tree(p, rg))
	elif zone == Zone.RESIDENTIAL:
		var inner := LOT_INSET + 26.0
		for i in rg.randi_range(2, 5):
			var p := Vector3(rg.randf_range(x0 + inner, x0 + BLOCK - inner), CURB_H,
				rg.randf_range(z0 + inner, z0 + BLOCK - inner))
			out.append(_tree(p, rg))
	return out


static func _tree(p: Vector3, rg: RandomNumberGenerator) -> Dictionary:
	return {"pos": p, "scale": rg.randf_range(0.8, 1.3), "yaw": rg.randf() * TAU, "color": _pick(TREE_COLORS, rg)}
