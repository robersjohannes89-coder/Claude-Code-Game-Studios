// PROTOTYPE - NOT FOR PRODUCTION
shader_type spatial;
render_mode ambient_light_disabled;
// Weapons: worn edges from the curvature of the bevels, soft room reflection, baked occlusion in COLOR.
#include "res://shaders/lit.gdshaderinc"
instance uniform vec3 probe : instance_index(0) = vec3(0.08);
uniform float wear = 1.0;
instance uniform float sunv : instance_index(1) = 0.0;
#include "res://shaders/sun.gdshaderinc"
void fragment() {
	vec2 uv = UV * uv_scale;
	vec3 a = texture(tex_a, uv).rgb * tint;
	vec3 n = texture(tex_n, uv).rgb;
	float cav = clamp(dot(texture(tex_a, uv).rgb, vec3(1.07)), 0.0, 1.4); float ao = COLOR.r; float me = metal;
	// layers from the bottom up: bare steel or raw plastic at the edges, coat, scratches, finger grease, dust in the corners
	vec3 m = texture(tex_m, UV * 3.1).rgb; vec3 w = texture(tex_m, UV * 11.0 + 0.41).rgb; float grime = m.b * 0.55 + w.b * 0.45;
	float curv = length(fwidth(NORMAL)) / max(length(fwidth(VERTEX)), 0.00001) * 0.0016;
	float edge = clamp(smoothstep(0.22, 0.85, curv) * smoothstep(0.42, 0.75, m.r * 0.5 + w.g * 0.5) * wear, 0.0, 1.0) * ao;
	float chip = smoothstep(0.955, 0.985, m.r * 0.6 + w.r * 0.4) * wear * ao; float scratch = smoothstep(0.90, 0.985, w.g) * smoothstep(0.35, 0.8, m.b) * wear;
	float bare = clamp(edge * 0.8 + chip * 0.8 + scratch * 0.35, 0.0, 1.0) * detail;
	a = mix(a * mix(0.78, 1.18, grime), mix(a * 2.2 + 0.03, texture(tex_b, uv).rgb * vec3(1.25, 1.21, 1.15), metal), bare);
	float dust = (1.0 - ao) * smoothstep(0.35, 0.9, w.b) * 0.35 * detail; a = mix(a, vec3(0.16, 0.145, 0.12), dust);
	float r = clamp(n.b * rough_mul + (grime - 0.5) * 0.16 - (cav - 1.0) * 0.10 * metal - bare * 0.18 + dust * 0.4, 0.16, 0.95);
	ALBEDO = a * ao; ROUGHNESS = r; METALLIC = metal * 0.6;
	NORMAL_MAP = vec3(n.rg, 1.0); NORMAL_MAP_DEPTH = 0.7;
	vec3 wn = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec3 wr = normalize((INV_VIEW_MATRIX * vec4(reflect(-VIEW, NORMAL), 0.0)).xyz);
	float hemi = 0.45 + 0.55 * wn.y * wn.y * sign(wn.y) + 0.12;
	float soft = mix(0.10, 0.75, r);
	float env = 0.18 + 1.5 * smoothstep(0.62 - soft, 0.80 + soft * 0.4, wr.y) + 0.5 * smoothstep(0.25 + soft, 0.0, abs(wr.y - 0.12)) * step(0.0, wr.x);
	float f = 0.05 + 0.10 * metal + 0.65 * pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 5.0) + edge * 0.25;
	vec3 pb = probe * 1.9 + vec3(0.012, 0.013, 0.015);
	vec2 bd = env_brdf(r, clamp(dot(NORMAL, VIEW), 0.0, 1.0)); vec3 real = lamps_in((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, wr, r) * (mix(vec3(0.04), max(a, vec3(0.16)), metal) * bd.x + bd.y) * clamp(length(probe) * 6.0, 0.0, 1.0);
	EMISSION = real * ao + (a * pb * max(hemi, 0.12) * 1.3 + pb * env * f * (1.0 - r * 0.75)) * ao + tint * glow + ir(a, NORMAL, VIEW, VERTEX) * ao * 0.7;
	if (sunv > 0.0) { vec2 q = n.rg * 2.0 - 1.0; vec3 sn = normalize((INV_VIEW_MATRIX * vec4(NORMAL + (q.x * TANGENT + q.y * BINORMAL) * 0.5, 0.0)).xyz); EMISSION += sun_on(max(a, vec3(0.10) * metal), metal * 0.6, r, sn, normalize((INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz), sunv) * ao; }
}
