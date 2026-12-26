class_name CityMap
extends Minimap
## A north-up view of the whole playable area. Only redrawn on opening, resizing, navigation or GPS selection.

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
const DRAG_THRESHOLD := 6.0
const PICK_RADIUS := 18.0

var _area: Rect2
var _player: Vector2
var _player_pos: Vector3
var _street: String
var _clock: String
var _zoom := 1.0
var _scale := 1.0               # Canvas pixels per metre.
var _bold := FontVariation.new()
var _pressing := false
var _dragged := false
var _press_pos := Vector2.ZERO
var _hover_place := ""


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
	_player_pos = mini.center
	_player = Vector2(mini.center.x, mini.center.z)
	heading_yaw = mini.heading_yaw
	driving = mini.driving
	traffic = mini.traffic
	marked = mini.marked
	gps = mini.gps
	_street = hud.place_label.text
	_clock = hud.clock_label.text
	_area = Rect2(City.paris.corner, City.paris.size) if City.paris != null else Rect2().grow(City.coast)
	_pressing = false
	_dragged = false
	_hover_place = ""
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
	if not _hover_place.is_empty():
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


## Sets a GPS destination at world (x, z), or clears it if clicking directly on the active pin.
func set_waypoint_at(world_pos: Vector2, label := "") -> void:
	if gps == null or not _area.has_point(world_pos):
		return
	if gps.active and _project(gps.destination).distance_to(_project(world_pos)) < PICK_RADIUS:
		gps.clear()
		queue_redraw()
		return
	var fwd := Vector2(-sin(heading_yaw), -cos(heading_yaw))
	gps.set_destination(_player_pos, fwd, world_pos, label, driving)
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
				var hit := _place_near(mb.position)
				if not hit.is_empty():
					set_waypoint_at(hit[1], hit[0])
				else:
					set_waypoint_at(_unproject(mb.position))
			accept_event()
	elif event is InputEventMouseMotion:
		var mm := event as InputEventMouseMotion
		if mm.button_mask & MOUSE_BUTTON_MASK_LEFT:
			if _pressing and not _dragged and mm.position.distance_to(_press_pos) > DRAG_THRESHOLD:
				_dragged = true
			if _dragged or not _pressing:
				_view(at - mm.relative / _scale, _zoom)
		else:
			var hit := _place_near(mm.position)
			var hovered: String = hit[0] if not hit.is_empty() else ""
			if hovered != _hover_place:
				_hover_place = hovered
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
				var hit := _place_near(size * 0.5)
				if not hit.is_empty():
					set_waypoint_at(hit[1], hit[0])
				else:
					set_waypoint_at(at)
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
		var seg := _clip_segment(prev, cur, bounds)
		if not seg.is_empty():
			var p0: Vector2 = seg[0]
			var p1: Vector2 = seg[1]
			if run.is_empty():
				run.append(p0)
				run.append(p1)
			elif run[run.size() - 1].distance_squared_to(p0) < 1.5:
				run.append(p1)
			else:
				spans.append(run)
				run = PackedVector2Array([p0, p1])
		elif not run.is_empty():
			spans.append(run)
			run = PackedVector2Array()
		prev = cur
	if not run.is_empty():
		spans.append(run)

	var outline_w := clampf(6.5, 5.0, 8.0)
	var fill_w := clampf(3.6, 2.8, 5.0)
	for span in spans:
		if span.size() >= 2:
			draw_polyline(span, ROUTE_OUTLINE, outline_w, true)
	for span in spans:
		if span.size() >= 2:
			draw_polyline(span, ROUTE_COLOR, fill_w, true)

	# Off-road connector from player to road start when off-road.
	if gps.off_route_distance > 12.0:
		var conn := _clip_segment(_project(_player), _project(gps.progress_point), bounds)
		if not conn.is_empty():
			_draw_dashed(conn[0], conn[1], ROUTE_DASH, 2.5, 7.0, 5.0)

	# Off-road connector from road end to exact destination pin.
	var end_w := pts[n - 1]
	if end_w.distance_to(gps.destination) > 12.0:
		var tail := _clip_segment(_project(end_w), _project(gps.destination), bounds)
		if not tail.is_empty():
			_draw_dashed(tail[0], tail[1], ROUTE_DASH, 2.5, 7.0, 5.0)


func _draw() -> void:
	var bounds := Rect2(Vector2.ZERO, size)
	var player := _project(_player)
	_draw_city_route(bounds)
	if City.paris != null:
		var plan := bounds.intersection(Rect2(_project(_area.position), _area.size * _scale)).grow(-10.0)
		var places := _visible_places()
		var occupied: Array[Rect2] = []
		for place: String in places:
			occupied.append(Rect2(_project(places[place]), Vector2.ZERO).grow(7.0))
		for place: String in places:
			_draw_place(place, _project(places[place]), player, plan, occupied)
	# At city scale the traffic would be a single white cloud around the player.
	if _scale >= PX_PER_M:
		_draw_traffic(_scale, 0.0)
	if gps != null and gps.active:
		var dest_px := _project(gps.destination)
		if bounds.has_point(dest_px):
			_draw_waypoint_pin(dest_px, 1.15)
		else:
			var rim := dest_px.clamp(Vector2.ONE * 14.0, size - Vector2.ONE * 14.0)
			draw_circle(rim, 8.5, INK, true, -1.0, true)
			draw_circle(rim, 5.8, ROUTE_COLOR, true, -1.0, true)
			draw_circle(rim, 2.2, PAPER, true, -1.0, true)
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
	var hovered := text == _hover_place
	if hovered:
		draw_circle(at, 11.5, Color(ROUTE_COLOR, 0.35), true, -1.0, true)
		draw_circle(at, 8.0, ROUTE_COLOR, false, 2.0, true)
	var width := _bold.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x
	draw_circle(at, 6.0, INK, true, -1.0, true)
	draw_circle(at, 3.5, ROUTE_COLOR if hovered else PAPER, true, -1.0, true)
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
	var city_w := _bold.get_string_size(city, HORIZONTAL_ALIGNMENT_LEFT, -1, 23).x
	draw_string(_bold, Vector2(0, top + 8), city, HORIZONTAL_ALIGNMENT_LEFT, -1, 23, PAPER)
	var gps_right := size.x - 196.0
	var street_right := gps_right
	if gps != null and gps.active:
		var gps_text := "%s · %s" % [gps.destination_name, GpsRouter.format_distance(gps.remaining_distance)]
		var gps_w := minf(_bold.get_string_size(gps_text, HORIZONTAL_ALIGNMENT_LEFT, -1, 18).x, size.x * 0.36)
		var gps_x := gps_right - gps_w
		draw_circle(Vector2(gps_x - 14.0, top), 5.5, ROUTE_COLOR, true, -1.0, true)
		draw_string(_bold, Vector2(gps_x, top + 7), gps_text, HORIZONTAL_ALIGNMENT_LEFT, gps_w + 4.0, 18, PAPER)
		street_right = gps_x - 36.0
	if not _street.is_empty():
		var sep_x := city_w + 18.0
		var max_street_w := street_right - (sep_x + 18.0)
		if max_street_w > 60.0:
			draw_line(Vector2(sep_x, top - 10), Vector2(sep_x, top + 10), MenuStyle.ACCENT, 2.0)
			draw_string(font, Vector2(sep_x + 18.0, top + 7), _street, HORIZONTAL_ALIGNMENT_LEFT, max_street_w, 19, PAPER)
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
	var key_x := maxf(300.0, length + 148.0)
	_draw_arrow(Vector2(key_x, bottom), 0.4)
	draw_string(font, Vector2(key_x + 18.0, bottom + 6), "You", HORIZONTAL_ALIGNMENT_LEFT, -1, 17, PAPER)
	key_x += 68.0
	if is_instance_valid(marked):
		_car_dot(Vector2(key_x + 12.0, bottom))
		draw_string(font, Vector2(key_x + 28.0, bottom + 6), "Parked car", HORIZONTAL_ALIGNMENT_LEFT, -1, 17, PAPER)
		key_x += 128.0
	var hint := "Click: set GPS    Right-click: clear    Scroll: zoom    Drag: pan    Home: reset    M / Esc: close" \
		if (gps != null and gps.active) else \
		"Click: set GPS    Scroll: zoom    Drag: pan    Home: reset    M / Esc: close"
	var hint_w := font.get_string_size(hint, HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x
	if gps != null and gps.active and key_x + 76.0 < size.x - hint_w - 20.0:
		_draw_waypoint_pin(Vector2(key_x + 12.0, bottom), 0.85)
		draw_string(font, Vector2(key_x + 28.0, bottom + 6), "GPS", HORIZONTAL_ALIGNMENT_LEFT, -1, 17, PAPER)
	draw_string(font, Vector2(0, bottom + 6), hint, HORIZONTAL_ALIGNMENT_RIGHT, size.x, 17, PAPER)
	draw_rect(Rect2(Vector2.ZERO, size), Color(PAPER, 0.55), false, 1.0)
