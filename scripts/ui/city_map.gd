class_name CityMap
extends Minimap
## A north-up view of the whole playable area. Only redrawn on opening, resizing, navigation or GPS selection.
## It is a folding map: a plan on paper with squares of 500 m with a letter and a number, and with folds. All of that belongs to the city and moves with it.
## Only the margin stays, like a frame that one moves the plan under.

# World (x, z) in metres, at the monuments and squares modelled in tools/paris.
const PLACES := {
	"Arc de Triomphe": Vector2(-3708, -2181),
	"Tour Eiffel": Vector2(-3762, -456),
	"Invalides": Vector2(-2443, -85),
	"Concorde": Vector2(-1802, -1241),
	"Madeleine": Vector2(-1554, -1746),
	"Place Vendôme": Vector2(-1191, -1459),
	"Louvre": Vector2(-520, -660),
	"Saint-Eustache": Vector2(-44, -996),
	"Saint-Germain-des-Prés": Vector2(-829, 47),
	"Notre-Dame": Vector2(238, 133),
	"Hôtel de Ville": Vector2(480, -240),
	"République": Vector2(1333, -1441),
	"Canal Saint-Martin": Vector2(1420, -1915),
	"Place des Vosges": Vector2(1447, -119),
	"Square Saint-Lambert": Vector2(-3601, 1323),
	"Tour Montparnasse": Vector2(-1762, 1357),
	"Luxembourg": Vector2(-641, 832),
	"Panthéon": Vector2(16, 919),
	"Jardin des Plantes": Vector2(998, 1181),
	"Parc Monceau": Vector2(-2683, -2820),
	"Saint-Lazare": Vector2(-1515, -2498),
	"Opéra Garnier": Vector2(-1018, -1959),
	"Pigalle": Vector2(-608, -3091),
	"Gare du Nord": Vector2(685, -2850),
	"Gare de l’Est": Vector2(993, -2444),
	"Batignolles": Vector2(-2136, -3686),
	"Place de Clichy": Vector2(-1354, -3247),
	"Sacré-Cœur": Vector2(-176, -3584),
	"La Chapelle": Vector2(1096, -3322),
	"Bastille": Vector2(1709, 157),
	"Gare de Lyon": Vector2(1979, 1108),
	"La Villette": Vector2(1765, -3212),
	"Buttes-Chaumont": Vector2(2755, -2939),
	"Belleville": Vector2(2288, -1934),
	"Père-Lachaise": Vector2(3400, -720),
	"Porte de Versailles": Vector2(-4285, 2400),
	"Vaugirard": Vector2(-3196, 2068),
	"Alésia": Vector2(-1420, 2939),
	"Denfert-Rochereau": Vector2(-1000, 2229),
	"Observatoire": Vector2(-700, 1985),
	"Place d’Italie": Vector2(692, 2555),
	"Salpêtrière": Vector2(1329, 1735),
	"Bercy": Vector2(2386, 1782),
	"Pont National": Vector2(2966, 2990),
	"Trocadéro": Vector2(-4330, -1070),
	"Grand Palais": Vector2(-2431, -1321),
	"Orsay": Vector2(-1403, -627),
	"École militaire": Vector2(-3100, 180),
	"Maison de la Radio": Vector2(-4962, 168),
	"Porte Maillot": Vector2(-4690, -2790),
	"Passy": Vector2(-4905, -389),
	"Auteuil": Vector2(-5590, 780),
	"Pont Mirabeau": Vector2(-5140, 845),
	"Javel": Vector2(-5200, 1500),
	"Neuilly": Vector2(-5556, -3425),
	"Courbevoie": Vector2(-6030, -4950),
	"Levallois-Perret": Vector2(-4149, -4347),
	"Clichy": Vector2(-2831, -5207),
	"Porte de Clichy": Vector2(-2482, -4587),
	"Porte de Saint-Ouen": Vector2(-1150, -4900),
	"Saint-Ouen": Vector2(-900, -5480),
	"Porte de Clignancourt": Vector2(-82, -5000),
	"Porte de la Chapelle": Vector2(1017, -4990),
	"Porte de la Villette": Vector2(3098, -4979),
	"Grande Halle": Vector2(3332, -4028),
	"Pantin": Vector2(4500, -4300),
	"Porte de Pantin": Vector2(3715, -3886),
	"Porte des Lilas": Vector2(4600, -2562),
	"Place Gambetta": Vector2(3871, -1131),
	"Bagnolet": Vector2(5380, -1330),
	"Montreuil": Vector2(5330, 220),
	"Nation": Vector2(3694, 692),
	"Daumesnil": Vector2(3679, 1687),
	"Porte Dorée": Vector2(4480, 2160),
	"Bois de Vincennes": Vector2(6700, 2900),
	"Château de Vincennes": Vector2(6640, 1420),
	"Hippodrome de Vincennes": Vector2(7730, 3560),
	"Bois de Boulogne": Vector2(-7000, -650),
	"Longchamp": Vector2(-8080, -560),
	"Parc des Princes": Vector2(-6820, 1390),
	"Issy-les-Moulineaux": Vector2(-5316, 3281),
	"Vanves": Vector2(-4170, 3644),
	"Malakoff": Vector2(-3280, 3710),
	"Porte de Vanves": Vector2(-2750, 3383),
	"Porte de Châtillon": Vector2(-2325, 3531),
	"Montrouge": Vector2(-1894, 3970),
	"Porte d’Orléans": Vector2(-1517, 3790),
	"Parc Montsouris": Vector2(-600, 3560),
	"Cité universitaire": Vector2(-600, 3925),
	"Gentilly": Vector2(127, 4330),
	"Le Kremlin-Bicêtre": Vector2(771, 4690),
	"Porte d’Italie": Vector2(1046, 4235),
	"Porte de Choisy": Vector2(1500, 4125),
	"Porte d’Ivry": Vector2(1976, 3893),
	"Ivry-sur-Seine": Vector2(3021, 4740),
	"Charenton-le-Pont": Vector2(5129, 3915),
	"La Défense": Vector2(-7600, -4170),
	"Puteaux": Vector2(-7871, -3340),
	"Suresnes": Vector2(-8839, -1950),
	"Boulogne-Billancourt": Vector2(-7746, 2010),
	"Pont de Saint-Cloud": Vector2(-8950, 1390),
	"Pont de Sèvres": Vector2(-8700, 2790),
	"Les Lilas": Vector2(5158, -2728),
	"Romainville": Vector2(6300, -2700),
	"Croix de Chavaux": Vector2(6640, -440),
	"Mairie de Montreuil": Vector2(6986, -850),
	"Vincennes": Vector2(6886, 830),
	"Fontenay-sous-Bois": Vector2(8650, 330),
	"Nogent-sur-Marne": Vector2(9300, 2200),
	"Joinville-le-Pont": Vector2(8856, 4020),
	"Saint-Maurice": Vector2(7100, 4150),
}
const LOCAL_PLACES := {
	"Place Blanche": Vector2(-968, -3298),
	"Le Radet": Vector2(-609, -3668),
	"Place du Tertre": Vector2(-340, -3562),
	"Barbès": Vector2(376, -3262),
	"Colonel-Fabien": Vector2(1900, -2587),
	"Ménilmontant": Vector2(2728, -1374),
	"Place Voltaire": Vector2(2589, -360),
	"Faidherbe": Vector2(2678, 72),
	"Montgallet": Vector2(2894, 1360),
	"Pernety": Vector2(-2060, 2257),
	"Rue Daguerre": Vector2(-1362, 2181),
	"La Santé": Vector2(-450, 2270),
	"Les Gobelins": Vector2(610, 2330),
	"Butte-aux-Cailles": Vector2(300, 2969),
	"Parc de Choisy": Vector2(1036, 2957),
	"Place Jeanne-d’Arc": Vector2(1622, 2742),
	"Pont de Tolbiac": Vector2(2571, 2408),
	"Place Victor-Hugo": Vector2(-4392, -1724),
	"Les Ternes": Vector2(-3476, -2669),
	"La Muette": Vector2(-5263, -445),
	"Ranelagh": Vector2(-5608, -456),
	"Front de Seine": Vector2(-4611, 656),
	"Balard": Vector2(-4948, 1990),
	"Porte d’Asnières": Vector2(-3169, -4135),
	"Mairie du 18e": Vector2(-47, -4241),
	"Marché aux Puces": Vector2(-100, -5330),
	"Place Hébert": Vector2(1332, -4297),
	"Porte d’Aubervilliers": Vector2(1855, -5059),
	"La Géode": Vector2(3178, -4436),
	"Zénith": Vector2(3512, -4394),
	"Le Pré-Saint-Gervais": Vector2(4560, -3330),
	"Place des Fêtes": Vector2(3620, -2463),
	"Télégraphe": Vector2(3953, -2124),
	"Porte de Bagnolet": Vector2(4639, -1073),
	"Charonne": Vector2(4275, -640),
	"Place de la Réunion": Vector2(4050, -112),
	"Porte de Montreuil": Vector2(4960, 79),
	"Porte de Vincennes": Vector2(4850, 892),
	"Saint-Mandé": Vector2(5312, 1275),
	"Saint-Esprit": Vector2(3781, 1842),
	"Porte de Charenton": Vector2(3925, 2683),
	"Zoo de Vincennes": Vector2(5395, 2340),
	"Fort d’Issy": Vector2(-5722, 4100),
	"Fort de Vanves": Vector2(-4212, 4691),
	"Porte de Montrouge": Vector2(-1843, 3704),
	"Poterne des Peupliers": Vector2(464, 3790),
	"Porte de Gentilly": Vector2(-160, 4150),
	"Stade Charléty": Vector2(-16, 4056),
	"Parc Kellermann": Vector2(620, 4010),
	"Olympiades": Vector2(1389, 3230),
	"Bruneseau": Vector2(2920, 3270),
	"Gare d’Ivry": Vector2(3240, 4430),
	"Pont de Conflans": Vector2(3900, 3800),
	"Pont d’Ivry": Vector2(4690, 4474),
	"Pont de Charenton": Vector2(5392, 4215),
	"Porte Dauphine": Vector2(-5060, -2280),
	"Porte de la Muette": Vector2(-5930, -870),
	"Porte d’Auteuil": Vector2(-6090, 480),
	"Porte de Saint-Cloud": Vector2(-6170, 1850),
	"Roland-Garros": Vector2(-7090, 700),
	"Hippodrome d’Auteuil": Vector2(-6330, 20),
	"Lac Inférieur": Vector2(-6540, -960),
	"Pré Catelan": Vector2(-7100, -1110),
	"Bagatelle": Vector2(-7215, -1990),
	"Grande Cascade": Vector2(-7740, -1070),
	"Moulin de Longchamp": Vector2(-8105, -1110),
	"Lac Daumesnil": Vector2(4850, 2560),
	"Parc Floral": Vector2(7400, 2080),
	"Lac des Minimes": Vector2(8600, 2000),
	"Lac de Gravelle": Vector2(7590, 3920),
	"CNIT": Vector2(-7780, -4330),
	"Île de Puteaux": Vector2(-7600, -2500),
	"Pont de Neuilly": Vector2(-6680, -3640),
	"Pont de Puteaux": Vector2(-7440, -2620),
	"Pont de Suresnes": Vector2(-8480, -1520),
	"Usines Renault": Vector2(-7900, 3100),
	"Île Seguin": Vector2(-8180, 3300),
	"Billancourt": Vector2(-7170, 3100),
	"Fort de Romainville": Vector2(5780, -3500),
	"Parc Montreau": Vector2(7800, -400),
	"Les Murs à pêches": Vector2(8100, -1100),
}
const BESIDE := 42.0                 ## Between the map and the edge of the screen (px): the margin of the sheet, and TABLE around it.
const ABOVE := 62.0
const BELOW := 58.0
const TABLE := 10.0
const SQUARE := 500.0                ## m
const FOLD := 45.0                   ## How far the shade beside a fold reaches (px).
const LETTERS := "ABCDEFGHJKLMNPQRSTUVWXYZ"      ## Of the rows, from the north. No I and no O: they look like numbers.
const MAX_SCALE := 2.0
const ZOOM_STEP := 1.4
const DRAG_THRESHOLD := 6.0
const PICK_RADIUS := 18.0
const SEARCH_HINT: Array[String] = ["F", " : chercher un lieu ou une rue"]      # every other one is a key
const TELEPORT_HINT: Array[String] = ["Maj + clic", " : s’y téléporter      ", "R", " : au hasard"]
const KEYS_HINT: Array[String] = ["Clic", " : itinéraire     ", "Molette", " : zoom     ", "Glisser", " : déplacer     ", "Origine", " : tout voir     ", "M / Échap", " : replier"]
const CLEAR_HINT: Array[String] = ["Clic droit", " : effacer     "]      # after the first of those, if there is something to clear

## The player wants to go to world (x, z) at once.
signal teleport_chosen(at: Vector2)
## They want to type where the GPS shall lead.
signal search_wanted

var teleports := false          ## Whether that is offered. Set by Game.
var _area: Rect2
var _player: Vector2
var _player_pos: Vector3
var _street: String
var _clock: String
var _zoom := 1.0
var _scale := 1.0               # Canvas pixels per metre.
var _paper := StyleBoxFlat.new()  # The margin of the sheet, and its shadow on what is below.
var _fold := Paper.fold()
var _names: MapNames            # Of the streets, in Paris. Read when the map is opened for the first time.
var _pressing := false
var _dragged := false
var _press_pos := Vector2.ZERO
var _hover_place := ""
var _over_search := false


func _ready() -> void:
	super()
	set_anchors_preset(Control.PRESET_FULL_RECT)
	offset_left = BESIDE
	offset_top = ABOVE
	offset_right = -BESIDE
	offset_bottom = -BELOW
	focus_mode = Control.FOCUS_ALL
	_paper.draw_center = false
	_paper.border_color = Paper.SHEET
	_paper.border_width_left = int(BESIDE - TABLE)
	_paper.border_width_right = int(BESIDE - TABLE)
	_paper.border_width_top = int(ABOVE - TABLE)
	_paper.border_width_bottom = int(BELOW - TABLE)
	_paper.shadow_color = Color(0.0, 0.0, 0.0, 0.5)
	_paper.shadow_size = 9
	_paper.shadow_offset = Vector2(2.0, 3.0)
	resized.connect(_resize_map)


func open(hud: Hud) -> void:
	var mini := hud.minimap
	_player_pos = mini.center
	_player = Vector2(mini.center.x, mini.center.z)
	heading_yaw = mini.heading_yaw
	driving = mini.driving
	traffic = mini.traffic
	marked = mini.marked
	gps = mini.gps
	_street = hud.place
	_clock = hud.time
	_area = City.area()
	modulate = Color.WHITE.lerp(Paper.LAMP, hud.night)
	if _names == null and City.paris != null:
		_names = MapNames.new(PLACES.merged(LOCAL_PLACES))
	_pressing = false
	_dragged = false
	_hover_place = ""
	_over_search = false
	show()
	grab_focus()
	_view(_area.get_center(), 1.0)


func _resize_map() -> void:
	if visible and size.x > 0.0 and size.y > 0.0:
		_view(Vector2(center.x, center.z), _zoom)


func _view(at: Vector2, zoom: float, anchor := Vector2.ZERO) -> void:
	# Keep the point under the cursor still, even as the scale reaches its limit.
	var fit := minf(size.x / _area.size.x, size.y / _area.size.y)
	_zoom = clampf(zoom, 1.0, maxf(1.0, MAX_SCALE / fit))
	var previous := _scale
	_scale = fit * _zoom
	at += anchor * (1.0 / previous - 1.0 / _scale)
	# If the city is narrower than the window, keep it centred on that axis.
	var limit := ((_area.size - size / _scale) * 0.5).max(Vector2.ZERO)
	var mid := _area.get_center()
	at = at.clamp(mid - limit, mid + limit)
	center = Vector3(at.x, 0.0, at.y)
	_update_cursor()
	refresh(_scale)


func _update_cursor() -> void:
	if _over_search or not _hover_place.is_empty():
		mouse_default_cursor_shape = CURSOR_POINTING_HAND
	elif _zoom > 1.0:
		mouse_default_cursor_shape = CURSOR_DRAG
	else:
		mouse_default_cursor_shape = CURSOR_ARROW


func _visible_places() -> Dictionary:
	return PLACES.merged(LOCAL_PLACES) if _scale >= 0.60 else PLACES


func _place_near(screen_pos: Vector2) -> Array:
	if City.paris == null:
		return []
	var best_name := ""
	var best_pos := Vector2.ZERO
	var best_d := PICK_RADIUS
	var places := _visible_places()
	for place: String in places:
		var pt: Vector2 = places[place]
		var d := _project(pt).distance_to(screen_pos)
		if d < best_d:
			best_d = d
			best_name = place
			best_pos = pt
	return [best_name, best_pos] if not best_name.is_empty() else []


## Goes to what is at `screen_pos` at once, or makes it the GPS destination.
func _choose(screen_pos: Vector2, teleport: bool) -> void:
	var hit := _place_near(screen_pos)
	var to: Vector2 = _unproject(screen_pos) if hit.is_empty() else hit[1]
	if not (teleport and teleports):
		set_waypoint_at(to, "" if hit.is_empty() else hit[0])
	elif _on_map(to):
		teleport_chosen.emit(to)


func _on_map(at: Vector2) -> bool:
	return _area.has_point(at) and (City.paris == null or City.paris.holds(at.x, at.y))


## Sets a GPS destination at world (x, z), or clears it if clicking directly on the active pin.
func set_waypoint_at(world_pos: Vector2, label := "") -> void:
	if gps == null or not _on_map(world_pos):
		return
	if gps.active and _project(gps.destination).distance_to(_project(world_pos)) < PICK_RADIUS:
		gps.clear()
		queue_redraw()
		return
	var fwd := Vector2(-sin(heading_yaw), -cos(heading_yaw))
	gps.set_destination(_player_pos, fwd, world_pos, label, driving)
	queue_redraw()


## Draws a new route, and moves the map if its end lies outside.
func show_destination() -> void:
	var to := gps.destination
	if not Rect2(Vector2.ZERO, size).grow(-40.0).has_point(_project(to)):
		_view(to, _zoom)
	queue_redraw()


## Clears any active GPS waypoint.
func clear_waypoint() -> void:
	if gps != null and gps.active:
		gps.clear()
		queue_redraw()


func _gui_input(event: InputEvent) -> void:
	var at := Vector2(center.x, center.z)
	if event is InputEventMouseButton:
		var mb := event as InputEventMouseButton
		if mb.pressed:
			match mb.button_index:
				MOUSE_BUTTON_WHEEL_UP: _view(at, _zoom * ZOOM_STEP, mb.position - size * 0.5)
				MOUSE_BUTTON_WHEEL_DOWN: _view(at, _zoom / ZOOM_STEP, mb.position - size * 0.5)
				MOUSE_BUTTON_LEFT:
					_pressing = true
					_dragged = false
					_press_pos = mb.position
					accept_event()
				MOUSE_BUTTON_RIGHT:
					clear_waypoint()
					accept_event()
		elif mb.button_index == MOUSE_BUTTON_LEFT and _pressing:
			_pressing = false
			if not _dragged:
				if _on_search(mb.position):
					search_wanted.emit()
				else:
					_choose(mb.position, mb.shift_pressed)
			accept_event()
	elif event is InputEventMouseMotion:
		var mm := event as InputEventMouseMotion
		if mm.button_mask & MOUSE_BUTTON_MASK_LEFT:
			if _pressing and not _dragged and mm.position.distance_to(_press_pos) > DRAG_THRESHOLD:
				_dragged = true
			if _dragged or not _pressing:
				_view(at - mm.relative / _scale, _zoom)
		else:
			var over := _on_search(mm.position)
			var hit := _place_near(mm.position) if not over else []
			var hovered: String = hit[0] if not hit.is_empty() else ""
			if hovered != _hover_place or over != _over_search:
				_hover_place = hovered
				_over_search = over
				_update_cursor()
				queue_redraw()
	elif event is InputEventMagnifyGesture:
		_view(at, _zoom * event.factor, event.position - size * 0.5)
	elif event is InputEventKey and event.pressed:
		match event.keycode:
			KEY_EQUAL, KEY_PLUS, KEY_KP_ADD: _view(_player, _zoom * ZOOM_STEP)
			KEY_MINUS, KEY_KP_SUBTRACT: _view(_player, _zoom / ZOOM_STEP)
			KEY_HOME: _view(_player, 1.0)
			KEY_LEFT: _view(at + Vector2.LEFT * 100.0 / _scale, _zoom)
			KEY_RIGHT: _view(at + Vector2.RIGHT * 100.0 / _scale, _zoom)
			KEY_UP: _view(at + Vector2.UP * 100.0 / _scale, _zoom)
			KEY_DOWN: _view(at + Vector2.DOWN * 100.0 / _scale, _zoom)
			KEY_DELETE, KEY_BACKSPACE: clear_waypoint()
			KEY_ENTER, KEY_KP_ENTER:
				_choose(size * 0.5, event.shift_pressed)
			KEY_F, KEY_F2 when City.paris != null:
				search_wanted.emit()
			KEY_R when teleports:
				var to := Vector2.INF
				while not _on_map(to):
					to = _area.position + Vector2(randf(), randf()) * _area.size
				teleport_chosen.emit(to)
			_: return
		accept_event()


func _project(p: Vector2) -> Vector2:
	return size * 0.5 + (p - Vector2(center.x, center.z)) * _scale


func _unproject(px: Vector2) -> Vector2:
	return Vector2(center.x, center.z) + (px - size * 0.5) / _scale


func _draw_city_route(bounds: Rect2) -> void:
	if gps == null or not gps.active or gps.points.size() < 2:
		return
	var pts := gps.points
	var n := pts.size()
	var spans: Array[PackedVector2Array] = []
	var run := PackedVector2Array()
	var prev := _project(gps.progress_point)
	var start_i := clampi(gps.progress_index + 1, 1, n - 1)
	for i in range(start_i, n):
		var cur := _project(pts[i])
		if _clip_seg(prev, cur, bounds):
			if run.is_empty():
				run.append(_clip_a)
				run.append(_clip_b)
			elif run[run.size() - 1].distance_squared_to(_clip_a) < 1.5:
				run.append(_clip_b)
			else:
				spans.append(run)
				run = PackedVector2Array([_clip_a, _clip_b])
		elif not run.is_empty():
			spans.append(run)
			run = PackedVector2Array()
		prev = cur
	if not run.is_empty():
		spans.append(run)

	for span in spans:
		if span.size() >= 2:
			draw_polyline(span, Paper.HALO, 7.5, true)
	for span in spans:
		if span.size() >= 2:
			draw_polyline(span, Paper.FELT_TIP, 4.5, true)

	# Off-road connector from player to road start when off-road.
	if gps.off_route_distance > 12.0:
		if _clip_seg(_project(_player), _project(gps.progress_point), bounds):
			_draw_dashed(_clip_a, _clip_b)

	# Off-road connector from road end to exact destination pin.
	var end_w := pts[n - 1]
	if end_w.distance_to(gps.destination) > 12.0:
		if _clip_seg(_project(end_w), _project(gps.destination), bounds):
			_draw_dashed(_clip_a, _clip_b)


func _draw() -> void:
	var bounds := Rect2(Vector2.ZERO, size)
	var player := _project(_player)
	_draw_squares()
	_draw_folds()
	_draw_city_route(bounds)
	if City.paris != null:
		var plan := bounds.intersection(Rect2(_project(_area.position), _area.size * _scale)).grow(-10.0)
		var occupied: Array[Rect2] = []
		var labels := _place_labels(player, plan, occupied)
		if _names != null:
			var at := Vector2(center.x, center.z)
			_names.clear(at, _scale, size)
			for box in occupied:
				_names.take(box)
			# The marks of the player, the way's end and the parked car. The first two stay on the rim when their place is out of view.
			_names.take(Rect2(_on_rim(player, 24.0), Vector2.ZERO).grow(24.0))
			if gps != null and gps.active:
				_names.take(Rect2(_on_rim(_project(gps.destination), 16.0), Vector2.ZERO).grow(16.0))
			if is_instance_valid(marked):
				_names.take(Rect2(_project(Vector2(marked.global_position.x, marked.global_position.z)), Vector2.ZERO).grow(12.0))
			_names.choose(at, _scale, size)
			_names.draw(self)
		for place: String in labels:
			_draw_place(place, labels[place])
	# At city scale the traffic would be a single white cloud around the player.
	if _scale >= PX_PER_M:
		_draw_traffic(_scale, 0.0)
	if gps != null and gps.active:
		var dest_px := _project(gps.destination)
		if bounds.has_point(dest_px):
			_draw_waypoint_pin(dest_px, 1.15)
		else:
			_draw_waypoint_pin(_on_rim(dest_px, 16.0))
	var pin := _on_rim(player, 24.0)
	if bounds.has_point(player):
		draw_circle(pin, 21.0, Color(Paper.HALO, 0.92), true, -1.0, true)
		draw_circle(pin, 21.0, Paper.PLAYER, false, 2.0, true)
		_draw_arrow(pin, -heading_yaw, 1.5)
	else:
		# An arrow on the rim points back to the player when panning away.
		_draw_arrow(pin, Vector2.UP.angle_to(player - pin), 1.5)
	if is_instance_valid(marked):
		var pos := marked.global_position
		var car := _project(Vector2(pos.x, pos.z))
		if bounds.has_point(car):
			# Pin a nearby car to the edge of the arrow so neither marker hides the other.
			if car.distance_to(pin) < 23.0:
				car = pin + (pin.direction_to(car) if car != pin else Vector2.RIGHT) * 23.0
			_draw_parking(car.clamp(Vector2.ONE * 9, size - Vector2.ONE * 9))
	_draw_margin()


## Where a mark stands: in its place, or on the rim nearest to it, below the notes in the upper corners.
func _on_rim(at: Vector2, inset: float) -> Vector2:
	var to := at.clamp(Vector2.ONE * inset, size - Vector2.ONE * inset)
	if to != at:
		for box: Rect2 in [_search_box(), _teleport_box()] if teleports else [_search_box()]:
			if box.grow(inset).has_point(to):
				to.y = box.end.y + inset
	return to


## The square that a place lies in: "K 19".
func square_of(at: Vector2) -> String:
	var k := ((at - _area.position) / SQUARE).floor()
	return "%s %d" % [_letter(int(k.y)), int(k.x) + 1]


func _letter(row: int) -> String:
	var n := LETTERS.length()
	return LETTERS[posmod(row, n)].repeat(floori(float(row) / n) + 1)


## Where the lines between the squares cross an axis of the map, from edge to edge (px). `from`: where the city begins there.
func _lines(from: float, length: float) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	for i in ceili(length / SQUARE) + 1:
		out.append(from + minf(i * SQUARE, length) * _scale)
	return out


## With their letters on both sides and their numbers above and below, each in the middle of what one sees of its square.
func _draw_squares() -> void:
	var corner := _project(_area.position)
	var from := corner.max(Vector2.ZERO)
	var to := (corner + _area.size * _scale).min(size)
	var line := Color(Paper.GRID, 0.32)
	draw_style_box(_paper, Rect2(Vector2(TABLE - BESIDE, TABLE - ABOVE), size + Vector2(BESIDE + BESIDE, ABOVE + BELOW) - Vector2.ONE * TABLE * 2.0))
	var xs := _lines(corner.x, _area.size.x)
	for i in xs.size():
		if xs[i] >= 0.0 and xs[i] <= size.x:
			draw_line(Vector2(xs[i], from.y), Vector2(xs[i], to.y), line, 1.0)
		if i > 0:
			var a := maxf(xs[i - 1], 0.0)
			var b := minf(xs[i], size.x)
			if b - a > 18.0:
				for y: float in [-7.0, size.y + 17.0]:
					draw_string(Paper.BOLD, Vector2((a + b) * 0.5 - 20.0, y), str(i), HORIZONTAL_ALIGNMENT_CENTER, 40.0, 14, Paper.GRID)
	var ys := _lines(corner.y, _area.size.y)
	for i in ys.size():
		if ys[i] >= 0.0 and ys[i] <= size.y:
			draw_line(Vector2(from.x, ys[i]), Vector2(to.x, ys[i]), line, 1.0)
		if i > 0:
			var a := maxf(ys[i - 1], 0.0)
			var b := minf(ys[i], size.y)
			if b - a > 14.0:
				for x: float in [-17.0, size.x + 17.0]:
					draw_string(Paper.BOLD, Vector2(x - 20.0, (a + b) * 0.5 + 5.0), _letter(i - 1), HORIZONTAL_ALIGNMENT_CENTER, 40.0, 14, Paper.GRID)
	draw_rect(Rect2(Vector2.ZERO, size), Paper.INK, false, 1.5)


## The plan was folded into quarters from side to side, and once in the middle from top to bottom.
func _draw_folds() -> void:
	var corner := _project(_area.position)
	for i in [1, 2, 3]:
		_draw_fold(corner.x + _area.size.x * i * 0.25 * _scale, size.x, size.y)
	draw_set_transform(Vector2(size.x, 0.0), PI * 0.5)
	_draw_fold(corner.y + _area.size.y * 0.5 * _scale, size.y, size.x)
	draw_set_transform(Vector2.ZERO)


## A fold from top to bottom at `x`. Its shade ends at the margin, which does not move with it.
func _draw_fold(x: float, across: float, along: float) -> void:
	var from := maxf(x - FOLD, 0.0)
	var to := minf(x + FOLD, across)
	if to > from:
		var per_px := _fold.get_width() / (FOLD * 2.0)
		draw_texture_rect_region(_fold, Rect2(from, 0.0, to - from, along), Rect2((from - x + FOLD) * per_px, 0.0, (to - from) * per_px, 1.0))


## Where the name of each landmark in view goes: name -> its box, which is empty if there is no room for it. `occupied` gets all that is taken then.
func _place_labels(player: Vector2, bounds: Rect2, occupied: Array[Rect2]) -> Dictionary:
	if teleports:
		occupied.append(_teleport_box().grow(6.0))
	occupied.append(_search_box().grow(6.0))
	var places := _visible_places()
	var out := {}
	for place: String in places:
		var at := _project(places[place])
		if bounds.has_point(at):
			out[place] = Rect2()
			occupied.append(Rect2(at, Vector2.ZERO).grow(7.0))
	for place: String in out:
		var at := _project(places[place])
		var width := Paper.BOLD.get_string_size(place, HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x
		# In the overview a label can be wider than the gap between neighbouring landmarks.
		var x := clampf(at.x - width * 0.5, bounds.position.x, bounds.end.x - width)
		var below := Rect2(x, at.y + 10, width, 22)
		if below.grow(26.0).has_point(player):
			below.position.y = player.y + 26.0
		for pos: Vector2 in [below.position, Vector2(x, at.y - 32), Vector2(at.x + 10, at.y - 11), Vector2(at.x - width - 10, at.y - 11)]:
			var label := Rect2(pos, Vector2(width, 22))
			if bounds.encloses(label) and not label.grow(25).has_point(player) and _is_free(label, occupied):
				occupied.append(label.grow(6.0))
				out[place] = label
				break
	return out


func _is_free(label: Rect2, occupied: Array[Rect2]) -> bool:
	for other in occupied:
		if label.intersects(other):
			return false
	return true


func _draw_place(text: String, label: Rect2) -> void:
	var at := _project(PLACES[text] if PLACES.has(text) else LOCAL_PLACES[text])
	var hovered := text == _hover_place
	if hovered:
		draw_circle(at, 11.0, Paper.LANDMARK, true, -1.0, true)
	draw_circle(at, 8.5 if hovered else 6.0, Paper.HALO, true, -1.0, true)
	draw_circle(at, 4.0, Paper.LANDMARK, true, -1.0, true)
	if label.has_area():
		var baseline := label.position.round() + Vector2(0, 17)
		draw_string_outline(Paper.BOLD, baseline, text, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, 5, Paper.HALO)
		draw_string(Paper.BOLD, baseline, text, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, Paper.LANDMARK)


## What is written around the map: where one is and where one goes above, the scale, the symbols and the keys below.
func _draw_margin() -> void:
	var top := -27.0
	var right := size.x
	Paper.write(self, Vector2(right - 46.0, top), [_clock], 21, Paper.INK)
	for x: float in [right - 70.0, right - 62.0]:
		draw_rect(Rect2(x, top - 14.0, 4.0, 14.0), Paper.GRID)
	draw_string(Paper.BOLD, Vector2(right - 122.0, top - 1.0), "PAUSE", HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Paper.GRID)
	right -= 150.0
	if gps != null and gps.active:
		var to := "%s · %s" % [gps.destination_name, GpsRouter.format_distance(gps.remaining_distance)]
		var width := minf(Paper.BOLD.get_string_size(to, HORIZONTAL_ALIGNMENT_LEFT, -1, 19).x, size.x * 0.36)
		right -= width
		draw_circle(Vector2(right - 13.0, top - 6.0), 5.5, Paper.FELT_TIP, true, -1.0, true)
		draw_string(Paper.BOLD, Vector2(right, top), to, HORIZONTAL_ALIGNMENT_LEFT, width + 4.0, 19, Paper.INK)
		right -= 40.0
	var x := Paper.write(self, Vector2(0.0, top + 1.0), ["PARIS" if City.paris != null else "PLAN DE LA VILLE"], 26, Paper.LANDMARK) + 18.0
	var here := "carré %s" % square_of(_player)
	if not _street.is_empty():
		here = "%s · %s" % [_street, here]
	if right - x > 60.0:
		draw_string(Paper.TEXT, Vector2(x, top), here, HORIZONTAL_ALIGNMENT_LEFT, right - x, 19, Paper.INK)

	# North, a scale like a ruler, and the symbols.
	var bottom := size.y + 38.0
	draw_colored_polygon([Vector2(0.0, bottom), Vector2(7.0, bottom - 17.0), Vector2(7.0, bottom - 5.0)], Paper.INK)
	draw_colored_polygon([Vector2(14.0, bottom), Vector2(7.0, bottom - 17.0), Vector2(7.0, bottom - 5.0)], Paper.FADED)
	draw_string(Paper.BOLD, Vector2(19.0, bottom - 1.0), "N", HORIZONTAL_ALIGNMENT_LEFT, -1, 17, Paper.INK)
	var metres := 50
	for step: int in [50, 100, 200, 500, 1000, 2000, 5000]:
		if step * _scale <= 150.0:
			metres = step
	var ruler := Rect2(50.0, bottom - 9.0, metres * _scale, 6.0)
	draw_rect(ruler, Paper.INK)
	for i: float in [0.25, 0.75]:
		draw_rect(Rect2(ruler.position + Vector2(ruler.size.x * i, 1.5), Vector2(ruler.size.x * 0.25, 3.0)), Paper.SHEET)
	x = ruler.end.x + 10.0
	x = Paper.write(self, Vector2(x, bottom - 1.0), ["", "%d m" % metres if metres < 1000 else "%d km" % (metres / 1000)], 17)
	x = maxf(x + 34.0, 270.0)
	_draw_arrow(Vector2(x, bottom - 6.0), 0.4)
	x = Paper.write(self, Vector2(x + 14.0, bottom - 1.0), ["", "Vous"], 17) + 28.0
	var active := gps != null and gps.active
	var hint := KEYS_HINT.duplicate()
	if active:
		hint = hint.slice(0, 2) + CLEAR_HINT + hint.slice(2)
	var keys := size.x - Paper.width_of(hint, 16)
	if is_instance_valid(marked):
		_draw_parking(Vector2(x, bottom - 6.0))
		x = Paper.write(self, Vector2(x + 14.0, bottom - 1.0), ["", "Votre voiture"], 17) + 28.0
	if active and x + 90.0 < keys:
		_draw_waypoint_pin(Vector2(x, bottom - 6.0), 0.85)
		Paper.write(self, Vector2(x + 14.0, bottom - 1.0), ["", "Arrivée"], 17)
	Paper.write(self, Vector2(keys, bottom - 1.0), hint, 16)
	if teleports:
		_draw_hint(TELEPORT_HINT, _teleport_box())
	if City.paris != null:
		_draw_hint(SEARCH_HINT, _search_box(), _over_search)


## More keys are written in the upper corners of the map, because the line below it is full.
func _teleport_box() -> Rect2:
	var width := Paper.width_of(TELEPORT_HINT, 17) + 28.0
	return Rect2(size.x - width - 12.0, 12.0, width, 34.0)


func _search_box() -> Rect2:
	return Rect2(12.0, 12.0, Paper.width_of(SEARCH_HINT, 17) + 28.0, 34.0)


## This one can be clicked, too.
func _on_search(at: Vector2) -> bool:
	return City.paris != null and _search_box().has_point(at)


func _draw_hint(hint: Array[String], box: Rect2, lit := false) -> void:
	draw_rect(box, Color("ffe9a8") if lit else Paper.SHEET)
	draw_rect(box, Color(Paper.INK, 0.6), false, 1.0)
	Paper.write(self, box.position + Vector2(14.0, 23.0), hint, 17)
