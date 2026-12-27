// PROTOTYPE - NOT FOR PRODUCTION
shader_type spatial;
render_mode ambient_light_disabled, cull_disabled;
global uniform float nv;
// Clothing with a real tangent-space normal map (not packed).
uniform sampler2D tex_a : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D tex_n : hint_normal, filter_linear_mipmap, repeat_enable;
uniform vec3 tint = vec3(1.0);
uniform float wound = 0.0;
instance uniform vec3 probe : instance_index(0) = vec3(0.08);
instance uniform vec3 dye : instance_index(2) = vec3(1.0);
instance uniform float sunv : instance_index(1) = 0.0;
global uniform float detail;
uniform sampler2D tex_m : hint_default_black, filter_linear_mipmap, repeat_enable; // dirt and wear
uniform sampler2D tex_w : hint_default_white, filter_linear_mipmap, repeat_enable; // the weave, seen up close
#include "res://shaders/sun.gdshaderinc"
void fragment() {
	vec3 a = texture(tex_a, UV).rgb * tint * dye;
	vec3 nt = texture(tex_n, UV).rgb; float ro = 0.88;
	if (detail > 0.5) {
		vec3 w = texture(tex_w, UV * 9.0).rgb; vec3 m = texture(tex_m, UV * 1.3).rgb; nt.rg += (w.rg - 0.5) * 0.9; ro = mix(0.72, 0.97, w.b);
		a *= mix(vec3(1.0), vec3(0.62, 0.55, 0.47), smoothstep(0.55, 1.0, m.b) * 0.7) * (0.92 + 0.16 * m.g);
	}
	ALBEDO = a; ROUGHNESS = ro;
	NORMAL_MAP = nt;
	NORMAL_MAP_DEPTH = 1.2;
	vec3 wn = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz;
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	EMISSION = a * probe * (0.62 + 0.38 * wn.y) + probe * rim * 0.06 + (nv > 0.0 ? nv * (a * 0.9 + 0.05) * (0.35 + 0.65 * clamp(dot(NORMAL, VIEW), 0.0, 1.0)) / (1.0 + dot(VERTEX, VERTEX) * 0.022) : vec3(0.0));
	if (sunv > 0.0) { vec2 q = nt.rg * 2.0 - 1.0; vec3 sn = normalize((INV_VIEW_MATRIX * vec4(NORMAL + (q.x * TANGENT + q.y * BINORMAL) * 0.8, 0.0)).xyz); EMISSION += sun_on(a, 0.0, 0.9, sn, normalize((INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz), sunv); }
}
