extends SceneTree
## Draws every look of Wardrobe, a row per model, on the square before Notre-Dame. Look at it after any change to the people.
##
##   Godot --audio-driver Dummy --path . -s res://tests/line_up.gd -- --out=C:/some/folder [--hour=15] [--only=man_suit,woman_old] [--light|--far] [--back]
##
## --light draws the light copies of the crowd instead, which must have the same colours, --far those for more than 50 m away. --back shows them from behind.
## One picture for four models (30 s in all).

const WIDE := Vector2i(1900, 620)
const SPACE := 0.92
const ROWS := 4

var args := {}
var game: Node
var camera := Camera3D.new()


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		var pair := a.trim_prefix("--").split("=")
		args[pair[0]] = pair[1] if pair.size() > 1 else ""
	root.size = WIDE
	create_timer(90.0).timeout.connect(quit.bind(1))      # whatever happens
	run()


func frames(n: int) -> void:
	for i in n:
		await process_frame


func run() -> void:
	game = load("res://scenes/main.tscn").instantiate()
	game.args = {"cars": "0", "peds": "0", "hour": args.get("hour", "15"), "shots": args["out"], "shot-times": "9999"}
	root.add_child(game)
	await frames(90)
	for c: CanvasLayer in game.find_children("*", "CanvasLayer", true, false):
		c.visible = false
	game.player.visible = false
	for v: Node in get_nodes_in_group("vehicles") + game.find_children("*", "RigidBody3D", true, false):
		(v as Node3D).visible = false
	root.add_child(camera)
	camera.fov = 14.0
	camera.make_current()
	var who: PackedStringArray = args["only"].split(",") if args.has("only") else PackedStringArray(Person.PEOPLE)
	for at in range(0, who.size(), ROWS):
		var rows := who.slice(at, at + ROWS)
		var sheet := Image.create_empty(WIDE.x, WIDE.y * rows.size(), false, Image.FORMAT_RGB8)
		for k in rows.size():
			sheet.blit_rect(await _row(rows[k]), Rect2i(Vector2i.ZERO, WIDE), Vector2i(0, k * WIDE.y))
		sheet.save_png("%s/%s.png" % [args["out"], "_".join(rows.slice(0, 2))])
	quit()


func _row(who: String) -> Image:
	var stand := ParisMap.START + Vector3(-6.0, 0.0, 6.0)
	stand.y = City.ground_height(stand.x, stand.z)
	var shown: Array[Node] = []
	var looks: Array = Wardrobe.LOOKS[who]
	var light: InstanceBatch
	if args.has("light") or args.has("far"):
		var mesh := CrowdView.bake(who, root, CrowdView.CLIPS, CrowdView.FRAMES)
		light = InstanceBatch.new(CrowdView.lighter_for(who, mesh) if args.has("far") else mesh, "Light", true, 16, false)
		root.add_child(light.node)
		shown.append(light.node)
	for k in looks.size():
		var place := Transform3D(Basis(Vector3.UP, 0.25 + (0.0 if args.has("back") else PI)), stand + Vector3((k - 3.5) * SPACE, 0.0, 0.0))
		place.origin.y = City.ground_height(place.origin.x, place.origin.z)
		if light != null:
			light.add(k, place, Color(0.12 * k, 0.0, 0.0, k))
		else:
			var p := Person.create(who, Wardrobe.look_of(who, k))
			root.add_child(p)
			p.transform = place
			p.start("walk" if k % 2 == 1 else "idle", 0.1 * k)
			p.reset_physics_interpolation()
			shown.append(p)
	if light != null:
		light.flush()
	camera.position = stand + Vector3(0.0, 1.35, 9.6)
	camera.look_at(stand + Vector3(0.0, 0.93, 0.0))
	camera.make_current()
	await frames(6)
	await RenderingServer.frame_post_draw
	var picture := root.get_texture().get_image()
	picture.convert(Image.FORMAT_RGB8)
	for n in shown:
		n.free()
	return picture
