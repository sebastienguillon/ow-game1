extends SceneTree
## Records a train of the metro from the street: everything one hears in one file, the trains alone in a second.
## `--s=` is the place along the line where the train comes by (or stands, if a station is there), `--beside=` how many metres next to the track one listens, `--before=` how long
## before that the recording begins.
##   tools\godot\Godot_v4.8-stable_win64_console.exe --headless --path . -s res://tests/record_train.gd -- --s=2660 --beside=14 --before=12 --seconds=40 --wav=C:/some/train

var game: Node
var all := AudioEffectRecord.new()
var alone := AudioEffectRecord.new()
var t := 0.0
var train: Trains.Train
var place := 0.0
var levels := PackedStringArray()
var args := {}


func _initialize() -> void:
	_start.call_deferred()


func _start() -> void:
	for a in OS.get_cmdline_user_args():
		var kv := a.trim_prefix("--").split("=")
		args[kv[0]] = kv[1] if kv.size() > 1 else "1"
	var line := RailLine.read_all()[0]
	place = float(args.get("s", 2660))
	var p := line.at(place, line.track(0) - float(args.get("beside", 14)))
	game = load("res://scenes/main.tscn").instantiate()
	game.args = {"hour": args.get("hour", "18"), "at": "%f,%f" % [p.x, p.z], "cars": args.get("cars", "40"), "peds": "40"}
	root.add_child(game)
	AudioServer.set_bus_volume_db(0, 0.0)
	AudioServer.add_bus_effect(0, all)
	AudioServer.add_bus()
	AudioServer.set_bus_name(AudioServer.bus_count - 1, &"Trains")
	AudioServer.set_bus_send(AudioServer.bus_count - 1, Sound.WORLD)
	AudioServer.add_bus_effect(AudioServer.bus_count - 1, alone)
	for q in game.trains.sounds.get_children():
		q.bus = &"Trains"
	physics_frame.connect(_tick)


## Turns the trains' clock so that one of them gets to the place `before` seconds from now.
func _bring(before: float) -> void:
	var trains: Trains = game.trains
	var line: RailLine = game.trains.lines[0]
	var lo := 0.0
	var hi := line.ride
	while hi - lo > 0.01:
		var m := (lo + hi) * 0.5
		if line.where(0, m) < place:
			lo = m
		else:
			hi = m
	train = trains.trains[0]
	trains.clock = lo - before
	for x in trains.trains:
		if x.piece >= 0:
			trains._hide(x)
		x.piece = -1


func _tick() -> void:
	t += 1.0 / 60.0
	if t < 4.0:
		return
	if train == null:
		_bring(float(args.get("before", 12)))
		all.set_recording_active(true)
		alone.set_recording_active(true)
	if int(t * 60.0) % 60 == 0:
		var v: TrainSounds.Voice = null
		for x: TrainSounds.Voice in game.trains.sounds.voices:
			if x.train == train:
				v = x
		var ear: Vector3 = game.rig.camera.global_position
		levels.append("%2d s  train at %.0f  %4.1f m/s" % [int(t) - 4, train.s, train.speed] + ("  no voice" if v == null else "  %.0f m away  roll %.0f dB  gears %.0f dB x %.2f%s" % [v.roll.position.distance_to(ear), v.roll.volume_db, v.gears.volume_db, v.gears.pitch_scale, "  behind a house" if v.blocked else ""]))
	if t > 4.0 + float(args.get("seconds", 40)):
		physics_frame.disconnect(_tick)
		all.set_recording_active(false)
		alone.set_recording_active(false)
		all.get_recording().save_to_wav(args["wav"] + ".wav")
		alone.get_recording().save_to_wav(args["wav"] + "_train.wav")
		print("\n".join(levels), "\n", ", ".join(game.trains.sounds.played))
		game.queue_free()
		for i in 6:
			OS.delay_msec(50)
			await process_frame
		quit()
