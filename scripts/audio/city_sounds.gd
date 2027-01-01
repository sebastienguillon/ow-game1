class_name CitySounds
extends Node
## The sounds of the city apart from the cars: distant traffic, leaves, the river, fountains, birds, bells, cafes,
## people's voices and footsteps.
##
## Where they come from is in assets/paris/sounds.bin, made by tools/paris/sounds.py. The files are made by
## tools/audio/city.py and recorded.py. Only what is near is ever looked at, and never more than a few dozen players
## sound at once. The invented city has no such file: there one hears distant traffic, sparrows and footsteps.

const FAR_TRAFFIC := Vector2(65.0, 260.0)       ## Cars this far away (m) are only heard as a rumble. Nearer ones have a CarVoice.
const RUMBLE_AT := 30.0                 ## How far from the listener its four sources are (m).
const RUMBLE_DB := -17.0
const PERCHES := 6                      ## Birds that sit and call at the same time.
const TREE_CELL := 25.0
const SWIFT_SPEED := 21.0
## At these hours the bells strike the hour, and at NOON and EVENING they ring out. Not every hour: one lasts a minute here.
const STRIKES := [0, 9, 15, 18, 21]
const RINGING := [12, 19]
const BELLS_REACH := 900.0              ## Towers further away are not heard (m).
const TOWERS := 4                       ## At most this many are.
const STEPS_REACH := 16.0               ## Of the people around (m).
const FLOORS := ["", "gravel", "grass"]
const SOFT_SHOES := ["man_sweater", "woman_casual", "woman_skirt", "woman_dress", "woman_blouse", "woman_asian"]

var camera: Camera3D
var traffic: TrafficManager
var peds: PedestrianManager
var guests: CafeGuests                  ## Null in the invented city.
var player: Player: set = _set_player
var passengers: Passengers              ## Null in the invented city. Their steps are heard below the ground, where the street is silent.
var hour := 12.0: set = _set_hour
var ear_velocity := Vector3.ZERO
var last_ms := 0.0                      ## Time spent in the last tick (profiling).
var played: Array[String] = []          ## The latest single sounds, for the tests.

var leaves := Loops.new()
var river := Loops.new()
var fountains := Loops.new()
var cafes := Loops.new()
var _cafe_seats := PackedFloat32Array()
var _rumble: Array[AudioStreamPlayer3D] = []
var _rumble_level := PackedFloat32Array([0.0, 0.0, 0.0, 0.0])
var _birds: Array[Bird] = []
var _tree_grid: SpatialGrid             ## Flat CSR grid of tree indices into `leaves`, for bird perches.
var _swifts: AudioStreamPlayer3D
var _swifts_way := Vector3.ZERO
var _until_swifts := 8.0
var _towers := PackedFloat32Array()     ## Place and note, four numbers each.
var _bells := {}                        ## Vector2i(tower, which of its bells) -> its player.
var _strokes: Array = []                ## [moment, tower, bell], in order.
var _clock := 0.0
var _singles: Array[AudioStreamPlayer3D] = []
var _next_single := 0
var _until_clink := 1.0
var _until_talk := 2.0
var _until_coffee := 12.0
var _until_cry := 0.0
var _reply := {}                        ## Who answers the guest that is talking.
var _wind := 0.5
var _airborne := false
var _tick := 0
var _rng := RandomNumberGenerator.new()
var _ray := PhysicsRayQueryParameters3D.new()


## Players for many places that sound all the time: the nearest ones are heard, and fade in and out.
class Loops:
	const CELL := 50.0
	var streams: Array[AudioStream] = []
	var which := PackedByteArray()          ## Which of the streams each place has.
	var strength := PackedFloat32Array()    ## Of each place, 0 to 1 or more.
	var gain := 1.0                         ## For all of them, as it changes with the hour or the wind.
	var hear := 40.0                        ## How far one hears them (m).
	var behind := -10.0                     ## With a building in between (dB).
	var players: Array[AudioStreamPlayer3D] = []
	var place := PackedInt32Array()         ## The place each player is at, or -1.
	var _volume := 0.0
	var _level := PackedFloat32Array()
	var _shade := PackedFloat32Array()
	var _blocked := PackedByteArray()
	var _places := PackedVector3Array()
	var _grid: SpatialGrid
	var _wanted := {}

	func open(parent: Node, places: PackedVector3Array, titles: Array, count: int, reach: float, hear_: float, volume: float) -> void:
		_places = places
		hear = hear_
		_volume = volume
		which.resize(places.size())
		strength.resize(places.size())
		strength.fill(1.0)
		for t: String in titles:
			streams.append(Sound.file(t))
		var n_streams := streams.size()
		for i in places.size():
			which[i] = i % n_streams
		_grid = SpatialGrid.from_vec3(places, CELL)
		for i in count:
			players.append(Sound.player_3d(parent, null, reach, hear_ * 1.3))
			place.append(-1)
			_level.append(0.0)
			_shade.append(0.0)
			_blocked.append(0)

	func where(i: int) -> Vector3:
		return _places[i]

	func level_of(i: int) -> float:
		return _level[i]

	## Finds the nearest places. One that sounds already stays unless another is clearly nearer.
	func choose(ear: Vector3) -> void:
		if _grid == null or _grid.cols == 0:
			return
		var near: Array = []
		var box := _grid.range_for(ear.x, ear.z, hear)
		var cols := _grid.cols
		var g_at := _grid.at
		var g_items := _grid.items
		for gz in range(box.z, box.w + 1):
			var row := gz * cols
			for gx in range(box.x, box.y + 1):
				var ci := row + gx
				for idx in range(g_at[ci], g_at[ci + 1]):
					var i := g_items[idx]
					var d := _places[i].distance_to(ear)
					if d < hear and strength[i] * gain > 0.02:
						near.append([d * (0.7 if _wanted.has(i) else 1.0), i])
		near.sort()
		_wanted.clear()
		for k in mini(near.size(), players.size()):
			_wanted[near[k][1]] = true
		for i: int in _wanted:
			if not place.has(i):
				var free := place.find(-1)
				if free < 0:
					break           # soon: another one is fading out
				place[free] = i
				_level[free] = 0.0
				_shade[free] = 0.0
				players[free].stream = streams[which[i]]
				players[free].position = _places[i]
				players[free].volume_db = -80.0
				players[free].play(randf() * players[free].stream.get_length())

	func step(delta: float, quick := 0.7) -> void:
		for k in players.size():
			var i := place[k]
			if i < 0:
				continue
			var goal := minf(strength[i] * gain, 2.0) if _wanted.has(i) else 0.0
			_level[k] = move_toward(_level[k], goal, delta * quick)
			_shade[k] = move_toward(_shade[k], float(_blocked[k]), delta * 2.0)
			if _level[k] <= 0.0 and goal <= 0.0:
				players[k].stop()
				place[k] = -1
			else:
				players[k].volume_db = _volume + linear_to_db(maxf(_level[k], 0.0001)) + behind * _shade[k]

	func shade(k: int, blocked: bool) -> void:
		_blocked[k] = int(blocked)


## A bird that has settled somewhere and calls for a while.
class Bird:
	var player: AudioStreamPlayer3D
	var kind := ""                  ## "" while there is none.
	var calls := 0                  ## Still to come.
	var wait := 0.0                 ## Until the next one (s).
	var pitch := 1.0
	var voice := 1                  ## The call it likes best.


func _ready() -> void:
	Sound.prepare()
	_rng.randomize()
	process_physics_priority = 11       # after everyone has moved
	_ray.collision_mask = Layers.WORLD
	for i in 4:
		var p := Sound.player_3d(self, Sound.file("hum"), RUMBLE_AT, 1000.0)
		p.attenuation_filter_cutoff_hz = 20500.0
		p.volume_db = -80.0
		_rumble.append(p)
	for i in PERCHES:
		var b := Bird.new()
		b.player = Sound.player_3d(self, null, 7.0, 130.0)
		b.player.attenuation_filter_cutoff_hz = 20500.0      # bird calls are high: the filter would swallow them
		_birds.append(b)
	_swifts = Sound.player_3d(self, null, 22.0, 220.0)
	_swifts.attenuation_filter_cutoff_hz = 20500.0
	for i in 16:
		_singles.append(Sound.player_3d(self, null, 3.0, 70.0))
	if peds != null:
		peds.startled.connect(_on_startled)
	if City.paris != null:
		_read_places(ParisMap.read("sounds.bin"))


func _read_places(d: Dictionary) -> void:
	_towers = d["bells"]
	var rows: PackedFloat32Array = d["trees"]
	var n_trees := rows.size() / 4
	var at := PackedVector3Array()
	var crowns := PackedFloat32Array()
	at.resize(n_trees)
	crowns.resize(n_trees)
	for i in n_trees:
		var k := i * 4
		at[i] = Vector3(rows[k], rows[k + 1], rows[k + 2])
		crowns[i] = clampf(rows[k + 3] / 4.0, 0.3, 1.2)
	_tree_grid = SpatialGrid.from_vec3(at, TREE_CELL)
	leaves.open(self, at, ["leaves"], 4, 5.0, 45.0, -17.0)
	leaves.strength = crowns
	leaves.behind = -6.0
	river.open(self, _points(d["shore"], 3), ["river"], 3, 4.0, 55.0, -9.0)
	rows = d["fountains"]
	fountains.open(self, _points(rows, 4), ["fountain", "trickle"], 2, 5.0, 90.0, -3.0)
	for i in rows.size() / 4:
		var loud := rows[i * 4 + 3]                    # 0: a drinking fountain
		fountains.which[i] = 0 if loud > 0.35 else 1
		fountains.strength[i] = maxf(loud, 0.18)
	rows = RailRoom.outside(d["cafes"], 4)
	cafes.open(self, _points(rows, 4), ["murmur_few1", "murmur_few2", "murmur_many1", "murmur_many2"], 4, 3.5, 48.0, -7.5)
	for i in rows.size() / 4:
		var seats := rows[i * 4 + 3]
		_cafe_seats.append(seats)
		cafes.which[i] = i % 2 + (2 if seats > 13.0 else 0)
		cafes.strength[i] = clampf(sqrt(seats / 14.0), 0.35, 1.6)


static func _points(rows: PackedFloat32Array, width: int) -> PackedVector3Array:
	var out := PackedVector3Array()
	for i in range(0, rows.size(), width):
		out.append(Vector3(rows[i], rows[i + 1], rows[i + 2]))
	return out


# --- Every tick ----------------------------------------------------------------------------------------------

func _physics_process(delta: float) -> void:
	var t0 := Time.get_ticks_usec()
	_tick += 1
	_clock += delta
	var ear := camera.global_position
	match _tick % 12:
		1:
			_wind = 0.62 + 0.38 * sin(_clock * 0.23) * sin(_clock * 0.081 + 1.0)
			leaves.gain = _wind
			leaves.choose(ear)
		3:
			river.choose(ear)
			fountains.choose(ear)
		5:
			cafes.gain = CafeGuests.busy(hour) if guests != null else 0.0
			cafes.choose(ear)
		7:
			_shade_loops(ear)
		9:
			_hear_traffic(ear)
	if _tick % 3 == 0:
		for l: Loops in [leaves, river, fountains, cafes]:
			l.step(delta * 3.0)
		_play_rumble(ear, delta * 3.0)
		_sing(delta * 3.0, ear)
		_serve(delta * 3.0, ear)
	_fly(delta, ear)
	_ring()
	_walk(ear)
	_until_cry -= delta
	last_ms = (Time.get_ticks_usec() - t0) * 0.001


func _shade_loops(ear: Vector3) -> void:
	for l: Loops in [leaves, river, fountains, cafes]:
		if l.players.is_empty():
			continue
		var k := (_tick / 12) % l.players.size()
		if l.place[k] >= 0:
			l.shade(k, _is_blocked(ear, l.where(l.place[k])))


func _is_blocked(ear: Vector3, at: Vector3) -> bool:
	_ray.from = ear
	_ray.to = at + Vector3.UP * 0.6
	return not camera.get_world_3d().direct_space_state.intersect_ray(_ray).is_empty()


## Plays a sound once, somewhere in the world.
func single(title: String, at: Vector3, volume_db := 0.0, spread := 0.05, bus := Sound.WORLD) -> void:
	var p := _singles[_next_single]
	if p.bus != bus:
		p.bus = bus
	_next_single = (_next_single + 1) % _singles.size()
	p.stream = Sound.file(title)
	p.position = at
	p.volume_db = volume_db
	p.pitch_scale = _rng.randf_range(1.0 - spread, 1.0 + spread)
	p.play()
	_note(title)


func _note(title: String) -> void:
	played.append(title)
	if played.size() > 200:
		played.pop_front()


# --- Distant traffic ---------------------------------------------------------------------------------------------

## How busy the city is at that hour, 0 to 1.
static func bustle(h: float) -> float:
	return clampf(minf(smoothstep(5.0, 8.5, h), 1.0 - 0.75 * smoothstep(20.0, 24.0, h)) + 0.25 * (1.0 - smoothstep(0.0, 2.5, h)), 0.0, 1.0)


## Listens in four directions: where more cars drive, it rumbles more.
func _hear_traffic(ear: Vector3) -> void:
	var sum := PackedFloat32Array([0.0, 0.0, 0.0, 0.0])
	if traffic != null:
		for ai in traffic.drivers:
			var way := ai.pos - ear
			var d := Vector2(way.x, way.z).length()
			if d > FAR_TRAFFIC.x and d < FAR_TRAFFIC.y and ai.speed > 1.5:
				var side := (0 if way.x > 0.0 else 1) if absf(way.x) > absf(way.z) else (2 if way.z > 0.0 else 3)
				sum[side] += 60.0 / d
	var all := 0.32 + 0.68 * bustle(hour)
	for i in 4:
		_rumble_level[i] = all * (0.45 + 0.55 * minf(sum[i] / 4.0, 1.0))


func _play_rumble(ear: Vector3, delta: float) -> void:
	for i in 4:
		var p := _rumble[i]
		p.position = ear + [Vector3.RIGHT, Vector3.LEFT, Vector3.BACK, Vector3.FORWARD][i] * RUMBLE_AT * 0.99
		var now := db_to_linear(p.volume_db - RUMBLE_DB)
		p.volume_db = linear_to_db(maxf(move_toward(now, _rumble_level[i], delta * 0.25), 0.0001)) + RUMBLE_DB
		if not p.playing:
			p.play(p.stream.get_length() * (i + _rng.randf()) * 0.25)
			p.pitch_scale = 0.94 + 0.04 * i


# --- Birds ---------------------------------------------------------------------------------------------------

## How much each kind sings at that hour, 0 to 1.
static func song(kind: String, h: float) -> float:
	match kind:
		"sparrow":
			return smoothstep(5.0, 6.0, h) * (1.0 - smoothstep(20.5, 21.3, h))
		"pigeon":
			return smoothstep(5.5, 7.0, h) * (1.0 - smoothstep(19.5, 20.5, h)) * 0.3
		"blackbird":
			# From before dawn, and again until dark.
			var dawn := smoothstep(3.6, 4.4, h) * (1.0 - smoothstep(7.0, 9.0, h))
			var dusk := smoothstep(18.0, 19.5, h) * (1.0 - smoothstep(21.4, 22.0, h))
			return maxf(maxf(dawn, dusk), 0.16 * smoothstep(8.0, 9.0, h) * (1.0 - smoothstep(18.0, 19.0, h)))
		"swifts":
			return maxf(smoothstep(7.5, 8.5, h) * (1.0 - smoothstep(10.0, 12.0, h)) * 0.6, maxf(smoothstep(17.0, 18.5, h) * (1.0 - smoothstep(20.8, 21.5, h)),
				0.2 * smoothstep(10.0, 12.0, h) * (1.0 - smoothstep(16.0, 17.0, h))))
	return 0.0


func _sing(delta: float, ear: Vector3) -> void:
	for b in _birds:
		if b.kind == "":
			b.wait -= delta
			if b.wait <= 0.0:
				b.wait = _rng.randf_range(0.8, 3.0)
				_settle(b, ear)
			continue
		b.wait -= delta
		if b.wait > 0.0:
			continue
		if b.calls <= 0 or b.player.position.distance_squared_to(ear) > 75.0 * 75.0:
			b.kind = ""
			b.wait = _rng.randf_range(1.0, 9.0)
			continue
		b.calls -= 1
		var title := b.kind
		var gap := 0.0
		match b.kind:
			"sparrow":
				title = "sparrow%d" % b.voice if _rng.randf() < 0.6 else Sound.pick("sparrow")
				gap = _rng.randf_range(0.28, 1.0) if _rng.randf() < 0.85 else _rng.randf_range(1.5, 4.0)
			"pigeon":
				title = Sound.pick(title)
				gap = _rng.randf_range(4.0, 10.0)
			"blackbird":
				title = Sound.pick(title)
				gap = _rng.randf_range(1.5, 4.0)
		b.player.stream = Sound.file(title)
		b.player.pitch_scale = b.pitch * _rng.randf_range(0.985, 1.015)
		b.player.play()
		b.wait = b.player.stream.get_length() + gap
		if b.kind == "sparrow":
			b.wait -= 0.1
		_note(title)


## Lets a bird settle near the listener, if one feels like it at this hour.
func _settle(b: Bird, ear: Vector3) -> void:
	var kind: String = ["sparrow", "sparrow", "sparrow", "blackbird", "blackbird", "pigeon"][_rng.randi_range(0, 5)]
	if _rng.randf() > song(kind, hour):
		return
	if kind == "blackbird" and _birds.any(func(o: Bird) -> bool: return o.kind == "blackbird" and o.player.position.distance_squared_to(ear) < 2500.0):
		return                  # each has a street or a corner of the park to itself
	var at := _perch(kind, ear)
	if at == Vector3.INF:
		return
	b.kind = kind
	b.player.position = at
	b.player.volume_db = {"sparrow": -11.0, "blackbird": -9.0, "pigeon": -10.0}[kind]
	b.pitch = _rng.randf_range(0.95, 1.05)
	b.voice = _rng.randi_range(1, Sound.count("sparrow"))
	b.calls = {"sparrow": _rng.randi_range(5, 28), "blackbird": _rng.randi_range(4, 12), "pigeon": _rng.randi_range(1, 3)}[kind]
	b.wait = _rng.randf_range(0.0, 1.0)


## A place for a bird 10 to 45 m away: in a tree, else on a gutter that one can see (not for blackbirds: they want a tree).
func _perch(kind: String, ear: Vector3) -> Vector3:
	if _tree_grid != null and _tree_grid.cols > 0:
		var c := Vector2i(floori(ear.x / TREE_CELL), floori(ear.z / TREE_CELL))
		for i in 5:
			var ci := _tree_grid.cell_index(c.x + _rng.randi_range(-2, 2), c.y + _rng.randi_range(-2, 2))
			if ci < 0:
				continue
			var lo := _tree_grid.at[ci]
			var hi := _tree_grid.at[ci + 1]
			if lo < hi:
				var p := leaves.where(_tree_grid.items[_rng.randi_range(lo, hi - 1)])
				var d := p.distance_to(ear)
				if d > 9.0 and d < 48.0:
					return p
	if kind == "blackbird":
		return Vector3.INF
	for i in 3:
		var a := _rng.randf() * TAU
		var p := ear + Vector3(cos(a), 0.0, sin(a)) * _rng.randf_range(10.0, 30.0)
		p.y = City.ground_height(p.x, p.z) + _rng.randf_range(5.0, 18.0)
		if not _is_blocked(ear, p):
			return p
	return Vector3.INF


## Swifts race over the roofs.
func _fly(delta: float, ear: Vector3) -> void:
	if _swifts.playing:
		_swifts.position += _swifts_way * delta
		_swifts.pitch_scale = Sound.doppler(_swifts.position, _swifts_way, ear, ear_velocity)
		return
	_until_swifts -= delta
	if _until_swifts > 0.0:
		return
	_until_swifts = _rng.randf_range(14.0, 50.0)
	if _rng.randf() > song("swifts", hour):
		return
	var a := _rng.randf() * TAU
	_swifts_way = Vector3(cos(a), 0.0, sin(a)) * SWIFT_SPEED
	var title := Sound.pick("swifts")
	_swifts.stream = Sound.file(title)
	_swifts.position = ear - _swifts_way * 1.6 + _swifts_way.cross(Vector3.UP).normalized() * _rng.randf_range(-25.0, 25.0)
	_swifts.position.y = maxf(ear.y, 0.0) + _rng.randf_range(20.0, 32.0)
	_swifts.volume_db = -14.0
	_swifts.play()
	_note(title)


# --- Bells ---------------------------------------------------------------------------------------------------

func _set_hour(h: float) -> void:
	var before := hour
	hour = h
	if is_node_ready() and floori(before) != floori(h) and _tick > 0:
		_toll(floori(h))


## The towers around strike the hour or ring. Their clocks don't quite agree, and sound takes its time.
func _toll(h: int) -> void:
	if not (h in STRIKES or h in RINGING):
		return
	_strokes.clear()
	var ear := camera.global_position
	var near: Array = []
	for t in _towers.size() / 4:
		var d := _tower(t).distance_to(ear)
		if d < BELLS_REACH and (h > 0 or t == 0):        # at midnight only the first, Notre-Dame
			near.append([d, t])
	near.sort()
	for q: Array in near.slice(0, TOWERS):
		var t: int = q[1]
		var note := _towers[t * 4 + 3]
		var apart := clampf(2.5 - note * 0.0022, 1.5, 2.2)          # big bells take longer
		var at := _clock + fmod(t * 3.7, 9.0) + float(q[0]) / Sound.SPEED
		if h in STRIKES:
			for k in (h % 12 if h % 12 > 0 else 12):
				_strokes.append([at + k * apart, t, 0])
			continue
		_swing(t, at, apart)
	_strokes.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])


## Each bell has its own beat, so the pattern keeps changing.
func _swing(t: int, at: float, apart: float) -> void:
	for bell in 3:
		var beat := apart * [0.94, 0.84, 0.76][bell] as float
		var moment := at + bell * 1.9
		while moment < at + 24.0 - bell * 1.2:
			_strokes.append([moment, t, bell])
			moment += beat * _rng.randf_range(0.985, 1.015)


## The bells of the nearest tower ring out, whatever the time.
func ring_nearest() -> void:
	var ear := camera.global_position
	var best := -1
	for t in _towers.size() / 4:
		if best < 0 or _tower(t).distance_squared_to(ear) < _tower(best).distance_squared_to(ear):
			best = t
	if best < 0:
		return
	_strokes.clear()
	_swing(best, _clock + _tower(best).distance_to(ear) / Sound.SPEED, clampf(2.5 - _towers[best * 4 + 3] * 0.0022, 1.5, 2.2))
	_strokes.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])


func _tower(t: int) -> Vector3:
	return Vector3(_towers[t * 4], _towers[t * 4 + 1], _towers[t * 4 + 2])


func _ring() -> void:
	while not _strokes.is_empty() and _strokes[0][0] <= _clock:
		var s: Array = _strokes.pop_front()
		var key := Vector2i(s[1], s[2])
		if not _bells.has(key):
			var note: float = _towers[key.x * 4 + 3] * [1.0, 1.1225, 1.26][key.y]
			var size := "great" if note < 220.0 else ("church" if note < 340.0 else "small")
			var p := Sound.player_3d(self, Sound.file("bell_" + size), 75.0, BELLS_REACH * 1.3)
			p.position = _tower(key.x)
			p.pitch_scale = note / {"great": 185.0, "church": 262.0, "small": 415.0}[size]
			p.volume_db = -1.0 - 2.5 * key.y
			p.max_db = -5.0                 # right below the tower
			p.max_polyphony = 7             # a stroke still sounds when the next ones fall
			_bells[key] = p
		(_bells[key] as AudioStreamPlayer3D).play()
		_note("bell%d" % key.x)


# --- At the cafe ---------------------------------------------------------------------------------------------

## Cups, spoons and chairs, the coffee machine, and what the guests nearby say.
func _serve(delta: float, ear: Vector3) -> void:
	if guests == null:
		return
	_until_clink -= delta
	_until_talk -= delta
	_until_coffee -= delta
	if _until_clink > 0.0 and _until_talk > 0.0:
		return
	var nearest := -1
	var least := 24.0
	for k in cafes.players.size():
		if cafes.place[k] >= 0 and cafes.level_of(k) > 0.1:
			var d := cafes.where(cafes.place[k]).distance_to(ear)
			if d < least:
				least = d
				nearest = cafes.place[k]
	if _until_clink <= 0.0:
		if nearest < 0:
			_until_clink = 1.0
		else:
			var full := _cafe_seats[nearest] * cafes.gain
			_until_clink = _rng.randf_range(0.4, 1.6) * clampf(22.0 / maxf(full, 1.0), 0.8, 5.0)
			var at := cafes.where(nearest) + Vector3(_rng.randf_range(-3.0, 3.0), 0.75, _rng.randf_range(-3.0, 3.0))
			if _until_coffee <= 0.0:
				_until_coffee = _rng.randf_range(18.0, 50.0)
				single(["steam", "knock"].pick_random(), at, -16.0)
			else:
				single(Sound.pick(["cup", "cup", "cup", "plate", "glass", "spoon", "chair"].pick_random()), at, _rng.randf_range(-13.0, -4.0), 0.12)
	if _until_talk <= 0.0:
		_talk(ear)


## Someone at a table nearby says something, and often gets an answer.
func _talk(ear: Vector3) -> void:
	_until_talk = _rng.randf_range(1.5, 6.0)
	var talking := guests.talkers()
	if talking.is_empty():
		return
	var who: Dictionary = talking.pick_random()
	if not _reply.is_empty():
		who = _reply
		_reply = {}
	elif _rng.randf() < 0.65:
		var others := talking.filter(func(o: Dictionary) -> bool: return o != who and (o["at"] as Vector3).distance_to(who["at"]) < 2.2)
		if not others.is_empty():
			_reply = others.pick_random()
	if (who["at"] as Vector3).distance_to(ear) > 16.0:
		return
	var title := Sound.pick("talk_w" if who["woman"] else "talk_m")
	if title in played.slice(-14):
		return
	single(title, who["at"], -6.0, 0.03)
	_until_talk = Sound.file(title).get_length() + (_rng.randf_range(0.1, 0.6) if not _reply.is_empty() else _rng.randf_range(1.0, 7.0))


## A car comes at someone, or hits them.
func _on_startled(at: Vector3, woman: bool, hurt: bool) -> void:
	if camera == null or at.distance_to(camera.global_position) > 60.0 or (_until_cry > 0.0 and not hurt):
		return
	_until_cry = _rng.randf_range(0.5, 1.6)
	single(Sound.pick("cry_w" if woman else "cry_m"), at + Vector3.UP * 1.5, -2.0, 0.04)


## A driver whose car has just been taken calls after the thief.
func robbed(at: Vector3) -> void:
	get_tree().create_timer(_rng.randf_range(0.7, 1.2), false).timeout.connect(func() -> void: single(Sound.pick("cry_thief"), at + Vector3.UP * 1.5, 1.0, 0.04))


func _set_player(p: Player) -> void:
	if player != null and is_instance_valid(player) and player.bumped.is_connected(_on_player_bumped):
		player.bumped.disconnect(_on_player_bumped)
	player = p
	if player != null and not player.bumped.is_connected(_on_player_bumped):
		player.bumped.connect(_on_player_bumped)


## Soft physical thud when the player runs abruptly into a car or wall.
func _on_player_bumped(at: Vector3, strength: float, _on_vehicle: bool) -> void:
	var vol := lerpf(-14.0, -6.0, clampf(strength / 1.3, 0.0, 1.0))
	single("bump", at, vol, 0.08)


# --- Footsteps -----------------------------------------------------------------------------------------------

func _walk(ear: Vector3) -> void:
	var below := passengers != null and passengers.trains.tunnel.inside
	if player != null and player.is_inside_tree():
		if _airborne and player.grounded:
			_step(player.visual, player.global_position, 3.0, below)
			player.visual.stepped()
		elif player.visual.stepped() and player.grounded:
			_step(player.visual, player.global_position, 0.0, below)
		_airborne = not player.grounded
	if below:
		for p: Person in passengers.view.near():
			if p.stepped() and p.position.distance_squared_to(ear) < STEPS_REACH * STEPS_REACH:
				_step(p, p.position, -3.0, true)
		return
	if peds != null:
		for p: Person in peds.people_near():
			if p.stepped() and p.position.distance_squared_to(ear) < STEPS_REACH * STEPS_REACH:
				_step(p, p.position, -3.0)


## `below`: in a station below the ground, all of it asphalt, whatever grows above.
func _step(p: Person, at: Vector3, more: float, below := false) -> void:
	var what: String = FLOORS[floor_at(at)] if not below else ""
	if what == "":
		what = "soft" if p.who in SOFT_SHOES else "sole"
	var hard: float = {"walk": 0.0, "brisk": 1.0, "jog": 3.0, "sprint": 4.0}.get(p.clip, 1.0)
	single(Sound.pick("step_" + what), at, hard + more + _rng.randf_range(-1.5, 1.5), 0.05, Sound.TRAINS if below else Sound.WORLD)


## What one walks on there: 0 stone or asphalt, 1 gravel, 2 grass.
func floor_at(p: Vector3) -> int:
	return City.paris.floor_at(p) if City.paris != null else ParisMap.STONE
