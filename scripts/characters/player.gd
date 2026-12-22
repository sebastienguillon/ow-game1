class_name Player
extends CharacterBody3D
## The player on foot.
##
## The capsule floats FEET_GAP above the ground and a ray keeps the feet on the
## surface, so curbs and small steps need no special handling. Cars do not
## collide with the player; a fast one knocks them down instead.

const FEET_GAP := 0.45

var jog_speed := 4.6
var sprint_speed := 7.6
var jump_speed := 5.4
var gravity := 20.0
var camera_yaw := 0.0     ## Set by Game from the camera, so "forward" is where you look.
var grounded := true
var stun := 0.0
var visual: Humanoid
var _heading := 0.0
var _area: Area3D


func _ready() -> void:
	collision_layer = Layers.PLAYER
	collision_mask = Layers.WORLD | Layers.VEHICLES
	motion_mode = CharacterBody3D.MOTION_MODE_FLOATING
	var cs := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.32
	cap.height = 1.3
	cs.shape = cap
	cs.position.y = FEET_GAP + 0.65
	add_child(cs)
	visual = Humanoid.new()
	visual.name = "Visual"
	add_child(visual)
	visual.build(Color(0.85, 0.64, 0.48), Color(0.1, 0.08, 0.06), Color(0.95, 0.95, 0.93), Color(0.2, 0.28, 0.45), Color(0.15, 0.15, 0.16))
	_area = Area3D.new()
	_area.collision_layer = 0
	_area.collision_mask = Layers.VEHICLES
	_area.monitorable = false
	var acs := CollisionShape3D.new()
	var acap := CapsuleShape3D.new()
	acap.radius = 0.5
	acap.height = 1.9
	acs.shape = acap
	acs.position.y = 0.95
	_area.add_child(acs)
	add_child(_area)
	_area.body_entered.connect(_on_body_entered)


func teleport(p: Vector3) -> void:
	global_position = p
	velocity = Vector3.ZERO
	grounded = true
	reset_physics_interpolation()


func _physics_process(delta: float) -> void:
	var input := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	if stun > 0.0:
		stun -= delta
		input = Vector2.ZERO
	var dir := Vector3(input.x, 0.0, input.y).rotated(Vector3.UP, camera_yaw)
	var top_speed := sprint_speed if Input.is_action_pressed("sprint") else jog_speed
	var hv := Vector3(velocity.x, 0.0, velocity.z)
	var accel := 40.0 if grounded and stun <= 0.0 else (2.0 if stun > 0.0 else 8.0)
	hv = hv.move_toward(dir * top_speed, accel * delta)
	var vy := velocity.y
	if grounded and vy <= 0.0:
		vy = 0.0
		if stun <= 0.0 and Input.is_action_just_pressed("jump"):
			vy = jump_speed
			grounded = false
	else:
		vy -= gravity * delta
	velocity = Vector3(hv.x, vy, hv.z)
	move_and_slide()

	# Keep the feet on the ground (steps up to FEET_GAP + 0.3).
	var from := global_position + Vector3.UP * (FEET_GAP + 0.3)
	var reach := 0.35 if grounded else 0.05
	var query := PhysicsRayQueryParameters3D.create(from, global_position + Vector3.DOWN * reach,
		Layers.WORLD | Layers.VEHICLES, [get_rid()])
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	if not hit.is_empty() and velocity.y <= 0.0:
		global_position.y = (hit["position"] as Vector3).y
		velocity.y = 0.0
		grounded = true
	else:
		grounded = false

	var flat_speed := hv.length()
	if flat_speed > 0.2 and stun <= 0.0:
		_heading = lerp_angle(_heading, atan2(-hv.x, -hv.z), 1.0 - exp(-12.0 * delta))
	visual.rotation = Vector3(-1.35 if stun > 0.4 else 0.0, _heading, 0.0)
	visual.position.y = 0.3 if stun > 0.4 else 0.0
	visual.set_limp(1.0 if stun > 0.4 else 0.0)
	visual.animate(flat_speed if stun <= 0.0 else 0.0, grounded, delta)


func _on_body_entered(body: Node3D) -> void:
	var v := body as Vehicle
	if v == null or stun > 0.0:
		return
	var rel := v.linear_velocity - velocity
	if rel.length() > 4.0:
		stun = 1.8
		velocity = v.linear_velocity * 0.8 + Vector3.UP * (3.0 + rel.length() * 0.12)
		grounded = false
