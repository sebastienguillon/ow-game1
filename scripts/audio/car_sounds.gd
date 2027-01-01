class_name CarSounds
extends Node
## Gives the nearest cars a voice.
##
## Hundreds of cars drive around, but only the VOICES nearest ones that run are heard, plus the player's
## own car. A few times per second the manager picks them again. It also plays what happens to those cars:
## knocks and crashes, scraping, doors, the starter and horns.

const VOICES := 12
const HEAR := 72.0              ## Cars beyond this distance get no voice (m).
const NEAR := 25.0              ## Cars beyond this distance are updated every third tick only (m).
const PICK_EVERY := 12          ## Ticks between two picks.
const GLIDING := -10.0          ## In the air the wind is only a breath, so that the flight is quiet (dB).
const LIGHT_HITS := ["hit1", "hit2", "hit3"]
const CRASHES := ["crash1", "crash2"]

var traffic: TrafficManager
var camera: Camera3D
var ear_velocity := Vector3.ZERO        ## How the player moves.
var voices: Array[CarVoice] = []
var own: CarVoice                       ## The player's car.
var horn := false                       ## The player leans on the horn.
var last_ms := 0.0                      ## Time spent in the last tick (profiling).
var played: Array[String] = []          ## The latest single sounds, for the tests.
var _wind: AudioStreamPlayer
var _scrape: AudioStreamPlayer3D
var _horn: AudioStreamPlayer3D
var _other_horn: AudioStreamPlayer3D
var _honking: CarVoice = null           ## Another driver who honks at the player...
var _honk_left := 0.0                   ## ...for this long (s).
var _patience := 0.0                    ## Until the next honk.
var _singles: Array[AudioStreamPlayer3D] = []
var _next_single := 0
var _scraping := 0.0
var _gliding := 0.0                     ## 1 in the air, with the engine off.
var _below := false                     ## The player's car is in a tunnel of the métro.
var _quiet := 0.0                       ## Time until the next knock may sound.
var _tick := 0
var _ray := PhysicsRayQueryParameters3D.new()


func _ready() -> void:
	Sound.prepare()
	process_physics_priority = 10       # after the cars have moved
	own = CarVoice.new(true)
	own.name = "Own"
	add_child(own)
	for i in VOICES:
		var v := CarVoice.new()
		v.name = "Voice%d" % i
		voices.append(v)
		add_child(v)
	_wind = AudioStreamPlayer.new()
	_wind.stream = Sound.file("wind")
	_wind.bus = Sound.WORLD
	add_child(_wind)
	_scrape = Sound.player_3d(self, Sound.file("scrape"), 7.0, 60.0)
	_horn = Sound.player_3d(self, null, 9.0, 150.0)
	_other_horn = Sound.player_3d(self, null, 9.0, 150.0)
	for i in 8:
		_singles.append(Sound.player_3d(self, null, 8.0, 120.0))
		_singles[i].max_db = 3.0
	_ray.collision_mask = Layers.WORLD


# --- The player's car --------------------------------------------------------------------------------------

## The player gets in. A car taken from traffic is already running.
## `with_door`: one hears the door fall shut too, otherwise it comes with latch().
func enter(v: Vehicle, was_running: bool, with_door := true) -> void:
	var rpm := 0.0
	for voice in voices:
		if voice.in_use() and voice.driver != null and voice.kind == v.preset and voice.position.distance_squared_to(v.global_position) < 9.0:
			rpm = voice.drivetrain.rpm
			voice.drop()
	if own.in_use():
		_let_go()
	own.take(v.preset, null, v, v.forward_speed)
	v.drivetrain = own.drivetrain
	v.heard = true
	if was_running:
		if rpm > 0.0:
			own.drivetrain.rpm = rpm
		own.level = 1.0
	else:
		own.drivetrain.start()
		single("starter_" + own.starter_set, v.global_position, -4.0)
	if with_door:
		latch(v, false)


## A door of `v` opens or falls shut.
func latch(v: Vehicle, opens: bool) -> void:
	if opens:
		single("door_open", v.global_position, -4.0)
	else:
		var preset := VehicleFactory.preset_of(v.preset)
		single("door_" + String(preset.get("door", preset["sound"])), v.global_position, -5.0)


## The player gets out: the engine dies, the car keeps its voice until it is silent.
func leave(v: Vehicle, with_door := true) -> void:
	own.drivetrain.stop()
	if with_door:
		latch(v, true)


## In a tunnel of the métro one hears nothing of the streets (Sound.in_train), but the own car all the more: what it is heard by goes over to the trains, which have an echo down there.
func in_tunnel(on: bool) -> void:
	if on == _below:
		return
	_below = on
	var bus := Sound.TRAINS if on else Sound.WORLD
	_wind.bus = bus
	for p: AudioStreamPlayer3D in [_scrape, _horn] + _singles + own.players():
		p.bus = bus


func _let_go() -> void:
	if own.vehicle != null and is_instance_valid(own.vehicle):
		own.vehicle.drivetrain = null
		own.vehicle.heard = false
	own.drop()


# --- Every tick --------------------------------------------------------------------------------------------

func _physics_process(delta: float) -> void:
	var t0 := Time.get_ticks_usec()
	_tick += 1
	_quiet -= delta
	var ear := camera.global_position
	var freed := false
	for i in VOICES:
		var voice := voices[i]
		if not voice.in_use():
			continue
		if voice.leaving and voice.level <= 0.0:
			_forget(voice)
			freed = true
			continue
		var step := 1 if voice.position.distance_squared_to(ear) < NEAR * NEAR else 3
		if (_tick + i) % step == 0:
			_sound_traffic(voice, delta * step, ear)
		if (_tick + i) % 15 == 0:
			voice.blocked = _is_blocked(ear, voice.position)
	if freed or _tick % PICK_EVERY == 1:
		_pick(ear)
	_sound_own(delta)
	_honk(delta)
	last_ms = (Time.get_ticks_usec() - t0) * 0.001


func _sound_traffic(voice: CarVoice, delta: float, ear: Vector3) -> void:
	var ai := voice.driver
	var v := ai.vehicle
	voice.position = ai.pos + Vector3.UP * 0.4
	voice.velocity = ai.fwd * ai.speed
	var pitch := Sound.doppler(voice.position, voice.velocity, ear, ear_velocity)
	if v == null:
		voice.play(delta, ai.speed, voice.guess_throttle(delta, ai.speed), false, false, 0.0, pitch)
		return
	voice.last_speed = ai.speed
	if not v.heard:
		v.heard = true
		v.knock = 0.0
	voice.play(delta, v.forward_speed, v.throttle, v.reversing, v.grounded_wheels == 0, v.slide, pitch)
	_sound_knocks(v)


func _sound_own(delta: float) -> void:
	var v := own.vehicle
	if not own.in_use() or not is_instance_valid(v):
		_wind.stop()
		_scrape.stop()
		return
	if own.drivetrain.rpm <= 1.0 and not own.drivetrain.running and not v.occupied and v.linear_velocity.length_squared() < 0.1:
		_let_go()
		return
	var flying := v.flight != null
	if v.occupied and own.drivetrain.running == flying:
		_switch_engine(v, not flying)
	own.position = v.global_position
	var throttle := maxf(v.throttle, v.brake_input if v.reversing else 0.0)
	own.play(delta, v.forward_speed, throttle, v.reversing, v.grounded_wheels == 0, v.slide, 1.0)
	if v.occupied:
		if own.drivetrain.shifted != 0:
			single("shift2" if own.drivetrain.shifted < 0 else "shift1", own.position, -12.5)
		var pop := own.pop_intensity(delta, throttle)
		if pop > 0.0:
			var tail := own.position - v.heading() * (v.half_extents.z * 0.9) if v.rear == null else v.rear.pos - v.rear.fwd * v.rear.half_length
			single(Sound.pick("pop"), tail, lerpf(-11.5, -4.5, pop), own.pop_pitch())

	var fast := v.linear_velocity.length() if v.occupied else 0.0
	_gliding = move_toward(_gliding, 1.0 if flying else 0.0, delta)
	var gust := minf(pow(fast / 48.0, 2.0), 1.0)
	if gust < 0.01:
		_wind.stop()
	else:
		_wind.volume_db = linear_to_db(gust) - 2.0 + GLIDING * _gliding
		_wind.pitch_scale = minf(0.75 + fast / 120.0, 1.35)
		if not _wind.playing:
			_wind.play()

	# Small knocks tick after tick are the bodywork scraping along something.
	var rub := clampf(v.knock * 2.5, 0.0, 1.0) if v.knock > 0.03 and fast > 1.5 else 0.0
	_scraping = lerpf(_scraping, rub, 1.0 - exp(-(20.0 if rub > _scraping else 8.0) * delta))
	_scrape.position = own.position
	CarVoice.loop(_scrape, _scraping * clampf(fast / 10.0, 0.0, 1.0), 0.0)
	_scrape.pitch_scale = clampf(0.8 + fast * 0.015, 0.8, 1.4)
	_sound_knocks(v)


## A car flies with its engine off. Dropped, it starts on the way down, in the gear that fits its speed.
func _switch_engine(v: Vehicle, on: bool) -> void:
	if not on:
		own.drivetrain.stop()
		return
	own.drivetrain.settle(v.forward_speed)
	own.drivetrain.start()
	single("starter_" + own.starter_set, v.global_position, -4.0)


## Turns sudden changes of speed into knocks and crashes.
func _sound_knocks(v: Vehicle) -> void:
	var hit := v.knock
	var thump := v.thump
	v.knock = 0.0
	v.thump = 0.0
	if _quiet > 0.0:
		return
	if hit > (0.6 if v.occupied else 1.2):
		var hard := hit > 5.0
		var gain := clampf(hit / 9.0, 0.0, 1.0) if hard else clampf(hit / 5.0, 0.0, 1.0)
		single((CRASHES if hard else LIGHT_HITS).pick_random(), v.global_position, linear_to_db(gain) + (3.0 if hard else 0.0))
		_quiet = 0.35 if hard else 0.14
	elif thump > 0.03:
		single("bump", v.global_position, linear_to_db(clampf(thump * 7.0, 0.2, 1.0)) - 3.0)
		_quiet = 0.2


# --- Horns -------------------------------------------------------------------------------------------------

func _honk(delta: float) -> void:
	var driving := own.in_use() and own.vehicle != null and own.vehicle.occupied
	_blow(_horn, own if driving else null, horn and driving, driving and own.vehicle.on_call)

	_patience -= delta
	_honk_left -= delta
	if _honk_left <= 0.0:
		_honking = _who_is_alarmed()
		if _honking != null:
			_honk_left = randf_range(0.6, 1.2)
			_patience = maxf(_patience, 2.0)
		elif _patience <= 0.0:
			_honking = _who_is_held_up()
			if _honking != null:
				_honk_left = [0.22, 0.35, 0.8].pick_random()
				_patience = randf_range(2.0, 6.0)
	_blow(_other_horn, _honking, _honking != null and _honking.in_use())


static func _blow(p: AudioStreamPlayer3D, voice: CarVoice, on: bool, siren := false) -> void:
	if not on:
		p.stop()
		return
	p.position = voice.position
	if not p.playing:
		p.stream = Sound.file("horn_" + (voice.siren_set if siren else voice.horn_set))
		p.play()


## The nearest driver who fears that the player will crash into them.
func _who_is_alarmed() -> CarVoice:
	var best: CarVoice = null
	for voice in voices:
		if voice.in_use() and not voice.leaving and voice.driver != null and voice.driver.alarm > 0.0 \
				and (best == null or voice.position.distance_squared_to(traffic.focus) < best.position.distance_squared_to(traffic.focus)):
			best = voice
	return best


## A driver who has been standing behind the player for a while. Nobody honks at a fire engine with its siren on.
func _who_is_held_up() -> CarVoice:
	var me := own.position if own.in_use() else traffic.focus
	if own.in_use() and (own.vehicle.on_call or _queues(me, own.vehicle.heading())):
		return null
	for voice in voices:
		if not voice.in_use() or voice.leaving or voice.driver.held < 2.5:
			continue
		var way := me - voice.driver.pos
		var ahead := way.dot(voice.driver.fwd)
		if ahead > 0.0 and ahead < 12.0 and (way - voice.driver.fwd * ahead).length() < 3.0:
			return voice
	return null


## Whether another car stands right in front, so that it isn't the player who holds up the others.
func _queues(me: Vector3, ahead: Vector3) -> bool:
	for voice in voices:
		if voice.in_use():
			var way := voice.driver.pos - me
			var d := way.dot(ahead)
			if d > 3.0 and d < 13.0 and (way - ahead * d).length() < 2.5:
				return true
	return false


# --- Choosing ----------------------------------------------------------------------------------------------

## Hands the voices to the nearest cars. One that has a voice keeps it unless another is clearly nearer.
func _pick(ear: Vector3) -> void:
	var near: Array = []
	var has := {}
	for voice in voices:
		if voice.in_use():
			if voice.leaving and voice.level <= 0.0:
				_forget(voice)
			else:
				has[voice.driver] = voice
	for ai in traffic.drivers:
		var d := ai.pos.distance_to(ear)
		if ai.pinned or d >= HEAR:
			continue            # the player's own car, or out of hearing range
		if has.has(ai):
			d *= 0.8
		near.append([d, ai])
	near.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	var chosen := {}
	for i in mini(near.size(), VOICES):
		chosen[near[i][1]] = true
	for ai: AIDriver in has:
		(has[ai] as CarVoice).leaving = not chosen.has(ai)
	for ai: AIDriver in chosen:
		if has.has(ai):
			continue
		for voice in voices:
			if not voice.in_use():
				voice.take(ai.kind, ai, null, ai.speed)
				voice.blocked = _is_blocked(ear, ai.pos + Vector3.UP * 0.4)
				break


func _forget(voice: CarVoice) -> void:
	if voice.driver.vehicle != null:
		voice.driver.vehicle.heard = false
	voice.drop()


func _is_blocked(ear: Vector3, at: Vector3) -> bool:
	_ray.from = ear
	_ray.to = at + Vector3.UP * 0.8
	return not camera.get_world_3d().direct_space_state.intersect_ray(_ray).is_empty()


# --- Single sounds -----------------------------------------------------------------------------------------

## Plays a sound once, somewhere in the world.
func single(title: String, at: Vector3, volume_db := 0.0, pitch := 0.0) -> void:
	var p := _singles[_next_single]
	_next_single = (_next_single + 1) % _singles.size()
	p.stream = Sound.file(title)
	p.position = at
	p.volume_db = volume_db
	p.pitch_scale = (pitch * randf_range(0.92, 1.08)) if pitch > 0.0 else randf_range(0.94, 1.06)
	p.play()
	played.append(title)
	if played.size() > 40:
		played.pop_front()
