class_name Humanoid
extends MeshInstance3D
## A low-poly person: one mesh, limbs animated by humanoid.gdshader.
## The origin is at the feet; the person faces -Z.
##
## Everybody shares the same mesh. Each vertex names a garment and the shader picks
## its color from the palettes below, by the numbers packed in `look`. This node is
## for the player; the crowd is drawn by PedestrianManager with the same mesh.

const SKIN := [Color(0.96, 0.8, 0.66), Color(0.85, 0.64, 0.48), Color(0.62, 0.43, 0.3), Color(0.4, 0.27, 0.19), Color(0.28, 0.19, 0.14)]
const HAIR := [Color(0.08, 0.06, 0.05), Color(0.25, 0.16, 0.09), Color(0.55, 0.4, 0.2), Color(0.75, 0.62, 0.38), Color(0.5, 0.5, 0.5)]
const TOPS := [Color(0.85, 0.85, 0.83), Color(0.15, 0.17, 0.2), Color(0.6, 0.12, 0.12), Color(0.18, 0.32, 0.55),
	Color(0.25, 0.45, 0.3), Color(0.85, 0.6, 0.2), Color(0.5, 0.3, 0.5), Color(0.4, 0.4, 0.42)]
const BOTTOMS := [Color(0.16, 0.2, 0.32), Color(0.12, 0.12, 0.13), Color(0.45, 0.4, 0.32), Color(0.3, 0.3, 0.32), Color(0.22, 0.26, 0.38)]
const SHOES := [Color(0.1, 0.1, 0.1), Color(0.85, 0.85, 0.85), Color(0.35, 0.22, 0.12)]

const PALETTE_ROW := 8         ## Colors per garment in the shader's palette.

static var _material: ShaderMaterial
static var _shared: ArrayMesh

var look := Vector2.ZERO       ## See pack_look().
var phase := 0.0
var _amp := 0.0
var _air := 0.0
var _limp := 0.0


static func material() -> ShaderMaterial:
	if _material == null:
		_material = ShaderMaterial.new()
		_material.shader = preload("res://shaders/humanoid.gdshader")
		var palette := PackedVector3Array()
		for row: Array in [SKIN, HAIR, TOPS, BOTTOMS, SHOES]:
			for i in PALETTE_ROW:
				var c: Color = row[i % row.size()]
				palette.append(Vector3(c.r, c.g, c.b))
		_material.set_shader_parameter("palette", palette)
	return _material


## Five palette choices in two numbers.
static func pack_look(skin: int, hair: int, top: int, bottom: int, shoes: int) -> Vector2:
	return Vector2(skin + hair * 8 + shoes * 64, top + bottom * 8)


static func random_look(rg: RandomNumberGenerator) -> Vector2:
	return pack_look(rg.randi_range(0, SKIN.size() - 1), rg.randi_range(0, HAIR.size() - 1),
		rg.randi_range(0, TOPS.size() - 1), rg.randi_range(0, BOTTOMS.size() - 1), rg.randi_range(0, SHOES.size() - 1))


## The body. UV.x is the part (0 body, 1-2 legs, 3-4 arms), UV.y the height of its
## joint, and UV2.x the garment (0 skin, 1 hair, 2 top, 3 bottom, 4 shoes).
static func shared_mesh() -> ArrayMesh:
	if _shared != null:
		return _shared
	var mb := MeshBuilder.new()
	var hip := 0.95
	var shoulder := 1.5
	for i in 2:
		var x := -0.11 if i == 0 else 0.11
		var leg := Vector2(1.0 + i, hip)
		_box(mb, Vector3(x - 0.085, 0.1, -0.1), Vector3(x + 0.085, hip + 0.02, 0.1), 3, leg)
		_box(mb, Vector3(x - 0.09, 0.0, -0.17), Vector3(x + 0.09, 0.11, 0.11), 4, leg)
	var body := Vector2.ZERO
	_box(mb, Vector3(-0.21, 0.88, -0.12), Vector3(0.21, 1.02, 0.12), 3, body)
	_box(mb, Vector3(-0.23, 1.0, -0.13), Vector3(0.23, shoulder + 0.06, 0.13), 2, body)
	_box(mb, Vector3(-0.06, shoulder + 0.05, -0.05), Vector3(0.06, 1.62, 0.05), 0, body)
	_box(mb, Vector3(-0.12, 1.6, -0.14), Vector3(0.12, 1.86, 0.12), 0, body)
	_box(mb, Vector3(-0.13, 1.8, -0.15), Vector3(0.13, 1.92, 0.14), 1, body)
	_box(mb, Vector3(-0.13, 1.62, 0.07), Vector3(0.13, 1.86, 0.14), 1, body)
	for i in 2:
		var x := -0.3 if i == 0 else 0.3
		var arm := Vector2(3.0 + i, shoulder)
		_box(mb, Vector3(x - 0.065, 1.12, -0.07), Vector3(x + 0.065, shoulder + 0.05, 0.07), 2, arm)
		_box(mb, Vector3(x - 0.055, 0.9, -0.055), Vector3(x + 0.055, 1.13, 0.055), 0, arm)
	_shared = mb.commit(null, material())
	return _shared


static func _box(mb: MeshBuilder, mn: Vector3, mx: Vector3, garment: int, uv: Vector2) -> void:
	var first := mb.verts.size()
	mb.add_hexa(MeshBuilder.corners(mn, mx), Color.WHITE, uv)
	for i in range(first, mb.verts.size()):
		mb.uv2s[i] = Vector2(garment, 0.0)


func dress(new_look: Vector2) -> void:
	look = new_look
	mesh = shared_mesh()
	_write_pose()


## Advances the walk cycle; call every physics tick.
func animate(speed: float, grounded: bool, delta: float) -> void:
	_amp = lerpf(_amp, clampf(speed / 4.5, 0.0, 1.0) * 0.8, 1.0 - exp(-8.0 * delta))
	phase = fmod(phase + delta * (1.5 + speed * 1.7), TAU)
	_air = move_toward(_air, 0.0 if grounded else 1.0, delta * 6.0)
	_write_pose()


## Faces `heading`, standing or lying down.
func pose(heading: float, down: bool) -> void:
	rotation = Vector3(-1.35 if down else 0.0, heading, 0.0)
	position.y = 0.3 if down else 0.0
	_limp = 1.0 if down else 0.0


func _write_pose() -> void:
	set_instance_shader_parameter("pose", Vector4(sin(phase) * _amp, _limp if _limp > 0.0 else -_air, look.x, look.y))
