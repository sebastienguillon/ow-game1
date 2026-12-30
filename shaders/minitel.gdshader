shader_type canvas_item;
// The screen of the Minitel: 40 x 25 characters of 8 x 10 dots, each with two of eight shades of grey (see Minitel, which writes the cells).
// Dots get soft edges along the rows, because the beam doesn't stop between them, and a darker line between the rows, because it does.

uniform sampler2D cells : filter_nearest, repeat_disable;      // r: the character, g: both shades (ink + 8 * ground), b: how it is drawn
uniform sampler2D font : filter_nearest, repeat_disable;       // 16 x 16 characters
uniform float arrived = 25.0;                                  // rows of the page that are there

const ivec2 SCREEN = ivec2(320, 250);
const vec2 MARGIN = vec2(7.0, 5.0);                            // the same as in Minitel
const float SHADES[8] = float[](0.0, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90, 1.0);

const int WIDE = 1;
const int TALL = 2;
const int RIGHT_HALF = 4;
const int LOWER_HALF = 8;
const int BLINKING = 16;
const int MOSAIC = 64;


float dot_at(ivec2 p) {
	if (p.x < 0 || p.y < 0 || p.x >= SCREEN.x || p.y >= SCREEN.y || float(p.y) >= arrived * 10.0) {
		return 0.0;
	}
	ivec3 cell = ivec3(texelFetch(cells, ivec2(p.x / 8, p.y / 10), 0).rgb * 255.0 + 0.5);
	ivec2 q = ivec2(p.x % 8, p.y % 10);
	bool ink;
	if ((cell.b & MOSAIC) != 0) {
		int row = q.y < 3 ? 0 : (q.y < 7 ? 1 : 2);
		ink = (cell.r >> (row * 2 + q.x / 4) & 1) == 1;
	} else {
		if ((cell.b & WIDE) != 0) {
			q.x = q.x / 2 + ((cell.b & RIGHT_HALF) != 0 ? 4 : 0);
		}
		if ((cell.b & TALL) != 0) {
			q.y = q.y / 2 + ((cell.b & LOWER_HALF) != 0 ? 5 : 0);
		}
		ink = texelFetch(font, ivec2(cell.r % 16 * 8, cell.r / 16 * 10) + q, 0).r > 0.5;
	}
	if ((cell.b & BLINKING) != 0 && fract(TIME * 0.9) > 0.5) {
		ink = !ink;
	}
	return SHADES[ink ? cell.g & 7 : cell.g >> 3];
}


void fragment() {
	vec2 whole = vec2(SCREEN) + MARGIN * 2.0;
	vec2 p = UV * whole - MARGIN;
	float pixel = fwidth(p.y);                                 // of the player's screen, in dots
	vec2 q = p - 0.5;
	ivec2 i = ivec2(floor(q));
	vec2 to = clamp((fract(q) - 0.5) / vec2(max(pixel, 0.55), pixel) + 0.5, 0.0, 1.0);
	float light = mix(mix(dot_at(i), dot_at(i + ivec2(1, 0)), to.x), mix(dot_at(i + ivec2(0, 1)), dot_at(i + ivec2(1, 1)), to.x), to.y);
	light *= 1.0 - 0.38 * smoothstep(0.15, 0.5, abs(fract(p.y) - 0.5)) * smoothstep(0.6, 0.35, pixel);
	// What is bright lights the glass around it.
	ivec2 near = ivec2(floor(p));
	float glow = 0.0;
	for (int k = 0; k < 8; k++) {
		float turn = float(k) * 0.785398 + 0.4;
		glow += dot_at(near + ivec2(round(vec2(cos(turn), sin(turn)) * (k % 2 == 0 ? 2.2 : 4.0))));
	}
	light += glow * 0.013;
	// The tube is darker towards its corners, and those are round.
	vec2 side = UV * 2.0 - 1.0;
	light *= 1.0 - 0.16 * dot(side * side, side * side);
	vec2 edge = abs(side) * whole * 0.5 - (whole * 0.5 - 9.0);
	float out_of = length(max(edge, 0.0)) + min(max(edge.x, edge.y), 0.0) - 9.0;
	vec3 glass = vec3(0.022, 0.025, 0.027) + vec3(0.020, 0.021, 0.022) * smoothstep(0.9, -1.0, side.y + side.x * 0.3);
	COLOR = vec4(glass + vec3(0.93, 0.975, 0.985) * light, 1.0 - smoothstep(-pixel, 0.0, out_of));
}
