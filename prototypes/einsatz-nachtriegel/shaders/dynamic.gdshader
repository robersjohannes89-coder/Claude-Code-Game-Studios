// PROTOTYPE - NOT FOR PRODUCTION
shader_type spatial;
render_mode ambient_light_disabled;
// Moving things: people, doors, weapons. Light comes from the baked probe under them.
#include "res://shaders/lit.gdshaderinc"
instance uniform vec3 probe = vec3(0.08);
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
	METALLIC = metal;
	vec3 wq = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 wn = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz;
	float hemi = 0.62 + 0.38 * wn.y;
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	EMISSION = a * probe * hemi * (1.0 - metal * 0.4) + probe * rim * 0.05 + mirror(a, metal, ROUGHNESS, wq, normalize(wn), normalize(CAMERA_POSITION_WORLD - wq), probe) * clamp(length(probe) * 6.0, 0.0, 1.0) + vec3(0.5, 0.12, 0.06) * a * probe * sss * 0.4 + tint * glow + ir(a, NORMAL, VIEW, VERTEX);
}
