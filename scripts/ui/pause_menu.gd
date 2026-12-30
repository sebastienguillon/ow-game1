class_name PauseMenu
extends CanvasLayer
## Pause menu and city map. The whole game stands still while either is open.
## Works with the mouse, the keyboard (arrows and Enter) and a gamepad.

signal map_wanted                         ## Game opens the map: it knows what the map may offer.

var hud: Hud
var city_map: CityMap
var main := MainPage.new()
var settings := SettingsMenu.new()
var _dim: ColorRect
var _mouse_before := Input.MOUSE_MODE_VISIBLE
var _hud_before := true


## The first page: the roofs of Paris, and what one can do.
class MainPage extends MinitelMenu:
	var clock := ""

	func _write_head() -> void:
		put_picture(0, ROOFS)
		put(38, 0, "C", WHITE)
		put(2, 10, "PAUSE", WHITE, 0, WIDE | TALL)
		put_left_of(TO - 1, 10, "PARIS 1984" if City.paris != null else "1984", GREY)
		put_left_of(TO - 1, 11, clock, GREY)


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
	center.add_child(main)
	center.add_child(settings)
	settings.hide()
	settings.left.connect(_close_settings)

	main.start_at(13, 2)
	main.add_line("Reprendre", close)
	main.add_line("Plan et itinéraire", func() -> void: close(); map_wanted.emit())
	main.add_line("Réglages", _open_settings)
	main.add_line("Plein écran", toggle_fullscreen, "", func() -> String: return "oui" if _is_fullscreen() else "non")
	main.add_line("Quitter", func() -> void: get_tree().quit())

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
	main.visible = not show_map
	visible = true
	if show_map:
		_hud_before = hud.visible
		hud.hide()
		city_map.open(hud)
		return
	main.clock = hud.time
	main.open()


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
		toggle_fullscreen()
		main.refresh()
	else:
		return
	get_viewport().set_input_as_handled()


func _open_settings() -> void:
	main.hide()
	settings.open()


## Back to the line that led there.
func _close_settings() -> void:
	settings.hide()
	var was := main.at
	main.open()
	main.choose(was)
