extends Node3D
## Game root: builds the world, spawns the player and switches between walking
## and driving.
##
## Command-line options (after `--`):
##   --car=gs        choose a VehicleFactory kind (default fiesta)
##   --paint=RRGGBB  choose a listed paint for the starter car (hex or name)
##   --demo          the AI drives your car (attract mode)
##   --hour=21       start at that time of day
##   --cam=aerial    high camera, for screenshots
##   --yaw=90        initial camera direction, in degrees
##   --city=invented our own city instead of Paris
##   --map-km=16     size of that city (default 4)
##   --at=X,Z        start near that position, in meters
##   --gps=X,Z       start with a GPS route to that position or Paris landmark name
##   --cars=N --peds=N   size of the traffic and of the crowd
##   --perf          print frame-time stats every few seconds (see also tests/bench.gd)
##   --novsync       uncapped frame rate (to measure performance)
##   --shots=DIR --shot-times=2,6,12   save screenshots at those seconds, then quit

const SPAWN_BLOCK := Vector2i(2, -3)    ## Midtown, close to a park.
const ENTER_RANGE := 2.6
const SEA_LEVEL := -1.2

var chunks: ChunkManager
var traffic: TrafficManager
var peds: PedestrianManager
var guests: CafeGuests                 ## Only in Paris.
var player: Player
var rig: CameraRig
var hud: Hud
var pause_menu: PauseMenu
var tod: TimeOfDay
var city_light: CityLight
var lamps: StreetLamps
var signals: ParisSignals          ## Only in Paris.
var around: ParisAround            ## Only in Paris.
var sounds: CarSounds
var city_sounds: CitySounds
var gps: GpsRouter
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
var _arrondissement := 0               ## Current Paris arrondissement (1..20), 0 if unset / outside.
var _pending_arr := 0                  ## Candidate arrondissement during border hysteresis.
var _pending_arr_time := 0.0
var _arr_last_shown := {}              ## arrondissement -> _elapsed when last announced (anti-spam along borders).


func _ready() -> void:
	args.merge(_parse_args(), true)
	demo = demo or args.has("demo")
	if args.has("map-km"):
		City.configure(clampi(roundi(float(args["map-km"]) * 1000.0 / City.BLOCK / 2.0), 10, 100))
	if args.get("city", "paris") == "paris":
		City.paris = ParisMap.open()
		City.paris.publish()
	Settings.load_saved()
	Look.prepare(self)
	_build_environment()
	_build_static_world()

	chunks = ChunkManager.new()
	chunks.name = "Chunks"
	add_child(chunks)
	if City.paris != null:
		around = ParisAround.new()
		around.name = "Around"
		add_child(around)
		around.start()
		chunks.around = around
	city_light = CityLight.create()
	add_child(city_light)
	if around == null:
		chunks.light = city_light
	tod.city_light = city_light
	lamps = StreetLamps.new()
	lamps.name = "StreetLamps"
	add_child(lamps)
	tod.lamps = lamps
	traffic = TrafficManager.new() if City.paris == null else ParisTraffic.new()
	traffic.name = "Traffic"
	add_child(traffic)
	if City.paris != null:
		signals = ParisSignals.new()
		signals.name = "Signals"
		add_child(signals)
	peds = PedestrianManager.new() if City.paris == null else ParisPeds.new()
	peds.name = "Pedestrians"
	add_child(peds)
	if City.paris != null:
		guests = CafeGuests.new()
		guests.name = "CafeGuests"
		add_child(guests)
	rig = CameraRig.new()
	rig.name = "CameraRig"
	add_child(rig)
	traffic.camera = rig.camera
	traffic.peds = peds
	peds.camera = rig.camera
	peds.traffic = traffic
	sounds = CarSounds.new()
	sounds.name = "CarSounds"
	sounds.traffic = traffic
	sounds.camera = rig.camera
	add_child(sounds)
	city_sounds = CitySounds.new()
	city_sounds.name = "CitySounds"
	city_sounds.camera = rig.camera
	city_sounds.traffic = traffic
	city_sounds.peds = peds
	city_sounds.guests = guests
	add_child(city_sounds)
	traffic.target_count = int(args.get("cars", traffic.target_count))
	peds.target_count = int(args.get("peds", peds.target_count))

	# Player on the sunny sidewalk, facing the crossing, their car at the curb beside them.
	var spawn := SPAWN_BLOCK
	if args.has("at"):
		var at := String(args["at"]).split_floats(",")
		spawn = City.block_of(Vector3(at[0], 0.0, at[1])).clampi(-City.half_blocks, City.half_blocks - 1)
	var x0 := spawn.x * City.BLOCK
	var z0 := spawn.y * City.BLOCK
	player = Player.new()
	player.name = "Player"
	add_child(player)
	city_sounds.player = player
	var stand := Vector3(x0 + 24.0, City.CURB_H, z0 - City.ROAD_HALF - 2.2)
	var ahead := Vector3.LEFT
	var park := Vector3(x0 + 20.0, 0.62, z0 - City.lane_offset(1))
	if City.paris != null:
		stand = ParisMap.START
		if args.has("at"):
			var at := String(args["at"]).split_floats(",")
			stand = Vector3(at[0], 0.0, at[1])
		stand.y = City.ground_height(stand.x, stand.z)
		if args.has("at") or demo:
			var lane := City.nearest_lane(stand)
			park = lane["pos"] + Vector3.UP * 0.65
			ahead = lane["dir"]
		else:
			park = ParisMap.START_CAR
			park.y = City.ground_height(park.x, park.z) + 0.65
	player.teleport(stand)
	var kind := String(args.get("car", "fiesta"))
	if kind not in VehicleFactory.KINDS:
		kind = "fiesta"
	var car := VehicleFactory.create(kind, VehicleFactory.starter_color(kind, args.get("paint", "")))
	add_child(car)
	car.place(park, ahead)
	traffic.keep_vehicle(car)
	last_vehicle = car
	rig.follow(player, false)
	rig.yaw = 1.35
	if City.paris != null and not args.has("at"):
		rig.yaw = atan2(stand.x - ParisMap.START_VIEW.x, stand.z - ParisMap.START_VIEW.z)

	_set_focus(player.global_position)
	chunks.load_now()
	if around != null:
		around.finish(city_light)
		rig.camera.far = ParisAround.FAR
	traffic.prefill()
	peds.prefill()
	tod.hour = float(args.get("hour", 14.9))      # by default, the sun stands where it does in the photographed sky
	tod.apply()
	city_light.refresh()
	if guests != null:
		guests.hour = tod.hour
		guests.look_around(100000)

	hud = Hud.new()
	add_child(hud)
	hud.set_help_text(_help_text())
	gps = GpsRouter.new()
	if City.paris != null:
		_arrondissement = ParisDistricts.at(player.global_position)
		if _arrondissement > 0:
			_arr_last_shown[_arrondissement] = 0.0
	pause_menu = PauseMenu.new()
	pause_menu.name = "PauseMenu"
	pause_menu.hud = hud
	add_child(pause_menu)

	if args.get("cam", "") == "aerial":
		rig.distance_override = 260.0
		rig.pitch = -0.75
	if demo:
		_enter_vehicle(car)
		if City.paris != null:
			(traffic as ParisTraffic).chauffeur_here(car)
		else:
			traffic.chauffeur(car, spawn + Vector2i(1, 0), Vector2i(-1, 0), 1)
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
	if args.has("gps"):
		_apply_gps_arg(String(args["gps"]))


func _exit_tree() -> void:
	if gps != null:
		gps.close()
	if City.paris != null:
		City.paris.close()
		City.paris = null
		ParisMap.unpublish()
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
		"%s  horn      %s  flip your car      %s  +1 hour" % [k.call("horn"), k.call("reset_vehicle"), k.call("time_forward")],
		"Mouse  look      %s  view from behind the car" % k.call("center_camera"),
		"%s  map / GPS      Esc  pause / settings / quit" % k.call("toggle_map"),
		"F1  this help      F3  stats      F11  fullscreen",
	])


# --- World -------------------------------------------------------------------

func _build_environment() -> void:
	var env := Environment.new()
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)

	var sun := DirectionalLight3D.new()
	sun.name = "Sun"
	add_child(sun)
	Look.light(env, sun)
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
	add_child(tod)


## The sea and the road surface: two planes that follow the player. Everything
## else belongs to the chunks.
func _build_static_world() -> void:
	_sea = _follow_plane("Sea", Look.sea_material())
	_ground = _follow_plane("Roads", Look.street_material())


func _follow_plane(plane_name: String, material: Material) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = plane_name
	var plane := PlaneMesh.new()
	plane.size = Vector2.ONE
	mi.mesh = plane
	mi.material_override = material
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
	city_light.focus = p
	lamps.focus = p
	if signals != null:
		signals.focus = p
		guests.focus = p
		guests.hour = tod.hour
	if around != null:
		around.focus = p
	if City.paris != null:
		City.paris.follow(p)
	var at := Vector2(p.x, p.z).snapped(Vector2(City.BLOCK, City.BLOCK))
	if at == _planes_at:
		return
	_planes_at = at
	if City.paris != null:
		_ground.visible = false
		_cover(_sea, Rect2(at, Vector2.ZERO).grow(3000.0), ParisMap.RIVER)
		return
	# The road plane stops at the coast, so its shader does not need to discard pixels.
	var land := Rect2(-City.coast, -City.coast, City.coast * 2.0, City.coast * 2.0)
	var view := Rect2(at, Vector2.ZERO).grow(rig.camera.far)
	_cover(_ground, land.intersection(view.grow(-1000.0)), 0.0)
	_cover(_sea, Rect2(at, Vector2.ZERO).grow(7000.0), SEA_LEVEL)
	_sea.visible = not land.encloses(view)


# --- Loop --------------------------------------------------------------------

func _physics_process(_delta: float) -> void:
	if signals != null:
		signals.clock = traffic.time
	if vehicle != null and not demo:
		vehicle.throttle = Input.get_action_strength("accelerate")
		vehicle.brake_input = Input.get_action_strength("brake")
		vehicle.steer_input = Input.get_axis("steer_left", "steer_right")
		vehicle.handbrake = Input.is_action_pressed("handbrake")
	sounds.horn = vehicle != null and Input.is_action_pressed("horn")
	sounds.ear_velocity = vehicle.linear_velocity if vehicle != null else player.velocity
	city_sounds.ear_velocity = sounds.ear_velocity
	if player.is_inside_tree():
		player.camera_yaw = rig.yaw
		player.set_physics_process(not chunks.is_coming_at(player.global_position))      # else they would fall


func _process(delta: float) -> void:
	var focus := vehicle.global_position if vehicle != null else player.global_position
	_set_focus(focus)
	city_sounds.hour = tod.hour
	_check_falls()
	_update_headlights()
	_update_arrondissement(delta)
	_update_gps(delta)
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
		city_light.refresh()
	elif event.is_action_pressed("toggle_help"):
		hud.toggle_help()
	elif event.is_action_pressed("toggle_stats"):
		hud.show_stats = not hud.show_stats
	elif event.is_action_pressed("toggle_fullscreen"):
		PauseMenu.toggle_fullscreen()
	elif event.is_action_pressed("pause"):
		pause_menu.open()
	elif event.is_action_pressed("toggle_map"):
		_update_hud()     # Even if the player just got into a car this frame.
		pause_menu.open(true)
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
	if City.paris != null:
		var parked := (traffic as ParisTraffic).parking.nearest(at, best_d)
		best = parked if parked != null else best
	return best


func _enter_vehicle(v: Vehicle) -> void:
	var was_running := v.controller != null or demo
	if v.controller != null and not demo:
		city_sounds.robbed(player.global_position)
	traffic.evict_driver(v)   # carjacked
	traffic.keep_vehicle(v)
	v.reset_inputs()
	v.animate_wheels = true
	v.occupied = true
	v.refresh_lights()
	if last_vehicle != null and last_vehicle != v and is_instance_valid(last_vehicle):
		traffic.unkeep_vehicle(last_vehicle)
	vehicle = v
	last_vehicle = v
	v.brake_reverses = true
	if v.is_flipped():
		v.reset_upright()
	remove_child(player)
	sounds.enter(v, was_running)
	peds.player_vehicle = v
	rig.follow(v, true)
	if hud != null:
		hud.show_vehicle(VehicleFactory.display_name(v.preset))


func _exit_vehicle() -> void:
	var v := vehicle
	var space := get_world_3d().direct_space_state
	var spot := Vector3.ZERO
	var on_roof := false
	for side in [-1.0, 1.0, 0.0]:
		if side == 0.0:
			# Roof fallback: place feet directly on top of the cabin so the player never drops through the roof.
			var roof_top := v.global_transform * Vector3(0.0, v.half_extents.y * 2.0 + 0.5, 0.0)
			var roof_ray := PhysicsRayQueryParameters3D.create(roof_top, v.global_position, Layers.VEHICLES)
			var roof_hit := space.intersect_ray(roof_ray)
			spot = (roof_hit["position"] as Vector3) if not roof_hit.is_empty() else (v.global_position + Vector3.UP * (v.half_extents.y + 0.35))
			on_roof = true
			break
		var local := Vector3(side * (v.half_extents.x + 0.85), 0.0, -1.2 if v.preset == "j7" else -0.3)
		spot = v.global_transform * local
		var gy := City.ground_height(spot.x, spot.z)
		if absf(v.global_position.y - gy) < 1.6:
			spot.y = gy
		else:
			spot.y = maxf(v.global_position.y - v.ride_height, gy)
		var q := PhysicsShapeQueryParameters3D.new()
		var cap := CapsuleShape3D.new()
		cap.radius = 0.34
		cap.height = 1.4
		q.shape = cap
		# Center at +1.05 m (bottom at +0.35 m) so curbs and uneven tarmac do not falsely block a door exit.
		q.transform = Transform3D(Basis(), spot + Vector3.UP * 1.05)
		q.collision_mask = Layers.WORLD | Layers.VEHICLES
		if space.intersect_shape(q, 1).is_empty():
			break
	add_child(player)
	player.teleport(spot)
	player.set_heading(v.heading())
	player.ignore_vehicle(v, 0.75)
	var hv := Vector3(v.linear_velocity.x, 0.0, v.linear_velocity.z)
	var speed := hv.length()
	if speed > 15.0:
		# Extreme-speed bailout (> 54 km/h): tumble and fall.
		player.velocity = hv * 0.55 + Vector3.UP * 1.4
		player.stun = 1.4
		player.grounded = false
	elif speed > 3.0:
		# Moderate rolling exit: step out with brief momentum and brace to an abrupt stop on foot.
		var carry := hv.normalized() * clampf(speed * 0.42, 1.4, 5.2)
		player.velocity = carry
		player.stumble(hv.normalized(), clampf(speed / 13.0, 0.4, 1.15), clampf(0.22 + speed * 0.015, 0.25, 0.42))
	elif on_roof:
		player.velocity = Vector3.ZERO
	v.reset_inputs(true)
	v.occupied = false
	v.refresh_lights()
	sounds.leave(v)
	vehicle = null
	peds.player_vehicle = null
	rig.follow(player, false)
	if hud != null:
		hud.clear_vehicle()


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
		for side in 2:
			var l := SpotLight3D.new()
			l.light_color = Color(1.0, 0.95, 0.85)
			l.light_energy = 4.0
			l.spot_range = 45.0
			l.spot_angle = 32.0
			l.spot_attenuation = 0.8
			l.rotation_degrees.x = -6.0
			_headlights.add_child(l)
		vehicle.add_child(_headlights)
	_headlights.visible = want
	if want and _headlights.get_parent() != vehicle:
		_headlights.reparent(vehicle, false)
	if want:
		_headlights.position.z = -vehicle.half_extents.z + float(VehicleFactory.preset_of(vehicle.preset).get("body_z", 0.0)) - 0.05
		_headlights.position.y = 0.34 if vehicle.preset == "j7" else 0.0
		var apart: float = VehicleFactory.preset_of(vehicle.preset)["lamps"]
		(_headlights.get_child(0) as Node3D).position.x = -apart
		(_headlights.get_child(1) as Node3D).position.x = apart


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
	if City.paris != null:
		var street := City.paris.street_name(target.global_position)
		var arr_tag := ParisDistricts.ordinal(_arrondissement)
		if not street.is_empty() and not arr_tag.is_empty():
			hud.place_label.text = "%s · %s" % [street, arr_tag]
		elif not street.is_empty():
			hud.place_label.text = street
		elif not arr_tag.is_empty():
			hud.place_label.text = ParisDistricts.title(_arrondissement)
		else:
			hud.place_label.text = ""
	var f := -target.global_transform.basis.z if vehicle != null else -player.visual.global_transform.basis.z
	mm.heading_yaw = atan2(-f.x, -f.z)
	mm.driving = vehicle != null
	mm.traffic = traffic.drivers
	mm.marked = last_vehicle if last_vehicle != vehicle else null
	mm.gps = gps
	mm.refresh()
	hud.update_gps(gps)
	if hud.show_stats:
		hud.stats_label.text = "%d fps   %d draw calls   chunks %d (+%d queued)   cars %d (%d physics)   peds %d\npos %.0f, %.0f   zone %s" % [
			Engine.get_frames_per_second(),
			Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
			chunks.chunks.size(), chunks.pending(), traffic.drivers.size(), traffic.cars.size(), peds.alive,
			target.global_position.x, target.global_position.z,
			_zone_name(City.block_zone(City.block_of(target.global_position))) if City.paris == null else "Paris",
		]


func _update_gps(delta: float) -> void:
	if gps == null or not gps.active:
		return
	var target: Node3D = vehicle if vehicle != null else player
	var f := -target.global_transform.basis.z if vehicle != null else -player.visual.global_transform.basis.z
	var arrived := gps.update(target.global_position, Vector2(f.x, f.z), vehicle != null, delta)
	if not arrived.is_empty():
		hud.show_gps_arrived(arrived)


func _apply_gps_arg(spec: String) -> void:
	var target: Node3D = vehicle if vehicle != null else player
	var f := -target.global_transform.basis.z if vehicle != null else -player.visual.global_transform.basis.z
	var dest := Vector2.ZERO
	var label := ""
	if City.paris != null:
		var places := CityMap.PLACES.merged(CityMap.LOCAL_PLACES)
		for pname: String in places:
			if pname.to_lower() == spec.to_lower():
				dest = places[pname]
				label = pname
				break
	if label.is_empty():
		var parts := spec.split_floats(",")
		if parts.size() < 2:
			return
		dest = Vector2(parts[0], parts[1])
	gps.set_destination(target.global_position, Vector2(f.x, f.z), dest, label, vehicle != null)


func _update_arrondissement(delta: float) -> void:
	if City.paris == null:
		return
	var target: Node3D = vehicle if vehicle != null else player
	var arr := ParisDistricts.at(target.global_position)
	if arr == 0 or arr == _arrondissement:
		_pending_arr = 0
		_pending_arr_time = 0.0
		return
	if arr != _pending_arr:
		_pending_arr = arr
		_pending_arr_time = 0.0
		return
	_pending_arr_time += delta
	if _pending_arr_time < 0.45:
		return
	_arrondissement = arr
	_pending_arr = 0
	_pending_arr_time = 0.0
	var last: float = _arr_last_shown.get(arr, -1e9)
	if _elapsed - last >= 15.0:
		_arr_last_shown[arr] = _elapsed
		hud.show_district(ParisDistricts.title(arr), ParisDistricts.subtitle(arr))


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
