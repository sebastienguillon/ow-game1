class_name SettingsMenu
extends MinitelMenu
## The settings, a heading per subject. Part of the pause menu. Changes take effect and are saved at once.


func _ready() -> void:
	back = "SOMMAIRE"
	# Looked up here, because the tests compile this file before the autoloads exist.
	var controls := get_node(^"/root/Controls")
	start_at(4)
	add_heading("Caméra")
	add_toggle("Recentrage automatique",
		("Oui : la vue revient derrière la voiture quand vous n’y touchez plus.\n"
		+ "Non : elle reste où vous l’avez mise.\n"
		+ "%s, ou le stick droit, la recentre.") % controls.key_name("center_camera"),
		func() -> bool: return Settings.auto_center, func(on: bool) -> void: Settings.auto_center = on; Settings.save())
	add_choice("Distance au volant",
		"%s, ou la croix de la manette vers le bas, la change pendant que vous conduisez." % controls.key_name("camera_distance"),
		["proche", "moyenne", "éloignée"], func() -> int: return Settings.camera_distance,
		func(to: int) -> void: Settings.camera_distance = to; Settings.save())
	add_heading("Son")
	add_gauge("Volume", "De tout ce que vous entendez.\nÀ 0, le silence.", func() -> int: return Settings.volume,
		func(to: int) -> void: Settings.volume = to; Sound.apply_volume(); Settings.save())
	add_heading("Suppléments")
	add_toggle("Voitures volantes",
		"%s fait décoller la voiture que vous conduisez, et la laisse retomber. En l’air, la molette règle la vitesse." % controls.key_name("fly"),
		func() -> bool: return Settings.flying, func(on: bool) -> void: Settings.flying = on; Settings.save())
	add_toggle("Téléportation",
		"Sur le plan (%s), Maj et un clic vous emmènent aussitôt où vous voulez, et R au hasard." % controls.key_name("toggle_map"),
		func() -> bool: return Settings.teleporting, func(on: bool) -> void: Settings.teleporting = on; Settings.save())
	add_toggle("Annuaire",
		"%s, ou la touche sous Échap, l’ouvre. Tapez le nom d’un véhicule pour l’obtenir, ou celui d’un lieu ou d’une rue pour vous y faire guider." % controls.key_name("command_line"),
		func() -> bool: return Settings.commands, func(on: bool) -> void: Settings.commands = on; Settings.save())
	add_toggle("Captures annotées",
		"Pour montrer un défaut du jeu : %s enregistre une image, avec l’endroit et d’autres données, dans le dossier %s de vos images." % [controls.key_name("debug_shot"), DebugShot.folder.get_file()],
		func() -> bool: return Settings.debug_shots, func(on: bool) -> void: Settings.debug_shots = on; Settings.save())


func _write_head() -> void:
	put(2, 1, "Réglages", WHITE, 0, WIDE | TALL)
	put_line(3)
	put_line(HELP - 1)
