extends SceneTree
## Records what the city sounds like somewhere at some hour: everything, and in a second file the city without its cars.
## The game's own options say where and when. With --walk, the player walks straight on; --yaw=90 says which way.
##   tools\godot\Godot_v4.8-stable_win64_console.exe --headless --path . -s res://tests/record_city.gd -- --at=-60,-290 --hour=15 --seconds=15 --wav=C:/some/place

var game: Node
var all := AudioEffectRecord.new()
var city := AudioEffectRecord.new()
var t := 0.0
var worst := 0.0
var spent := 0.0


func _initialize() -> void:
	_start.call_deferred()


func _start() -> void:
	game = load("res://scenes/main.tscn").instantiate()
	root.add_child(game)
	AudioServer.set_bus_volume_db(0, 0.0)
	AudioServer.add_bus_effect(0, all)
	AudioServer.add_bus()
	AudioServer.set_bus_name(AudioServer.bus_count - 1, &"City")
	AudioServer.set_bus_send(AudioServer.bus_count - 1, Sound.WORLD)
	AudioServer.add_bus_effect(AudioServer.bus_count - 1, city)
	for p in game.city_sounds.get_children():
		_move(p)
	game.city_sounds.child_entered_tree.connect(_move)
	if game.args.has("walk"):
		Input.action_press("move_forward")
	physics_frame.connect(_tick)


func _move(p: Node) -> void:
	if p is AudioStreamPlayer3D:
		p.bus = &"City"


func _tick() -> void:
	t += 1.0 / 60.0
	worst = maxf(worst, game.city_sounds.last_ms)
	spent += game.city_sounds.last_ms
	if t < 3.0:
		return
	if not all.is_recording_active():
		all.set_recording_active(true)
		city.set_recording_active(true)
	if t > 3.0 + float(game.args.get("seconds", 15)):
		physics_frame.disconnect(_tick)
		all.set_recording_active(false)
		city.set_recording_active(false)
		all.get_recording().save_to_wav(game.args["wav"] + ".wav")
		city.get_recording().save_to_wav(game.args["wav"] + "_city.wav")
		var c: CitySounds = game.city_sounds
		print("%.1f h  %.2f ms a tick, at most %.2f  rumble %s" % [c.hour, spent / t / 60.0, worst, c._rumble_level])
		for l: String in ["leaves", "river", "fountains", "cafes"]:
			var loops: CitySounds.Loops = c.get(l)
			for k in loops.players.size():
				if loops.place[k] >= 0:
					print("  %s %.0f m  %.1f dB" % [l, loops.where(loops.place[k]).distance_to(c.camera.global_position), loops.players[k].volume_db])
		print("  ", ", ".join(c.played))
		game.queue_free()
		for i in 6:
			OS.delay_msec(50)
			await process_frame
		quit()
