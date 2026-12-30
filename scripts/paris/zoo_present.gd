class_name ZooPresent
## A Christmas present in the baboons' enclosure: a nod to "Le Père Noël est une ordure" (1982), like the telephone booth with the bullet hole (PhoneBooths). ZooAnimals puts it there and takes it away again.

const AT := Vector2(5331.0, 2408.6)        ## On the southern lawn, towards the visitors' path (the game's x and z).
const YAW := 0.42
const HALF := Vector3(0.23, 0.155, 0.17)   ## Half its size (m).
const ROOM := 0.32                         ## The baboons keep this far from its middle.

const PAPER := Color(0.21, 0.0015, 0.004)       ## Dark, because the film bleaches what the sun shines on.
const RIBBON := Color(0.46, 0.25, 0.035)
const WIDE := 0.021                        ## Half the width of the ribbon.


static func make(height: float) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.name = "Present"
	body.collision_layer = Layers.WORLD
	body.collision_mask = 0
	body.transform = Transform3D(Basis(Vector3.UP, YAW), Vector3(AT.x, height, AT.y))
	body.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = HALF * 2.0
	shape.shape = box
	shape.position.y = HALF.y
	body.add_child(shape)
	var seen := MeshInstance3D.new()
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/present.gdshader")
	seen.mesh = _mesh(m)
	seen.visibility_range_end = 160.0
	body.add_child(seen)
	return body


static func _mesh(m: Material) -> ArrayMesh:
	var b := MeshBuilder.new()
	# The box, without its underside.
	for axis in 3:
		var u := Vector3.ZERO
		var v := Vector3.ZERO
		u[(axis + 1) % 3] = HALF[(axis + 1) % 3]
		v[(axis + 2) % 3] = HALF[(axis + 2) % 3]
		for way: float in [-1.0, 1.0]:
			var n := Vector3.ZERO
			n[axis] = way
			if n == Vector3.DOWN:
				continue
			var c := Vector3(0.0, HALF.y, 0.0) + n * HALF[axis]
			_quad(b, [c - u - v, c + u - v, c + u + v, c - u + v], n, PAPER, true)
	# The ribbon goes around it both ways, a hair above the paper.
	var out := 0.0025
	for x: bool in [true, false]:
		var along := Vector3.RIGHT if x else Vector3.BACK
		var across := Vector3.BACK if x else Vector3.RIGHT
		var half := HALF.x if x else HALF.z
		var top := HALF.y * 2.0 + out + (0.0 if x else 0.001)
		_quad(b, [along * -half - across * WIDE + Vector3.UP * top, along * half - across * WIDE + Vector3.UP * top, along * half + across * WIDE + Vector3.UP * top, along * -half + across * WIDE + Vector3.UP * top], Vector3.UP, RIBBON)
		for way: float in [-1.0, 1.0]:
			var p := along * way * (half + out)
			_quad(b, [p - across * WIDE, p + across * WIDE, p + across * WIDE + Vector3.UP * top, p - across * WIDE + Vector3.UP * top], along * way, RIBBON)
	# The bow: six loops, four loose ends and a knot.
	var knot := Vector3.UP * (HALF.y * 2.0 + 0.012)
	for i in 6:
		var turn := Basis(Vector3.UP, i * TAU / 6.0 + 0.3)
		var long := 0.095 if i % 2 == 0 else 0.078
		var lift := 0.045 if i % 2 == 0 else 0.070
		var line: Array[Vector3] = []
		for k in 13:
			var t := TAU * k / 12.0
			line.append(knot + turn * Vector3(long * (1.0 - cos(t)) * 0.5, lift * (1.0 - cos(t)) * 0.5 + 0.026 * sin(t) * (1.0 - cos(t)) * 0.75, 0.0))
		_strip(b, line, turn.z, 0.019)
	for i in 4:
		var turn := Basis(Vector3.UP, i * TAU / 4.0 + 0.75)
		var line: Array[Vector3] = []
		for k in 8:
			var t := k / 7.0
			line.append(knot + turn * Vector3(0.135 * t, 0.020 * sin(t * 7.0) * (1.0 - t * 0.5) + 0.004 - 0.008 * t, 0.018 * sin(t * 4.0)))
		_strip(b, line, turn.z, 0.013)
	for k in 3:
		var turn := Basis(Vector3.UP, k * PI / 3.0)
		var line: Array[Vector3] = []
		for j in 7:
			var t := PI * j / 6.0
			line.append(knot + turn * Vector3(-0.017 * cos(t), 0.014 * sin(t) + 0.002, 0.0))
		_strip(b, line, turn.z, 0.013)
	return b.commit(null, m)


## A piece of ribbon along a line, seen from both sides.
static func _strip(b: MeshBuilder, line: Array[Vector3], across: Vector3, half: float) -> void:
	for i in line.size() - 1:
		var p := line[i]
		var q := line[i + 1]
		if p.distance_squared_to(q) < 1e-8:
			continue
		var n := (q - p).cross(across).normalized()
		for way: float in [-1.0, 1.0]:
			_quad(b, [p - across * half, q - across * half, q + across * half, p + across * half], n * way, RIBBON)


static func _quad(b: MeshBuilder, p: Array, n: Vector3, color: Color, paper := false) -> void:
	# The paper runs on around the edges: x and z along the ground, y up the sides.
	var uv := []
	for c: Vector3 in p:
		uv.append(Vector2(c.x + c.z, c.y) if absf(n.y) < 0.5 else Vector2(c.x, c.z + HALF.y * 2.0))
	b.add_quad(p[0], p[1], p[2], p[3], n, color, uv[0], uv[1], uv[2], uv[3], Vector2(1.0 if paper else 0.0, 0.0))
