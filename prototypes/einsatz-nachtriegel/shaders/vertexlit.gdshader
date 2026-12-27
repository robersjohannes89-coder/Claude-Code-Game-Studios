// PROTOTYPE - NOT FOR PRODUCTION
shader_type spatial;
render_mode ambient_light_disabled;
#include "res://shaders/lit.gdshaderinc"
void fragment() {
	vec2 uv = UV * uv_scale;
	vec3 a = texture(tex_a, uv).rgb * tint;
	vec3 n = texture(tex_n, uv).rgb;
	vec3 e = COLOR.rgb * COLOR.rgb * 4.0;
	ALBEDO = a * (glow > 0.0 ? 0.3 : 1.0);
	ROUGHNESS = clamp(n.b * rough_mul, 0.05, 1.0);
	NORMAL_MAP = vec3(n.rg, 1.0);
	METALLIC = metal;
	float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 4.0) * (1.0 - ROUGHNESS);
	EMISSION = a * e * (1.0 + metal * 0.6) + e * f * 0.6 + tint * glow;
}
