class_name Person
extends Node3D
## A lifelike person with a skeleton. The origin is at the feet and the person faces -Z.
##
## The models come from tools/blender/person.py, in grey clothes: dress() gives them a look of Wardrobe.
## Each has the clips idle, talk, walk, brisk, jog, sprint, jump, fall, drive, sit and chat.

const PEOPLE := ["man_jacket", "man_suit", "man_worker", "man_sweater", "man_shirt", "man_old", "man_african", "man_asian",
	"woman_casual", "woman_skirt", "woman_suit", "woman_dress", "woman_blouse", "woman_old", "woman_african", "woman_asian"]
const LOOPS := ["idle", "talk", "walk", "brisk", "jog", "sprint", "jump", "drive", "sit", "chat"]
const GAITS := ["walk", "brisk", "jog", "sprint"]      ## All start when the left foot lands and last as long.
const DYES: Array[StringName] = [&"above", &"below", &"hair", &"skin"]      ## In the shaders, in the order of Wardrobe.dyes().
const FEET_TOGETHER := 0.28      ## Moment of a step to start walking from.

static var _materials := {}      ## Name in the model -> Material. Whoever wears the same garment shares it.
static var _speeds := {}         ## Person -> {clip: ground speed at normal playback (m/s)}.

var who := ""
var clip := ""
var idle_clip := "idle"
var _anim: AnimationPlayer
var _body: MeshInstance3D
var _air := 0.0
var _half := 0                    ## Which half of a step cycle it was at the last look.
var _tilt := Vector2.ZERO         ## Procedural pitch/roll recoil (rad): +x leans back, +y leans left.
var _tilt_vel := Vector2.ZERO
var _dip := 0.0                   ## Subtle vertical knee-bend absorb (m, <= 0).
var _dip_vel := 0.0


## The model as imported: node with a skeleton, the meshes "person" and "far", and the clips.
static func model(who_: String) -> Node3D:
	var scene: Node3D = (load("res://assets/people/%s.glb" % who_) as PackedScene).instantiate()
	var anim: AnimationPlayer = scene.find_children("*", "AnimationPlayer", true, false)[0]
	for c: String in LOOPS:
		anim.get_animation(c).loop_mode = Animation.LOOP_LINEAR
	return scene


static func create(who_: String, look := -1) -> Person:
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
		p._body.set_surface_override_material(i, _material(String(p._body.mesh.surface_get_material(i).resource_name)))
	p.dress(look if look >= 0 else Wardrobe.look_of(who_, 0))
	return p


static func _texture(title: String, kind: String) -> Texture2D:
	var path := "res://assets/people/textures/%s_%s.webp" % [title, kind]
	return load(path) if ResourceLoader.exists(path) else null


## The material of a surface called `title`: what it is and which asset, such as "cloth-toigo_wool_pants".
static func _material(title: String) -> Material:
	if _materials.has(title):
		return _materials[title]
	var part := title.get_slice("-", 0)
	var color := _texture(title, "color")
	var normal := _texture(title, "normal")
	var out: Material
	if part == "cloth":
		var sm := ShaderMaterial.new()
		sm.shader = load("res://shaders/person_cloth.gdshader")
		sm.set_shader_parameter("color_map", color)
		sm.set_shader_parameter("normal_map", normal)
		out = sm
	elif part in ["skin", "eyes", "shoes", "hair"]:
		var sm := ShaderMaterial.new()
		sm.shader = load("res://shaders/person_%s.gdshader" % ("hair" if part == "hair" else "skin"))
		sm.set_shader_parameter("color_map", color)
		sm.set_shader_parameter("normal_map", normal)
		match part:
			"skin":
				sm.set_shader_parameter("tinted", 1.0)
				sm.set_shader_parameter("through", Vector3(0.010, 0.0025, 0.0015))      # real scattering costs 1 ms, however few people are near
			"eyes":
				sm.set_shader_parameter("rough", 0.05)
				sm.set_shader_parameter("shine", 0.6)
			"shoes":
				sm.set_shader_parameter("rough", 0.55)
		out = sm
	else:
		# Brows and lashes: blended, since cutting out such thin hairs makes them blocky or invisible.
		var m := StandardMaterial3D.new()
		m.albedo_texture = color
		m.diffuse_mode = BaseMaterial3D.DIFFUSE_BURLEY
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.roughness = 0.9
		m.metallic_specular = 0.1
		m.albedo_color = Color(1.0, 1.0, 1.0, 0.8) if part == "brows" else Color(0.1, 0.08, 0.07, 0.9)
		out = m
	_materials[title] = out
	return out


## How fast a clip walks: the speed of the left foot while it is on the ground, measured on the
## model itself, so that feet never slide.
static func ground_speed(who_: String, scene: Node3D, clip_: String) -> float:
	var known: Dictionary = _speeds.get_or_add(who_, {})
	if not known.has(clip_):
		var skel: Skeleton3D = scene.find_children("*", "Skeleton3D", true, false)[0]
		var anim: AnimationPlayer = scene.find_children("*", "AnimationPlayer", true, false)[0]
		var foot := skel.find_bone("ball_l")
		var length := anim.get_animation(clip_).length
		anim.play(clip_, 0.0)
		anim.seek(length * 0.08, true)
		var from := skel.get_bone_global_pose(foot).origin
		anim.seek(length * 0.18, true)
		known[clip_] = skel.get_bone_global_pose(foot).origin.distance_to(from) / (length * 0.1)
		anim.stop()
	return known[clip_]


func _ready() -> void:
	for c: String in GAITS:
		ground_speed(who, get_child(0), c)
	play(idle_clip, 1.0, 0.0)
	_anim.seek(randf() * 1.5, true)


## Draws them or not, whoever they belong to and whatever that one does with `visible`.
func show_body(on: bool) -> void:
	_body.visible = on


func dress(look: int) -> void:
	dye(_body, look)


## Gives somebody the colours of a look: a Person, or whoever sits in a car.
static func dye(of: GeometryInstance3D, look: int) -> void:
	var dyes := Wardrobe.dyes(look)
	for k in DYES.size():
		of.set_instance_shader_parameter(DYES[k], dyes[k])


func play(clip_: String, speed := 1.0, blend := 0.25) -> void:
	_anim.speed_scale = speed
	if clip_ == clip:
		return
	# From one pace to another, the feet stay in step.
	var at := -1.0
	if clip_ in GAITS:
		at = _anim.current_animation_position / _anim.current_animation_length if clip in GAITS else FEET_TOGETHER
	clip = clip_
	_anim.play(clip_, blend)
	if at >= 0.0:
		_anim.seek(at * _anim.current_animation_length)


## Whether a foot has come down since the last call.
func stepped() -> bool:
	if not clip in GAITS:
		_half = -1
		return false
	var half := int(_anim.current_animation_position / _anim.current_animation_length * 2.0) % 2
	var down := half != _half and _half >= 0
	_half = half
	return down


## Jumps to a moment of a clip (0 to 1), without blending.
func start(clip_: String, at: float) -> void:
	clip = ""
	play(clip_, 1.0, 0.0)
	_anim.seek(at * _anim.current_animation_length, true)


func clip_of(clip_: String) -> Animation:
	return _anim.get_animation(clip_)


## Hands the bones over to a Puppet...
func hold_still() -> Puppet:
	_anim.pause()
	_anim.active = false
	clip = ""
	return Puppet.new(self)


## ...and takes them back.
func let_go(at_clip := "idle") -> void:
	_anim.active = true
	_tilt = Vector2.ZERO
	_tilt_vel = Vector2.ZERO
	_dip = 0.0
	_dip_vel = 0.0
	start(at_clip, 0.0)


## How many times per second a clip repeats.
func pace_of(clip_: String) -> float:
	return 1.0 / _anim.get_animation(clip_).length


## Walks, jogs or sprints so that the feet match the speed. The limits differ a little on the way
## up and down, so nobody hesitates between two paces.
func move(speed: float) -> void:
	var known: Dictionary = _speeds[who]
	var pace := "sprint"
	if speed < 0.25:
		play(idle_clip, 1.0, 0.3)
		return
	elif speed < (1.65 if clip == "brisk" else 1.75):
		pace = "walk"
	elif speed < (2.4 if clip == "jog" else 2.8):
		pace = "brisk"
	elif speed < (5.6 if clip == "sprint" else 6.2):
		pace = "jog"
	play(pace, speed / known[pace], 0.2)


# --- For the player ------------------------------------------------------------------------------

## Applies a brief physical upper-body recoil along `world_push` (e.g. bumping into a car or stumbling on exit).
func jolt(world_push: Vector3, strength := 1.0) -> void:
	var s := clampf(strength, 0.25, 1.4)
	var flat := Vector3(world_push.x, 0.0, world_push.z)
	var local := Basis(Vector3.UP, -rotation.y) * (flat.normalized() if flat.length_squared() > 1e-4 else Vector3.BACK)
	# Positive local.z is backward (+pitch rocks back on heels); local.x is right (-roll leans right).
	_tilt_vel.x += local.z * 3.8 * s
	_tilt_vel.y += -local.x * 2.8 * s
	_dip_vel -= 0.75 * s


## Subtle knee-bend cushion when landing cleanly from a jump (e.g. onto a car roof).
func absorb_landing(strength := 1.0) -> void:
	var s := clampf(strength, 0.2, 1.2)
	_dip_vel -= 0.9 * s
	_tilt_vel.x -= 1.2 * s


## Faces `heading`, on their feet or knocked down, and applies procedural bump/landing recoil.
func pose(heading: float, down: bool, delta := 0.0) -> void:
	if down:
		_tilt = Vector2.ZERO
		_tilt_vel = Vector2.ZERO
		_dip = 0.0
		_dip_vel = 0.0
		basis = Basis(Vector3.UP, heading)
		position.y = 0.0
		play("fall", 1.5, 0.12)
		return
	if delta > 0.0 and (_tilt.length_squared() > 1e-6 or _tilt_vel.length_squared() > 1e-6 or absf(_dip) > 1e-4 or absf(_dip_vel) > 1e-4):
		var dt := minf(delta, 0.05)
		_tilt_vel += (-150.0 * _tilt - 18.0 * _tilt_vel) * dt
		_tilt = (_tilt + _tilt_vel * dt).clamp(Vector2(-0.28, -0.24), Vector2(0.32, 0.24))
		_dip_vel += (-180.0 * _dip - 20.0 * _dip_vel) * dt
		_dip = clampf(_dip + _dip_vel * dt, -0.10, 0.02)
	elif delta > 0.0:
		_tilt = Vector2.ZERO
		_tilt_vel = Vector2.ZERO
		_dip = 0.0
		_dip_vel = 0.0
	basis = Basis(Vector3.UP, heading) * Basis(Vector3.RIGHT, _tilt.x) * Basis(Vector3.BACK, _tilt.y)
	position.y = _dip
	if clip == "fall":
		play(idle_clip, 1.0, 0.5)


## Walks, runs or falls. Call it every physics tick.
func animate(speed: float, grounded: bool, delta: float, bracing := false) -> void:
	if clip == "fall":
		return
	_air = 0.0 if grounded else _air + delta
	if _air > 0.12:
		play("jump", 1.0, 0.15)
	elif bracing and speed < 2.2:
		play(idle_clip, 1.0, 0.08)
	else:
		move(speed)
