// PROTOTYPE - NOT FOR PRODUCTION
shader_type spatial;
render_mode ambient_light_disabled, cull_disabled, shadows_disabled;
// Plants that stand a hundred times (scripts/scatter.gd). Light of the place comes per instance: rgb = sky light, a = share of the sun.
// COLOR: r = how open to the sky, g = how much of it stands in the sun above the others, b = sway in the wind.
#include "res://shaders/lit.gdshaderinc"
#include "res://shaders/sun.gdshaderinc"
varying vec4 li;
varying vec3 co;
varying vec3 sn;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; float ph = o.x * 0.31 + o.z * 0.23; float g = 0.55 + 0.45 * sin(TIME * 0.37 + o.x * 0.05 + o.z * 0.03);
	vec3 sw = vec3(sin(TIME * 1.1 + ph + w.y * 0.25), 0.0, cos(TIME * 0.9 + ph * 1.3)) * 0.10 * g + vec3(sin(TIME * 3.1 + w.x * 2.1 + w.z), sin(TIME * 2.7 + w.z * 2.3), cos(TIME * 3.4 + w.x)) * 0.022 * g;
	VERTEX += (vec4(sw * COLOR.b, 0.0) * MODEL_MATRIX).xyz / max(dot(MODEL_MATRIX[1].xyz, MODEL_MATRIX[1].xyz), 0.01);
	li = INSTANCE_CUSTOM; co = COLOR.rgb; sn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
void fragment() {
	vec4 t = texture(tex_a, UV); float cut = t.a * (1.0 + max(0.0, textureQueryLod(tex_a, UV).x) * 0.30);
	// through the telescope nothing right in front of the lens is in the way
	if (cut < 0.40 || abs(PROJECTION_MATRIX[1][1]) > 3.0 && -VERTEX.z < 4.0) discard;
	vec3 a = t.rgb * tint; ALBEDO = a; ROUGHNESS = 0.9; SPECULAR = 0.1;
	NORMAL = normalize((VIEW_MATRIX * vec4(sn, 0.0)).xyz);
	vec3 d = normalize((INV_VIEW_MATRIX * vec4(-VIEW, 0.0)).xyz); float s = mix(li.a, 1.0, co.g * co.g); float wrap = clamp(dot(sn, sun_dir) * 0.6 + 0.4, 0.0, 1.0);
	float thru = pow(clamp(dot(d, sun_dir), 0.0, 1.0), 4.0) * 0.9; // leaves let the low sun through
	EMISSION = a * (li.rgb * mix(0.55, 1.15, co.r * (0.75 + 0.25 * sn.y)) + sun_col * s * co.r * (wrap * 0.55 + thru)) + ir(a, NORMAL, VIEW, VERTEX);
}
