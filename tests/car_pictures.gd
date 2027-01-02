extends SceneTree
## Pictures of a car as the game shows it, from all sides, near and far, by day and at night. To compare a model with photos while building it.
##
##   Godot --audio-driver Dummy --path . -s res://tests/car_pictures.gd -- --out=C:/some/folder --car=samba --views=front,rear,side,quarter-mid,rear-night-brake
##         [--models=C:/folder/with/a/new/glb] [--extra=C:/views.json] [--driver] [--columns=2]
##
## Saves a picture per view and all of them as all.png, and prints the triangles of every version. A dozen take a minute.
## Views: front rear side left; quarter quarterl (from behind) nose nosel (from ahead); above aboveb top; face faceq lampq prof badge (the nose); tail deck low br bq (the tail);
##   flank door wing pillar pillarf sail roofb (parts of the side and the roof); hub hubr (wheels); inside.
## After a dash, in any order: night; mid (16 to 68 m), far (68 to 105 m), tiny (beyond, and the shadow of the near car); noshadow (what stays then on a pane is a reflection
##   or the model); red, navy, white, yellow or a colour such as 397897 (otherwise the car's own paint); brake; lit (somebody is at the wheel); up, half (headlamps that rise).
## --models takes a model from there instead of assets/vehicles, without importing it. --extra has views of your own: {"grille": [[right, up, back], distance, [right, up, back], angle]}:
##   which way the camera lies, how far (m), what it looks at (m from the middle of the car on the road; the nose is at negative "back"), and its angle (degrees).

const SIZE := Vector2i(1280, 800)
const PAINTS := {"red": Color(0.590, 0.013, 0.013), "navy": Color(0.012, 0.030, 0.130), "white": Color(0.72, 0.72, 0.69), "yellow": Color(0.80, 0.42, 0.012)}
## Which way the camera lies from the car (right, up, back), for the views that show all of it.
const AROUND := {
	"quarter": Vector3(-0.72, 0.19, 0.75), "quarterl": Vector3(0.72, 0.19, 0.75), "nose": Vector3(0.75, 0.165, -0.72), "nosel": Vector3(-0.75, 0.165, -0.72),
	"side": Vector3(1.0, 0.035, 0.0), "left": Vector3(-1.0, 0.035, 0.0), "above": Vector3(0.55, 0.62, -0.62), "aboveb": Vector3(-0.55, 0.62, 0.62), "top": Vector3(0.0, 1.0, -0.02)}

var args := {}
var game: Node
var camera := Camera3D.new()
var own_views := {}


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		var pair := a.trim_prefix("--").split("=")
		args[pair[0]] = pair[1] if pair.size() > 1 else ""
	root.size = SIZE
	create_timer(170.0).timeout.connect(quit.bind(1))      # whatever happens
	run()


func run() -> void:
	DirAccess.make_dir_recursive_absolute(args["out"])
	if args.has("extra"):
		own_views = JSON.parse_string(FileAccess.get_file_as_string(args["extra"]))
	game = load("res://scenes/main.tscn").instantiate()
	game.args = {"cars": "0", "peds": "0", "hour": "14.2", "shots": args["out"], "shot-times": "9999"}
	root.add_child(game)
	for i in 90:
		await process_frame
	for c: CanvasLayer in game.find_children("*", "CanvasLayer", true, false):
		c.visible = false
	game.player.visible = false
	for v: Node in get_nodes_in_group("vehicles") + game.find_children("*", "RigidBody3D", true, false):
		(v as Node3D).visible = false
	game.process_mode = Node.PROCESS_MODE_DISABLED
	root.add_child(camera)
	camera.make_current()
	for kind: String in args["car"].split(","):
		if args.has("models"):
			_take(VehicleFactory.preset_of(kind)["model"])
		await _pictures(kind)
	OS.kill(OS.get_process_id())      # taking the city down can hang after a model was loaded by hand, and everything is saved


## A model that is not imported, in the place of the one from assets/vehicles.
func _take(model: String) -> void:
	var file: String = args["models"].path_join(model + ".glb")
	if not FileAccess.file_exists(file):
		return
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	doc.append_from_file(file, state)
	var scene := doc.generate_scene(state)
	var parts := {}
	for n: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		parts[String(n.name)] = n.mesh
	for n: ImporterMeshInstance3D in scene.find_children("*", "ImporterMeshInstance3D", true, false):
		parts[String(n.name)] = n.mesh.get_mesh()
	Look.read_popup(model, scene)
	for part: String in parts:
		parts[part].surface_set_material(0, Look.glass_material() if part == "glass" else Look.car_material(model))
	scene.free()
	Look._car_meshes[model] = parts
	VehicleFactory._mid_meshes.erase(model)


func _triangles(mesh: Mesh) -> int:
	var n := 0
	for i in mesh.get_surface_count():
		n += (mesh.surface_get_arrays(i)[Mesh.ARRAY_INDEX] as PackedInt32Array).size() / 3
	return n


func _pictures(kind: String) -> void:
	var p := VehicleFactory.preset_of(kind)
	var line := "TRIANGLES %s " % kind
	for part: String in ["body", "glass", "wheel", "far", "tiny"]:
		line += " %s %d" % [part, _triangles(Look.car_mesh(p["model"], part))]
	print(line, " mid ", _triangles(VehicleFactory.mid_mesh(kind)))
	var at: Vector3 = game.player.global_position + Vector3(3.0, 0.0, -10.0)
	at.y = City.ground_height(at.x, at.z)
	var own := VehicleFactory.default_color(kind)
	var car := VehicleFactory.create(kind, own)
	car.process_mode = Node.PROCESS_MODE_DISABLED
	root.add_child(car)
	car.global_position = at + Vector3.UP * car.ride_height
	if args.has("driver") and car.occupant:
		car.occupant.show()
	var light := MeshInstance3D.new()
	light.position = at
	light.mesh = Look.car_mesh(p["model"], "far")
	root.add_child(light)
	var views: PackedStringArray = args["views"].split(",")
	var columns := int(args.get("columns", "2"))
	var sheet: Image
	for k in views.size():
		var how := views[k].split("-")
		var paint := own
		for word in how:
			paint = PAINTS.get(word, Color(word) if word.length() == 6 and word.is_valid_html_color() else paint)
		var version := "mid" if "mid" in how else "far" if "far" in how else "tiny" if "tiny" in how else ""
		car.visible = version == ""
		light.visible = version != ""
		if version != "":
			light.mesh = VehicleFactory.mid_mesh(kind) if version == "mid" else Look.car_mesh(p["model"], version)
		car.rise = 1.0 if "up" in how else 0.5 if "half" in how else 0.0
		car.set_paint(paint)
		var look := Vector4(paint.r, paint.g, paint.b, (1.0 if "brake" in how else 0.5 if "lit" in how else 0.0) + Vehicle.LIFTED * car.rise * Vehicle.RISE_STEPS)
		light.set_instance_shader_parameter("look", look)
		if "brake" in how or "lit" in how:
			car.body_mesh.set_instance_shader_parameter("look", look)
		game.tod.hour = 22.0 if "night" in how else 14.2
		game.tod.apply()
		game.tod.sun.shadow_enabled = "noshadow" not in how
		_aim(how[0], p, at)
		for i in 3:
			await RenderingServer.frame_post_draw
		var picture := root.get_texture().get_image()
		picture.convert(Image.FORMAT_RGB8)
		picture.save_png("%s/%s_%s.png" % [args["out"], kind, views[k]])
		var size := picture.get_size()      # the game may change the size of the window
		if sheet == null:
			sheet = Image.create_empty(size.x * columns, size.y * ceili(float(views.size()) / columns), false, Image.FORMAT_RGB8)
		sheet.blit_rect(picture, Rect2i(Vector2i.ZERO, size), Vector2i(k % columns, k / columns) * size)
	sheet.save_png("%s/%s.png" % [args["out"], "all" if args["car"] == kind else "all_" + kind])
	car.free()
	light.free()


## Puts the camera where a view wants it. Sizes come from the preset, so that vans and buses fit too.
func _aim(view: String, p: Dictionary, at: Vector3) -> void:
	var long: float = p["length"]
	var tall: float = p["clearance"] + p["body_h"] + p["cabin_h"]
	var up := tall / 1.41      # 1 for a car, about 1.65 for a van
	var z: float = p.get("body_z", 0.0)
	var front := z - long * 0.5
	var back := z + long * 0.5
	var axle: float = p["wheelbase"] * 0.5
	var way: Vector3
	var far: float
	var aim := Vector3(0.0, tall * 0.49, z)
	var angle := 23.0
	if own_views.has(view):
		var v: Array = own_views[view]
		way = Vector3(v[0][0], v[0][1], v[0][2])
		far = v[1]
		aim = Vector3(v[2][0], v[2][1], v[2][2])
		angle = v[3]
	elif AROUND.has(view):
		way = AROUND[view]
		far = maxf(long * 1.55, tall * 4.2)
		if view == "top":
			far = long * 2.3
		angle = 26.0 if view in ["side", "left", "top"] else 23.0
	else:
		match view:
			"front", "rear":
				way = Vector3(0.0, 0.07, 1.0 if view == "rear" else -1.0)
				far = maxf(p["width"] * 2.1, tall * 2.65)
				aim.z = back if view == "rear" else front
			"faceq": way = Vector3(0.80, 0.16, -0.95); far = 2.7 * up; aim = Vector3(0.38, 0.60 * up, front + 0.17); angle = 26.0
			"face": way = Vector3(0.10, 0.10, -1.0); far = 3.2 * up; aim = Vector3(0.10, 0.60 * up, front + 0.17); angle = 30.0
			"prof": way = Vector3(1.0, 0.03, -0.04); far = 3.6 * up; aim = Vector3(0.0, 0.60 * up, front + 0.34); angle = 22.0
			"lampq": way = Vector3(0.45, 0.12, -1.0); far = 2.0; aim = Vector3(p["lamps"], 0.62 * up, front + 0.17); angle = 24.0
			"badge": way = Vector3(0.12, 0.10, -1.0); far = 1.6; aim = Vector3(0.0, 0.62 * up, front + 0.10); angle = 22.0
			"tail": way = Vector3(-0.62, 0.16, 0.78); far = 3.6 * up; aim = Vector3(-0.25, 0.70 * up, z + long * 0.32); angle = 34.0
			"deck": way = Vector3(-0.60, 0.42, 0.78); far = 4.2 * up; aim = Vector3(0.0, 0.80 * up, z + long * 0.24); angle = 34.0
			"low": way = Vector3(-0.72, 0.20, 0.70); far = 5.6 * up; aim = Vector3(0.0, 0.72 * up, z + long * 0.18); angle = 30.0
			"br": way = Vector3(-0.22, 0.16, 1.0); far = 2.3; aim = Vector3(-0.40, 0.75 * up, back - 0.12); angle = 19.0
			"bq": way = Vector3(0.22, 0.16, 1.0); far = 2.3; aim = Vector3(0.40, 0.75 * up, back - 0.12); angle = 19.0
			"flank": way = Vector3(1.0, 0.10, -0.22); far = 4.6 * up; angle = 38.0
			"door": way = Vector3(-0.96, 0.20, -0.30); far = 3.4; aim = Vector3(-0.20, 0.80 * up, z + 0.05); angle = 38.0
			"wing": way = Vector3(1.0, 0.12, -0.18); far = 2.4 * up; aim = Vector3(0.70, 0.62 * up, z - long * 0.18); angle = 24.0
			"pillar": way = Vector3(1.0, 0.12, 0.25); far = 2.6 * up; aim = Vector3(0.60, 0.90 * up, z + long * 0.22); angle = 24.0
			"pillarf": way = Vector3(0.85, 0.15, -0.55); far = 2.6 * up; aim = Vector3(0.60, 0.95 * up, p["cabin_front"] + 0.10); angle = 28.0
			"sail": way = Vector3(-0.80, 0.30, 0.52); far = 2.6 * up; aim = Vector3(-0.55, 0.88 * up, z + long * 0.17); angle = 30.0
			"roofb": way = Vector3(-0.40, 0.75, 0.62); far = 4.0 * up; aim = Vector3(0.0, tall * 0.8, z + long * 0.20); angle = 38.0
			"hub": way = Vector3(1.0, 0.06, -0.12); far = 1.9; aim = Vector3(p["track"] * 0.5 + 0.10, p["wheel_r"], -axle)
			"hubr": way = Vector3(1.0, 0.06, 0.12); far = 1.9; aim = Vector3(p.get("track_rear", p["track"]) * 0.5 + 0.10, float(p.get("wheel_r_rear", p["wheel_r"])), axle)
			"inside": way = Vector3(-0.90, 0.35, -0.20); far = 1.6; aim = Vector3(0.0, 0.75 * up, -0.10); angle = 45.0
			_: push_error("There is no view called " + view)
	camera.fov = angle
	camera.position = at + aim + way.normalized() * far
	camera.look_at(at + aim)
	camera.reset_physics_interpolation()
