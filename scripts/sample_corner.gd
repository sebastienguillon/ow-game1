class_name SampleCorner
extends Node3D
## What stands on the sample corner besides buildings and traffic: shop names, detailed
## trees, street furniture, lamps, two people talking, and a probe that captures the
## surroundings for reflections.
##
## Everything is placed relative to the middle of the crossing. Pedestrians walk between
## 9.2 and 10.6 m from the street's centerline, so furniture stays outside that strip.

const CURB := 7.55            ## Furniture along the curb.
const LAMP_SPACING := 26.0
const TREE_NEAR := 55.0       ## Closer trees show every leaf.
const LABEL_RANGE := 120.0

var _trees: Array[Vector3] = []


static func create(corner: Vector2i, chunks: ChunkManager) -> SampleCorner:
	var s := SampleCorner.new()
	s.name = "SampleCorner"
	s.position = City.intersection_pos(corner)
	for ch: CityChunk in chunks.chunks.values():
		for sign_: Dictionary in ch.signs:
			s._add_sign(sign_, ch.origin)
	for b: Vector2i in Realistic.detailed:
		for t: Dictionary in City.block_trees(b):
			s._add_tree(t)
	s._furnish()
	s._add_talkers()
	s._add_probe()
	return s


func _exit_tree() -> void:
	Realistic.lamps.clear()


func _add_sign(info: Dictionary, origin: Vector3) -> void:
	var l := Label3D.new()
	l.text = info["text"]
	l.font_size = 96
	l.outline_size = 0
	l.pixel_size = minf(0.42 / 96.0, float(info["width"]) / (l.text.length() * 62.0))
	l.modulate = info["color"]
	l.shaded = true
	l.double_sided = false
	l.alpha_cut = Label3D.ALPHA_CUT_DISCARD
	l.alpha_antialiasing_mode = BaseMaterial3D.ALPHA_ANTIALIASING_ALPHA_TO_COVERAGE
	l.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	l.visibility_range_end = LABEL_RANGE
	var at: Transform3D = info["at"]
	l.transform = Transform3D(at.basis, at.origin + origin - position)
	add_child(l)


# --- Trees ------------------------------------------------------------------------------------

## Two meshes, one for each distance. The chunk keeps the trunk's collision.
func _add_tree(t: Dictionary) -> void:
	var at: Vector3 = t["pos"] - position
	_trees.append(at)
	var xf := Transform3D(Basis(Vector3.UP, t["yaw"]).scaled(Vector3.ONE * float(t["scale"])), at)
	var near := _mesh(Realistic.tree_mesh("near"), xf)
	near.visibility_range_end = TREE_NEAR
	var far := _mesh(Realistic.tree_mesh("far"), xf)
	far.visibility_range_begin = TREE_NEAR
	_mesh(Realistic.prop_mesh("pit"), Transform3D(Basis.IDENTITY, at)).visibility_range_end = 80.0


func _mesh(mesh: Mesh, xf: Transform3D) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = mesh
	m.transform = xf
	m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	add_child(m)
	return m


# --- Street furniture -----------------------------------------------------------------------------

func _furnish() -> void:
	# Each arm of the crossing: stop sign where drivers arrive, lamp on the other side.
	for k in 4:
		var turn := Basis(Vector3.UP, k * PI * 0.5)
		_place("stop", turn * Vector3(12.3, 0.0, -CURB), k * PI * 0.5 + PI * 0.5)
		for i in 3:
			_place("lamp", _clear_of_trees(turn, 11.4 + i * LAMP_SPACING, CURB - 0.05), k * PI * 0.5 + PI)
	for spot: Array in [
			# On the sunny side, east of the crossing.
			["bin", 13.4, -7.75, 0.0], ["hydrant", 17.2, -7.6, PI], ["mailbox", 18.7, -7.75, PI], ["bench", 22.0, -7.8, 0.0],
			["newsbox", 25.6, -7.7, 0.0], ["newsbox", 26.2, -7.7, 0.0], ["bikerack", 28.0, -7.7, PI * 0.5], ["bikerack", 28.9, -7.7, PI * 0.5],
			# The other corners.
			["bin", -7.75, -13.2, -PI * 0.5], ["bench", -7.8, -21.0, -PI * 0.5], ["newsbox", -17.0, -7.7, 0.0],
			["mailbox", -7.75, 13.6, -PI * 0.5], ["bin", -14.2, 7.75, PI], ["hydrant", -19.0, 7.6, 0.0], ["bench", -24.0, 7.8, PI],
			["bin", 7.75, 14.0, PI * 0.5], ["bikerack", 19.5, 7.7, PI * 0.5], ["bikerack", 20.4, 7.7, PI * 0.5], ["bench", 24.5, 7.8, PI]]:
		_place(spot[0], Vector3(spot[1], 0.0, spot[2]), spot[3])


## A spot `along` an arm of the crossing, moved outward until no tree is in the way.
func _clear_of_trees(turn: Basis, along: float, side: float) -> Vector3:
	var p := turn * Vector3(along, 0.0, side)
	for i in 8:
		if _trees.all(func(t: Vector3) -> bool: return Vector2(t.x - p.x, t.z - p.z).length() > 2.6):
			break
		p = turn * Vector3(along + (i + 1) * 0.8, 0.0, side)
	return p


## `yaw` 0 faces +Z.
func _place(what: String, at: Vector3, yaw: float) -> void:
	for t in _trees:
		if what != "stop" and Vector2(t.x - at.x, t.z - at.z).length() < 1.6:
			return
	var xf := Transform3D(Basis(Vector3.UP, yaw), Vector3(at.x, City.CURB_H, at.z))
	var mesh := Realistic.prop_mesh(what)
	_mesh(mesh, xf).visibility_range_end = 220.0 if what == "lamp" else 110.0
	var box := mesh.get_aabb()
	if what == "lamp" or what == "stop":
		box = AABB(Vector3(-0.12, 0.0, -0.12), Vector3(0.24, box.end.y, 0.24))     # the post alone
	var shape := BoxShape3D.new()
	shape.size = box.size
	var cs := CollisionShape3D.new()
	cs.shape = shape
	cs.position = box.get_center()
	var body := StaticBody3D.new()
	body.collision_layer = Layers.WORLD
	body.collision_mask = 0
	body.transform = xf
	body.add_child(cs)
	add_child(body)
	if what == "lamp":
		_add_light(xf * Vector3(0.0, 7.95, 2.45), at.length() < 16.0)


## `main`: one of the lamps at the crossing itself, whose light casts shadows.
func _add_light(at: Vector3, main: bool) -> void:
	var l := SpotLight3D.new()
	l.position = at
	l.rotation.x = -PI * 0.5
	l.light_color = Color(1.0, 0.76, 0.5)
	l.spot_range = 17.0
	l.spot_angle = 68.0
	l.spot_angle_attenuation = 0.8
	l.spot_attenuation = 1.0
	l.shadow_enabled = main
	l.distance_fade_enabled = true
	l.distance_fade_begin = 90.0
	l.distance_fade_length = 20.0
	l.visible = false
	add_child(l)
	Realistic.lamps.append(l)


# --- People and reflections ------------------------------------------------------------------------

## Two people chatting beside a shop window.
func _add_talkers() -> void:
	var spots := [["woman_casual", Vector3(15.2, City.CURB_H, -11.2), 1.75], ["man_suit", Vector3(16.15, City.CURB_H, -11.3), -1.5]]
	for s: Array in spots:
		var p := Person.create(s[0])
		p.idle_clip = "talk" if s[0] == "man_suit" else "idle"
		p.position = s[1]
		p.rotation.y = -float(s[2])
		add_child(p)


## Captured once, so it costs nothing afterwards.
func _add_probe() -> void:
	var p := ReflectionProbe.new()
	p.size = Vector3(60.0, 40.0, 60.0)
	p.origin_offset = Vector3(0.0, -17.0, 0.0)
	p.position.y = 20.0
	p.update_mode = ReflectionProbe.UPDATE_ONCE
	p.max_distance = 300.0
	p.ambient_mode = ReflectionProbe.AMBIENT_DISABLED
	p.enable_shadows = true
	p.cull_mask = 1
	add_child(p)
