// PROTOTYPE - NOT FOR PRODUCTION
shader_type spatial;
render_mode ambient_light_disabled, cull_back;
// Hard things that stand a hundred times: trunks, stones, bricks, sandbags. Light per instance as in flora.gdshader.
#include "res://shaders/lit.gdshaderinc"
#include "res://shaders/sun.gdshaderinc"
uniform float moss = 0.0;
varying vec4 li;
varying vec3 co;
varying vec3 sn;
varying vec3 wp;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; float g = 0.55 + 0.45 * sin(TIME * 0.37 + o.x * 0.05 + o.z * 0.03);
	vec3 sw = vec3(sin(TIME * 1.1 + o.x * 0.31 + o.z * 0.23 + wp.y * 0.25), 0.0, cos(TIME * 0.9 + (o.x * 0.31 + o.z * 0.23) * 1.3)) * 0.10 * g; // the trunk goes with its leaves
	VERTEX += (vec4(sw * COLOR.b, 0.0) * MODEL_MATRIX).xyz / max(dot(MODEL_MATRIX[1].xyz, MODEL_MATRIX[1].xyz), 0.01);
	li = INSTANCE_CUSTOM; co = COLOR.rgb; sn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
void fragment() {
	vec2 uv = UV * uv_scale; vec3 a = texture(tex_a, uv).rgb * tint; vec3 n = texture(tex_n, uv).rgb; float r = clamp(n.b * rough_mul, 0.3, 1.0);
	if (moss > 0.0) { vec3 m = texture(tex_m, wp.xz * 0.37 + wp.y * 0.21).rgb; float k = smoothstep(0.55, 0.95, sn.y * 0.55 + m.b * 0.45 + m.r * 0.18 + moss * 0.30 - 0.10); a = mix(a, vec3(0.055, 0.075, 0.022) * (0.6 + 0.9 * m.g), k * 0.85); n.rg = mix(n.rg, vec2(0.5), k * 0.5); r = mix(r, 0.95, k); }
	ALBEDO = a; ROUGHNESS = r; METALLIC = metal; NORMAL_MAP = vec3(n.rg, 1.0); vec2 nm = n.rg * 2.0 - 1.0;
	vec3 gn = normalize(sn + (nm.x * (INV_VIEW_MATRIX * vec4(TANGENT, 0.0)).xyz + nm.y * (INV_VIEW_MATRIX * vec4(BINORMAL, 0.0)).xyz) * 0.7); vec3 vw = normalize(CAMERA_POSITION_WORLD - wp); float s = mix(li.a, 1.0, co.g < 0.99 ? co.g * co.g : 0.0);
	EMISSION = a * li.rgb * co.r * (0.62 + 0.38 * gn.y) * (1.0 + dot(nm, vec2(0.25, 0.45))) + sun_on(a, metal, r, gn, vw, s) + ir(a, NORMAL, VIEW, VERTEX);
}
