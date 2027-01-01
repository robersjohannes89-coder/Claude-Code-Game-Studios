// PROTOTYPE - NOT FOR PRODUCTION
shader_type sky;
// A cold morning over the front: pale sun low in the haze, a grey lid of cloud, columns of smoke over the town in the north.
global uniform vec3 sun_dir;
float h(float n) { return fract(sin(n * 91.7) * 43758.5); }
float ns(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); float n = i.x + i.y * 57.0; return mix(mix(h(n), h(n + 1.0), f.x), mix(h(n + 57.0), h(n + 58.0), f.x), f.y); }
float fb(vec2 p) { return ns(p) * 0.5 + ns(p * 2.1 + 3.0) * 0.27 + ns(p * 4.3 + 7.0) * 0.15 + ns(p * 8.9 + 1.0) * 0.08; }
void sky() {
	float e = max(EYEDIR.y, 0.0); float a = atan(EYEDIR.x, -EYEDIR.z); float s = max(dot(EYEDIR, sun_dir), 0.0);
	vec3 col = mix(vec3(0.60, 0.59, 0.57), vec3(0.27, 0.32, 0.39), smoothstep(0.0, 0.55, e)); vec2 p = EYEDIR.xz / (e + 0.16);
	float c = smoothstep(0.30, 0.80, fb(p * 1.1 + vec2(TIME * 0.004, 0.0))); col = mix(col, vec3(0.36, 0.38, 0.41), c * 0.75 * smoothstep(0.03, 0.25, e)); col *= 0.86 + 0.28 * fb(p * vec2(2.2, 3.1) + 20.0);
	col += vec3(0.95, 0.78, 0.56) * (pow(s, 7.0) * 0.38 + pow(s, 90.0) * 0.55) + vec3(3.4, 2.9, 2.2) * smoothstep(0.99955, 0.9999, s) * (1.0 - c * 0.6);
	for (int i = 0; i < 4; i++) { // smoke columns: narrow at the foot, bent by the wind
		float fi = float(i); float x0 = -0.62 + fi * 0.37 + 0.09 * sin(fi * 5.0); float w = 0.018 + e * (0.17 + 0.05 * fi); float bend = e * e * 1.1 + e * 0.12; float x = (a - x0 - bend) / w; float d = exp(-x * x) * smoothstep(0.62 - fi * 0.06, 0.05, e);
		d *= 0.45 + 0.8 * fb(vec2(a * 24.0 + fi * 9.0, e * 22.0 - TIME * 0.06)); col = mix(col, vec3(0.135, 0.13, 0.13) + 0.10 * e, clamp(d, 0.0, 1.0) * 0.80);
	}
	COLOR = mix(vec3(0.52, 0.52, 0.51), col, smoothstep(-0.02, 0.10, EYEDIR.y));
}
