// PROTOTYPE - NOT FOR PRODUCTION
shader_type spatial;
render_mode ambient_light_disabled, specular_disabled;
// Houses, walls and wrecks from far away: one surface for a whole tile. COLOR = mean colour of what stands there, light is baked per vertex as near by.
#include "res://shaders/lit.gdshaderinc"
#include "res://shaders/dim.gdshaderinc"
#include "res://shaders/sun.gdshaderinc"
#include "res://shaders/vlight.gdshaderinc"
varying vec3 wn;
varying vec4 vl;
varying vec3 al;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = NORMAL; vl = textureLod(vlight, UV2, 0.0); al = COLOR.rgb; }
void fragment() {
	vec2 q = abs(wn.y) > 0.7 ? wp.xz : vec2(wp.x + wp.z, wp.y); vec3 m = texture(tex_m, q * 0.11).rgb; vec3 b = texture(tex_m, q * 0.031 + 0.3).rgb;
	vec3 a = al * (0.70 + 0.34 * m.g + 0.34 * b.b); ALBEDO = a; ROUGHNESS = 1.0; EMISSION = a * baked(vl, wn) + ir(a, NORMAL, VIEW, VERTEX);
}
