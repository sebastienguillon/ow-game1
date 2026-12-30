class_name RearSection
extends RoadUser
## The rear part of an articulated bus: a body on one axle that hangs on a joint and follows it.
##
## Its axle only ever rolls towards the joint, so it cuts every corner by as much as a real one does. It is a RoadUser of its
## own (RoadUser.rear of the front part), because a bus in a bend is not one box. `pos` is the middle of its body.

const MOST := 0.90             ## The joint turns no further than this (rad).

var joint := 0.0               ## From the middle of the front part back to the joint (m)...
var reach := 0.0               ## ...from there to the axle...
var middle := 0.0              ## ...and from the axle forward to the middle of the body.
var trail := 0.0               ## How much further back than the front part it goes when the bus is straight (m).
var axle := Vector3.ZERO       ## On the road, between its wheels.
var place := Transform3D.IDENTITY  ## Where its model stands: the axle, and the way to the joint.


## For a preset of VehicleFactory.REARS, behind a front part of this half length.
static func of(p: Dictionary, front_half: float) -> RearSection:
	var r := RearSection.new()
	r.joint = p["joint"]
	r.reach = p["reach"]
	r.middle = p["middle"]
	r.half_length = float(p["length"]) * 0.5
	r.half_width = float(p["width"]) * 0.5
	r.trail = r.joint + r.reach - r.middle + r.half_length - front_half
	return r


## Another one in the same place.
func twin() -> RearSection:
	var r := RearSection.new()
	r.joint = joint
	r.reach = reach
	r.middle = middle
	r.half_length = half_length
	r.half_width = half_width
	r.trail = trail
	r.axle = axle
	r.place = place
	r.pos = pos
	r.fwd = fwd
	r.vehicle = vehicle
	return r


## In line with the front part, which stands on the road at `front`.
func straighten(front: Transform3D) -> void:
	axle = front * Vector3(0.0, 0.0, joint + reach)
	follow(front)


## Goes where the front part pulls or pushes it. `lean`: how much higher its right wheels stand than the left ones, per metre.
func follow(front: Transform3D, lean := 0.0) -> void:
	var at := front * Vector3(0.0, 0.0, joint)
	var to := (at - axle).normalized()
	var ahead := Vector2(-front.basis.z.x, -front.basis.z.z).normalized()
	var way := Vector2(to.x, to.z).normalized()
	var bend := ahead.angle_to(way)
	if absf(bend) > MOST:
		way = ahead.rotated(clampf(bend, -MOST, MOST))
	var flat := sqrt(maxf(1.0 - to.y * to.y, 0.01))
	to = Vector3(way.x * flat, to.y, way.y * flat)
	axle = at - to * reach
	fwd = Vector3(way.x, 0.0, way.y)
	pos = axle + to * middle
	var right := Vector3(-way.y, lean, way.x)
	right = (right - to * right.dot(to)).normalized()
	place = Transform3D(right, right.cross(to), -to, axle)


## The same above the middle of its body.
func middle_place() -> Transform3D:
	return Transform3D(place.basis, axle - place.basis.z * middle)


## How the front part stands seen from this one: turned to the left, and pitched up (rad).
func turned(front: Transform3D) -> Vector2:
	var d := -front.basis.z * place.basis
	return Vector2(atan2(-d.x, -d.z), asin(clampf(d.y, -1.0, 1.0)))
