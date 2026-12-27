// PROTOTYPE - NOT FOR PRODUCTION
shader_type spatial;
render_mode ambient_light_disabled;
#include "res://shaders/lit.gdshaderinc"
#include "res://shaders/dim.gdshaderinc"
uniform float lum = 0.0; // pictures that shine by themselves: lit windows of the town, boards
varying vec3 wn;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = NORMAL; }
void fragment() {
	vec2 uv = UV * uv_scale;
	vec3 a = texture(tex_a, uv).rgb * tint;
	vec3 n = texture(tex_n, uv).rgb;
	vec3 e = baked(COLOR, wn);
	float on = glow > 0.0 ? texture(lamps, vec2(UV2.x, 0.5)).r : 1.0;
	ALBEDO = a * (glow > 0.0 ? 0.3 : 1.0);
	ROUGHNESS = clamp(n.b * rough_mul, 0.05, 1.0);
	NORMAL_MAP = vec3(n.rg, 1.0);
	METALLIC = metal;
	EMISSION = a * e * (1.0 - metal * 0.5) + mirror(a, metal, ROUGHNESS, wp, normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz), normalize(CAMERA_POSITION_WORLD - wp), e) + tint * glow * on + a * lum + ir(a, NORMAL, VIEW, VERTEX);
}
