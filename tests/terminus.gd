extends SceneTree
## Takes pictures of the Gare de Lyon and its trains, by day and at night. In the console it says where each was taken.
##   tools\godot\Godot_v4.8-stable_win64_console.exe --path . --audio-driver Dummy --screen 0 --resolution 160x90 -s res://tests/terminus.gd -- --out=C:/some/folder --size=1600x900 --hour=15
## `--views=` picks some of them by name. Views of one's own: `--own=name:u,v,h>u,v,h;...`, from where and towards what: m along the tracks from the front of the building, across them, and the height above
## the sea of the game. `--train=C,-30` brings the train of platform C to 30 s before it stops (750 would be its departure), and then there are views from beside it. `--wait=5` takes the pictures so many seconds later.
## `--film=8` takes so many pictures, one a second, of each view.

const VIEWS := {
	"square": [Vector3(-52.0, 62.0, 12.5), Vector3(0.0, 34.0, 18.0)], "doors": [Vector3(-14.0, 41.0, 12.5), Vector3(10.0, 41.0, 13.0)], "hall": [Vector3(2.0, 12.0, 12.5), Vector3(9.0, 60.0, 14.5)],
	"concourse": [Vector3(20.0, 30.0, 12.5), Vector3(70.0, 44.0, 17.0)], "boards": [Vector3(34.0, 20.5, 12.5), Vector3(47.0, 20.5, 16.5)], "roof": [Vector3(30.0, 20.5, 12.5), Vector3(110.0, 24.0, 32.0)],
	"heads": [Vector3(50.0, 56.0, 12.5), Vector3(80.0, 66.0, 13.0)], "sheds": [Vector3(120.0, 54.0, 13.5), Vector3(40.0, 64.0, 17.0)], "back": [Vector3(215.0, 54.0, 12.5), Vector3(150.0, 62.0, 17.0)],
	"outer": [Vector3(300.0, 26.7, 12.6), Vector3(240.0, 27.5, 15.0)], "above": [Vector3(520.0, -40.0, 60.0), Vector3(200.0, 40.0, 10.0)], "throat": [Vector3(640.0, 41.0, 20.0), Vector3(480.0, 41.0, 12.0)],
}
## Beside a train: m from the buffers, from the middle of its track towards its platform, above the rails.
const BESIDE := {
	"nose": [Vector3(-3.0, 3.6, 2.3), Vector3(9.0, 0.4, 1.7)], "flank": [Vector3(13.0, 4.2, 2.2), Vector3(26.0, 0.0, 1.9)], "coach": [Vector3(36.0, 3.8, 2.2), Vector3(44.0, 1.0, 1.9)], "door": [Vector3(66.0, 2.9, 2.2), Vector3(63.0, 0.0, 1.9)],
	"along": [Vector3(90.0, 2.6, 2.2), Vector3(10.0, 1.4, 1.8)], "tail": [Vector3(206.0, 3.0, 2.3), Vector3(190.0, 0.0, 1.7)], "wheels": [Vector3(47.0, -3.4, 1.0), Vector3(42.0, 0.0, 0.7)],
}

var game: Node
var screen: Viewport


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := {"out": "user://terminus", "hour": "15"}
	for a in OS.get_cmdline_user_args():
		var kv := a.trim_prefix("--").split("=")
		args[kv[0]] = kv[1] if kv.size() > 1 else "1"
	DirAccess.make_dir_recursive_absolute(args["out"])
	screen = root
	if args.has("size"):
		root.set_flag(Window.FLAG_NO_FOCUS, true)
		var vp := SubViewport.new()
		vp.size = Vector2i(int(String(args["size"]).get_slice("x", 0)), int(String(args["size"]).get_slice("x", 1)))
		vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		vp.msaa_3d = Viewport.MSAA_2X
		root.add_child(vp)
		screen = vp
	RailwayGround.lay(ParisMap.read("railway.bin"))
	var stand := at(Vector3(float(args.get("stand", "54")), 41.0, 11.0))
	game = load("res://scenes/main.tscn").instantiate()
	game.args = {"hour": args["hour"], "at": "%f,%f" % [stand.x, stand.z], "cars": args.get("cars", "40"), "peds": args.get("peds", "40"), "shots": "x", "shot-times": "9999"}
	screen.add_child(game)
	await create_timer(0.5).timeout
	while game.chunks.is_coming_at(stand) or game.ticket.shown:
		await process_frame
	game.hud.visible = false
	game.player.teleport(stand)
	var views := {}
	for view: String in VIEWS:
		views[view] = [at(VIEWS[view][0]), at(VIEWS[view][1])]
	if args.has("train"):
		var said := String(args["train"]).split(",")
		var train: Railway.Train = game.railway.bring(game.railway.names.find(said[0]), float(said[1]))
		print("train %s at %.1f m, %.1f m/s, open %.2f, %.0f m away" % [said[0], train.s, train.speed, train.open, train.distance])
		if not args.has("views"):
			views = {}
		for view: String in BESIDE:
			views[view] = [beside(train, BESIDE[view][0]), beside(train, BESIDE[view][1])]
	var own: PackedStringArray = []
	if args.has("own"):
		if not args.has("views"):
			views = {}
		for one in String(args["own"]).split(";"):
			var e := one.get_slice(":", 1).get_slice(">", 0).split_floats(",")
			var l := one.get_slice(">", 1).split_floats(",")
			own.append(one.get_slice(":", 0))
			views[own[-1]] = [at(Vector3(e[0], e[1], e[2])), at(Vector3(l[0], l[1], l[2]))]
	await create_timer(float(args.get("wait", "1"))).timeout
	for view: String in views:
		if args.has("views") and not view in String(args["views"]).split(",") and not view in own:
			continue
		var eye: Vector3 = views[view][0]
		var way: Vector3 = (views[view][1] - eye).normalized()
		game.rig.fix("%f,%f,%f,%f,%f,%f" % [eye.x, eye.y, eye.z, rad_to_deg(atan2(-way.x, -way.z)), rad_to_deg(asin(way.y)), float(args.get("fov", "70"))])
		await create_timer(0.6).timeout
		for k in int(args.get("film", "1")):
			var file := "%s/%s%s.png" % [args["out"], view, "_%02d" % k if args.has("film") else ""]
			screen.get_texture().get_image().save_png(file)
			print(file, "  from ", eye)
			if args.has("film"):
				await create_timer(1.0).timeout
	game.rig.fix("")
	game.queue_free()
	await process_frame
	quit()


## A place in the station.
static func at(p: Vector3) -> Vector3:
	return RailwayGround.corner + RailwayGround.along * p.x + RailwayGround.across * p.y + Vector3.UP * p.z


## A place beside a train.
func beside(train: Railway.Train, p: Vector3) -> Vector3:
	var railway: Railway = game.railway
	var way := train.platform * 2 + (0 if train.is_out else 1)
	var here := railway.place(way, maxf(train.s + p.x, 0.0))
	var f := (railway.place(way, maxf(train.s + p.x, 0.0) + 5.0) - here).normalized()
	return here + f * minf(train.s + p.x, 0.0) + f.cross(Vector3.UP).normalized() * p.y * railway.door_side(train.platform) + Vector3.UP * p.z
