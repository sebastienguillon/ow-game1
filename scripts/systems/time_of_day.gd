class_name TimeOfDay
extends Node
## Day/night cycle: moves the sun, tints the sky and fog, and tells the shaders how
## dark it is (windows, street lamps and headlights light up at night).

@export var hour := 14.0
@export var minutes_per_second := 1.0   ## One game day = 24 real minutes.

var sun: DirectionalLight3D
var moon: DirectionalLight3D
var env: Environment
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
	var west := 100.0 if City.paris == null else -100.0      # In our own city it has always risen in the west.
	sun.rotation_degrees = Vector3(-maxf(elev, 0.03) * 62.0 - 3.0, lerpf(-west, west, clampf(t, 0.0, 1.0)), 0.0)
	sun.light_energy = 3.0 * day
	sun.light_color = Color(1.0, 0.58, 0.32).lerp(Color(1.0, 0.96, 0.9), smoothstep(0.05, 0.5, elev))
	sun.visible = day > 0.01
	moon.light_energy = 0.18 * night
	moon.visible = night > 0.01

	var to_sun := sun.basis.z
	var turn := Look.SUN_IN_SKY - (atan2(to_sun.x, -to_sun.z) / TAU + 0.5)      # brings the sky's sun to ours
	env.sky_rotation.y = turn * TAU
	var bright := day * lerpf(0.55, 1.0, smoothstep(0.0, 0.5, elev))
	var tint := Vector3.ONE.lerp(Vector3(1.25, 0.86, 0.66), low * 0.8)
	# Every change makes the renderer redraw what the sky reflects: only in small steps.
	var look := Vector4(tint.x, tint.y, tint.z, bright).snappedf(0.02)
	if look != _sky_look:
		_sky_look = look
		Look.sky_material().set_shader_parameter("day", look.w)
		Look.sky_material().set_shader_parameter("day_tint", Vector3(look.x, look.y, look.z))
	env.fog_light_color = Color(0.05, 0.05, 0.065).lerp(Color(0.50, 0.58, 0.68).lerp(Color(0.85, 0.6, 0.45), low * 0.8), day)
	env.ambient_light_color = Color(0.10, 0.10, 0.13).lerp(Color(0.55, 0.52, 0.48), day)
	env.ambient_light_energy = lerpf(0.8, 1.0, day)
	env.glow_enabled = night > 0.01
	Look.set_daylight(tint * bright, turn, sun, night)
	Look.set_night(night)
	Look.set_fare(hour)
	city_light.sun_dir = to_sun
	city_light.sunny = sun.visible
	lamps.night = night
