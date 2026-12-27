// PROTOTYPE - NOT FOR PRODUCTION
shader_type spatial;
render_mode ambient_light_disabled, cull_disabled, shadows_disabled;
#include "res://shaders/lit.gdshaderinc"
#include "res://shaders/sun.gdshaderinc"
#include "res://shaders/vlight.gdshaderinc"
varying vec3 vl;
void vertex() { vl = textureLod(vlight, UV2, 0.0).rgb; }
void fragment() {
	vec4 t = texture(tex_a, UV);
	float cut = t.a * (1.0 + max(0.0, textureQueryLod(tex_a, UV).x) * 0.35);
	// through the telescope nothing right in front of the lens is in the way
	if (cut < 0.42 || (PROJECTION_MATRIX[1][1] < -3.0 || PROJECTION_MATRIX[1][1] > 3.0) && -VERTEX.z < 9.0) discard;
	vec3 e = vl * vl * 4.0;
	ALBEDO = t.rgb * tint; ROUGHNESS = 0.9; SPECULAR = 0.15;
	// leaves let the low sun through
	vec3 d = normalize((INV_VIEW_MATRIX * vec4(-VIEW, 0.0)).xyz); float thru = pow(clamp(dot(d, sun_dir), 0.0, 1.0), 4.0) * 1.2;
	EMISSION = t.rgb * tint * (e + e * thru * step(0.01, sun_col.r)) + ir(t.rgb * tint, NORMAL, VIEW, VERTEX);
}
