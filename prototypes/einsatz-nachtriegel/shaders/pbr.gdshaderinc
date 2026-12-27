// PROTOTYPE - NOT FOR PRODUCTION
// Reflections for the baked light. The lamps of a level stand in one picture of the ceiling (ceil_tex, blurred copies for rough
// surfaces); a reflected ray is followed up to the ceiling and reads what hangs there, if it is the same room (room_tex).
global uniform sampler2D ceil_tex : filter_linear_mipmap, repeat_disable;
global uniform sampler2D room_tex : filter_nearest, repeat_disable;
global uniform vec4 ceil_rect; // origin and 1/size
global uniform float ceil_h;
vec3 lamps_in(vec3 p, vec3 r, float rough) {
	if (r.y < 0.05 || ceil_h <= 0.0) return vec3(0.0);
	float t = max(ceil_h - p.y, 0.0) / r.y; if (t > 16.0) return vec3(0.0);
	vec2 a = (p.xz - ceil_rect.xy) * ceil_rect.zw; vec2 b = (p.xz + r.xz * t - ceil_rect.xy) * ceil_rect.zw;
	float same = step(abs(textureLod(room_tex, a, 0.0).r - textureLod(room_tex, b, 0.0).r), 0.004);
	return textureLod(ceil_tex, b, log2(1.0 + rough * rough * t * 26.0)).rgb * 5.0 * same * smoothstep(16.0, 8.0, t);
}
// split-sum approximation of the GGX response: x scales F0, y is added
vec2 env_brdf(float r, float nv_) { vec4 q = r * vec4(-1.0, -0.0275, -0.572, 0.022) + vec4(1.0, 0.0425, 1.04, -0.04); float a = min(q.x * q.x, exp2(-9.28 * nv_)) * q.x + q.y; return vec2(-1.04, 1.04) * a + q.zw; }
// all the reflected light of a surface: lamps and the soft light of the room e
vec3 mirror(vec3 a, float metallic, float rough, vec3 p, vec3 n, vec3 v, vec3 e) {
	vec3 r = reflect(-v, n); vec2 b = env_brdf(rough, clamp(dot(n, v), 0.0, 1.0)); return (mix(vec3(0.04), a, metallic) * b.x + b.y) * (lamps_in(p, r, rough) + e * 0.32);
}
