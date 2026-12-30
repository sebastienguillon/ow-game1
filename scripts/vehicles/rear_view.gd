class_name RearView
extends Node3D
## What one sees and bumps into of the rear part of an articulated bus (Vehicle.rear says where it is), and the bellows before it.
## VehicleFactory puts it together.

const FEEL := 1.3              ## Its wheels look for the road so far above and below where they were (m).
const GIVE := 0.10             ## The springs let a wheel go up and down by this much (m).

var skins: Array[MeshInstance3D] = []       ## Everything that is painted and lit like the front part.
var wheels: Array[Node3D] = []              ## Left and right.
var bellows: MeshInstance3D
var shape: CollisionShape3D                 ## A child of the vehicle: both parts are one body.
var box_at := Vector3.ZERO                  ## The middle of that box, in this node.
var track := 2.0
var radius := 0.5
var _spin := 0.0
var _up := PackedFloat32Array([0.0, 0.0])   ## How far each wheel is above the axle's place on the road.
var _bend := Vector2(INF, 0.0)
static var _ray: PhysicsRayQueryParameters3D


## One tick: the axle finds its ground, then follows the front part of `v`, whose place on the road is `front`.
func pull(v: Vehicle, front: Transform3D, delta: float) -> void:
	var r := v.rear
	if _ray == null:
		_ray = PhysicsRayQueryParameters3D.new()
		_ray.collision_mask = Layers.WORLD
	var space := v.get_world_3d().direct_space_state
	var ground := 0.0
	var found := 0
	for side in 2:
		var at := r.place * Vector3((side - 0.5) * track, 0.0, 0.0)
		_ray.from = at + Vector3.UP * FEEL
		_ray.to = at + Vector3.DOWN * FEEL
		var hit := space.intersect_ray(_ray)
		_up[side] = 0.0
		if not hit.is_empty():
			_up[side] = (hit["position"] as Vector3).y
			ground += _up[side]
			found += 1
	var lean := 0.0
	if found == 2:
		ground *= 0.5
		lean = (_up[1] - _up[0]) / track
		r.axle.y = lerpf(r.axle.y, ground, 1.0 - exp(-15.0 * delta))
		for side in 2:
			_up[side] = clampf(_up[side] - r.axle.y - lean * (side - 0.5) * track, -GIVE, GIVE)
	else:
		# In the air it hangs behind the front part.
		_up.fill(-GIVE)
		r.axle.y = lerpf(r.axle.y, (front * Vector3(0.0, 0.0, r.joint + r.reach)).y, 1.0 - exp(-8.0 * delta))
	r.speed = v.forward_speed
	r.follow(front, lean)
	_spin = fmod(_spin - v.forward_speed / radius * delta, TAU)
	settle(v, front)


## Puts everything where the rear part is.
func settle(v: Vehicle, front: Transform3D) -> void:
	transform = v.global_transform.affine_inverse() * v.rear.place
	var bend := v.rear.turned(front)
	# Moving a shape makes the physics put the whole body together again.
	if bend.distance_squared_to(_bend) > 1e-5:
		_bend = bend
		shape.transform = transform * Transform3D(Basis.IDENTITY, box_at)
		bellows.set_instance_shader_parameter("bend", bend)
	if v.animate_wheels:
		for side in 2:
			wheels[side].transform = Transform3D(Basis(Vector3.RIGHT, _spin), Vector3((side - 0.5) * track, radius + _up[side], 0.0))


func set_look(look: Vector4) -> void:
	for mi in skins:
		mi.set_instance_shader_parameter("look", look)
