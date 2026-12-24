class_name SettingsMenu
extends VBoxContainer
## The settings, one tab per subject. Part of the pause menu. Changes take effect and are saved at once.

signal closed

var tabs: TabContainer
var auto_center: Button
var volume: HSlider
var back_button: Button


func _ready() -> void:
	add_theme_constant_override("separation", 18)
	MenuStyle.title(self, "Settings")
	tabs = TabContainer.new()
	tabs.custom_minimum_size = Vector2(760.0, 300.0)
	tabs.add_theme_font_size_override("font_size", 22)
	tabs.add_theme_constant_override("side_margin", 0)
	tabs.add_theme_color_override("font_selected_color", MenuStyle.ACCENT)
	for state: Array in [["tab_selected", MenuStyle.HOVER], ["tab_unselected", MenuStyle.DARK], ["tab_hovered", MenuStyle.PRESSED]]:
		tabs.add_theme_stylebox_override(state[0], _tab(MenuStyle.box(state[1])))
	tabs.add_theme_stylebox_override("tab_focus", _tab(MenuStyle.ring()))
	var panel := MenuStyle.box(MenuStyle.DARK)
	panel.corner_radius_top_left = 0
	panel.set_content_margin_all(20.0)
	tabs.add_theme_stylebox_override("panel", panel)
	add_child(tabs)

	# Looked up here, because the tests compile this file before the autoloads exist.
	var center_key: String = get_node(^"/root/Controls").key_name("center_camera")
	var camera := _page("Camera")
	auto_center = MenuStyle.toggle(camera, "Auto-center while driving",
		("Off: the view stays where you put it, and turns with the car.\n"
		+ "On: the view swings back behind the car when you stop moving it.\n"
		+ "%s, or a click on the right stick, centers it at any time.") % center_key,
		Settings.auto_center, func(on: bool) -> void: Settings.auto_center = on; Settings.save())

	volume = MenuStyle.slider(_page("Sound"), "Volume", "Of everything you hear. 0 is silent.", Settings.volume,
		func(to: int) -> void: Settings.volume = to; Sound.apply_volume(); Settings.save())

	back_button = MenuStyle.button(self, "Back", closed.emit)


func open() -> void:
	show()
	(tabs.get_current_tab_control().find_next_valid_focus() as Control).grab_focus()


func _page(title: String) -> VBoxContainer:
	var page := VBoxContainer.new()
	page.name = title      # the text of the tab
	page.add_theme_constant_override("separation", 10)
	tabs.add_child(page)
	return page


static func _tab(s: StyleBoxFlat) -> StyleBoxFlat:
	s.corner_radius_bottom_left = 0
	s.corner_radius_bottom_right = 0
	s.content_margin_left = 24.0
	s.content_margin_right = 24.0
	s.content_margin_top = 8.0
	s.content_margin_bottom = 8.0
	return s
