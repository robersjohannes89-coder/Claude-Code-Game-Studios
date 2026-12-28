// PROTOTYPE - NOT FOR PRODUCTION
// Layered surfaces, bottom to top: bare ground (concrete, wood, steel) where the coat has chipped off, the coat itself, scratches,
// stains and dirt from the floor up, dust on everything that faces up, puddles where it rains. What goes where: data/materials.json.
// tex_m holds photographed masks: R chips, G scratches, B stains; each value is equally common, so a threshold is a share of the area.
global uniform float detail; // 0: plain surfaces for weak phones
global uniform float rain;
uniform sampler2D tex_m : hint_default_black, filter_linear_mipmap, repeat_enable;
uniform sampler2D tex_b : source_color, filter_linear_mipmap, repeat_enable;
uniform vec3 under_tint = vec3(1.0);
uniform vec4 under = vec4(1.0, 0.8, 0.0, 0.0); // repeats per metre, roughness, metal, share that is gone
uniform vec4 soil = vec4(0.0); // dirt from the floor up, stains, dust, scratches and uneven gloss
uniform float outdoor = 0.0;
vec2 flat_uv(vec3 p, vec3 n) { vec3 b = abs(n); return b.y > 0.6 ? p.xz : (b.x > b.z ? vec2(p.z, -p.y) : vec2(p.x, -p.y)); }
// q: place on the surface in metres, h: height above the floor, up: 1 = faces the sky; n: normal.xy + roughness
void layers(inout vec3 a, inout vec3 n, inout float me, vec2 q, float h, float up, float wet) { // wet: puddles only near by, from afar they would be a pattern
	if (detail < 0.5 || soil.x + soil.y + soil.z + soil.w + under.w <= 0.0) return;
	vec3 m = texture(tex_m, q * 0.31).rgb; vec3 f = texture(tex_m, q * 1.73 + 0.37).rgb; float foot = up > 0.6 ? 0.35 : exp(-h * 2.6);
	float g = clamp(soil.x * foot * smoothstep(0.1, 0.9, m.b * 0.6 + f.b * 0.4) + soil.y * smoothstep(0.62, 1.0, m.b * 0.75 + f.b * 0.25), 0.0, 0.85);
	a *= (1.0 + (f.g - 0.5) * 0.14 * soil.w) * mix(vec3(1.0), vec3(0.44, 0.38, 0.32), g);
	n.b = clamp(n.b + ((m.b - 0.5) * 0.26 + (f.g - 0.5) * 0.12) * soil.w, 0.04, 1.0); n.b = mix(n.b, 0.92, g * 0.5);
	if (under.w > 0.0) {
		float lim = 1.0 - under.w * (0.4 + 2.2 * foot); float t = m.r * 0.72 + f.r * 0.28; float c = smoothstep(lim, lim + 0.035, t);
		if (c > 0.0) {
			vec3 b = texture(tex_b, q * under.x).rgb * under_tint; float rim = smoothstep(lim - 0.03, lim, t) * (1.0 - smoothstep(lim + 0.02, lim + 0.10, t));
			a = mix(a, b, c) * (1.0 - 0.4 * rim); n.b = mix(n.b, under.y, c); me = mix(me, under.z, c); n.rg = mix(n.rg, vec2(0.5), c * 0.6);
		}
	}
	float d = soil.z * smoothstep(0.6, 0.95, up) * (0.4 + 0.6 * f.b); a = mix(a, vec3(0.26, 0.24, 0.21), d * 0.35); n.b = mix(n.b, 0.95, d * 0.6);
	if (rain * outdoor > 0.0) { float w = smoothstep(0.58, 0.74, m.b) * smoothstep(0.7, 0.95, up); w = mix(0.12, w, wet); a *= mix(0.72, 0.42, w); n.b = mix(n.b * 0.62, 0.05, w); n.rg = mix(n.rg, vec2(0.5), w * 0.92); }
}
