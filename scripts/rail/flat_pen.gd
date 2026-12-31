class_name FlatPen
extends RailPen
## A pen for a room of its own, with straight walls, wherever it lies: x along it, y up from its floor, z to the left of x (to the right with -1 as its last number, as beside a line that one
## looks back along). All that RailPen can draw it can, too.

var base := Vector3.ZERO                  ## The middle of the floor.
var ahead := Vector3.RIGHT                ## The way of x,
var left := Vector3.FORWARD               ## and of z.


func _init(middle_at: Vector3, along: Vector3, chunk_shift: Vector3, towards := 1.0) -> void:
	super(null, 0.0, towards, chunk_shift)
	base = middle_at
	ahead = Vector3(along.x, 0.0, along.z).normalized()
	left = Vector3(ahead.z, 0.0, -ahead.x) * towards


func at(x: float, y: float, z: float) -> Vector3:
	return base + ahead * x + left * z + Vector3.UP * y + shift
