class_name RoadUser
extends RefCounted
## Anything that takes up space on the road, as traffic sees it.

var pos := Vector3.ZERO
var fwd := Vector3.FORWARD     ## Flat, unit length.
var speed := 0.0
var half_length := 2.3
var half_width := 0.92
var vehicle: Vehicle = null    ## The physics car, if there is one.
var cell := Vector2i(1 << 30, 0)  ## Where TrafficManager's grid has it.


## Copies the state of the physics car.
func sync() -> void:
	pos = vehicle.global_position
	fwd = vehicle.heading()
	speed = vehicle.forward_speed
