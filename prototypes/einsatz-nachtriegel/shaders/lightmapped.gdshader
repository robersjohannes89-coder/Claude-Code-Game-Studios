// PROTOTYPE - NOT FOR PRODUCTION
shader_type spatial;
render_mode ambient_light_disabled;
#include "res://shaders/lit.gdshaderinc"
#include "res://shaders/dim.gdshaderinc"
#include "res://shaders/sun.gdshaderinc"
uniform sampler2D lightmap : filter_linear, repeat_disable;
varying vec3 wn;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = NORMAL; }
void fragment() {
	vec2 uv = UV * uv_scale;
	vec3 a = texture(tex_a, uv).rgb * tint;
	vec3 n = texture(tex_n, uv).rgb; n.b = clamp(n.b * rough_mul, 0.05, 1.0); float me = metal;
	layers(a, n, me, flat_uv(wp, wn), wp.y, wn.y, 1.0);
	vec3 e = baked(texture(lightmap, UV2), wn);
	ALBEDO = a; ROUGHNESS = n.b; METALLIC = me;
	vec3 nm = vec3(n.rg * 2.0 - 1.0, 0.0);
	NORMAL_MAP = vec3(n.rg, 1.0);
	// tilt-shade the baked light a little so the surface relief shows in it
	float relief = 1.0 + dot(nm.xy, vec2(0.35, 0.6));
	vec3 gn = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz + nm.x * 0.35 * (INV_VIEW_MATRIX * vec4(TANGENT, 0.0)).xyz + nm.y * 0.35 * (INV_VIEW_MATRIX * vec4(BINORMAL, 0.0)).xyz);
	vec3 vw = normalize(CAMERA_POSITION_WORLD - wp);
	EMISSION = a * e * relief * (1.0 - me * 0.6) + mirror(a, me, ROUGHNESS, wp, gn, vw, e) + ir(a, NORMAL, VIEW, VERTEX);
	if (sun_col.r > 0.0) EMISSION += sun_glare(a, me, ROUGHNESS, gn, vw) * in_sun(e, wn);
}
