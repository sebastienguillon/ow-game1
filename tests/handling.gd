extends SceneTree
## How each vehicle drives, as numbers side by side, on an empty test track. For tuning the presets of VehicleFactory.
##   Godot --headless --fixed-fps 60 --path . -s res://tests/handling.gd [-- --only=rolltop,targa]
## Columns: 0-100 km/h (s; the bus 0-50) and top speed (km/h); braking from 90 km/h (m; the bus from 50); share of g held in a corner and the lean there
## (degrees); time from straight ahead until the car turns at 60% of that rate (s); how far the tail hangs out (degrees) in a corner at 50 km/h
## with full throttle, and what is left of it 1.5 s after letting go of the wheel; degrees turned in 1.2 s with the handbrake from 72 km/h.

var _v: Vehicle


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var only := PackedStringArray()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--only="):
			only = a.trim_prefix("--only=").split(",", false)
	var ground := StaticBody3D.new()
	ground.collision_layer = Layers.WORLD
	var cs := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(6000.0, 20.0, 6000.0)
	cs.shape = box
	cs.position.y = -10.0
	ground.add_child(cs)
	root.add_child(ground)
	print("%-16s %6s %5s %6s %5s %5s %6s %6s %6s %6s" % ["", "0-100", "top", "brake", "g", "lean", "react", "tail", "after", "hand"])
	for kind: String in VehicleFactory.PRESETS:
		if only.is_empty() or only.has(kind):
			await _measure(kind)
	quit()


func _measure(kind: String) -> void:
	_v = VehicleFactory.create(kind, Color.WHITE)
	root.add_child(_v)
	var bus := kind in ["sc10", "pr180"]
	await _start(0.0)
	_v.throttle = 1.0
	var t100 := -1.0
	for i in 60 * 35:
		await physics_frame
		if t100 < 0.0 and _v.forward_speed * 3.6 >= (50.0 if bus else 100.0):
			t100 = (i + 1) / 60.0
	var top := _v.forward_speed * 3.6

	await _start(14.0 if bus else 25.0)
	var from := _v.global_position
	_v.brake_input = 1.0
	for i in 900:
		await physics_frame
		if _v.forward_speed < 0.3:
			break
	var brake := from.distance_to(_v.global_position)

	var speed := 8.0 if bus else 16.0
	await _start(speed)
	var rates := PackedFloat32Array()
	var g := 0.0
	var lean := 0.0
	for i in 180:
		_v.steer_input = 1.0
		_v.throttle = clampf((speed - _v.forward_speed) * 0.5, 0.0, 1.0)
		await physics_frame
		rates.append(absf(_v.angular_velocity.y))
		if i >= 120:
			g += absf(_v.angular_velocity.y) * _v.linear_velocity.length() / 9.81 / 60.0
			lean += rad_to_deg(asin(absf(_v.global_transform.basis.x.y))) / 60.0
	var steady := 0.0
	for i in range(120, 180):
		steady += rates[i] / 60.0
	var react := 0
	while rates[react] < steady * 0.6:
		react += 1

	await _start(7.0 if bus else 14.0)
	var tail := 0.0
	for i in 150:
		_v.steer_input = 1.0
		_v.throttle = 1.0
		await physics_frame
		tail = maxf(tail, _tail())
	_v.steer_input = 0.0
	_v.throttle = 0.0
	await _wait(90)
	var after := _tail()

	await _start(12.0 if bus else 20.0)
	_v.handbrake = true
	_v.steer_input = 1.0
	var turned := 0.0
	for i in 72:
		await physics_frame
		turned += absf(_v.angular_velocity.y) / 60.0
	print("%-16s %6.1f %5.0f %6.1f %5.2f %5.1f %6.2f %6.1f %6.1f %6.0f%s" % [kind, t100, top, brake, g, lean, react / 60.0, tail, after,
		rad_to_deg(turned), "  FLIPPED" if _v.is_flipped() else ""])
	_v.queue_free()
	await _wait(2)


## Angle between where the car points and where its rear axle goes.
func _tail() -> float:
	var b := _v.global_transform.basis
	var rear := _v.linear_velocity + _v.angular_velocity.cross(b.z * _v.wheelbase * 0.5)
	return rad_to_deg(absf(atan2(rear.dot(b.x), maxf(-rear.dot(b.z), 0.1))))


func _start(speed: float) -> void:
	_v.reset_inputs()
	_v.place(Vector3(0.0, _v.ride_height, 2500.0), Vector3.FORWARD)
	await _wait(30)
	_v.linear_velocity = Vector3.FORWARD * speed
	await _wait(2)


func _wait(n: int) -> void:
	for i in n:
		await physics_frame
