// PROTOTYPE - NOT FOR PRODUCTION
shader_type sky;
// Low rain clouds lit by the town, with a black line of trees in front.
float h(float n) { return fract(sin(n * 91.7) * 43758.5); }
float ns(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); float n = i.x + i.y * 57.0; return mix(mix(h(n), h(n + 1.0), f.x), mix(h(n + 57.0), h(n + 58.0), f.x), f.y); }
void sky() {
	float e = EYEDIR.y; float a = atan(EYEDIR.x, EYEDIR.z);
	vec2 p = EYEDIR.xz / max(e + 0.12, 0.05);
	float c = ns(p * 1.3 + 3.0) * 0.6 + ns(p * 3.1) * 0.3 + ns(p * 7.0) * 0.1;
	vec3 col = mix(vec3(0.030, 0.026, 0.024), vec3(0.008, 0.011, 0.018), smoothstep(0.0, 0.55, e)) * (0.45 + 1.1 * c);
	float t = 0.17 + 0.07 * ns(vec2(a * 7.0, 1.0)) + 0.05 * ns(vec2(a * 26.0, 4.0)) + 0.025 * ns(vec2(a * 90.0, 9.0));
	COLOR = mix(vec3(0.0025, 0.003, 0.0035), col, smoothstep(-0.004, 0.006, e - t));
}
