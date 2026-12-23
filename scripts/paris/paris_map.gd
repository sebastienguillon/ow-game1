class_name ParisMap
extends RefCounted
## The real Paris of 1984: 1.2 x 1.2 km around Notre-Dame, at true size.
##
## Everything comes from the files that tools/paris/bake.py makes out of public survey data. City asks
## this class instead of its own rules when `City.paris` is set. Positions: x east, z south, y above
## the street level of the quays, in meters.

const FOLDER := "res://assets/paris/"
const START := Vector3(176.0, 0.0, 122.0)     ## In front of Notre-Dame.
const RIVER := -1.0                       ## Level of the Seine.

var corner := Vector2.ZERO                ## North-west corner of the map.
var size := 0.0                           ## Its width.
var street: ImageTexture                  ## Smooth height of the streets, 1 m per pixel (see city_light.gdshaderinc).
var roads: ParisRoads
var _keys := {}                           ## Vector2i -> true, the chunks there are.
var _ground := PackedByteArray()          ## Height to stand on, every 50 cm, in cm (16 bit).
var _row := 0


static func open() -> ParisMap:
	var m := ParisMap.new()
	var d := read("map.bin")
	m.corner = Vector2(d["x"], d["z"])
	m.size = d["size"]
	m._ground = d["ground"]
	m._row = int(m.size) * 2
	var keys: PackedInt32Array = d["chunks"]
	for i in range(0, keys.size(), 2):
		m._keys[Vector2i(keys[i], keys[i + 1])] = true
	var side := int(m.size)
	m.street = ImageTexture.create_from_image(Image.create_from_data(side, side, false, Image.FORMAT_RF, (d["base"] as PackedFloat32Array).to_byte_array()))
	m.roads = ParisRoads.open()
	return m


## A file of tools/paris/bake.py. Thread-safe.
static func read(file: String) -> Dictionary:
	var packed := FileAccess.get_file_as_bytes(FOLDER + file)
	return bytes_to_var(packed.slice(4).decompress(packed.decode_u32(0), FileAccess.COMPRESSION_DEFLATE))


func has_chunk(k: Vector2i) -> bool:
	return _keys.has(k)


func holds(x: float, z: float) -> bool:
	return x > corner.x and z > corner.y and x < corner.x + size and z < corner.y + size


## Height of the ground, of a bridge if there is one.
func ground_height(x: float, z: float) -> float:
	var u := clampf((x - corner.x) * 2.0 - 0.5, 0.0, _row - 1.001)
	var v := clampf((z - corner.y) * 2.0 - 0.5, 0.0, _row - 1.001)
	var i := int(u)
	var j := int(v)
	u -= i
	v -= j
	var at := (j * _row + i) * 2
	var below := at + _row * 2
	return lerpf(lerpf(_ground.decode_s16(at), _ground.decode_s16(at + 2), u),
		lerpf(_ground.decode_s16(below), _ground.decode_s16(below + 2), u), v) * 0.01


## Where to put a car or a person who fell out of the world: see City.nearest_lane.
func nearest_lane(p: Vector3) -> Dictionary:
	p.y = ground_height(clampf(p.x, corner.x, corner.x + size), clampf(p.z, corner.y, corner.y + size))
	var near := roads.nearest(p)
	var at := roads.place_on(near[0], near[1])
	var walk := roads.nearest_walk(at[0])
	return {"pos": at[0], "dir": at[1], "sidewalk": Vector3(walk.x, ground_height(walk.x, walk.y), walk.y)}


## Tells the shaders how high the streets are.
func publish() -> void:
	RenderingServer.global_shader_parameter_set("city_ground", street)
	RenderingServer.global_shader_parameter_set("city_ground_area", Vector4(corner.x, corner.y, 1.0 / size, 0.0))


static func unpublish() -> void:
	RenderingServer.global_shader_parameter_set("city_ground", null)
	RenderingServer.global_shader_parameter_set("city_ground_area", Vector4.ZERO)
