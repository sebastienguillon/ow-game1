class_name ChunkBuilder
extends RefCounted
## Turns the City layout of one chunk into nodes: a single mesh for everything
## static (one draw call), then, near the player, trees and colliders.

const SLAB_COLOR := Color(0.62, 0.61, 0.59)

static var _city_material: ShaderMaterial
static var _trunk_mesh: Mesh
static var _crown_mesh: Mesh


static func city_material() -> ShaderMaterial:
	if _city_material == null:
		_city_material = ShaderMaterial.new()
		_city_material.shader = preload("res://shaders/city.gdshader")
	return _city_material


static func trunk_mesh() -> Mesh:
	if _trunk_mesh == null:
		var m := CylinderMesh.new()
		m.top_radius = 0.12
		m.bottom_radius = 0.18
		m.height = 3.2
		m.radial_segments = 6
		m.rings = 1
		var mat := StandardMaterial3D.new()
		mat.albedo_color = Color(0.3, 0.22, 0.15)
		mat.roughness = 1.0
		m.material = mat
		_trunk_mesh = m
	return _trunk_mesh


static func crown_mesh() -> Mesh:
	if _crown_mesh == null:
		var m := SphereMesh.new()
		m.radius = 2.1
		m.height = 3.6
		m.radial_segments = 8
		m.rings = 5
		var mat := StandardMaterial3D.new()
		mat.vertex_color_use_as_albedo = true
		mat.vertex_color_is_srgb = true
		mat.roughness = 0.9
		m.material = mat
		_crown_mesh = m
	return _crown_mesh


## Builds the visual part of chunk `key`.
static func build(key: Vector2i) -> CityChunk:
	var ch := CityChunk.new()
	ch.key = key
	ch.name = "Chunk_%d_%d" % [key.x, key.y]
	var origin := Vector3(key.x * City.CHUNK, 0.0, key.y * City.CHUNK)
	ch.position = origin
	var mb := MeshBuilder.new()
	for bz in range(key.y * 2, key.y * 2 + 2):
		for bx in range(key.x * 2, key.x * 2 + 2):
			var b := Vector2i(bx, bz)
			if City.block_valid(b):
				_add_block(mb, b, origin, ch)
	if not mb.is_empty():
		var mi := MeshInstance3D.new()
		mi.name = "City"
		mi.mesh = mb.commit(null, city_material())
		ch.add_child(mi)
	return ch


static func _add_block(mb: MeshBuilder, b: Vector2i, origin: Vector3, ch: CityChunk) -> void:
	var zone := City.block_zone(b)
	var x0 := b.x * City.BLOCK - origin.x
	var z0 := b.y * City.BLOCK - origin.z
	var e := City.ROAD_HALF
	var s0 := Vector3(x0 + e, 0.0, z0 + e)
	var s1 := Vector3(x0 + City.BLOCK - e, City.CURB_H, z0 + City.BLOCK - e)
	mb.add_box(s0, s1, SLAB_COLOR, City.S_CONCRETE, City.S_SIDEWALK)
	ch.collider_boxes.append(AABB(s0, s1 - s0))
	if zone == City.Zone.PARK or zone == City.Zone.RESIDENTIAL:
		var g := City.LOT_INSET
		mb.add_box(Vector3(x0 + g, City.CURB_H, z0 + g), Vector3(x0 + City.BLOCK - g, City.CURB_H + 0.03, z0 + City.BLOCK - g),
			Color(0.3, 0.42, 0.2), City.S_GRASS, City.S_GRASS)
	for bd: Dictionary in City.block_buildings(b):
		var mn: Vector3 = bd["min"] - origin
		var mx: Vector3 = bd["max"] - origin
		var col: Color = bd["color"]
		var style: float = bd["style"]
		var seed_value: float = bd["seed"]
		if int(bd["roof"]) == 1:
			mb.add_box(mn, mx, col, style, -1.0, seed_value, Color(-1.0, 0.0, 0.0), City.CURB_H)
			mb.add_gable(mn, mx, bd["rise"], bd["ridge_x"], col, bd["roof_color"], style, seed_value, City.CURB_H)
		else:
			var top_style := City.S_CONCRETE if style == City.S_CONCRETE else City.S_ROOF
			mb.add_box(mn, mx, col, style, top_style, seed_value, bd["roof_color"], City.CURB_H)
		if bd["collide"]:
			ch.collider_boxes.append(AABB(mn, mx - mn))
	ch.trees.append_array(City.block_trees(b))


## Adds trees and collision (only near the player).
static func add_detail(ch: CityChunk) -> void:
	if ch.full:
		return
	var detail := Node3D.new()
	detail.name = "Detail"
	var n := ch.trees.size()
	if n > 0:
		var trunks := MultiMesh.new()
		trunks.transform_format = MultiMesh.TRANSFORM_3D
		trunks.mesh = trunk_mesh()
		trunks.instance_count = n
		var crowns := MultiMesh.new()
		crowns.transform_format = MultiMesh.TRANSFORM_3D
		crowns.use_colors = true
		crowns.mesh = crown_mesh()
		crowns.instance_count = n
		for i in n:
			var t: Dictionary = ch.trees[i]
			var p: Vector3 = t["pos"] - ch.position
			var s: float = t["scale"]
			var basis := Basis(Vector3.UP, t["yaw"]).scaled(Vector3(s, s, s))
			trunks.set_instance_transform(i, Transform3D(basis, p + Vector3(0.0, 1.6 * s, 0.0)))
			crowns.set_instance_transform(i, Transform3D(basis, p + Vector3(0.0, 4.4 * s, 0.0)))
			crowns.set_instance_color(i, t["color"])
		for mm in [trunks, crowns]:
			var mmi := MultiMeshInstance3D.new()
			mmi.multimesh = mm
			mmi.visibility_range_end = 450.0
			detail.add_child(mmi)
	var body := StaticBody3D.new()
	body.name = "Collision"
	body.collision_layer = Layers.WORLD
	body.collision_mask = 0
	for box in ch.collider_boxes:
		_add_box_shape(body, box.get_center(), box.size)
	for t: Dictionary in ch.trees:
		var p: Vector3 = t["pos"] - ch.position
		_add_box_shape(body, p + Vector3(0.0, 1.6, 0.0), Vector3(0.45, 3.2, 0.45))
	detail.add_child(body)
	ch.add_child(detail)
	ch.detail = detail
	ch.full = true


static func _add_box_shape(body: StaticBody3D, center: Vector3, size: Vector3) -> void:
	var cs := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = size
	cs.shape = shape
	cs.position = center
	body.add_child(cs)


static func strip_detail(ch: CityChunk) -> void:
	if ch.detail != null:
		ch.detail.queue_free()
		ch.detail = null
	ch.full = false
