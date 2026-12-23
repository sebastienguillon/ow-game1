class_name PauseMenu
extends CanvasLayer
## Pause menu: Resume, Settings, Fullscreen, Quit. The whole game stands still while it is open.
## Works with the mouse, the keyboard (arrows and Enter) and a gamepad.

var settings: SettingsMenu
var resume_button: Button
var settings_button: Button
var fullscreen_button: Button
var quit_button: Button
var _main: VBoxContainer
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
	_main = VBoxContainer.new()
	_main.add_theme_constant_override("separation", 12)
	center.add_child(_main)
	settings = SettingsMenu.new()
	settings.closed.connect(_close_settings)
	center.add_child(settings)
	settings.hide()

	MenuStyle.title(_main, "Paused")
	resume_button = MenuStyle.button(_main, "Resume", close)
	settings_button = MenuStyle.button(_main, "Settings", _open_settings)
	fullscreen_button = MenuStyle.button(_main, "", _on_fullscreen)
	quit_button = MenuStyle.button(_main, "Quit", func() -> void: get_tree().quit())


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
		if settings.visible:
			_close_settings()
		else:
			close()
	elif event.is_action_pressed("toggle_fullscreen"):
		_on_fullscreen()
	else:
		return
	get_viewport().set_input_as_handled()


func _open_settings() -> void:
	_main.hide()
	settings.open()


func _close_settings() -> void:
	settings.hide()
	_main.show()
	settings_button.grab_focus()


func _on_fullscreen() -> void:
	toggle_fullscreen()
	_update_text()


func _update_text() -> void:
	fullscreen_button.text = "Fullscreen: %s" % ("on" if _is_fullscreen() else "off")
