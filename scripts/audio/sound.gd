class_name Sound
extends RefCounted
## Where the sound files are and how they reach the speakers.
##
## The files in assets/sounds are made by the scripts in tools/audio. Everything in the world plays on
## the bus "World", which adds a trace of echo from the streets; "Master" carries the player's volume
## and catches peaks. The trains have a bus of their own: whoever sits in one hears the streets through its walls.

const FOLDER := "res://assets/sounds/"
const WORLD := &"World"
const TRAINS := &"Trains"
const SPEED := 343.0            ## Of sound (m/s).


static var _files := {}
static var _counts := {}
static var _picked := {}
static var _aboard := Vector2.ZERO      ## See in_train.


## A missing one leaves whatever needs it silent. Usually Godot has not imported it yet: play.cmd and run_tests.cmd see to that.
static func file(title: String) -> AudioStreamWAV:
	if not _files.has(title):
		push_error("The sound \"%s\" is missing. Start the game with play.cmd, or run Godot with --headless --import." % title)
		_files[title] = null            # once is enough
	return _files[title]


## One of the files title1, title2... Never the same twice in a row.
static func pick(title: String) -> String:
	var n := count(title)
	var i := randi_range(1, n)
	if n > 1 and i == _picked.get(title, 0):
		i = i % n + 1
	_picked[title] = i
	return title + str(i)


## How many files title1, title2... there are.
static func count(title: String) -> int:
	if not _counts.has(title):
		var n := 0
		while _files.has(title + str(n + 1)):
			n += 1
		_counts[title] = n
	return _counts[title]


## Loads all sounds (reading them during play would make the game stutter) and makes the buses.
static func prepare() -> void:
	if _files.is_empty():
		var titles := ResourceLoader.list_directory(FOLDER)
		for i in titles.size():
			var title := titles[i]
			MetroTicket.tell(i, titles.size())
			if title.ends_with(".wav"):
				_files[title.get_basename()] = load(FOLDER + title)
	if AudioServer.get_bus_index(WORLD) < 0:
		var limiter := AudioEffectHardLimiter.new()
		limiter.ceiling_db = -0.5
		AudioServer.add_bus_effect(0, limiter)
		AudioServer.add_bus()
		var bus := AudioServer.bus_count - 1
		AudioServer.set_bus_name(bus, WORLD)
		AudioServer.set_bus_send(bus, &"Master")
		var street := AudioEffectReverb.new()
		street.room_size = 0.55
		street.damping = 0.75
		street.spread = 0.8
		street.hipass = 0.25
		street.predelay_msec = 45.0
		street.predelay_feedback = 0.2
		street.wet = 0.09
		street.dry = 1.0
		AudioServer.add_bus_effect(bus, street)
		AudioServer.add_bus_effect(bus, AudioEffectLowPassFilter.new())
		AudioServer.set_bus_effect_enabled(bus, 1, false)
		AudioServer.add_bus()
		bus += 1
		AudioServer.set_bus_name(bus, TRAINS)
		AudioServer.set_bus_send(bus, &"Master")
		var tunnel := AudioEffectReverb.new()
		tunnel.room_size = 0.62
		tunnel.damping = 0.6
		tunnel.spread = 0.7
		tunnel.hipass = 0.15
		tunnel.predelay_msec = 15.0
		tunnel.predelay_feedback = 0.1
		tunnel.wet = 0.0
		tunnel.dry = 1.0
		AudioServer.add_bus_effect(bus, tunnel)
		AudioServer.add_bus_effect(bus, AudioEffectLowPassFilter.new())
		for k in 2:
			AudioServer.set_bus_effect_enabled(bus, k, false)
	apply_volume()


## What the player hears in a train: `shut` is 1 in one with its doors closed and 0 outside, `dark` is 1 in a tunnel. The streets get quiet and dull, the train itself a little.
static func in_train(shut: float, dark: float) -> void:
	if _aboard.is_equal_approx(Vector2(shut, dark)):
		return
	_aboard = Vector2(shut, dark)
	var bus := AudioServer.get_bus_index(WORLD)
	if bus < 0:
		return
	AudioServer.set_bus_volume_db(bus, -9.0 * shut - 45.0 * dark)
	AudioServer.set_bus_effect_enabled(bus, 1, shut > 0.01)
	(AudioServer.get_bus_effect(bus, 1) as AudioEffectLowPassFilter).cutoff_hz = 18000.0 * pow(900.0 / 18000.0, shut)
	bus = AudioServer.get_bus_index(TRAINS)
	AudioServer.set_bus_effect_enabled(bus, 0, dark > 0.01)
	(AudioServer.get_bus_effect(bus, 0) as AudioEffectReverb).wet = 0.20 * dark
	AudioServer.set_bus_effect_enabled(bus, 1, shut > 0.01)
	(AudioServer.get_bus_effect(bus, 1) as AudioEffectLowPassFilter).cutoff_hz = 18000.0 * pow(3400.0 / 18000.0, shut)


## Sets the volume the player chose. Half way up sounds about half as loud.
static func apply_volume() -> void:
	var part := clampf(Settings.volume / 100.0, 0.0, 1.0)
	AudioServer.set_bus_mute(0, part <= 0.0)
	AudioServer.set_bus_volume_db(0, linear_to_db(maxf(part * part, 0.0001)))


## A player for a place in the world. Within `reach` meters it is at full volume.
static func player_3d(parent: Node, stream: AudioStream, reach: float, farthest: float) -> AudioStreamPlayer3D:
	var p := AudioStreamPlayer3D.new()
	p.stream = stream
	p.bus = WORLD
	p.unit_size = reach
	p.max_distance = farthest
	p.max_db = 0.0
	p.area_mask = 0             # no reverb zones, so no searching for them
	p.panning_strength = 0.8
	p.attenuation_filter_cutoff_hz = 5000.0
	p.attenuation_filter_db = -18.0
	p.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	parent.add_child(p)
	return p


## The change in pitch when the source and the listener move (Doppler).
static func doppler(at: Vector3, velocity: Vector3, ear: Vector3, ear_velocity: Vector3) -> float:
	var way := ear - at
	var d := way.length()
	if d < 1.0:
		return 1.0
	way /= d
	return clampf((SPEED - ear_velocity.dot(way)) / (SPEED - velocity.dot(way)), 0.7, 1.4)
