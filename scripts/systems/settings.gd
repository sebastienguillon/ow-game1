class_name Settings
extends RefCounted
## What the player chose in the settings menu. Kept in user://settings.cfg, which on Windows is
## %APPDATA%\Godot\app_userdata\OW Game 1\settings.cfg.
##
## A new setting needs a variable with its default, a line in KEPT, and a control in SettingsMenu.

const KEPT := {"auto_center": "camera", "volume": "sound"}      ## Variable -> section of the file.

## Whether the camera swings back behind the car by itself (see CameraRig).
static var auto_center := false
## Of all sounds, 0..100.
static var volume := 80

static var path := "user://settings.cfg"     ## Tests use a file of their own.


static func load_saved() -> void:
	var f := ConfigFile.new()
	if not FileAccess.file_exists(path) or f.load(path) != OK:
		return
	var script: GDScript = Settings
	for key: String in KEPT:
		var value: Variant = f.get_value(KEPT[key], key, script.get(key))
		if typeof(value) == typeof(script.get(key)):      # else keep the default: someone edited the file
			script.set(key, value)


static func save() -> void:
	var f := ConfigFile.new()
	var script: GDScript = Settings
	for key: String in KEPT:
		f.set_value(KEPT[key], key, script.get(key))
	var error := f.save(path)
	if error != OK:
		push_warning("Could not save the settings: " + error_string(error))
