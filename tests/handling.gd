extends SceneTree
## How each vehicle drives, as numbers side by side, on an empty test track. For tuning the presets of VehicleFactory.
##   Godot --headless --fixed-fps 60 --path . -s res://tests/handling.gd [-- --only=rolltop,targa]
## Launch times to the indicated km/h, raw and with the player's gear shifts. A dash means the vehicle didn't reach that speed in 35 s.
## Top speed after 35 s without shifts (km/h), braking distance from 90 km/h (m, buses from 50), steady cornering in g, lean in degrees,
## and time to 60% of the steady turn rate (s). Rear slip in degrees at its widest under full throttle and 1.5 s after release,
## time to settle below 5 degrees (s), and degrees turned in 1.2 s with the handbrake.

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
	print("%-16s %6s %6s %6s %5s %6s %5s %5s %6s %6s %6s %7s %6s" % [
		"", "km/h", "raw s", "gear s", "top", "brake", "g", "lean", "react", "tail", "at 1.5", "recover", "hand"])
	for kind: String in VehicleFactory.PRESETS:
		if only.is_empty() or only.has(kind):
			await _measure(kind)
	quit()


func _measure(kind: String) -> void:
	_v = VehicleFactory.create(kind, Color.WHITE)
	root.add_child(_v)
	var bus := kind in ["sc10", "pr180"]
	var target := 50 if bus else 100
	var raw := await _launch(target, false)
	var top := _v.forward_speed * 3.6
	var shifted := await _launch(target, true)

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
		tail = maxf(tail, _v.rear_slip_angle())
	_v.steer_input = 0.0
	_v.throttle = 0.0
	var after := 0.0
	# A slide can swing back the other way. Wait for the last excursion before calling it settled.
	var recovered := 1 if _v.rear_slip_angle() >= 5.0 else 0
	for i in range(1, 181):
		await physics_frame
		var angle := _v.rear_slip_angle()
		if i == 90:
			after = angle
		if angle >= 5.0:
			recovered = i + 1

	await _start(12.0 if bus else 20.0)
	_v.handbrake = true
	_v.steer_input = 1.0
	var turned := 0.0
	for i in 72:
		await physics_frame
		turned += absf(_v.angular_velocity.y) / 60.0
	print("%-16s %6s %6s %6s %5.0f %6.1f %5.2f %5.1f %6.2f %6.1f %6.1f %7s %6.0f%s" % [
		kind, "0-%d" % target, raw, shifted, top, brake, g, lean, react / 60.0, tail, after,
		">3.00" if recovered > 180 else "%.2f" % (recovered / 60.0), rad_to_deg(turned), "  FLIPPED" if _v.is_flipped() else ""])
	_v.queue_free()
	await _wait(2)


## The raw run continues to 35 s for the top speed. The second starts with the engine already running.
func _launch(target: int, shifts: bool) -> String:
	await _start(0.0)
	if shifts:
		_v.drivetrain = Drivetrain.new(VehicleFactory.preset_of(_v.preset))
		_v.drivetrain.settle(0.0)
	_v.throttle = 1.0
	var elapsed := 0
	for i in 60 * 35:
		await physics_frame
		if shifts:
			# As in CarVoice, step after the car so the change in pull takes effect on the next tick.
			_v.drivetrain.step(1.0 / 60.0, _v.forward_speed, _v.throttle, _v.reversing, _v.grounded_wheels == 0)
		if elapsed == 0 and _v.forward_speed * 3.6 >= target:
			elapsed = i + 1
			if shifts:
				break
	return "%.2f" % (elapsed / 60.0) if elapsed > 0 else "-"


func _start(speed: float) -> void:
	_v.reset_inputs()
	_v.place(Vector3(0.0, _v.ride_height, 2500.0), Vector3.FORWARD)
	await _wait(30)
	_v.linear_velocity = Vector3.FORWARD * speed
	await _wait(2)


func _wait(n: int) -> void:
	for i in n:
		await physics_frame
