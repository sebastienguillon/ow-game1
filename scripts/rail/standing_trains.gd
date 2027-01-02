class_name StandingTrains
extends Node3D
## The trains that wait at the other platforms of a station: Corail carriages, most of them with their locomotive at the far end. Where each car stands is in assets/paris/railway.bin (STANDING in
## tools/paris/railway.py), its model in assets/trains/corail.glb (tools/blender/corail.py). They don't move, so only somebody who comes nearer or goes away changes anything: what is in which batch is looked at every half second.

const ROW := 8                            ## Of a car: its model, its class or number, and the places of its two bogies on the rails. Its front is above the first.
const NEAR := 75.0                        ## Up to here one looks into the carriages (m).
const FAR := 420.0
const SEEN := 3500.0
const SHADOWS := 100.0
const SPARE := 6.0
const SOLID := 500.0                      ## Within this distance of the station they have bodies.
const EVERY := 30                         ## Ticks.
enum { LOCO, COACH, BOGIE_LOCO, BOGIE_COACH }
const MODELS: Array[String] = ["loco", "coach", "bogie_loco", "bogie_coach"]
const SIZES: Array[Vector3] = [Vector3(2.95, 3.60, 17.0), Vector3(2.82, 3.90, 26.2)]       ## Of their bodies.

var focus := Vector3.ZERO
var cars: Array[Transform3D]
var models := PackedInt32Array()          ## Of each part: cars first, then two bogies for each.
var body: StaticBody3D                    ## Of all of them together. It is in the tree while somebody is near.

var _places: Array[Transform3D]
var _data := PackedColorArray()
var _version := PackedInt32Array()        ## 0 near, 1 far, 2 tiny, 3 not there.
var _shaded := PackedByteArray()
var _sets: Array[Array]
var _shadows: Array[InstanceBatch]
var _all: Array[InstanceBatch]
var _tick := 0
var _far_away := false                    ## Nothing of them is in any batch.


func _init(rows: PackedFloat32Array) -> void:
	name = "StandingTrains"
	var bogies: Array[Transform3D]
	var kinds := PackedInt32Array()
	for i in range(0, rows.size(), ROW):
		var model := int(rows[i])
		var p := Vector3(rows[i + 2], rows[i + 3], rows[i + 4])
		var q := Vector3(rows[i + 5], rows[i + 6], rows[i + 7])
		var f := (p - q).normalized()
		var right := f.cross(Vector3.UP).normalized()
		var basis_ := Basis(right, right.cross(f), -f)
		cars.append(Transform3D(basis_, (p + q) * 0.5))
		models.append(model)
		_data.append(Color(0.0, 0.0, 1.0, rows[i + 1]) if model == LOCO else Color(0.0, 0.0, rows[i + 1], 0.0))
		for at: Vector3 in [p, q]:
			bogies.append(Transform3D(basis_, at))
			kinds.append(model + BOGIE_LOCO)
	_places = cars.duplicate()
	_places.append_array(bogies)
	models.append_array(kinds)
	_data.resize(_places.size())
	_version.resize(_places.size())
	_version.fill(3)
	_shaded.resize(_places.size())


## material: that of the cars of the TGV, glass: that of their panes.
func open(material: ShaderMaterial, glass: ShaderMaterial) -> void:
	var meshes := {}
	var scene := (load("res://assets/trains/corail.glb") as PackedScene).instantiate()
	for mi: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		meshes[String(mi.name)] = mi.mesh
	scene.free()
	for model in MODELS:
		for part: String in ["", "_glass", "_far", "_tiny"]:
			if meshes.has(model + part):
				(meshes[model + part] as ArrayMesh).surface_set_material(0, glass if part == "_glass" else material)
		var near: Array[InstanceBatch] = [_batch(meshes[model], "corail " + model)]
		if meshes.has(model + "_glass"):
			near.append(_batch(meshes[model + "_glass"], "corail glass " + model))
		_sets.append(near)
		_sets.append([_batch(meshes[model + "_far"], "corail far " + model)])
		_sets.append([_batch(meshes[model + "_tiny"], "corail tiny " + model)])
		_sets.append([])
		var shadow := _batch(meshes[model + "_far"], "corail shadow " + model)
		shadow.node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		_shadows.append(shadow)
	body = StaticBody3D.new()
	body.collision_layer = Layers.WORLD
	body.collision_mask = 0
	for i in cars.size():
		var shape := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = SIZES[models[i]] - Vector3(0.0, 0.5, 0.0)
		shape.shape = box
		shape.transform = cars[i].translated_local(Vector3.UP * (0.5 + box.size.y * 0.5))
		body.add_child(shape)


func _batch(mesh: Mesh, title: String) -> InstanceBatch:
	var b := InstanceBatch.new(mesh, title.to_pascal_case(), false, 16, false)
	add_child(b.node)
	_all.append(b)
	return b


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE and body != null and body.get_parent() == null:
		body.free()


func step() -> void:
	_tick += 1
	if _tick % EVERY == 1:
		look()


## Puts every car into the batch for its distance.
func look() -> void:
	if _places.is_empty() or (_far_away and _places[0].origin.distance_to(focus) > SEEN + 700.0):
		return
	var nearest := INF
	for i in _places.size():
		var model := models[i]
		var d := _places[i].origin.distance_to(focus)
		nearest = minf(nearest, d)
		var old := _version[i]
		var version := 0
		if d > NEAR + (SPARE if old == 0 else 0.0):
			version = 1 if d < FAR + (SPARE if old == 1 else 0.0) else 2 if d < SEEN else 3
		if version != old:
			for b: InstanceBatch in _sets[model * 4 + old]:
				b.remove(i)
			for b: InstanceBatch in _sets[model * 4 + version]:
				b.add(i, _places[i], _data[i])
			_version[i] = version
		var shaded := d < SHADOWS and version < 3
		if shaded != (_shaded[i] == 1):
			_shaded[i] = 1 if shaded else 0
			if shaded:
				_shadows[model].add(i, _places[i], _data[i])
			else:
				_shadows[model].remove(i)
	for b in _all:
		b.flush()
	_far_away = nearest > SEEN + SPARE
	var solid := nearest < SOLID
	if solid != (body.get_parent() != null):
		if solid:
			add_child(body)
		else:
			remove_child(body)
