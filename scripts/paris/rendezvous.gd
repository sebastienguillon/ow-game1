class_name RendezVous
extends Node
## The drive of "C'était un rendez-vous" against the clock: from the ring road below the Porte Dauphine to the Sacré-Cœur, where somebody waits.
##
## Nothing in the game announces it (the owner's wish, 2026-12-30). Between FROM and UNTIL two cars stand in the tunnel before the exit, and whoever takes
## the wheel of one of them in time is on the way. After that they are ordinary cars. The way is FilmRoute: the GPS shows it, and its gates must be passed in order,
## so no short cut counts. Whoever stops at the top of the stairs within LIMIT sees her come up them (Sweetheart), and can take her in their arms (Embrace).
## Whoever goes elsewhere, takes another car or flies has given up, without a word.

const FROM := 5.75               ## The cars are there from this hour...
const UNTIL := 7.0               ## ...until this one.
const LIMIT := 600.0             ## She waits so long (s).
const TOO_LATE := 300.0          ## So long after that the countdown gives up as well (s).

const NEAR := 700.0              ## The cars appear when the player is this close to them (m)...
const UNSEEN := 260.0            ## ...but not in view if it is closer than this, or only once...
const PATIENCE := 4.0            ## ...the player has looked at the place for so long (s): who waits there for the hour must see them...
const FAR := 900.0               ## ...and are let go beyond this.
const LEFT_BEHIND := 60.0        ## Whoever walks further from the car has given up (m)...
const OFF_THE_WAY := 600.0       ## ...and whoever drives further from the way.
const THERE := 22.0              ## Close enough to the stairs (m)...
const STILL := 2.5               ## ...and slow enough (m/s).

## As in the film, the city still sleeps. And the clock keeps to real time, or it would be five in the afternoon at the end.
const CARS_ABOUT := 40
const PEOPLE_ABOUT := 70
const REAL_TIME := 1.0 / 60.0
const AROUND := 1500.0           ## So close to the cars, which takes in the whole Porte Dauphine (m)...
const NEAR_TIME := 0.1           ## ...it goes slowly (minutes per second), or the time from FROM to UNTIL would be over in 75 s.

const STAIRS: Array[Vector2] = [Vector2(-173.0, -3495.0), Vector2(-173.0, -3522.8)]      ## Her way up, x and z.
const PACE := 2.2                ## (m/s)
const SEES := 25.0               ## She comes to the player from here (m)...
const STOPS := 1.05              ## ...as far as this...
const FOLLOWS := 1.7             ## ...and again if they walk off further than this.
const REACH := 1.75              ## The player can embrace her from here (m).
const LONG_ENOUGH := 2.0         ## After so long the player can let go by walking off (s).
const GONE := 80.0               ## She leaves once the player is this far away and looks elsewhere (m).

var game: Node
var waiting: Array[Vehicle] = []         ## At the start.
var car: Vehicle                         ## The one against the clock, or null.
var time := 0.0                          ## Since it started (s).
var gate := 0                            ## The next one to pass.
var her: Sweetheart
var embrace: Embrace
var _wheel: Vehicle                      ## What the player drove a moment ago.
var _in_time: Vehicle                    ## Its door was opened before UNTIL: a minute passes in a second, and getting in takes two.
var _line := PackedVector2Array()
var _gates := PackedVector2Array()
var _ticks := 0
var _quiet := false
var _usual := []                         ## Cars and people, as they were before...
var _usual_clock := -1.0                 ## ...and the clock, or -1 while it goes as usual.
var _watched := 0.0                      ## So long the player has looked at the place without the cars (s).
var _sight := PhysicsRayQueryParameters3D.new()
var _embraced := false


func _ready() -> void:
	_line = FilmRoute.points()
	for g: Array in FilmRoute.GATES:
		_gates.append(FilmRoute.place(_line, g[0]))


func is_open() -> bool:
	return game.tod.hour >= FROM and game.tod.hour < UNTIL


func _physics_process(delta: float) -> void:
	_ticks += 1
	if _ticks % 10 == 0:
		look_after_cars()
	if is_open() and game.boarding.vehicle in waiting:
		_in_time = game.boarding.vehicle
	if game.vehicle != _wheel:
		_wheel = game.vehicle
		if _wheel in waiting and (is_open() or _wheel == _in_time):
			_start(_wheel)
	if car != null:
		_drive(delta)
	if her != null:
		_meet(delta)


# --- At the start ---------------------------------------------------------------------------------------------

func _off(p: Vector3) -> float:
	return p.distance_to(FilmRoute.CARS[0][2])


## Puts the two cars there or lets them go. After a jump nobody has seen the place without them (`unseen`).
func look_after_cars(unseen := false) -> void:
	var here: Vector3 = (game.vehicle if game.vehicle != null else game.player).global_position
	var off := _off(here)
	if waiting.is_empty():
		if car == null and her == null and is_open() and off < NEAR:
			_watched = _watched + 10.0 / Engine.physics_ticks_per_second if not unseen and off < UNSEEN and _in_view() else 0.0
			if _watched == 0.0 or _watched > PATIENCE:
				_watched = 0.0
				_bring(off)
	elif off > FAR or not (is_open() or game.boarding.vehicle in waiting):
		for v in waiting:
			game.traffic.unkeep_vehicle(v)
		waiting.clear()
	_keep_time(REAL_TIME if _quiet else (NEAR_TIME if is_open() and off < AROUND else -1.0))


## Whether one of the places is on the screen, with no wall in between.
func _in_view() -> bool:
	var camera: Camera3D = game.rig.camera
	for spec: Array in FilmRoute.CARS:
		var at: Vector3 = spec[2] + Vector3.UP
		if camera.is_position_in_frustum(at):
			_sight.from = camera.global_position
			_sight.to = at
			_sight.collision_mask = Layers.WORLD
			if game.get_world_3d().direct_space_state.intersect_ray(_sight).is_empty():
				return true
	return false


## Lets the clock go at this pace (minutes per second), or as usual again (-1).
func _keep_time(pace: float) -> void:
	var tod: TimeOfDay = game.tod
	if pace < 0.0:
		if _usual_clock >= 0.0:
			tod.minutes_per_second = _usual_clock
			_usual_clock = -1.0
		return
	if _usual_clock < 0.0:
		_usual_clock = tod.minutes_per_second
	tod.minutes_per_second = minf(pace, _usual_clock)


func _bring(off: float) -> void:
	for spec: Array in FilmRoute.CARS:
		var at: Vector3 = spec[2]
		var there: Array = game.traffic.cars.filter(func(o: Vehicle) -> bool: return o.distance_to_body(at + Vector3.UP * 0.5) < 1.2)
		if not there.is_empty() and (there[0].preset != spec[0] or there[0].occupied or there[0].controller != null):
			continue
		var v: Vehicle
		if there.is_empty():
			v = game.traffic.borrow_vehicle(spec[0], VehicleFactory.starter_color(spec[0], spec[1]))
			v.place(at + Vector3.UP * v.ride_height, FilmRoute.FACING)
			v.reset_inputs(true)
		else:
			v = there[0]      # still there from the day before
		game.traffic.keep_vehicle(v)
		if off > 150.0:
			v.process_mode = Node.PROCESS_MODE_DISABLED      # there is no ground yet
		waiting.append(v)


func _start(v: Vehicle) -> void:
	waiting.erase(v)
	car = v
	time = 0.0
	gate = 0
	_embraced = false
	_hush(true)
	game.gps.follow(_line, FilmRoute.turns(), "Sacré-Cœur", v.global_position)
	_aim()


## Few cars and people, and a clock that keeps real time. Whoever is there already stays until the player is gone.
func _hush(on: bool) -> void:
	if on == _quiet:
		return
	_quiet = on
	_keep_time(REAL_TIME if on else -1.0)
	if on:
		_usual = [game.traffic.target_count, game.peds.target_count]
		game.traffic.target_count = mini(CARS_ABOUT, _usual[0])
		game.peds.target_count = mini(PEOPLE_ABOUT, _usual[1])
	else:
		game.traffic.target_count = _usual[0]
		game.peds.target_count = _usual[1]


# --- On the way -----------------------------------------------------------------------------------------------

## The GPS shows the way to the next gate, wherever the way passes close by itself.
func _aim() -> void:
	var from: float = FilmRoute.GATES[gate - 1][0] if gate > 0 else 0.0
	var to: float = FilmRoute.GATES[gate][0] if gate < _gates.size() else game.gps.total_distance
	game.gps.keep_between(from, to)


func _drive(delta: float) -> void:
	time += delta
	if _has_given_up():
		_stop()
		_hush(false)
		return
	game.hud.show_countdown(LIMIT - time)
	var at := car.global_position
	while gate < _gates.size() and _gates[gate].distance_to(Vector2(at.x, at.z)) < float(FilmRoute.GATES[gate][1]):
		gate += 1
		_aim()
	if gate == _gates.size() and game.vehicle == car and at.distance_to(FilmRoute.STOP) < THERE and car.linear_velocity.length() < STILL:
		_arrive()


func _has_given_up() -> bool:
	if time > LIMIT + TOO_LATE or car.flight != null or not game.gps.fixed or game.gps.off_route_distance > OFF_THE_WAY:
		return true
	if game.vehicle == null:
		return game.player.global_position.distance_to(car.global_position) > LEFT_BEHIND
	return game.vehicle != car


func _stop() -> void:
	car = null
	game.hud.hide_countdown()
	if game.gps.fixed:
		game.gps.clear()


func _arrive() -> void:
	var took := floori(time)
	var late := time > LIMIT
	_stop()
	game.hud.show_gps_arrived("Sacré-Cœur")
	if late:
		game.hud.announce("Trop tard : elle n’a pas attendu.", 6.0)
		_hush(false)
		return
	var record := Settings.best_rendezvous
	if took < record:
		Settings.best_rendezvous = took
		Settings.save()
		game.hud.announce("%s : nouveau record" % in_words(took), 6.0)
	else:
		game.hud.announce("%s · record : %s" % [in_words(took), in_words(record)], 6.0)
	her = Sweetheart.new()
	her.name = "Sweetheart"
	game.add_child(her)
	her.come(STAIRS, PACE)


static func in_words(seconds: int) -> String:
	return "%d min %02d s" % [seconds / 60, seconds % 60]


# --- At the top of the stairs ---------------------------------------------------------------------------------

func _meet(delta: float) -> void:
	var player: Player = game.player
	if embrace != null:
		player.set_physics_process(false)
		player.velocity = Vector3.ZERO
		player.global_position = embrace.standing(0).origin
		if embrace.time > LONG_ENOUGH and Input.get_vector("move_left", "move_right", "move_forward", "move_back").length() > 0.3:
			embrace.let_go()
		return
	var on_foot: bool = game.vehicle == null and not game.boarding.busy()
	var at: Vector3 = (player if game.vehicle == null else game.vehicle).global_position
	var off := her.global_position.distance_to(at)
	if off > GONE and (off > GONE * 3.0 or not game.rig.camera.is_position_in_frustum(her.global_position)):
		_farewell()
		return
	if her.arrived() and off < SEES:
		var follows := on_foot and not _embraced and (off > FOLLOWS or her.speed > 0.0) and off > STOPS and her.finds_way(at)
		her.meet(at, PACE if follows else 0.0)
	her.step(delta)


func _farewell() -> void:
	her.queue_free()
	her = null
	_hush(false)


## Whether the player can embrace her now.
func can_embrace() -> bool:
	if her == null or embrace != null or not her.arrived() or not game.player.is_inside_tree() or game.boarding.busy():
		return false
	var player: Player = game.player
	return player.grounded and player.stun <= 0.0 and player.recoil <= 0.0 and her.global_position.distance_to(player.global_position) < REACH


## The key that also opens doors. False if it isn't for her.
func take_in_arms() -> bool:
	if not can_embrace():
		return false
	var player: Player = game.player
	player.set_physics_process(false)      # or it still turns the person around in this tick
	embrace = Embrace.between(game, player.visual, her.person)
	embrace.finished.connect(_let_go)
	if not _embraced:
		_embraced = true
		game.city_sounds.ring_nearest()
	return true


## The player belongs to the embrace and must not move.
func acting() -> bool:
	return embrace != null


func _let_go() -> void:
	var player: Player = game.player
	var here := embrace.standing(0)
	var there := embrace.standing(1)
	var people := embrace.release()
	embrace = null
	player.add_child(people[0])
	people[0].transform = Transform3D.IDENTITY
	player.set_physics_process(true)
	player.set_heading(-here.basis.z)
	player.teleport(here.origin)      # last, so that nothing glides there
	her.stand(there, people[1])
	_hush(false)


## Ends whatever is going on at once, before a jump across the map.
func finish_now() -> void:
	if embrace != null:
		_let_go()
	if her != null:
		_farewell()
	if car != null:
		_stop()
		_hush(false)
