class_name Holodeck
extends Node3D
## The edge of the map. As the player comes near, the suburbs out there fall apart, and what is left is a hall like the holodeck of a starship:
## a black floor with a glowing grid, 200 m deep, with a wall and a ceiling. Only the player gets in: everybody else runs into Layers.EDGE.
##
## The hall is the ring of squares around the map (ParisEdge). ChunkManager loads them like chunks (HolodeckChunk). `strength` says how much of the
## hall there is, from 0 to 1. Its floor appears in the same tiles of 4 m in which the suburbs vanish (beyond.gdshaderinc).
## The wall grows from the foot up, and the ceiling from there towards the city (holodeck.gdshader).

const BEGINS := 150.0             ## Up to this distance from the edge the suburbs are whole (m)...
const DONE := 25.0                ## ...and from here on they are gone.
const LOW := 25.0                 ## A flying car sees the hall up to this height above the ground (m)...
const HIGH := 55.0                ## ...and from here on the suburbs again, or it would rise through the ceiling and look down on a black roof.

var focus := Vector3.ZERO
var around: ParisAround
var strength := 0.0
var away := false                 ## The player rides in a tunnel beyond the edge (line 13 behind Malakoff): the floor of the hall would lie across the train.
var _edge: ParisEdge
var _chunks := {}                 ## Vector2i -> HolodeckChunk, those that are loaded.
var _first := Vector2i.ZERO       ## Of the mask.
var _dissolved_at := Vector3(INF, 0.0, 0.0)

static var _material: ShaderMaterial


## Thread-safe once prepare() has run.
static func material() -> ShaderMaterial:
	return _material


## Call it before the first chunk is built.
func prepare(edge: ParisEdge) -> void:
	_edge = edge
	var made := edge.mask()
	_first = made[1]
	RenderingServer.global_shader_parameter_set("city_beyond", made[0])
	if _material == null:
		_material = ShaderMaterial.new()
		_material.shader = load("res://shaders/holodeck.gdshader")
		_material.set_shader_parameter("tile_size", PackedFloat32Array(ParisLook.TILE_SIZES))
		for which: String in ["surface_color", "surface_normal"]:
			_material.set_shader_parameter(which, ParisLook.material().get_shader_parameter(which))
	var wide := ParisEdge.SAMPLES - 1
	_material.set_shader_parameter("looks", ImageTexture.create_from_image(Image.create_from_data(wide, edge.facing.size(), false, Image.FORMAT_RGBA8, edge.looks)))
	_tell()


func _exit_tree() -> void:
	strength = 0.0
	_tell()


func _process(_delta: float) -> void:
	var now := 0.0 if away else strength_at(focus)
	if now != strength:
		var was := strength
		strength = now
		_tell()
		if (was > 0.0) != (now > 0.0):
			for ch: HolodeckChunk in _chunks.values():
				_show(ch)
			_dissolved_at.x = INF
	elif now == 0.0:
		return
	if around != null and _dissolved_at.distance_squared_to(focus) > 10000.0:
		_dissolved_at = focus
		around.dissolve(now > 0.0)


## How much of the hall somebody at `p` sees.
func strength_at(p: Vector3) -> float:
	var gap := INF
	var c := City.chunk_of(p)
	for dz in range(-1, 2):
		for dx in range(-1, 2):
			if _edge.squares.has(c + Vector2i(dx, dz)):
				gap = minf(gap, ChunkManager._gap_to(c + Vector2i(dx, dz), p))
	var near := clampf((BEGINS - gap) / (BEGINS - DONE), 0.0, 1.0)
	return 0.0 if near == 0.0 else near * clampf((HIGH - p.y + City.ground_height(p.x, p.z)) / (HIGH - LOW), 0.0, 1.0)


func _tell() -> void:
	RenderingServer.global_shader_parameter_set("city_beyond_at", Vector4(_first.x, _first.y, strength, 0.0))


## ChunkManager has loaded a square of the ring...
func add(ch: HolodeckChunk) -> void:
	_chunks[ch.key] = ch
	_show(ch)
	_neighbours(ch.key)


## ...or lets go of it.
func remove(k: Vector2i) -> void:
	if _chunks.erase(k):
		_neighbours(k)


func _neighbours(k: Vector2i) -> void:
	for way in ParisEdge.TO_MAP:
		if _chunks.has(k + way):
			_show(_chunks[k + way])


func _show(ch: HolodeckChunk) -> void:
	ch.set_visible(strength > 0.0)
	for way: Vector2i in ch.curtains:
		RenderingServer.instance_set_visible(ch.curtains[way][1], strength > 0.0 and not _chunks.has(ch.key + way))
