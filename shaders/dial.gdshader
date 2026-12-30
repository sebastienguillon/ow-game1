shader_type canvas_item;
// The strokes of the speedometer (Speedometer), with a dark edge that sets them off from whatever street is behind. There is no face: one sees through.
// Worked out per pixel, because dozens of smooth strokes made of triangles cost more than this one square.

uniform float top = 140.0;     // where the scale ends (km/h)
uniform float fine = 5.0;      // km/h from stroke to stroke; every second one is longer, every fourth one the longest
uniform float reach = 0.92;    // half the square, in radii of the dial

const float SWEEP = 1.5 * PI;  // Speedometer has it too

void fragment() {
	vec2 p = (UV - 0.5) * 200.0 * reach;
	float px = abs(dFdx(p.x)) + abs(dFdx(p.y));
	float r = length(p);
	float angle = atan(p.x, -p.y);

	// The angle says which stroke is the nearest.
	float n = clamp(round((angle / SWEEP + 0.5) * top / fine), 0.0, round(top / fine));
	float off = abs((n * fine / top - 0.5) * SWEEP - angle);
	float beside = off < 1.5 ? sin(off) * r : 100.0;
	bool every_fourth = mod(n, 4.0) < 0.5;
	bool every_second = mod(n, 2.0) < 0.5;
	float half_width = every_fourth ? 1.6 : (every_second ? 1.0 : 0.6);
	float from = every_fourth ? 72.0 : (every_second ? 77.0 : 81.0);
	float d = max(beside - half_width, max(r - 87.0, from - r));      // to the edge of the stroke, below 0 inside

	float stroke = clamp(0.5 - d / px, 0.0, 1.0);
	float edge = 0.75 * (1.0 - smoothstep(0.3, 3.2, d));
	COLOR = vec4(vec3(0.95, 0.94, 0.89), 1.0) * stroke + vec4(0.0, 0.0, 0.0, edge) * (1.0 - stroke);
	COLOR.rgb /= max(COLOR.a, 0.001);
}
