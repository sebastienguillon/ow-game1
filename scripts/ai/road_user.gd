class_name RoadUser
extends RefCounted
## Anything that takes up space on the road, as traffic sees it.

const CAR_HALF := 2.9          ## No car or lorry reaches further than this from its middle (m). A bus does, and is treated as one: see `over`.

var pos := Vector3.ZERO
var fwd := Vector3.FORWARD     ## Flat, unit length.
var speed := 0.0
var half_length := 2.3:
	set(value):
		half_length = value
		over = maxf(value - CAR_HALF, 0.0)
var half_width := 0.92
var over := 0.0                ## How much further than a car it reaches from its middle (m): 0 for all but the bus.
var vehicle: Vehicle = null    ## The physics car, if there is one.
var rear: RearSection = null   ## The part behind the joint of an articulated bus.
var cell := -1                 ## Packed grid cell key in TrafficManager._grid (-1 when unlisted).


## Copies the state of the physics car.
func sync() -> void:
	pos = vehicle.global_position
	fwd = vehicle.heading()
	speed = vehicle.forward_speed
