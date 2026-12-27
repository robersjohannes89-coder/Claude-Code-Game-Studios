// PROTOTYPE - NOT FOR PRODUCTION
shader_type spatial;
render_mode ambient_light_disabled;
#include "res://shaders/lit.gdshaderinc"
uniform sampler2D lightmap : filter_linear, repeat_disable;
void fragment() {
	vec2 uv = UV * uv_scale;
	vec3 a = texture(tex_a, uv).rgb * tint;
	vec3 n = texture(tex_n, uv).rgb;
	vec3 e = texture(lightmap, UV2).rgb; e = e * e * 4.0;
	ALBEDO = a;
	ROUGHNESS = clamp(n.b * rough_mul, 0.05, 1.0);
	vec3 nm = vec3(n.rg * 2.0 - 1.0, 0.0);
	NORMAL_MAP = vec3(n.rg, 1.0);
	// tilt-shade the baked light a little so the surface relief shows in it
	float relief = 1.0 + dot(nm.xy, vec2(0.35, 0.6));
	EMISSION = a * e * relief;
	METALLIC = metal;
}
