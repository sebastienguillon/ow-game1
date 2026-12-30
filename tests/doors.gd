extends SceneTree
## Draws cars with an open door on the square before Notre-Dame. Look at it after any change to a model, or to tools/vehicle_doors.py.
##
##   Godot --audio-driver Dummy --path . -s res://tests/doors.gd -- --out=C:/some/folder [--only=golf1,j7] [--open=1.0] [--side=1] [--close] [--hour=15]
##
## Three views of each: from behind, from the front and into the cabin. Six cars to a picture.

const SIZE := Vector2i(620, 400)
const ROWS := 6
const VIEWS := [[Vector3(-3.6, 1.7, 3.4), 34.0], [Vector3(-3.4, 1.5, -3.6), 34.0], [Vector3(-2.6, 2.1, 0.9), 40.0]]

var args := {}
var game: Node
var camera := Camera3D.new()


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		var pair := a.trim_prefix("--").split("=")
		args[pair[0]] = pair[1] if pair.size() > 1 else ""
	root.size = SIZE
	create_timer(170.0).timeout.connect(quit.bind(1))      # whatever happens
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
	camera.make_current()
	var kinds: PackedStringArray = args["only"].split(",") if args.has("only") else PackedStringArray(VehicleFactory.KINDS.filter(CarDoor.has_doors))
	for at in range(0, kinds.size(), ROWS):
		var some := kinds.slice(at, at + ROWS)
		var sheet := Image.create_empty(SIZE.x * VIEWS.size(), SIZE.y * some.size(), false, Image.FORMAT_RGB8)
		for k in some.size():
			var pictures: Array = await _car(some[k])
			for i in pictures.size():
				sheet.blit_rect(pictures[i], Rect2i(Vector2i.ZERO, SIZE), Vector2i(SIZE.x * i, SIZE.y * k))
		sheet.save_png("%s/doors_%s.png" % [args["out"], some[0]])
	quit()


func _car(kind: String) -> Array:
	var stand := ParisMap.START + Vector3(-6.0, 0.0, 6.0)
	stand.y = City.ground_height(stand.x, stand.z)
	var v := VehicleFactory.create(kind, VehicleFactory.default_color(kind))
	game.add_child(v)
	v.place(stand + Vector3.UP * v.ride_height, Vector3(-0.4, 0.0, 1.0))
	v.freeze = true
	var side := int(args.get("side", str(CarDoor.sides(kind)[0])))
	var door := CarDoor.on(v, side)
	door.openness = float(args.get("open", "1.0"))
	var seat: Vector3 = VehicleFactory.preset_of(kind)["seat"]
	var out := []
	for view: Array in VIEWS:
		var from: Vector3 = view[0]
		if side not in [-1] and seat.x * side < 0.0 and CarDoor.sides(kind).size() == 1:
			from.x *= 1.25
			seat.z = CarDoor._box(CarDoor.shape_of(v)).get_center().x
		var look := Vector3(seat.x * 1.5, seat.y + 0.25, seat.z)
		if args.has("close"):
			from *= 0.62
		camera.fov = view[1]
		camera.global_position = v.body_mesh.global_transform * (Vector3(from.x * -side, from.y, from.z + seat.z))
		camera.look_at(v.body_mesh.global_transform * Vector3(look.x * -side, look.y, look.z))
		await frames(3)
		var im := root.get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		var high := roundi(im.get_width() * float(SIZE.y) / SIZE.x)      # the game may have changed the window
		if high <= im.get_height():
			im = im.get_region(Rect2i(0, (im.get_height() - high) / 2, im.get_width(), high))
		else:
			var wide := roundi(im.get_height() * float(SIZE.x) / SIZE.y)
			im = im.get_region(Rect2i((im.get_width() - wide) / 2, 0, wide, im.get_height()))
		im.resize(SIZE.x, SIZE.y, Image.INTERPOLATE_LANCZOS)
		out.append(im)
	v.queue_free()
	await frames(1)
	return out
