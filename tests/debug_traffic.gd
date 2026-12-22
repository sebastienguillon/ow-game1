extends SceneTree
## Diagnostic: runs traffic around downtown and reports why AI drivers give up.
##   tools\godot\Godot_v4.8-stable_win64_console.exe --headless --fixed-fps 60 --path . -s res://tests/debug_traffic.gd

func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var world := Node3D.new()
	root.add_child(world)
	var ground := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(8000.0, 20.0, 8000.0)
	cs.shape = box
	cs.position.y = -10.0
	ground.add_child(cs)
	world.add_child(ground)
	var focus := Vector3(-350.0, 0.0, -450.0)
	var cm := ChunkManager.new()
	cm.view_radius = 3
	cm.full_radius = 3
	world.add_child(cm)
	cm.focus = focus
	cm.load_now()
	var tm := TrafficManager.new()
	world.add_child(tm)
	tm.focus = focus
	tm.spawn_min = 15.0
	tm.spawn_max = 260.0
	tm.target_count = 24
	var reported := {}
	for s in 90:
		for i in 60:
			await physics_frame
		var worst := Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0
		if worst > 30.0:
			print("t=%ds slow physics frame: %.1f ms" % [s, worst])
		for v in tm.cars:
			var ai := v.controller as AIDriver
			if ai != null and ai.gave_up and not reported.has(v):
				reported[v] = true
				var p := v.global_position
				print("t=%ds %s gave up: %s at (%.1f, %.2f, %.1f) speed %.1f, dir %s lane %d, seg %d/%d, pending %d" % [
					s, v.preset, ai.give_up_reason, p.x, p.y, p.z, v.forward_speed, ai.dir, ai.lane, ai.seg, ai.path.size(), ai.pending.size()])
	quit()
