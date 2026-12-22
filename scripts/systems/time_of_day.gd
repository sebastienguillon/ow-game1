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
var night := 0.0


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
	ChunkBuilder.city_material().set_shader_parameter("night", night)
	VehicleFactory.material().set_shader_parameter("night", night)
