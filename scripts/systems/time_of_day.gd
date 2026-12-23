class_name TimeOfDay
extends Node
## Day/night cycle: moves the sun, tints the sky and fog, and tells the city and
## car shaders how dark it is (windows and headlights light up at night).

@export var hour := 14.0
@export var minutes_per_second := 1.0   ## One game day = 24 real minutes.

var sun: DirectionalLight3D
var moon: DirectionalLight3D
var env: Environment
var sky: ProceduralSkyMaterial
var real_sky: ShaderMaterial      ## The photographed sky, instead of `sky` (see Realistic).
var city_light: CityLight
var lamps: StreetLamps
var night := 0.0
var _sky_look := Vector4.ZERO


func _process(delta: float) -> void:
	hour = fposmod(hour + delta * minutes_per_second / 60.0, 24.0)
	apply()


func clock_text() -> String:
	var m := int(hour * 60.0) % (24 * 60)
	return "%02d:%02d" % [m / 60, m % 60]


func apply() -> void:
	var elev := sin((hour - 6.0) / 12.0 * PI)     # 1 at noon, -1 at midnight
	var day := smoothstep(-0.08, 0.25, elev)
	var low := 1.0 - smoothstep(0.0, 0.45, absf(elev))   # sunrise / sunset glow
	night = 1.0 - smoothstep(-0.12, 0.1, elev)
	var t := fposmod(hour - 6.0, 24.0) / 12.0
	if sun != null:
		sun.rotation_degrees = Vector3(-maxf(elev, 0.03) * 62.0 - 3.0, lerpf(-100.0, 100.0, clampf(t, 0.0, 1.0)), 0.0)
		sun.light_energy = 1.35 * day
		sun.light_color = Color(1.0, 0.58, 0.32).lerp(Color(1.0, 0.96, 0.9), smoothstep(0.05, 0.5, elev))
		sun.visible = day > 0.01
	if moon != null:
		moon.light_energy = 0.18 * night
		moon.visible = night > 0.01
	var top_day := Color(0.22, 0.42, 0.78)
	var top_night := Color(0.01, 0.015, 0.04)
	var hor_day := Color(0.68, 0.77, 0.88)
	var hor_low := Color(0.95, 0.6, 0.42)
	var hor_night := Color(0.05, 0.06, 0.11)
	var horizon := hor_night.lerp(hor_day.lerp(hor_low, low * 0.8), day)
	if sky != null:
		sky.sky_top_color = top_night.lerp(top_day, day)
		sky.sky_horizon_color = horizon
		sky.ground_horizon_color = horizon
		sky.ground_bottom_color = horizon.darkened(0.6)
	if env != null:
		env.fog_light_color = horizon
		env.ambient_light_color = Color(0.13, 0.14, 0.2).lerp(Color(0.62, 0.6, 0.58), day)
		env.ambient_light_energy = lerpf(1.4, 1.0, day)
	if real_sky != null:
		_apply_real(elev, day, low)
	ChunkBuilder.city_material().set_shader_parameter("night", night)
	VehicleFactory.material().set_shader_parameter("night", night)


## The realistic look has its own light levels: a strong sun, and a sky that really lights the shade.
func _apply_real(elev: float, day: float, low: float) -> void:
	var to_sun := sun.basis.z
	var at := atan2(to_sun.x, -to_sun.z) / TAU + 0.5
	env.sky_rotation.y = (Realistic.SUN_IN_SKY - at) * TAU
	var bright := day * lerpf(0.55, 1.0, smoothstep(0.0, 0.5, elev))
	var tint := Vector3.ONE.lerp(Vector3(1.25, 0.86, 0.66), low * 0.8)
	# Every change makes the renderer redraw what the sky reflects: only in small steps.
	var look := Vector4(tint.x, tint.y, tint.z, bright).snappedf(0.02)
	if look != _sky_look:
		_sky_look = look
		real_sky.set_shader_parameter("day", look.w)
		real_sky.set_shader_parameter("day_tint", Vector3(look.x, look.y, look.z))
	sun.light_energy = 3.0 * day
	Realistic.set_daylight(tint * bright, Realistic.SUN_IN_SKY - at, sun, night)
	if city_light != null:
		city_light.sun_dir = to_sun
		city_light.sunny = sun.visible
	env.fog_light_color = Color(0.05, 0.05, 0.065).lerp(Color(0.50, 0.58, 0.68).lerp(Color(0.85, 0.6, 0.45), low * 0.8), day)
	env.ambient_light_color = Color(0.10, 0.10, 0.13).lerp(Color(0.55, 0.52, 0.48), day)
	env.ambient_light_energy = lerpf(0.8, 1.0, day)
	Realistic.set_night(night)
	if lamps != null:
		lamps.night = night
