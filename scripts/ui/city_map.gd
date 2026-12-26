class_name CityMap
extends Minimap
## A north-up view of the whole playable area. Only redrawn on opening, resizing or navigation.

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
}
const INK := Color("111923")
const PAPER := Color("f6f5ea")
const INSET := 0.05
const MAX_SCALE := 2.0
const ZOOM_STEP := 1.4

var _area: Rect2
var _player: Vector2
var _street: String
var _clock: String
var _zoom := 1.0
var _scale := 1.0               # Canvas pixels per metre.
var _bold := FontVariation.new()


func _ready() -> void:
	super()
	anchor_left = INSET
	anchor_top = INSET
	anchor_right = 1.0 - INSET
	anchor_bottom = 1.0 - INSET
	focus_mode = Control.FOCUS_ALL
	_bold.base_font = ThemeDB.fallback_font
	_bold.variation_embolden = 0.65
	resized.connect(_resize_map)


func open(hud: Hud) -> void:
	var mini := hud.minimap
	_player = Vector2(mini.center.x, mini.center.z)
	heading_yaw = mini.heading_yaw
	traffic = mini.traffic
	marked = mini.marked
	_street = hud.place_label.text
	_clock = hud.clock_label.text
	_area = Rect2(City.paris.corner, City.paris.size) if City.paris != null else Rect2().grow(City.coast)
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
	mouse_default_cursor_shape = CURSOR_DRAG if _zoom > 1.0 else CURSOR_ARROW
	refresh(_scale)


func _gui_input(event: InputEvent) -> void:
	var at := Vector2(center.x, center.z)
	if event is InputEventMouseButton and event.pressed:
		match event.button_index:
			MOUSE_BUTTON_WHEEL_UP: _view(at, _zoom * ZOOM_STEP, event.position - size * 0.5)
			MOUSE_BUTTON_WHEEL_DOWN: _view(at, _zoom / ZOOM_STEP, event.position - size * 0.5)
	elif event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
		_view(at - event.relative / _scale, _zoom)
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
			_: return
		accept_event()


func _project(p: Vector2) -> Vector2:
	return size * 0.5 + (p - Vector2(center.x, center.z)) * _scale


func _draw() -> void:
	var bounds := Rect2(Vector2.ZERO, size)
	var player := _project(_player)
	if City.paris != null:
		var plan := bounds.intersection(Rect2(_project(_area.position), _area.size * _scale)).grow(-10.0)
		var places := PLACES.merged(LOCAL_PLACES) if _scale >= 0.60 else PLACES
		var occupied: Array[Rect2] = []
		for place: String in places:
			occupied.append(Rect2(_project(places[place]), Vector2.ZERO).grow(7.0))
		for place: String in places:
			_draw_place(place, _project(places[place]), player, plan, occupied)
	# At city scale the traffic would be a single white cloud around the player.
	if _scale >= PX_PER_M:
		_draw_traffic(_scale, 0.0)
	var pin := player.clamp(Vector2.ONE * 24, size - Vector2.ONE * 24)
	if bounds.has_point(player):
		draw_circle(pin, 21.0, Color(INK, 0.9), true, -1.0, true)
		draw_circle(pin, 21.0, MenuStyle.ACCENT, false, 2.0, true)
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
			_car_dot(car.clamp(Vector2.ONE * 9, size - Vector2.ONE * 9))
	_draw_frame()


func _car_dot(at: Vector2) -> void:
	draw_circle(at, 9.0, INK, true, -1.0, true)
	draw_circle(at, 6.0, MY_CAR, true, -1.0, true)


func _draw_place(text: String, at: Vector2, player: Vector2, bounds: Rect2, occupied: Array[Rect2]) -> void:
	if not bounds.has_point(at):
		return
	var width := _bold.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x
	draw_circle(at, 6.0, INK, true, -1.0, true)
	draw_circle(at, 3.5, PAPER, true, -1.0, true)
	# In the overview a label can be wider than the gap between neighbouring landmarks.
	var x := clampf(at.x - width * 0.5, bounds.position.x, bounds.end.x - width)
	var below := Rect2(x, at.y + 10, width, 22)
	if below.grow(26.0).has_point(player):
		below.position.y = player.y + 26.0
	for pos: Vector2 in [below.position, Vector2(x, at.y - 32), Vector2(at.x + 10, at.y - 11), Vector2(at.x - width - 10, at.y - 11)]:
		var label := Rect2(pos, Vector2(width, 22))
		if not bounds.encloses(label) or label.grow(25).has_point(player):
			continue
		if occupied.any(func(other: Rect2) -> bool: return label.intersects(other)):
			continue
		occupied.append(label.grow(6.0))
		var baseline := pos.round() + Vector2(0, 17)
		draw_string_outline(_bold, baseline, text, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, 5, INK)
		draw_string(_bold, baseline, text, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, PAPER)
		break


func _draw_frame() -> void:
	var font := ThemeDB.fallback_font
	var top := -position.y * 0.5
	var bottom := size.y - top
	var city := "PARIS" if City.paris != null else "CITY MAP"
	draw_string(_bold, Vector2(0, top + 8), city, HORIZONTAL_ALIGNMENT_LEFT, -1, 23, PAPER)
	if not _street.is_empty():
		draw_line(Vector2(90, top - 10), Vector2(90, top + 10), MenuStyle.ACCENT, 2.0)
		draw_string(font, Vector2(108, top + 7), _street, HORIZONTAL_ALIGNMENT_LEFT, size.x - 330, 19, PAPER)
	for x in [size.x - 170, size.x - 162]:
		draw_rect(Rect2(x, top - 7, 4, 14), MenuStyle.ACCENT)
	draw_string(_bold, Vector2(size.x - 148, top + 6), "PAUSED", HORIZONTAL_ALIGNMENT_LEFT, -1, 16, MenuStyle.ACCENT)
	draw_string(_bold, Vector2(size.x - 68, top + 7), _clock, HORIZONTAL_ALIGNMENT_RIGHT, 68, 20, PAPER)

	# North, scale and marker key.
	draw_colored_polygon([Vector2(0, bottom + 8), Vector2(8, bottom - 10), Vector2(8, bottom + 3)], PAPER)
	draw_colored_polygon([Vector2(16, bottom + 8), Vector2(8, bottom - 10), Vector2(8, bottom + 3)], Color("98a9ba"))
	draw_string(_bold, Vector2(22, bottom + 6), "N", HORIZONTAL_ALIGNMENT_LEFT, -1, 17, PAPER)
	var metres := 50
	for step in [50, 100, 200, 500, 1000, 2000, 5000]:
		if step * _scale <= 150.0:
			metres = step
	var length := metres * _scale
	var units := "%d m" % metres if metres < 1000 else "%d km" % (metres / 1000)
	draw_polyline([Vector2(64, bottom - 4), Vector2(64, bottom + 4), Vector2(64 + length, bottom + 4), Vector2(64 + length, bottom - 4)], PAPER, 2.0)
	draw_string(font, Vector2(length + 78, bottom + 6), units, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, PAPER)
	_draw_arrow(Vector2(312, bottom), 0.4)
	draw_string(font, Vector2(330, bottom + 6), "You", HORIZONTAL_ALIGNMENT_LEFT, -1, 17, PAPER)
	if is_instance_valid(marked):
		_car_dot(Vector2(398, bottom))
		draw_string(font, Vector2(415, bottom + 6), "Parked car", HORIZONTAL_ALIGNMENT_LEFT, -1, 17, PAPER)
	draw_string(font, Vector2(0, bottom + 6), "Scroll to zoom       Drag to pan       Home to reset       M / Esc to close", HORIZONTAL_ALIGNMENT_RIGHT, size.x, 17, PAPER)
	draw_rect(Rect2(Vector2.ZERO, size), Color(PAPER, 0.55), false, 1.0)
