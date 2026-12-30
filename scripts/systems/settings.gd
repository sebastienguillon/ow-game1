class_name Settings
extends RefCounted
## What the player chose in the settings menu. Kept in user://settings.cfg, which on Windows is
## %APPDATA%\Godot\app_userdata\OW Game 1\settings.cfg.
##
## A new setting needs a variable with its default, a line in KEPT, and a control in SettingsMenu.

const KEPT := {"auto_center": "camera", "camera_distance": "camera", "volume": "sound", "flying": "extras", "teleporting": "extras", "commands": "extras", "debug_shots": "extras", "best_rendezvous": "records"}      ## Variable -> section of the file.

## Whether the camera swings back behind the car by itself (see CameraRig).
static var auto_center := false
## How far behind the car it stays: an index into CameraRig.DISTANCES.
static var camera_distance := 1
## Of all sounds, 0..100.
static var volume := 80
## Extras for getting around while the game is being made. Set them to false before it is published.
## Whether the player's car can fly (see Flight)...
static var flying := true
## ...and whether the map can take the player to a place at once (see Game.teleport).
static var teleporting := true
## ...and whether F2 opens the command line, which spawns vehicles and sets the GPS (see Commands). The map finds places without it.
static var commands := true
## ...and whether F12 saves a picture with a strip of facts for whoever works on the game (see DebugShot).
static var debug_shots := true

## Not a choice, but kept in the same file: the shortest time from the Porte Dauphine to the Sacré-Cœur (s, see RendezVous). At first it is that of the film.
static var best_rendezvous := 477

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
	camera_distance = clampi(camera_distance, 0, CameraRig.DISTANCES.size() - 1)


static func save() -> void:
	var f := ConfigFile.new()
	var script: GDScript = Settings
	for key: String in KEPT:
		f.set_value(KEPT[key], key, script.get(key))
	var error := f.save(path)
	if error != OK:
		push_warning("Could not save the settings: " + error_string(error))
