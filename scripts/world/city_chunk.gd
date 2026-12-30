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
const SPECK_RANGE := 480.0        ## Trees are very simple from here on, measured from the middle of the chunk (m).

var key := Vector2i.ZERO
var origin := Vector3.ZERO
var mesh: ArrayMesh
var base_mesh: ArrayMesh          ## Stays when the detail takes the place of `mesh` (Paris).
var reach := Vector2.ZERO         ## From how far to how far `base_mesh` is drawn (m); zero: always.
var court_mesh: ArrayMesh         ## The same: walls that have no detailed version.
var trees: Array[MultiMesh] = []          ## One per kind of tree.
var specks: Array[MultiMesh] = []         ## The same trees, for far away.
var tree_range := TREE_RANGE
## Collision boxes (local space): center, size, center, size...
var boxes := PackedVector3Array()
## More to collide with: triangles (local space), in groups (Paris).
var hits: Array[PackedVector3Array] = []
## Tree trunk centers (local space); they all use the same box.
var trunks := PackedVector3Array()
## Street furniture to collide with: [kind, Transform3D (local space)]. See StreetLayout.
var props: Array = []
## Height and colour of what stands here, seen from above (see CityLight).
var picture := PackedByteArray()
var occluder_vertices := PackedVector3Array()
var occluder_indices := PackedInt32Array()
var occluder: ArrayOccluder3D      ## Building-wall occluder for chunks in Paris.
var solid := false
var detail: ChunkDetail           ## The close-up version, when the player is near.
var fence := PackedVector3Array() ## Triangles that stop everybody but the player, at the edge of the map (Paris).
var _instances: Array[RID] = []   ## What the detail replaces.
var _always: Array[RID] = []
var _shadow_meshes: Array[RID] = [] ## Non-tree meshes whose shadow casting toggles by distance.
var _occluder_inst := RID()
var _body := RID()
var _fence_body := RID()
var _cells: Array[RID] = []       ## Bodies of `hits`, as many as there are so far.
var _shapes: Array[RID] = []

static var _trunk_shape := RID()
static var _prop_shapes := {}     ## kind -> [shape, center]


## Puts the finished chunk in the world.
func show(scenario: RID, cast_shadows := true) -> void:
	var xf := Transform3D(Basis.IDENTITY, origin)
	if mesh != null:
		var i := _instance(mesh.get_rid(), scenario, xf, cast_shadows)
		_instances.append(i)
		_shadow_meshes.append(i)
	for m: ArrayMesh in [base_mesh, court_mesh]:
		if m != null:
			var i := _instance(m.get_rid(), scenario, xf, cast_shadows)
			_always.append(i)
			_shadow_meshes.append(i)
			if m == base_mesh and reach != Vector2.ZERO:
				RenderingServer.instance_geometry_set_visibility_range(i, reach.x, reach.y, 0.0, 0.0, RenderingServer.VISIBILITY_RANGE_FADE_DISABLED)
	for t in trees:
		_add_trees(t, 0.0, SPECK_RANGE, scenario, xf)
	for t in specks:
		_add_trees(t, SPECK_RANGE, tree_range, scenario, xf)
	# Workers build the wall geometry. Register it here because concurrent ArrayOccluder3D
	# creation can give Godot's occlusion culler an uninitialized RID during a jump.
	if not occluder_vertices.is_empty():
		occluder = ArrayOccluder3D.new()
		occluder.set_arrays(occluder_vertices, occluder_indices)
		_occluder_inst = RenderingServer.instance_create2(occluder.get_rid(), scenario)
		RenderingServer.instance_set_transform(_occluder_inst, xf)


func _add_trees(t: MultiMesh, begin: float, end: float, scenario: RID, xf: Transform3D) -> void:
	# Distant trees use alpha-tested cards and appear beyond the sun shadow reach: never cast shadows.
	var i := _instance(t.get_rid(), scenario, xf, false)
	RenderingServer.instance_geometry_set_visibility_range(i, begin, end, 0.0, 0.0, RenderingServer.VISIBILITY_RANGE_FADE_DISABLED)
	_instances.append(i)


func _instance(base: RID, scenario: RID, xf: Transform3D, cast_shadows := true) -> RID:
	var i := RenderingServer.instance_create2(base, scenario)
	RenderingServer.instance_set_transform(i, xf)
	if not cast_shadows:
		RenderingServer.instance_geometry_set_cast_shadows_setting(i, RenderingServer.SHADOW_CASTING_SETTING_OFF)
	return i


## Enables or disables shadow casting on the chunk's static meshes (chunks beyond shadow reach skip shadow passes).
func set_cast_shadows(on: bool) -> void:
	var mode := RenderingServer.SHADOW_CASTING_SETTING_ON if on else RenderingServer.SHADOW_CASTING_SETTING_OFF
	for i in _shadow_meshes:
		RenderingServer.instance_geometry_set_cast_shadows_setting(i, mode)


## Draws the chunk, or not: it stays in the world.
func set_visible(on: bool) -> void:
	for i in _instances + _always:
		RenderingServer.instance_set_visible(i, on)
	if _occluder_inst.is_valid():
		RenderingServer.instance_set_visible(_occluder_inst, on)


## Draws `mesh` and `base_mesh` with other materials, or their own again (null).
func override_materials(walls: Material, base: Material) -> void:
	for pair: Array in [[_instances, walls], [_always, base]]:
		for i: RID in pair[0]:
			RenderingServer.instance_geometry_set_material_override(i, RID() if pair[1] == null else (pair[1] as Material).get_rid())


## For what is too far away to throw a shadow.
func without_shadow() -> void:
	for i in _instances + _always:
		RenderingServer.instance_geometry_set_cast_shadows_setting(i, RenderingServer.SHADOW_CASTING_SETTING_OFF)


## Swaps the simple meshes for the detailed ones, or back (null).
func set_detail(d: ChunkDetail) -> void:
	detail = d
	for i in _instances:
		RenderingServer.instance_set_visible(i, d == null)


## Adds or removes the collision. Adding stops at `until` (microseconds), between two groups of
## triangles: `solid` tells whether all is there. The next call goes on.
func set_solid(on: bool, space: RID, until := 9223372036854775807) -> void:
	if not on:
		solid = false
		_free_body()
		return
	if solid:
		return
	if not _body.is_valid():
		_add_body(space)
		if not fence.is_empty():
			_fence_body = _cell(fence, space)
			PhysicsServer3D.body_set_collision_layer(_fence_body, Layers.EDGE)
	while _cells.size() < hits.size():
		if Time.get_ticks_usec() > until:
			return
		_cells.append(_cell(hits[_cells.size()], space))
	solid = true


## A body for one group of triangles.
func _cell(faces: PackedVector3Array, space: RID) -> RID:
	if faces.is_empty():
		return RID()
	var shape := PhysicsServer3D.concave_polygon_shape_create()
	PhysicsServer3D.shape_set_data(shape, {"faces": faces, "backface_collision": false})
	_shapes.append(shape)
	var body := PhysicsServer3D.body_create()
	PhysicsServer3D.body_set_mode(body, PhysicsServer3D.BODY_MODE_STATIC)
	PhysicsServer3D.body_set_collision_layer(body, Layers.WORLD)
	PhysicsServer3D.body_set_collision_mask(body, 0)
	PhysicsServer3D.body_add_shape(body, shape)
	PhysicsServer3D.body_set_state(body, PhysicsServer3D.BODY_STATE_TRANSFORM, Transform3D(Basis.IDENTITY, origin))
	PhysicsServer3D.body_set_space(body, space)
	return body


## Everything with a simple shape, in one body.
func _add_body(space: RID) -> void:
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
	for p: Array in props:
		var shape: Array = _prop_shape(p[0])
		PhysicsServer3D.body_add_shape(_body, shape[0], (p[1] as Transform3D).translated_local(shape[1]))
	PhysicsServer3D.body_set_state(_body, PhysicsServer3D.BODY_STATE_TRANSFORM, Transform3D(Basis.IDENTITY, origin))
	# Entering the space last builds the compound shape once instead of once per box.
	PhysicsServer3D.body_set_space(_body, space)


static func _prop_shape(kind: String) -> Array:
	if not _prop_shapes.has(kind):
		var box := StreetLayout.collision_box(kind)
		var shape := PhysicsServer3D.box_shape_create()
		PhysicsServer3D.shape_set_data(shape, box.size * 0.5)
		_prop_shapes[kind] = [shape, box.get_center()]
	return _prop_shapes[kind]


func _free_body() -> void:
	if _body.is_valid():
		PhysicsServer3D.free_rid(_body)
		_body = RID()
	if _fence_body.is_valid():
		PhysicsServer3D.free_rid(_fence_body)
		_fence_body = RID()
	for c in _cells:
		if c.is_valid():
			PhysicsServer3D.free_rid(c)
	_cells.clear()
	for s in _shapes:
		PhysicsServer3D.free_rid(s)
	_shapes.clear()


## Removes the chunk from the world. Call it before dropping the chunk.
func dispose() -> void:
	for i in _instances + _always:
		RenderingServer.free_rid(i)
	_instances.clear()
	_always.clear()
	_shadow_meshes.clear()
	if _occluder_inst.is_valid():
		RenderingServer.free_rid(_occluder_inst)
		_occluder_inst = RID()
	solid = false
	_free_body()


static func free_shared() -> void:
	if _trunk_shape.is_valid():
		PhysicsServer3D.free_rid(_trunk_shape)
		_trunk_shape = RID()
	for s: Array in _prop_shapes.values():
		PhysicsServer3D.free_rid(s[0])
	_prop_shapes.clear()
