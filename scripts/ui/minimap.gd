class_name Minimap
extends Control
## GTA-style minimap: the city blocks around the player, rotated so the camera
## looks up. Drawn from City data each frame (no textures).

const PX_PER_M := 0.55
const ZONE_COLORS := {
	City.Zone.DOWNTOWN: Color(0.27, 0.29, 0.34),
	City.Zone.MIDTOWN: Color(0.31, 0.31, 0.34),
	City.Zone.RESIDENTIAL: Color(0.34, 0.35, 0.32),
	City.Zone.INDUSTRIAL: Color(0.33, 0.31, 0.27),
	City.Zone.PARK: Color(0.24, 0.42, 0.22),
}

var center := Vector3.ZERO
var view_yaw := 0.0
var heading_yaw := 0.0
## [world position, color, radius px]
var blips: Array = []


func _draw() -> void:
	var s := size
	draw_rect(Rect2(Vector2.ZERO, s), Color(0.16, 0.33, 0.45))
	draw_set_transform(s * 0.5, view_yaw, Vector2(PX_PER_M, PX_PER_M))
	var reach := s.length() * 0.5 / PX_PER_M + City.BLOCK
	var c := Vector2(center.x, center.z)
	var cst := City.COAST
	draw_rect(Rect2(Vector2(-cst, -cst) - c, Vector2(cst, cst) * 2.0), Color(0.6, 0.62, 0.66))
	var b0 := City.block_of(center - Vector3(reach, 0.0, reach))
	var b1 := City.block_of(center + Vector3(reach, 0.0, reach))
	var e := City.ROAD_HALF
	for bz in range(b0.y, b1.y + 1):
		for bx in range(b0.x, b1.x + 1):
			var b := Vector2i(bx, bz)
			var zone := City.block_zone(b)
			if zone < 0:
				continue
			var r := Rect2(Vector2(bx * City.BLOCK + e, bz * City.BLOCK + e) - c, Vector2.ONE * (City.BLOCK - 2.0 * e))
			draw_rect(r, ZONE_COLORS[zone])
	var inv := 1.0 / PX_PER_M
	for bl: Array in blips:
		var p: Vector3 = bl[0]
		draw_circle(Vector2(p.x, p.z) - c, float(bl[2]) * inv, bl[1])
	# Player arrow
	var f := Vector2(-sin(heading_yaw), -cos(heading_yaw))
	var side := Vector2(-f.y, f.x)
	var pts := PackedVector2Array([f * 11.0 * inv, (-f * 7.0 + side * 7.0) * inv, -f * 3.0 * inv, (-f * 7.0 - side * 7.0) * inv])
	draw_colored_polygon(pts, Color(1.0, 0.85, 0.2))
	draw_polyline(pts + PackedVector2Array([pts[0]]), Color(0.0, 0.0, 0.0, 0.8), 1.5 * inv)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	# North marker on the rim
	var north := Vector2(0.0, -1.0).rotated(view_yaw)
	var np := s * 0.5 + north * (minf(s.x, s.y) * 0.5 - 12.0)
	draw_circle(np, 9.0, Color(0.0, 0.0, 0.0, 0.6))
	draw_string(ThemeDB.fallback_font, np + Vector2(-5.0, 5.0), "N", HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color.WHITE)
	draw_rect(Rect2(Vector2.ZERO, s), Color(0.0, 0.0, 0.0, 0.7), false, 3.0)
