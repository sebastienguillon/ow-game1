class_name Minimap
extends Control
## The city around the player, rotated so the camera looks up. CityMap uses the
## same plan and symbols at a different scale with north at the top.
## The map itself is drawn by minimap.gdshader from a texture with one pixel per
## city block, or in Paris from a plan with one pixel for 2 m. This script only draws the dots and GPS route on top.

const PX_PER_M := 0.55
const ZONE_COLORS := [        # in the order of City.Zone
	Color(0.27, 0.29, 0.34), Color(0.31, 0.31, 0.34), Color(0.34, 0.35, 0.32),
	Color(0.33, 0.31, 0.27), Color(0.24, 0.42, 0.22),
]
const CAR := Color(0.9, 0.9, 0.9, 0.85)
const MY_CAR := Color(0.3, 0.6, 1.0)
const ROUTE_COLOR := Color(0.84, 0.28, 0.98)
const ROUTE_OUTLINE := Color(0.07, 0.10, 0.14, 0.92)
const ROUTE_DASH := Color(0.84, 0.28, 0.98, 0.78)

var center := Vector3.ZERO
var view_yaw := 0.0
var heading_yaw := 0.0
var driving := false
var traffic: Array[AIDriver] = []
var marked: Vehicle            ## The player's parked car.
var gps: GpsRouter             ## Active GPS router (optional).
var _map: ColorRect
var _mat: ShaderMaterial
var _dot: GradientTexture2D


func _ready() -> void:
	_mat = ShaderMaterial.new()
	_mat.shader = preload("res://shaders/minimap.gdshader")
	if City.paris == null:
		var side := City.half_blocks * 2
		var img := Image.create_from_data(side, side, false, Image.FORMAT_R8, City.zone_map())
		_mat.set_shader_parameter("zones", ImageTexture.create_from_image(img))
	else:
		_mat.set_shader_parameter("plan", City.paris.plan)
		_mat.set_shader_parameter("plan_area", Vector4(City.paris.corner.x, City.paris.corner.y, 1.0 / City.paris.size.x, 1.0 / City.paris.size.y))
	_mat.set_shader_parameter("half_blocks", float(City.half_blocks))
	_mat.set_shader_parameter("coast", City.coast)
	_mat.set_shader_parameter("zone_colors", PackedColorArray(ZONE_COLORS))
	_map = ColorRect.new()
	_map.material = _mat
	_map.show_behind_parent = true
	_map.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_map.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_map)
	_dot = GradientTexture2D.new()
	_dot.width = 16
	_dot.height = 16
	_dot.fill = GradientTexture2D.FILL_RADIAL
	_dot.fill_from = Vector2(0.5, 0.5)
	_dot.fill_to = Vector2(1.0, 0.5)
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.75, 1.0])
	g.colors = PackedColorArray([Color.WHITE, Color.WHITE, Color(1.0, 1.0, 1.0, 0.0)])
	_dot.gradient = g


## Call after changing the variables above.
func refresh(pixels_per_metre := PX_PER_M) -> void:
	_mat.set_shader_parameter("center", Vector2(center.x, center.z))
	_mat.set_shader_parameter("yaw", view_yaw)
	_mat.set_shader_parameter("meters", size / pixels_per_metre)
	queue_redraw()


func _draw_traffic(c: float, s: float) -> void:
	var mid := size * 0.5
	for ai in traffic:
		var x := ai.pos.x - center.x
		var z := ai.pos.z - center.z
		var px := x * c - z * s
		var py := x * s + z * c
		if absf(px) < mid.x and absf(py) < mid.y:
			draw_texture_rect(_dot, Rect2(mid.x + px - 3.0, mid.y + py - 3.0, 6.0, 6.0), false, CAR)


func _draw_arrow(at: Vector2, angle: float, factor := 1.0) -> void:
	draw_set_transform(at, angle, Vector2.ONE * factor)
	var arrow := PackedVector2Array([Vector2(0.0, -11.0), Vector2(7.0, 7.0), Vector2(0.0, 3.0), Vector2(-7.0, 7.0)])
	draw_colored_polygon(arrow, MenuStyle.ACCENT)
	arrow.append(arrow[0])
	draw_polyline(arrow, Color(0.0, 0.0, 0.0, 0.8), 1.5)
	draw_set_transform(Vector2.ZERO)


func _draw_waypoint_pin(at: Vector2, factor := 1.0) -> void:
	draw_circle(at, 13.5 * factor, Color(ROUTE_COLOR, 0.26), true, -1.0, true)
	draw_circle(at, 8.5 * factor, ROUTE_OUTLINE, true, -1.0, true)
	draw_circle(at, 6.0 * factor, ROUTE_COLOR, true, -1.0, true)
	draw_circle(at, 2.4 * factor, Color("f6f5ea"), true, -1.0, true)


func _draw_dashed(a: Vector2, b: Vector2, color: Color, width: float, dash := 7.0, gap := 5.0) -> void:
	var diff := b - a
	var total := diff.length()
	if total < 1.0:
		return
	var dir := diff / total
	var d := 0.0
	var step := dash + gap
	while d < total:
		var p0 := a + dir * d
		var p1 := a + dir * minf(d + dash, total)
		draw_line(p0, p1, ROUTE_OUTLINE, width + 2.0, true)
		draw_line(p0, p1, color, width, true)
		d += step


## Liang-Barsky clip of segment (a, b) against `rect`. Returns [p0, p1] or [].
static func _clip_segment(a: Vector2, b: Vector2, rect: Rect2) -> Array:
	var dx := b.x - a.x
	var dy := b.y - a.y
	var t0 := 0.0
	var t1 := 1.0
	var p := [-dx, dx, -dy, dy]
	var q := [a.x - rect.position.x, rect.end.x - a.x, a.y - rect.position.y, rect.end.y - a.y]
	for i in 4:
		var pi: float = p[i]
		var qi: float = q[i]
		if absf(pi) < 1e-6:
			if qi < 0.0:
				return []
		else:
			var t := qi / pi
			if pi < 0.0:
				if t > t1:
					return []
				if t > t0:
					t0 = t
			else:
				if t < t0:
					return []
				if t < t1:
					t1 = t
	return [a + Vector2(dx, dy) * t0, a + Vector2(dx, dy) * t1]


func _to_minimap(w: Vector2, mid: Vector2, c: float, s: float) -> Vector2:
	var x := w.x - center.x
	var z := w.y - center.z
	return Vector2(mid.x + x * c - z * s, mid.y + x * s + z * c)


func _draw_minimap_route(mid: Vector2, c: float, s: float) -> void:
	if gps == null or not gps.active or gps.points.size() < 2:
		return
	var pts := gps.points
	var n := pts.size()
	var bounds := Rect2(Vector2.ZERO, size).grow(12.0)

	# Collect contiguous visible polyline spans starting from the player's projected route point.
	var spans: Array[PackedVector2Array] = []
	var run := PackedVector2Array()
	var prev := _to_minimap(gps.progress_point, mid, c, s)
	var start_i := clampi(gps.progress_index + 1, 1, n - 1)
	for i in range(start_i, n):
		var cur := _to_minimap(pts[i], mid, c, s)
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

	for span in spans:
		if span.size() >= 2:
			draw_polyline(span, ROUTE_OUTLINE, 7.5, true)
	for span in spans:
		if span.size() >= 2:
			draw_polyline(span, ROUTE_COLOR, 4.5, true)

	# Off-road dashed connector from player to road start (when walking inside a park/plaza).
	if gps.off_route_distance > 12.0:
		var start_px := _to_minimap(gps.progress_point, mid, c, s)
		var conn := _clip_segment(mid, start_px, bounds)
		if not conn.is_empty():
			_draw_dashed(conn[0], conn[1], ROUTE_DASH, 2.5, 6.0, 5.0)

	# Off-road dashed connector from road end to exact destination pin.
	var end_w := pts[n - 1]
	if end_w.distance_to(gps.destination) > 10.0:
		var end_px := _to_minimap(end_w, mid, c, s)
		var dest_px := _to_minimap(gps.destination, mid, c, s)
		var tail := _clip_segment(end_px, dest_px, bounds)
		if not tail.is_empty():
			_draw_dashed(tail[0], tail[1], ROUTE_DASH, 2.5, 6.0, 5.0)


func _draw_minimap_destination(mid: Vector2, c: float, s: float) -> void:
	if gps == null or not gps.active:
		return
	var dp := _to_minimap(gps.destination, mid, c, s)
	var inner := Rect2(Vector2.ONE * 10.0, size - Vector2.ONE * 20.0)
	if inner.has_point(dp):
		_draw_waypoint_pin(dp, 0.85)
	else:
		var rim := dp.clamp(inner.position, inner.end)
		draw_circle(rim, 7.0, ROUTE_OUTLINE, true, -1.0, true)
		draw_circle(rim, 4.8, ROUTE_COLOR, true, -1.0, true)
		draw_circle(rim, 1.8, Color("f6f5ea"), true, -1.0, true)


func _draw() -> void:
	var mid := size * 0.5
	var c := cos(view_yaw) * PX_PER_M
	var s := sin(view_yaw) * PX_PER_M
	_draw_minimap_route(mid, c, s)
	_draw_traffic(c, s)
	if marked != null and is_instance_valid(marked):
		var d := marked.global_position - center
		var at := (mid + Vector2(d.x * c - d.z * s, d.x * s + d.z * c)).clamp(Vector2(8.0, 8.0), size - Vector2(8.0, 8.0))
		draw_texture_rect(_dot, Rect2(at - Vector2(5.0, 5.0), Vector2(10.0, 10.0)), false, MY_CAR)
	_draw_minimap_destination(mid, c, s)
	_draw_arrow(mid, view_yaw - heading_yaw)
	# North marker on the rim
	var np := mid + Vector2(0.0, -1.0).rotated(view_yaw) * (minf(mid.x, mid.y) - 12.0)
	draw_texture_rect(_dot, Rect2(np - Vector2(9.0, 9.0), Vector2(18.0, 18.0)), false, Color(0.0, 0.0, 0.0, 0.6))
	draw_string(ThemeDB.fallback_font, np + Vector2(-5.0, 5.0), "N", HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color.WHITE)
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.0, 0.0, 0.0, 0.7), false, 3.0)
