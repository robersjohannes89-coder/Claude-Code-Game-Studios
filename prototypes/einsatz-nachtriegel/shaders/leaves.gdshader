// PROTOTYPE - NOT FOR PRODUCTION
shader_type spatial;
render_mode ambient_light_disabled, cull_disabled, shadows_disabled;
#include "res://shaders/lit.gdshaderinc"
void fragment() {
	vec4 t = texture(tex_a, UV);
	float cut = t.a * (1.0 + max(0.0, textureQueryLod(tex_a, UV).x) * 0.35);
	// through the telescope nothing right in front of the lens is in the way
	if (cut < 0.42 || (PROJECTION_MATRIX[1][1] < -3.0 || PROJECTION_MATRIX[1][1] > 3.0) && -VERTEX.z < 9.0) discard;
	vec3 e = COLOR.rgb * COLOR.rgb * 4.0;
	ALBEDO = t.rgb * tint; ROUGHNESS = 0.9; SPECULAR = 0.15;
	EMISSION = t.rgb * tint * e + ir(t.rgb * tint, NORMAL, VIEW, VERTEX);
}
