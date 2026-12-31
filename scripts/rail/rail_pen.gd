class_name RailPen
extends RefCounted
## Draws what stands beside a line, in the line's own measure: x is how far along it something lies from the middle of a station (towards the end where its stairs are), y its height above the
## top of the rails, and z how far to the side. Most things stand on both sides: `side` is 1 on the left (seen in direction 0) and -1 on the right, and z counts from the middle outwards.
##
## It has no state but where it stands, so each worker thread makes its own.

enum { TOP = 1, BELOW = 2, NEAR = 4, FAR = 8, START = 16, END = 32, SIDES = 12, ENDS = 48, ALL = 63 }

var line: RailLine
var middle := 0.0
var way := 1.0
var shift := Vector3.ZERO


func _init(on: RailLine, from: float, towards: float, chunk_shift: Vector3) -> void:
	line = on
	middle = from
	way = towards
	shift = chunk_shift


func at(x: float, y: float, z: float) -> Vector3:
	var p := line.at(middle + way * x, z)
	p.y += y
	return p + shift


## A flat piece with four corners, whose front looks roughly along `hint` (x along the line, y up, z to the left).
func quad(mb: MeshBuilder, a: Vector3, b: Vector3, c: Vector3, d: Vector3, hint: Vector3, tint: Color, finish: Vector2, uv := PackedVector2Array()) -> void:
	var p := at(a.x, a.y, a.z)
	var q := at(b.x, b.y, b.z)
	var r := at(c.x, c.y, c.z)
	var s := at(d.x, d.y, d.z)
	var n := (r - p).cross(s - q)
	if n.length_squared() < 0.0000001:
		return
	n = n.normalized()
	var ahead := at(a.x + 0.5, 0.0, 0.0) - at(a.x - 0.5, 0.0, 0.0)
	var left := Vector3(ahead.z, 0.0, -ahead.x) * way
	if n.dot(ahead * hint.x + Vector3.UP * hint.y + left * hint.z) < 0.0:
		n = -n
	if uv.is_empty():
		mb.add_quad(p, q, r, s, n, tint, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, finish)
	else:
		mb.add_quad(p, q, r, s, n, tint, uv[0], uv[1], uv[2], uv[3], finish)


## A box from x0 to x1 and from `near` to `far` beside the line. Its lower and upper edges may lie elsewhere at x1.
func slant(mb: MeshBuilder, side: float, x0: float, x1: float, near: float, far: float, low0: float, high0: float, low1: float, high1: float, tint: Color, finish: Vector2, faces: int) -> void:
	var n := side * near
	var f := side * far
	if faces & TOP:
		quad(mb, Vector3(x0, high0, n), Vector3(x1, high1, n), Vector3(x1, high1, f), Vector3(x0, high0, f), Vector3.UP, tint, finish)
	if faces & BELOW:
		quad(mb, Vector3(x0, low0, n), Vector3(x1, low1, n), Vector3(x1, low1, f), Vector3(x0, low0, f), Vector3.DOWN, tint, finish)
	if faces & NEAR:
		quad(mb, Vector3(x0, low0, n), Vector3(x1, low1, n), Vector3(x1, high1, n), Vector3(x0, high0, n), Vector3(0.0, 0.0, -side), tint, finish)
	if faces & FAR:
		quad(mb, Vector3(x0, low0, f), Vector3(x1, low1, f), Vector3(x1, high1, f), Vector3(x0, high0, f), Vector3(0.0, 0.0, side), tint, finish)
	if faces & START:
		quad(mb, Vector3(x0, low0, n), Vector3(x0, low0, f), Vector3(x0, high0, f), Vector3(x0, high0, n), Vector3.LEFT, tint, finish)
	if faces & END:
		quad(mb, Vector3(x1, low1, n), Vector3(x1, low1, f), Vector3(x1, high1, f), Vector3(x1, high1, n), Vector3.RIGHT, tint, finish)


func box(mb: MeshBuilder, side: float, x0: float, x1: float, near: float, far: float, low: float, high: float, tint: Color, finish: Vector2, faces: int) -> void:
	slant(mb, side, x0, x1, near, far, low, high, low, high, tint, finish, faces)


## A piece of a roof or a ceiling between two lines along the track: p and q are (distance from the middle, height).
func slope(mb: MeshBuilder, side: float, x0: float, x1: float, p: Vector2, q: Vector2, upper: bool, tint: Color, finish: Vector2, uv := PackedVector2Array()) -> void:
	quad(mb, Vector3(x0, p.y, side * p.x), Vector3(x1, p.y, side * p.x), Vector3(x1, q.y, side * q.x), Vector3(x0, q.y, side * q.x), Vector3.UP if upper else Vector3.DOWN, tint, finish, uv)


## A sign: its middle, width and height, and which way it looks (x: 1 towards the stairs, -1 away from them, 0 across the line, then z says to which side).
func sign_at(mb: MeshBuilder, title: String, x: float, y: float, z: float, wide: float, high: float, looks: Vector2, lit: float, part: int) -> void:
	var r: Rect2 = StationSigns.AT[title]
	var h := high * 0.5
	var w := wide * 0.5
	# To the right as one reads it.
	var right := Vector3(0.0, 0.0, looks.x * way) if looks.x != 0.0 else Vector3(-looks.y * way, 0.0, 0.0)
	var m := Vector3(x, y, z)
	quad(mb, m - right * w + Vector3.DOWN * h, m + right * w + Vector3.DOWN * h, m + right * w + Vector3.UP * h, m - right * w + Vector3.UP * h, Vector3(looks.x, 0.0, looks.y), Color(1.0, 1.0, 1.0, lit),
		Vector2(part, 0.0), PackedVector2Array([Vector2(r.position.x, r.end.y), r.end, Vector2(r.end.x, r.position.y), r.position]))


## An upright block that is pointed at both ends, along the line or across it: whoever runs into it slides off to one side.
func pointed(mb: MeshBuilder, x: float, z: float, long: float, wide: float, across: bool, low: float, high: float, tint: Color, finish: Vector2) -> void:
	var tip := Vector2(0.0, long) if across else Vector2(long, 0.0)
	var flank := Vector2(wide, 0.0) if across else Vector2(0.0, wide)
	for a: float in [-1.0, 1.0]:
		for b: float in [-1.0, 1.0]:
			var p := Vector2(x, z) + tip * a
			var q := Vector2(x, z) + flank * b
			quad(mb, Vector3(p.x, low, p.y), Vector3(q.x, low, q.y), Vector3(q.x, high, q.y), Vector3(p.x, high, p.y), Vector3(tip.x * a * wide + flank.x * b * long, 0.0, tip.y * a * wide + flank.y * b * long), tint, finish)
	quad(mb, Vector3(x - tip.x, high, z - tip.y), Vector3(x + flank.x, high, z + flank.y), Vector3(x + tip.x, high, z + tip.y), Vector3(x - flank.x, high, z - flank.y), Vector3.UP, tint, finish)
