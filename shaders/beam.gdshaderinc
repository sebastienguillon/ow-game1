// The headlamps of the player's car in the tunnels of the métro (RailTunnel.shine). What is drawn there works out its own light and asks Godot for none, so their light has to be worked out, too.
uniform vec4 beam_from = vec4(0.0);                     // the middle between both, in the world, and how bright they are
uniform vec4 beam_way = vec4(0.0, 0.0, -1.0, 0.6);      // where they shine, and how far from the middle each of them is (m)
const vec3 BEAM = vec3(1.0, 0.82, 0.36);

vec3 headlamps(vec3 place, vec3 n) {                    // both in the world
	float light = 0.0;
	vec3 right = normalize(vec3(-beam_way.z, 0.0, beam_way.x));
	for (float k = -1.0; k < 1.5; k += 2.0) {
		vec3 d = place - beam_from.xyz - right * k * beam_way.w;
		float l = length(d);
		vec3 to = d / max(l, 0.01);
		float aside = dot(to, right);
		float above = to.y - beam_way.y * 0.5;                // dipped: hardly anything shines upwards
		float shape = smoothstep(0.62, 0.0, abs(aside)) * smoothstep(0.34, -0.02, above) * step(0.0, dot(to, beam_way.xyz));
		// Brightest right below the horizon, or the floor ahead, which it only grazes, would stay dark.
		float core = smoothstep(0.45, 0.0, abs(aside)) * smoothstep(0.04, -0.02, above) * smoothstep(-0.50, -0.06, above);
		light += shape * (1.0 + 3.0 * core) * (0.28 + 0.72 * max(-dot(to, n), 0.0)) / (1.0 + 0.012 * l * l);
	}
	return BEAM * light * beam_from.w;
}
