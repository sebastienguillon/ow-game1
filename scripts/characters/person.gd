class_name Person
extends Node3D
## A lifelike person with a skeleton (the realistic look). The origin is at the feet and
## the person faces -Z, like Humanoid, whose role it takes for the player.
##
## The models come from tools/blender/person.py. Each has the clips idle, talk, walk,
## walk_formal, jog, sprint, jump, fall and drive.

const PEOPLE := ["man_jacket", "man_tee", "man_suit", "woman_casual", "woman_sport"]
const LOOPS := ["idle", "talk", "walk", "walk_formal", "jog", "sprint", "jump", "drive"]

static var _materials := {}      ## Texture name -> Material.
static var _speeds := {}         ## Person -> {clip: ground speed at normal playback (m/s)}.

var who := ""
var clip := ""
var idle_clip := "idle"
var _anim: AnimationPlayer
var _body: MeshInstance3D
var _air := 0.0


## The model as imported: node with a skeleton, the meshes "person" and "far", and the clips.
static func model(who_: String) -> Node3D:
	var scene: Node3D = (load("res://assets/people/%s.glb" % who_) as PackedScene).instantiate()
	var anim: AnimationPlayer = scene.find_children("*", "AnimationPlayer", true, false)[0]
	for c: String in LOOPS:
		anim.get_animation(c).loop_mode = Animation.LOOP_LINEAR
	return scene


static func create(who_: String) -> Person:
	var p := Person.new()
	p.who = who_
	p.name = who_.to_pascal_case()
	var scene := model(who_)
	scene.rotation.y = PI      # the models face +Z
	p.add_child(scene)
	p._anim = scene.find_children("*", "AnimationPlayer", true, false)[0]
	p._anim.playback_default_blend_time = 0.25
	for mi: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		if mi.name == "far":
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		else:
			p._body = mi
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF      # the light mesh does that
	for i in p._body.mesh.get_surface_count():
		p._body.set_surface_override_material(i, _material(who_, String(p._body.mesh.surface_get_material(i).resource_name)))
	return p


static func _texture(who_: String, part: String, kind: String) -> Texture2D:
	var path := "res://assets/people/textures/%s_%s_%s.webp" % [who_, part, kind]
	return load(path) if ResourceLoader.exists(path) else null


static func _material(who_: String, part: String) -> Material:
	var key := who_ + "/" + part
	if _materials.has(key):
		return _materials[key]
	var color := _texture(who_, part, "color")
	var normal := _texture(who_, part, "normal")
	var out: Material
	if part == "cloth":
		var sm := ShaderMaterial.new()
		sm.shader = load("res://shaders/person_cloth.gdshader")
		sm.set_shader_parameter("color_map", color)
		sm.set_shader_parameter("normal_map", normal)
		out = sm
	else:
		var m := StandardMaterial3D.new()
		m.albedo_texture = color
		m.diffuse_mode = BaseMaterial3D.DIFFUSE_BURLEY
		if normal != null:
			m.normal_enabled = true
			m.normal_texture = normal
		match part:
			"skin":
				m.roughness = 0.52
				m.metallic_specular = 0.4
				m.backlight_enabled = true      # real scattering costs 1 ms, however few people are near
				m.backlight = Color(0.10, 0.03, 0.02)
			"eyes":
				m.roughness = 0.05
				m.metallic_specular = 0.6
			"shoes":
				m.roughness = 0.55
			_:
				# Hair, brows and lashes: cut-out strands with edges smoothed by MSAA.
				m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
				m.alpha_scissor_threshold = 0.45
				m.alpha_antialiasing_mode = BaseMaterial3D.ALPHA_ANTIALIASING_ALPHA_TO_COVERAGE
				m.alpha_antialiasing_edge = 0.35
				m.cull_mode = BaseMaterial3D.CULL_DISABLED
				m.roughness = 0.62 if part == "hair" else 0.9
				m.metallic_specular = 0.2 if part == "hair" else 0.1
				m.normal_scale = 0.5
				if part != "hair":
					# Thin hairs: blended, since cutting them out makes them either blocky or invisible.
					m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
					m.albedo_color = Color(1.0, 1.0, 1.0, 0.8) if part == "brows" else Color(0.1, 0.08, 0.07, 0.9)
		out = m
	_materials[key] = out
	return out


## How fast a clip walks: the speed of the foot on the ground, measured on the model itself,
## so that feet never slide.
static func ground_speed(who_: String, scene: Node3D, clip_: String) -> float:
	var known: Dictionary = _speeds.get_or_add(who_, {})
	if not known.has(clip_):
		var skel: Skeleton3D = scene.find_children("*", "Skeleton3D", true, false)[0]
		var anim: AnimationPlayer = scene.find_children("*", "AnimationPlayer", true, false)[0]
		var foot := skel.find_bone("ball_l")
		var length := anim.get_animation(clip_).length
		var track := PackedVector3Array()
		const STEPS := 40
		anim.play(clip_, 0.0)
		for i in STEPS + 1:
			anim.seek(length * i / STEPS, true)
			track.append(skel.get_bone_global_pose(foot).origin)
		anim.stop()
		var low := INF
		for p in track:
			low = minf(low, p.y)
		var found := PackedFloat32Array()
		for i in STEPS:
			if maxf(track[i].y, track[i + 1].y) < low + 0.035:
				found.append(absf(track[i + 1].z - track[i].z) / (length / STEPS))
		found.sort()
		known[clip_] = found[found.size() / 2] if not found.is_empty() else 1.4
	return known[clip_]


func _ready() -> void:
	for c in ["walk", "jog", "sprint"]:
		ground_speed(who, get_child(0), c)
	play(idle_clip, 1.0, 0.0)
	_anim.seek(randf() * 1.5, true)


func set_dye(c: Color) -> void:
	_body.set_instance_shader_parameter("dye", c)


func play(clip_: String, speed := 1.0, blend := 0.25) -> void:
	_anim.speed_scale = speed
	if clip_ != clip:
		clip = clip_
		_anim.play(clip_, blend)


## Jumps to a moment of a clip (0 to 1), without blending.
func start(clip_: String, at: float) -> void:
	clip = ""
	play(clip_, 1.0, 0.0)
	_anim.seek(at * _anim.current_animation_length, true)


## Walks, jogs or sprints so that the feet match the speed.
func move(speed: float) -> void:
	var known: Dictionary = _speeds[who]
	if speed < 0.25:
		play(idle_clip, 1.0, 0.3)
	elif speed < (2.6 if clip == "jog" else 3.0):
		play("walk", speed / known["walk"], 0.2)
	elif speed < (5.6 if clip == "sprint" else 6.2):
		play("jog", clampf(speed / known["jog"], 0.6, 1.6), 0.2)
	else:
		play("sprint", clampf(speed / known["sprint"], 0.6, 1.6), 0.2)


# --- The same calls as Humanoid, for the player ------------------------------------------------

func dress(_look: Vector2) -> void:
	pass


func pose(heading: float, down: bool) -> void:
	rotation.y = heading
	if down:
		play("fall", 1.5, 0.12)
	elif clip == "fall":
		play(idle_clip, 1.0, 0.5)


func animate(speed: float, grounded: bool, delta: float) -> void:
	if clip == "fall":
		return
	_air = 0.0 if grounded else _air + delta
	if _air > 0.12:
		play("jump", 1.0, 0.15)
	else:
		move(speed)
