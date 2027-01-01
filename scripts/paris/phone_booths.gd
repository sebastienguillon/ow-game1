class_name PhoneBooths
extends Node3D
## The telephone booths of 1984: some thousands of them all over the map, at the places that tools/paris/phones.py found (assets/paris/phones.bin).
##
## Those around the player are drawn in batches: up to NEAR with their glass and telephone, up to FAR in a light version. Within SOLID they stop whoever walks or drives slowly.
## A car faster than BREAK takes one along: it comes off its foot, tumbles over the street as a body of its own, and its panes burst. The car only loses the speed that it gives to it.
## Once the player is far away, the booth stands again.

const NEAR := 70.0                 ## (m)
const FAR := 320.0
const SHADOWS := 95.0
const SOLID := 90.0
const STEP := 12.0                 ## Everything is sorted anew when the player has gone this far.
const CELL := 100.0

const BREAK := 6.5                 ## Speed from which a car of 1000 kg knocks a booth over (m/s). A bus needs less.
const MASS := 190.0                ## Without its foot (kg).
const LOOSE := 4                   ## So many can lie around at a time. With one more, the first is gone, and only its foot is left.
const AGAIN := 330.0               ## So far away from the player one gets back on its foot (m): farther than FAR, where nobody sees it.

const RISE := 2.5                  ## No wreck goes up faster than this (m/s).

const LIGHTS := 3
const LIGHT_REACH := 38.0
const LAYER := 2                   ## Render layer of the booths: their own lamps, which the shader works out, must not light them twice.

const NUMBERS := 5                 ## Per booth in the file: place, angle, kind of telephone.
## This one is in "Le Père Noël est une ordure" (1982). It stands on a strip between two roadways, with a crosswalk beside it.
const FILM := Vector2(-2870.97, -1424.21)
const ROOM := 1.25                 ## A footpath keeps this far from its middle.

static var places := PackedFloat32Array()
static var _cells := {}            ## Vector2i -> the numbers of the booths there.

var focus := Vector3.ZERO
var traffic: TrafficManager
var sounds: CarSounds
var night := 0.0
var broken := {}                   ## Number of the booth -> its place in `_loose`, or -1 if somebody else has that by now.

var _whole: InstanceBatch
var _glass: InstanceBatch
var _phones: Array[InstanceBatch] = []
var _far: InstanceBatch
var _shadow: InstanceBatch
var _feet: InstanceBatch           ## Of the broken ones.
var _hole := MeshInstance3D.new()  ## The shot through a pane of the booth in the film.
var _drawn := {}                   ## Booth -> 1 near, 2 far; + 4 with a shadow.
var _solid := {}                   ## Booth -> its body.
var _spare: Array[StaticBody3D] = []
var _loose: Array[Dictionary] = []          ## Body, splinters, booth, how long ago.
var _next := 0
var _lights: Array[OmniLight3D] = []
var _lit: Array[int] = []          ## The booths that have one of the lights.
var _sorted_at := Vector3.INF
var _lit_at := Vector3.INF


# --- Where they stand -----------------------------------------------------------------------------

static func open() -> void:
	if not places.is_empty():
		return
	# phones.py doesn't know the métro stations, which the game itself puts on the map: two booths stood in the wall of Passy, and one in the way to the stairs of Saint-Ambroise.
	var all: PackedFloat32Array = ParisMap.read("phones.bin")["booths"]
	for i in range(0, all.size(), NUMBERS):
		var p := Vector3(all[i], all[i + 1], all[i + 2])
		if RailBed.is_clear(p, PhoneModel.HALF + 0.1) and (RailBed.is_off_ways(p, PhoneModel.HALF) or Vector2(p.x, p.z).distance_to(FILM) < 1.0):
			places.append_array(all.slice(i, i + NUMBERS))
	for i in count():
		var key := _cell(places[i * NUMBERS], places[i * NUMBERS + 2])
		if not _cells.has(key):
			_cells[key] = PackedInt32Array()
		_cells[key].append(i)


static func count() -> int:
	return places.size() / NUMBERS


static func place_of(i: int) -> Vector3:
	return Vector3(places[i * NUMBERS], places[i * NUMBERS + 1], places[i * NUMBERS + 2])


static func stand_of(i: int) -> Transform3D:
	return Transform3D(Basis(Vector3.UP, places[i * NUMBERS + 3]), place_of(i))


static func telephone_of(i: int) -> int:
	return int(places[i * NUMBERS + 4])


static func _cell(x: float, z: float) -> Vector2i:
	return Vector2i(floori(x / CELL), floori(z / CELL))


## The numbers of all booths within `reach` of p, on the map.
static func around(p: Vector3, reach: float) -> PackedInt32Array:
	var out := PackedInt32Array()
	var lo := _cell(p.x - reach, p.z - reach)
	var hi := _cell(p.x + reach, p.z + reach)
	for x in range(lo.x, hi.x + 1):
		for z in range(lo.y, hi.y + 1):
			var here: PackedInt32Array = _cells.get(Vector2i(x, z), PackedInt32Array())
			for i in here:
				if Vector2(places[i * NUMBERS] - p.x, places[i * NUMBERS + 2] - p.z).length_squared() < reach * reach:
					out.append(i)
	return out


## The map's footpath leads right through the place of the booth in the film. Moves its points past it.
static func clear_paths(roads: ParisRoads) -> void:
	var close := roads.links_near(Vector3(FILM.x, 0.0, FILM.y), 15.0)
	for turn in 24:
		var moved := false
		for l in close:
			var a := roads.walk[roads.links[l]]
			var b := roads.walk[roads.links[l + 1]]
			var q := Geometry2D.get_closest_point_to_segment(FILM, a, b)
			var gap := q.distance_to(FILM)
			if gap < ROOM - 0.005:
				moved = true
				var push := PAST * (ROOM - gap)
				# The end that lies closer goes most of the way, so that nobody leaves the crosswalk at its other end.
				var share := clampf(a.distance_to(q) / maxf(a.distance_to(b), 0.01), 0.0, 1.0)
				roads.walk[roads.links[l]] = a + push * (1.0 - share)
				roads.walk[roads.links[l + 1]] = b + push * share
		if not moved:
			break


const PAST := Vector2(0.7926, -0.6097)      ## Along the strip, away from its tip.


# --- Drawing them ---------------------------------------------------------------------------------

func _ready() -> void:
	process_physics_priority = -1      # before the cars, see Vehicle.speed_before
	open()
	PhoneModel.prepare()
	_whole = _batch(PhoneModel.whole, "Booths", false)
	_glass = _batch(PhoneModel.glass, "Panes", false)
	for i in 2:
		_phones.append(_batch(PhoneModel.phones[i], "Telephones%d" % i, false))
	_far = _batch(PhoneModel.far, "BoothsFar", false)
	_shadow = _batch(PhoneModel.far, "BoothShadows", true)
	_shadow.node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	_feet = _batch(PhoneModel.foot, "Feet", false)
	_hole.name = "BulletHole"
	_hole.mesh = PhoneModel.hole
	_hole.layers = LAYER
	_hole.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_hole.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_hole.visible = false
	add_child(_hole)
	for i in LOOSE:
		_loose.append(_make_loose())
	for i in LIGHTS:
		var l := OmniLight3D.new()
		l.light_color = Color(0.80, 0.91, 1.0)
		l.omni_range = 5.5
		l.omni_attenuation = 1.1
		l.light_specular = 0.3
		l.light_cull_mask = ~LAYER & 0xFFFFF
		l.shadow_enabled = false
		l.visible = false
		l.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		add_child(l)
		_lights.append(l)
		_lit.append(-1)


func _batch(mesh: Mesh, title: String, shadows: bool) -> InstanceBatch:
	var b := InstanceBatch.new(mesh, title, shadows, 16, false)
	b.node.layers = LAYER
	add_child(b.node)
	return b


static func is_in_film(i: int) -> bool:
	return Vector2(places[i * NUMBERS], places[i * NUMBERS + 2]).distance_squared_to(FILM) < 0.01


## Whether its tubes work (one in twenty stays dark), and how dirty it is.
static func state_of(i: int) -> Color:
	var by_chance := fposmod(sin(i * 12.9898) * 43758.5453, 1.0)
	var in_film := is_in_film(i)
	return Color(1.0 if in_film or by_chance > 0.05 else 0.0, 0.35 if in_film else fposmod(by_chance * 17.0, 1.0), 0.0, 0.0)


func _process(delta: float) -> void:
	if _sorted_at.distance_squared_to(focus) > STEP * STEP:
		_sort()
	_shine()
	for l: Dictionary in _loose:
		if l["booth"] >= 0 and l["age"] < 4.0:
			l["age"] += delta
			l["material"].set_shader_parameter("age", l["age"])


## Who is near, who is far, who stops a car.
func _sort() -> void:
	_sorted_at = focus
	for i: int in broken.keys():
		if place_of(i).distance_to(focus) > AGAIN:
			_mend(i)
		elif broken[i] >= 0:
			# Where the streets lose their collision it would fall.
			var body: RigidBody3D = _loose[broken[i]]["body"]
			body.freeze = body.global_position.distance_to(focus) > SOLID
	var now := {}
	var solid := {}
	for i in around(focus, FAR):
		if broken.has(i):
			continue
		var d := place_of(i).distance_to(focus)
		now[i] = (1 if d < NEAR else 2) + (4 if d < SHADOWS else 0)
		if d < SOLID:
			solid[i] = true
	for i: int in _drawn.keys():
		if now.get(i, 0) != _drawn[i]:
			_hide(i)
	for i: int in now:
		if not _drawn.has(i):
			_show(i, now[i])
	for i: int in _solid.keys():
		if not solid.has(i):
			_let_through(i)
	for i: int in solid:
		if not _solid.has(i):
			_stop_all(i)
	_flush()


func _show(i: int, how: int) -> void:
	var at := stand_of(i)
	var state := state_of(i)
	_drawn[i] = how
	if how & 1:
		_whole.add(i, at, state)
		_glass.add(i, at, state)
		if is_in_film(i):
			_hole.transform = at
			_hole.visible = true
		_phones[telephone_of(i)].add(i, at, state)
	else:
		_far.add(i, at, state)
	if how & 4:
		_shadow.add(i, at, state)


func _hide(i: int) -> void:
	var how: int = _drawn[i]
	_drawn.erase(i)
	if how & 1:
		_whole.remove(i)
		_glass.remove(i)
		if is_in_film(i):
			_hole.visible = false
		_phones[telephone_of(i)].remove(i)
	else:
		_far.remove(i)
	if how & 4:
		_shadow.remove(i)


func _flush() -> void:
	for b: InstanceBatch in [_whole, _glass, _phones[0], _phones[1], _far, _shadow, _feet]:
		b.flush()


func _stop_all(i: int) -> void:
	var body: StaticBody3D
	if _spare.is_empty():
		body = StaticBody3D.new()
		body.name = "PhoneBooth"
		body.collision_mask = 0
		body.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		var shape := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(PhoneModel.HALF * 2.0 + 0.04, PhoneModel.HEIGHT + PhoneModel.DEEP, PhoneModel.HALF * 2.0 + 0.04)
		shape.shape = box
		shape.position.y = (PhoneModel.HEIGHT - PhoneModel.DEEP) * 0.5
		body.add_child(shape)
		add_child(body)
	else:
		body = _spare.pop_back()
	body.transform = stand_of(i)
	body.collision_layer = Layers.WORLD
	_solid[i] = body


func _let_through(i: int) -> void:
	var body: StaticBody3D = _solid[i]
	_solid.erase(i)
	body.collision_layer = 0
	_spare.append(body)


## The nearest ones light the ground around them.
func _shine() -> void:
	var on := smoothstep(0.25, 0.6, night)
	if on < 0.01:
		if _lit_at.x != INF:
			_lit_at = Vector3.INF
			_choose_lights(false)
		return
	if _lit_at.distance_squared_to(focus) > 1.0:
		_lit_at = focus
		_choose_lights(true)
	for k in LIGHTS:
		if _lit[k] >= 0:
			_lights[k].light_energy = 2.0 * on * (1.0 - smoothstep(LIGHT_REACH * 0.6, LIGHT_REACH, place_of(_lit[k]).distance_to(focus)))


func _choose_lights(on: bool) -> void:
	var want: Array[int] = []
	if on:
		for i: int in _solid:
			if state_of(i).r > 0.5 and place_of(i).distance_squared_to(focus) < LIGHT_REACH * LIGHT_REACH:
				want.append(i)
		if want.size() > LIGHTS:
			want.sort_custom(func(a: int, b: int) -> bool: return place_of(a).distance_squared_to(focus) < place_of(b).distance_squared_to(focus))
			want.resize(LIGHTS)
	for k in LIGHTS:
		if _lit[k] >= 0:
			var j := want.find(_lit[k])
			if j >= 0:
				want.remove_at(j)
			else:
				_lit[k] = -1
	for k in LIGHTS:
		if _lit[k] < 0 and not want.is_empty():
			_lit[k] = want.pop_back()
			_lights[k].position = place_of(_lit[k]) + Vector3.UP * 1.9
		_lights[k].visible = _lit[k] >= 0


# --- Run over -------------------------------------------------------------------------------------

func _physics_process(delta: float) -> void:
	if not broken.is_empty():
		_hold_down()
	if _solid.is_empty() or traffic == null:
		return
	for v: Vehicle in traffic.cars:
		# A bumper can touch the booth a moment before _hits expects it. Then the car has lost its speed already.
		var speed := v.speed_before()
		if speed.x * speed.x + speed.z * speed.z < breaks_at(v.mass) ** 2:
			continue
		var reach := v.half_extents.z + 1.6
		for i: int in _solid:
			var to := place_of(i) - v.global_position
			if absf(to.x) < reach + 1.5 and absf(to.z) < reach + 1.5 and to.y < 1.5 and to.y > -3.0 and _hits(v, i, speed * delta * 1.2):
				_run_over(i, v, speed)
				break


## A car squeezes one against a house or a tree with all the weight in the world: it shot up 6 m high.
func _hold_down() -> void:
	for l: Dictionary in _loose:
		var body: RigidBody3D = l["body"]
		if l["booth"] < 0 or body.freeze or body.sleeping:
			continue
		var v := body.linear_velocity
		if v.y > RISE or v.length_squared() > l["speed"] ** 2:
			v = v.limit_length(l["speed"])
			body.linear_velocity = Vector3(v.x, minf(v.y, RISE), v.z)


static func breaks_at(mass: float) -> float:
	return clampf(BREAK * sqrt(1000.0 / mass), 2.5, 8.0)


## Whether the car touches the booth, or will before the next tick.
func _hits(v: Vehicle, i: int, ahead: Vector3) -> bool:
	var at := stand_of(i)
	var half := PhoneModel.HALF + 0.05
	var way := v.global_basis.z
	way = Vector3(way.x, 0.0, way.z).normalized()
	var from := v.global_position
	var to := at.origin - from
	if to.dot(ahead) <= 0.0:
		return false
	var reach := ahead.length() * 0.5
	return TrafficManager._boxes_overlap(from + ahead * 0.5, way, v.half_extents.z + reach * absf(way.dot(ahead.normalized())), v.half_extents.x + 0.02, at.origin, at.basis.z, half, half)


func _run_over(i: int, v: Vehicle, speed: Vector3) -> void:
	# What the booth gains, the car loses. The booth's own body can't push the car, see _make_loose.
	if v.linear_velocity.distance_squared_to(speed) > 1.0:
		v.angular_velocity *= 0.2
	v.linear_velocity = speed * (v.mass / (MASS + v.mass))
	break_loose(i, v.linear_velocity)


## It leaves its foot at the speed of whatever ran into it.
func break_loose(i: int, speed: Vector3) -> void:
	_let_through(i)
	if _drawn.has(i):
		_hide(i)
	_lit_at = Vector3.INF
	var l := _loose[_next]
	if l["booth"] >= 0:
		broken[l["booth"]] = -1
	broken[i] = _next
	_next = (_next + 1) % LOOSE
	var at := stand_of(i)
	_feet.add(i, at, Color(0.0, state_of(i).g, 0.0, 0.0))
	_flush()
	l["booth"] = i
	l["age"] = 0.0
	l["speed"] = maxf(speed.length() * 1.15, 6.0)
	l["telephone"].mesh = PhoneModel.phones[telephone_of(i)]
	var body: RigidBody3D = l["body"]
	body.freeze = false
	body.global_transform = at.translated(Vector3.UP * 0.03)
	body.collision_layer = Layers.LOOSE
	body.collision_mask = Layers.WORLD | Layers.VEHICLES | Layers.LOOSE
	var flat := Vector3(speed.x, 0.0, speed.z)
	body.linear_velocity = flat * 0.85 + Vector3.UP * minf(flat.length() * 0.10, RISE)
	# Hit below its middle: the foot goes first and the roof falls back.
	body.angular_velocity = flat.normalized().cross(Vector3.UP) * minf(flat.length() * 0.22, 4.0) + Vector3.UP * randf_range(-0.8, 0.8)
	body.sleeping = false
	body.visible = true
	body.reset_physics_interpolation()
	var splinters: MeshInstance3D = l["splinters"]
	splinters.global_transform = at
	splinters.visible = true
	l["material"].set_shader_parameter("age", 0.0)
	l["material"].set_shader_parameter("push", at.basis.inverse() * flat)
	if sounds != null:
		sounds.single(Sound.pick("shatter"), at.origin + Vector3.UP, clampf(linear_to_db(flat.length() / 14.0), -7.0, 1.5))


func _mend(i: int) -> void:
	if broken[i] >= 0:
		_loose[broken[i]]["booth"] = -1
		_put_away(_loose[broken[i]])
	broken.erase(i)
	_feet.remove(i)


func _put_away(l: Dictionary) -> void:
	var body: RigidBody3D = l["body"]
	body.freeze = true
	body.collision_layer = 0
	body.collision_mask = 0
	body.visible = false
	l["splinters"].visible = false


## A booth without its foot and its panes. Cars push it, but it can't push them: a car's mask leaves it out, and then Jolt gives the car all the weight in the world.
func _make_loose() -> Dictionary:
	var body := RigidBody3D.new()
	body.name = "LooseBooth"
	body.mass = MASS
	body.angular_damp = 0.5
	body.center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
	body.center_of_mass = Vector3(-0.05, 1.15, -0.05)
	var rough := PhysicsMaterial.new()
	rough.friction = 0.55
	rough.bounce = 0.08
	body.physics_material_override = rough
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(1.03, 2.27, 1.03)
	shape.shape = box
	shape.position.y = PhoneModel.BASE + 1.155
	body.add_child(shape)
	var cabin := MeshInstance3D.new()
	cabin.mesh = PhoneModel.cabin
	var telephone := MeshInstance3D.new()
	telephone.mesh = PhoneModel.phones[0]
	body.add_child(cabin)
	body.add_child(telephone)
	add_child(body)
	var splinters := MeshInstance3D.new()
	splinters.mesh = _splinters()
	splinters.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	splinters.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/phone_splinters.gdshader")
	splinters.material_override = m
	add_child(splinters)
	var l := {"body": body, "telephone": telephone, "splinters": splinters, "material": m, "booth": -1, "age": 0.0, "speed": 0.0}
	_put_away(l)
	return l


static var _pieces: ArrayMesh

## Safety glass falls into small lumps: seventy for each opening.
static func _splinters() -> ArrayMesh:
	if _pieces != null:
		return _pieces
	var rng := RandomNumberGenerator.new()
	rng.seed = 17
	var b := MeshBuilder.new()
	for o: Array in PhoneModel.openings():
		var turned := PhoneModel.side(o[3]).basis
		for k in 70:
			var p: Vector3 = o[0] + turned * Vector3(rng.randf_range(-o[1], o[1]), rng.randf_range(-o[2], o[2]), 0.0)
			var size := rng.randf_range(0.009, 0.022) * (1.9 if k % 7 == 0 else 1.0)
			var c := []
			for j in 3:
				c.append(Vector2.from_angle(j * TAU / 3.0 + rng.randf_range(-0.5, 0.5)) * size * rng.randf_range(0.7, 1.3))
			b.add_tri(p, p, p, turned.z, Color(rng.randf(), rng.randf(), rng.randf(), rng.randf()), c[0], c[1], c[2])
	_pieces = b.commit()
	_pieces.custom_aabb = AABB(Vector3(-25.0, -3.0, -25.0), Vector3(50.0, 9.0, 50.0))
	return _pieces
