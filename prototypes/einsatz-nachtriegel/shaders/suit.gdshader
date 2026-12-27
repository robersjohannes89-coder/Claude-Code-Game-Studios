// PROTOTYPE - NOT FOR PRODUCTION
shader_type spatial;
render_mode ambient_light_disabled, cull_disabled;
global uniform float nv;
// Clothing with a real tangent-space normal map (not packed).
uniform sampler2D tex_a : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D tex_n : hint_normal, filter_linear_mipmap, repeat_enable;
uniform vec3 tint = vec3(1.0);
uniform float wound = 0.0;
instance uniform vec3 probe = vec3(0.08);
instance uniform vec3 dye = vec3(1.0);
void fragment() {
	vec3 a = texture(tex_a, UV).rgb * tint * dye;
	ALBEDO = a; ROUGHNESS = 0.88;
	NORMAL_MAP = texture(tex_n, UV).rgb;
	NORMAL_MAP_DEPTH = 1.2;
	vec3 wn = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz;
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	EMISSION = a * probe * (0.62 + 0.38 * wn.y) + probe * rim * 0.06 + (nv > 0.0 ? nv * (a * 0.9 + 0.05) * (0.35 + 0.65 * clamp(dot(NORMAL, VIEW), 0.0, 1.0)) / (1.0 + dot(VERTEX, VERTEX) * 0.022) : vec3(0.0));
}
