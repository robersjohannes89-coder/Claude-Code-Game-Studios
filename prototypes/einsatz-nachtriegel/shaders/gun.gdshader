// PROTOTYPE - NOT FOR PRODUCTION
shader_type spatial;
render_mode ambient_light_disabled;
// Weapons: worn edges from the curvature of the bevels, soft room reflection, baked occlusion in COLOR.
#include "res://shaders/lit.gdshaderinc"
instance uniform vec3 probe = vec3(0.08);
uniform float wear = 1.0;
varying vec3 lp;
float h3(vec3 p) { return fract(sin(dot(p, vec3(12.99, 78.23, 37.72))) * 43758.5); }
float n3(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y),
		mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z); }
void vertex() { lp = VERTEX; }
void fragment() {
	vec2 uv = UV * uv_scale;
	vec3 a = texture(tex_a, uv).rgb * tint;
	vec3 n = texture(tex_n, uv).rgb;
	float ao = COLOR.r;
	float curv = length(fwidth(NORMAL)) / max(length(fwidth(VERTEX)), 0.00001) * 0.0016;
	float grime = n3(lp * 60.0) * 0.6 + n3(lp * 210.0) * 0.4;
	float edge = clamp(smoothstep(0.25, 0.9, curv) * smoothstep(0.38, 0.72, grime) * wear, 0.0, 1.0) * ao;
	float scratch = smoothstep(0.80, 0.86, n3(lp * vec3(340.0, 340.0, 34.0))) * smoothstep(0.5, 0.75, n3(lp * 24.0)) * wear * metal;
	a = mix(a * mix(0.75, 1.2, grime), vec3(0.34, 0.33, 0.31), clamp(edge * 0.75 + scratch * 0.35, 0.0, 1.0));
	float r = clamp(n.b * rough_mul + (grime - 0.5) * 0.22 - edge * 0.15, 0.16, 0.95);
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
}
