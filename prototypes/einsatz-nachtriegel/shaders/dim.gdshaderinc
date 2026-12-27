// PROTOTYPE - NOT FOR PRODUCTION
// Lamps can be shot out. dim: how much of the baked lamp light is left at each place (0..1).
// lamps: one texel per fitting, its number is baked into COLOR of everything that glows.
uniform sampler2D dim : hint_default_white, filter_linear, repeat_disable;
uniform sampler2D lamps : hint_default_white, filter_nearest, repeat_disable;
uniform vec4 dim_rect = vec4(0.0, 0.0, 1.0, 1.0);
global uniform vec3 off_tint; // colour of the light that is left without lamps: moon or evening sky
varying vec3 wp;
vec3 baked(vec4 t, vec3 wn) {
	float k = texture(dim, (wp.xz + wn.xz * 0.35 - dim_rect.xy) * dim_rect.zw).r;
	vec3 e = t.rgb * t.rgb * 4.0;
	return k > 0.995 ? e : mix(off_tint * t.a * t.a * 4.0, e, k);
}
