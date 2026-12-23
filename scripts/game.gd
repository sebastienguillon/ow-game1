extends Node3D
## Game root: builds the world, spawns the player and switches between walking
## and driving.
##
## Command-line options (after `--`):
##   --demo          the AI drives your car (attract mode)
##   --hour=21       start at that time of day
##   --cam=aerial    high camera, for screenshots
##   --yaw=90        initial camera direction, in degrees
##   --map-km=16     size of the map (default 4)
##   --at=X,Z        start near that position, in meters
##   --cars=N --peds=N   size of the traffic and of the crowd
##   --perf          print frame-time stats every few seconds (see also tests/bench.gd)
##   --novsync       uncapped frame rate (to measure performance)
##   --shots=DIR --shot-times=2,6,12   save screenshots at those seconds, then quit
##   --sample        the realistic look, on one street corner (see Realistic)

const SPAWN_BLOCK := Vector2i(-4, -5)   ## Downtown.
const ENTER_RANGE := 2.6
const SEA_LEVEL := -1.2
const SAMPLE_CORNER := Vector2i(2, -3)   ## Intersection shown by --sample.

var chunks: ChunkManager
var traffic: TrafficManager
var peds: PedestrianManager
var player: Player
var rig: CameraRig
var hud: Hud
var pause_menu: PauseMenu
var tod: TimeOfDay
var city_light: CityLight           ## Null in the plain look.
var vehicle: Vehicle = null        ## The vehicle the player is driving.
var last_vehicle: Vehicle = null
var demo := false
var args := {}
var _ground: MeshInstance3D
var _sea: MeshInstance3D
var _headlights: Node3D
var _planes_at := Vector2(INF, INF)
var _perf_timer := 0.0
var _perf_frames := 0
var _perf_worst := 0.0
var _elapsed := 0.0
var _shot_times: Array[float] = []


func _ready() -> void:
	args = _parse_args()
	demo = args.has("demo")
	if args.has("map-km"):
		City.configure(clampi(roundi(float(args["map-km"]) * 1000.0 / City.BLOCK / 2.0), 10, 100))
	if args.has("sample"):
		Realistic.enable(SAMPLE_CORNER)
	if Realistic.on:
		Realistic.prepare(self)
	_build_environment()
	_build_static_world()

	chunks = ChunkManager.new()
	chunks.name = "Chunks"
	add_child(chunks)
	if Realistic.on:
		city_light = CityLight.create()
		add_child(city_light)
		chunks.light = city_light
		tod.city_light = city_light
	traffic = TrafficManager.new()
	traffic.name = "Traffic"
	add_child(traffic)
	peds = PedestrianManager.new()
	peds.name = "Pedestrians"
	add_child(peds)
	rig = CameraRig.new()
	rig.name = "CameraRig"
	add_child(rig)
	traffic.camera = rig.camera
	traffic.peds = peds
	peds.camera = rig.camera
	peds.traffic = traffic
	traffic.target_count = int(args.get("cars", traffic.target_count))
	peds.target_count = int(args.get("peds", peds.target_count))

	# Player on a downtown sidewalk, their car at the curb in front of them.
	var spawn := SPAWN_BLOCK if not Realistic.on else SAMPLE_CORNER
	if args.has("at"):
		var at := String(args["at"]).split_floats(",")
		spawn = City.block_of(Vector3(at[0], 0.0, at[1])).clampi(-City.half_blocks, City.half_blocks - 1)
	var x0 := spawn.x * City.BLOCK
	var z0 := spawn.y * City.BLOCK
	player = Player.new()
	player.name = "Player"
	add_child(player)
	player.teleport(Vector3(x0 + 50.0, City.CURB_H, z0 + City.ROAD_HALF + 2.5))
	var car := VehicleFactory.create("sports", Color(0.78, 0.05, 0.04)) if not Realistic.on else VehicleFactory.create("sedan", Color(0.58, 0.04, 0.05))
	add_child(car)
	car.place(Vector3(x0 + 47.0, 0.62, z0 + City.lane_offset(1)), Vector3.RIGHT)
	if Realistic.on:
		# On the sunny side, facing the crossing.
		player.teleport(Vector3(x0 + 24.0, City.CURB_H, z0 - City.ROAD_HALF - 2.2))
		car.place(Vector3(x0 + 20.0, 0.62, z0 - City.lane_offset(1)), Vector3.LEFT)
	traffic.keep_vehicle(car)
	last_vehicle = car
	rig.follow(player, false)
	rig.yaw = 0.0 if not Realistic.on else 1.35

	_set_focus(player.global_position)
	chunks.load_now()
	traffic.prefill()
	peds.prefill()
	if Realistic.on:
		add_child(SampleCorner.create(SAMPLE_CORNER, chunks))
		tod.hour = 14.9      # the sun then stands where it does in the photographed sky
	if args.has("hour"):
		tod.hour = float(args["hour"])
	tod.apply()
	if city_light != null:
		city_light.refresh()

	hud = Hud.new()
	add_child(hud)
	hud.set_help_text(_help_text())
	pause_menu = PauseMenu.new()
	pause_menu.name = "PauseMenu"
	add_child(pause_menu)

	if args.get("cam", "") == "aerial":
		rig.distance_override = 260.0
		rig.pitch = -0.75
	if demo:
		_enter_vehicle(car)
		traffic.chauffeur(car, spawn, Vector2i(1, 0), 1)
		rig.snap()
	elif DisplayServer.get_name() != "headless" and not args.has("shots"):
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	if args.has("novsync"):
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	if args.has("shots"):
		for t in String(args.get("shot-times", "3")).split(","):
			_shot_times.append(t.to_float())
		DirAccess.make_dir_recursive_absolute(args["shots"])
	if args.has("yaw"):
		rig.yaw = deg_to_rad(float(args["yaw"]))


func _exit_tree() -> void:
	# While driving, the player is out of the tree: free it ourselves.
	if player != null and is_instance_valid(player) and not player.is_inside_tree():
		player.free()


func _parse_args() -> Dictionary:
	var out := {}
	for a in OS.get_cmdline_user_args():
		var kv := a.trim_prefix("--").split("=", true, 1)
		out[kv[0]] = kv[1] if kv.size() > 1 else "true"
	return out


func _help_text() -> String:
	var k := func(action: String) -> String: return Controls.key_name(action)
	return "\n".join([
		"%s%s%s%s  move / drive" % [k.call("move_forward"), k.call("move_left"), k.call("move_back"), k.call("move_right")],
		"Shift  run         Space  jump / handbrake",
		"%s  enter / exit a vehicle (any car: walk up to it)" % k.call("interact"),
		"%s  flip your car      %s  +1 hour" % [k.call("reset_vehicle"), k.call("time_forward")],
		"Mouse  look      Esc  pause / quit",
		"F1  this help      F3  stats      F11  fullscreen",
	])


# --- World -------------------------------------------------------------------

func _build_environment() -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	var sky_mat := ProceduralSkyMaterial.new()
	sky_mat.sun_angle_max = 20.0
	var sky := Sky.new()
	sky.sky_material = sky_mat
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_sky_contribution = 0.45   # the rest is a neutral color, so shade is not too blue
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_white = 6.0
	env.ssao_enabled = true
	env.ssao_radius = 1.6
	env.ssao_intensity = 1.6
	env.glow_enabled = true
	env.glow_intensity = 0.5
	env.glow_bloom = 0.03
	env.glow_hdr_threshold = 1.2
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_DEPTH
	env.fog_depth_begin = 250.0
	env.fog_depth_end = 1150.0
	env.fog_depth_curve = 1.2
	env.fog_sky_affect = 0.0
	env.fog_sun_scatter = 0.15
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)

	var sun := DirectionalLight3D.new()
	sun.name = "Sun"
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	sun.directional_shadow_max_distance = 240.0
	sun.directional_shadow_blend_splits = true
	add_child(sun)
	var moon := DirectionalLight3D.new()
	moon.name = "Moon"
	moon.rotation_degrees = Vector3(-55.0, 30.0, 0.0)
	moon.light_color = Color(0.6, 0.7, 1.0)
	add_child(moon)

	tod = TimeOfDay.new()
	tod.name = "TimeOfDay"
	tod.sun = sun
	tod.moon = moon
	tod.env = env
	tod.sky = sky_mat
	if Realistic.on:
		Realistic.light(env, sun)
		tod.sky = null
		tod.real_sky = Realistic.sky_material()
	add_child(tod)


## The sea and the road surface: two planes that follow the player. Everything
## else belongs to the chunks.
func _build_static_world() -> void:
	_sea = _follow_plane("Sea", preload("res://shaders/water.gdshader"))
	_ground = _follow_plane("Roads", preload("res://shaders/ground.gdshader"))
	if Realistic.on:
		_ground.material_override = Realistic.street_material()
		(_sea.material_override as ShaderMaterial).shader = load("res://shaders/water_real.gdshader")


func _follow_plane(plane_name: String, shader: Shader) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = plane_name
	var plane := PlaneMesh.new()
	plane.size = Vector2.ONE
	mi.mesh = plane
	var mat := ShaderMaterial.new()
	mat.shader = shader
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(mi)
	return mi


## Stretches a unit plane over `r` (x, z) at height y.
static func _cover(plane: MeshInstance3D, r: Rect2, y: float) -> void:
	var c := r.get_center()
	plane.transform = Transform3D(Basis.from_scale(Vector3(r.size.x, 1.0, r.size.y)), Vector3(c.x, y, c.y))


func _set_focus(p: Vector3) -> void:
	chunks.focus = p
	traffic.focus = p
	peds.focus = p
	if city_light != null:
		city_light.focus = p
	var at := Vector2(p.x, p.z).snapped(Vector2(City.BLOCK, City.BLOCK))
	if at == _planes_at:
		return
	_planes_at = at
	# The road plane stops at the coast, so its shader does not need to discard pixels.
	var land := Rect2(-City.coast, -City.coast, City.coast * 2.0, City.coast * 2.0)
	var view := Rect2(at, Vector2.ZERO).grow(rig.camera.far)
	_cover(_ground, land.intersection(view.grow(-1000.0)), 0.0)
	_cover(_sea, Rect2(at, Vector2.ZERO).grow(7000.0), SEA_LEVEL)
	_sea.visible = not land.encloses(view)


# --- Loop --------------------------------------------------------------------

func _physics_process(_delta: float) -> void:
	if vehicle != null and not demo:
		vehicle.throttle = Input.get_action_strength("accelerate")
		vehicle.brake_input = Input.get_action_strength("brake")
		vehicle.steer_input = Input.get_axis("steer_left", "steer_right")
		vehicle.handbrake = Input.is_action_pressed("handbrake")
	if player.is_inside_tree():
		player.camera_yaw = rig.yaw


func _process(delta: float) -> void:
	var focus := vehicle.global_position if vehicle != null else player.global_position
	_set_focus(focus)
	_check_falls()
	_update_headlights()
	_update_hud()
	if args.has("perf"):
		_track_perf(delta)
	_elapsed += delta
	if not _shot_times.is_empty() and _elapsed >= _shot_times[0]:
		var path := "%s/shot_%05.1f.png" % [args["shots"], _shot_times[0]]
		get_viewport().get_texture().get_image().save_png(path)
		print("saved ", path)
		_shot_times.pop_front()
		if _shot_times.is_empty():
			get_tree().quit()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("interact"):
		_toggle_vehicle()
	elif event.is_action_pressed("reset_vehicle") and vehicle != null:
		vehicle.reset_upright()
	elif event.is_action_pressed("time_forward"):
		tod.hour = fposmod(tod.hour + 1.0, 24.0)
		tod.apply()
		if city_light != null:
			city_light.refresh()
	elif event.is_action_pressed("toggle_help"):
		hud.toggle_help()
	elif event.is_action_pressed("toggle_stats"):
		hud.show_stats = not hud.show_stats
	elif event.is_action_pressed("toggle_fullscreen"):
		PauseMenu.toggle_fullscreen()
	elif event.is_action_pressed("pause"):
		pause_menu.open()
	elif event is InputEventMouseButton and (event as InputEventMouseButton).pressed:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _toggle_vehicle() -> void:
	if vehicle != null:
		_exit_vehicle()
	else:
		var v := nearest_vehicle(ENTER_RANGE)
		if v != null:
			_enter_vehicle(v)


func nearest_vehicle(max_dist: float) -> Vehicle:
	var best: Vehicle = null
	var best_d := max_dist
	var at := player.global_position + Vector3.UP * 0.9
	for v in traffic.cars:
		if v.global_position.distance_squared_to(at) > 64.0:
			continue
		var d := v.distance_to_body(at)
		if d < best_d:
			best = v
			best_d = d
	return best


func _enter_vehicle(v: Vehicle) -> void:
	traffic.evict_driver(v)   # carjacked
	traffic.keep_vehicle(v)
	v.reset_inputs()
	v.animate_wheels = true
	v.occupied = true
	if last_vehicle != null and last_vehicle != v and is_instance_valid(last_vehicle):
		traffic.unkeep_vehicle(last_vehicle)
	vehicle = v
	last_vehicle = v
	v.brake_reverses = true
	if v.is_flipped():
		v.reset_upright()
	remove_child(player)
	peds.player_vehicle = v
	rig.follow(v, true)


func _exit_vehicle() -> void:
	var v := vehicle
	var space := get_world_3d().direct_space_state
	var spot := Vector3.ZERO
	for side in [-1.0, 1.0, 0.0]:
		var local := Vector3(side * (v.half_extents.x + 0.8), 0.0, -0.3)
		if side == 0.0:
			local = Vector3(0.0, v.half_extents.y * 2.0 + 0.5, 0.0)
		spot = v.global_transform * local
		var q := PhysicsShapeQueryParameters3D.new()
		var cap := CapsuleShape3D.new()
		cap.radius = 0.35
		cap.height = 1.6
		q.shape = cap
		q.transform = Transform3D(Basis(), spot + Vector3.UP * 0.4)
		q.collision_mask = Layers.WORLD | Layers.VEHICLES
		if space.intersect_shape(q, 1).is_empty():
			break
	if spot.y < City.ground_height(spot.x, spot.z) + 0.5:
		spot.y = City.ground_height(spot.x, spot.z)
	add_child(player)
	player.teleport(spot)
	var speed := v.linear_velocity.length()
	player.velocity = v.linear_velocity * 0.5
	if speed > 9.0:
		player.stun = 1.4
		player.grounded = false
	v.reset_inputs(true)
	v.occupied = false
	vehicle = null
	peds.player_vehicle = null
	rig.follow(player, false)


func _check_falls() -> void:
	if vehicle != null and vehicle.global_position.y < -6.0:
		var lane := City.nearest_lane(vehicle.global_position)
		vehicle.place(lane["pos"] + Vector3.UP * 0.8, lane["dir"])
	if player.is_inside_tree() and player.global_position.y < -6.0:
		var lane := City.nearest_lane(player.global_position)
		player.teleport(lane["sidewalk"])


func _update_headlights() -> void:
	var want := vehicle != null and tod.night > 0.35
	if _headlights == null:
		if not want:
			return
		_headlights = Node3D.new()
		_headlights.name = "Headlights"
		for side in [-0.6, 0.6]:
			var l := SpotLight3D.new()
			l.light_color = Color(1.0, 0.95, 0.85)
			l.light_energy = 4.0
			l.spot_range = 45.0
			l.spot_angle = 32.0
			l.spot_attenuation = 0.8
			l.position.x = side
			l.rotation_degrees.x = -6.0
			_headlights.add_child(l)
		vehicle.add_child(_headlights)
	_headlights.visible = want
	if want and _headlights.get_parent() != vehicle:
		_headlights.reparent(vehicle, false)
	if want:
		_headlights.position.z = -vehicle.half_extents.z


func _update_hud() -> void:
	hud.clock_label.text = tod.clock_text()
	if vehicle != null:
		hud.speed_label.text = "%d km/h" % roundi(absf(vehicle.forward_speed) * 3.6)
		hud.prompt_label.text = ""
	else:
		hud.speed_label.text = ""
		var near := nearest_vehicle(ENTER_RANGE)
		hud.prompt_label.text = "Press %s to enter" % Controls.key_name("interact") if near != null else ""
	var mm := hud.minimap
	var target: Node3D = vehicle if vehicle != null else player
	mm.center = target.global_position
	mm.view_yaw = rig.yaw
	var f := -target.global_transform.basis.z if vehicle != null else -player.visual.global_transform.basis.z
	mm.heading_yaw = atan2(-f.x, -f.z)
	mm.traffic = traffic.drivers
	mm.marked = last_vehicle if last_vehicle != vehicle else null
	mm.refresh()
	if hud.show_stats:
		hud.stats_label.text = "%d fps   %d draw calls   chunks %d (+%d queued)   cars %d (%d physics)   peds %d\npos %.0f, %.0f   zone %s" % [
			Engine.get_frames_per_second(),
			Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
			chunks.chunks.size(), chunks.pending(), traffic.drivers.size(), traffic.cars.size(), peds.alive,
			target.global_position.x, target.global_position.z,
			_zone_name(City.block_zone(City.block_of(target.global_position))),
		]


func _zone_name(z: int) -> String:
	return ["Downtown", "Midtown", "Residential", "Industrial", "Park"][z] if z >= 0 else "Coast"


func _track_perf(delta: float) -> void:
	_perf_timer += delta
	_perf_frames += 1
	_perf_worst = maxf(_perf_worst, delta)
	if delta > 0.02 and _elapsed > 1.0:
		print("[spike] t=%.1fs frame %.0f ms | chunks %.1f ms (%d queued) | traffic %.1f ms | peds %.1f ms" % [
			_elapsed, delta * 1000.0, chunks.last_ms, chunks.pending(), traffic.last_ms, peds.last_ms])
	if _perf_timer >= 5.0:
		print("[perf] avg %.1f fps, worst frame %.1f ms, draw calls %d, chunks %d, cars %d, peds %d" % [
			_perf_frames / _perf_timer, _perf_worst * 1000.0,
			Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
			chunks.chunks.size(), traffic.drivers.size(), peds.alive])
		_perf_timer = 0.0
		_perf_frames = 0
		_perf_worst = 0.0
