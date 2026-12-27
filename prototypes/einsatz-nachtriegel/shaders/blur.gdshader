// PROTOTYPE - NOT FOR PRODUCTION
shader_type canvas_item;
// Motion blur while running: the edges stream past, the middle stays readable; turning smears sideways.
uniform sampler2D scr : hint_screen_texture, filter_linear, repeat_disable;
uniform float k = 0.0;
uniform float turn = 0.0;
void fragment() {
	vec2 p = SCREEN_UV - vec2(0.5, 0.47); float r = length(p * vec2(1.3, 1.0)); vec2 d = p * k * 0.09 * smoothstep(0.10, 0.62, r) + vec2(turn, 0.0);
	float j = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715)))); vec3 c = vec3(0.0);
	for (int i = 0; i < 9; i++) c += texture(scr, SCREEN_UV - d * ((float(i) + j) / 9.0 - 0.35)).rgb;
	COLOR = vec4(c / 9.0, 1.0);
}
