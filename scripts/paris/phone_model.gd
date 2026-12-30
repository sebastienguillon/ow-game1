class_name PhoneModel
## The telephone booth of the PTT as it stood all over Paris from 1975 on, called "La Parisienne": brushed aluminium, clear glass on all four sides, and a band of
## brown plastic under the roof, with TELEPHONE on three sides and a receiver over the door.
##
## Measured in the leaflet of its maker and in photos of the PTT (1975 to 1982). The middle of its foot on the sidewalk is the origin, and the door faces +Z. The telephone hangs in the
## far left corner, as seen from the door. Two kinds of them: the blue one with a dial on its sloping top, for calls within the city, and the large grey one with four slots for coins.
## tools/phone_booth.py draws the signs and the faces of the telephones.

const HALF := 0.505            ## Of the cabin (m).
const POST := 0.115            ## Width of the corner posts.
const BASE := 0.05             ## How far the concrete foot stands out of the sidewalk. All heights below count from its top.
const FOOT := 0.55             ## Half the width of the foot.
const DEEP := 0.28             ## How far the foot goes down, for streets that slope.
const EAVES := 2.215
const TOP := 2.30
const HEIGHT := BASE + TOP + 0.015
const OPEN := HALF - POST      ## Half the width between two posts.

const FACE := 0.497            ## Outer face of the rails...
const BACK := 0.452            ## ...and the inner one.
const GLASS := 0.476
const RAILS := [[0.0, 0.064], [0.22, 0.323], [1.08, 1.215], [1.97, 2.055], [2.19, EAVES]]
const PANES := [[0.323, 1.08], [1.215, 1.97]]
const BAND := [2.055, 2.19]
const SKIRT := [0.064, 0.22]
## The door: its leaf (x), the glass in it, and its rails.
const LEAF := [-0.383, 0.300]
const LIGHT := [-0.340, 0.255]
const DOOR_PANES := [[0.255, 1.045], [1.185, 1.965]]
const DOOR_BAND := [2.045, 2.198]
const LEAF_FACE := 0.491
const SILL := 0.045          ## The gap under it.

const METAL_COLOR := Color(0.36, 0.375, 0.39)
const BEAD := Color(0.27, 0.28, 0.295)            ## The strips that hold the glass.
const DARK := Color(0.055, 0.057, 0.06)
const JOINT := Color(0.12, 0.125, 0.13)           ## Not black: as wide as a pencil, a black joint looks dashed.
const BROWN := Color(0.033, 0.015, 0.008)
const COLUMN := Color(0.048, 0.027, 0.018)
const STONE := Color(0.33, 0.32, 0.30)
const BLUE := Color(0.034, 0.062, 0.090)
const GREY := Color(0.300, 0.315, 0.330)
const BLACK := Color(0.012, 0.012, 0.013)
const RED := Color(0.125, 0.010, 0.007)
const PAGES := Color(0.42, 0.35, 0.22)

## Where the pictures lie in assets/street/phone_booth.png (pixels), as in tools/phone_booth.py.
const ATLAS := 1024.0
const SIGN_AT := Rect2(0, 0, 912, 164)
const ARCH_AT := Rect2(0, 172, 822, 164)
const URBAN_AT := Rect2(0, 344, 400, 272)
const LONG_AT := Rect2(412, 344, 440, 664)
const CARD_AT := Rect2(0, 640, 128, 368)
const NOTE_AT := Rect2(140, 640, 256, 180)

## Kinds in phone_booth.gdshader (UV2.x). UV2.y is the roughness, COLOR.a how much of the light in the booth gets there.
enum { METAL, PAINTED, PRINT, SIGN, DIFFUSER, CONCRETE }

static var cabin: ArrayMesh          ## Without its foot, glass and telephone.
static var foot: ArrayMesh
static var whole: ArrayMesh          ## Cabin and foot.
static var glass: ArrayMesh
static var phones: Array[ArrayMesh]  ## The blue one, the grey one.
static var far: ArrayMesh            ## All of it for afar, without glass. Casts the shadow of the near one, too.
static var material: ShaderMaterial
static var pane: ShaderMaterial
static var hole: ArrayMesh           ## The bullet hole in the booth of the film, on the pane it lies in.

const HOLE_SIDE := 0.74              ## Of its picture, which tools/bullet_hole.py draws (m).
const HOLE_IN := 1                   ## In the film the telephone hangs at the back on the right, and the door is on the left: the upper pane of the right side.


static func prepare() -> void:
	if whole != null:
		return
	material = ShaderMaterial.new()
	material.shader = load("res://shaders/phone_booth.gdshader")
	material.set_shader_parameter("faces", load("res://assets/street/phone_booth.png"))
	pane = ShaderMaterial.new()
	pane.shader = load("res://shaders/phone_glass.gdshader")
	var b := MeshBuilder.new()
	_cabin(b)
	cabin = b.commit(null, material)
	b = MeshBuilder.new()
	_foot(b)
	foot = b.commit(null, material)
	b = MeshBuilder.new()
	_cabin(b)
	_foot(b)
	whole = b.commit(null, material)
	b = MeshBuilder.new()
	_panes(b)
	glass = b.commit(null, pane)
	phones.clear()
	for blue: bool in [true, false]:
		b = MeshBuilder.new()
		_telephone(b, blue)
		phones.append(b.commit(null, material))
	b = MeshBuilder.new()
	_from_afar(b)
	far = b.commit(null, material)
	hole = _hole()


# --- The cabin ------------------------------------------------------------------------------------

## A side of the booth: x runs to the right as one looks at it from outside, z towards the one who looks. 0 is the door, 1 the right side.
static func side(k: int) -> Transform3D:
	return Transform3D(Basis(Vector3.UP, k * PI * 0.5), Vector3.UP * BASE)


static func _cabin(b: MeshBuilder) -> void:
	for k in 4:
		_post(b, side(k))
		if k > 0:
			_wall(b, side(k))
	_door(b, side(0))
	var up := Vector3.UP * BASE
	var at := Transform3D(Basis.IDENTITY, up)
	# The roof: a flat box that stands out all around, with a raised middle.
	var e := 0.535
	_block(b, at, Vector3(-e, EAVES, -e), Vector3(e, TOP, e), METAL_COLOR, METAL, 0.45)
	_block(b, at, Vector3(-0.45, TOP - 0.01, -0.45), Vector3(0.45, TOP + 0.015, 0.45), METAL_COLOR, METAL, 0.45, 0.0, Vector3.DOWN)
	# The ceiling: a white sheet with two tubes behind it, in a frame.
	var c := 2.200
	_flat(b, at, Rect2(-BACK, -BACK, BACK * 2.0, BACK * 2.0), c, Vector3.DOWN, METAL_COLOR, METAL, 0.5, 1.0)
	for x: float in [-0.36, 0.01]:
		_flat(b, at, Rect2(x, -0.36, 0.35, 0.72), c - 0.006, Vector3.DOWN, Color(0.80, 0.81, 0.80), DIFFUSER, 0.6, 1.0)
	# The floor, and its underside for when the booth lies on its back.
	_flat(b, at, Rect2(-0.46, -0.46, 0.92, 0.92), 0.012, Vector3.UP, Color(0.17, 0.175, 0.18), METAL, 0.55, 1.0)
	_flat(b, at, Rect2(-HALF, -HALF, HALF * 2.0, HALF * 2.0), 0.0, Vector3.DOWN, Color(0.10, 0.10, 0.10), PAINTED, 0.8)


## The post at the right end of a side, with its outer edge taken off.
static func _post(b: MeshBuilder, at: Transform3D) -> void:
	var r := 0.013
	var line: Array[Vector2] = [Vector2(OPEN, OPEN), Vector2(OPEN, GLASS), Vector2(OPEN, HALF), Vector2(HALF - r, HALF), Vector2(HALF - r * 0.3, HALF - r * 0.3), Vector2(HALF, HALF - r), Vector2(HALF, OPEN), Vector2(GLASS, OPEN), Vector2(OPEN, OPEN)]
	for i in line.size() - 1:
		var p := line[i]
		var q := line[i + 1]
		var n := Vector3(p.y - q.y, 0.0, q.x - p.x).normalized()
		var inside := 1.0 if i == 0 or i == 7 else 0.0          # the lamp only reaches what lies within the glass
		_quad(b, at, [Vector3(p.x, 0.0, p.y), Vector3(q.x, 0.0, q.y), Vector3(q.x, EAVES, q.y), Vector3(p.x, EAVES, p.y)], n, METAL_COLOR, METAL, 0.42, inside)


## One of the three sides that don't open.
static func _wall(b: MeshBuilder, at: Transform3D) -> void:
	for r: Array in RAILS:
		_sheet(b, at, -OPEN, OPEN, r[0], r[1], FACE, true, METAL_COLOR, METAL, 0.42, 0.0)
		_sheet(b, at, -OPEN, OPEN, r[0], r[1], BACK, false, METAL_COLOR, METAL, 0.42, 1.0)
	for y: Array in [[SKIRT[0], true], [SKIRT[1], false], [BAND[0], true], [BAND[1], false]]:
		_shelf(b, at, -OPEN, OPEN, y[0], y[1], FACE, FACE - 0.012, 0.0)
	for p: Array in PANES:
		_shelf(b, at, -OPEN, OPEN, p[0], true)
		_shelf(b, at, -OPEN, OPEN, p[1], false)
		_beads(b, at, -OPEN, OPEN, p[0], p[1], 0.016)
	_sheet(b, at, -OPEN, OPEN, SKIRT[0], SKIRT[1], FACE - 0.006, true, BROWN, PAINTED, 0.30, 0.0)
	_sheet(b, at, -OPEN, OPEN, SKIRT[0], SKIRT[1], BACK + 0.004, false, METAL_COLOR, METAL, 0.42, 1.0)
	_frame(b, at, -OPEN, OPEN, BAND[0], BAND[1], 0.010, FACE - 0.003, FACE - 0.007, true, BEAD, 0.0)
	_picture(b, at, -OPEN + 0.009, OPEN - 0.009, BAND[0] + 0.0, BAND[1] - 0.0, FACE - 0.007, true, SIGN_AT, SIGN, 0.28, 0.0)
	# From inside one reads it the wrong way round, and pale.
	_picture(b, at, -OPEN, OPEN, BAND[0], BAND[1], BACK + 0.004, false, SIGN_AT, SIGN, 0.45, 1.0)


static func _door(b: MeshBuilder, at: Transform3D) -> void:
	var back := LEAF_FACE - 0.036
	var m := METAL_COLOR
	# The strip that the leaf hangs on, and the shadow in the joints around it.
	_sheet(b, at, LEAF[1] + 0.007, OPEN, 0.0, EAVES, FACE, true, m, METAL, 0.42, 0.0)
	_sheet(b, at, LEAF[1] - 0.004, OPEN, 0.0, EAVES, BACK, false, m, METAL, 0.42, 1.0)
	for x: Array in [[-OPEN, LEAF[0] + 0.002], [LEAF[1] - 0.002, LEAF[1] + 0.009]]:
		_sheet(b, at, x[0], x[1], 0.0, EAVES, LEAF_FACE - 0.012, true, JOINT, PAINTED, 0.7, 0.0)
	_sheet(b, at, -OPEN, OPEN, 0.0, SILL + 0.01, LEAF_FACE - 0.012, true, DARK, PAINTED, 0.7, 0.0)
	_sheet(b, at, -OPEN, OPEN, 2.18, EAVES, LEAF_FACE - 0.012, true, JOINT, PAINTED, 0.7, 0.0)
	# The leaf: two stiles with a plate, a rail and the band between them.
	for w: Array in [[LEAF_FACE, true], [back, false]]:
		var inside := 0.0 if w[1] else 1.0
		for x: Array in [[LEAF[0], LIGHT[0]], [LIGHT[1], LEAF[1]]]:
			_sheet(b, at, x[0], x[1], SILL, 2.205, w[0], w[1], m, METAL, 0.42, inside)
		for y: Array in [[SILL, DOOR_PANES[0][0]], [DOOR_PANES[0][1], DOOR_PANES[1][0]], [DOOR_PANES[1][1], 2.205]]:
			_sheet(b, at, LIGHT[0], LIGHT[1], y[0], y[1], w[0], w[1], m, METAL, 0.42, inside)
	for x: Array in [[LEAF[0], -1.0], [LEAF[1], 1.0]]:
		_quad(b, at, [Vector3(x[0], SILL, back), Vector3(x[0], SILL, LEAF_FACE), Vector3(x[0], 2.205, LEAF_FACE), Vector3(x[0], 2.205, back)], Vector3(x[1], 0.0, 0.0), m, METAL, 0.42, 0.0)
	for p: Array in DOOR_PANES:
		_shelf(b, at, LIGHT[0], LIGHT[1], p[0], true, LEAF_FACE, back)
		_shelf(b, at, LIGHT[0], LIGHT[1], p[1], false, LEAF_FACE, back)
		for x: Array in [[LIGHT[0], 1.0], [LIGHT[1], -1.0]]:
			_quad(b, at, [Vector3(x[0], p[0], back), Vector3(x[0], p[0], LEAF_FACE), Vector3(x[0], p[1], LEAF_FACE), Vector3(x[0], p[1], back)], Vector3(x[1], 0.0, 0.0), m, METAL, 0.42, 0.5)
		_beads(b, at, LIGHT[0], LIGHT[1], p[0], p[1], 0.012, LEAF_FACE - 0.006, back + 0.004)
	# The band lies on the leaf, as thick as a finger.
	var d := LEAF_FACE + 0.006
	_picture(b, at, LEAF[0] + 0.008, LEAF[1] - 0.008, DOOR_BAND[0], DOOR_BAND[1], d, true, ARCH_AT, SIGN, 0.28, 0.0)
	for y: Array in [[DOOR_BAND[0], Vector3.DOWN], [DOOR_BAND[1], Vector3.UP]]:
		_quad(b, at, [Vector3(LEAF[0] + 0.008, y[0], back), Vector3(LEAF[1] - 0.008, y[0], back), Vector3(LEAF[1] - 0.008, y[0], d), Vector3(LEAF[0] + 0.008, y[0], d)], y[1], BROWN, PAINTED, 0.3, 0.0)
	# One pulls the door by a plate that stands off its rail.
	_block(b, at, Vector3(-0.394, 1.045, LEAF_FACE - 0.002), Vector3(-0.300, 1.185, 0.522), Color(0.085, 0.088, 0.092), METAL, 0.40)


static func _foot(b: MeshBuilder) -> void:
	var at := Transform3D.IDENTITY
	var r := 0.012
	_flat(b, at, Rect2(-FOOT + r, -FOOT + r, (FOOT - r) * 2.0, (FOOT - r) * 2.0), BASE, Vector3.UP, STONE, CONCRETE, 0.9)
	for k in 4:
		var s := Transform3D(Basis(Vector3.UP, k * PI * 0.5), Vector3.ZERO)
		_quad(b, s, [Vector3(-FOOT, BASE - r, FOOT), Vector3(FOOT, BASE - r, FOOT), Vector3(FOOT - r, BASE, FOOT - r), Vector3(-FOOT + r, BASE, FOOT - r)], Vector3(0.0, 0.707, 0.707), STONE, CONCRETE, 0.9, 0.0)
		_quad(b, s, [Vector3(-FOOT, -DEEP, FOOT), Vector3(FOOT, -DEEP, FOOT), Vector3(FOOT, BASE - r, FOOT), Vector3(-FOOT, BASE - r, FOOT)], Vector3.BACK, STONE, CONCRETE, 0.9, 0.0)


## One sheet of glass per opening, seen from both sides.
static func _panes(b: MeshBuilder) -> void:
	for k in 4:
		for i in 2:
			var y: Array = DOOR_PANES[i] if k == 0 else PANES[i]
			var x0: float = LIGHT[0] if k == 0 else -OPEN
			var x1: float = LIGHT[1] if k == 0 else OPEN
			var z := LEAF_FACE - 0.018 if k == 0 else GLASS
			var c := 0.008
			var corners := [Vector3(x0 + c, y[0] + c, z), Vector3(x1 - c, y[0] + c, z), Vector3(x1 - c, y[1] - c, z), Vector3(x0 + c, y[1] - c, z)]
			var at := side(k)
			b.add_quad(at * corners[0], at * corners[1], at * corners[2], at * corners[3], at.basis.z, Color.WHITE, Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1), Vector2(i, k))


static func _hole() -> ArrayMesh:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/phone_hole.gdshader")
	m.set_shader_parameter("hole", load("res://assets/street/bullet_hole.png"))
	m.render_priority = 1          # after the pane
	var b := MeshBuilder.new()
	var at := side(HOLE_IN) * Transform3D(Basis.IDENTITY, Vector3(0.0, (PANES[1][0] + PANES[1][1]) * 0.5, GLASS + 0.001))
	var h := HOLE_SIDE * 0.5
	b.add_quad(at * Vector3(-h, -h, 0.0), at * Vector3(h, -h, 0.0), at * Vector3(h, h, 0.0), at * Vector3(-h, h, 0.0), at.basis.z, Color.WHITE, Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0))
	return b.commit(null, m)


## The openings with glass, in the space of the booth: [middle, half the width along x, half the height, its side]. For the splinters.
static func openings() -> Array:
	var out := []
	for k in 4:
		for i in 2:
			var y: Array = DOOR_PANES[i] if k == 0 else PANES[i]
			var x := Vector2(LIGHT[0], LIGHT[1]) if k == 0 else Vector2(-OPEN, OPEN)
			out.append([side(k) * Vector3((x.x + x.y) * 0.5, (y[0] + y[1]) * 0.5, GLASS), (x.y - x.x) * 0.5, (y[1] - y[0]) * 0.5, k])
	return out


# --- The telephones -------------------------------------------------------------------------------

## Where the telephone hangs: x runs to the right as one stands before it, z towards the one who calls.
static func corner() -> Transform3D:
	return Transform3D(Basis(Vector3.UP, 1.0), Vector3(-0.250, BASE, -0.225))


static func _telephone(b: MeshBuilder, blue: bool) -> void:
	var at := corner()
	# A brown column from the floor up, cut back at its foot.
	var tall := 1.56 if blue else 1.62
	_extrude(b, at, [Vector2(-0.120, 0.012), Vector2(-0.055, 0.012), Vector2(0.0, 0.11), Vector2(0.0, tall), Vector2(-0.120, tall)], 0.16, COLUMN, PAINTED, 0.45)
	if blue:
		var y := 1.075
		var body := [Vector2(-0.005, y), Vector2(0.165, y), Vector2(0.180, y + 0.012), Vector2(0.180, y + 0.185), Vector2(0.172, y + 0.193), Vector2(0.172, y + 0.215), Vector2(0.180, y + 0.222),
			Vector2(0.180, y + 0.236), Vector2(0.088, y + 0.375), Vector2(-0.005, y + 0.375)]
		var paints := [BLUE, BLUE, BLUE, BLUE, Color(0.21, 0.20, 0.185), BLUE, BLUE, BLUE, BLUE]
		_extrude(b, at, body, 0.125, BLUE, PAINTED, 0.38, paints)
		_face(b, at, Vector2(0.180, y + 0.236), Vector2(0.088, y + 0.375), 0.119, URBAN_AT)
		_block(b, at, Vector3(0.045, y + 0.197, 0.170), Vector3(0.105, y + 0.211, 0.174), DARK, PAINTED, 0.5, 1.0)          # where the coin goes in
		_block(b, at, Vector3(-0.045, y + 0.030, 0.178), Vector3(0.045, y + 0.090, 0.186), Color(0.024, 0.044, 0.064), PAINTED, 0.4, 1.0)
		_block(b, at, Vector3(-0.152, y + 0.235, 0.050), Vector3(-0.125, y + 0.262, 0.110), Color(0.10, 0.105, 0.11), METAL, 0.4, 1.0)          # the hook
		_receiver(b, at * Transform3D(Basis.IDENTITY, Vector3(-0.150, y + 0.150, 0.082)))
		_cord(b, at, [Vector3(-0.150, y + 0.045, 0.085), Vector3(-0.158, y - 0.09, 0.090), Vector3(-0.135, y - 0.20, 0.085), Vector3(-0.085, y - 0.19, 0.075), Vector3(-0.060, y - 0.08, 0.070), Vector3(-0.055, y + 0.004, 0.070)])
		_quad(b, at, [Vector3(-0.055, y + 0.395, 0.002), Vector3(0.075, y + 0.395, 0.002), Vector3(0.075, y + 0.476, 0.002), Vector3(-0.055, y + 0.476, 0.002)], Vector3.BACK, Color.WHITE, PRINT, 0.6, 1.0, NOTE_AT)
	else:
		var y := 1.02
		var front: Array[Vector2] = [Vector2(0.200, y), Vector2(0.235, y + 0.115), Vector2(0.150, y + 0.375), Vector2(0.150, y + 0.515)]
		_extrude(b, at, [Vector2(-0.005, y), front[0], front[1], front[2], front[3], Vector2(-0.005, y + 0.515)], 0.165, GREY, PAINTED, 0.42)
		# The picture of its front, bent along with it.
		var length := 0.0
		for i in 3:
			length += front[i].distance_to(front[i + 1])
		var from := 0.0
		for i in 3:
			var to := from + front[i].distance_to(front[i + 1]) / length
			var r := Rect2(LONG_AT.position.x, LONG_AT.position.y + LONG_AT.size.y * (1.0 - to), LONG_AT.size.x, LONG_AT.size.y * (to - from))
			_face(b, at, front[i], front[i + 1], 0.161, r)
			from = to
		_block(b, at, Vector3(-0.135, y + 0.335, 0.150), Vector3(-0.085, y + 0.365, 0.200), BLACK, PAINTED, 0.4, 1.0)
		_receiver(b, at * Transform3D(Basis(Vector3.RIGHT, -0.22), Vector3(-0.110, y + 0.265, 0.232)))
		_cord(b, at, [Vector3(-0.110, y + 0.160, 0.262), Vector3(-0.118, y + 0.02, 0.275), Vector3(-0.150, y - 0.12, 0.235), Vector3(-0.185, y - 0.13, 0.160), Vector3(-0.190, y - 0.02, 0.095), Vector3(-0.166, y + 0.07, 0.075)])
	var home := Transform3D(Basis.IDENTITY, Vector3.UP * BASE)
	if not blue:
		# A shelf on the rail behind.
		_block(b, home, Vector3(0.0, 1.100, -BACK), Vector3(0.445, 1.114, -0.285), Color(0.42, 0.43, 0.44), METAL, 0.35, 1.0)
		_block(b, home, Vector3(0.0, 1.085, -0.289), Vector3(0.445, 1.114, -0.283), Color(0.42, 0.43, 0.44), METAL, 0.35, 1.0)
	# Two directories hang under it, open side down.
	for k in 2:
		var hung := home * Transform3D(Basis(Vector3.FORWARD, 0.05 - k * 0.09) * Basis(Vector3.RIGHT, 0.06), Vector3(0.095 + k * 0.165, 1.075, -0.385))
		var cover := RED if blue or k == 1 else Color(0.36, 0.20, 0.09)
		_block(b, hung, Vector3(-0.068, -0.275, -0.030), Vector3(0.068, 0.0, -0.026), cover, PAINTED, 0.5, 1.0)
		_block(b, hung, Vector3(-0.068, -0.275, 0.026), Vector3(0.068, 0.0, 0.030), cover, PAINTED, 0.5, 1.0)
		_block(b, hung, Vector3(-0.065, -0.271, -0.026), Vector3(0.065, 0.0, 0.026), PAGES, PAINTED, 0.8, 1.0)
	# What a call costs, on the post beside it.
	_quad(b, home, [Vector3(0.398, 1.290, -OPEN + 0.002), Vector3(0.494, 1.290, -OPEN + 0.002), Vector3(0.494, 1.566, -OPEN + 0.002), Vector3(0.398, 1.566, -OPEN + 0.002)], Vector3.BACK, Color.WHITE, PRINT, 0.6, 1.0, CARD_AT)


## A black receiver that hangs upright, around its middle.
static func _receiver(b: MeshBuilder, at: Transform3D) -> void:
	_tube(b, at, [Vector3(0, -0.080, 0.004), Vector3(0, -0.045, 0.020), Vector3(0, 0.0, 0.026), Vector3(0, 0.045, 0.020), Vector3(0, 0.080, 0.004)], 0.0145, 9, BLACK, PAINTED, 0.42)
	for s: float in [-1.0, 1.0]:
		var lean := at * Transform3D(Basis(Vector3.RIGHT, s * 0.35), Vector3(0.0, s * 0.090, 0.0))
		_tube(b, lean, [Vector3(0, 0, 0.018), Vector3(0, 0, 0.004), Vector3(0, 0, -0.022)], 0.029, 14, BLACK, PAINTED, 0.42, true)


static func _cord(b: MeshBuilder, at: Transform3D, through: Array) -> void:
	var line := []
	for i in through.size() - 1:
		var a: Vector3 = through[maxi(i - 1, 0)]
		var d: Vector3 = through[mini(i + 2, through.size() - 1)]
		for k in 3:
			line.append((through[i] as Vector3).cubic_interpolate(through[i + 1], a, d, k / 3.0))
	line.append(through.back())
	_tube(b, at, line, 0.0045, 5, Color(0.40, 0.41, 0.42), METAL, 0.35)


# --- From afar ------------------------------------------------------------------------------------

## The same outlines and colours with a tenth of the triangles.
static func _from_afar(b: MeshBuilder) -> void:
	var up := Transform3D(Basis.IDENTITY, Vector3.UP * BASE)
	for k in 4:
		var at := side(k)
		for w: Array in [[HALF, true], [OPEN, false]]:
			var inside := 0.0 if w[1] else 1.0
			var edge := HALF if w[1] else OPEN
			var out: float = w[0] if w[1] else BACK
			for x: Array in [[-edge, -OPEN], [OPEN, edge]]:
				if w[1]:
					_sheet(b, at, x[0], x[1], 0.0, EAVES, w[0], true, METAL_COLOR, METAL, 0.42, 0.0)
			for y: Array in [[0.0, 0.31], [1.07, 1.205], [1.968, EAVES]]:
				_sheet(b, at, -OPEN, OPEN, y[0], y[1], out if not w[1] else FACE, w[1], METAL_COLOR, METAL, 0.42, inside)
		# The inner faces of the posts.
		_quad(b, at, [Vector3(OPEN, 0.0, OPEN), Vector3(OPEN, 0.0, HALF - 0.004), Vector3(OPEN, EAVES, HALF - 0.004), Vector3(OPEN, EAVES, OPEN)], Vector3.LEFT, METAL_COLOR, METAL, 0.42, 1.0)
		_quad(b, at, [Vector3(-OPEN, 0.0, OPEN), Vector3(-OPEN, 0.0, HALF - 0.004), Vector3(-OPEN, EAVES, HALF - 0.004), Vector3(-OPEN, EAVES, OPEN)], Vector3.RIGHT, METAL_COLOR, METAL, 0.42, 1.0)
		if k > 0:
			_sheet(b, at, -OPEN, OPEN, SKIRT[0], SKIRT[1], FACE + 0.006, true, BROWN, PAINTED, 0.30, 0.0)
			_picture(b, at, -OPEN, OPEN, BAND[0], BAND[1], FACE + 0.006, true, SIGN_AT, SIGN, 0.28, 0.0)
		else:
			_picture(b, at, LEAF[0], LEAF[1], DOOR_BAND[0], DOOR_BAND[1], FACE + 0.006, true, ARCH_AT, SIGN, 0.28, 0.0)
	var e := 0.535
	_block(b, up, Vector3(-e, EAVES, -e), Vector3(e, TOP + 0.01, e), METAL_COLOR, METAL, 0.45)
	_flat(b, up, Rect2(-BACK, -BACK, BACK * 2.0, BACK * 2.0), 2.20, Vector3.DOWN, Color(0.80, 0.81, 0.80), DIFFUSER, 0.6, 1.0)
	_flat(b, up, Rect2(-OPEN, -OPEN, OPEN * 2.0, OPEN * 2.0), 0.012, Vector3.UP, Color(0.17, 0.175, 0.18), METAL, 0.55, 1.0)
	_block(b, Transform3D.IDENTITY, Vector3(-FOOT, -DEEP, -FOOT), Vector3(FOOT, BASE, FOOT), STONE, CONCRETE, 0.9, 0.0, Vector3.DOWN)
	var at := corner()
	_block(b, at, Vector3(-0.16, 0.012, -0.12), Vector3(0.16, 1.58, 0.0), COLUMN, PAINTED, 0.45, 1.0, Vector3.DOWN)
	_block(b, at, Vector3(-0.135, 1.06, 0.0), Vector3(0.135, 1.46, 0.17), BLUE.lerp(GREY, 0.4), PAINTED, 0.42, 1.0, Vector3.FORWARD)
	_block(b, up, Vector3(0.03, 0.80, -0.42), Vector3(0.33, 1.08, -0.36), RED, PAINTED, 0.6, 1.0)


# --- Pieces ---------------------------------------------------------------------------------------

## A flat piece of a side, seen from outside or from inside.
static func _sheet(b: MeshBuilder, at: Transform3D, x0: float, x1: float, y0: float, y1: float, z: float, outside: bool, color: Color, kind: int, rough: float, inside: float) -> void:
	_quad(b, at, [Vector3(x0, y0, z), Vector3(x1, y0, z), Vector3(x1, y1, z), Vector3(x0, y1, z)], Vector3.BACK if outside else Vector3.FORWARD, color, kind, rough, inside)


static func _picture(b: MeshBuilder, at: Transform3D, x0: float, x1: float, y0: float, y1: float, z: float, outside: bool, r: Rect2, kind: int, rough: float, inside: float) -> void:
	_quad(b, at, [Vector3(x0, y0, z), Vector3(x1, y0, z), Vector3(x1, y1, z), Vector3(x0, y1, z)], Vector3.BACK if outside else Vector3.FORWARD, Color.WHITE if outside else Color(0.3, 0.3, 0.3), kind, rough, inside, r)


## The upper or lower side of a rail beside a pane.
static func _shelf(b: MeshBuilder, at: Transform3D, x0: float, x1: float, y: float, up: bool, front := FACE, back := BACK, inside := 0.5) -> void:
	_quad(b, at, [Vector3(x0, y, back), Vector3(x1, y, back), Vector3(x1, y, front), Vector3(x0, y, front)], Vector3.UP if up else Vector3.DOWN, METAL_COLOR, METAL, 0.42, inside)


## The strips around a pane, on both sides of the glass.
static func _beads(b: MeshBuilder, at: Transform3D, x0: float, x1: float, y0: float, y1: float, wide: float, front := FACE - 0.005, back := BACK + 0.006) -> void:
	_frame(b, at, x0, x1, y0, y1, wide, front, GLASS - 0.004, true, BEAD, 0.0)
	_frame(b, at, x0, x1, y0, y1, wide, back, GLASS + 0.004, false, BEAD, 1.0)


## Four strips with mitred corners, and the way from them to the pane.
static func _frame(b: MeshBuilder, at: Transform3D, x0: float, x1: float, y0: float, y1: float, wide: float, z: float, down: float, outside: bool, color: Color, inside: float) -> void:
	var o := [Vector2(x0, y0), Vector2(x1, y0), Vector2(x1, y1), Vector2(x0, y1)]
	var i := [Vector2(x0 + wide, y0 + wide), Vector2(x1 - wide, y0 + wide), Vector2(x1 - wide, y1 - wide), Vector2(x0 + wide, y1 - wide)]
	var n := Vector3.BACK if outside else Vector3.FORWARD
	for k in 4:
		var l := (k + 1) % 4
		_quad(b, at, [Vector3(o[k].x, o[k].y, z), Vector3(o[l].x, o[l].y, z), Vector3(i[l].x, i[l].y, z), Vector3(i[k].x, i[k].y, z)], n, color, METAL, 0.40, inside)
		var along: Vector2 = (i[l] - i[k]).normalized()
		_quad(b, at, [Vector3(i[k].x, i[k].y, z), Vector3(i[l].x, i[l].y, z), Vector3(i[l].x, i[l].y, down), Vector3(i[k].x, i[k].y, down)], Vector3(-along.y, along.x, 0.0), color, METAL, 0.40, inside)


## A shape seen from the side (x: towards the one who calls, y: up), drawn out to both sides.
static func _extrude(b: MeshBuilder, at: Transform3D, line: Array, half: float, color: Color, kind: int, rough: float, paints := []) -> void:
	for i in line.size():
		var p: Vector2 = line[i]
		var q: Vector2 = line[(i + 1) % line.size()]
		var n := Vector3(0.0, p.x - q.x, q.y - p.y).normalized()
		_quad(b, at, [Vector3(-half, p.y, p.x), Vector3(half, p.y, p.x), Vector3(half, q.y, q.x), Vector3(-half, q.y, q.x)], n, paints[i] if i < paints.size() else color, kind, rough, 1.0)
	for s: float in [-1.0, 1.0]:
		var flat := PackedVector2Array(line)
		var t := Geometry2D.triangulate_polygon(flat)
		for i in range(0, t.size(), 3):
			var c := []
			for k in 3:
				c.append(at * Vector3(s * half, flat[t[i + k]].y, flat[t[i + k]].x))
			b.add_tri(c[0], c[1], c[2], at.basis * Vector3(s, 0.0, 0.0), Color(color, 1.0), Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2(kind, rough))


## A picture on a sloping face from p up to q (as in _extrude), a hair before it.
static func _face(b: MeshBuilder, at: Transform3D, p: Vector2, q: Vector2, half: float, r: Rect2) -> void:
	var n := Vector3(0.0, p.x - q.x, q.y - p.y).normalized()
	var o := n * 0.0015
	_quad(b, at, [Vector3(-half, p.y, p.x) + o, Vector3(half, p.y, p.x) + o, Vector3(half, q.y, q.x) + o, Vector3(-half, q.y, q.x) + o], n, Color.WHITE, PRINT, 0.40, 1.0, r)


## A pipe along a line, with closed ends if it is short and thick.
static func _tube(b: MeshBuilder, at: Transform3D, line: Array, r: float, sides: int, color: Color, kind: int, rough: float, closed := false) -> void:
	var rings := []
	for i in line.size():
		var t: Vector3 = (line[mini(i + 1, line.size() - 1)] - line[maxi(i - 1, 0)]).normalized()
		var u := t.cross(Vector3.RIGHT if absf(t.x) < 0.8 else Vector3.UP).normalized()
		var v := t.cross(u)
		var ring := []
		for k in sides:
			var a := TAU * k / sides
			ring.append(u * cos(a) + v * sin(a))
		rings.append(ring)
	for i in line.size() - 1:
		for k in sides:
			var l := (k + 1) % sides
			var n: Vector3 = (rings[i][k] + rings[i][l] + rings[i + 1][k] + rings[i + 1][l]).normalized()
			_quad(b, at, [line[i] + rings[i][k] * r, line[i] + rings[i][l] * r, line[i + 1] + rings[i + 1][l] * r, line[i + 1] + rings[i + 1][k] * r], n, color, kind, rough, 1.0)
			# Round, not with edges.
			var smooth := [rings[i][k], rings[i][l], rings[i + 1][l], rings[i + 1][k]]
			for c in 4:
				b.normals[b._vcount - 4 + c] = at.basis * (smooth[c] as Vector3)
	if closed:
		for e: Array in [[0, 1], [line.size() - 1, line.size() - 2]]:
			var n: Vector3 = (line[e[0]] - line[e[1]]).normalized()
			for k in range(1, sides - 1):
				b.add_tri(at * (line[e[0]] + rings[e[0]][0] * r), at * (line[e[0]] + rings[e[0]][k] * r), at * (line[e[0]] + rings[e[0]][k + 1] * r), at.basis * n, Color(color, 1.0), Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2(kind, rough))


static func _flat(b: MeshBuilder, at: Transform3D, r: Rect2, y: float, n: Vector3, color: Color, kind: int, rough: float, inside := 0.0) -> void:
	_quad(b, at, [Vector3(r.position.x, y, r.position.y), Vector3(r.end.x, y, r.position.y), Vector3(r.end.x, y, r.end.y), Vector3(r.position.x, y, r.end.y)], n, color, kind, rough, inside)


static func _block(b: MeshBuilder, at: Transform3D, lo: Vector3, hi: Vector3, color: Color, kind: int, rough: float, inside := 0.0, without := Vector3.ZERO) -> void:
	var middle := (lo + hi) * 0.5
	var half := (hi - lo) * 0.5
	for axis in 3:
		var u := Vector3.ZERO
		var v := Vector3.ZERO
		u[(axis + 1) % 3] = half[(axis + 1) % 3]
		v[(axis + 2) % 3] = half[(axis + 2) % 3]
		for way: float in [-1.0, 1.0]:
			var n := Vector3.ZERO
			n[axis] = way
			if n == without:
				continue
			var c := middle + n * half[axis]
			_quad(b, at, [c - u - v, c + u - v, c + u + v, c - u + v], n, color, kind, rough, inside)


## `r`: where its picture lies in the atlas; p then begins at the lower left corner and goes round against the clock.
static func _quad(b: MeshBuilder, at: Transform3D, p: Array, n: Vector3, color: Color, kind: int, rough: float, inside: float, r := Rect2()) -> void:
	var lo := r.position / ATLAS
	var hi := r.end / ATLAS
	b.add_quad(at * p[0], at * p[1], at * p[2], at * p[3], at.basis * n, Color(color, inside), Vector2(lo.x, hi.y), hi, Vector2(hi.x, lo.y), lo, Vector2(kind, rough))
