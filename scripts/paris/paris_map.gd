class_name ParisMap
extends RefCounted
## Paris in 1984, from the Eiffel Tower to Père-Lachaise and from Montmartre to the Butte-aux-Cailles, at true size.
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
const RIVER := -1.0                       ## Level of the Seine.
const NEAR := 450.0                       ## Sheets of the ground this close to the player are loaded ahead (m)...
const GONE := 900.0                       ## ...and those further away than this are let go.
const STONE := 0                          ## What one walks on, see floor_at().
const GRAVEL := 1
const GRASS := 2

var corner := Vector2.ZERO                ## North-west corner of the map.
var size := Vector2.ZERO                  ## Its width (x) and depth (z).
var around := Vector2i.ZERO               ## Squares of the city beyond it, see ParisAround.
var street: ImageTexture                  ## Smooth height of the streets, and the light of their lamps, 1 m per pixel (see city_light.gdshaderinc).
var roads: ParisRoads
var signals := PackedFloat32Array()       ## Traffic lights, see ParisSignals.
var guests := PackedFloat32Array()        ## Of the cafes, see CafeGuests.
var plan: ImageTexture                    ## For the minimap, 2 m per pixel.
var _street_at := PackedByteArray()       ## In which street a place is: the number of its name, from 1 (16 bit).
var _streets := PackedStringArray()
var _lamps := {}                          ## Vector2i -> [Vector4: where a lamp's light comes from, its strength]
var landmarks := 0                        ## Files with famous buildings.
var _keys := {}                           ## Vector2i -> true, the chunks there are.
var _ground: Array[PackedByteArray] = []  ## Height to stand on, every 50 cm, in cm (16 bit): one array for each sheet of the map, row by row. Empty: not loaded.
var _floor: Array[PackedByteArray] = []   ## What one walks on, every meter, by sheet as well.
var _coming := {}                         ## Sheets being read ahead: number -> task.
var _read: Array[Dictionary] = []         ## What those tasks found.
var _followed := Vector3(INF, 0.0, 0.0)   ## Where the player was when follow() last looked.
var _sheet := Vector2i.ONE                ## Heights per sheet. Each has one more row and column, the first ones of its neighbours.
var _across := 0                          ## Sheets in a row.
var _last := Vector2.ZERO                 ## The last place between two heights.


static func open() -> ParisMap:
	var m := ParisMap.new()
	# Load and index roads on a worker thread in parallel with reading and blitting the terrain sheets.
	var roads_job := WorkerThreadPool.add_task(func() -> void: m.roads = ParisRoads.open(m), true, "Paris roads")
	var d := read("map.bin")
	m.corner = Vector2(d["x"], d["z"])
	m.size = Vector2(d["width"], d["depth"])
	m.around = Vector2i(d["around"][0], d["around"][1])
	m.landmarks = d["landmarks"]
	var keys: PackedInt32Array = d["chunks"]
	for i in range(0, keys.size(), 2):
		m._keys[Vector2i(keys[i], keys[i + 1])] = true
	m._open_sheets(Vector2i(d["sheet"][0], d["sheet"][1]))
	m.signals = d["signals"]
	m.guests = d["guests"]
	m._street_at = d["street_at"]
	m._streets = (d["streets"] as PackedByteArray).get_string_from_utf8().split("\n")
	var lamps: PackedFloat32Array = d["lamps"]
	for i in range(0, lamps.size(), 4):
		var cell := Vector2i(floori(lamps[i] / LAMP_CELL), floori(lamps[i + 2] / LAMP_CELL))
		if not m._lamps.has(cell):
			m._lamps[cell] = []
		(m._lamps[cell] as Array).append(Vector4(lamps[i], lamps[i + 1], lamps[i + 2], lamps[i + 3]))
	WorkerThreadPool.wait_for_task_completion(roads_job)
	return m


## Reads the pictures of all sheets on several threads and puts them together.
func _open_sheets(sheet: Vector2i) -> void:
	_sheet = sheet * 2
	_last = size * 2.0 - Vector2(1.001, 1.001)
	_across = int(size.x) / sheet.x
	var count := _across * int(size.y) / sheet.y
	var parts: Array[Dictionary] = []
	parts.resize(count)
	_ground.resize(count)
	_floor.resize(count)
	_read.resize(count)
	var job := WorkerThreadPool.add_group_task(func(i: int) -> void: parts[i] = read("sheet_%d_%d.bin" % [i % _across, i / _across]), count, -1, true, "Paris sheets")
	WorkerThreadPool.wait_for_group_task_completion(job)
	var light := Image.create_empty(int(size.x), int(size.y), false, Image.FORMAT_RGH)
	var picture: Image
	if DisplayServer.get_name() != "headless":
		picture = Image.create_empty(int(size.x) / 2, int(size.y) / 2, false, Image.FORMAT_RGB8)
	for i in count:
		var at := Vector2i(i % _across, i / _across) * sheet
		light.blit_rect(Image.create_from_data(sheet.x, sheet.y, false, Image.FORMAT_RGH, parts[i]["street"]), Rect2i(Vector2i.ZERO, sheet), at)
		if picture != null:
			picture.blit_rect(Image.create_from_data(sheet.x / 2, sheet.y / 2, false, Image.FORMAT_RGB8, parts[i]["plan"]), Rect2i(Vector2i.ZERO, sheet / 2), at / 2)
		# Release each sheet's source images as the composite fills.
		parts[i].clear()
	street = ImageTexture.create_from_image(light)
	if picture != null:
		picture.generate_mipmaps()
		plan = ImageTexture.create_from_image(picture)


## Call it as the player moves: reads the ground of the sheets around `p` ahead of time, on worker threads, and lets go of those far
## away. However large the city is, four of them are in memory at most, or some more for a moment when something looks at the ground elsewhere.
func follow(p: Vector3) -> void:
	for i: int in _coming.keys():
		if WorkerThreadPool.is_task_completed(_coming[i]):
			_take(i)
	if p.distance_squared_to(_followed) < 2500.0:
		return
	_followed = p
	var at := Vector2(p.x, p.z)
	var side := Vector2(_sheet) * 0.5
	for i in _ground.size():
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
	_ground[i] = _read[i]["ground"]
	_floor[i] = _read[i]["floor"]
	_read[i] = {}


## Waits for what is still being read. The game calls it when it lets go of the map.
func close() -> void:
	for id: int in _coming.values():
		WorkerThreadPool.wait_for_task_completion(id)
	_coming.clear()


## A file of tools/paris/bake.py. Thread-safe.
static func read(file: String) -> Dictionary:
	var packed := FileAccess.get_file_as_bytes(FOLDER + file)
	return bytes_to_var(packed.slice(4).decompress(packed.decode_u32(0), FileAccess.COMPRESSION_DEFLATE))


## All about a chunk.
static func read_chunk(key: Vector2i) -> Dictionary:
	return read("chunk_%d_%d.bin" % [key.x, key.y])


## Lamps up to `reach` from p (less than LAMP_CELL): where their light comes from; w: how strong it is.
func lamps_near(p: Vector3, reach: float) -> Array:
	var out: Array = []
	var c := Vector2i(floori(p.x / LAMP_CELL), floori(p.z / LAMP_CELL))
	for j in range(-1, 2):
		for i in range(-1, 2):
			for l: Vector4 in _lamps.get(c + Vector2i(i, j), []):
				if Vector2(l.x - p.x, l.z - p.z).length() < reach:
					out.append(l)
	return out


## The name of the street at p, or "" far from any.
func street_name(p: Vector3) -> String:
	if not holds(p.x, p.z):
		return ""
	var i := _street_at.decode_u16((int((p.z - corner.y) / STREET_CELL) * int(size.x / STREET_CELL) + int((p.x - corner.x) / STREET_CELL)) * 2)
	return _streets[i - 1] if i > 0 else ""


## How many chunks lie side by side, and one behind the other.
func chunk_count() -> Vector2i:
	return Vector2i(size / City.CHUNK)


func first_chunk() -> Vector2i:
	return Vector2i((corner / City.CHUNK).round())


func sheet_count() -> int:
	return _ground.size()


## The numbers of a sheet's file.
func sheet_at(i: int) -> Vector2i:
	return Vector2i(i % _across, i / _across)


func chunk_keys() -> Array:
	return _keys.keys()


func has_chunk(k: Vector2i) -> bool:
	return _keys.has(k)


func holds(x: float, z: float) -> bool:
	return x > corner.x and z > corner.y and x < corner.x + size.x and z < corner.y + size.y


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


## Height of the ground, of a bridge if there is one. Only for the main thread: it may have to read the sheet first.
func ground_height(x: float, z: float) -> float:
	var u := clampf((x - corner.x) * 2.0 - 0.5, 0.0, _last.x)
	var v := clampf((z - corner.y) * 2.0 - 0.5, 0.0, _last.y)
	var i := int(u)
	var j := int(v)
	u -= i
	v -= j
	var a := i / _sheet.x
	var b := j / _sheet.y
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
	var walk := roads.nearest_walk(at[0])
	return {"pos": at[0], "dir": at[1], "sidewalk": Vector3(walk.x, ground_height(walk.x, walk.y), walk.y)}


## Tells the shaders how high the streets are.
func publish() -> void:
	RenderingServer.global_shader_parameter_set("city_ground", street)
	RenderingServer.global_shader_parameter_set("city_ground_area", Vector4(corner.x, corner.y, 1.0 / size.x, 1.0 / size.y))


static func unpublish() -> void:
	RenderingServer.global_shader_parameter_set("city_ground", null)
	RenderingServer.global_shader_parameter_set("city_ground_area", Vector4.ZERO)
