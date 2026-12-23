class_name CityChunk
extends RefCounted
## One 200 x 200 m piece of the city, held directly by the rendering and physics
## servers: a chunk needs no nodes, so hundreds of them cost nothing per frame.
##
## ChunkBuilder.build() fills in the data on a worker thread. The main thread then
## calls show(), which only registers finished resources, and set_solid() when the
## chunk is close enough to need collision.

## How far trees are drawn (m).
const TREE_RANGE := 650.0

var key := Vector2i.ZERO
var origin := Vector3.ZERO
var mesh: ArrayMesh
var trees: MultiMesh
## Collision boxes (local space): center, size, center, size...
var boxes := PackedVector3Array()
## Tree trunk centers (local space); they all use the same box.
var trunks := PackedVector3Array()
## Shop names (local space), see FacadeBuilder.
var signs: Array = []
var solid := false
var _instances: Array[RID] = []
var _body := RID()
var _shapes: Array[RID] = []

static var _trunk_shape := RID()


## Puts the finished chunk in the world.
func show(scenario: RID) -> void:
	var xf := Transform3D(Basis.IDENTITY, origin)
	if mesh != null:
		_instances.append(_instance(mesh.get_rid(), scenario, xf))
	if trees != null:
		var i := _instance(trees.get_rid(), scenario, xf)
		RenderingServer.instance_geometry_set_visibility_range(i, 0.0, TREE_RANGE, 0.0, 0.0,
			RenderingServer.VISIBILITY_RANGE_FADE_DISABLED)
		_instances.append(i)


func _instance(base: RID, scenario: RID, xf: Transform3D) -> RID:
	var i := RenderingServer.instance_create2(base, scenario)
	RenderingServer.instance_set_transform(i, xf)
	if Realistic.on:
		RenderingServer.instance_geometry_set_flag(i, RenderingServer.INSTANCE_FLAG_USE_BAKED_LIGHT, true)   # takes part in SDFGI
	return i


## Adds or removes the collision body.
func set_solid(on: bool, space: RID) -> void:
	if on == solid:
		return
	solid = on
	if not on:
		_free_body()
		return
	if not _trunk_shape.is_valid():
		_trunk_shape = PhysicsServer3D.box_shape_create()
		PhysicsServer3D.shape_set_data(_trunk_shape, Vector3(0.225, 1.6, 0.225))
	_body = PhysicsServer3D.body_create()
	PhysicsServer3D.body_set_mode(_body, PhysicsServer3D.BODY_MODE_STATIC)
	PhysicsServer3D.body_set_collision_layer(_body, Layers.WORLD)
	PhysicsServer3D.body_set_collision_mask(_body, 0)
	for i in range(0, boxes.size(), 2):
		var shape := PhysicsServer3D.box_shape_create()
		PhysicsServer3D.shape_set_data(shape, boxes[i + 1] * 0.5)
		PhysicsServer3D.body_add_shape(_body, shape, Transform3D(Basis.IDENTITY, boxes[i]))
		_shapes.append(shape)
	for p in trunks:
		PhysicsServer3D.body_add_shape(_body, _trunk_shape, Transform3D(Basis.IDENTITY, p))
	PhysicsServer3D.body_set_state(_body, PhysicsServer3D.BODY_STATE_TRANSFORM, Transform3D(Basis.IDENTITY, origin))
	# Entering the space last builds the compound shape once instead of once per box.
	PhysicsServer3D.body_set_space(_body, space)


func _free_body() -> void:
	if _body.is_valid():
		PhysicsServer3D.free_rid(_body)
		_body = RID()
	for s in _shapes:
		PhysicsServer3D.free_rid(s)
	_shapes.clear()


## Removes the chunk from the world. Call it before dropping the chunk.
func dispose() -> void:
	for i in _instances:
		RenderingServer.free_rid(i)
	_instances.clear()
	solid = false
	_free_body()


static func free_shared() -> void:
	if _trunk_shape.is_valid():
		PhysicsServer3D.free_rid(_trunk_shape)
		_trunk_shape = RID()
