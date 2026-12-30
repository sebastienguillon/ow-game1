extends SceneTree
## Records what a car sounds like in the game: starting, full throttle, coasting, braking, a slide, the horn,
## a crash and getting out, on an empty plane. Takes 40 s.
##   tools\godot\Godot_v4.8-stable_win64_console.exe --headless --path . -s res://tests/record_car.gd -- rolltop C:/some/car.wav

var car: Vehicle
var sounds: CarSounds
var camera := Camera3D.new()
var recorder := AudioEffectRecord.new()
var t := 0.0
var left := false


func _initialize() -> void:
	_start.call_deferred()


func _start() -> void:
	var world := Node3D.new()
	root.add_child(world)
	_add_solid(world, WorldBoundaryShape3D.new(), Vector3.ZERO)
	car = VehicleFactory.create(OS.get_cmdline_user_args()[0], Color.WHITE)
	world.add_child(car)
	car.place(Vector3.UP * car.ride_height, Vector3.FORWARD)
	world.add_child(camera)
	sounds = CarSounds.new()
	sounds.traffic = TrafficManager.new()
	sounds.camera = camera
	world.add_child(sounds)
	AudioServer.set_bus_volume_db(0, 0.0)
	AudioServer.add_bus_effect(0, recorder)
	recorder.set_recording_active(true)
	car.occupied = true
	sounds.enter(car, false)
	physics_frame.connect(_tick)


func _add_solid(world: Node3D, shape: Shape3D, at: Vector3) -> void:
	var body := StaticBody3D.new()
	body.collision_layer = Layers.WORLD
	var cs := CollisionShape3D.new()
	cs.shape = shape
	body.add_child(cs)
	body.position = at
	world.add_child(body)


func _during(from: float, to: float) -> bool:
	return t >= from and t < to


func _tick() -> void:
	t += 1.0 / 60.0
	if not left:
		car.throttle = 1.0 if _during(3.0, 16.0) or _during(31.5, 34.5) else 0.6 if _during(23.0, 27.0) else 0.0
		car.brake_input = 1.0 if _during(19.0, 22.0) and car.forward_speed > 1.0 else 0.0
		car.handbrake = _during(27.0, 29.0)
		car.steer_input = 1.0 if car.handbrake else 0.0
		sounds.horn = _during(30.0, 30.3) or _during(30.5, 31.2)
	if _during(31.4, 31.4 + 1.0 / 60.0):
		var wall := BoxShape3D.new()
		wall.size = Vector3(40.0, 6.0, 40.0)
		_add_solid(car.get_parent(), wall, car.global_position + car.heading() * 45.0)
	if t > 37.0 and not left:
		left = true
		car.reset_inputs(true)
		car.occupied = false
		sounds.leave(car)
	camera.global_position = car.global_position + car.global_basis.z * 6.2 + Vector3.UP * 2.0
	camera.look_at(car.global_position + Vector3.UP * 0.6)
	if t > 39.0:
		physics_frame.disconnect(_tick)
		recorder.set_recording_active(false)
		recorder.get_recording().save_to_wav(OS.get_cmdline_user_args()[1])
		print(sounds.played)
		sounds.traffic.queue_free()
		sounds.queue_free()
		quit()
