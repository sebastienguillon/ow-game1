class_name ParisMap
extends RefCounted
## Paris in 1984, from the Bois de Boulogne to the Bois de Vincennes and from Saint-Ouen to Gentilly, at true size.
##
## Everything comes from the files that tools/paris/bake.py makes out of public survey data. City asks
## this class instead of its own rules when `City.paris` is set. Positions: x east, z south, y above
## the street level of the quays, in meters.

const FOLDER := "res://assets/paris/"
const START := Vector3(106.0, 0.0, 107.0)     ## Where the player stands at first: on the square before Notre-Dame.
const START_CAR := Vector3(107.0, 0.0, 99.2)  ## And their car, at the curb, pointing west.
const START_VIEW := Vector3(238.0, 0.0, 133.0)
const LAMP_CELL := 40.0
const STREET_CELL := 4.0
## The dam of Suresnes: from this x on, the Seine's upper level begins at this z, and the lower one lies north of it (at Neuilly and Levallois). The same numbers as in
## tools/paris/ground.py.
const WEIR := [[-40000.0, -1965.0], [-8197.0, -1949.0], [-8177.0, -1934.0], [-8157.0, -1918.0], [-8137.0, -1908.0], [-8075.0, -1866.0], [-8060.0, -1833.0], [-5700.0, -3700.0]]
const UPPER := -1.0
const LOWER := -4.3
static var RIVER := _reaches()            ## The water in rectangles with their level. The first is the one through the city.
const RING_ROAD := "Boulevard Périphérique"
## Its water leaves out what lies deeper: the open pit of the Halles, the ring road's underpasses at the Porte Dauphine and at Bercy,
## the A13 tunnel in Boulogne, and the sunken quays at Pont de Saint-Cloud and Pont de Sèvres.
const DRY: Array[Rect2] = [
	Rect2(28.0, -878.0, 112.0, 117.0),
	Rect2(-4888.0, -2672.0, 72.0, 188.0),
	Rect2(3180.0, 2998.0, 42.0, 54.0),
	Rect2(3222.0, 3020.0, 70.0, 75.0),
	Rect2(-8180.0, 588.0, 575.0, 52.0),
	Rect2(-8674.0, 2620.0, 32.0, 48.0),
	Rect2(-8580.0, 2834.0, 34.0, 24.0),
	Rect2(-8566.0, 2858.0, 32.0, 22.0),
]
const NEAR := 450.0                       ## Sheets of the ground this close to the player are loaded ahead (m)...
const GONE := 900.0                       ## ...and those further away than this are let go.
const STONE := 0                          ## What one walks on, see floor_at().
const GRAVEL := 1
const GRASS := 2
const CLIP_N := 3                         ## 3 x 3 sheets of 1 m/px street height/lamp clipmap (~28.8 MB VRAM).
const FAR_SCALE := 4                      ## Citywide street overview resolution (m/px), see tools/paris/overview.py.
const PLAN_SCALE := 2                     ## Resolution of the minimap's picture (m/px).
const NOWHERE := Vector2i(1 << 30, 0)

const DETAIL_CACHE_MAX := 12              ## Bounded cache of detail-only chunk slices between ParisChunks and ParisDetail.
static var _detail_lock := Mutex.new()
static var _detail_cache := {}            ## Vector2i -> Dictionary (walls/homes/cafes/pots/rails/things/trees)
static var _detail_order: Array[Vector2i] = []

var corner := Vector2.ZERO                ## North-west corner of the rectangle around the map. The map itself has steps and corners: see holds().
var size := Vector2.ZERO                  ## Its width (x) and depth (z).
var around := Vector2i.ZERO               ## Squares of the city beyond it, see ParisAround.
var street: Texture2D                     ## Smooth height of the streets and lamp light, 1 m/px 3 x 3 toroidal clipmap (GPU only).
var street_far: ImageTexture              ## Citywide 4 m/px overview beyond the 3 x 3 clipmap (GPU only).
var roads: ParisRoads
var rails: Array[RailLine] = []           ## The lines that trains run on.
var railway := {}                         ## The main lines (railway.bin), for Railway.
var edge: ParisEdge                       ## What lies beyond the map.
var signals := PackedFloat32Array()       ## Traffic lights, see ParisSignals.
var guests := PackedFloat32Array()        ## Of the cafes, see CafeGuests.
var plan: ImageTexture                    ## For the minimap, 2 m per pixel, BC1 compressed with mipmaps (GPU only).
var _street_at := PackedByteArray()       ## In which street a place is: the number of its name, from 1 (16 bit).
var _streets := PackedStringArray()
var _lamp_data := PackedFloat32Array()    ## Flat lamp records: x, y, z, strength.
var _lamp_grid: SpatialGrid               ## Flat CSR spatial grid of float offsets into `_lamp_data`.
var landmarks := 0                        ## Files with famous buildings.
var _keys := {}                           ## Vector2i -> true, the chunks there are.
var _ground: Array[PackedByteArray] = []  ## Height to stand on, every 50 cm, in cm (16 bit): one array for each sheet of the map, row by row. Empty: not loaded.
var _floor: Array[PackedByteArray] = []   ## What one walks on, every meter, by sheet as well.
var _coming := {}                         ## Sheets being read ahead: number -> task.
var _read: Array[Dictionary] = []         ## What those tasks found.
var _followed := Vector3(INF, 0.0, 0.0)   ## Where the player was when follow() last looked.
var _sheet := Vector2i.ONE                ## Heights per sheet (50 cm). Each has one more row and column, the first ones of its neighbours.
var _sheet_px := Vector2i.ONE             ## World width and depth of one sheet (m, and 1 m/px street texels).
var _across := 0                          ## Sheets in a row.
var _down := 0                            ## Sheets in a column.
var _there := PackedByteArray()          ## Sheet -> 1 if the map has a part of it.
var _squares := PackedByteArray()        ## The chunks of the rectangle, row by row: 1 for those of the map.
var _in_row := 0                         ## How many of them lie side by side.
var _last := Vector2.ZERO                 ## The last place between two heights.
var _rd: RenderingDevice                  ## Null in headless mode (tests).
var _street_rd := RID()                   ## 3 x 3 sheet toroidal R16G16_SFLOAT clipmap on the GPU.
var _street_staging := RID()              ## Reused 1-sheet upload texture.
var _clip_cols := 0
var _clip_rows := 0
var _street_slots: Array[Vector2i] = []   ## Which sheet (sx, sy) sits in each clipmap slot.
var _street_center := NOWHERE             ## Sheet (csx, csy) the player was last in.
var _street_coming := {}                  ## Vector2i(sx, sy) -> task id.
var _street_ready: Array = []             ## [[Vector2i, PackedByteArray], ...] guarded by `_street_lock`.
var _street_lock := Mutex.new()
var _street_clip := Vector4.ZERO          ## Currently published valid clipmap bounds.
var _published := false


static func open() -> ParisMap:
	var m := ParisMap.new()
	if not is_current():
		push_warning("The map of Paris may not belong to this version of the code. To fetch the right one: python tools/map_files.py get")
	# Before the roads: their footpaths keep out of the stations.
	m.rails = RailLine.read_all()
	UnderStation.open_all(m.rails)
	RailBed.lay(m.rails)
	m.railway = read("railway.bin")
	RailwayGround.lay(m.railway)
	# Load and index roads on a worker thread in parallel with loading/caching the terrain textures.
	var roads_job := WorkerThreadPool.add_task(func() -> void: m.roads = ParisRoads.open(), true, "Paris roads")
	var d := read("map.bin")
	MetroTicket.tell(1, 4)
	m.corner = Vector2(d["x"], d["z"])
	m.size = Vector2(d["width"], d["depth"])
	m.edge = ParisEdge.open()
	m.around = Vector2i(d["around"][0], d["around"][1])
	m.landmarks = d["landmarks"]
	var keys: PackedInt32Array = d["chunks"]
	for i in range(0, keys.size(), 2):
		m._keys[Vector2i(keys[i], keys[i + 1])] = true
	m._open_sheets(Vector2i(d["sheet"][0], d["sheet"][1]))
	MetroTicket.tell(2, 4)
	m.signals = d["signals"]
	# 108,000 of them: not on the main thread.
	var guests_job := WorkerThreadPool.add_task(func() -> void: m.guests = RailRoom.outside(d["guests"], CafeGuests.GUEST, RailRoom.TERRACE), true, "Cafe guests")
	m._street_at = d["street_at"]
	m._streets = (d["streets"] as PackedByteArray).get_string_from_utf8().split("\n")
	m._lamp_data = d["lamps"]
	m._lamp_grid = SpatialGrid.from_floats(m._lamp_data, 4, 0, 2, LAMP_CELL, true)
	WorkerThreadPool.wait_for_task_completion(guests_job)
	WorkerThreadPool.wait_for_task_completion(roads_job)
	RailBed.lay_ways(m.roads)
	MetroTicket.tell(3, 4)
	return m


## Prepares sheet layout and, when a GPU renderer exists, the compressed minimap plan,
## the 4 m/px citywide street overview, and the 3 x 3 toroidal 1 m/px street clipmap.
func _open_sheets(sheet: Vector2i) -> void:
	_sheet_px = sheet
	_sheet = sheet * 2
	_last = size * 2.0 - Vector2(1.001, 1.001)
	_across = int(size.x) / sheet.x
	_down = int(size.y) / sheet.y
	var count := _across * _down
	_there.resize(count)
	_in_row = chunk_count().x
	_squares.resize(_in_row * chunk_count().y)
	for k: Vector2i in _keys:
		var at := k - first_chunk()
		_squares[at.y * _in_row + at.x] = 1
		_there[int(at.y * City.CHUNK) / sheet.y * _across + int(at.x * City.CHUNK) / sheet.x] = 1
	_ground.resize(count)
	_floor.resize(count)
	_read.resize(count)
	if DisplayServer.get_name() == "headless":
		return
	_rd = RenderingServer.get_rendering_device()
	if _rd == null:
		return
	var pictures := overview(size)
	plan = ImageTexture.create_from_image(pictures[0])
	street_far = ImageTexture.create_from_image(pictures[1])
	_make_street_clipmap()


## The whole city at a glance, made with the map: the picture for the minimap, compressed as the graphics card reads it, and what `street_far` shows.
## Never compress a picture in the game: Image.compress() only works in the editor. The exported game kept 140 MB in video memory that way.
static func overview(of: Vector2) -> Array[Image]:
	var d := read("overview.bin")
	var wide := Vector2i(of)
	return [
		Image.create_from_data(wide.x / PLAN_SCALE, wide.y / PLAN_SCALE, true, Image.FORMAT_DXT1, d["plan"]),
		Image.create_from_data(wide.x / FAR_SCALE, wide.y / FAR_SCALE, false, Image.FORMAT_RGH, d["far"]),
	]


func _make_street_clipmap() -> void:
	_clip_cols = mini(CLIP_N, _across)
	_clip_rows = mini(CLIP_N, _down)
	_street_slots.resize(_clip_cols * _clip_rows)
	_street_slots.fill(NOWHERE)
	var clip_fmt := RDTextureFormat.new()
	clip_fmt.texture_type = RenderingDevice.TEXTURE_TYPE_2D
	clip_fmt.format = RenderingDevice.DATA_FORMAT_R16G16_SFLOAT
	clip_fmt.width = _clip_cols * _sheet_px.x
	clip_fmt.height = _clip_rows * _sheet_px.y
	clip_fmt.usage_bits = RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_TO_BIT
	_street_rd = _rd.texture_create(clip_fmt, RDTextureView.new())
	_rd.texture_clear(_street_rd, Color(0, 0, 0, 0), 0, 1, 0, 1)
	var stg_fmt := RDTextureFormat.new()
	stg_fmt.texture_type = RenderingDevice.TEXTURE_TYPE_2D
	stg_fmt.format = RenderingDevice.DATA_FORMAT_R16G16_SFLOAT
	stg_fmt.width = _sheet_px.x
	stg_fmt.height = _sheet_px.y
	stg_fmt.usage_bits = RenderingDevice.TEXTURE_USAGE_CAN_UPDATE_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT
	_street_staging = _rd.texture_create(stg_fmt, RDTextureView.new())
	var wrapper := Texture2DRD.new()
	wrapper.texture_rd_rid = _street_rd
	street = wrapper


## Synchronously fills the 3 x 3 toroidal 1 m/px street clipmap around `p` (startup / teleport).
func sync_street(p: Vector3) -> void:
	if _rd == null or not _street_rd.is_valid():
		return
	for id: int in _street_coming.values():
		WorkerThreadPool.wait_for_task_completion(id)
	_street_coming.clear()
	_street_lock.lock()
	_street_ready.clear()
	_street_lock.unlock()
	var center := _sheet_of_pos(p)
	_street_center = center
	var win := _clip_window(center, _clip_cols, _clip_rows, _across, _down)
	var missing: Array[Vector2i] = []
	for sy in range(win.y, win.w + 1):
		for sx in range(win.x, win.z + 1):
			var c := Vector2i(sx, sy)
			if _street_slots[posmod(sy, _clip_rows) * _clip_cols + posmod(sx, _clip_cols)] != c and has_sheet(c):
				missing.append(c)
	if not missing.is_empty():
		var loaded: Array = []
		loaded.resize(missing.size())
		var job := WorkerThreadPool.add_group_task(func(i: int) -> void:
			loaded[i] = _street_bytes(missing[i], corner, _sheet_px)
		, missing.size(), -1, true, "Paris street clipmap")
		WorkerThreadPool.wait_for_group_task_completion(job)
		for i in missing.size():
			_upload_street_sheet(missing[i], loaded[i])
	_update_street_clip()


func _sheet_of_pos(p: Vector3) -> Vector2i:
	var sx := clampi(int(floorf((p.x - corner.x) / float(_sheet_px.x))), 0, _across - 1)
	var sy := clampi(int(floorf((p.z - corner.y) / float(_sheet_px.y))), 0, _down - 1)
	return Vector2i(sx, sy)


static func _clip_window(center: Vector2i, clip_cols: int, clip_rows: int, across: int, down: int) -> Vector4i:
	var x0 := clampi(center.x - clip_cols / 2, 0, maxi(across - clip_cols, 0))
	var x1 := mini(x0 + clip_cols - 1, across - 1)
	var y0 := clampi(center.y - clip_rows / 2, 0, maxi(down - clip_rows, 0))
	var y1 := mini(y0 + clip_rows - 1, down - 1)
	return Vector4i(x0, y0, x1, y1)


## Computes the largest contiguous world-space rect around `center` currently valid inside the toroidal clipmap.
static func compute_street_clip(center: Vector2i, slots: Array[Vector2i], clip_cols: int, clip_rows: int,
		across: int, down: int, map_corner: Vector2, sheet_px: Vector2i) -> Vector4:
	if clip_cols <= 0 or clip_rows <= 0 or center.x < 0 or center.x >= across or center.y < 0 or center.y >= down:
		return Vector4.ZERO
	var win := _clip_window(center, clip_cols, clip_rows, across, down)
	if slots[posmod(center.y, clip_rows) * clip_cols + posmod(center.x, clip_cols)] != center:
		return Vector4.ZERO
	var rx0 := center.x
	var rx1 := center.x
	var ry0 := center.y
	var ry1 := center.y
	while rx0 > win.x and slots[posmod(center.y, clip_rows) * clip_cols + posmod(rx0 - 1, clip_cols)] == Vector2i(rx0 - 1, center.y):
		rx0 -= 1
	while rx1 < win.z and slots[posmod(center.y, clip_rows) * clip_cols + posmod(rx1 + 1, clip_cols)] == Vector2i(rx1 + 1, center.y):
		rx1 += 1
	while ry0 > win.y:
		var ok := true
		var row_off := posmod(ry0 - 1, clip_rows) * clip_cols
		for sx in range(rx0, rx1 + 1):
			if slots[row_off + posmod(sx, clip_cols)] != Vector2i(sx, ry0 - 1):
				ok = false
				break
		if not ok:
			break
		ry0 -= 1
	while ry1 < win.w:
		var ok := true
		var row_off := posmod(ry1 + 1, clip_rows) * clip_cols
		for sx in range(rx0, rx1 + 1):
			if slots[row_off + posmod(sx, clip_cols)] != Vector2i(sx, ry1 + 1):
				ok = false
				break
		if not ok:
			break
		ry1 += 1
	return Vector4(
		map_corner.x + float(rx0 * sheet_px.x),
		map_corner.y + float(ry0 * sheet_px.y),
		map_corner.x + float((rx1 + 1) * sheet_px.x),
		map_corner.y + float((ry1 + 1) * sheet_px.y))


func _upload_street_sheet(c: Vector2i, bytes: PackedByteArray) -> void:
	var slot_x := posmod(c.x, _clip_cols)
	var slot_y := posmod(c.y, _clip_rows)
	_rd.texture_update(_street_staging, 0, bytes)
	_rd.texture_copy(_street_staging, _street_rd, Vector3.ZERO,
		Vector3(slot_x * _sheet_px.x, slot_y * _sheet_px.y, 0),
		Vector3(_sheet_px.x, _sheet_px.y, 1), 0, 0, 0, 0)
	_street_slots[slot_y * _clip_cols + slot_x] = c


func _update_street_clip() -> void:
	_street_clip = compute_street_clip(_street_center, _street_slots, _clip_cols, _clip_rows, _across, _down, corner, _sheet_px)
	if _published:
		RenderingServer.global_shader_parameter_set("city_ground_clip", _street_clip)


func _follow_street(p: Vector3) -> void:
	if _rd == null or not _street_rd.is_valid():
		return
	var done: Array = []
	_street_lock.lock()
	if not _street_ready.is_empty():
		done = _street_ready
		_street_ready = []
	_street_lock.unlock()
	var center := _sheet_of_pos(p)
	var moved := center != _street_center
	if moved:
		_street_center = center
	var win := _clip_window(_street_center, _clip_cols, _clip_rows, _across, _down)
	var uploaded := false
	for item: Array in done:
		var c: Vector2i = item[0]
		if _street_coming.has(c):
			WorkerThreadPool.wait_for_task_completion(_street_coming[c])
			_street_coming.erase(c)
		if c.x >= win.x and c.x <= win.z and c.y >= win.y and c.y <= win.w:
			_upload_street_sheet(c, item[1])
			uploaded = true
	if moved:
		for sy in range(win.y, win.w + 1):
			for sx in range(win.x, win.z + 1):
				var c := Vector2i(sx, sy)
				if _street_slots[posmod(sy, _clip_rows) * _clip_cols + posmod(sx, _clip_cols)] != c and not _street_coming.has(c) and has_sheet(c):
					_street_coming[c] = WorkerThreadPool.add_task(_read_street.bind(_street_lock, _street_ready, c, corner, _sheet_px), false, "Paris street sheet")
	if moved or uploaded:
		_update_street_clip()


static func _read_street(lock: Mutex, out: Array, c: Vector2i, map_corner: Vector2, size: Vector2i) -> void:
	var bytes := _street_bytes(c, map_corner, size)
	lock.lock()
	out.append([c, bytes])
	lock.unlock()


## The heights and the light of the streets on one sheet, on a worker thread.
static func _street_bytes(c: Vector2i, map_corner: Vector2, size: Vector2i) -> PackedByteArray:
	var bytes: PackedByteArray = read("sheet_%d_%d.bin" % [c.x, c.y])["street"]
	RingRoof.darken(map_corner + Vector2(c * size), size, bytes)
	RailTrench.lighten(map_corner + Vector2(c * size), size, bytes, RailBed.lines())
	return bytes


## Call it as the player moves: reads the ground of the sheets around `p` ahead of time, on worker threads, and lets go of those far
## away. However large the city is, four of them are in memory at most, or some more for a moment when something looks at the ground elsewhere.
func follow(p: Vector3) -> void:
	_follow_street(p)
	for i: int in _coming.keys():
		if WorkerThreadPool.is_task_completed(_coming[i]):
			_take(i)
	if p.distance_squared_to(_followed) < 2500.0:
		return
	_followed = p
	var at := Vector2(p.x, p.z)
	var side := Vector2(_sheet) * 0.5
	for i in _ground.size():
		if _there[i] == 0:
			continue
		var from := corner + Vector2(sheet_at(i)) * side
		var away := at.distance_to(at.clamp(from, from + side))
		if away > GONE:
			if not _coming.has(i):
				_ground[i] = PackedByteArray()
				_floor[i] = PackedByteArray()
		elif away < NEAR and _ground[i].is_empty() and not _coming.has(i):
			_coming[i] = WorkerThreadPool.add_task(_read_ground.bind(_read, i, _ground_file(i)), false, "Paris ground")


func _ground_file(i: int) -> String:
	return "ground_%d_%d.bin" % [i % _across, i / _across]


## Static, so that no thread holds on to the map.
static func _read_ground(into: Array[Dictionary], i: int, file: String) -> void:
	into[i] = read(file)


## The ground of a sheet that is needed now, whether it is on its way or not.
func _take(i: int) -> void:
	if _coming.has(i):
		WorkerThreadPool.wait_for_task_completion(_coming[i])
		_coming.erase(i)
	else:
		_read[i] = read(_ground_file(i))
	var heights: PackedByteArray = _read[i]["ground"]
	var from := corner + Vector2(i % _across * _sheet.x, i / _across * _sheet.y) * 0.5 + Vector2(0.25, 0.25)
	RailwayGround.settle(heights, from, corner, _sheet.x + 1)
	for line in RailBed.lines():
		RailPlots.settle(line, heights, from, _sheet.x + 1)
		for one in line.stairs:               # they may lead down where others were closed
			one.settle(heights, from, _sheet.x + 1)
	_ground[i] = heights
	_floor[i] = _read[i]["floor"]
	_read[i] = {}


## Waits for what is still being read and frees GPU clipmap textures. The game calls it when it lets go of the map.
func close() -> void:
	for id: int in _coming.values():
		WorkerThreadPool.wait_for_task_completion(id)
	_coming.clear()
	for id: int in _street_coming.values():
		WorkerThreadPool.wait_for_task_completion(id)
	_street_coming.clear()
	_street_lock.lock()
	_street_ready.clear()
	_street_lock.unlock()
	if _published:
		_published = false
		unpublish()
	_detail_lock.lock()
	_detail_cache.clear()
	_detail_order.clear()
	_detail_lock.unlock()
	ParisPlates.close()
	street = null
	street_far = null
	plan = null
	if _rd != null:
		if _street_rd.is_valid():
			_rd.free_rid(_street_rd)
			_street_rd = RID()
		if _street_staging.is_valid():
			_rd.free_rid(_street_staging)
			_street_staging = RID()
		_rd = null


## Whether the map that lies here is the one that belongs to this version of the code. It is not in Git: tools/map_files.py fetches it and notes for which list it did.
## An exported game has neither the list nor the note.
static func is_current() -> bool:
	const LIST := "res://assets/paris.packs"
	return not FileAccess.file_exists(LIST) or FileAccess.get_file_as_string(FOLDER + ".version").strip_edges() == FileAccess.get_sha256(LIST)


## A file of tools/paris/bake.py. Thread-safe.
static func read(file: String) -> Dictionary:
	var packed := FileAccess.get_file_as_bytes(FOLDER + file)
	if packed.is_empty():
		push_error("assets/paris/%s is missing. To fetch the map: python tools/map_files.py get" % file)
		return {}
	return bytes_to_var(packed.slice(4).decompress(packed.decode_u32(0), FileAccess.COMPRESSION_DEFLATE))


## All about a chunk.
static func read_chunk(key: Vector2i) -> Dictionary:
	var d := read("chunk_%d_%d.bin" % [key.x, key.y])
	if d.has("trees"):
		RailBed.tidy(key, d)
		RailwayGround.tidy(key, d)
		if key == CanalYard.KEY:
			CanalYard.new().build(d)
	return d


## Keeps only the fields ParisDetail needs so a nearby chunk avoids a second disk read and inflate. Thread-safe.
static func stash_detail(key: Vector2i, d: Dictionary) -> void:
	var slim := {
		"walls": d["walls"], "homes": d["homes"], "cafes": d["cafes"],
		"pots": d["pots"], "rails": d["rails"], "things": d["things"], "trees": d["trees"],
	}
	_detail_lock.lock()
	if not _detail_cache.has(key):
		_detail_order.append(key)
	_detail_cache[key] = slim
	while _detail_order.size() > DETAIL_CACHE_MAX:
		_detail_cache.erase(_detail_order.pop_front())
	_detail_lock.unlock()


## Pops a stashed detail slice for `key`, or reads chunk_x_y.bin from disk if absent. Thread-safe.
static func take_detail(key: Vector2i) -> Dictionary:
	_detail_lock.lock()
	var cached: Variant = _detail_cache.get(key, null)
	if cached != null:
		_detail_cache.erase(key)
		_detail_order.erase(key)
	_detail_lock.unlock()
	return cached if cached != null else read_chunk(key)


## Lamps up to `reach` from p: where their light comes from; w: how strong it is.
func lamps_near(p: Vector3, reach: float) -> Array:
	var out: Array = []
	RailStation.lamps_near(rails, p, reach, out)
	Terminus.lamps_near(p, reach, out)
	var lamp := CanalYard.LAMP
	if Vector2(lamp.x - p.x, lamp.z - p.z).length_squared() < reach * reach:
		out.append(Vector4(lamp.x, lamp.y, lamp.z, 0.72))
	if _lamp_grid == null or _lamp_grid.cols == 0:
		return out
	var box := _lamp_grid.range_for(p.x, p.z, reach)
	var reach2 := reach * reach
	var cols := _lamp_grid.cols
	var at := _lamp_grid.at
	var items := _lamp_grid.items
	var data := _lamp_data
	for gz in range(box.z, box.w + 1):
		var row := gz * cols
		for gx in range(box.x, box.y + 1):
			var ci := row + gx
			for k in range(at[ci], at[ci + 1]):
				var off := items[k]
				var dx := data[off] - p.x
				var dz := data[off + 2] - p.z
				if dx * dx + dz * dz < reach2:
					out.append(Vector4(data[off], data[off + 1], data[off + 2], data[off + 3]))
	return out


## The name of the street at p, or "" far from any.
func street_name(p: Vector3) -> String:
	if not holds(p.x, p.z):
		return ""
	if roads != null and roads.ring_at(p):
		return RING_ROAD
	var i := _street_at.decode_u16((int((p.z - corner.y) / STREET_CELL) * int(size.x / STREET_CELL) + int((p.x - corner.x) / STREET_CELL)) * 2)
	return _streets[i - 1] if i > 0 else ""


## How many chunks lie side by side, and one behind the other.
func chunk_count() -> Vector2i:
	return Vector2i(size / City.CHUNK)


func first_chunk() -> Vector2i:
	return Vector2i((corner / City.CHUNK).round())


## The sheets that there are, by the numbers of their files. The rectangle around the map has more places for them.
func sheets() -> Array[Vector2i]:
	var out: Array[Vector2i] = []
	for i in _there.size():
		if _there[i] != 0:
			out.append(sheet_at(i))
	return out


func has_sheet(at: Vector2i) -> bool:
	return at.x >= 0 and at.y >= 0 and at.x < _across and at.y < _down and _there[at.y * _across + at.x] != 0


## World width and depth of one sheet (m).
func sheet_size() -> Vector2:
	return Vector2(_sheet) * 0.5


## The numbers of a sheet's file.
func sheet_at(i: int) -> Vector2i:
	return Vector2i(i % _across, i / _across)


func chunk_keys() -> Array:
	return _keys.keys()


func has_chunk(k: Vector2i) -> bool:
	return _keys.has(k)


## Whether a place is on the map.
func holds(x: float, z: float) -> bool:
	return x > corner.x and z > corner.y and x < corner.x + size.x and z < corner.y + size.y \
		and _squares[int((z - corner.y) / City.CHUNK) * _in_row + int((x - corner.x) / City.CHUNK)] != 0


## How far one can go from a place in one of the four directions before the map ends (m), at most `reach`. Whoever is outside can only come back.
func room(at: Vector3, way: Vector2i, reach: float) -> float:
	var k := Vector2i(floori(at.x / City.CHUNK), floori(at.z / City.CHUNK))
	if not _keys.has(k):
		return reach if _keys.has(k + way) or _keys.has(k + way * 2) else 0.0
	var inside := fposmod(at.x if way.x != 0 else at.z, City.CHUNK)
	var out := City.CHUNK - inside if way.x + way.y > 0 else inside
	while out < reach and _keys.has(k + way):
		k += way
		out += City.CHUNK
	return minf(out, reach)


## A picture of the outline, a pixel for each square of the map and of one more around it: white where there is a map, grey where the holodeck is.
func outline() -> Image:
	var n := chunk_count() + Vector2i(2, 2)
	var img := Image.create_empty(n.x, n.y, false, Image.FORMAT_R8)
	for y in n.y:
		for x in n.x:
			var k := first_chunk() + Vector2i(x - 1, y - 1)
			img.set_pixel(x, y, Color(1.0 if _keys.has(k) else 0.5 if edge.squares.has(k) else 0.0, 0.0, 0.0))
	return img


## What one walks on: STONE (asphalt, too), GRAVEL or GRASS.
func floor_at(p: Vector3) -> int:
	if not holds(p.x, p.z):
		return STONE
	var side := _sheet / 2
	var at := Vector2i(int(p.x - corner.x), int(p.z - corner.y))
	var i := at.y / side.y * _across + at.x / side.x
	if _floor[i].is_empty():
		_take(i)
	return _floor[i][at.y % side.y * side.x + at.x % side.x]


## Height of the ground, of a bridge if there is one; beyond the map that of the holodeck's floor. Only for the main thread: it may have to read
## the sheet first.
func ground_height(x: float, z: float) -> float:
	if not holds(x, z):
		var y := edge.height(x, z)
		return y if not is_nan(y) else 0.0
	var u := clampf((x - corner.x) * 2.0 - 0.5, 0.0, _last.x)
	var v := clampf((z - corner.y) * 2.0 - 0.5, 0.0, _last.y)
	var i := int(u)
	var j := int(v)
	u -= i
	v -= j
	var a := i / _sheet.x
	var b := j / _sheet.y
	if _there[b * _across + a] == 0:
		# The first 25 cm of a sheet with nothing before it.
		a = int((x - corner.x) / _sheet_px.x)
		b = int((z - corner.y) / _sheet_px.y)
		if i < a * _sheet.x:
			i = a * _sheet.x
			u = 0.0
		if j < b * _sheet.y:
			j = b * _sheet.y
			v = 0.0
	var g := _ground[b * _across + a]
	if g.is_empty():
		_take(b * _across + a)
		g = _ground[b * _across + a]
	var row := _sheet.x + 1
	var at := ((j - b * _sheet.y) * row + i - a * _sheet.x) * 2
	var below := at + row * 2
	return lerpf(lerpf(g.decode_s16(at), g.decode_s16(at + 2), u), lerpf(g.decode_s16(below), g.decode_s16(below + 2), u), v) * 0.01


## Where to put a car or a person who fell out of the world: see City.nearest_lane.
func nearest_lane(p: Vector3) -> Dictionary:
	p.y = ground_height(p.x, p.z)
	var near := roads.nearest(p)
	var at := roads.place_on(near[0], near[1])
	return {"pos": at[0], "dir": at[1], "sidewalk": nearest_sidewalk(at[0])}


static func _reaches() -> Array:
	var out := []
	for i in range(WEIR.size() - 1, -1, -1):
		var x: float = WEIR[i][0]
		var z: float = WEIR[i][1]
		var wide: float = (WEIR[i + 1][0] if i + 1 < WEIR.size() else 40000.0) - x
		out.append([Rect2(x, z, wide, 40000.0), UPPER])
		out.append([Rect2(x, z - 40000.0, wide, 40000.0), LOWER])
	return out


## Level of the Seine at a place.
static func river_level(x: float, z: float) -> float:
	var i := WEIR.size() - 1
	while i > 0 and x < WEIR[i][0]:
		i -= 1
	return UPPER if z >= WEIR[i][1] else LOWER


func nearest_sidewalk(p: Vector3) -> Vector3:
	var walk := roads.nearest_walk(p)
	return Vector3(walk.x, ground_height(walk.x, walk.y), walk.y)


## Tells the shaders how high the streets are and populates the initial 3 x 3 clipmap around `initial_focus`.
func publish(initial_focus := START) -> void:
	_published = true
	ParisPlates.prepare()
	RenderingServer.global_shader_parameter_set("city_ground", street)
	RenderingServer.global_shader_parameter_set("city_ground_far", street_far)
	RenderingServer.global_shader_parameter_set("city_ground_area", Vector4(corner.x, corner.y, 1.0 / size.x, 1.0 / size.y))
	if _clip_cols > 0 and _clip_rows > 0:
		RenderingServer.global_shader_parameter_set("city_ground_tile", Vector4(
			corner.x, corner.y, 1.0 / float(_clip_cols * _sheet_px.x), 1.0 / float(_clip_rows * _sheet_px.y)))
		sync_street(initial_focus)
	else:
		RenderingServer.global_shader_parameter_set("city_ground_tile", Vector4.ZERO)
		RenderingServer.global_shader_parameter_set("city_ground_clip", Vector4.ZERO)


static func unpublish() -> void:
	RenderingServer.global_shader_parameter_set("city_ground", null)
	RenderingServer.global_shader_parameter_set("city_ground_far", null)
	RenderingServer.global_shader_parameter_set("city_ground_area", Vector4.ZERO)
	RenderingServer.global_shader_parameter_set("city_ground_clip", Vector4.ZERO)
	RenderingServer.global_shader_parameter_set("city_ground_tile", Vector4.ZERO)
