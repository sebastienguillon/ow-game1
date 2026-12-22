class_name PauseMenu
extends CanvasLayer
## Pause menu: Resume, Fullscreen, Quit. The whole game stands still while it is open.
## Works with the mouse, the keyboard (arrows and Enter) and a gamepad.

const ACCENT := Color(1.0, 0.85, 0.2)

var resume_button: Button
var fullscreen_button: Button
var quit_button: Button
var _mouse_before := Input.MOUSE_MODE_VISIBLE


func _ready() -> void:
	layer = 20
	visible = false
	process_mode = Node.PROCESS_MODE_WHEN_PAUSED

	var dim := ColorRect.new()
	dim.color = Color(0.0, 0.0, 0.0, 0.55)
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(dim)
	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(center)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 12)
	center.add_child(column)

	var title := Label.new()
	title.text = "Paused"
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.add_theme_font_size_override("font_size", 44)
	column.add_child(title)
	resume_button = _button(column, "Resume", close)
	fullscreen_button = _button(column, "", _on_fullscreen)
	quit_button = _button(column, "Quit", func() -> void: get_tree().quit())


func open() -> void:
	if visible:
		return
	_mouse_before = Input.mouse_mode
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	get_tree().paused = true
	visible = true
	_update_text()
	resume_button.grab_focus()


func close() -> void:
	if not visible:
		return
	visible = false
	get_tree().paused = false
	Input.mouse_mode = _mouse_before


static func toggle_fullscreen() -> void:
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if _is_fullscreen() else DisplayServer.WINDOW_MODE_FULLSCREEN)


static func _is_fullscreen() -> bool:
	return DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN


## Only runs while the game is paused; Game opens the menu.
func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("pause") or event.is_action_pressed("ui_cancel"):
		close()
	elif event.is_action_pressed("toggle_fullscreen"):
		_on_fullscreen()
	else:
		return
	get_viewport().set_input_as_handled()


func _on_fullscreen() -> void:
	toggle_fullscreen()
	_update_text()


func _update_text() -> void:
	fullscreen_button.text = "Fullscreen: %s" % ("on" if _is_fullscreen() else "off")


func _button(parent: Control, text: String, action: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(300.0, 54.0)
	b.add_theme_font_size_override("font_size", 24)
	b.add_theme_stylebox_override("normal", _box(Color(0.12, 0.13, 0.16, 0.9)))
	b.add_theme_stylebox_override("hover", _box(Color(0.2, 0.21, 0.26, 0.95)))
	b.add_theme_stylebox_override("pressed", _box(Color(0.3, 0.31, 0.36, 0.95)))
	var ring := _box(Color.TRANSPARENT)
	ring.draw_center = false
	ring.border_color = ACCENT
	ring.set_border_width_all(3)
	b.add_theme_stylebox_override("focus", ring)
	b.pressed.connect(action)
	b.mouse_entered.connect(b.grab_focus)   # one highlight, whichever device is used
	parent.add_child(b)
	return b


static func _box(color: Color) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = color
	s.set_corner_radius_all(6)
	return s
