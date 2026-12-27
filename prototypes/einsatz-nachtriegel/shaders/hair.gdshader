// PROTOTYPE - NOT FOR PRODUCTION
shader_type spatial;
render_mode ambient_light_disabled, cull_disabled;
// Moving things: people, doors, weapons. Light comes from the baked probe under them.
#include "res://shaders/lit.gdshaderinc"
#include "res://shaders/sun.gdshaderinc"
instance uniform float sunv : instance_index(1) = 0.0;
instance uniform vec3 probe : instance_index(0) = vec3(0.08);
uniform float sss = 0.0;
uniform float wet = 0.0;
uniform float use_n = 1.0;
void fragment() {
	vec2 uv = UV * uv_scale;
	vec3 a = texture(tex_a, uv).rgb * tint;
	vec3 n = texture(tex_n, uv).rgb;
	ALBEDO = a;
	ROUGHNESS = clamp(mix(0.72, n.b, use_n) * rough_mul, 0.08, 1.0);
	NORMAL_MAP = mix(vec3(0.5, 0.5, 1.0), vec3(n.rg, 1.0), clamp(use_n + 0.0, 0.0, 1.0));
	METALLIC = metal; ALPHA = texture(tex_a, uv).a; ALPHA_SCISSOR_THRESHOLD = 0.42;
	vec3 wn = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz;
	float hemi = 0.62 + 0.38 * wn.y;
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	EMISSION = a * probe * hemi * (1.0 + metal * 0.8) + probe * rim * (0.05 + 0.35 * (1.0 - ROUGHNESS)) + vec3(0.5, 0.12, 0.06) * a * probe * sss * 0.4 + tint * glow + ir(a, NORMAL, VIEW, VERTEX)
		+ (sunv > 0.0 ? sun_col * sunv * (a * max(dot(normalize(wn), sun_dir), 0.0) + a * 1.5 * pow(clamp(dot(normalize((INV_VIEW_MATRIX * vec4(-VIEW, 0.0)).xyz), sun_dir), 0.0, 1.0), 6.0)) : vec3(0.0));
}
