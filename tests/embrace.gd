extends SceneTree
## Draws the embrace at the end of the drive (Embrace) as a sheet of pictures. Look at it after any change to it, or to the people.
##
##   Godot --audio-driver Dummy --path . --resolution 700x700 -s res://tests/embrace.gd -- --out=C:/some/folder [--times=0,0.4,3] [--views=side,other,back,front,above]
##       [--close] [--hour=15] [--name=embrace] [--from=1.05] [--size=330]
##
## A row per view, a column per moment. --from is how far apart they stand before, --close shows their heads and shoulders only.

const TIMES := [0.0, 0.3, 0.6, 0.85, 1.1, 1.5, 4.0, 6.9, 7.2, 7.85]
const VIEWS := {"side": Vector3(3.2, 1.5, 0.0), "other": Vector3(-3.2, 1.5, 0.0), "back": Vector3(0.9, 1.6, 3.1), "front": Vector3(0.9, 1.6, -3.1), "above": Vector3(0.6, 4.6, 0.3)}

var args := {}
var game: Node
var camera := Camera3D.new()


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		var pair := a.trim_prefix("--").split("=")
		args[pair[0]] = pair[1] if pair.size() > 1 else ""
	create_timer(120.0).timeout.connect(quit.bind(1))      # whatever happens
	run()


func frames(n: int) -> void:
	for i in n:
		await process_frame


func run() -> void:
	game = load("res://scenes/main.tscn").instantiate()
	game.args = {"cars": "0", "peds": "0", "hour": args.get("hour", "15"), "shots": args["out"], "shot-times": "9999"}
	root.add_child(game)
	await frames(60)
	for c: CanvasLayer in game.find_children("*", "CanvasLayer", true, false):
		c.visible = false
	game.player.visible = false
	for v: Node in game.find_children("*", "RigidBody3D", true, false):
		(v as Node3D).visible = false
	root.add_child(camera)
	camera.near = 0.05
	camera.fov = 16.0 if args.has("close") else 38.0
	camera.make_current()
	var times: Array = TIMES
	if args.has("times"):
		times = Array(String(args["times"]).split(",")).map(func(t: String) -> float: return float(t))
	var views: PackedStringArray = args.get("views", "side,other,back,front").split(",")
	var size := Vector2i.ONE * int(args.get("size", "330"))
	var sheet := Image.create_empty(size.x * times.size(), size.y * views.size(), false, Image.FORMAT_RGB8)
	var stand := ParisMap.START + Vector3(-6.0, 0.0, 6.0)
	stand.y = City.ground_height(stand.x, stand.z)
	var people: Array[Person] = []
	for i in 2:
		var who := Person.create("man_jacket", Wardrobe.PLAYER) if i == 0 else Person.create(Sweetheart.MODEL, Wardrobe.look_of(Sweetheart.MODEL, Sweetheart.SLOT))
		game.add_child(who)
		var off := float(args.get("from", "1.05")) * 0.5 * (1.0 if i == 0 else -1.0)
		who.global_transform = Transform3D(Basis(Vector3.UP, 0.0 if i == 0 else PI), stand + Vector3(0.0, 0.0, off))
		who.reset_physics_interpolation()
		people.append(who)
	await frames(20)
	var act := Embrace.between(game, people[0], people[1])
	act.set_process(false)
	for r in views.size():
		camera.position = stand + VIEWS[views[r]]
		camera.look_at(stand + Vector3(0.0, 1.45 if args.has("close") else 0.95, 0.0), Vector3.UP)
		for c in times.size():
			act.time = times[c]
			act._show(times[c])
			await frames(2)
			var im := root.get_texture().get_image()
			im.convert(Image.FORMAT_RGB8)
			var high := mini(im.get_height(), im.get_width())
			im = im.get_region(Rect2i((im.get_width() - high) / 2, (im.get_height() - high) / 2, high, high))
			im.resize(size.x, size.y, Image.INTERPOLATE_LANCZOS)
			sheet.blit_rect(im, Rect2i(Vector2i.ZERO, size), Vector2i(size.x * c, size.y * r))
	sheet.save_png("%s/%s.png" % [args["out"], args.get("name", "embrace")])
	quit()
