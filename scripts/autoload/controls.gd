extends Node
## Registers every input action at startup.
##
## Movement keys are bound by physical position, so WASD is ZQSD on an AZERTY keyboard.
## Gamepads work too (Xbox names): left stick to steer, triggers to drive.


func _ready() -> void:
	# On foot
	_bind("move_forward", [KEY_W, KEY_UP], [], [[JOY_AXIS_LEFT_Y, -1.0]])
	_bind("move_back", [KEY_S, KEY_DOWN], [], [[JOY_AXIS_LEFT_Y, 1.0]])
	_bind("move_left", [KEY_A, KEY_LEFT], [], [[JOY_AXIS_LEFT_X, -1.0]])
	_bind("move_right", [KEY_D, KEY_RIGHT], [], [[JOY_AXIS_LEFT_X, 1.0]])
	_bind("sprint", [KEY_SHIFT], [JOY_BUTTON_X], [])
	_bind("jump", [KEY_SPACE], [JOY_BUTTON_A], [])
	# Driving
	_bind("accelerate", [KEY_W, KEY_UP], [], [[JOY_AXIS_TRIGGER_RIGHT, 1.0]])
	_bind("brake", [KEY_S, KEY_DOWN], [], [[JOY_AXIS_TRIGGER_LEFT, 1.0]])
	_bind("steer_left", [KEY_A, KEY_LEFT], [], [[JOY_AXIS_LEFT_X, -1.0]])
	_bind("steer_right", [KEY_D, KEY_RIGHT], [], [[JOY_AXIS_LEFT_X, 1.0]])
	_bind("handbrake", [KEY_SPACE], [JOY_BUTTON_RIGHT_SHOULDER], [])
	_bind("reset_vehicle", [KEY_R], [JOY_BUTTON_BACK], [])
	_bind("camera_distance", [KEY_C], [JOY_BUTTON_DPAD_DOWN], [])
	_bind("center_camera", [KEY_X], [JOY_BUTTON_RIGHT_STICK], [])
	_bind("horn", [KEY_H], [JOY_BUTTON_LEFT_STICK], [])
	_bind("lamps", [KEY_E], [JOY_BUTTON_DPAD_LEFT], [])
	_bind("fly", [KEY_V], [JOY_BUTTON_DPAD_UP], [])
	# In the air. The mouse wheel sets the speed, too (Game).
	_bind("nose_down", [KEY_W, KEY_UP], [], [[JOY_AXIS_LEFT_Y, -1.0]])
	_bind("nose_up", [KEY_S, KEY_DOWN], [], [[JOY_AXIS_LEFT_Y, 1.0]])
	_bind("fly_faster", [KEY_SHIFT], [], [[JOY_AXIS_TRIGGER_RIGHT, 1.0]])
	_bind("fly_slower", [KEY_CTRL], [], [[JOY_AXIS_TRIGGER_LEFT, 1.0]])
	# Both
	_bind("interact", [KEY_F], [JOY_BUTTON_Y], [])
	_bind("skip_ahead", [KEY_N], [JOY_BUTTON_DPAD_RIGHT], [])
	_bind("look_left", [], [], [[JOY_AXIS_RIGHT_X, -1.0]])
	_bind("look_right", [], [], [[JOY_AXIS_RIGHT_X, 1.0]])
	_bind("look_up", [], [], [[JOY_AXIS_RIGHT_Y, -1.0]])
	_bind("look_down", [], [], [[JOY_AXIS_RIGHT_Y, 1.0]])
	# Tools
	_bind("time_forward", [KEY_T], [], [])
	_bind("toggle_help", [KEY_F1], [], [])
	# F2, or the key below Esc, whatever is printed on it (KEY_SECTION: on a European Mac).
	_bind("command_line", [KEY_F2, KEY_QUOTELEFT, KEY_SECTION], [], [])
	_bind("toggle_stats", [KEY_F3], [], [])
	_bind("toggle_fullscreen", [KEY_F11], [], [])
	_bind("debug_shot", [KEY_F12], [], [])
	_bind("pause", [KEY_ESCAPE], [JOY_BUTTON_START], [])
	# Follow the letter M, which moves between QWERTY and AZERTY.
	_bind("toggle_map", [], [], [])
	var map_key := InputEventKey.new()
	map_key.keycode = KEY_M
	InputMap.action_add_event("toggle_map", map_key)
	# Godot moves through menus with a gamepad, but knows no button to choose or to go back.
	for also: Array in [["ui_accept", JOY_BUTTON_A], ["ui_cancel", JOY_BUTTON_B]]:
		var button := InputEventJoypadButton.new()
		button.button_index = also[1]
		InputMap.action_add_event(also[0], button)


func _bind(action: StringName, keys: Array, buttons: Array, axes: Array, deadzone := 0.2) -> void:
	if InputMap.has_action(action):
		InputMap.action_erase_events(action)
	else:
		InputMap.add_action(action, deadzone)
	for k in keys:
		var ev := InputEventKey.new()
		ev.physical_keycode = k
		InputMap.action_add_event(action, ev)
	for b in buttons:
		var ev := InputEventJoypadButton.new()
		ev.button_index = b
		InputMap.action_add_event(action, ev)
	for a in axes:
		var ev := InputEventJoypadMotion.new()
		ev.axis = a[0]
		ev.axis_value = a[1]
		InputMap.action_add_event(action, ev)


const KEYS := {KEY_SPACE: "Espace", KEY_SHIFT: "Maj", KEY_ESCAPE: "Échap", KEY_ENTER: "Entrée", KEY_TAB: "Tab", KEY_UP: "Haut", KEY_DOWN: "Bas", KEY_LEFT: "Gauche", KEY_RIGHT: "Droite"}


## The label of the first key bound to `action` on this keyboard layout
## (for example "Z" for move_forward on AZERTY).
func key_name(action: StringName) -> String:
	if not InputMap.has_action(action):
		return "?"
	for ev in InputMap.action_get_events(action):
		if ev is InputEventKey:
			if ev.keycode != KEY_NONE:
				return _called(ev.keycode)
			var physical: Key = (ev as InputEventKey).physical_keycode
			if DisplayServer.get_name() == "headless":
				return _called(physical)
			return _called(DisplayServer.keyboard_get_keycode_from_physical(physical))
	return "?"


func _called(key: Key) -> String:
	return KEYS.get(key, OS.get_keycode_string(key))
