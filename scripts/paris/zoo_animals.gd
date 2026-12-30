class_name ZooAnimals
extends Node3D
## The animals of the zoo of Vincennes. Who lives where, and where they can walk or swim, comes from tools/paris/zoo_animals.py; what they look like and how they move from tools/animals.
##
## They are entries in an array, drawn in a few batches per kind, and animal.gdshader bends them. All of it is loaded when the player comes near the zoo and let go again further away, so the rest of the city pays nothing.
## Whoever stands, feeds or lies still costs nothing: the graphics card plays those clips by the clock (`free`). Only those who walk, swim or go over from one clip to another get a turn in the ticks.
##
## An animal stands, looks around, feeds, lies down, or walks in a straight line to a place that it can see and where it has room to turn. So it never touches a wall. Shy ones run from a player who climbs in.

const COMES := 220.0            ## From how far outside the zoo it is loaded (m)...
const GOES := 340.0             ## ...and let go.
const CELL := 0.5               ## Of the grids, as in zoo_animals.py.
const PICTURES := 8.0           ## Per second, of the clips on the spot (IDLE in tools/animals/motion.py).
const FADE := 0.45              ## From one clip into the next (s).
const EVERY := 12               ## Ticks between two looks around.
const BODIES := 8               ## Animals near the player that one bumps into.
const TOUCH := 12.0             ## How near (m).
const SHADOWS := 70.0           ## How far away they cast one (m).
const WALKS_IN := 1.5           ## Somebody whose feet are this close to the height of the ground in an enclosure is in it (m).

enum { STAND, LOOK, FEED, WALK, RUN, LIE, DOWN, SWIM }
const CLIPS := ["stand", "look", "feed", "walk", "run", "lie", "down", "swim"]
enum { IDLE, GOING, SINKING, LYING, RISING, SWIMMING }

## How each kind behaves. walk, run: m/s; turn: degrees per second; long, wide: half of its body on the ground (m); lazy: how often it lies down; shy: how near somebody in its enclosure may come (m, 0: it does not care);
## herd: how far they stray from each other (m).
const WAYS := {
	"elephant": {"walk": 0.9, "run": 2.6, "turn": 22.0, "long": 2.6, "wide": 0.9, "lazy": 0.0, "shy": 0.0, "herd": 14.0},
	"giraffe": {"walk": 1.0, "run": 4.0, "turn": 32.0, "long": 1.5, "wide": 0.5, "lazy": 0.06, "shy": 5.0, "herd": 16.0},
	"zebra": {"walk": 0.95, "run": 5.0, "turn": 65.0, "long": 1.2, "wide": 0.35, "lazy": 0.1, "shy": 7.0, "herd": 12.0},
	"lion": {"walk": 0.8, "run": 4.0, "turn": 65.0, "long": 1.2, "wide": 0.4, "lazy": 0.6, "shy": 0.0, "herd": 14.0},
	"lioness": {"walk": 0.85, "run": 4.5, "turn": 70.0, "long": 1.15, "wide": 0.35, "lazy": 0.5, "shy": 0.0, "herd": 14.0},
	"oryx": {"walk": 0.95, "run": 5.0, "turn": 65.0, "long": 1.1, "wide": 0.35, "lazy": 0.2, "shy": 8.0, "herd": 12.0},
	"okapi": {"walk": 0.85, "run": 4.0, "turn": 55.0, "long": 1.1, "wide": 0.35, "lazy": 0.15, "shy": 8.0, "herd": 12.0},
	"bear": {"walk": 0.8, "run": 3.2, "turn": 55.0, "long": 1.0, "wide": 0.45, "lazy": 0.35, "shy": 0.0, "herd": 14.0},
	"polar": {"walk": 0.85, "run": 3.0, "turn": 50.0, "long": 1.15, "wide": 0.45, "lazy": 0.35, "shy": 0.0, "herd": 14.0},
	"baboon": {"walk": 0.8, "run": 3.4, "turn": 120.0, "long": 0.5, "wide": 0.22, "lazy": 0.45, "shy": 4.0, "herd": 9.0},
	"rhino": {"walk": 0.75, "run": 3.0, "turn": 30.0, "long": 1.7, "wide": 0.65, "lazy": 0.35, "shy": 0.0, "herd": 14.0},
	"panda": {"walk": 0.5, "run": 1.5, "turn": 50.0, "long": 0.75, "wide": 0.4, "lazy": 0.75, "shy": 0.0, "herd": 10.0},
	"flamingo": {"walk": 0.42, "run": 1.8, "turn": 100.0, "long": 0.35, "wide": 0.18, "lazy": 0.4, "shy": 5.0, "herd": 5.0},
	"penguin": {"walk": 0.2, "run": 0.7, "turn": 120.0, "long": 0.22, "wide": 0.18, "lazy": 0.08, "shy": 1.6, "herd": 4.0},
	"sealion": {"walk": 0.45, "run": 1.2, "turn": 55.0, "long": 1.0, "wide": 0.4, "lazy": 0.5, "shy": 2.5, "herd": 10.0, "swim": 1.5, "swim_turn": 80.0}}


## A piece of ground, or water, that animals can be on: a grid of how far it is to its edge, and how high it is.
class Yard:
	var name: String
	var wet: bool
	var x: float
	var y: float
	var z: float
	var wide: int
	var long: int
	var room: PackedByteArray
	var high: PackedByteArray
	var widest := 0.0
	var level := NAN                     ## Its height, if that is the same everywhere.
	var open := PackedInt32Array()       ## The cells with something of the ground in them.
	var animals: Array[Animal] = []

	## How far it is from there to the nearest edge or tree (m). 0 outside.
	func room_at(px: float, pz: float) -> float:
		var u := (px - x) / CELL
		var v := (pz - z) / CELL
		var i := int(floorf(u))
		var j := int(floorf(v))
		if i < 0 or j < 0 or i >= wide - 1 or j >= long - 1:
			return 0.0
		var k := i + j * wide
		u -= i
		v -= j
		return lerpf(lerpf(room[k], room[k + 1], u), lerpf(room[k + wide], room[k + wide + 1], u), v) * 0.1

	func high_at(px: float, pz: float) -> float:
		if not is_nan(level):
			return level
		var u := clampf((px - x) / CELL, 0.0, wide - 1.001)
		var v := clampf((pz - z) / CELL, 0.0, long - 1.001)
		var i := int(u)
		var j := int(v)
		var k := (i + j * wide) * 2
		var w := wide * 2
		u -= i
		v -= j
		return y + 0.01 * lerpf(lerpf(high.decode_u16(k), high.decode_u16(k + 2), u), lerpf(high.decode_u16(k + w), high.decode_u16(k + w + 2), u), v)

	## Whether the ground is even there, `much` around: not on the edge of the water or on a step.
	func even_at(p: Vector2, much: float) -> bool:
		if not is_nan(level):
			return true
		var h := high_at(p.x, p.y)
		return maxf(maxf(absf(high_at(p.x + much, p.y) - h), absf(high_at(p.x - much, p.y) - h)), maxf(absf(high_at(p.x, p.y + much) - h), absf(high_at(p.x, p.y - much) - h))) < 0.06

	## Whether one gets from a to b in a straight line, with that much room on both sides.
	func free_way(a: Vector2, b: Vector2, much: float) -> bool:
		var n := ceili(a.distance_to(b) / CELL)
		for i in range(1, n + 1):
			var p := a.lerp(b, float(i) / n)
			if room_at(p.x, p.y) < much:
				return false
		return true


class Kind:
	var name: String
	var number: int
	var made: AnimalKind
	var skin: RID                           ## its material
	var first := PackedFloat32Array()       ## Of each of CLIPS: its first row,
	var count := PackedFloat32Array()       ## how many pictures it has,
	var stride := PackedFloat32Array()      ## and how far a step of it goes.
	var batches: Array[InstanceBatch] = []  ## near, far, tiny
	var shade: InstanceBatch
	var near: float
	var far: float
	var seen: float
	var walk: float
	var run: float
	var turn: float
	var long: float
	var wide: float
	var lazy: float
	var shy: float
	var herd: float


class Animal:
	var number: int
	var kind: Kind
	var yard: Yard
	var at := Vector2.ZERO
	var yaw := 0.0
	var scale := 1.0
	var tone := 1.0
	var doing := IDLE
	var left := 0.0                 ## of what it does now (s)
	var goal := Vector2.ZERO
	var fast := false
	var speed := 0.0
	var clip := STAND
	var phase := 0.0
	var next := -1                  ## The clip it goes over to, -1 for none...
	var next_phase := 0.0
	var over := 0.0                 ## ...and how far it is.
	var deep := 0.0                 ## of a swimmer below the surface (m)...
	var dives := 0.0                ## ...and how long it stays down there to let another one pass (s).
	var under := 1              ## and how far down: 1 for below somebody at the surface, 2 for below a diver
	var version := -1               ## Which of its bodies is drawn, -1: none.
	var shaded := false
	var body := -1                  ## Which body for the physics it has.
	var free := false               ## The graphics card plays its clip: `phase` is where that was at clock 0.
	var last := 0                   ## The tick of its last step...
	var every := 1                  ## ...and how many go by until the next one, unless it is free.

var focus := Vector3.ZERO           ## The player.
var hour := 15.0
var camera: Camera3D
var animals: Array[Animal] = []
var yards: Array[Yard] = []
var kinds := {}                     ## name -> Kind
var _kinds: Array[Kind] = []        ## The same.
var _lively: Array[Animal] = []     ## Those that are drawn and not free.
var _may_decide := true             ## One of them looks for a place to go per tick, because that takes longest.
var _clock := 0.0                   ## For the clips of the free ones (s).
var last_ms := 0.0                  ## Time spent in the last tick (profiling).
var _area := Rect2()                ## Around all enclosures.
var _here := false                  ## Loaded, or about to be.
var _task := -1
var _read := {}                     ## What the worker found.
var _todo: Array[Kind] = []
var _rng := RandomNumberGenerator.new()
var _tick := 0
var _bodies: Array[AnimatableBody3D] = []
var _whose: Array[Animal] = []
var present: StaticBody3D            ## Among the baboons.


func _ready() -> void:
	_rng.seed = 1984
	var d := ParisMap.read("zoo.bin")
	for k in String(d["yards"]).split(" ").size():
		var at: PackedFloat32Array = d["at%d" % k]
		var size: PackedInt32Array = d["size%d" % k]
		var r := Rect2(at[0], at[2], size[0] * CELL, size[1] * CELL)
		_area = r if k == 0 else _area.merge(r)


func _exit_tree() -> void:
	if _task >= 0:
		WorkerThreadPool.wait_for_task_completion(_task)
		_task = -1
	for y: Yard in yards + _read.get("yards", []):
		y.animals.clear()


## Whether they are all there.
func ready() -> bool:
	return not animals.is_empty()


func _physics_process(delta: float) -> void:
	_tick += 1
	if _tick % EVERY == 0:
		_come_and_go()
	elif _tick % 3 == 1 and not _todo.is_empty():
		_finish_one()
	if animals.is_empty():
		last_ms = 0.0
		return
	var t := Time.get_ticks_usec()
	var eye := camera.global_position if camera != null else focus
	var ahead := -camera.global_basis.z if camera != null else Vector3.ZERO
	_clock += delta
	for i in range(_lively.size() - 1, -1, -1):
		var a := _lively[i]
		if (_tick + a.kind.number) % a.every == 0:      # all of a kind at once: that saves uploads
			_step(a, delta * (_tick - a.last))
			a.last = _tick
			_draw(a)
			if a.free:
				_lively.remove_at(i)
	_may_decide = true
	for i in range(_tick % EVERY, animals.size(), EVERY):
		var a := animals[i]
		_look_around(a, eye, ahead)
		if a.free:
			_wait(a, delta * EVERY)
	for k in _kinds:
		var seen := false
		for b in k.batches:
			if b.node.visible:
				seen = true
			b.flush()
		if seen:
			RenderingServer.material_set_param(k.skin, &"clock", _clock)
			k.shade.flush()
	if _tick % EVERY == 0:
		_give_bodies()
	_move_bodies()
	last_ms = (Time.get_ticks_usec() - t) * 0.001


# --- Loading ---------------------------------------------------------------------------------------------------------------------------------

func _come_and_go() -> void:
	var p := Vector2(focus.x, focus.z)
	var away := p.distance_to(p.clamp(_area.position, _area.end))
	if not _here and away < COMES:
		_here = true
		_task = WorkerThreadPool.add_task(_load, false, "Zoo")
	elif _here and away > GOES and _task < 0 and _todo.is_empty():
		_let_go()
	if _task >= 0 and WorkerThreadPool.is_task_completed(_task):
		WorkerThreadPool.wait_for_task_completion(_task)
		_task = -1
		_todo.assign(_read["kinds"].values())


## A part of one kind at a time: its pictures and bodies go to the graphics card.
func _finish_one() -> void:
	if not _todo.back().made.finish():
		return
	_add_kind(_todo.pop_back())
	if _todo.is_empty():
		yards = _read["yards"]
		animals = _read["animals"]
		_read = {}
		for a in animals:
			a.last = _tick
		for y in yards:
			if y.room_at(ZooPresent.AT.x + 1.5, ZooPresent.AT.y) > 0.0:
				present = ZooPresent.make(y.high_at(ZooPresent.AT.x, ZooPresent.AT.y))
				add_child(present)


## On a worker thread.
func _load() -> void:
	var d := ParisMap.read("zoo.bin")
	var found: Array[Yard] = []
	var living := {}
	var all: Array[Animal] = []
	var names := String(d["yards"]).split(" ")
	var on := String(d["on"]).split(" ")
	var here := String(d["kinds"]).split(" ")
	for k in names.size():
		var y := Yard.new()
		y.name = names[k]
		y.wet = on[k] == "water"
		var at: PackedFloat32Array = d["at%d" % k]
		y.x = at[0]
		y.y = at[1]
		y.z = at[2]
		var size: PackedInt32Array = d["size%d" % k]
		y.wide = size[0]
		y.long = size[1]
		y.room = d["room%d" % k]
		y.high = d["high%d" % k]
		_keep_clear(y, ZooPresent.AT, ZooPresent.ROOM)
		for i in y.room.size():
			if y.room[i] > 0:
				y.open.append(i)
				y.widest = maxf(y.widest, y.room[i] * 0.1)
		if range(y.room.size()).all(func(i: int) -> bool: return y.high.decode_u16(i * 2) == y.high.decode_u16(0)):
			y.level = y.y + y.high.decode_u16(0) * 0.01
		found.append(y)
		for part in here[k].split(","):
			var name := part.get_slice(":", 0)
			if not living.has(name):
				living[name] = _new_kind(name, living.size())
			for n in part.get_slice(":", 1).to_int():
				_settle(y, living[name], all)
	_read = {"yards": found, "kinds": living, "animals": all}


## Nobody walks through what stands there: the grid tells how far it is from every place, as from a wall.
func _keep_clear(y: Yard, p: Vector2, reach: float) -> void:
	if not Rect2(y.x, y.z, y.wide * CELL, y.long * CELL).has_point(p):
		return
	for i in y.room.size():
		if y.room[i] > 0:
			y.room[i] = mini(y.room[i], maxi(int((Vector2(y.x + (i % y.wide) * CELL, y.z + (i / y.wide) * CELL).distance_to(p) - reach) * 10.0), 0))


func _new_kind(name: String, number: int) -> Kind:
	var k := Kind.new()
	k.name = name
	k.number = number
	k.made = AnimalKind.new(name)
	for clip: String in CLIPS:
		var c: Vector3 = k.made.clips.get(clip, Vector3.ZERO)
		k.first.append(c.x)
		k.count.append(maxf(c.y, 1.0))
		k.stride.append(c.z)
	var ways: Dictionary = WAYS[name]
	k.walk = ways["walk"]
	k.run = ways["run"]
	k.turn = deg_to_rad(ways["turn"])
	k.long = ways["long"]
	k.wide = ways["wide"]
	k.lazy = ways["lazy"]
	k.shy = ways["shy"]
	k.herd = ways["herd"]
	return k


## On the main thread, once its bodies and pictures are finished.
func _add_kind(k: Kind) -> void:
	var made := k.made
	k.skin = made.material.get_rid()
	var size := maxf(made.meshes[0].get_aabb().size.y, k.long * 2.0)
	k.near = 9.0 + 5.0 * size
	k.far = 24.0 + 14.0 * size
	k.seen = minf(130.0 + 60.0 * size, 420.0)
	for i in AnimalKind.VERSIONS:
		k.batches.append(InstanceBatch.new(made.meshes[i], k.name.to_pascal_case() + ["Near", "Far", "Tiny"][i], false, 8))
		add_child(k.batches[i].node)
	k.shade = InstanceBatch.new(made.meshes[1], k.name.to_pascal_case() + "Shade", true, 8)
	k.shade.node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	add_child(k.shade.node)
	kinds[k.name] = k
	_kinds.append(k)


## Puts another one somewhere in an enclosure.
func _settle(y: Yard, k: Kind, all: Array[Animal]) -> void:
	var a := Animal.new()
	a.number = all.size()
	a.kind = k
	a.yard = y
	a.scale = _rng.randf_range(0.9, 1.05)
	a.tone = _rng.randf_range(0.9, 1.08)
	a.yaw = _rng.randf_range(-PI, PI)
	if not _place(a):
		return            # no room left
	if y.wet:
		a.doing = SWIMMING
		a.clip = SWIM
		a.goal = a.at
	elif _rng.randf() < _laziness(k):
		a.doing = LYING
		a.clip = LIE
		a.left = _rng.randf_range(5.0, 60.0)
	else:
		a.left = _rng.randf_range(0.0, 15.0)
	a.phase = _rng.randf()
	a.free = not y.wet
	y.animals.append(a)
	all.append(a)


func _place(a: Animal) -> bool:
	var y := a.yard
	var best := -INF
	for t in 60:
		var c := y.open[_rng.randi() % y.open.size()]
		var p := Vector2(y.x + (c % y.wide) * CELL, y.z + (c / y.wide) * CELL)
		var room := y.room_at(p.x, p.y)
		if room < a.kind.wide or not y.even_at(p, a.kind.long * 0.8):
			continue
		var score := minf(room - a.kind.long, 0.0) * 3.0
		for b in y.animals:
			var gap := b.at.distance_to(p) - a.kind.long - b.kind.long
			score += minf(gap, 0.0) * 5.0 - maxf(b.at.distance_to(p) - a.kind.herd, 0.0) * 0.2 / y.animals.size()
		if score > best:
			best = score
			a.at = p
		if best > -0.05 and t > 12:
			break
	return best > -4.0


func _let_go() -> void:
	_here = false
	for y in yards:
		y.animals.clear()       # they know each other: nothing would ever be freed
	animals.clear()
	yards.clear()
	for k: Kind in kinds.values():
		for b in k.batches:
			b.node.queue_free()
		k.shade.node.queue_free()
	if present != null:
		present.queue_free()
		present = null
	kinds.clear()
	_kinds.clear()
	_lively.clear()
	for i in _bodies.size():
		_drop_body(i)


# --- What they do ----------------------------------------------------------------------------------------------------------------------------

func _laziness(k: Kind) -> float:
	return minf(k.lazy * 2.5, 0.9) if hour < 6.5 or hour > 21.0 else k.lazy


## Which version is drawn, how often it moves, and who is there. A few times a second.
func _look_around(a: Animal, eye: Vector3, ahead: Vector3) -> void:
	var k := a.kind
	var to := Vector3(a.at.x, a.yard.y, a.at.y) - eye
	var d := to.length()
	var stay := 1.07        # nobody changes to and fro at a limit
	var v := 0 if d < k.near * (stay if a.version == 0 else 1.0) else 1 if d < k.far * (stay if a.version == 1 else 1.0) else 2 if d < k.seen * (stay if a.version == 2 else 1.0) else -1
	if v != a.version:
		if not a.free and v < 0:
			_lively.erase(a)        # it stops where it is until somebody can see it again
		elif not a.free and a.version < 0:
			a.last = _tick
			_lively.append(a)
		if a.version >= 0:
			k.batches[a.version].remove(a.number)
		if v >= 0:
			k.batches[v].add(a.number, _transform(a), _data(a))
		a.version = v
	var shaded := v >= 0 and d < SHADOWS and not a.yard.wet
	if shaded != a.shaded:
		a.shaded = shaded
		if shaded:
			k.shade.add(a.number, _transform(a), _data(a))
		else:
			k.shade.remove(a.number)
	a.every = 4 if d > 12.0 and to.dot(ahead) < 0.2 * d or d > 90.0 else 2 if d > 45.0 else 1
	if v < 0:
		return
	if a.doing == GOING and _somebody_ahead(a):
		_idle(a, _rng.randf_range(1.0, 3.0))
	elif a.doing == SWIMMING:
		_keep_apart(a)
	if k.shy > 0.0 and not a.fast and a.doing != SWIMMING and _is_in(a.yard):
		var gap := a.at.distance_to(Vector2(focus.x, focus.z)) - k.long
		if gap < k.shy:
			_flee(a)


## Whether the player is in that enclosure.
func _is_in(y: Yard) -> bool:
	return y.room_at(focus.x, focus.z) > 0.0 and absf(focus.y - y.high_at(focus.x, focus.z)) < WALKS_IN


func _somebody_ahead(a: Animal) -> bool:
	var ahead := Vector2(-sin(a.yaw), -cos(a.yaw))
	for b in a.yard.animals:
		if b == a:
			continue
		var to := b.at - a.at
		var gap := a.kind.long + (b.kind.long if absf(cos(a.yaw - b.yaw)) > 0.5 or b.doing == GOING else b.kind.wide + 0.3) + (0.8 if a.fast else 0.35)
		var along := to.dot(ahead)
		if along > 0.0 and along < gap and absf(to.cross(ahead)) < a.kind.wide + maxf(b.kind.wide, absf(sin(a.yaw - b.yaw)) * b.kind.long) + 0.1:
			return true
	return false


## Swimmers don't stop: they turn away from each other, and one of two dives. It goes below one that is diving itself.
func _keep_apart(a: Animal) -> void:
	var under := 0
	var turns := false
	for b in a.yard.animals:
		var gap := a.at - b.at
		var near := gap.length()
		if b == a or near > a.kind.long * 2.6:
			continue
		if a.number > b.number:
			under = maxi(under, 1 + (b.under if b.dives > 0.0 else 0))
		if turns:
			continue
		turns = true                    # away from the first of them only
		var ahead := Vector2(-sin(a.yaw), -cos(a.yaw))
		if near < 0.01 or gap.dot(ahead) < 0.3 * near:
			var aside := ahead.orthogonal() * (1.0 if ahead.cross(gap) < 0.0 else -1.0)
			var p := a.at + (aside + gap / maxf(near, 0.01)) * 2.5
			if a.yard.room_at(p.x, p.y) > 0.6:
				a.goal = p
				a.left = 2.0
			a.speed = minf(a.speed, 0.5) if gap.dot(ahead) < -0.5 * near else a.speed
	if under > 0:
		a.dives = 1.2
		a.under = under


func _flee(a: Animal) -> void:
	if a.doing == LYING or a.doing == SINKING:
		_get_up(a)
		return
	if a.doing == RISING:
		return
	var from := Vector2(focus.x, focus.z)
	var best := a.at.distance_to(from) + minf(a.kind.shy * 0.5, 2.0)
	var found := false
	for t in 14:
		var p := _some_place(a, 18.0)
		if p.x != INF and p.distance_to(from) > best and (p - a.at).normalized().dot((from - a.at).normalized()) < 0.5:
			best = p.distance_to(from)
			a.goal = p
			found = true
	if found:
		a.doing = GOING
		a.fast = true
		_play(a, RUN)


## A place within reach that it can see, with room to turn and nobody there. x is INF if there is none.
func _some_place(a: Animal, reach: float) -> Vector2:
	var y := a.yard
	var c := y.open[_rng.randi() % y.open.size()]
	var p := Vector2(y.x + (c % y.wide) * CELL, y.z + (c / y.wide) * CELL)
	var way := a.at.distance_to(p)
	if way > reach:
		p = a.at.lerp(p, reach * _rng.randf_range(0.5, 1.0) / way)
		way = a.at.distance_to(p)
	if way < a.kind.long * 1.5 or y.room_at(p.x, p.y) < minf(a.kind.long + 0.1, y.widest * 0.75) or not y.even_at(p, a.kind.long * 0.8) or not y.free_way(a.at, p, a.kind.wide + 0.05):
		return Vector2(INF, INF)
	for b in y.animals:
		if b == a:
			continue
		if b.at.distance_to(p) < a.kind.long + b.kind.long + 0.2 or b.doing == GOING and b.goal.distance_to(p) < a.kind.long + b.kind.long + 0.2:
			return Vector2(INF, INF)
		if Geometry2D.get_closest_point_to_segment(b.at, a.at, p).distance_to(b.at) < a.kind.wide + b.kind.long * 0.8 and a.at.distance_to(b.at) > a.kind.long + b.kind.long:
			return Vector2(INF, INF)
	return p


func _go_somewhere(a: Animal) -> bool:
	var mate := a.yard.animals[_rng.randi() % a.yard.animals.size()]
	for t in 8:
		var p := _some_place(a, 16.0 if not a.yard.wet else 30.0)
		if p.x != INF and (t > 5 or a.yard.wet or p.distance_to(mate.at) < a.kind.herd):
			a.goal = p
			return true
	return false


func _idle(a: Animal, secs: float) -> void:
	a.doing = IDLE
	a.fast = false
	a.left = secs
	_play(a, STAND)


func _get_up(a: Animal) -> void:
	_wake(a)
	a.doing = RISING
	if a.clip != DOWN:
		a.phase = 1.0 if a.clip == LIE else a.next_phase
	a.next = -1
	a.clip = DOWN


## From now on the graphics card plays its clip.
func _rest(a: Animal) -> void:
	a.phase = fposmod(a.phase - _clock * PICTURES / a.kind.count[a.clip], 1.0)
	a.free = true


func _wake(a: Animal) -> void:
	if a.free:
		a.free = false
		a.phase = fposmod(a.phase + _clock * PICTURES / a.kind.count[a.clip], 1.0)
		a.last = _tick
		if a.version >= 0:
			_lively.append(a)


## Goes over to another clip.
func _play(a: Animal, clip: int) -> void:
	if a.next >= 0:                     # still going over to one: whichever is the stronger one stays
		if a.over > 0.5:
			a.clip = a.next
			a.phase = a.next_phase
		a.next = -1
		a.over = 0.0
	if clip == a.clip:
		return
	_wake(a)
	a.next = clip
	a.next_phase = 0.0 if clip == DOWN else a.phase if clip == WALK or clip == RUN else _rng.randf()
	a.over = 0.0


func _decide(a: Animal) -> void:
	var dice := _rng.randf()
	if dice < _laziness(a.kind) * 0.5 and a.yard.room_at(a.at.x, a.at.y) > a.kind.long * 0.8:
		a.doing = SINKING
		_play(a, DOWN)
	elif dice < 0.5 and _go_somewhere(a):
		a.doing = GOING
		_play(a, WALK)
	else:
		a.left = _rng.randf_range(6.0, 25.0)
		_play(a, [STAND, LOOK, FEED, FEED][_rng.randi() % 4])


func _step(a: Animal, delta: float) -> void:
	var k := a.kind
	var gone := 0.0
	match a.doing:
		IDLE:
			a.speed = maxf(a.speed - 1.5 * delta, 0.0)
		GOING:
			gone = _walk(a, delta)
		SWIMMING:
			gone = _swim(a, delta)
		SINKING:
			if a.clip == DOWN and a.phase >= 1.0:
				a.doing = LYING
				a.clip = LIE
				a.next = -1
				a.phase = 0.0
				a.left = _rng.randf_range(25.0, 120.0)
		RISING:
			if a.phase <= 0.0:
				a.clip = STAND
				a.phase = 0.0
				a.doing = IDLE
				a.left = _rng.randf_range(1.0, 4.0)
	a.phase = _on(a, a.clip, a.phase, delta, gone)
	if a.next >= 0:
		a.next_phase = _on(a, a.next, a.next_phase, delta, gone)
		a.over += delta / FADE
		if a.over >= 1.0:
			a.clip = a.next
			a.phase = a.next_phase
			a.next = -1
			a.over = 0.0
	if a.next < 0 and a.speed == 0.0 and (a.doing == IDLE or a.doing == LYING):
		_rest(a)


## Those who are free: until they have something else to do.
func _wait(a: Animal, secs: float) -> void:
	a.left -= secs
	if a.left > 0.0 or a.version < 0 or not _may_decide:
		return
	_may_decide = false
	if a.doing == IDLE:
		_decide(a)
	elif hour < 6.5 or hour > 21.0:
		a.left = 60.0
	else:
		_get_up(a)


## Where a clip has got to after `delta`: those of a gait follow the ground, so that no foot slides.
func _on(a: Animal, clip: int, phase: float, delta: float, gone: float) -> float:
	var k := a.kind
	if clip == WALK or clip == RUN or clip == SWIM:
		return fposmod(phase + gone / (k.stride[clip] * a.scale), 1.0)
	if clip == DOWN:
		return clampf(phase + (-delta if a.doing == RISING else delta) * PICTURES * 0.75 / k.count[clip], 0.0, 1.0)
	return fposmod(phase + delta * PICTURES / k.count[clip], 1.0)


## Towards its goal. Returns how far its feet went.
func _walk(a: Animal, delta: float) -> float:
	var k := a.kind
	var to := a.goal - a.at
	var way := to.length()
	var off := wrapf(atan2(-to.x, -to.y) - a.yaw, -PI, PI)
	if way < 0.12 + a.speed * 0.3 or way < k.long and absf(off) > 1.0:
		_idle(a, _rng.randf_range(3.0, 14.0))
		return a.speed * delta
	var turned := clampf(off, -k.turn * delta, k.turn * delta) * (1.6 if a.fast else 1.0)
	a.yaw = wrapf(a.yaw + turned, -PI, PI)
	var want := (k.run if a.fast else k.walk) * clampf(1.0 - absf(off) * 0.8, 0.0, 1.0)
	if absf(off) > 0.2 and a.yard.room_at(a.at.x, a.at.y) < k.long:
		want = 0.0                      # no room for a bend here
	want = minf(want, 0.25 + way * 1.2)
	a.speed = move_toward(a.speed, want, delta * (3.0 if a.fast else 0.8))
	var ahead := a.at + Vector2(-sin(a.yaw), -cos(a.yaw)) * a.speed * delta
	if a.yard.room_at(ahead.x, ahead.y) < k.wide:
		a.speed = 0.0
		if absf(off) < 0.2:
			_idle(a, _rng.randf_range(1.0, 3.0))
	else:
		a.at = ahead
	return a.speed * delta + absf(turned) * k.long * 0.5


func _swim(a: Animal, delta: float) -> float:
	var k := a.kind
	var to := a.goal - a.at
	if to.length() < 1.2 or a.left <= 0.0:
		a.left = 12.0
		if not _go_somewhere(a):
			a.goal = a.at + Vector2.from_angle(_rng.randf_range(0.0, TAU)) * 1.3
			a.left = 0.6
		to = a.goal - a.at
	a.left -= delta
	var off := wrapf(atan2(-to.x, -to.y) - a.yaw, -PI, PI)
	var turned := clampf(off, -1.4 * delta, 1.4 * delta)
	a.yaw = wrapf(a.yaw + turned, -PI, PI)
	a.speed = move_toward(a.speed, float(WAYS[k.name]["swim"]) * clampf(1.2 - absf(off) * 0.7, 0.25, 1.0), delta * 0.8)
	var ahead := a.at + Vector2(-sin(a.yaw), -cos(a.yaw)) * a.speed * delta
	# Room for its nose and its tail, too, whichever way it turns. Who has less than that may still swim to where there is more.
	var room := a.yard.room_at(ahead.x, ahead.y)
	if room > k.long - k.wide + 0.05 or room > a.yard.room_at(a.at.x, a.at.y):
		a.at = ahead
	else:
		a.speed = 0.1
	# Its back and its head show, except when it dives.
	a.dives -= delta
	a.deep = move_toward(a.deep, 0.2 + 0.55 * a.under if a.dives > 0.0 else -0.27 + 0.6 * smoothstep(0.1, 0.9, sin(_clock * 0.55 + a.number * 2.1)), delta * (1.2 if a.dives > 0.0 else 0.8))
	return maxf(a.speed, 0.4) * delta


# --- Drawing ---------------------------------------------------------------------------------------------------------------------------------

func _transform(a: Animal) -> Transform3D:
	return Transform3D(Basis(Vector3.UP, a.yaw).scaled(Vector3.ONE * a.scale), Vector3(a.at.x, a.yard.high_at(a.at.x, a.at.y) - a.deep, a.at.y))


func _data(a: Animal) -> Color:
	var k := a.kind
	if a.free:
		return Color(k.first[a.clip], k.count[a.clip], -1.0 - a.phase, a.tone)
	return Color(k.first[a.clip] + a.phase * k.count[a.clip], k.first[a.next] + a.next_phase * k.count[a.next] if a.next >= 0 else 0.0, smoothstep(0.0, 1.0, a.over) if a.next >= 0 else 0.0, a.tone)


func _draw(a: Animal) -> void:
	var data := _data(a)
	var b := a.kind.batches[a.version]
	if a.speed > 0.0 or a.doing == GOING or a.doing == SWIMMING:
		var c := cos(a.yaw) * a.scale
		var s := sin(a.yaw) * a.scale
		var p := Vector3(a.at.x, a.yard.high_at(a.at.x, a.at.y) - a.deep, a.at.y)
		b.move_flat(a.number, c, s, a.scale, p)
		if a.shaded:
			a.kind.shade.move_flat(a.number, c, s, a.scale, p)
	b.set_custom(a.number, data)
	if a.shaded:
		a.kind.shade.set_custom(a.number, data)


# --- Bodies ----------------------------------------------------------------------------------------------------------------------------------

## The animals next to the player get something to bump into.
func _give_bodies() -> void:
	for i in _whose.size():
		var a := _whose[i]
		if a != null and a.at.distance_to(Vector2(focus.x, focus.z)) > TOUCH + 3.0 + a.kind.long:
			_drop_body(i)
	for a in animals:
		if a.body >= 0 or a.at.distance_to(Vector2(focus.x, focus.z)) > TOUCH + a.kind.long or absf(a.yard.y - focus.y) > 8.0:
			continue
		var i := _whose.find(null)
		if i < 0:
			if _bodies.size() == BODIES:
				return
			i = _bodies.size()
			var fresh := AnimatableBody3D.new()
			fresh.sync_to_physics = false
			fresh.collision_layer = Layers.WORLD
			fresh.collision_mask = 0
			var shape := CollisionShape3D.new()
			shape.shape = CapsuleShape3D.new()
			shape.rotation.x = PI * 0.5
			fresh.add_child(shape)
			add_child(fresh)
			_bodies.append(fresh)
			_whose.append(null)
		var body := _bodies[i]
		var shape: CollisionShape3D = body.get_child(0)
		var box := a.kind.made.meshes[0].get_aabb()
		var capsule: CapsuleShape3D = shape.shape
		capsule.radius = a.kind.wide * a.scale
		capsule.height = maxf(a.kind.long * 1.7, a.kind.wide * 2.0 + 0.01) * a.scale
		shape.position.y = clampf(box.size.y * 0.55, capsule.radius, 1.6) * a.scale
		body.name = "Animal%d" % i
		body.set_meta("kind", a.kind.name)
		body.process_mode = Node.PROCESS_MODE_INHERIT
		body.global_transform = Transform3D(Basis(Vector3.UP, a.yaw), _transform(a).origin)
		body.reset_physics_interpolation()
		_whose[i] = a
		a.body = i


func _move_bodies() -> void:
	for i in _whose.size():
		var a := _whose[i]
		if a != null and (a.speed > 0.0 or a.doing == GOING):
			_bodies[i].global_transform = Transform3D(Basis(Vector3.UP, a.yaw), Vector3(a.at.x, a.yard.high_at(a.at.x, a.at.y) - a.deep, a.at.y))


func _drop_body(i: int) -> void:
	if _whose[i] != null:
		_whose[i].body = -1
		_whose[i] = null
	_bodies[i].process_mode = Node.PROCESS_MODE_DISABLED
