class_name Embrace
extends Node3D
## Two people take each other in their arms, from wherever they stand, and let go again.
##
## Like BoardingAct it is a matter of times: both take two steps towards each other, open their arms, close them, hold each other, and step back.
## Puppet works out the limbs for every picture. The first one puts the arms around the waist of the second, who puts theirs around the first one's neck.
##
## The places of each are in the frame of their own skeleton: they look along +Z and their left is +X. Each stands a little to their own left, so
## that heads and feet pass each other on the right.

signal finished

const APART := 0.31              ## Between their hips (m).
const ASIDE := 0.05              ## So far each stands to the left of the middle (m).
const BACK := 0.30               ## So far each steps back at the end (m).
const CLOSE := 0.95              ## Until when they have come together (s)...
const HOLD := 6.6                ## ...and until when they hold each other.
const PARTING := 1.25            ## How long it takes to let go (s).

var time := 0.0
var _ends := HOLD                ## When they begin to let go.
var _pair: Array[Half] = []


## One of the two.
class Half:
	var person: Person
	var puppet: Puppet
	var place: Transform3D               ## Where they stand in the embrace, in its frame.
	var other: Transform3D               ## From the frame of the other's skeleton to that of theirs.
	var hips: Transform3D                ## Standing.
	var feet: Array[Transform3D] = []
	var came_hips: Transform3D           ## At the start.
	var came_feet: Array[Transform3D] = []
	var first := 0                       ## The foot that goes first.


## `a` and `b` are in the tree, near each other and on their feet. Each of them is lifted out of their parent until release().
static func between(parent: Node, a: Person, b: Person) -> Embrace:
	var e := Embrace.new()
	e.name = "Embrace"
	e.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	parent.add_child(e)
	var from := a.global_position
	var to := b.global_position
	var ahead := Vector3(to.x - from.x, 0.0, to.z - from.z)
	ahead = ahead.normalized() if ahead.length_squared() > 1e-4 else -a.global_basis.z
	e.global_transform = Transform3D(Basis.looking_at(ahead), (from + to) * 0.5)
	for who: Person in [a, b]:
		e._add(who, 1.0 if e._pair.is_empty() else -1.0)
	for i in 2:
		var me := e._pair[i]
		me.other = _skeleton(me.place).affine_inverse() * _skeleton(e._pair[1 - i].place)
	e._show(0.0)
	return e


## Models look along +Z, whoever they belong to along -Z.
static func _skeleton(place: Transform3D) -> Transform3D:
	return place * Transform3D(Basis(Vector3.UP, PI))


func _add(who: Person, way: float) -> void:
	var h := Half.new()
	h.person = who
	var there := global_transform.affine_inverse() * who.global_transform
	h.place = Transform3D(Basis(Vector3.UP, 0.0 if way > 0.0 else PI), Vector3(-ASIDE * way, 0.0, APART * 0.5 * way))
	h.place.origin.y = there.origin.y      # each on their own ground, should there be a step
	who.get_parent().remove_child(who)
	add_child(who)
	who.transform = h.place
	h.puppet = who.hold_still()
	var p := h.puppet
	var came := _skeleton(h.place).affine_inverse() * _skeleton(there)
	h.came_hips = came * p.place(p.pelvis)
	for k in 2:
		h.came_feet.append(came * p.place(p.legs[k].end))
	h.hips = p.hips_of("idle")
	p.mix("idle", "idle", 0.0)
	p.put_hips(h.hips.origin, h.hips.basis)
	for k in 2:
		h.feet.append(p.place(p.legs[k].end))
	h.first = Puppet.LEFT if h.came_feet[0].origin.z < h.came_feet[1].origin.z else Puppet.RIGHT      # the one further behind
	_pair.append(h)


func _process(delta: float) -> void:
	time += delta
	_show(time)
	if time >= _ends + PARTING:
		set_process(false)
		finished.emit()


## They part now, or as soon as they have come together.
func let_go() -> void:
	_ends = minf(_ends, maxf(time, CLOSE + 0.3))


## Where one of them stands: on the ground below the hips.
func standing(i: int) -> Transform3D:
	var h := _pair[i]
	var at := _hips(h, time).origin
	return global_transform * h.place * Transform3D(Basis.IDENTITY, Vector3(-at.x, 0.0, -at.z))


## Gives both people back, and is gone. Whoever calls this puts them somewhere.
func release() -> Array[Person]:
	set_process(false)
	var out: Array[Person] = []
	for h in _pair:
		h.person.let_go()
		h.puppet.skel.force_update_all_bone_transforms()      # while it is still in the tree (see BoardingAct.release)
		remove_child(h.person)
		out.append(h.person)
	queue_free()
	return out


func _hips(h: Half, t: float) -> Transform3D:
	var u := smoothstep(0.0, CLOSE - 0.1, t)
	var back := smoothstep(_ends + 0.35, _ends + PARTING - 0.05, t) * BACK
	return Transform3D(h.came_hips.basis.orthonormalized().slerp(h.hips.basis.orthonormalized(), smoothstep(0.0, 0.6, t)),
		h.came_hips.origin.lerp(h.hips.origin, u) - Vector3(0.0, 0.015 * sin(PI * u), back))


func _foot(h: Half, k: int, t: float) -> Transform3D:
	var from := 0.04 if k == h.first else 0.42
	var u := smoothstep(from, from + 0.40, t)
	var a := h.came_feet[k]
	var b := h.feet[k]
	var out := Transform3D(a.basis.orthonormalized().slerp(b.basis.orthonormalized(), u), a.origin.lerp(b.origin, u))
	out.origin.y += 0.06 * sin(PI * u)
	var since := _ends + (0.40 if k != h.first else 0.78)
	var v := smoothstep(since, since + 0.38, t)
	out.origin += Vector3(0.0, 0.05 * sin(PI * v), -BACK * v)
	return out


func _show(t: float) -> void:
	# How far they are in each other's arms.
	var held := smoothstep(0.45, CLOSE + 0.25, t) * (1.0 - smoothstep(_ends, _ends + 0.7, t))
	var sway := sin(t * 1.5) * held
	var breath := sin(t * 2.3)
	for i in 2:
		var h := _pair[i]
		var p := h.puppet
		var way := 1.0 if i == 0 else -1.0
		p.mix("idle", "idle", 0.0, 1.0 - smoothstep(0.0, 0.3, t))
		var hips := _hips(h, t)
		hips.origin.x += 0.012 * sway * way
		p.put_hips(hips.origin, hips.basis)
		# A little forward, and with the upper body to their own left: there is the shoulder to lean on.
		p.bend(Vector3.RIGHT, (0.10 if i == 0 else 0.05) * held + 0.006 * breath, 0.8)
		p.bend(Vector3.BACK, (-0.05 + 0.012 * sway * way) * held, 1.0)
		var tilt := (0.20 if i == 0 else 0.16) * held
		p.turn(p.neck, Basis(Vector3.BACK, tilt * 0.4) * p.place(p.neck).basis)
		p.turn(p.head, Basis(Vector3.BACK, tilt * 0.6) * Basis(Vector3.RIGHT, (0.10 if i == 0 else 0.0) * held) * p.place(p.head).basis)
		p.look((0.22 if i == 0 else 0.30) * held)
		for k in 2:
			var f := _foot(h, k, t)
			p.reach(p.legs[k], f.origin, Vector3(0.12 if k == Puppet.LEFT else -0.12, 0.3, 1.0))
			p.turn(p.legs[k].end, f.basis)
	var open := smoothstep(0.10, 0.62, t) * (1.0 - smoothstep(_ends + 0.25, _ends + 0.95, t))
	if open > 0.0:
		var shut := smoothstep(0.55, CLOSE + 0.22, t) * (1.0 - smoothstep(_ends, _ends + 0.45, t))
		for i in 2:
			for k in 2:
				_put_hand(i, k, open, shut)


## One hand of one of them: beside the other with open arms, then behind them.
func _put_hand(i: int, k: int, open: float, shut: float) -> void:
	var h := _pair[i]
	var o := _pair[1 - i].puppet
	var own := 1.0 if k == Puppet.LEFT else -1.0      # their own side, in the frame of their skeleton
	var side := -own                                  # the same side in that of the other
	var wide: Vector3
	var goal: Vector3
	var fingers: Vector3      # once they lie on the back
	if i == 0:
		# One hand on her waist, the other between her shoulder blades.
		var back := o.place(o._spine[2] if k == Puppet.LEFT else o._spine[0]).origin
		wide = back + Vector3(side * 0.42, 0.0, 0.10)
		goal = back + Vector3(side * 0.13, -0.02 if k == Puppet.LEFT else 0.02, -0.128)
		fingers = Vector3(-side, 0.35 if k == Puppet.LEFT else -0.1, -0.12)
	else:
		var neck := o.place(o.neck).origin
		wide = neck + Vector3(side * 0.40, -0.02, 0.12)
		goal = neck + Vector3(side * 0.13, 0.04 if k == Puppet.LEFT else 0.0, -0.125)
		fingers = Vector3(-side, -0.12, -0.10)
	var to := h.other * wide.lerp(goal, shut)
	var arm := h.puppet.arms[k]
	h.puppet.reach(arm, to, Vector3(own * 0.8, -0.5 if i == 0 else -0.25, -0.1), open)
	h.puppet.lay(arm, h.other.basis * fingers, Vector3.UP, shut)
