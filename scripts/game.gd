extends Node3D
## Game root: builds the world, spawns the player and switches between walking
## and driving.
##
## Command-line options (after `--`):
##   --car=gs        choose a VehicleFactory kind (default: a random car, see CarDistribution.pick_starter)
##   --paint=RRGGBB  choose a listed paint for the car of --car (hex or name)
##   --demo          the AI drives your car (attract mode)
##   --hour=21       start at that time of day (default 6, at sunrise)
##   --cam=aerial    high camera, for screenshots
##   --yaw=90        initial camera direction, in degrees
##   --city=invented our own city instead of Paris
##   --map-km=16     size of that city (default 4)
##   --at=X,Z        start near that position, in meters
##   --gps=X,Z       start with a GPS route to that position, or to a place or street of Paris (--gps="rue de rivoli")
##   --cars=N --peds=N   size of the traffic and of the crowd
##   --perf          print frame-time stats every few seconds (see also tests/bench.gd)
##   --novsync       uncapped frame rate (to measure performance)
##   --shots=DIR --shot-times=2,6,12   save screenshots at those seconds, then quit
##   --facts         with the strip of facts below them that F12 adds (see DebugShot)
##   --view=X,Y,Z,YAW,PITCH,FOV   the camera stays there. F12 writes this down, so that one gets the same view again...
##   --drive=X,Y,Z,YAW   ...with the player at the wheel of the car of --car, which stands there

const SPAWN_BLOCK := Vector2i(2, -3)    ## Midtown, close to a park.
const ENTER_RANGE := 2.6
const START_HOUR := 6.0                 ## The sun is just coming up.
const SEA_LEVEL := -1.2
const LIFE_BELOW := 60.0                ## From higher up, the streets below are as busy as from here (m).
const BEAM := 1.6                       ## How bright the headlamps are on what has a light of its own, in the tunnels of the métro.
const HINT_TIME := 8.0                  ## How long the keys for flying are shown (s).
const LAMPS := ["Phares automatiques", "Phares allumés", "Phares éteints"]      ## Vehicle.Lamps
const LEVER := 5.0                      ## In the air, a key that is held moves the speed by so many notches per second.
const HEADLIGHTS := Color(1.0, 0.85, 0.42)   ## Yellow, as in all of France until 1993 (YELLOW in car.gdshaderinc).

var chunks: ChunkManager
var traffic: TrafficManager
var peds: PedestrianManager
var guests: CafeGuests                 ## Only in Paris.
var zoo: ZooAnimals                    ## The same.
var trains: Trains                     ## The same.
var ride: TrainRide                    ## The same: gets the player into them and out.
var railway: Railway                   ## The same: the main lines.
var passengers: Passengers             ## The same: everybody else who takes them.
var player: Player
var rig: CameraRig
var hud: Hud
var pause_menu: PauseMenu
var command_line: CommandLine
var debug_shot: DebugShot
var ticket: MetroTicket           ## Over everything while the city loads.
var tod: TimeOfDay
var city_light: CityLight
var lamps: StreetLamps
var signals: ParisSignals          ## Only in Paris.
var booths: PhoneBooths
var around: ParisAround            ## Only in Paris.
var holodeck: Holodeck             ## The same.
var sounds: CarSounds
var city_sounds: CitySounds
var gps: GpsRouter
var rendezvous: RendezVous         ## Only in Paris, and not in demo mode.
var vehicle: Vehicle = null        ## The vehicle the player is driving.
var last_vehicle: Vehicle = null
var demo := false
var boarding: Boarding         ## Gets the player into cars and out of them.
var at_once := false           ## Without the way to the door and the animation (demo, some tests).
var args := {}
var _ground: MeshInstance3D
var _sea: MeshInstance3D
var _river: Array[MeshInstance3D] = []           # in Paris: one for each place of ParisMap.RIVER
var _headlights: Node3D
var _planes_at := Vector2(INF, INF)
var _perf_timer := 0.0
var _perf_frames := 0
var _perf_worst := 0.0
var _elapsed := 0.0
var _flying_since := 0.0               ## _elapsed when the car took off.
var _on_dial: Vehicle = null            ## The car whose scale the speedometer has.
var _dial_flies := false               ## Whether it is the one for the air.
var _jumping := false                  ## The city around the player is being replaced.
var _shot_times: Array[float] = []
var _arrondissement := 0               ## Current Paris arrondissement (1..20), 0 if unset / outside.
var _pending_arr := 0                  ## Candidate arrondissement during border hysteresis.
var _pending_arr_time := 0.0
var _arr_last_shown := {}              ## arrondissement -> _elapsed when last announced (anti-spam along borders).
var _arr_at := Vector3(INF, 0.0, 0.0)
var _arr_cached := 0
var _place_at := Vector3(INF, 0.0, 0.0)
var _place_arr := -1
var _station := ""                     ## Whose name is there instead of a street's, below the ground.
var _near_veh_t := -1.0
var _near_veh_ok := false


func _ready() -> void:
	args.merge(_parse_args(), true)
	ticket = MetroTicket.new()
	ticket.name = "Ticket"
	add_child(ticket)
	if get_tree().current_scene == self:      # not for the tests and tools, which make a game of their own and look at it at once
		ticket.take(true)
	demo = demo or args.has("demo")
	if args.has("view") and not args.has("at"):
		var eye := String(args["view"]).split_floats(",")
		args["at"] = "%f,%f" % [eye[0], eye[2]]
	if args.has("map-km"):
		City.configure(clampi(roundi(float(args["map-km"]) * 1000.0 / City.BLOCK / 2.0), 10, 100))
	var paris_start := ParisMap.START
	if args.has("at"):
		var at_arg := String(args["at"]).split_floats(",")
		paris_start = Vector3(at_arg[0], 0.0, at_arg[1])
	if args.get("city", "paris") == "paris":
		ticket.next(0.08)
		City.paris = ParisMap.open()
		City.paris.publish(paris_start)
	if ticket.shown:
		_stamp_ticket(float(args.get("hour", START_HOUR)), paris_start)
	Settings.load_saved()
	ticket.next(0.19)      # how long each step takes was measured: the stripe fills evenly
	Look.prepare(self)
	ticket.next(0.22)
	_build_environment()
	_build_static_world()

	chunks = ChunkManager.new()
	chunks.name = "Chunks"
	add_child(chunks)
	if City.paris != null:
		around = ParisAround.new()
		around.name = "Around"
		add_child(around)
		ticket.next(0.66)
		around.start(paris_start)
		chunks.around = around
		holodeck = Holodeck.new()
		holodeck.name = "Holodeck"
		holodeck.around = around
		add_child(holodeck)
		holodeck.prepare(City.paris.edge)
		chunks.holodeck = holodeck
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
	ticket.next(0.83)
	add_child(traffic)
	ticket.next(0.89)
	if City.paris != null:
		signals = ParisSignals.new()
		signals.name = "Signals"
		add_child(signals)
		booths = PhoneBooths.new()
		booths.name = "PhoneBooths"
		booths.traffic = traffic
		add_child(booths)
	peds = PedestrianManager.new() if City.paris == null else ParisPeds.new()
	peds.name = "Pedestrians"
	add_child(peds)
	ticket.next(0.91)
	if City.paris != null:
		guests = CafeGuests.new()
		guests.name = "CafeGuests"
		add_child(guests)
		zoo = ZooAnimals.new()
		zoo.name = "ZooAnimals"
		add_child(zoo)
		trains = Trains.new()
		trains.name = "Trains"
		add_child(trains)
		if not City.paris.railway.is_empty():
			railway = Railway.new()
			railway.name = "Railway"
			add_child(railway)
	rig = CameraRig.new()
	rig.name = "CameraRig"
	add_child(rig)
	traffic.camera = rig.camera
	traffic.peds = peds
	peds.camera = rig.camera
	if zoo != null:
		zoo.camera = rig.camera
	peds.traffic = traffic
	ticket.next(0.955)
	sounds = CarSounds.new()
	sounds.name = "CarSounds"
	sounds.traffic = traffic
	sounds.camera = rig.camera
	add_child(sounds)
	if booths != null:
		booths.sounds = sounds
	if railway != null:
		railway.sounds.open(rig.camera)
	if trains != null:
		trains.sounds.open(rig.camera)
		ride = TrainRide.new()
		ride.name = "TrainRide"
		ride.game = self
		ride.trains = trains
		ride.rig = rig
		add_child(ride)
		rig.beside = ride
		passengers = Passengers.new(trains, peds, guests)
		passengers.ride = ride
		passengers.camera = rig.camera
		ride.passengers = passengers
		add_child(passengers)
		var solid := TrainBodies.new()
		solid.name = "TrainBodies"
		solid.game = self
		solid.trains = trains
		add_child(solid)
		ride.bodies = solid
	city_sounds = CitySounds.new()
	city_sounds.name = "CitySounds"
	city_sounds.camera = rig.camera
	city_sounds.traffic = traffic
	city_sounds.peds = peds
	city_sounds.guests = guests
	city_sounds.passengers = passengers
	add_child(city_sounds)
	traffic.target_count = int(args.get("cars", traffic.target_count))
	peds.target_count = int(args.get("peds", peds.target_count))

	# Player on the sunny sidewalk, facing the crossing, their car at the curb beside them.
	ticket.next(0.96)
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
	if ride != null:
		ride.player = player
		passengers.player = player
	if railway != null:
		railway.player = player
		(peds as ParisPeds).railway = railway
	boarding = Boarding.new()
	boarding.name = "Boarding"
	boarding.game = self
	add_child(boarding)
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
	var kind := String(args.get("car", ""))
	var paint: Color
	if kind in VehicleFactory.KINDS:
		paint = VehicleFactory.starter_color(kind, args.get("paint", ""))
	else:
		var rng := RandomNumberGenerator.new()
		rng.randomize()
		kind = CarDistribution.pick_starter(rng, park)
		paint = VehicleFactory.random_color(kind, rng)
	var car := VehicleFactory.create(kind, paint)
	add_child(car)
	car.place(park, ahead)
	traffic.keep_vehicle(car)
	last_vehicle = car
	_warm_up_doors(car)
	rig.follow(player, false)
	rig.yaw = 1.35
	if City.paris != null and not args.has("at"):
		rig.yaw = atan2(stand.x - ParisMap.START_VIEW.x, stand.z - ParisMap.START_VIEW.z)

	_set_focus(player.global_position)
	ticket.next(0.995)
	chunks.load_now()
	ticket.next(1.0)
	if railway != null:
		railway.arrive()
	if around != null:
		around.finish(city_light)
		rig.camera.far = ParisAround.FAR
	traffic.prefill()
	peds.prefill()
	tod.hour = float(args.get("hour", START_HOUR))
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
	pause_menu.city_map.teleport_chosen.connect(teleport)
	pause_menu.city_map.search_wanted.connect(func() -> void: command_line.open("gps", _here()))
	pause_menu.map_wanted.connect(_open_map)
	command_line = CommandLine.new()
	command_line.name = "CommandLine"
	command_line.chosen.connect(run_command)
	add_child(command_line)
	debug_shot = DebugShot.new()
	debug_shot.name = "DebugShot"
	debug_shot.game = self
	add_child(debug_shot)
	if City.paris != null and not demo:
		rendezvous = RendezVous.new()
		rendezvous.name = "RendezVous"
		rendezvous.game = self
		add_child(rendezvous)
		rendezvous.look_after_cars(true)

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
	if args.has("drive"):
		_enter_vehicle(car)
		put_car(car, args["drive"])
		rig.snap()
	if args.has("view"):
		rig.fix(args["view"])
	if args.has("gps"):
		_apply_gps_arg(String(args["gps"]))
	if ticket.shown:
		if args.has("shots"):
			ticket.put_away()
		elif await ticket.let_see(5):
			ticket.leave()


## Puts a car where another picture had it: "x,y,z,yaw", the angle in degrees, as SceneFacts writes it down.
func put_car(car: Vehicle, text: String) -> void:
	var to := text.split_floats(",")
	if to.size() == 4:
		car.place(Vector3(to[0], to[1], to[2]), Vector3.FORWARD.rotated(Vector3.UP, deg_to_rad(to[3])))


## The first open door of a game took 67 ms, because its shaders were compiled then. So the car has one from the start, shut, for a moment.
func _warm_up_doors(car: Vehicle) -> void:
	if not CarDoor.has_doors(car.preset):
		return
	var door := CarDoor.on(car, CarDoor.sides(car.preset)[0])
	await get_tree().create_timer(1.0).timeout
	if is_instance_valid(door) and boarding.vehicle != car:
		door.remove()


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
	var extras := []
	if Settings.flying:
		extras.append("%s  voler / retomber" % k.call("fly"))
		extras.append("En vol : %s / %s  piquer / cabrer      Molette, ou %s / %s  vitesse, jusqu’à l’arrêt" % [k.call("nose_down"), k.call("nose_up"), k.call("fly_faster"), k.call("fly_slower")])
	if Settings.teleporting:
		extras.append("%s, puis Maj + clic  se téléporter" % k.call("toggle_map"))
	if Settings.commands:
		extras.append("%s  annuaire : tapez un véhicule%s" % [k.call("command_line"), " ou une destination" if City.paris != null else ""])
	if Settings.debug_shots:
		extras.append("%s  capture d’écran avec les coordonnées, pour montrer un défaut" % k.call("debug_shot"))
	return "\n".join([
		"%s%s%s%s  marcher / conduire      Souris  regarder" % [k.call("move_forward"), k.call("move_left"), k.call("move_back"), k.call("move_right")],
		"%s  courir      %s  sauter / frein à main" % [k.call("sprint"), k.call("jump")],
		"%s  monter / descendre de voiture (de n’importe laquelle : approchez-vous)" % k.call("interact"),
		"%s  klaxon      %s  phares      %s  remettre la voiture sur ses roues      %s  +1 heure" % [k.call("horn"), k.call("lamps"), k.call("reset_vehicle"), k.call("time_forward")],
		"%s  distance de la caméra      %s  vue de derrière la voiture" % [k.call("camera_distance"), k.call("center_camera")],
		"Métro : %s  station suivante ou prochain train      %s  s’asseoir      %s  changer de vue" % [k.call("skip_ahead"), k.call("interact"), k.call("camera_distance")],
		"%s  plan / GPS      %s  pause / réglages / quitter" % [k.call("toggle_map"), k.call("pause")],
		"F1  cette aide      F3  statistiques      F11  plein écran",
	] + extras)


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
	if City.paris != null:
		for i in ParisMap.RIVER.size():
			_river.append(_follow_plane("River%d" % i, Look.sea_material()))
		return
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


## A unit plane that leaves `holes` open once _cover() has stretched it over `r`. Its parts share their corners, or one would see hairlines between them.
static func _with_holes(r: Rect2, holes: Array[Rect2]) -> ArrayMesh:
	var x := PackedFloat32Array([r.position.x, r.end.x])
	var z := PackedFloat32Array([r.position.y, r.end.y])
	for h in holes:
		var part := h.intersection(r)
		if part.has_area():
			x.append_array([part.position.x, part.end.x])
			z.append_array([part.position.y, part.end.y])
	x.sort()
	z.sort()
	var points := PackedVector3Array()
	var normals := PackedVector3Array()
	var corners := PackedInt32Array()
	var c := r.get_center()
	for pz in z:
		for px in x:
			points.append(Vector3((px - c.x) / r.size.x, 0.0, (pz - c.y) / r.size.y))
			normals.append(Vector3.UP)
	var n := x.size()
	for j in z.size() - 1:
		for i in n - 1:
			var middle := Vector2(x[i] + x[i + 1], z[j] + z[j + 1]) * 0.5
			if holes.any(func(h: Rect2) -> bool: return h.has_point(middle)):
				continue
			var a := j * n + i
			corners.append_array([a, a + 1, a + n + 1, a, a + n + 1, a + n])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_INDEX] = corners
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


func _set_focus(p: Vector3) -> void:
	# Far above the roofs nobody would be close enough to walk or drive around down there.
	var life := p
	if vehicle != null and vehicle.flight != null:
		life.y = minf(p.y, City.ground_height(p.x, p.z) + LIFE_BELOW)
	chunks.focus = p
	traffic.focus = life
	peds.focus = life
	city_light.focus = p
	lamps.focus = p
	if signals != null:
		signals.focus = life
		booths.focus = life
		booths.night = tod.night
		guests.focus = life
		guests.hour = tod.hour
		zoo.focus = p
		zoo.hour = tod.hour
		trains.focus = p
		trains.tunnel.on_foot = vehicle == null
		trains.tunnel.car = vehicle if vehicle != null and vehicle.flight == null else null
		if vehicle != null:
			vehicle.below = trains.tunnel.dark > 0.3
		sounds.in_tunnel(vehicle != null and trains.tunnel.dark > 0.02)
		lamps.visible = trains.tunnel.dark < 1.0
		trains.hour = tod.hour
		trains.set_night(tod.night)
		for water in _river:
			water.layers = 0 if trains.tunnel.dark >= 1.0 else 1      # the rails at Bercy lie lower than the Seine
	if railway != null:
		railway.focus = p
		railway.hour = tod.hour
		railway.minutes_per_second = tod.minutes_per_second
		railway.set_night(tod.night)
	if around != null:
		around.focus = p
		holodeck.focus = p
		holodeck.away = trains != null and trains.is_beyond()
	if City.paris != null:
		City.paris.follow(p)
	var at := Vector2(p.x, p.z).snapped(Vector2(City.BLOCK, City.BLOCK))
	if at == _planes_at:
		return
	_planes_at = at
	if City.paris != null:
		# As far as the camera sees: from high up, the river and the hollows far away would show the sky behind them.
		for i in _river.size():
			var there := Rect2(at, Vector2.ZERO).grow(ParisAround.FAR).intersection(ParisMap.RIVER[i][0])
			_river[i].visible = there.has_area()
			if there.has_area():
				_cover(_river[i], there, ParisMap.RIVER[i][1])
				var holes: Array[Rect2] = []
				for h in ParisMap.DRY:
					if there.intersects(h):
						holes.append(h)
				if holes.is_empty():
					if not (_river[i].mesh is PlaneMesh):
						var plane := PlaneMesh.new()
						plane.size = Vector2.ONE
						_river[i].mesh = plane
				else:
					_river[i].mesh = _with_holes(there, holes)
		return
	# The road plane stops at the coast, so its shader does not need to discard pixels.
	var land := Rect2(-City.coast, -City.coast, City.coast * 2.0, City.coast * 2.0)
	var view := Rect2(at, Vector2.ZERO).grow(rig.camera.far)
	_cover(_ground, land.intersection(view.grow(-1000.0)), 0.0)
	_cover(_sea, Rect2(at, Vector2.ZERO).grow(7000.0), SEA_LEVEL)
	_sea.visible = not land.encloses(view)


# --- Loop --------------------------------------------------------------------

func _physics_process(delta: float) -> void:
	if signals != null:
		signals.clock = traffic.time
	if vehicle != null and not demo:
		vehicle.throttle = Input.get_action_strength("accelerate")
		vehicle.brake_input = Input.get_action_strength("brake")
		vehicle.steer_input = Input.get_axis("steer_left", "steer_right")
		vehicle.handbrake = Input.is_action_pressed("handbrake") and vehicle.flight == null
		if not Settings.flying:
			vehicle.fly(false)
		if vehicle.flight != null:
			vehicle.throttle = 0.0
			vehicle.brake_input = 0.0
			vehicle.flight.elevator = Input.get_axis("nose_down", "nose_up")
			vehicle.flight.shift(Input.get_axis("fly_slower", "fly_faster") * LEVER * delta)
	if vehicle != null and VehicleFactory.preset_of(vehicle.preset).has("siren"):
		# The key switches the two-tone horn and the beacons on, and off again.
		if Input.is_action_just_pressed("horn"):
			vehicle.on_call = not vehicle.on_call
		sounds.horn = vehicle.on_call
	else:
		sounds.horn = vehicle != null and Input.is_action_pressed("horn")
	sounds.ear_velocity = vehicle.linear_velocity if vehicle != null else player.velocity
	city_sounds.ear_velocity = sounds.ear_velocity
	if trains != null:
		trains.sounds.ear_velocity = sounds.ear_velocity
	if railway != null:
		railway.sounds.ear_velocity = sounds.ear_velocity
	if player.is_inside_tree():
		player.camera_yaw = rig.yaw
		var busy := boarding.acting() or (rendezvous != null and rendezvous.acting()) or (ride != null and ride.aboard())
		player.set_physics_process(not busy and not chunks.is_coming_at(player.global_position))      # else they would fall


func _process(delta: float) -> void:
	var focus := vehicle.global_position if vehicle != null else player.global_position
	_set_focus(focus)
	city_sounds.hour = tod.hour
	_check_falls()
	_update_headlights()
	_update_arrondissement(delta)
	_update_gps(delta)
	_update_hud(delta)
	if args.has("perf"):
		_track_perf(delta)
	_elapsed += delta
	if not _shot_times.is_empty() and _elapsed >= _shot_times[0]:
		var path := "%s/shot_%05.1f.png" % [args["shots"], _shot_times[0]]
		_shot_times.pop_front()
		var last := _shot_times.is_empty()
		if args.has("facts"):
			await debug_shot.take(path)
		else:
			get_viewport().get_texture().get_image().save_png(path)
			print("saved ", path)
		if last:
			while debug_shot.busy > 0:
				await get_tree().process_frame
			get_tree().quit()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("interact"):
		if ride != null and ride.use():
			pass
		elif rendezvous == null or not (rendezvous.acting() or rendezvous.take_in_arms()):
			_toggle_vehicle()
	elif event.is_action_pressed("reset_vehicle") and vehicle != null:
		var at := vehicle.global_position
		if vehicle.flight != null or at.y > City.ground_height(at.x, at.z) + 4.0:
			_back_to_street(vehicle)      # from the air or a roof: below it may be a house
		else:
			vehicle.reset_upright()
	elif event.is_action_pressed("lamps") and vehicle != null and not demo:
		vehicle.turn_lamp_switch()
		hud.tell(LAMPS[vehicle.lamp_switch])
	elif event.is_action_pressed("fly"):
		_toggle_flight()
	elif event.is_action_pressed("skip_ahead"):
		skip_ahead()
	elif event.is_action_pressed("time_forward"):
		tod.hour = fposmod(tod.hour + 1.0, 24.0)
		tod.apply()
		city_light.refresh()
	elif event.is_action_pressed("toggle_help"):
		hud.set_help_text(_help_text())      # the settings may have changed
		hud.toggle_help()
	elif event.is_action_pressed("toggle_stats"):
		hud.show_stats = not hud.show_stats
	elif event.is_action_pressed("toggle_fullscreen"):
		PauseMenu.toggle_fullscreen()
	elif event.is_action_pressed("pause"):
		pause_menu.open()
	elif event.is_action_pressed("command_line"):
		if Settings.commands and not demo:
			command_line.open("", _here())
			get_viewport().set_input_as_handled()
	elif event.is_action_pressed("toggle_map"):
		_open_map()
	elif event is InputEventMouseButton and (event as InputEventMouseButton).pressed:
		var button := event as InputEventMouseButton
		var up := int(button.button_index == MOUSE_BUTTON_WHEEL_UP) - int(button.button_index == MOUSE_BUTTON_WHEEL_DOWN)
		if up == 0:
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		elif vehicle != null and vehicle.flight != null:
			vehicle.flight.shift(up * (button.factor if button.factor > 0.0 else 1.0))


func _open_map() -> void:
	_update_hud()     # Even if the player just got into a car this frame.
	pause_menu.city_map.teleports = Settings.teleporting and not demo
	pause_menu.open(true)


func _toggle_vehicle() -> void:
	var by_door := not at_once and not demo
	if boarding.acting():
		return
	if boarding.busy():
		boarding.cancel()
	elif vehicle != null:
		if not (by_door and boarding.leave(vehicle)):
			_exit_vehicle()
	else:
		var v := nearest_vehicle(ENTER_RANGE)
		if v != null and not (by_door and boarding.begin(v)):
			_enter_vehicle(v)


func nearest_vehicle(max_dist: float) -> Vehicle:
	var best: Vehicle = null
	var best_d := max_dist
	var at := player.global_position + Vector3.UP * 0.9
	for v in traffic.cars:
		if v.stored or v.global_position.distance_squared_to(at) > 100.0:
			continue
		var d := v.distance_to_body(at)
		if d < best_d:
			best = v
			best_d = d
	if City.paris != null:
		var parked := (traffic as ParisTraffic).parking.nearest(at, best_d)
		best = parked if parked != null else best
	return best


## The player is at the wheel of `v` at once. Boarding goes there by the door.
func _enter_vehicle(v: Vehicle) -> void:
	var was_running := v.controller != null or demo
	if v.controller != null and not demo:
		city_sounds.robbed(player.global_position)
	traffic.evict_driver(v)   # carjacked
	traffic.keep_vehicle(v)
	_take_wheel(v, was_running)


## From here on the player drives.
func _take_wheel(v: Vehicle, was_running: bool, by_door := false) -> void:
	v.reset_inputs()
	v.process_mode = Node.PROCESS_MODE_INHERIT      # at the start of the demo it may have stood far away, asleep
	v.animate_wheels = true
	v.occupied = true
	v.seat(Wardrobe.PLAYER)
	v.collision_mask &= ~Layers.EDGE
	v.refresh_lights()
	if last_vehicle != null and last_vehicle != v and is_instance_valid(last_vehicle):
		traffic.unkeep_vehicle(last_vehicle)
	vehicle = v
	last_vehicle = v
	v.brake_reverses = true
	if v.is_flipped():
		v.reset_upright()
	remove_child(player)
	sounds.enter(v, was_running, not by_door)
	peds.player_vehicle = v
	traffic.player_vehicle = v
	rig.follow(v, true, by_door)
	if hud != null:
		hud.show_vehicle(VehicleFactory.display_name(v.preset))


## The player stands beside the car at once, or falls down there. Boarding leaves it by the door.
func _exit_vehicle() -> void:
	var v := vehicle
	var space := get_world_3d().direct_space_state
	var spot := Vector3.ZERO
	var on_roof := false
	var door: Vector2 = VehicleFactory.preset_of(v.preset).get("door_at", Vector2(-1.0, -0.3))      # which side first, and where along the car
	for side: float in [door.x, -door.x, 0.0]:
		if side == 0.0:
			# Roof fallback: place feet directly on top of the cabin so the player never drops through the roof.
			var roof_top := v.global_transform * Vector3(0.0, v.half_extents.y * 2.0 + 0.5, 0.0)
			var roof_ray := PhysicsRayQueryParameters3D.create(roof_top, v.global_position, Layers.VEHICLES)
			var roof_hit := space.intersect_ray(roof_ray)
			spot = (roof_hit["position"] as Vector3) if not roof_hit.is_empty() else (v.global_position + Vector3.UP * (v.half_extents.y + 0.35))
			on_roof = true
			break
		var local := Vector3(side * (v.half_extents.x + 0.85), 0.0, door.y)
		spot = v.global_transform * local
		var gy := City.ground_height(spot.x, spot.z)
		# On a bridge or in a tunnel the ground is another street.
		spot.y = gy if absf(v.global_position.y - gy) < 1.6 else v.global_position.y - v.ride_height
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
	_leave_wheel(v)


## From here on nobody drives `v`. The player is back in the tree already.
func _leave_wheel(v: Vehicle, by_door := false) -> void:
	v.reset_inputs(true)
	v.occupied = false
	v.seat(v.driver_look)
	v.collision_mask |= Layers.EDGE
	v.refresh_lights()
	sounds.leave(v, not by_door)
	vehicle = null
	_near_veh_t = -1.0
	peds.player_vehicle = null
	traffic.player_vehicle = null
	rig.follow(player, false, by_door)
	if hud != null:
		hud.clear_vehicle()


## The car takes off, or is dropped where it is.
func _toggle_flight() -> void:
	if vehicle == null or demo or not Settings.flying or trains != null and trains.tunnel.inside and vehicle.flight == null:
		return
	boarding.finish_now()
	vehicle.fly(vehicle.flight == null)
	_flying_since = _elapsed


## Puts the player near world (x, z) at once, with the car they drive: on a sidewalk, or on a lane.
## The city there has to be loaded first. Meanwhile one looks at a métro ticket.
func teleport(at: Vector2) -> void:
	if demo or _jumping:
		return
	boarding.finish_now()
	if rendezvous != null:
		rendezvous.finish_now()
	if ride != null:
		ride.finish_now()
	pause_menu.close()
	var to := Vector3(at.x, City.ground_height(at.x, at.y), at.y)
	var lane := City.nearest_lane(to)
	to = lane["pos"] if vehicle != null else City.nearest_sidewalk(to)
	ticket.take()
	_stamp_ticket(tod.hour, to, at)
	await _jump(to, func() -> void:
		if vehicle != null:
			vehicle.place(to + Vector3.UP * (vehicle.ride_height + 0.1), lane["dir"])
		else:
			player.teleport(to))


## Loads the city around `to` behind the ticket, and calls `arrive` once it is there.
func _jump(to: Vector3, arrive: Callable) -> void:
	_jumping = true
	get_tree().paused = true
	ticket.next(0.05)
	traffic.clear()
	peds.clear()
	if vehicle != null:
		vehicle.fly(false)
	_set_focus(to)
	ticket.next(0.75)
	chunks.load_now()
	ticket.next(0.95)
	if City.paris != null:
		City.paris.sync_street(to)
	if around != null:
		around.sync_now(to)
	if railway != null:
		railway.arrive()
	arrive.call()
	ticket.next(1.0)
	if rendezvous != null:
		rendezvous.look_after_cars(true)
	traffic.prefill()
	peds.prefill()
	city_light.refresh()
	if guests != null:
		guests.look_around(100000)
		_pending_arr = ParisDistricts.at(to)      # say so at once
		_pending_arr_time = 1.0
	if passengers != null:
		passengers.settle()
	if not await ticket.let_see(0):
		return
	get_tree().paused = false
	for i in 3:
		await get_tree().physics_frame      # until the camera sees the player there
		if not is_inside_tree():
			return
	rig.snap()
	ticket.leave()
	_jumping = false


## What the keys do for whoever waits for a train.
func _hint() -> String:
	var out := ride.hint() if ride != null else ""
	return railway.hint() if out.is_empty() and railway != null else out


## In a train: on to the next station where one can get off. On a platform: until the next train comes in.
func skip_ahead() -> void:
	if ride == null or demo or _jumping:
		return
	if ride.aboard():
		var next := ride.next_stop()
		var line := ride.train.line
		var station: int = next["station"]
		ticket.take()
		_stamp_ticket(tod.hour, line.at(line.station_at[station], 0.0), Vector2.INF, line.stations[station])
		var wait: float = next["wait"] - 4.0      # it still rolls
		await _jump(line.at(line.where(next["ride"], next["at"] - 4.0), line.track(next["direction"])), func() -> void:
			trains.skip(wait)
			ride.catch_up()
			passengers.skipped())
	elif ride.platform.x >= 0:
		var next := trains.next_at(ride.platform_line, ride.platform.x, ride.platform.y)
		if next[0] == null or next[1] < 8.0:
			return
		_jumping = true
		ticket.take()
		_stamp_ticket(tod.hour, player.global_position, Vector2.INF, ride.platform_line.stations[ride.platform.x])
		ticket.next(1.0)
		trains.skip(next[1] - 6.0)
		passengers.skipped()
		if not await ticket.let_see(0):
			return
		ticket.leave()
		_jumping = false
	elif railway != null and not railway.hint().is_empty() and railway.can_skip():
		_jumping = true
		ticket.take()
		_stamp_ticket(tod.hour, player.global_position, Vector2.INF, "Gare de Lyon")
		ticket.next(1.0)
		railway.skip_ahead()
		if not await ticket.let_see(0):
			return
		ticket.leave()
		_jumping = false


## Time, destination, and where that is. `chosen`: the place on the map, if it is a jump.
func _stamp_ticket(hour: float, to: Vector3, chosen := Vector2.INF, title := "") -> void:
	var place := title
	var where := PackedStringArray()
	if City.paris != null:
		var number := ParisDistricts.at(to)
		var near := 80.0 if chosen != Vector2.INF else 150.0
		for places: Dictionary in ([CityMap.PLACES, CityMap.LOCAL_PLACES] if title.is_empty() else []):
			for one: String in places:
				var off := (chosen if chosen != Vector2.INF else Vector2(to.x, to.z)).distance_to(places[one])
				if off < near:
					near = off
					place = one
		if place.is_empty():
			place = City.paris.street_name(to)
		if place.is_empty():
			place = ParisDistricts.subtitle(number)
		if number > 0:
			where.append(ParisDistricts.ordinal(number) + " ARRT")
	if chosen != Vector2.INF:
		var way := _here().distance_to(chosen)
		where.append("%d M" % (roundi(way / 10.0) * 10) if way < 995.0 else ("%.1f KM" % (way / 1000.0)).replace(".", ","))
	var minutes := int(hour * 60.0) % 1440
	ticket.stamp("%02d:%02d" % [minutes / 60, minutes % 60], place, "   ".join(where))


## Does what was typed into the command line (see Commands).
func run_command(command: String, choice: String) -> void:
	match command:
		"voiture":
			if spawn_vehicle(choice) == null:
				hud.tell("Pas de place ici : " + VehicleFactory.display_name(choice))
		"gps":
			var i := ParisPlaces.number_of(choice)
			if i >= 0:
				guide_to(ParisPlaces.at(i, _here()), ParisPlaces.name(i))


## A new vehicle of any kind: before the player on foot, or in place of the one they drive, which goes on as fast as before.
## Null if there is no room for it.
func spawn_vehicle(kind: String) -> Vehicle:
	if demo or _jumping or (ride != null and ride.aboard()) or vehicle == null and trains != null and trains.tunnel.inside:
		return null
	boarding.finish_now()
	var old := vehicle
	var road: Variant = VehicleSpawner.instead_of(self, kind, old) if old != null else VehicleSpawner.before_player(self, kind)
	if road == null:
		return null
	var rng := RandomNumberGenerator.new()
	rng.randomize()
	var v := traffic.borrow_vehicle(kind, VehicleFactory.random_color(kind, rng))
	VehicleSpawner.put(v, road)
	v.reset_inputs(true)
	traffic.keep_vehicle(v)
	if old == null:
		# The one before stays until nobody looks, like every car the player leaves for another.
		if last_vehicle != null and is_instance_valid(last_vehicle):
			traffic.unkeep_vehicle(last_vehicle)
		last_vehicle = v
		hud.show_vehicle(VehicleFactory.display_name(kind))
		return v
	var moved_on := old.on_road().origin.distance_to((road as Transform3D).origin) < 10.0      # else it starts on another street
	var speed := old.linear_velocity
	var flight := old.flight
	add_child(player)
	_leave_wheel(old, true)
	_take_wheel(v, true)
	traffic.return_vehicle(old)
	if moved_on:
		v.linear_velocity = speed
		if flight != null:
			v.fly(true)
			v.flight.go_on(flight)
	return v


func _back_to_street(v: Vehicle) -> void:
	v.fly(false)
	var lane := City.nearest_lane(v.global_position)
	v.place(lane["pos"] + Vector3.UP * (v.ride_height + 0.25), lane["dir"])


func _check_falls() -> void:
	if vehicle != null and vehicle.global_position.y < -6.0 and not (trains != null and (trains.tunnel.inside or trains.tunnel.finds(vehicle.global_position))):
		_back_to_street(vehicle)
	if player.is_inside_tree() and player.global_position.y < -6.0 and not (ride != null and (ride.aboard() or trains.tunnel.inside or trains.tunnel.finds(player.global_position))):
		var lane := City.nearest_lane(player.global_position)
		player.teleport(lane["sidewalk"])


func _update_headlights() -> void:
	# Headlamps that rise shine once they are up.
	var popup := Look.popup_of(VehicleFactory.preset_of(vehicle.preset)["model"]) if vehicle != null and vehicle.pops_up else []
	var want := vehicle != null and vehicle.lamps_lit() and (popup.is_empty() or vehicle.rise > 0.95)
	if trains != null and not want:
		trains.tunnel.shine(Transform3D.IDENTITY, 0.0, 0.0)
	if _headlights == null:
		if not want:
			return
		_headlights = Node3D.new()
		_headlights.name = "Headlights"
		for side in 2:
			var l := SpotLight3D.new()
			l.light_color = HEADLIGHTS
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
		if not popup.is_empty():
			var lamp: Vector3 = vehicle.body_mesh.transform * (popup[2] as Vector3)
			_headlights.position = Vector3(0.0, lamp.y, lamp.z - 0.05)
			apart = absf(lamp.x)
		(_headlights.get_child(0) as Node3D).position.x = -apart
		(_headlights.get_child(1) as Node3D).position.x = apart
		if trains != null:
			trains.tunnel.shine(vehicle.get_global_transform_interpolated() * _headlights.transform, apart, BEAM if trains.tunnel.dark > 0.0 else 0.0)


func _update_hud(delta := 0.0) -> void:
	hud.show_time(tod.clock_text())
	hud.set_night(tod.night)
	hud.dial.visible = vehicle != null
	# In the demo the AI drives without shift cuts, but the engine can still be heard.
	hud.update_tires(vehicle, sounds.own.drivetrain, delta)
	if vehicle != null:
		var flies := vehicle.flight != null
		if vehicle != _on_dial or flies != _dial_flies:
			var before := hud.dial.shown if vehicle == _on_dial else 0.0
			_on_dial = vehicle
			_dial_flies = flies
			hud.dial.fit_to(Flight.FASTEST if flies else float(VehicleFactory.preset_of(vehicle.preset)["top"]) * 3.6)
			hud.dial.shown = before
		hud.dial.show_speed(absf(vehicle.forward_speed) * 3.6, delta)
		var prompt := ""
		var height := -1
		if vehicle.flight != null:
			var p := vehicle.global_position
			height = roundi(maxf(p.y - City.ground_height(p.x, p.z), 0.0))
			if _elapsed - _flying_since < HINT_TIME:
				prompt = "Molette : vitesse      %s / %s : piquer / cabrer      %s / %s : virer      %s : retomber" % [Controls.key_name("nose_down"), Controls.key_name("nose_up"),
					Controls.key_name("steer_left"), Controls.key_name("steer_right"), Controls.key_name("fly")]
		hud.dial.show_height(height)
		hud.dial.show_set(vehicle.flight.set_speed() if flies else -1.0)
		hud.show_prompt(prompt)
	else:
		_on_dial = null
		if _elapsed - _near_veh_t >= 0.066 or _near_veh_t < 0.0:
			_near_veh_t = _elapsed
			_near_veh_ok = not (ride != null and ride.aboard()) and nearest_vehicle(ENTER_RANGE) != null
		if rendezvous != null and rendezvous.acting():
			hud.show_prompt("")
		elif rendezvous != null and rendezvous.can_embrace():
			hud.show_prompt("%s : la prendre dans vos bras" % Controls.key_name("interact"))
		else:
			hud.show_prompt("%s : monter" % Controls.key_name("interact") if _near_veh_ok and not boarding.busy() else _hint())
	var mm := hud.minimap
	var target: Node3D = vehicle if vehicle != null else player
	var tpos := target.global_position
	mm.center = tpos
	mm.view_yaw = rig.yaw
	var arr := _arrondissement if _arr_cached > 0 else 0      # none in the suburbs
	if trains != null and trains.tunnel.is_below():
		var station := trains.tunnel.station_here()
		if _place_at.x != INF or station != _station:
			_place_at = Vector3(INF, 0.0, 0.0)
			_station = station
			hud.show_place("Métro " + station if not station.is_empty() else "", 0)
	elif City.paris != null and (tpos.distance_squared_to(_place_at) > 2.25 or arr != _place_arr):
		_place_at = tpos
		_place_arr = arr
		if City.paris.holds(tpos.x, tpos.z):
			hud.show_place(City.paris.street_name(tpos), arr)
		else:
			hud.show_place("", 0)
	var f := -target.global_transform.basis.z if vehicle != null else -player.visual.global_transform.basis.z
	mm.heading_yaw = atan2(-f.x, -f.z)
	mm.driving = vehicle != null
	mm.traffic = traffic.drivers
	mm.marked = last_vehicle if last_vehicle != vehicle else null
	mm.gps = gps
	mm.refresh()
	hud.update_gps(gps)
	if hud.show_stats:
		hud.stats_label.text = "%d images/s   %d appels de dessin   tronçons %d (+%d en attente)   voitures %d (%d physiques)   piétons %d\nposition %.0f, %.0f   zone %s" % [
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


## Sets the GPS to world (x, z), from wherever the player is, and shows the way on the map if that is open.
func guide_to(dest: Vector2, label := "") -> void:
	var target: Node3D = vehicle if vehicle != null else player
	var f := -target.global_transform.basis.z if vehicle != null else -player.visual.global_transform.basis.z
	gps.set_destination(target.global_position, Vector2(f.x, f.z), dest, label, vehicle != null)
	if pause_menu.city_map.is_visible_in_tree():
		pause_menu.city_map.show_destination()


func _here() -> Vector2:
	var p := (vehicle if vehicle != null else player).global_position as Vector3
	return Vector2(p.x, p.z)


## "X,Z", or a place or street as one would type it into the command line.
func _apply_gps_arg(spec: String) -> void:
	var parts := spec.split(",")
	if parts.size() == 2 and parts[0].is_valid_float() and parts[1].is_valid_float():
		guide_to(Vector2(parts[0].to_float(), parts[1].to_float()))
	elif City.paris != null:
		var found := ParisPlaces.find(spec, 1)
		if not found.is_empty():
			guide_to(ParisPlaces.at(found[0], _here()), ParisPlaces.name(found[0]))


func _update_arrondissement(delta: float) -> void:
	if City.paris == null or trains != null and trains.tunnel.is_below():      # announced once they are up again
		return
	var target: Node3D = vehicle if vehicle != null else player
	var tpos := target.global_position
	if tpos.distance_squared_to(_arr_at) > 4.0:
		_arr_at = tpos
		_arr_cached = ParisDistricts.at(tpos)
	var arr := _arr_cached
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
		hud.show_district(ParisDistricts.subtitle(arr), ParisDistricts.title(arr))


func _zone_name(z: int) -> String:
	return ["Centre", "Quartier central", "Résidentiel", "Industriel", "Parc"][z] if z >= 0 else "Côte"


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
