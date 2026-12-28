// PROTOTYPE - NOT FOR PRODUCTION
shader_type spatial;
render_mode ambient_light_disabled;
#include "res://shaders/lit.gdshaderinc"
#include "res://shaders/dim.gdshaderinc"
#include "res://shaders/sun.gdshaderinc"
#include "res://shaders/vlight.gdshaderinc"
uniform float lum = 0.0; // pictures that shine by themselves: lit windows of the town, boards
varying vec3 wn;
varying vec4 vl;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = NORMAL; vl = textureLod(vlight, UV2, 0.0); }
void fragment() {
	vec2 uv = UV * uv_scale;
	vec3 a = texture(tex_a, uv).rgb * tint;
	vec3 n = texture(tex_n, uv).rgb; n.b = clamp(n.b * rough_mul, 0.05, 1.0); float me = metal;
	layers(a, n, me, flat_uv(wp, wn), wp.y, wn.y, 1.0 - smoothstep(35.0, 90.0, distance(wp, CAMERA_POSITION_WORLD)));
	vec3 e = baked(vl, wn);
	float on = glow > 0.0 ? texture(lamps, vec2(COLOR.r, 0.5)).r : 1.0;
	ALBEDO = a * (glow > 0.0 ? 0.3 : 1.0); ROUGHNESS = n.b; METALLIC = me;
	NORMAL_MAP = vec3(n.rg, 1.0); vec3 nm = vec3(n.rg * 2.0 - 1.0, 0.0);
	vec3 gn = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz + nm.x * 0.35 * (INV_VIEW_MATRIX * vec4(TANGENT, 0.0)).xyz + nm.y * 0.35 * (INV_VIEW_MATRIX * vec4(BINORMAL, 0.0)).xyz); vec3 vw = normalize(CAMERA_POSITION_WORLD - wp);
	EMISSION = a * e * (1.0 + dot(nm.xy, vec2(0.35, 0.6))) * (1.0 - me * 0.5) + mirror(a, me, ROUGHNESS, wp, gn, vw, e) + tint * glow * on + a * lum + ir(a, NORMAL, VIEW, VERTEX);
	if (sun_col.r > 0.0) EMISSION += sun_glare(a, me, ROUGHNESS, gn, vw) * in_sun(e, normalize(wn));
}
