class_name PauseMenu
extends CanvasLayer
## Pause menu and city map. The whole game stands still while either is open.
## Works with the mouse, the keyboard (arrows and Enter) and a gamepad.

var hud: Hud
var city_map: CityMap
var settings: SettingsMenu
var resume_button: Button
var settings_button: Button
var fullscreen_button: Button
var quit_button: Button
var _dim: ColorRect
var _main: VBoxContainer
var _mouse_before := Input.MOUSE_MODE_VISIBLE
var _hud_before := true


func _ready() -> void:
	layer = 20
	visible = false
	process_mode = Node.PROCESS_MODE_WHEN_PAUSED

	_dim = ColorRect.new()
	_dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_dim)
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

	city_map = CityMap.new()
	city_map.hide()
	add_child(city_map)


func open(show_map := false) -> void:
	if visible:
		return
	_mouse_before = Input.mouse_mode
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	get_tree().paused = true
	_dim.color = Color(0.035, 0.06, 0.10, 0.88) if show_map else Color(0.0, 0.0, 0.0, 0.55)
	_main.visible = not show_map
	visible = true
	if show_map:
		_hud_before = hud.visible
		hud.hide()
		city_map.open(hud)
		return
	_update_text()
	resume_button.grab_focus()


func close() -> void:
	if not visible:
		return
	visible = false
	if city_map.visible:
		city_map.hide()
		hud.visible = _hud_before
		hud.update_gps(hud.minimap.gps)
		hud.minimap.refresh()
	get_tree().paused = false
	Input.mouse_mode = _mouse_before


static func toggle_fullscreen() -> void:
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if _is_fullscreen() else DisplayServer.WINDOW_MODE_FULLSCREEN)


static func _is_fullscreen() -> bool:
	return DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN


## Only runs while the game is paused; Game opens the menu.
func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("pause") or event.is_action_pressed("ui_cancel") \
			or (city_map.visible and event.is_action_pressed("toggle_map")):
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
