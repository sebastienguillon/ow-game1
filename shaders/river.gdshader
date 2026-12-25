// The Seine: murky, with small ripples, mirroring its quays, its bridges and the sky.
shader_type spatial;
render_mode cull_back, specular_schlick_ggx;

#include "res://shaders/city_light.gdshaderinc"

uniform vec3 deep : source_color = vec3(0.215, 0.24, 0.17);

varying vec3 wpos;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float hash12(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash12(i), hash12(i + vec2(1.0, 0.0)), u.x),
		mix(hash12(i + vec2(0.0, 1.0)), hash12(i + vec2(1.0, 1.0)), u.x), u.y);
}

// Value noise + analytic gradient in one 4-hash evaluation (3x fewer hashes than finite differences).
vec3 vnoise_grad(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	vec2 du = 6.0 * f * (1.0 - f);
	float a = hash12(i);
	float b = hash12(i + vec2(1.0, 0.0));
	float c = hash12(i + vec2(0.0, 1.0));
	float d = hash12(i + vec2(1.0, 1.0));
	float k0 = a;
	float k1 = b - a;
	float k2 = c - a;
	float k3 = a - b - c + d;
	return vec3(k0 + k1 * u.x + k2 * u.y + k3 * u.x * u.y,
		du.x * (k1 + k3 * u.y), du.y * (k2 + k3 * u.x));
}

// Slope of moving ripples about `size` m long; skipped where a pixel holds several of them.
vec2 ripples(vec2 p, float size, float speed, float px) {
	float fade = 1.0 - smoothstep(0.25, 0.8, px / size);
	if (fade <= 0.001) {
		return vec2(0.0);
	}
	p /= size;
	vec2 go = vec2(TIME * speed, TIME * speed * 0.35);
	vec2 g1 = vnoise_grad(p + go).yz;
	vec2 g2 = vnoise_grad(p * 1.31 - go.yx + 17.0).yz * 1.31;
	return (g1 + g2) * fade;
}

void fragment() {
	vec2 p = wpos.xz;
	float px = max(length(dFdx(p)), length(dFdy(p)));
	// Gusts leave some places calmer than others.
	float gust = 0.55 + 0.75 * vnoise(p * 0.021 + TIME * 0.03);
	vec2 g = ripples(p, 5.5, 0.16, px) * 0.020 + ripples(p, 1.7, 0.5, px) * 0.035 + ripples(p, 0.55, 1.1, px) * 0.040;
	vec3 n = normalize(vec3(-g.x * gust, 1.0, -g.y * gust));
	vec3 ray = normalize(wpos - CAMERA_POSITION_WORLD);
	vec3 d = reflect(ray, n);
	d.y = abs(d.y) + 0.01;
	vec3 dn = normalize(d);
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	ALBEDO = deep * (0.9 + 0.2 * vnoise(p * 0.05));
	ROUGHNESS = 0.07;
	SPECULAR = 0.5;
	vec3 at = vec3(p.x, wpos.y - city_ground_at(p), p.y);
	vec4 sky;
	vec4 sun;
	city_volumes(vec3(at.x, 0.0, at.z), vec3(0.0, 1.0, 0.0), sky, sun);
	IRRADIANCE = vec4(city_irradiance(vec3(at.x, 0.0, at.z), sky, sun, vec3(0.0, 1.0, 0.0)), 1.0);
	float dist = -VERTEX.z;
	vec3 refl = city_sky(dn, 1.5 + log2(1.0 + (0.01 + px * 0.02) * 200.0));
	if (dist < 260.0) {
		vec3 mir = city_mirror(at - vec3(0.0, 1.2, 0.0), vec3(0.0, 1.0, 0.0), dn, 0.01 + px * 0.02);
		refl = mix(mir, refl, smoothstep(180.0, 260.0, dist));
	}
	RADIANCE = vec4(refl, 1.0);
}
