class_name TrainRide
extends Node
## Riding a train: the player walks in where the doors stand open, walks about or sits down, looks out, and gets off at any station that is open.
##
## No train has a body for the physics. Aboard, the player is a place in a car's own axes (`at`: x to its right, y above the rails, z towards its rear), and moves there among a few rectangles:
## walls, benches, poles. That costs next to nothing, and no bend, bump or tunnel can throw them out. Whoever is not aboard is kept out of the trains the same way: pushed back onto the platform,
## or, on the tracks, aside into the gap between them.
##
## Its tick comes after those of the player and the trains (process_physics_priority).

const FLOOR := 1.18                       ## Of a car, above the rails.
const PLATFORM := 0.89                    ## The same for the platforms, in the car's axes.
const WALL := 1.12                        ## From the middle to the inner side of a wall,
const ENDED := -2                         ## Instead of a station: they were told that this was the last.
const SEAT_UP := 0.02                     ## The bench is a little lower than the chairs that people sit on elsewhere.
const BODY := 0.20                        ## Half as wide as somebody who squeezes past.
const OUT := 1.50                         ## Beyond this they stand on the platform.
const THROUGH := 1.5                      ## So fast somebody goes on through a wall between the tracks that a train has pushed them into (m/s).
const KERB := RailStation.EDGE + 0.2      ## No closer to the middle of the line may somebody stand on a platform while a train is there (m).
const AISLE := 0.13                       ## Between the benches one has to walk so close to the middle.
const HIT := 3.0                          ## A train slower than this only pushes (m/s).
const NEAR := 60.0                        ## Trains further away than this can't touch anybody (m).
const LAMPS := 0.9
const RISE := 2.0                         ## Up or down the step at the door (m/s).
const GETS_UP := 1.8                      ## From a bench into the aisle (m/s).

enum { SHOULDER, EYES, OUTSIDE }          ## Views, see CameraRig.

const HINTS := 9.0                        ## So long the keys are shown after one got in (s).

var game: Node
var player: Player
var trains: Trains
var rig: CameraRig
var passengers: Passengers                ## Null in some tests.
var train: Trains.Train                   ## The one the player is in, or null.
var car := 0
var kind: TrainKind:                      ## Its sizes.
	get:
		return train.line.kind
var at := Vector3.ZERO                    ## Where their feet are in the car.
var seat := Vector3.INF                   ## Where they sit, or INF.
var rises := Vector3.INF                  ## Where they stand in a moment, while they get up from it.
var view := SHOULDER
var frame := Transform3D.IDENTITY         ## Of the car in this tick,
var frame_was := Transform3D.IDENTITY     ## and in the last one.
var at_was := Vector3.ZERO
var changed := 0                          ## Counts how often the car's axes turned round while nothing moved, see _turn_round.
var platform := Vector2i(-1, 0)           ## The station (-1: none) and the direction of the platform that the player stands on.
var platform_line: RailLine

var _velocity := Vector3.ZERO             ## In the car's axes.
var _heading := 0.0                       ## The same.
var _direction := 0
var _run := 0.0
var _since := 0.0                         ## They got in (s).
var _told := -1                           ## The station that the player was told about last.
var bodies: TrainBodies                   ## Knows the trains beside the player's car.
var _beside: Array[Trains.Train] = []     ## Those close by, while the player is on foot.
var _pushed := Vector3.ZERO               ## Where to the last train has pushed somebody on the tracks.
var _lamps: Array[OmniLight3D] = []       ## In the car, for whoever is in it. The walls of the trains shine by themselves.
var _shut := 0.0                          ## How much of the streets the car keeps out, for the ear.
var _hint := ""
var _hint_age := INF


func _init() -> void:
	process_physics_priority = 10


func aboard() -> bool:
	return train != null


func _physics_process(delta: float) -> void:
	_hint_age += delta
	if train != null:
		_ride(delta)
	elif player.is_inside_tree() and player.is_physics_processing():
		_keep_out(delta)


## The lamps of the car go with it, and make up for the daylight.
func _process(delta: float) -> void:
	_shut = move_toward(_shut, 0.0 if train == null else 1.0 - 0.55 * train.open, delta * 2.0)
	Sound.in_train(_shut, trains.tunnel.dark)
	if _lamps.is_empty():
		if train == null and (passengers == null or passengers.looked_at == null):
			return
		for k in 2:
			var l := OmniLight3D.new()
			l.light_color = Color(1.0, 0.95, 0.80)
			l.omni_range = 5.5
			l.omni_attenuation = 1.2
			l.light_specular = 0.2
			l.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
			add_child(l)
			_lamps.append(l)
	# Without the player in it, the car that they stand beside.
	var beside := passengers.looked_at if train == null and passengers != null else null
	var f := frame_was.interpolate_with(frame, Engine.get_physics_interpolation_fraction()) if train != null else (Trains.frame_of(beside, passengers.looked_car) if beside != null else Transform3D.IDENTITY)
	var middle := clampf(at.z if train != null else ((f.affine_inverse() * passengers.here()).z if beside != null else 0.0), -4.0, 4.0)
	for k in 2:
		_lamps[k].visible = train != null or beside != null
		if _lamps[k].visible:
			_lamps[k].light_energy = lerpf(0.10, LAMPS, maxf(game.tod.night, trains.tunnel.dark))
			_lamps[k].global_position = f * Vector3(0.0, 2.95, middle + (2.2 if k == 0 else -2.2))


# --- Aboard --------------------------------------------------------------------------------------

func _ride(delta: float) -> void:
	if train.direction != _direction:
		_turn_round()
	frame_was = frame
	at_was = at
	frame = Trains.frame_of(train, car)
	var yaw := _yaw_of(frame.basis)
	_since += delta
	_tell()
	if train.t < 0.0:
		game.skip_ahead()                 # in the loop behind the last station: nobody waits in there
	if seat != Vector3.INF:
		_sit(delta, yaw)
		return
	if rises != Vector3.INF:
		at = at.move_toward(rises, GETS_UP * delta)
		if at.is_equal_approx(rises):
			rises = Vector3.INF
		_place(yaw, delta)
		player.visual.animate(0.8, true, delta)
		return
	var input := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var dir := Vector3(input.x, 0.0, input.y).rotated(Vector3.UP, rig.yaw - yaw)
	_run = minf(_run + delta * 4.0, player.run_speed - player.walk_speed) if Input.is_action_pressed("sprint") and input.length() > 0.5 else 0.0
	_velocity = _velocity.move_toward(dir * (player.walk_speed + _run * 0.5), 18.0 * delta)
	var from := at
	at += _velocity * delta
	_stay_inside(from, delta)
	var moved := (at - from) / delta
	_velocity = Vector3(moved.x, 0.0, moved.z).limit_length(_velocity.length())
	at.y = move_toward(at.y, PLATFORM if absf(at.x) > kind.skin + 0.05 else FLOOR, RISE * delta)
	if input.length() > 0.01 and _velocity.length() > 0.25:
		_heading = lerp_angle(_heading, atan2(-_velocity.x, -_velocity.z), 1.0 - exp(-12.0 * delta))
	_place(yaw, delta)
	player.visual.animate(_velocity.length(), true, delta)
	if absf(at.x) > OUT:
		_step_out(yaw)


## Puts the player where they are in the car.
func _place(yaw: float, delta: float) -> void:
	player.global_position = frame * at
	player.velocity = frame.basis * _velocity + (frame.origin - frame_was.origin) / delta
	player.visual.pose(_heading + yaw, false, delta)


static func _yaw_of(b: Basis) -> float:
	return atan2(b.z.x, b.z.z)


## Walls, benches, poles, and the doors on one side. `from`: where they were in the last tick.
func _stay_inside(from: Vector3, delta: float) -> void:
	var k := kind
	var model := train.line.models[car]
	at.z = clampf(at.z, -k.front_of(model) + BODY, k.end - BODY)
	var side := Trains.door_side(train, car)
	var wall := WALL - BODY
	var out := at.x * side                # towards the side with the platforms
	if out > wall:
		var door := k.nearest_door(at.z)
		if from.x * side > wall + 0.001 or (train.open > 0.5 and absf(at.z - door) < k.door_half - BODY + 0.03):
			at.z = clampf(at.z, door - k.door_half + BODY, door + k.door_half - BODY)
			if train.open < 0.5:
				# The doors close on somebody: whoever is not out yet is in.
				at.x = side * move_toward(from.x * side, wall if from.x * side < k.skin + 0.1 else OUT + 0.02, 3.0 * delta)
		else:
			at.x = side * wall
	elif out < -wall:
		at.x = -side * wall
	for middle in k.panes:
		if not k.has_bench(model, middle):
			continue
		var z := at.z - middle
		if absf(z) < k.bench.end.y + BODY and absf(at.x) > AISLE:
			# Back the shorter way: into the aisle, or before the bench's back.
			var into := absf(at.x) - AISLE
			var past := k.bench.end.y + BODY - absf(z)
			if into < past:
				at.x = signf(at.x) * AISLE
			else:
				at.z = middle + signf(z) * (k.bench.end.y + BODY)
	if k.lounge.has_area():
		# A sofa along both walls: back into the aisle between them, or out of the lounge.
		var side_way := absf(at.x) - (k.lounge.position.x - BODY)
		var in_way := absf(at.z) - (k.lounge.position.y - BODY)
		if side_way > 0.0 and in_way > 0.0:
			if side_way < in_way:
				at.x -= signf(at.x) * side_way
			else:
				at.z -= signf(at.z) * in_way
	for z in k.doors:
		var off := Vector2(at.x, at.z - z)
		var reach := 0.05 + BODY * 0.8
		if off.length() < reach:
			off = off.normalized() * reach if off.length() > 0.01 else Vector2(reach, 0.0)
			at.x = off.x
			at.z = z + off.y


func _board(which: Trains.Train, c: int, f: Transform3D, local: Vector3) -> void:
	train = which
	car = c
	frame = f
	frame_was = f
	at = local
	at_was = local
	seat = Vector3.INF
	rises = Vector3.INF
	platform.x = -1
	_since = 0.0
	_hint_age = INF
	_told = train.line.next_station(train.ride, train.t)
	_direction = train.direction
	trains.ridden = train
	trains.ridden_car = c
	var yaw := _yaw_of(f.basis)
	_velocity = Vector3(player.velocity.x, 0.0, player.velocity.z).rotated(Vector3.UP, -yaw)
	_heading = player.visual.rotation.y - yaw
	player.set_physics_process(false)
	rig.go_aboard(self)


func _step_out(yaw: float) -> void:
	var v := frame.basis * _velocity
	train = null
	trains.let_go()
	_hint_age = INF
	player.velocity = Vector3(v.x, 0.0, v.z)
	player.grounded = true
	player.set_heading(Vector3.FORWARD.rotated(Vector3.UP, _heading + yaw))
	player.set_physics_process(true)
	rig.go_ashore()


## Out at once, for a jump across the city or when the player gets into a car.
func finish_now() -> void:
	if train == null:
		return
	train = null
	trains.let_go()
	seat = Vector3.INF
	player.visual.play("idle")
	player.set_physics_process(true)
	rig.go_ashore()


## At its last station the train goes back: what was its last car is now its first. Those that change places with one that runs the other way keep their axes, such as the two with a cab. The others count from the other end.
func _turn_round() -> void:
	_direction = train.direction
	if _direction == 1 and train.line.has_ring():
		return                            # it has come around, and its first car is still the first
	if train.line.turned[car] == train.line.turned[train.line.cars - 1 - car]:
		at = Vector3(-at.x, at.y, -at.z)
		if seat != Vector3.INF:
			seat = Vector3(-seat.x, seat.y, -seat.z)
		if rises != Vector3.INF:
			rises = Vector3(-rises.x, rises.y, -rises.z)
		_velocity = -_velocity
		_heading += PI
	car = train.line.cars - 1 - car
	trains.ridden_car = car
	at_was = at
	frame = Trains.frame_of(train, car)
	frame_was = frame
	changed += 1
	if passengers != null:
		passengers.turn_round()
	player.global_position = frame * at
	player.reset_physics_interpolation()


## The train has gone on at once, by Trains.skip: the player goes with it.
func catch_up() -> void:
	if train.direction != _direction:
		_turn_round()
	frame = Trains.frame_of(train, car)
	frame_was = frame
	at_was = at
	_told = train.line.next_station(train.ride, train.t)
	_hint_age = INF
	player.global_position = frame * at
	player.velocity = Vector3.ZERO
	player.reset_physics_interpolation()


## Whether the player's car runs under the open sky, clear of the tunnels.
func in_the_open() -> bool:
	if train.piece < 0 or train.piece == Trains.BELOW:
		return false
	var s := place_of(train, car)
	for m in train.line.mouths:
		var into := (s - m.x) * m.y
		if into > -6.0 and into < m.z + 12.0:
			return false
	return true


## Where a car is along its line.
static func place_of(t: Trains.Train, c: int) -> float:
	return t.s + t.line.middles[c] * (1.0 if t.direction == 0 else -1.0)


# --- Where to, and when --------------------------------------------------------------------------

## The next station where one can get off, and in how many seconds from now the train arrives there. After the last one it goes back.
func next_stop() -> Dictionary:
	var line := train.line
	var n := line.stations.size()
	# While it turns round, the way back is what comes first, and `t` already counts for that.
	var first := train.ride if train.t >= 0.0 else train.ride ^ 1
	for turned in 2:
		var d := first ^ turned
		for k in n:
			var i := k if d % 2 == 0 else n - 1 - k
			var arrives := line.stop(d, i).x
			if line.station_open[i] != 0 and line.stops_at(d, i) and (turned == 1 or arrives > train.t + 5.0):
				return {"station": i, "direction": d % 2, "ride": d, "at": arrives, "wait": arrives - train.t + (line.rides[first] + line.turn_after(first) if turned == 1 else 0.0)}
	return {}


## After every stop: what comes next.
func _tell() -> void:
	var line := train.line
	var i := line.next_station(train.ride, train.t)
	if train.t < 0.0 or _told == ENDED:
		return
	if i < 0 and line.has_ring():
		i = line.next_station(1, 0.0)     # the way on belongs to the other direction
	if i < 0:
		if line.lasts[train.ride] < 0:
			_told = ENDED                 # it leaves the map, and comes back
			game.hud.tell("Prochaine station : %s (hors du plan)" % line.goes_to(train.ride))
		return
	var last := line.lasts[train.ride] == i
	if last and train.t > line.stop(train.ride, i).x:
		_told = ENDED
		game.hud.tell("Terminus. Tous les voyageurs sont invités à descendre.")
	elif i != _told:
		_told = i
		var more := ""
		if line.station_open[i] == 0:
			more = " (fermée pour travaux)"
		elif last:
			more = ", terminus"
		elif line.parts() and train.direction == 0 and line.station_at[i] < line.fork:
			more = ", direction " + line.goes_to(train.ride)      # not every train goes there
		game.hud.tell("Prochaine station : %s%s" % [line.stations[i], more])


## What the keys do right now, or "".
func hint() -> String:
	if _hint_age < 0.25:
		return _hint
	_hint_age = 0.0
	_hint = _hint_aboard() if train != null else _hint_on_platform()
	return _hint


func _hint_aboard() -> String:
	var out := PackedStringArray()
	if seat != Vector3.INF:
		if _since < HINTS:
			out.append("%s : se lever" % _key("interact"))
	elif free_seat() != Vector3.INF:
		out.append("%s : s’asseoir" % _key("interact"))
	if _since < HINTS:
		out.append("%s : station suivante" % _key("skip_ahead"))
		out.append("%s : changer de vue" % _key("camera_distance"))
	return "      ".join(out)


func _hint_on_platform() -> String:
	_find_platform()
	if platform.x < 0:
		return ""
	var line := platform_line
	if line.is_last(platform.y, platform.x):
		return "Terminus : les trains repartent de l’autre quai"
	if not line.serves(platform.y, platform.x):
		return "Ce quai n’est pas desservi"
	var to := "Direction %s" % line.towards(platform.y, platform.x)
	var next := trains.next_at(line, platform.x, platform.y)
	if next[0] == null:
		return to + " : pas de train avant 5 h 30"
	var left: float = next[1]
	if left < 1.0:
		return to
	if line.parts() and platform.y == 0 and line.stops_at(0, platform.x) and line.stops_at(2, platform.x):
		to = "Direction " + line.goes_to(2 * (next[0] as Trains.Train).route)      # that of the train and not of the platform
	var wait := "%d s" % ceili(left) if left < 60.0 else "%d min %02d" % [int(left) / 60, int(left) % 60]
	return "%s : prochain train dans %s%s" % [to, wait, "      %s : passer l’attente" % _key("skip_ahead") if left > 8.0 else ""]


## The label of a key. Not by the name of the autoload: CameraRig needs this class, and the scripts in tests/ are compiled before there are any.
func _key(action: StringName) -> String:
	return get_node(^"/root/Controls").key_name(action)


## Looks whether the player stands on a platform.
func _find_platform() -> void:
	platform.x = -1
	if not player.is_inside_tree():
		return
	var p := player.global_position
	for line in trains.lines:
		for i in line.stations.size():
			if line.station_open[i] == 0:
				continue
			var s := line.station_at[i]
			var m := line.at(s, 0.0)
			if absf(m.x - p.x) > 60.0 or absf(m.z - p.z) > 60.0:
				continue
			var way := Vector3.ZERO
			for k in 3:
				m = line.at(s, 0.0)
				way = (line.at(s + 1.0, 0.0) - line.at(s - 1.0, 0.0)).normalized()
				s += (p - m).dot(way)
			var z := (p - m).dot(Vector3(way.z, 0.0, -way.x))
			if absf(s - line.station_at[i]) < line.half + 2.0 and absf(z) > 2.9 and absf(z) < 7.7 and p.y - m.y > 0.6 and p.y - m.y < 2.2:
				platform = Vector2i(i, 0 if z * line.track(0) > 0.0 else 1)
				platform_line = line
				return


# --- Sitting -------------------------------------------------------------------------------------

## The nearest seat within reach, or INF. x says on which side, z where; whoever sits there looks towards the middle between the benches.
func free_seat() -> Vector3:
	if train == null or seat != Vector3.INF or rises != Vector3.INF or absf(at.x) > WALL:
		return Vector3.INF
	var best := Vector3.INF
	var near := 1.0
	var who := Person.PEOPLE.find(player.visual.who)
	for n in kind.seats_in(kind.layout(car, train.line.cars)):
		var s := Passengers.seat_of(kind, n, who).origin
		var d := Vector2(s.x - at.x, s.z - at.z).length()
		if d < near and s.x * at.x >= -0.02 and (passengers == null or not passengers.is_taken(train, car, s)):
			near = d
			best = s
	return best


## The key to get in and out of cars: sits down or gets up. False if there is nothing to do with it here.
func use() -> bool:
	if train == null:
		return false
	_hint_age = INF
	if seat != Vector3.INF:
		_get_up()
	else:
		seat = free_seat()
		_velocity = Vector3.ZERO
	return true


func _get_up() -> void:
	if kind.in_lounge(seat.z):
		rises = kind.before(seat)
	else:
		var middle := kind.nearest_pane(seat.z)
		rises = Vector3(signf(seat.x) * AISLE, FLOOR, middle + (seat.z - middle) * 0.6)
	seat = Vector3.INF


func _sit(delta: float, yaw: float) -> void:
	at = at.lerp(seat, 1.0 - exp(-9.0 * delta))
	_heading = lerp_angle(_heading, kind.facing(seat), 1.0 - exp(-9.0 * delta))
	_place(yaw, delta)
	player.visual.play("sit", 1.0, 0.35)
	if Input.get_vector("move_left", "move_right", "move_forward", "move_back").length() > 0.5 and at.distance_to(seat) < 0.05:
		_get_up()


# --- Beside a train ------------------------------------------------------------------------------

## Whoever walks through an open door is aboard. Everywhere else a train is a wall, and on the tracks one that comes closer.
func _keep_out(delta: float) -> void:
	if trains.tunnel.is_in_wall(player.global_position):
		player.global_position += _pushed * THROUGH * delta
		trains.tunnel.give_way()
	var p := player.global_position
	_beside.clear()
	for t in trains.awake:
		if t.piece < 0 or not t.in_service or t.distance > NEAR or absf(t.middle.y - p.y) > 6.0:
			continue
		_beside.append(t)
	for t in _beside:
		var k := t.line.kind
		for c in t.line.cars:
			var f := Trains.frame_of(t, c)
			var local := f.affine_inverse() * p
			if absf(local.x) > k.skin + (1.0 if local.y > 0.5 else 0.4) or local.z < -k.nose_of(t.line.models[c]) - 0.4 or local.z > k.end + 0.4 or local.y < -0.8 or local.y > 3.2:
				continue
			_touch(t, c, f, local)
			return


## How far one sees from a place beside the trains before one of them is in the way (m). They have no bodies that the camera's arm could run into.
func clear_way(from: Vector3, way: Vector3, far: float) -> float:
	if train != null:
		return far
	if game.vehicle != null:
		for b in bodies._bodies:
			if b.node.collision_layer != 0:
				far = _clear_of(b.train, b.car, from, way, far)
		return far
	for t in _beside:
		for c in t.line.cars:
			far = _clear_of(t, c, from, way, far)
	return far


func _clear_of(t: Trains.Train, c: int, from: Vector3, way: Vector3, far: float) -> float:
	var box := t.line.kind.box(t.line.models[c])
	var back := Trains.frame_of(t, c).affine_inverse()
	var hit: Variant = box.intersects_segment(back * from, back * (from + way * far))
	return (back * from).distance_to(hit) if hit != null and not box.has_point(back * from) else far


func _touch(t: Trains.Train, c: int, f: Transform3D, local: Vector3) -> void:
	var k := t.line.kind
	var side := Trains.door_side(t, c)
	var out := local.x * side
	var on_platform := local.y > 0.5 and out > 0.0
	if on_platform and t.open > 0.6 and absf(local.z - k.nearest_door(local.z)) < k.door_half - BODY + 0.02 and player.stun <= 0.0:
		if out < OUT - 0.06:
			_board(t, c, f, local)
		elif player.global_position.y < t.line.at(place_of(t, c), 0.0).y + RailStation.LEVEL:
			player.global_position.y += minf(t.line.at(place_of(t, c), 0.0).y + RailStation.LEVEL - player.global_position.y, 0.05)       # over the gap in a bend
			player.velocity.y = maxf(player.velocity.y, 0.0)
		return
	# In a bend the middle of a long car stands up to half a metre away from the platform. There its edge holds them, or they slipped into the gap and were pushed out on the other side, right through the train (Mairie de Montreuil).
	var gap := KERB - absf(t.line.beside(player.global_position, place_of(t, c)).y) if on_platform else 0.0
	if local.z < -k.nose_of(t.line.models[c]) - 0.1 or absf(local.x) > k.skin + 0.32 and gap < 0.01:
		return
	# On the platform they stay there. Off the tracks they go to the middle between them, or to the other side where there is room: not in a station, a tunnel or a cutting.
	var way := side
	if not on_platform:
		var s := place_of(t, c)
		way = side if out > 0.3 and t.line.dug_at(s) == 0.0 and t.line.is_open(s) and not t.line.in_station(s, 3.0) else -side
	var push := f.basis.x * way
	if not on_platform:
		trains.tunnel.give_way()
		_pushed = push
	if t.speed > HIT and not on_platform and player.stun <= 0.0:
		player.stun = 1.6
		player.velocity = push * 2.0 + Vector3.UP * 2.2
		player.grounded = false
		player.bumped.emit(player.global_position + Vector3.UP * 0.9, 1.4, true)
	else:
		var into := minf(player.velocity.dot(push), 0.0)
		player.velocity -= push * into
	var gone := maxf(k.skin + 0.33 - absf(local.x), gap) if signf(local.x) == way else k.skin + 0.33 + absf(local.x)
	player.global_position += push * minf(gone, 0.25)
