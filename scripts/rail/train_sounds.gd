class_name TrainSounds
extends Node
## What one hears of the trains: tyres that roll on steel, or wheels of steel, the whine of the gears, and in the stations compressed air, the buzzer and the doors.
##
## Only the nearest trains sound (VOICES of them). A train is 74 m long, so its sound comes from the part of it that is nearest to the listener, and out of the mouth of
## the tunnel while that part is still inside. The loops are made by tools/audio/metro.py.

const REFERENCE := 10.0                   ## m/s, the speed at which the loops were made (metro.py).
const VOICES := 3
const HEAR := 260.0                       ## How far one hears a train (m).
const REACH := 10.0                       ## Up to here it is at full volume.
const LINE := 24.0                        ## So long a source gets quieter more slowly up to this distance.
const ROLL_DB := -6.0
const PULLS := -7.0                       ## The gears, against the tyres: when the train pulls or brakes,
const COASTS := -17.0                     ## and when it only rolls.
const BEHIND := -9.0                      ## With a house in between (dB).
const INSIDE := -0.45                     ## For each metre inside the tunnel (dB).
const ABOARD := -5.0                      ## For whoever sits in it (dB),
const LOUDER := 4.0                       ## and so much more between the walls of a tunnel.
const SILENT := -80.0
const AIR := 0.45                         ## After the train stands (s).
const BUZZES := 2.9                       ## So long before the doors begin to close.
const SHUTS := 0.55                       ## After they begin to.

var camera: Camera3D
var ear_velocity := Vector3.ZERO
var of: Trains
var ridden: Trains.Train                  ## The one the player is in: it is heard in the tunnels too.
var dark := 0.0                           ## 1 if that is in a tunnel.
var voices: Array[Voice]
var played: Array[String] = []            ## The latest single sounds, for the tests.

var _ray := PhysicsRayQueryParameters3D.new()
var _tick := 0


class Voice:
	var train: Trains.Train
	var roll: AudioStreamPlayer3D
	var gears: AudioStreamPlayer3D
	var single: AudioStreamPlayer3D       ## Air, buzzer, doors.
	var level := 0.0                      ## 0 to 1: it fades in and out.
	var shade := 0.0
	var blocked := false
	var wanted := false
	var was := 0.0                        ## The train's time in the last tick.


## Only once all sounds are loaded (Sound.prepare): whoever asks for one before that leaves the whole game silent.
func open(ears: Camera3D) -> void:
	camera = ears
	_ray.collision_mask = Layers.WORLD
	for i in VOICES:
		var v := Voice.new()
		v.roll = Sound.player_3d(self, null, REACH, HEAR * 1.3)
		v.gears = Sound.player_3d(self, null, REACH, HEAR * 1.3)
		v.single = Sound.player_3d(self, null, 5.0, 90.0)
		for p: AudioStreamPlayer3D in [v.roll, v.gears, v.single]:
			p.bus = Sound.TRAINS
		voices.append(v)


func step(delta: float) -> void:
	if camera == null or not camera.is_inside_tree():
		return
	var ear := camera.global_position
	_tick += 1
	if _tick % 10 == 0:
		_choose()
	for i in voices.size():
		var v := voices[i]
		if v.train != null and (_tick + i) % 2 == 0:
			_follow(v, ear, delta * 2.0, (_tick + i * 4) % 12 < 2)


## Gives the voices to the nearest trains. One that sounds already keeps its voice until it has faded out.
func _choose() -> void:
	for v in voices:
		v.wanted = false
	for n in VOICES:
		var best: Trains.Train = null
		var near := HEAR
		for train in of.awake:
			if (train.piece < 0 or not train.in_service) and train != ridden or train.distance > near:
				continue
			var has := false
			for v in voices:
				has = has or (v.wanted and v.train == train)
			if not has:
				best = train
				near = train.distance
		if best == null:
			return
		var free: Voice = null
		for v in voices:
			if v.train == best:
				free = v
				break
			if v.train == null and free == null:
				free = v
		if free == null:
			return                        # soon: another one is fading out
		free.wanted = true
		if free.train != best:
			free.train = best
			free.level = 0.0
			free.was = best.t
			free.roll.stream = Sound.file("metro_roll" if best.line.on_tyres else "metro_roll_steel")
			free.gears.stream = Sound.file("metro_gears" if best.line.on_tyres else "metro_gears_steel")
			for p: AudioStreamPlayer3D in [free.roll, free.gears]:
				p.volume_db = SILENT
				p.play(randf() * p.stream.get_length())


func _follow(v: Voice, ear: Vector3, delta: float, look: bool) -> void:
	var train := v.train
	var gone := (train.piece < 0 or not train.in_service) and train != ridden
	v.level = move_toward(v.level, 1.0 if v.wanted and not gone else 0.0, delta * (4.0 if gone else 1.2))
	if v.level <= 0.0:
		if not v.wanted or gone:
			v.roll.stop()
			v.gears.stop()
			v.train = null
		return
	if gone:
		v.roll.volume_db = linear_to_db(v.level) - 30.0
		v.gears.volume_db = SILENT
		return
	var line := train.line
	var off := line.track(train.direction)
	var room := of.room_of(train)
	# The nearest place of the train, and of what is outside of the tunnel.
	var middle := line.at(train.s, off)
	var way := (line.at(train.s + 6.0, off) - line.at(train.s - 6.0, off)).normalized()
	var s := train.s + clampf((ear - middle).dot(way), -line.train_long * 0.46, line.train_long * 0.46)
	var out := clampf(s, room.x + 20.0, room.y - 20.0)
	var at := line.at(out, off) + Vector3.UP * 0.8
	var d := at.distance_to(ear)
	if look:
		_ray.from = ear
		_ray.to = at + Vector3.UP
		v.blocked = not camera.get_world_3d().direct_space_state.intersect_ray(_ray).is_empty()
	v.shade = move_toward(v.shade, float(v.blocked), delta * 2.0)
	var ahead := 1.0 if train.direction == 0 else -1.0
	var speed := train.speed
	var effort := absf(line.speed(train.ride, train.t + 0.4) - line.speed(train.ride, train.t - 0.4)) / 0.8
	var common := linear_to_db(v.level) + BEHIND * v.shade + INSIDE * absf(s - out) + 10.0 * log(clampf(d, REACH, LINE) / REACH) / log(10.0)
	if train == ridden:
		common += ABOARD + LOUDER * dark
	var bent := Sound.doppler(at, way * ahead * speed, ear, ear_velocity)
	var fast := maxf(speed / REFERENCE, 0.001)
	v.roll.position = at
	v.gears.position = at
	var roar := v.train.line.kind.roar
	v.roll.volume_db = maxf(ROLL_DB + common + roar + 25.0 * log(fast) / log(10.0), SILENT)
	v.roll.pitch_scale = clampf(pow(fast, 0.35), 0.5, 1.25) * bent
	v.gears.volume_db = maxf(ROLL_DB + common + 2.0 * roar + 20.0 * log(fast) / log(10.0) + lerpf(COASTS, PULLS, clampf(effort / 0.6, 0.0, 1.0)), SILENT)
	v.gears.pitch_scale = clampf(fast, 0.05, 2.2) * bent
	_stand(v, at)


## In a station: air when it has come to a stop, then the buzzer, then the doors.
func _stand(v: Voice, at: Vector3) -> void:
	var train := v.train
	var t := train.t
	var station := train.line.next_station(train.ride, t)
	if station >= 0 and absf(t - v.was) < 2.0:
		var stop := train.line.stop(train.ride, station)
		var closes := stop.y - Trains.CLOSES
		if v.was < stop.x + AIR and t >= stop.x + AIR:
			_single(v, at, "metro_air")
		elif train.line.station_open[station] == 0:
			pass                          # its doors stay shut
		elif v.was < closes - BUZZES and t >= closes - BUZZES:
			_single(v, at, "metro_buzzer")
		elif v.was < closes + SHUTS and t >= closes + SHUTS:
			_single(v, at, "metro_shut")
	v.was = t


func _single(v: Voice, at: Vector3, title: String) -> void:
	v.single.stream = Sound.file(title)
	v.single.position = at + Vector3.UP
	v.single.volume_db = BEHIND * v.shade
	v.single.play()
	played.append(title)
	if played.size() > 12:
		played.pop_front()
