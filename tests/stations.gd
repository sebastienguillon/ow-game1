extends SceneTree
## Takes pictures of a station (of `--line=6`) from the street, from its stairs and from its platforms, by day and at night. In the console it says where each was taken.
##   tools\godot\Godot_v4.8-stable_win64_console.exe --path . --audio-driver Dummy --screen 0 --resolution 1600x900 -s res://tests/stations.gd -- --station=Cambronne --out=C:/some/folder --hour=15
## `--views=` picks some of them by name. Views of one's own: `--own=name:x,y,z>x,y,z;...`, from where and towards what, in the axes of RailPen (metres from the middle of the station towards its
## stairs, up from the rails, to the left). `--train` brings a train to the platform, `--wait=40` takes the pictures so many seconds after that. `--size=1600x900` sets the size of the pictures, whatever the window has: with `--resolution 160x90` that hardly shows.
## `--place=1310` looks at any other place of the line, so many metres along it (x goes on towards its end).

const VIEWS := {
	"street": [Vector3(78.0, -5.5, -17.0), Vector3(38.0, -1.0, 0.0)], "foot": [Vector3(70.0, -5.6, 1.6), Vector3(50.0, -2.6, 0.0)], "below": [Vector3(30.0, -5.4, -2.0), Vector3(52.0, -3.4, 0.0)],
	"hall": [Vector3(53.2, -2.2, 6.9), Vector3(47.0, -3.0, -3.0)], "up": [Vector3(48.4, -2.2, 6.0), Vector3(38.0, 1.6, 6.0)], "platform": [Vector3(34.0, 2.55, 5.6), Vector3(-20.0, 2.6, 1.0)],
	"wall": [Vector3(4.0, 2.5, 4.0), Vector3(-6.0, 2.4, -7.4)], "end": [Vector3(20.0, 2.55, 5.4), Vector3(40.0, 2.8, 2.0)], "tracks": [Vector3(-60.0, 4.5, 0.4), Vector3(-30.0, 3.0, 0.0)],
	"above": [Vector3(75.0, 22.0, 34.0), Vector3(20.0, 0.0, 0.0)], "side": [Vector3(10.0, -5.0, 26.0), Vector3(0.0, 1.0, 0.0)],
}

var game: Node
var screen: Viewport                      ## Where the pictures come from.


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := {"station": "Cambronne", "out": "user://stations", "hour": "15"}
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
	var line := RailLine.named(RailLine.read_all(), args.get("line", "6"))
	for title: String in String(args["station"]).split(","):
		await _look_at_station(line, title, args)
	game.queue_free()
	await process_frame
	quit()


func _look_at_station(line: RailLine, title: String, args: Dictionary) -> void:
	var station := line.stations.find(title)
	var pen: RailPen
	if args.has("place"):
		pen = RailPen.new(line, float(args["place"]), 1.0, Vector3.ZERO)
		title = args["place"]
	else:
		pen = RailPen.new(line, line.station_at[station], RailStation.PLAN.get(title, [0, 1.0])[1], Vector3.ZERO)
	var stand := pen.at(20.0, 0.0, 6.0)
	if game == null:
		game = load("res://scenes/main.tscn").instantiate()
		game.args = {"hour": args["hour"], "at": "%f,%f" % [stand.x, stand.z], "cars": args.get("cars", "60"), "peds": args.get("peds", "60"), "shots": "x", "shot-times": "9999"}
		screen.add_child(game)
	else:
		game.teleport(stand)
	await create_timer(0.5).timeout
	while game.chunks.is_coming_at(stand) or game.ticket.shown:
		await process_frame
	game.hud.visible = false
	game.player.teleport(pen.at(float(args.get("stand", 26.0)), RailStation.LEVEL, 5.4))
	if args.has("train"):
		_bring(game.trains, line, station)
		game.passengers.skipped()
	await create_timer(float(args.get("wait", "3"))).timeout
	var views: Dictionary = VIEWS
	if args.has("own"):
		views = {}
		for one in String(args["own"]).split(";"):
			var e := one.get_slice(":", 1).get_slice(">", 0).split_floats(",")
			var l := one.get_slice(">", 1).split_floats(",")
			views[one.get_slice(":", 0)] = [Vector3(e[0], e[1], e[2]), Vector3(l[0], l[1], l[2])]
	for view: String in views:
		if args.has("views") and not view in String(args["views"]).split(","):
			continue
		var eye := pen.at(views[view][0].x, views[view][0].y, views[view][0].z)
		var way := (pen.at(views[view][1].x, views[view][1].y, views[view][1].z) - eye).normalized()
		game.rig.fix("%f,%f,%f,%f,%f,%f" % [eye.x, eye.y, eye.z, rad_to_deg(atan2(-way.x, -way.z)), rad_to_deg(asin(way.y)), 70.0])
		await create_timer(0.6).timeout
		var file := "%s/%s_%s.png" % [args["out"], title.to_lower().replace(" ", "_"), view]
		screen.get_texture().get_image().save_png(file)
		print(file, "  from ", eye)
	game.rig.fix("")


## Turns the trains' clock so that one of them has just opened its doors here.
static func _bring(trains: Trains, line: RailLine, station: int) -> void:
	for x in trains.trains:
		if x.piece >= 0:
			trains._hide(x)
		x.piece = -1
	trains.clock = line.stop(0, station).x - 1.0
