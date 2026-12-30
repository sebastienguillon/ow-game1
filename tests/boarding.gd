extends SceneTree
## Draws somebody getting into a car, or out of it, as a strip of pictures. Look at it after any change to BoardingAct, or to a car's seat.
##
##   Godot --audio-driver Dummy --path . -s res://tests/boarding.gd -- --out=C:/some/folder [--only=golf1,j7] [--side=1] [--leave] [--who=woman_suit]
##       [--times=0,0.2,0.5] [--front] [--hour=15] [--name=strip]
##
## A row per car, up to eight cars.
##
## With --play=walk,wall,rob the player does it in the game, seen by the game's own camera: from the sidewalk to the driver's door and out again,
## by the other door because of a wall, and with somebody else at the wheel. --every=0.2 is the time between two pictures, --cols=10 how many are in a row.
## With --time it takes no pictures and prints the slowest frames.

const SIZE := Vector2i(330, 330)
const TIMES := [0.0, 0.25, 0.5, 0.75, 0.95, 1.1, 1.25, 1.45, 1.7, 1.95]
const TIMES_OUT := [0.0, 0.25, 0.45, 0.65, 0.8, 0.95, 1.1, 1.3, 1.5, 1.8]

var args := {}
var game: Node
var camera := Camera3D.new()
var _shots: Array[Image] = []
var _took := PackedFloat32Array()


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		var pair := a.trim_prefix("--").split("=")
		args[pair[0]] = pair[1] if pair.size() > 1 else ""
	create_timer(170.0).timeout.connect(quit.bind(1))      # whatever happens
	run()


func frames(n: int) -> void:
	for i in n:
		await process_frame


func run() -> void:
	game = load("res://scenes/main.tscn").instantiate()
	game.args = {"cars": "0", "peds": "0", "hour": args.get("hour", "15"), "shots": args["out"], "shot-times": "9999"}
	if args.has("play"):
		await _play()
		return
	root.add_child(game)
	await frames(60)
	for c: CanvasLayer in game.find_children("*", "CanvasLayer", true, false):
		c.visible = false
	game.player.visible = false
	for v: Node in game.find_children("*", "RigidBody3D", true, false):
		(v as Node3D).visible = false
	root.add_child(camera)
	camera.near = 0.05
	camera.fov = 36.0
	camera.make_current()
	var kinds: PackedStringArray = args.get("only", "golf1").split(",")
	var times := Array(TIMES_OUT if args.has("leave") else TIMES)
	if args.has("times"):
		times = Array(String(args["times"]).split(",")).map(func(t: String) -> float: return float(t))
	var sheet := Image.create_empty(SIZE.x * times.size(), SIZE.y * kinds.size(), false, Image.FORMAT_RGB8)
	for k in kinds.size():
		var strip: Array = await _car(kinds[k], times)
		for i in strip.size():
			sheet.blit_rect(strip[i], Rect2i(Vector2i.ZERO, SIZE), Vector2i(SIZE.x * i, SIZE.y * k))
	sheet.save_png("%s/%s.png" % [args["out"], args.get("name", "boarding")])
	quit()


func _car(kind: String, times: Array) -> Array:
	var stand := ParisMap.START + Vector3(-6.0, 0.0, 6.0)
	stand.y = City.ground_height(stand.x, stand.z)
	var v := VehicleFactory.create(kind, VehicleFactory.default_color(kind))
	game.add_child(v)
	v.place(stand + Vector3.UP * v.ride_height, Vector3(-0.4, 0.0, 1.0))
	v.freeze = true
	await physics_frame
	var side := int(args.get("side", str(CarDoor.sides(kind)[0])))
	var who := Person.create(args.get("who", "man_jacket"))
	game.add_child(who)
	var at := BoardingAct.stand_at(v, side)
	var body := v.body_mesh.global_transform
	who.global_transform = body * Transform3D(Basis(Vector3.UP, side * 1.2), Vector3(side * (at.x + 0.15), 0.0, at.y + 0.15))
	await frames(2)
	var act := BoardingAct.leave(who, v, side) if args.has("leave") else BoardingAct.enter(who, v, side)
	act.set_process(false)
	var seat: Vector3 = VehicleFactory.preset_of(kind)["seat"]
	var from := Vector3(3.3, 1.5, -2.6) if args.has("front") else Vector3(3.6, 1.7, 2.9)
	if CarDoor.sides(kind).size() == 1:      # a bus
		from = Vector3(6.6, 2.0, -1.8) if args.has("front") else Vector3(6.2, 2.1, 2.2)
		seat = Vector3(0.3, 1.1, CarDoor._box(CarDoor.shape_of(v)).get_center().x)
	camera.global_position = body * Vector3(from.x * side, from.y, from.z + seat.z)
	camera.look_at(body * Vector3(side * 0.75, 0.85 + (0.2 if seat.y > 0.8 else 0.0), seat.z - 0.1))
	var out := []
	for t: float in times:
		act.time = t
		act._show(t)
		await frames(2)
		var im := root.get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		var high := im.get_height()
		im = im.get_region(Rect2i((im.get_width() - high) / 2, 0, high, high))
		im.resize(SIZE.x, SIZE.y, Image.INTERPOLATE_LANCZOS)
		out.append(im)
	v.queue_free()
	await frames(1)
	return out


# --- In the game -------------------------------------------------------------------------------------------------



func _play() -> void:
	game.args["car"] = args.get("only", "golf1")
	root.add_child(game)
	await frames(90)
	for scene: String in String(args["play"]).split(","):
		_shots.clear()
		await _scene(scene)
		if args.has("time"):
			var worst := Array(_took)
			worst.sort()
			worst.reverse()
			print("%s: %d frames, the slowest took %s ms" % [scene, worst.size(), worst.slice(0, 8).map(func(ms: float) -> String: return "%.1f" % ms)])
			_took.clear()
			continue
		var cols := int(args.get("cols", "8"))
		var size := Vector2i(400, 260)
		var sheet := Image.create_empty(size.x * cols, size.y * ceili(_shots.size() / float(cols)), false, Image.FORMAT_RGB8)
		for i in _shots.size():
			var im := _shots[i]
			im.convert(Image.FORMAT_RGB8)
			var high := im.get_height()
			var wide := mini(high * size.x / size.y, im.get_width())
			im = im.get_region(Rect2i((im.get_width() - wide) / 2, 0, wide, high))
			im.resize(size.x, size.y, Image.INTERPOLATE_LANCZOS)
			sheet.blit_rect(im, Rect2i(Vector2i.ZERO, size), Vector2i(size.x * (i % cols), size.y * (i / cols)))
		sheet.save_png("%s/play_%s.png" % [args["out"], scene])
	quit()


## Takes pictures until `done`, and for some more time.
func _film(done: Callable, more := 0.6) -> void:
	var every := float(args.get("every", "0.2"))
	var t := 0.0
	var next := 0.0
	var over := -1.0
	while t < 12.0 and (over < 0.0 or t < over + more):
		await process_frame
		t += root.get_process_delta_time()
		if over < 0.0 and done.call():
			over = t
		if args.has("time"):
			_took.append(root.get_process_delta_time() * 1000.0)
		elif t >= next:
			next += every
			_shots.append(root.get_texture().get_image())


func _scene(what: String) -> void:
	if game.vehicle != null:
		game._exit_vehicle()
	var v: Vehicle = game.last_vehicle
	var p: Player = game.player
	var idle := func() -> bool: return not game.boarding.busy()
	if what == "rob":
		game.traffic.target_count = 90
		game.peds.target_count = 60
		v = null
		while v == null:
			await physics_frame
			for ai: AIDriver in game.traffic.drivers:
				var c := ai.vehicle
				if c != null and CarDoor.has_doors(c.preset) and c.linear_velocity.length() < 6.0 and CarDoor.room(c, -1) >= 1.0 and c.global_position.distance_to(p.global_position) < 40.0:
					v = c
					break
	var from := Vector3(-2.2, 0.0, 2.6) if what == "rob" else Vector3(2.0, 0.0, 1.0)
	var at := v.global_transform * from
	p.teleport(Vector3(at.x, City.ground_height(at.x, at.z) + 0.05, at.z))
	p.velocity = v.linear_velocity
	var wall := StaticBody3D.new()
	if what == "wall":
		wall.collision_layer = Layers.WORLD
		var cs := CollisionShape3D.new()
		cs.shape = BoxShape3D.new()
		cs.shape.size = Vector3(0.2, 3.0, 12.0)
		wall.add_child(cs)
		game.add_child(wall)
		wall.global_transform = v.global_transform * Transform3D(Basis.IDENTITY, Vector3(-v.half_extents.x - 0.35, 0.0, 0.0))
	game.rig.yaw = atan2(v.global_basis.z.x, v.global_basis.z.z) + (-0.6 if what != "wall" else 0.6)
	game.rig.pitch = -0.15
	game.rig.snap()
	for i in 10:
		await physics_frame
	game._toggle_vehicle()
	await _film(idle, 1.2 if what == "rob" else 0.3)
	if what != "rob":
		game._toggle_vehicle()
		await _film(idle, 0.8)
	wall.queue_free()
