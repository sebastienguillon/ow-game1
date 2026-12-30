class_name ChunkDetail
extends RefCounted
## Everything that replaces the simple version of a chunk when the player comes near:
## one mesh per block with modelled buildings and ground, plus trees, plants, lamps,
## signs and street furniture.
##
## build() runs on worker threads. The main thread then calls show_blocks() and, over the
## next frames, show_things() until it returns true.

const OFF := RenderingServer.SHADOW_CASTING_SETTING_OFF
const ONLY := RenderingServer.SHADOW_CASTING_SETTING_SHADOWS_ONLY

## How far things are drawn: [mesh, from, to (0: no limit), its shadow if not as usual] (m). See Look.thing_mesh.
## Leaves are pictures on cards; their shadows would cost as much as they do, so solid shapes throw them instead.
const THINGS := {
	"tree": [["near", 0.0, 48.0, OFF], ["far", 48.0, 0.0, OFF], ["shade", 0.0, 38.0, ONLY], ["far_shade", 38.0, 115.0, ONLY]],
	"round_tree": [["round_near", 0.0, 56.0, OFF], ["round_far", 56.0, 0.0, OFF], ["round_shade", 0.0, 38.0, ONLY], ["round_far_shade", 38.0, 115.0, ONLY]],
	"plane_tree": [["plane_near", 0.0, 60.0, OFF], ["plane_far", 60.0, 0.0, OFF], ["plane_shade", 0.0, 38.0, ONLY], ["plane_far_shade", 38.0, 115.0, ONLY]],
	"pit": [["pit", 0.0, 60.0]],
	"bush": [["bush", 0.0, 130.0]],
	"lamp": [["lamp", 0.0, 260.0]],
	"stop": [["stop", 0.0, 140.0]],
	"bench": [["bench", 0.0, 110.0]],
	"bin": [["bin", 0.0, 100.0]],
	"hydrant": [["hydrant", 0.0, 90.0]],
	"mailbox": [["mailbox", 0.0, 110.0]],
	"newsbox": [["newsbox", 0.0, 100.0]],
	"bikerack": [["bikerack", 0.0, 90.0]],
}

var key := Vector2i.ZERO
var origin := Vector3.ZERO
var blocks: Array[ArrayMesh] = []
var shade: ArrayMesh               ## Seen only by the sun (Paris).
var batches: Array = []            ## [MultiMesh, whether it casts shadows] (Paris).
var plate_batches: Array = []      ## Raw street-plate [PackedFloat32Array, AABB] remapped onto ParisPlates on show_blocks().
var things: Array = []             ## [kind, Transform3D (world)]
var _plate_meshes: Array[MultiMesh] = []
var _held_plates := PackedInt32Array()
var _instances: Array[RID] = []
var _shadow_casters: Array = []    ## [RID, shadow_mode] toggled off when chunk is beyond Look.SHADOW_REACH.
var _casts := true
var _shown := 0


static func build(k: Vector2i) -> ChunkDetail:
	var d := ChunkDetail.new()
	d.key = k
	d.origin = Vector3(k.x * City.CHUNK, 0.0, k.y * City.CHUNK)
	var shift := Transform3D(Basis.IDENTITY, d.origin)
	for i in 4:
		var b := k * 2 + Vector2i(i % 2, i / 2)
		var mb := MeshBuilder.new()
		if i == 0:
			ChunkBuilder.add_promenade(mb, d.origin)
		if City.block_valid(b):
			for t: Array in _build_block(mb, b, d.origin):
				d.things.append([t[0], shift * (t[1] as Transform3D)])
			_place_things(b, d.things)
		if not mb.is_empty():
			d.blocks.append(mb.commit(null, Look.city_material()))
	return d


## Models what stands on block `b`. Returns the plants that go with it.
static func _build_block(mb: MeshBuilder, b: Vector2i, from: Vector3) -> Array:
	var rg := City.rng(b.x, b.y, 77)
	var facades := FacadeBuilder.new(mb, rg)
	var houses := HouseBuilder.new(mb, rg)
	GroundBuilder.new(mb, rg).add_ground(b, from)
	var lot := Rect2(b.x * City.BLOCK + City.LOT_INSET - from.x, b.y * City.BLOCK + City.LOT_INSET - from.z, City.LOT_SIZE, City.LOT_SIZE)
	for bd: Dictionary in City.block_buildings(b):
		var mn: Vector3 = bd["min"] - from
		var mx: Vector3 = bd["max"] - from
		match float(bd["style"]):
			City.S_OFFICE, City.S_APARTMENT:
				facades.add_building(bd, mn, mx, lot)
			City.S_HOUSE:
				houses.add_house(bd, mn, mx, lot)
			City.S_INDUSTRIAL:
				houses.add_warehouse(bd, mn, mx, lot)
			_:
				mn.y -= 1.0      # rooftop machinery stands on the roof, behind the parapet
				mb.add_box(mn, mx, bd["color"], City.S_CONCRETE, City.S_CONCRETE, bd["seed"], bd["roof_color"], City.CURB_H)
	return houses.things


static func _place_things(b: Vector2i, out: Array) -> void:
	for t: Dictionary in City.block_trees(b):
		out.append(["tree", Transform3D(Basis(Vector3.UP, t["yaw"]).scaled(Vector3.ONE * float(t["scale"])), t["pos"])])
		if t.has("edge"):
			out.append(["pit", Transform3D(Basis.IDENTITY, t["pos"])])
	for p: Array in StreetLayout.props(b) + StreetLayout.park_props(b):
		out.append([p[0], Transform3D(Basis(Vector3.UP, p[2]), p[1])])


func show_blocks(scenario: RID, cast_shadows := true) -> void:
	_casts = cast_shadows
	var xf := Transform3D(Basis.IDENTITY, origin)
	for m in blocks:
		var i := RenderingServer.instance_create2(m.get_rid(), scenario)
		RenderingServer.instance_set_transform(i, xf)
		if not cast_shadows:
			RenderingServer.instance_geometry_set_cast_shadows_setting(i, OFF)
		_instances.append(i)
		_shadow_casters.append([i, RenderingServer.SHADOW_CASTING_SETTING_ON])
	if shade:
		var i := RenderingServer.instance_create2(shade.get_rid(), scenario)
		RenderingServer.instance_set_transform(i, xf)
		RenderingServer.instance_geometry_set_cast_shadows_setting(i, ONLY)
		if not cast_shadows:
			RenderingServer.instance_set_visible(i, false)
		_instances.append(i)
		_shadow_casters.append([i, ONLY])
	for b: Array in batches:
		var i := RenderingServer.instance_create2((b[0] as MultiMesh).get_rid(), scenario)
		RenderingServer.instance_set_transform(i, xf)
		var shadow: Variant = b[1]
		var mode: int = (RenderingServer.SHADOW_CASTING_SETTING_ON if shadow else OFF) if shadow is bool else int(shadow)
		if mode == ONLY:
			RenderingServer.instance_geometry_set_cast_shadows_setting(i, ONLY)
			if not cast_shadows:
				RenderingServer.instance_set_visible(i, false)
			_shadow_casters.append([i, ONLY])
		elif mode != OFF:
			if not cast_shadows:
				RenderingServer.instance_geometry_set_cast_shadows_setting(i, OFF)
			_shadow_casters.append([i, mode])
		else:
			RenderingServer.instance_geometry_set_cast_shadows_setting(i, OFF)
		if b.size() > 2:
			var begin: float = b[2]
			var end: float = b[3]
			if begin > 0.0 or end > 0.0:
				RenderingServer.instance_geometry_set_visibility_range(i, begin, end, 0.0, 0.0, RenderingServer.VISIBILITY_RANGE_FADE_DISABLED)
		_instances.append(i)


	if not plate_batches.is_empty():
		var plate_mesh := ParisDetail.thing("plate")
		var plate_range: float = ParisDetail.BATCH_RANGE.get("plate", 0.0)
		for pb: Array in plate_batches:
			var data: PackedFloat32Array = pb[0]
			var bounds: AABB = pb[1]
			for off in range(0, data.size(), 16):
				var raw_id := roundi(data[off + 12] * 255.0) + roundi(data[off + 13] * 255.0) * 256
				var slot := ParisPlates.acquire(raw_id)
				_held_plates.append(raw_id)
				data[off + 12] = float(slot) / 255.0
				data[off + 13] = 0.0
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_custom_data = true
			mm.mesh = plate_mesh
			mm.instance_count = data.size() / 16
			mm.custom_aabb = bounds.grow(4.0)
			mm.buffer = data
			_plate_meshes.append(mm)
			var pi := RenderingServer.instance_create2(mm.get_rid(), scenario)
			RenderingServer.instance_set_transform(pi, xf)
			RenderingServer.instance_geometry_set_cast_shadows_setting(pi, OFF)
			if plate_range > 0.0:
				RenderingServer.instance_geometry_set_visibility_range(pi, 0.0, plate_range, 0.0, 0.0, RenderingServer.VISIBILITY_RANGE_FADE_DISABLED)
			_instances.append(pi)
		plate_batches.clear()


## Toggles shadow casting on all detailed chunk geometry (chunks beyond Look.SHADOW_REACH skip shadow passes).
func set_cast_shadows(on: bool) -> void:
	if on == _casts:
		return
	_casts = on
	for s: Array in _shadow_casters:
		if s[1] == ONLY:
			RenderingServer.instance_set_visible(s[0], on)
		else:
			RenderingServer.instance_geometry_set_cast_shadows_setting(s[0], s[1] if on else OFF)


## Puts more things in the world until the clock reaches `until` (microseconds). True when all are there.
func show_things(scenario: RID, until: int) -> bool:
	while _shown < things.size():
		var t: Array = things[_shown]
		for lod: Array in THINGS[t[0]]:
			var i := RenderingServer.instance_create2(Look.thing_mesh(lod[0]).get_rid(), scenario)
			RenderingServer.instance_set_transform(i, t[1])
			RenderingServer.instance_geometry_set_visibility_range(i, lod[1], lod[2], 0.0, 0.0, RenderingServer.VISIBILITY_RANGE_FADE_DISABLED)
			if lod.size() > 3:
				RenderingServer.instance_geometry_set_cast_shadows_setting(i, lod[3])
			_instances.append(i)
		_shown += 1
		if _shown % 8 == 0 and Time.get_ticks_usec() > until:
			return _shown == things.size()
	return true


## Takes things out of the world until the clock reaches `until`. True when nothing is left.
func remove(until: int) -> bool:
	_shadow_casters.clear()
	while not _instances.is_empty():
		RenderingServer.free_rid(_instances.pop_back())
		if _instances.size() % 16 == 0 and Time.get_ticks_usec() > until:
			return _instances.is_empty()
	if not _held_plates.is_empty():
		for pid in _held_plates:
			ParisPlates.release(pid)
		_held_plates = PackedInt32Array()
		_plate_meshes.clear()
	return true
