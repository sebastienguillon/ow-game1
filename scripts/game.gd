extends Node3D
## Game root: builds the world, spawns the player and switches between walking
## and driving.
##
## Command-line options (after `--`):
##   --demo          the AI drives your car (attract mode)
##   --hour=21       start at that time of day
##   --cam=aerial    high camera, for screenshots
##   --perf          print frame-time stats every few seconds
##   --novsync       uncapped frame rate (to measure performance)
##   --shots=DIR --shot-times=2,6,12   save screenshots at those seconds, then quit

const SPAWN_BLOCK := Vector2i(-4, -5)   ## Downtown.
const ENTER_RANGE := 2.6

var chunks: ChunkManager
var traffic: TrafficManager
var peds: PedestrianManager
var player: Player
var rig: CameraRig
var hud: Hud
var tod: TimeOfDay
var vehicle: Vehicle = null        ## The vehicle the player is driving.
var last_vehicle: Vehicle = null
var demo := false
var args := {}
var _ground: MeshInstance3D
var _headlights: Array[SpotLight3D] = []
var _perf_timer := 0.0
var _perf_frames := 0
var _perf_worst := 0.0
var _elapsed := 0.0
var _shot_times: Array[float] = []


func _ready() -> void:
	args = _parse_args()
	demo = args.has("demo")
	_build_environment()
	_build_static_world()

	chunks = ChunkManager.new()
	chunks.name = "Chunks"
	add_child(chunks)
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
	peds.camera = rig.camera

	# Player on a downtown sidewalk, their car at the curb in front of them.
	var x0 := SPAWN_BLOCK.x * City.BLOCK
	var z0 := SPAWN_BLOCK.y * City.BLOCK
	player = Player.new()
	player.name = "Player"
	add_child(player)
	player.teleport(Vector3(x0 + 50.0, City.CURB_H, z0 + City.ROAD_HALF + 2.5))
	var car := VehicleFactory.create("sports", Color(0.78, 0.05, 0.04))
	add_child(car)
	car.place(Vector3(x0 + 47.0, 0.62, z0 + City.lane_offset(1)), Vector3.RIGHT)
	traffic.keep_vehicle(car)
	last_vehicle = car
	rig.follow(player, false)
	rig.yaw = 0.0

	_set_focus(player.global_position)
	chunks.load_now()
	if args.has("hour"):
		tod.hour = float(args["hour"])
	tod.apply()

	hud = Hud.new()
	add_child(hud)
	hud.set_help_text(_help_text())

	if args.get("cam", "") == "aerial":
		rig.distance_override = 260.0
		rig.pitch = -0.75
	if demo:
		_enter_vehicle(car)
		var ai := AIDriver.new()
		ai.name = "AIDriver"
		car.add_child(ai)
		ai.setup(car, Vector2i(SPAWN_BLOCK.x, SPAWN_BLOCK.y), Vector2i(1, 0), 1, traffic)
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
		"Shift  sprint      Space  jump / handbrake",
		"%s  enter / exit a vehicle (any car: walk up to it)" % k.call("interact"),
		"%s  flip your car      %s  +1 hour" % [k.call("reset_vehicle"), k.call("time_forward")],
		"Mouse  look      Esc  free the mouse",
		"F1  this help      F3  stats",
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
	add_child(tod)


## The land, the coastal promenade, the sea and the road surface.
func _build_static_world() -> void:
	var cst := City.COAST
	var land := StaticBody3D.new()
	land.name = "Land"
	land.collision_layer = Layers.WORLD
	land.collision_mask = 0
	_box_shape(land, Vector3(0.0, -10.0, 0.0), Vector3(cst * 2.0, 20.0, cst * 2.0))

	var mb := MeshBuilder.new()
	var e := City.HALF_EXTENT + City.ROAD_HALF
	var strips := [
		AABB(Vector3(-cst, 0.0, -cst), Vector3(cst * 2.0, City.CURB_H, cst - e)),
		AABB(Vector3(-cst, 0.0, e), Vector3(cst * 2.0, City.CURB_H, cst - e)),
		AABB(Vector3(-cst, 0.0, -e), Vector3(cst - e, City.CURB_H, e * 2.0)),
		AABB(Vector3(e, 0.0, -e), Vector3(cst - e, City.CURB_H, e * 2.0)),
	]
	for s: AABB in strips:
		mb.add_box(s.position, s.end, ChunkBuilder.SLAB_COLOR, City.S_CONCRETE, City.S_SIDEWALK)
		_box_shape(land, s.get_center(), s.size)
	# Sea wall below the promenade.
	mb.add_box(Vector3(-cst, -6.0, -cst), Vector3(cst, 0.0, cst), Color(0.5, 0.5, 0.48), City.S_CONCRETE, -1.0)
	var coast_mesh := MeshInstance3D.new()
	coast_mesh.name = "Coast"
	coast_mesh.mesh = mb.commit(null, ChunkBuilder.city_material())
	land.add_child(coast_mesh)
	add_child(land)

	var water := MeshInstance3D.new()
	water.name = "Sea"
	var plane := PlaneMesh.new()
	plane.size = Vector2(14000.0, 14000.0)
	water.mesh = plane
	var wmat := ShaderMaterial.new()
	wmat.shader = preload("res://shaders/water.gdshader")
	water.material_override = wmat
	water.position.y = -1.2
	water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(water)

	_ground = MeshInstance3D.new()
	_ground.name = "Roads"
	var gp := PlaneMesh.new()
	gp.size = Vector2(2600.0, 2600.0)
	_ground.mesh = gp
	var gmat := ShaderMaterial.new()
	gmat.shader = preload("res://shaders/ground.gdshader")
	gmat.set_shader_parameter("coast", City.COAST)
	_ground.material_override = gmat
	_ground.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_ground.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(_ground)


func _box_shape(body: StaticBody3D, center: Vector3, size: Vector3) -> void:
	var cs := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	cs.shape = box
	cs.position = center
	body.add_child(cs)


func _set_focus(p: Vector3) -> void:
	chunks.focus = p
	traffic.focus = p
	peds.focus = p
	_ground.global_position = Vector3(snappedf(p.x, City.BLOCK), 0.0, snappedf(p.z, City.BLOCK))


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
	elif event.is_action_pressed("toggle_help"):
		hud.toggle_help()
	elif event.is_action_pressed("toggle_stats"):
		hud.show_stats = not hud.show_stats
	elif event.is_action_pressed("release_mouse"):
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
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
	for n in get_tree().get_nodes_in_group("vehicles"):
		var v := n as Vehicle
		var d := v.distance_to_body(player.global_position + Vector3.UP * 0.9)
		if d < best_d:
			best = v
			best_d = d
	return best


func _enter_vehicle(v: Vehicle) -> void:
	if v.controller != null:
		v.controller.queue_free()   # carjacked: the AI driver is gone
		v.controller = null
	traffic.keep_vehicle(v)
	if last_vehicle != null and last_vehicle != v and is_instance_valid(last_vehicle):
		traffic.unkeep_vehicle(last_vehicle)
	vehicle = v
	last_vehicle = v
	v.brake_reverses = true
	v.handbrake = false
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
	v.throttle = 0.0
	v.brake_input = 0.0
	v.steer_input = 0.0
	v.handbrake = true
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
	if want and _headlights.is_empty():
		for side in [-0.6, 0.6]:
			var l := SpotLight3D.new()
			l.light_color = Color(1.0, 0.95, 0.85)
			l.light_energy = 4.0
			l.spot_range = 45.0
			l.spot_angle = 32.0
			l.spot_attenuation = 0.8
			vehicle.add_child(l)
			l.position = Vector3(side, 0.0, -vehicle.half_extents.z)
			l.rotation_degrees = Vector3(-6.0, 0.0, 0.0)
			_headlights.append(l)
	elif not want and not _headlights.is_empty():
		for l in _headlights:
			if is_instance_valid(l):
				l.queue_free()
		_headlights.clear()
	elif want and _headlights[0].get_parent() != vehicle:
		for l in _headlights:
			l.queue_free()
		_headlights.clear()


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
	mm.blips.clear()
	for v in traffic.cars:
		if v != vehicle:
			var col := Color(0.3, 0.6, 1.0) if v == last_vehicle else Color(0.9, 0.9, 0.9, 0.85)
			mm.blips.append([v.global_position, col, 4.0 if v == last_vehicle else 2.5])
	mm.queue_redraw()
	if hud.show_stats:
		hud.stats_label.text = "%d fps   %d draw calls   chunks %d (+%d queued)   cars %d   peds %d\npos %.0f, %.0f   zone %s" % [
			Engine.get_frames_per_second(),
			Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
			chunks.chunks.size(), chunks.pending(), traffic.cars.size(), peds.peds.size(),
			target.global_position.x, target.global_position.z,
			_zone_name(City.block_zone(City.block_of(target.global_position))),
		]


func _zone_name(z: int) -> String:
	return ["Downtown", "Midtown", "Residential", "Industrial", "Park"][z] if z >= 0 else "Coast"


func _track_perf(delta: float) -> void:
	_perf_timer += delta
	_perf_frames += 1
	_perf_worst = maxf(_perf_worst, delta)
	if delta > 0.05 and _elapsed > 1.0:
		print("[spike] t=%.1fs frame %.0f ms | chunks %.1f ms (%d queued) | traffic %.1f ms | peds %.1f ms | physics %.1f ms | process %.1f ms" % [
			_elapsed, delta * 1000.0, chunks.last_ms, chunks.pending(), traffic.last_ms, peds.last_ms,
			Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0,
			Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0])
	if _perf_timer >= 5.0:
		print("[perf] avg %.1f fps, worst frame %.1f ms, draw calls %d, chunks %d, cars %d, peds %d" % [
			_perf_frames / _perf_timer, _perf_worst * 1000.0,
			Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
			chunks.chunks.size(), traffic.cars.size(), peds.peds.size()])
		_perf_timer = 0.0
		_perf_frames = 0
		_perf_worst = 0.0
