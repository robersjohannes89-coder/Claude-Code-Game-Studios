// PROTOTYPE - NOT FOR PRODUCTION
shader_type sky;
// The last hour before sunset: glow around the sun, thin clouds lit from below, trees as a dark line in the haze.
global uniform vec3 sun_dir;
float h(float n) { return fract(sin(n * 91.7) * 43758.5); }
float ns(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); float n = i.x + i.y * 57.0; return mix(mix(h(n), h(n + 1.0), f.x), mix(h(n + 57.0), h(n + 58.0), f.x), f.y); }
void sky() {
	float e = max(EYEDIR.y, 0.0); float a = atan(EYEDIR.x, EYEDIR.z); float s = max(dot(EYEDIR, sun_dir), 0.0);
	vec3 col = mix(vec3(0.85, 0.52, 0.30), vec3(0.16, 0.25, 0.42), smoothstep(0.0, 0.62, e)); col = mix(col, vec3(1.3, 0.62, 0.22), pow(s, 5.0) * 0.7);
	vec2 p = EYEDIR.xz / max(e + 0.10, 0.05); float c = ns(p * vec2(0.7, 1.6)) * 0.5 + ns(p * vec2(2.1, 4.3) + 7.0) * 0.3 + ns(p * vec2(6.0, 11.0)) * 0.2; c = smoothstep(0.46, 0.78, c) * smoothstep(0.02, 0.2, e);
	col = mix(col, mix(vec3(0.50, 0.34, 0.33), vec3(1.7, 0.85, 0.42), pow(s, 2.0)), c * 0.75);
	col += vec3(1.0, 0.55, 0.22) * (pow(s, 60.0) * 1.2 + pow(s, 900.0) * 6.0) + vec3(9.0, 5.5, 2.6) * smoothstep(0.99965, 0.9998, s);
	float t = 0.045 + 0.035 * ns(vec2(a * 7.0, 1.0)) + 0.030 * ns(vec2(a * 26.0, 4.0)) + 0.012 * ns(vec2(a * 90.0, 9.0));
	COLOR = mix(mix(vec3(0.055, 0.045, 0.040), vec3(0.75, 0.36, 0.15), pow(s, 8.0) * 0.8), col, smoothstep(-0.004, 0.006, EYEDIR.y - t));
}
