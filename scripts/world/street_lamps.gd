class_name StreetLamps
extends Node3D
## Lamp light at night.
##
## The whole city is lit by a formula in city_light.gdshaderinc, which knows where lamps stand.
## That costs almost nothing, but people and cars cast no shadow in it. So the few lamps
## closest to the player are real lights with shadows, and the formula leaves those out:
## both sides fade with the distance to `focus`, so that their sum never changes.

const POOL := 8
const SHADOW_POOL := 3       ## Only the closest lamps cast shadows (saves ~3.5 ms Render CPU at night).
const REAL := 20.0           ## Up to here the light is all real... (m, on the ground)
const FORMULA := 27.0        ## ...and from here on all formula. Both also in city_light.gdshaderinc.
const ENERGY := 14.0

var focus := Vector3.ZERO
var night := 0.0
var _lights: Array[SpotLight3D] = []
var _at: Array = []                    ## Vector4 of each light (w: strength), or null when it is free.
var _last := Vector3(INF, 0.0, 0.0)


func _ready() -> void:
	for i in POOL:
		var l := SpotLight3D.new()
		l.rotation.x = -PI * 0.5
		l.light_color = Color(1.0, 0.76, 0.5)
		l.spot_range = 17.0
		l.spot_angle = 68.0
		l.spot_angle_attenuation = 0.8
		l.spot_attenuation = 1.0
		l.shadow_enabled = i < SHADOW_POOL
		l.visible = false
		l.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		add_child(l)
		_lights.append(l)
		_at.append(null)


func lit_count() -> int:
	return _lights.filter(func(l: SpotLight3D) -> bool: return l.visible).size()


func _process(_delta: float) -> void:
	var on := night > 0.02
	RenderingServer.global_shader_parameter_set("city_lamps", Vector4(focus.x, focus.z, City.half_extent, ENERGY * night if on else 0.0))
	if not on:
		if _last.x != INF:
			_last.x = INF
			for i in POOL:
				_lights[i].visible = false
				_at[i] = null
		return
	if _last.distance_squared_to(focus) > 0.25:
		_last = focus
		_assign()
	for i in POOL:
		if _at[i] != null:
			var d := Vector2(_at[i].x - focus.x, _at[i].z - focus.z).length()
			_lights[i].light_energy = ENERGY * night * _at[i].w * (1.0 - smoothstep(REAL, FORMULA, d))


## Gives every lamp nearby a light. The SHADOW_POOL closest get the shadow-casting slots (0..SHADOW_POOL-1).
func _assign() -> void:
	var near := []
	if City.paris != null:
		near = City.paris.lamps_near(focus, FORMULA)
	else:
		for p in StreetLayout.lamps_near(focus, FORMULA):
			near.append(Vector4(p.x, p.y, p.z, 1.0))
	near.sort_custom(func(a: Vector4, b: Vector4) -> bool:
		return Vector2(a.x - focus.x, a.z - focus.z).length_squared() < Vector2(b.x - focus.x, b.z - focus.z).length_squared())
	near.resize(mini(near.size(), POOL))
	var shadow_want := near.slice(0, mini(near.size(), SHADOW_POOL))
	var plain_want := near.slice(mini(near.size(), SHADOW_POOL))
	_fill_range(0, SHADOW_POOL, shadow_want)
	_fill_range(SHADOW_POOL, POOL, plain_want)


func _fill_range(from: int, to: int, want: Array) -> void:
	for i in range(from, to):
		if _at[i] != null:
			var k := want.find(_at[i])
			if k >= 0:
				want.remove_at(k)
			else:
				_at[i] = null
				_lights[i].visible = false
	for p in want:
		for i in range(from, to):
			if _at[i] == null:
				_at[i] = p
				_lights[i].position = Vector3(p.x, p.y, p.z)
				_lights[i].visible = true
				break
