class_name Humanoid
extends MeshInstance3D
## A low-poly person: one mesh, limbs animated by humanoid.gdshader.
## The origin is at the feet; the person faces -Z.

const SKIN := [Color(0.96, 0.8, 0.66), Color(0.85, 0.64, 0.48), Color(0.62, 0.43, 0.3), Color(0.4, 0.27, 0.19), Color(0.28, 0.19, 0.14)]
const HAIR := [Color(0.08, 0.06, 0.05), Color(0.25, 0.16, 0.09), Color(0.55, 0.4, 0.2), Color(0.75, 0.62, 0.38), Color(0.5, 0.5, 0.5)]
const TOPS := [Color(0.85, 0.85, 0.83), Color(0.15, 0.17, 0.2), Color(0.6, 0.12, 0.12), Color(0.18, 0.32, 0.55),
	Color(0.25, 0.45, 0.3), Color(0.85, 0.6, 0.2), Color(0.5, 0.3, 0.5), Color(0.4, 0.4, 0.42)]
const BOTTOMS := [Color(0.16, 0.2, 0.32), Color(0.12, 0.12, 0.13), Color(0.45, 0.4, 0.32), Color(0.3, 0.3, 0.32), Color(0.22, 0.26, 0.38)]
const SHOES := [Color(0.1, 0.1, 0.1), Color(0.85, 0.85, 0.85), Color(0.35, 0.22, 0.12)]

static var _material: ShaderMaterial

var phase := 0.0
var _amp := 0.0
var _air := 0.0
var _limp := 0.0


static func material() -> ShaderMaterial:
	if _material == null:
		_material = ShaderMaterial.new()
		_material.shader = preload("res://shaders/humanoid.gdshader")
	return _material


static func _pick(arr: Array, rg: RandomNumberGenerator) -> Color:
	return arr[rg.randi_range(0, arr.size() - 1)]


## Builds a random-looking person.
func build_random(rg: RandomNumberGenerator) -> void:
	build(_pick(SKIN, rg), _pick(HAIR, rg), _pick(TOPS, rg), _pick(BOTTOMS, rg), _pick(SHOES, rg))
	var s := rg.randf_range(0.92, 1.07)
	scale = Vector3(s, s, s)
	phase = rg.randf() * TAU


func build(skin: Color, hair: Color, top: Color, bottom: Color, shoes: Color) -> void:
	var mb := MeshBuilder.new()
	var hip := 0.95
	var shoulder := 1.5
	# Legs (part 1 left, 2 right), with shoes.
	for i in 2:
		var x := -0.11 if i == 0 else 0.11
		var uv := Vector2(1.0 + i, hip)
		_box(mb, Vector3(x - 0.085, 0.1, -0.1), Vector3(x + 0.085, hip + 0.02, 0.1), bottom, uv)
		_box(mb, Vector3(x - 0.09, 0.0, -0.17), Vector3(x + 0.09, 0.11, 0.11), shoes, uv)
	# Torso, hips, neck, head and hair (part 0).
	var body := Vector2(0.0, 0.0)
	_box(mb, Vector3(-0.21, 0.88, -0.12), Vector3(0.21, 1.02, 0.12), bottom, body)
	_box(mb, Vector3(-0.23, 1.0, -0.13), Vector3(0.23, shoulder + 0.06, 0.13), top, body)
	_box(mb, Vector3(-0.06, shoulder + 0.05, -0.05), Vector3(0.06, 1.62, 0.05), skin, body)
	_box(mb, Vector3(-0.12, 1.6, -0.14), Vector3(0.12, 1.86, 0.12), skin, body)
	_box(mb, Vector3(-0.13, 1.8, -0.15), Vector3(0.13, 1.92, 0.14), hair, body)
	_box(mb, Vector3(-0.13, 1.62, 0.07), Vector3(0.13, 1.86, 0.14), hair, body)
	# Arms (part 3 left, 4 right): sleeve then hand.
	for i in 2:
		var x := -0.3 if i == 0 else 0.3
		var uv := Vector2(3.0 + i, shoulder)
		_box(mb, Vector3(x - 0.065, 1.12, -0.07), Vector3(x + 0.065, shoulder + 0.05, 0.07), top, uv)
		_box(mb, Vector3(x - 0.055, 0.9, -0.055), Vector3(x + 0.055, 1.13, 0.055), skin, uv)
	mesh = mb.commit(null, material())
	set_instance_shader_parameter("phase", phase)


func _box(mb: MeshBuilder, mn: Vector3, mx: Vector3, col: Color, uv: Vector2) -> void:
	mb.add_hexa(MeshBuilder.corners(mn, mx), col, uv)


## Advances the walk cycle; call every physics tick.
func animate(speed: float, grounded: bool, delta: float) -> void:
	var target := clampf(speed / 4.5, 0.0, 1.0) * 0.8
	_amp = lerpf(_amp, target, 1.0 - exp(-8.0 * delta))
	phase = fmod(phase + delta * (1.5 + speed * 1.7), TAU)
	_air = move_toward(_air, 0.0 if grounded else 1.0, delta * 6.0)
	set_instance_shader_parameter("phase", phase)
	set_instance_shader_parameter("amp", _amp)
	set_instance_shader_parameter("air", _air)


func set_limp(v: float) -> void:
	if v != _limp:
		_limp = v
		set_instance_shader_parameter("limp", v)
