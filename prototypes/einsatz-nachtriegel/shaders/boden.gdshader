// PROTOTYPE - NOT FOR PRODUCTION
shader_type spatial;
render_mode ambient_light_disabled;
// The ground outdoors: four surfaces that run into each other. COLOR = how much of forest floor, grass, earth, rubble; light is baked per vertex.
#include "res://shaders/lit.gdshaderinc"
#include "res://shaders/dim.gdshaderinc"
#include "res://shaders/sun.gdshaderinc"
#include "res://shaders/vlight.gdshaderinc"
uniform sampler2D a0 : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D n0 : filter_linear_mipmap, repeat_enable;
uniform sampler2D a1 : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D n1 : filter_linear_mipmap, repeat_enable;
uniform sampler2D a2 : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D n2 : filter_linear_mipmap, repeat_enable;
uniform sampler2D a3 : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D n3 : filter_linear_mipmap, repeat_enable;
uniform vec4 rep = vec4(0.4, 0.35, 0.35, 0.5);
uniform vec3 t0 = vec3(1.0);
uniform vec3 t1 = vec3(1.0);
uniform vec3 t2 = vec3(1.0);
uniform vec3 t3 = vec3(1.0);
varying vec3 wn;
varying vec4 vl;
varying vec4 wt;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = NORMAL; vl = textureLod(vlight, UV2, 0.0); wt = COLOR; }
void fragment() {
	vec2 q = wp.xz; vec3 big = texture(tex_m, q * 0.043).rgb; vec3 mid = texture(tex_m, q * 0.21).rgb;
	vec2 turn = vec2(q.x * 0.8 - q.y * 0.6, q.x * 0.6 + q.y * 0.8); // a second look at another angle and size hides the repeats
	vec4 w = wt * wt; vec3 a = vec3(0.0); vec3 n = vec3(0.0); float tot = 0.0; float far = smoothstep(8.0, 45.0, distance(wp, CAMERA_POSITION_WORLD));
	float k; vec3 c;
	if (w.r > 0.004) { c = mix(texture(a0, q * rep.x).rgb, texture(a0, turn * rep.x * 0.37).rgb, 0.30 + 0.35 * far) * t0; k = w.r * (0.35 + 4.0 * dot(c, vec3(0.33)) + mid.b * 0.5); a += c * k; n += texture(n0, q * rep.x).rgb * k; tot += k; }
	if (w.g > 0.004) { c = mix(texture(a1, q * rep.y).rgb, texture(a1, turn * rep.y * 0.41).rgb, 0.30 + 0.35 * far) * t1; k = w.g * (0.35 + 4.0 * dot(c, vec3(0.33)) + mid.g * 0.5); a += c * k; n += texture(n1, q * rep.y).rgb * k; tot += k; }
	if (w.b > 0.004) { c = mix(texture(a2, q * rep.z).rgb, texture(a2, turn * rep.z * 0.39).rgb, 0.30 + 0.35 * far) * t2; k = w.b * (0.35 + 4.0 * dot(c, vec3(0.33)) + mid.r * 0.5); a += c * k; n += texture(n2, q * rep.z).rgb * k; tot += k; }
	if (w.a > 0.004) { c = mix(texture(a3, q * rep.w).rgb, texture(a3, turn * rep.w * 0.6).rgb, 0.25) * t3; k = w.a * (0.35 + 3.0 * dot(c, vec3(0.33)) + mid.b * 0.4); a += c * k; n += texture(n3, q * rep.w).rgb * k; tot += k; }
	a /= max(tot, 0.001); n /= max(tot, 0.001); a *= 0.72 + 0.50 * big.b + 0.12 * (mid.g - 0.5);
	vec3 e = baked(vl, wn); ALBEDO = a; ROUGHNESS = clamp(n.b, 0.4, 1.0); METALLIC = 0.0; SPECULAR = 0.2; NORMAL_MAP = vec3(n.rg, 1.0); vec2 nm = n.rg * 2.0 - 1.0;
	EMISSION = a * e * (1.0 + dot(nm, vec2(0.55, 0.45))) + ir(a, NORMAL, VIEW, VERTEX);
}
