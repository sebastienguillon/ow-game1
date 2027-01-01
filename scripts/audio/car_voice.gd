class_name CarVoice
extends Node3D
## What one car sounds like: its engine, and its tires rolling and sliding.
##
## The engine is a set of loops for different engine speeds, on and off the throttle, made by
## tools/audio/engines.py. They all play all the time, in step, and the ones that fit the engine speed are
## turned up. Every loop turns at REFERENCE rpm at pitch 1.

const REFERENCE := 1500.0
const SILENT := -80.0
const REACH := 7.0              ## Meters within which the player's car is at full volume...
const REACH_TRAFFIC := 10.0     ## ...and the others.
const FARTHEST := 95.0

var driver: AIDriver = null     ## Whose car this is...
var vehicle: Vehicle = null     ## ...or the player's car.
var kind := ""
var sound_set := ""
var horn_set := ""
var siren_set := ""
var door_set := ""
var starter_set := ""
var drivetrain: Drivetrain
var level := 0.0                ## Fades the voice in and out, 0..1.
var leaving := false            ## Fading out, then free for another car.
var blocked := false            ## A building stands between the car and the listener.
var velocity := Vector3.ZERO
var _behind := 0.0              ## `blocked`, smoothed.
var _muffled := -1.0            ## The `_behind` the filters are set for.
var _full := false              ## Uses all loops: only for the player's car.
var _streams := {}              ## Kind -> AudioStreamSynchronized
var _speeds := PackedFloat32Array()
var _gains := PackedFloat32Array()      ## Of each loop, as last set.
var _at := -1                   ## The loops heard are those of _speeds[_at] and the next one.
var _engine_loops: AudioStreamSynchronized
var _engine: AudioStreamPlayer3D
var _road: AudioStreamPlayer3D
var _skid: AudioStreamPlayer3D
var _reverse: AudioStreamPlayer3D
var _slide := 0.0
var _skid_bias := 0.0           ## Lower for dragging a wheel, higher for spinning it.
var _pitch_trim := 1.0          ## Subtle per-car pitch character around the family loop.
var _tone_hz := 5000.0          ## Per-car brightness cutoff when unoccluded.
var _crackle := 0.0             ## Overrun exhaust pop intensity (0 = quiet, 1 = exotic).
var _prev_effort := 0.0
var _overrun := 0.0
var _pop_cd := 0.0
var last_speed := 0.0           ## At the last tick on rails.
var _throttle := 0.0
var _age := randf() * 100.0


func _init(full := false) -> void:
	_full = full


func _ready() -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	var reach := REACH if _full else REACH_TRAFFIC
	_engine = Sound.player_3d(self, null, reach, FARTHEST)
	_road = Sound.player_3d(self, Sound.file("roll"), reach, FARTHEST)
	_skid = Sound.player_3d(self, Sound.file("skid"), reach, FARTHEST)
	if _full:
		_reverse = Sound.player_3d(self, Sound.file("reverse"), reach, 40.0)
	for car: String in VehicleFactory.PRESETS:
		var preset := VehicleFactory.preset_of(car)
		var samples: String = preset.get("sound", car)
		if not _streams.has(samples):
			_streams[samples] = _engine_stream(samples, preset["loops"])


func players() -> Array[AudioStreamPlayer3D]:
	var out: Array[AudioStreamPlayer3D] = [_engine, _road, _skid]
	if _reverse != null:
		out.append(_reverse)
	return out


func in_use() -> bool:
	return kind != ""


func take(car_kind: String, ai: AIDriver, v: Vehicle, speed: float) -> void:
	kind = car_kind
	driver = ai
	vehicle = v
	_behind = 0.0
	_muffled = -1.0
	var preset := VehicleFactory.preset_of(kind)
	_speeds = PackedFloat32Array(preset["loops"])
	drivetrain = Drivetrain.new(preset)
	drivetrain.settle(speed)
	level = 0.0
	leaving = false
	last_speed = speed
	_throttle = 0.0
	_slide = 0.0
	_skid_bias = 0.0
	sound_set = preset.get("sound", kind)
	horn_set = preset.get("horn", sound_set)
	siren_set = preset.get("siren", horn_set)
	door_set = preset.get("door", sound_set)
	starter_set = preset.get("starter", sound_set)
	_pitch_trim = float(preset.get("pitch", 1.0))
	_tone_hz = float(preset.get("tone", 5000.0))
	_crackle = float(preset.get("crackle", 0.0))
	_prev_effort = 0.0
	_overrun = 0.0
	_pop_cd = 0.0
	_engine_loops = _streams[sound_set]
	_engine.stream = _engine_loops
	_gains.resize(_engine_loops.stream_count)
	_gains.fill(0.0)
	_at = -1
	for i in _gains.size():
		_engine_loops.set_sync_stream_volume(i, SILENT)
	_mix(drivetrain.rpm, 0.0)
	_engine.volume_db = SILENT
	_engine.play(randf() * 1.5)


func drop() -> void:
	kind = ""
	driver = null
	vehicle = null
	_engine.stop()
	_road.stop()
	_skid.stop()
	if _reverse != null:
		_reverse.stop()


func _engine_stream(engine: String, speeds: Array) -> AudioStreamSynchronized:
	var s := AudioStreamSynchronized.new()
	var count := speeds.size() if _full else speeds.size() - 1      # traffic never revs that high
	s.stream_count = count * 2 - 1
	s.set_sync_stream(0, Sound.file(engine + "_idle"))
	for k in range(1, count):
		s.set_sync_stream(k * 2 - 1, Sound.file("%s_on%d" % [engine, k]))
		s.set_sync_stream(k * 2, Sound.file("%s_off%d" % [engine, k]))
	return s


## One tick, once `position` and `velocity` are set. `pitch`: from Doppler; `slide`: 0..1.
func play(delta: float, speed: float, throttle: float, backwards: bool, airborne: bool, slide: float, pitch: float) -> void:
	_age += delta
	var player := _full and vehicle != null and vehicle.occupied
	drivetrain.step(delta, speed, throttle, backwards, airborne, vehicle.wheelspin_speed() if player else 0.0)
	level = move_toward(level, 0.0 if leaving else 1.0, delta * (6.0 if leaving else 5.0))
	_behind = move_toward(_behind, 1.0 if blocked else 0.0, delta * 3.0)
	var muffled := -9.0 * _behind
	if _behind != _muffled:
		_muffled = _behind
		_engine.attenuation_filter_cutoff_hz = lerpf(_tone_hz, 700.0, _behind)
		_road.attenuation_filter_cutoff_hz = lerpf(5000.0, 700.0, _behind)

	# An engine never runs quite evenly.
	var calm := 1.0 - drivetrain.effort
	var rpm := drivetrain.rpm * (1.0 + calm * (0.007 * sin(_age * 6.3) + 0.006 * sin(_age * 2.17)))
	_mix(rpm, drivetrain.effort)
	_engine.pitch_scale = maxf(rpm / REFERENCE * _pitch_trim * pitch, 0.05)
	var turning := clampf(rpm / drivetrain.idle, 0.0, 1.0)
	_engine.volume_db = linear_to_db(maxf(level * turning * turning, 0.0001)) + muffled

	var fast := absf(speed)
	loop(_road, pow(fast / 30.0, 1.4) * level * (0.0 if airborne else 1.0), muffled)
	_road.pitch_scale = (0.62 + 0.38 * fast / 20.0) * pitch
	if _full and airborne:
		_slide = 0.0
		_skid_bias = 0.0
	else:
		_slide = lerpf(_slide, slide, 1.0 - exp(-(22.0 if slide > _slide else 9.0) * delta))
		if player and vehicle.tires != null:
			# One continuous loop. Blend the three kinds of slip when braking or accelerating in a corner.
			var tires := vehicle.tires
			var total := tires.brake + tires.corner + tires.power
			if total > 0.0:
				var bias := (0.24 * tires.power - 0.21 * tires.brake) / total
				_skid_bias = lerpf(_skid_bias, bias, 1.0 - exp(-18.0 * delta))
			elif _slide < 0.22:
				_skid_bias = 0.0
	var squeal := pow(clampf((_slide - 0.22) / 0.78, 0.0, 1.0), 1.5)
	loop(_skid, squeal * level, muffled)
	if _skid.playing:
		_skid.pitch_scale = (0.92 + 0.14 * squeal + 0.003 * fast) * (1.0 + _skid_bias) * pitch
	if _reverse != null:
		var rev := clampf(fast / 8.0, 0.0, 1.0) if backwards and fast > 0.35 else 0.0
		loop(_reverse, rev * 0.45 * level, muffled)
		if _reverse.playing:
			_reverse.pitch_scale = clampf(0.55 + fast * 0.09, 0.55, 1.65) * pitch


## Returns 0..1 when the player's car should emit an overrun exhaust pop on throttle lift-off.
func pop_intensity(delta: float, throttle: float) -> float:
	if _crackle <= 0.0 or drivetrain == null or not drivetrain.running or drivetrain.cranking > 0.0:
		_prev_effort = 0.0
		_overrun = 0.0
		return 0.0
	var rev_share := drivetrain.rpm / drivetrain.redline
	if _prev_effort > 0.32 and throttle < 0.08 and rev_share > 0.40:
		_overrun = randf_range(0.55, 1.15)
	if throttle > 0.15:
		_overrun = 0.0
	_prev_effort = drivetrain.effort
	_pop_cd = maxf(_pop_cd - delta, 0.0)
	_overrun = maxf(_overrun - delta, 0.0)
	if _overrun > 0.0 and _pop_cd <= 0.0 and rev_share > 0.32:
		if randf() < delta * (3.0 + 6.5 * _crackle * rev_share):
			_pop_cd = randf_range(0.11, 0.28)
			return clampf(_crackle * rev_share, 0.2, 1.0)
	return 0.0


## Pitch scaling for overrun pops so a big V8 burbles deeper than a high-revving flat-plane V8.
func pop_pitch() -> float:
	match sound_set:
		"flatv8": return 1.24
		"v12": return 1.12
		"v8sport": return 0.80
		"inline6": return 1.08
		"twin500", "flat4": return 1.15
		_: return 1.0


## The throttle a car on rails would need for the way its speed changes.
func guess_throttle(delta: float, speed: float) -> float:
	var push := (speed - last_speed) / delta
	last_speed = speed
	var need := 0.0
	if push > -0.4 and speed > 0.3:
		need = clampf(0.16 + speed * 0.008 + push * 0.2, 0.0, 1.0)
	_throttle = lerpf(_throttle, need, 1.0 - exp(-6.0 * delta))
	return _throttle


## Plays a loop at `gain`, or stops it when it cannot be heard.
static func loop(p: AudioStreamPlayer3D, gain: float, extra_db: float) -> void:
	if gain < 0.012:
		if p.playing:
			p.stop()
		return
	p.volume_db = linear_to_db(gain) + extra_db
	if not p.playing:
		p.play(randf() * 2.0)


## Sets the volumes of the engine loops. Only two speeds are heard at a time: the ones around `rpm`.
func _mix(rpm: float, work: float) -> void:
	var at := 0
	while at < _gains.size() / 2 - 1 and rpm > _speeds[at + 1]:
		at += 1
	var t := clampf(log(maxf(rpm, 1.0) / _speeds[at]) / log(_speeds[at + 1] / _speeds[at]), 0.0, 1.0)
	var on := minf(work * 1.1, 1.0)
	var lower := cos(t * PI * 0.5)
	var upper := sin(t * PI * 0.5)
	if at != _at:
		if _at >= 0:
			_set_gain(maxi(_at * 2 - 1, 0), 0.0)
			_set_gain(_at * 2, 0.0)
			_set_gain(_at * 2 + 1, 0.0)
			_set_gain(_at * 2 + 2, 0.0)
		_at = at
	if at == 0:
		_set_gain(0, lower)
	else:
		_set_gain(at * 2 - 1, lower * sqrt(on))
		_set_gain(at * 2, lower * sqrt(1.0 - on))
	_set_gain(at * 2 + 1, upper * sqrt(on))
	_set_gain(at * 2 + 2, upper * sqrt(1.0 - on))


func _set_gain(loop_index: int, gain: float) -> void:
	if absf(gain - _gains[loop_index]) > 0.004 or (gain == 0.0 and _gains[loop_index] != 0.0):
		_gains[loop_index] = gain
		_engine_loops.set_sync_stream_volume(loop_index, linear_to_db(gain) if gain > 0.0 else SILENT)
