class_name RailwaySounds
extends Node
## What one hears of the main lines: wheels over joints and points, the fans at both ends of a train, compressed air, doors and the guard's whistle; and in the station the murmur of the hall and the rattle of
## the departure boards. The sounds are made by tools/audio/railway.py.
##
## The two nearest trains sound. One is 200 m long: what rolls comes from the part of it that is nearest to the listener.

const REFERENCE := 10.0                   ## m/s, the speed of the recording.
const VOICES := 2
const HEAR := 420.0                       ## How far one hears a train (m).
const REACH := 10.0                       ## Up to here it is at full volume.
const LINE := 60.0                        ## So long a source gets quieter more slowly up to this distance.
const ROLL_DB := -3.0
const FANS_DB := -5.0
const BEHIND := -9.0                      ## With a house in between (dB).
const HALL_DB := -9.0
const SHEDS_DB := -5.0                    ## Out on the platforms, against the hall,
const ASLEEP_DB := -11.0                  ## and in the small hours.
const SILENT := -80.0
const AIR := 0.5                          ## After a train has come to a stop (s).
const WHISTLES := 3.2                     ## So long before the doors begin to close.
const SHUTS := 0.5                        ## After they begin to.

var camera: Camera3D
var ear_velocity := Vector3.ZERO
var of: Railway
var voices: Array[Voice] = []
var played: Array[String] = []            ## The latest single sounds, for the tests.

var _ray := PhysicsRayQueryParameters3D.new()
var _tick := 0
var _hall: AudioStreamPlayer
var _flaps: Array[AudioStreamPlayer3D]


class Voice:
	var train: Railway.Train
	var roll: AudioStreamPlayer3D
	var fans: Array[AudioStreamPlayer3D]
	var single: AudioStreamPlayer3D
	var level := 0.0                      ## 0 to 1: it fades in and out.
	var shade := 0.0
	var blocked := false
	var wanted := false
	var was := 0.0                        ## The train's time in the last tick.


## Only once all sounds are loaded (Sound.prepare).
func open(ears: Camera3D) -> void:
	camera = ears
	_ray.collision_mask = Layers.WORLD
	for i in VOICES:
		var v := Voice.new()
		v.roll = Sound.player_3d(self, Sound.file("rail_roll"), REACH, HEAR * 1.3)
		for k in 2:
			v.fans.append(Sound.player_3d(self, Sound.file("rail_fans"), 7.0, 160.0))
		v.single = Sound.player_3d(self, null, 7.0, 140.0)
		voices.append(v)
	_hall = AudioStreamPlayer.new()
	_hall.stream = Sound.file("rail_hall")
	_hall.bus = Sound.WORLD
	_hall.volume_db = SILENT
	add_child(_hall)
	for k in 2:
		_flaps.append(Sound.player_3d(self, Sound.file("rail_flaps"), 9.0, 90.0))


func step(delta: float) -> void:
	if camera == null or not camera.is_inside_tree():
		return
	var ear := camera.global_position
	_tick += 1
	if _tick % 10 == 0:
		_choose()
		_murmur(ear)
	for i in voices.size():
		var v := voices[i]
		if v.train != null and (_tick + i) % 2 == 0:
			_follow(v, ear, delta * 2.0, (_tick + i * 4) % 12 < 2)


## The boards show other trains: all their leaves turn.
func rattle(boards: PackedVector3Array) -> void:
	if camera == null or not camera.is_inside_tree():
		return
	for k in mini(boards.size(), _flaps.size()):
		if boards[k].distance_to(camera.global_position) < 90.0:
			_flaps[k].position = boards[k]
			_flaps[k].play()
			_note("rail_flaps")


func _murmur(ear: Vector3) -> void:
	var inside := of.station.depth(ear) if of.station.is_there and ear.y > 8.0 and ear.y < 40.0 else -INF
	if inside < -25.0:
		_hall.stop()
		return
	# The hall lies before the tracks: the further out on the platforms, the quieter.
	var along := (ear - RailwayGround.corner).dot(RailwayGround.along)
	var quiet := SHEDS_DB * smoothstep(45.0, 110.0, along) + 2.5 * SHEDS_DB * smoothstep(150.0, 400.0, along) + ASLEEP_DB * (1.0 - smoothstep(4.5, 6.5, of.hour))
	_hall.volume_db = HALL_DB + quiet + minf(inside, 0.0)
	if not _hall.playing:
		_hall.play(randf() * _hall.stream.get_length())


## Gives the voices to the nearest trains. One that sounds already keeps its voice until it has faded out.
func _choose() -> void:
	for v in voices:
		v.wanted = false
	for n in VOICES:
		var best: Railway.Train = null
		for train in of.trains:
			if train.is_there and train.distance < (best.distance if best != null else HEAR) and not _sounds(train):
				best = train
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
			for p: AudioStreamPlayer3D in [free.roll] + free.fans:
				p.volume_db = SILENT
				p.play(randf() * p.stream.get_length())


func _sounds(train: Railway.Train) -> bool:
	for v in voices:
		if v.wanted and v.train == train:
			return true
	return false


func _follow(v: Voice, ear: Vector3, delta: float, look: bool) -> void:
	var train := v.train
	v.level = move_toward(v.level, 1.0 if v.wanted and train.is_there else 0.0, delta * 1.2)
	if v.level <= 0.0:
		if not v.wanted or not train.is_there:
			v.roll.stop()
			for p in v.fans:
				p.stop()
			v.train = null
		return
	if not train.is_there:
		return
	# The nearest place of the train.
	var way := train.platform * 2 + (0 if train.is_out else 1)
	var near := _nearest(train, ear)
	var at := near + Vector3.UP * 0.8
	var d := at.distance_to(ear)
	if look:
		_ray.from = ear
		_ray.to = at + Vector3.UP * 3.0
		var hit := camera.get_world_3d().direct_space_state.intersect_ray(_ray)
		v.blocked = not hit.is_empty() and not hit["collider"] is AnimatableBody3D      # its own cars are in no way
	v.shade = move_toward(v.shade, float(v.blocked), delta * 2.0)
	var common := linear_to_db(v.level) + BEHIND * v.shade
	var ahead := (of.place(way, train.s + 5.0) - of.place(way, train.s)).normalized() * (1.0 if train.is_out else -1.0)
	var bent := Sound.doppler(at, ahead * train.speed, ear, ear_velocity)
	var fast := maxf(train.speed / REFERENCE, 0.001)
	v.roll.position = at
	v.roll.volume_db = maxf(ROLL_DB + common + 10.0 * log(clampf(d, REACH, LINE) / REACH) / log(10.0) + 25.0 * log(fast) / log(10.0), SILENT)
	v.roll.pitch_scale = clampf(pow(fast, 0.5), 0.4, 1.7) * bent
	for k in 2:
		var p := v.fans[k]
		p.position = train.places[0 if k == 0 else Railway.CARS - 1].origin + Vector3.UP * 2.5
		p.volume_db = FANS_DB + common
		p.pitch_scale = (1.0 if k == 0 else 1.03) * bent
	_stand(v, at)


static func _nearest(train: Railway.Train, ear: Vector3) -> Vector3:
	var best := train.places[0].origin
	for i in Railway.CARS - 1:
		var p := Geometry3D.get_closest_point_to_segment(ear, train.places[i].origin, train.places[i + 1].origin)
		if p.distance_squared_to(ear) < best.distance_squared_to(ear):
			best = p
	return best


## At the platform: air when it has come to a stop, later the whistle, then the doors.
func _stand(v: Voice, at: Vector3) -> void:
	var t := v.train.t
	if absf(t - v.was) < 2.0:
		var closes := v.train.stay - Railway.CLOSES
		if v.was < AIR and t >= AIR:
			_single(v, at, "metro_air")
		elif v.was < closes - WHISTLES and t >= closes - WHISTLES:
			_single(v, at, "rail_whistle")
		elif v.was < closes + SHUTS and t >= closes + SHUTS:
			_single(v, at, "metro_shut")
	v.was = t


func _single(v: Voice, at: Vector3, title: String) -> void:
	v.single.stream = Sound.file(title)
	v.single.position = at + Vector3.UP
	v.single.volume_db = BEHIND * v.shade
	v.single.play()
	_note(title)


func _note(title: String) -> void:
	played.append(title)
	if played.size() > 12:
		played.pop_front()
