// PROTOTYPE - NOT FOR PRODUCTION
shader_type spatial;
render_mode ambient_light_disabled;
// Moving things: people, doors, weapons. Light comes from the baked probe under them.
#include "res://shaders/lit.gdshaderinc"
#include "res://shaders/sun.gdshaderinc"
instance uniform vec3 probe : instance_index(0) = vec3(0.08);
instance uniform float sunv : instance_index(1) = 0.0;
uniform float sss = 0.0;
uniform float wet = 0.0;
uniform float use_n = 1.0;
varying vec3 lp;
varying vec3 ln;
void vertex() { lp = VERTEX; ln = NORMAL; }
void fragment() {
	vec2 uv = UV * uv_scale;
	vec3 a = texture(tex_a, uv).rgb * tint;
	vec3 n = texture(tex_n, uv).rgb; float me = metal; float pore = 0.0;
	n.b = clamp(mix(0.72, n.b, use_n) * rough_mul, 0.08, 1.0); n.rg = mix(vec2(0.5), n.rg, use_n);
	if (sss > 0.0 && detail > 0.5) { vec3 p = texture(tex_b, UV * 26.0).rgb; n.rg = 0.5 + (p.rg - 0.5) * 0.55; n.b = clamp(n.b + (p.b - 0.5) * 0.3, 0.3, 1.0); } // pores
	else layers(a, n, me, flat_uv(lp, ln), lp.y, 0.0, 1.0);
	ALBEDO = a; ROUGHNESS = n.b; METALLIC = me; NORMAL_MAP = vec3(n.rg, 1.0);
	vec3 wq = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz; vec2 nm = n.rg * 2.0 - 1.0;
	vec3 wn = normalize((INV_VIEW_MATRIX * vec4(NORMAL + (nm.x * TANGENT + nm.y * BINORMAL) * 0.6, 0.0)).xyz);
	float hemi = 0.62 + 0.38 * wn.y;
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0); vec3 vw = normalize(CAMERA_POSITION_WORLD - wq);
	EMISSION = a * probe * hemi * (1.0 - me * 0.4) + probe * rim * 0.05 + mirror(a, me, ROUGHNESS, wq, wn, vw, probe) * clamp(length(probe) * 6.0, 0.0, 1.0) + vec3(0.5, 0.12, 0.06) * a * probe * sss * 0.4 + tint * glow + ir(a, NORMAL, VIEW, VERTEX)
		+ sun_on(a, me, ROUGHNESS, wn, vw, sunv) + sun_col * a * vec3(0.55, 0.14, 0.06) * sss * sunv * smoothstep(-0.45, 0.1, dot(wn, sun_dir)) * 0.35;
}
