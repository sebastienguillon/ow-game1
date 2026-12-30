class_name Puppet
extends RefCounted
## Poses a Person by hand: a mix of two clips, the hips anywhere, and arms and legs that reach for a place.
##
## All places are in the frame of the skeleton: in it people face +Z and their left is +X. (Under a Person that is turned by half a turn.)

const LEFT := 0
const RIGHT := 1
const SPINE: Array[String] = ["spine_01", "spine_02", "spine_03"]

static var _known := {}          ## Model and clip -> [rotations of all bones, place of the hips], at the start of the clip.

var person: Person
var skel: Skeleton3D
var pelvis := 0
var head := 0
var neck := 0
var legs: Array[Limb] = []       ## Left and right.
var arms: Array[Limb] = []
var _spine: Array[int] = []
var _from: Array[Quaternion] = []        ## The pose at the start.
var _parents: Array[int] = []


## Three bones that bend in the middle.
class Limb:
	var root: int
	var mid: int
	var end: int
	var axis: Vector3        ## About which it bends, in the frame of the first bone.


## Of a person, or only of a skeleton that sits already (that is enough for `lie_back`).
func _init(of: Person, bones: Skeleton3D = null) -> void:
	person = of
	skel = bones if bones != null else of.find_children("*", "Skeleton3D", true, false)[0]
	pelvis = skel.find_bone("pelvis")
	head = skel.find_bone("head")
	neck = skel.find_bone("neck_01")
	for b in SPINE:
		_spine.append(skel.find_bone(b))
	for i in skel.get_bone_count():
		_from.append(skel.get_bone_pose_rotation(i))
		_parents.append(skel.get_bone_parent(i))
	# At the wheel elbows and knees are bent: that tells how they bend.
	if of != null:
		mix("drive", "drive", 0.0)
	for s: String in ["_l", "_r"]:
		legs.append(_limb("thigh" + s, "calf" + s, "foot" + s))
		arms.append(_limb("upperarm" + s, "lowerarm" + s, "hand" + s))
	for i in _from.size():
		skel.set_bone_pose_rotation(i, _from[i])


func _limb(a: String, b: String, c: String) -> Limb:
	var out := Limb.new()
	out.root = skel.find_bone(a)
	out.mid = skel.find_bone(b)
	out.end = skel.find_bone(c)
	var p := place(out.root)
	var q := place(out.mid).origin
	out.axis = p.basis.inverse() * (q - p.origin).cross(place(out.end).origin - q).normalized()
	return out


## Where a bone is.
func place(bone: int) -> Transform3D:
	return skel.get_bone_global_pose(bone)


func turn(bone: int, to: Basis) -> void:
	skel.set_bone_pose_rotation(bone, (place(_parents[bone]).basis.inverse() * to).get_rotation_quaternion())


## Hips of a clip.
func hips_of(clip: String) -> Transform3D:
	var c := _clip(clip)
	return _above() * Transform3D(Basis((c[0] as Array[Quaternion])[pelvis]), c[1])


func _above() -> Transform3D:
	return place(_parents[pelvis]) if _parents[pelvis] >= 0 else Transform3D.IDENTITY


func _clip(clip: String) -> Array:
	var key := person.who + "/" + clip
	if not _known.has(key):
		var turns: Array[Quaternion] = []
		for i in skel.get_bone_count():
			turns.append(skel.get_bone_rest(i).basis.get_rotation_quaternion())
		var at := skel.get_bone_rest(pelvis).origin
		var a := person.clip_of(clip)
		for t in a.get_track_count():
			var bone := skel.find_bone(a.track_get_path(t).get_concatenated_subnames())
			if bone < 0:
				continue
			if a.track_get_type(t) == Animation.TYPE_ROTATION_3D:
				turns[bone] = a.rotation_track_interpolate(t, 0.0)
			elif a.track_get_type(t) == Animation.TYPE_POSITION_3D and bone == pelvis:
				at = a.position_track_interpolate(t, 0.0)
		_known[key] = [turns, at]
	return _known[key]


## All bones between two clips. `start` is how much is left of the pose the person had when it began.
func mix(a: String, b: String, share: float, start := 0.0) -> void:
	var p: Array[Quaternion] = _clip(a)[0]
	var q: Array[Quaternion] = _clip(b)[0]
	for i in p.size():
		var r := p[i] if share <= 0.0 else (q[i] if share >= 1.0 else p[i].slerp(q[i], share))
		if start > 0.0:
			r = r.slerp(_from[i], start)
		skel.set_bone_pose_rotation(i, r)


func put_hips(at: Vector3, to: Basis) -> void:
	var up := _above()
	skel.set_bone_pose_position(pelvis, up.affine_inverse() * at)
	skel.set_bone_pose_rotation(pelvis, (up.basis.inverse() * to).get_rotation_quaternion())


## Bends the back by `angle` about `axis`; the head goes along with only a part of it.
func bend(axis: Vector3, angle: float, head_too := 0.4) -> void:
	if absf(angle) < 0.001:
		return
	for b in _spine:
		turn(b, Basis(axis, angle / _spine.size()) * place(b).basis)
	turn(neck, Basis(axis, -angle * (1.0 - head_too) * 0.5) * place(neck).basis)
	turn(head, Basis(axis, -angle * (1.0 - head_too) * 0.5) * place(head).basis)


## Lets somebody who sits lie back by `angle` (rad), as in a very low car. The hands stay where they are: at the wheel, or in the lap.
func lie_back(right: Vector3, angle: float) -> void:
	if angle < 0.001:
		return
	var hands: Array[Transform3D] = [place(arms[LEFT].end), place(arms[RIGHT].end)]
	bend(right, -angle, 0.0)      # they still look at the road
	for k in 2:
		reach(arms[k], hands[k].origin, Vector3.DOWN + right * (0.5 if k == LEFT else -0.5))
		turn(arms[k].end, hands[k].basis)


## Turns the head about the vertical, the neck half as far.
func look(angle: float) -> void:
	turn(neck, Basis(Vector3.UP, angle * 0.4) * place(neck).basis)
	turn(head, Basis(Vector3.UP, angle * 0.6) * place(head).basis)


## Bends a limb until its end is at `to`, or as close as it gets. `pole` is where its middle points. `share` 0 leaves it as it is.
func reach(limb: Limb, to: Vector3, pole: Vector3, share := 1.0) -> void:
	if share <= 0.0:
		return
	var a := place(limb.root)
	var b := place(limb.mid)
	var c := place(limb.end)
	var ab := b.origin - a.origin
	var bc := c.origin - b.origin
	var la := ab.length()
	var lb := bc.length()
	var way := c.origin.lerp(to, share) - a.origin
	var d := clampf(way.length(), absf(la - lb) + 0.02, (la + lb) * 0.997)
	way = way.normalized()
	if share < 1.0:
		var now := ab - way * ab.dot(way)
		pole = now.normalized().lerp(pole.normalized(), share) if now.length_squared() > 1e-5 else pole
	var side := pole - way * pole.dot(way)
	if side.length_squared() < 1e-6:
		side = way.cross(Vector3.RIGHT if absf(way.x) < 0.9 else Vector3.UP)
	side = side.normalized()
	var along := (la * la - lb * lb + d * d) / (2.0 * d)
	var mid := way * along + side * sqrt(maxf(la * la - along * along, 0.0))
	var n := side.cross(way)
	var first := _frame(mid, n) * _frame(ab, a.basis * limb.axis).transposed()
	turn(limb.root, first * a.basis)
	var second := _frame(way * d - mid, n) * _frame(first * bc, n).transposed()
	turn(limb.mid, second * first * b.basis)


## Turns a hand so that the fingers point along `fingers` and the thumb towards `thumb`. Which way the palm looks follows from that.
func lay(limb: Limb, fingers: Vector3, thumb: Vector3, share := 1.0) -> void:
	var suffix := skel.get_bone_name(limb.end).right(2)
	var hand := place(limb.end)
	var back := hand.basis.inverse()
	var f := back * (place(skel.find_bone("middle_01" + suffix)).origin - hand.origin)
	var t := back * (place(skel.find_bone("thumb_02" + suffix)).origin - hand.origin)
	var to := _frame(fingers, thumb) * _frame(f, t).transposed()
	turn(limb.end, Basis(hand.basis.get_rotation_quaternion().slerp(to.get_rotation_quaternion(), share)))


static func _frame(y: Vector3, n: Vector3) -> Basis:
	y = y.normalized()
	n = (n - y * n.dot(y)).normalized()
	return Basis(n, y, n.cross(y))
