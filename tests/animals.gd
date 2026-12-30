extends SceneTree
## Draws the animals of the zoo on the square before Notre-Dame, a row per kind: every clip, seen from the side, then from the front, the back and above. Look at it after any change to tools/animals.
##
##   Godot --audio-driver Dummy --path . -s res://tests/animals.gd -- --out=C:/some/folder [--kind=elephant,lion] [--hour=15] [--version=0|1|2] [--clip=walk] [--close=x,y,f,distance,yaw,pitch]
##
## --clip draws eight pictures of one clip instead. --close looks at one place of the body (metres, in the animal's own space) from near by; several of them, with ; in between, make a picture each.

const WIDE := Vector2i(1600, 440)
const STAND := ParisMap.START + Vector3(0.0, 140.0, 0.0)

var args := {}
var game: Node
var camera := Camera3D.new()


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		var pair := a.trim_prefix("--").split("=")
		args[pair[0]] = pair[1] if pair.size() > 1 else ""
	create_timer(90.0).timeout.connect(quit.bind(1))      # whatever happens
	run()


func frames(n: int) -> void:
	for i in n:
		await process_frame


func run() -> void:
	game = load("res://scenes/main.tscn").instantiate()
	game.args = {"cars": "0", "peds": "0", "hour": args.get("hour", "15"), "shots": args["out"], "shot-times": "9999"}
	root.add_child(game)
	await frames(20)
	for c: CanvasLayer in game.find_children("*", "CanvasLayer", true, false):
		c.visible = false
	game.player.visible = false
	for v: Node in get_nodes_in_group("vehicles") + game.find_children("*", "RigidBody3D", true, false):
		(v as Node3D).visible = false
	# A plain stage high above the roofs: nothing stands in the way there, and the light is that of the game.
	var stage := MeshInstance3D.new()
	var floor_mesh := PlaneMesh.new()
	floor_mesh.size = Vector2(400.0, 400.0)
	var grey := ShaderMaterial.new()
	grey.shader = Shader.new()
	grey.shader.code = "shader_type spatial;\n#include \"res://shaders/city_light.gdshaderinc\"\nvoid fragment() { ALBEDO = vec3(0.13, 0.13, 0.1); ROUGHNESS = 1.0; SPECULAR = 0.1; CITY_LIGHT }"
	floor_mesh.material = grey
	stage.mesh = floor_mesh
	root.add_child(stage)
	stage.position = STAND
	root.add_child(camera)
	camera.make_current()
	for kind: String in args["kind"].split(","):
		var k := AnimalKind.new(kind)
		k.finish()
		if args.has("close"):
			var number := 0
			for c: String in args["close"].split(";"):
				await _draw_close(k, PackedFloat32Array(Array(c.split(",")).map(func(t: String) -> float: return t.to_float())), number)
				number += 1
		else:
			await _draw(k)
	quit()


func _draw_close(k: AnimalKind, c: PackedFloat32Array, number: int) -> void:
	var batch := InstanceBatch.new(k.meshes[int(args.get("version", "0"))], "Animals", true, 1, false)
	root.add_child(batch.node)
	batch.add(0, Transform3D(Basis(), STAND), Color(k.row(args.get("clip", "stand"), 0.0), 0.0, 0.0, 1.0))
	batch.flush()
	camera.fov = 30.0
	var middle := STAND + Vector3(c[0], c[1], -c[2])
	camera.position = middle + Basis.from_euler(Vector3(deg_to_rad(-c[5]), deg_to_rad(c[4]), 0.0)) * Vector3(0.0, 0.0, c[3])
	camera.look_at(middle)
	await frames(6)
	root.get_texture().get_image().save_png("%s/%s_close%d.png" % [args["out"], k.name, number])
	batch.node.queue_free()


func _draw(k: AnimalKind) -> void:
	var stand := STAND
	var box := k.meshes[0].get_aabb()
	var long := maxf(box.size.z, box.size.y * 0.8) * 1.12
	var version := int(args.get("version", "0"))
	var batch := InstanceBatch.new(k.meshes[version], "Animals", true, 16, false)
	root.add_child(batch.node)
	var shown: Array = []
	if args.has("clip"):
		for i in 8:
			shown.append([args["clip"], i / 8.0, PI * 0.5])
	else:
		for c: String in ["stand", "look", "feed", "walk", "run", "lie"]:
			shown.append([c if k.clips.has(c) else k.clips.keys()[0], 0.2, PI * 0.5])
		shown.append(["stand", 0.0, PI * 0.8])
		shown.append(["stand", 0.0, -PI * 0.22])
	for i in shown.size():
		var place := Transform3D(Basis(Vector3.UP, shown[i][2]), stand + Vector3((i % 4 - 1.5) * long, 0.0, 0.0))
		batch.add(i, place, Color(k.row(shown[i][0], shown[i][1]), 0.0, 0.0, 1.0))
	camera.fov = 12.0
	var sheet := Image.create_empty(WIDE.x, WIDE.y * 2, false, Image.FORMAT_RGB8)
	for r in 2:
		for i in shown.size():
			var place := batch.place_of(i)
			place.origin.y = stand.y - (60.0 if i / 4 != r else 0.0)
			batch.move(i, place)
		batch.flush()
		var high := box.size.y * 0.5
		camera.position = stand + Vector3(0.0, high + long * 0.5, maxf(long * 4.0 / (1600.0 / 900.0), box.size.y * 1.15 * 900.0 / WIDE.y) / (2.0 * tan(deg_to_rad(6.0))))
		camera.look_at(stand + Vector3(0.0, high, 0.0))
		await frames(6)
		var image := root.get_texture().get_image()
		image = image.get_region(Rect2i((image.get_width() - WIDE.x) / 2, (image.get_height() - WIDE.y) / 2, WIDE.x, WIDE.y))
		image.convert(Image.FORMAT_RGB8)
		sheet.blit_rect(image, Rect2i(Vector2i.ZERO, image.get_size()), Vector2i(0, r * WIDE.y))
	sheet.save_png("%s/%s%s.png" % [args["out"], k.name, "_" + args["clip"] if args.has("clip") else ""])
	batch.node.queue_free()
