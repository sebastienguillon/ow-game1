extends SceneTree
## Where a physics tick goes: times the parts of the simulation in the real game, headless.
##   tools\godot\Godot_v4.8-stable_win64_console.exe --headless --fixed-fps 60 --path . -s res://tests/profile.gd -- --cars=100 --peds=300
## Add --short to skip the per-function timings.


func _initialize() -> void:
	_run.call_deferred()


func _time(label: String, n: int, f: Callable) -> void:
	var t0 := Time.get_ticks_usec()
	for i in n:
		f.call()
	print("  %-28s %8.1f us" % [label, float(Time.get_ticks_usec() - t0) / n])


func _run() -> void:
	var game: Node = load("res://scenes/main.tscn").instantiate()
	game.args = {"car": "fiesta", "hour": "14.9"}      # the same in every run
	var t0 := Time.get_ticks_msec()
	root.add_child(game)
	var loaded := Time.get_ticks_msec() - t0
	var tm: TrafficManager = game.traffic
	var pm: PedestrianManager = game.peds
	var ticks := 900
	var cars := PackedFloat32Array()
	var people := PackedFloat32Array()
	for i in 60:
		await physics_frame
	for i in ticks:
		await physics_frame
		cars.append(tm.last_ms)
		people.append(pm.last_ms)
	for item: Array in [["traffic", cars], ["pedestrians", people]]:
		var data: PackedFloat32Array = item[1]
		data.sort()
		print("%-12s per tick: p50 %.2f ms, p95 %.2f, p99 %.2f, max %.2f" % [item[0], data[ticks / 2],
			data[int(ticks * 0.95)], data[int(ticks * 0.99)], data[ticks - 1]])
	var near: AIDriver = null
	var far: AIDriver = null
	for ai in tm.drivers:
		if ai.vehicle != null:
			near = ai
		elif not ai.pending.is_empty():
			far = ai
	var speed := 0.0
	var waiting := 0
	for ai in tm.drivers:
		speed += absf(ai.speed) / tm.drivers.size()
		waiting += int(ai.wait_time > 5.0)
	print("%d drivers (%.1f m/s on average, %d waiting > 5 s, %d gave up), %d physics cars, %d people, %d crosswalks in use" % [
		tm.drivers.size(), speed, waiting, tm.give_ups.size(), tm.cars.size(), pm.alive, pm._on_crosswalks.size()])
	print("loaded in %d ms, static memory %.0f MB" % [loaded, Performance.get_monitor(Performance.MEMORY_STATIC) / 1048576.0])
	if OS.get_cmdline_user_args().has("--short"):
		game.queue_free()
		await process_frame
		quit()
		return
	var dt := 1.0 / 60.0
	_time("rail car: roll", 500, func() -> void: far.roll(0.0001))
	_time("rail car: transform", 500, func() -> void: far.rail.move(far.id, far.rail_transform()))
	_time("rail car: think", 300, func() -> void: far.think(0.0))
	_time("  speed limit", 300, func() -> void: far._speed_limit_ahead())
	_time("  junction", 300, func() -> void: far._junction_limit())
	_time("  gap ahead", 300, func() -> void: tm.gap_ahead(far, far._point_ahead(8.0)))
	if near != null:
		_time("physics car: simulate", 300, func() -> void: near.vehicle._simulate(dt))
		_time("  visuals", 300, func() -> void: near.vehicle._update_visuals(dt))
		_time("physics car: drive", 300, func() -> void: near.drive(dt, 1 - near.id))
		_time("  sense", 300, func() -> void: near._sense())
	_time("parked review", 100, func() -> void: tm._review_parked())
	var who := pm.state.find(PedestrianManager.WALKING)
	_time("person: walk", 500, func() -> void: pm._walk(who, 0.0001))
	_time("cars versus people", 100, func() -> void: pm._cars_versus_people())
	_time("hud", 200, func() -> void: game._update_hud())
	_time("time of day", 200, func() -> void: game.tod.apply())
	var k := Vector2i(-2, -3)
	_time("chunk: build (worker)", 10, func() -> void: ChunkBuilder.build(k))
	var ch := ChunkBuilder.build(k)
	var w := root.get_world_3d()
	_time("chunk: show + dispose", 10, func() -> void: ch.show(w.scenario); ch.dispose())
	_time("chunk: collision on + off", 10, func() -> void: ch.set_solid(true, w.space); ch.set_solid(false, RID()))
	game.queue_free()
	await process_frame
	quit()
