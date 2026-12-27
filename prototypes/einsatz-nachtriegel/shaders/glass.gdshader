// PROTOTYPE - NOT FOR PRODUCTION
shader_type spatial;
render_mode blend_mix, cull_disabled, ambient_light_disabled, shadows_disabled;
uniform float dry = 0.0; // panes between two rooms
// Night window: dark pane, a cold sheen and rain running down it.
float h(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
void fragment() {
	vec2 p = UV * vec2(70.0, 26.0);
	float c = floor(p.x); float s = h(vec2(c, 3.0));
	float y = p.y - TIME * (0.4 + s * 1.6);
	float cell = floor(y); float r = h(vec2(c, cell));
	vec2 q = vec2(fract(p.x) - 0.5 - 0.25 * sin(y * 2.0 + s * 9.0) * 0.6, fract(y) - 0.5);
	float drop = smoothstep(0.16, 0.05, length(q * vec2(1.0, 0.55))) * step(0.45, r);
	float trail = smoothstep(0.07, 0.0, abs(q.x)) * smoothstep(0.5, -0.4, q.y) * step(0.45, r) * 0.35;
	float f = pow(1.0 - abs(dot(NORMAL, VIEW)), 3.0);
	ALBEDO = vec3(0.02, 0.03, 0.045); ROUGHNESS = 0.12; SPECULAR = 0.7;
	EMISSION = vec3(0.10, 0.15, 0.24) * (0.25 + f * 0.7 + drop * 0.55 + trail * 0.6);
	if (dry > 0.5) { EMISSION = vec3(0.10, 0.12, 0.14) * (0.05 + f * 0.35); ALPHA = 0.10 + f * 0.35; ALBEDO = vec3(0.03); }
	else ALPHA = clamp(0.38 + f * 0.4 + drop * 0.15 + trail * 0.2, 0.0, 0.95);
}
