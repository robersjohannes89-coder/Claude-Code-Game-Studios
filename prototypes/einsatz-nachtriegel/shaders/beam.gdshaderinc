// PROTOTYPE - NOT FOR PRODUCTION
global uniform float nv;
uniform int steps = 6;
instance uniform vec4 clip = vec4(-1000.0, -1000.0, 1000.0, 1000.0); // walls of the room: x0 z0 x1 z1
instance uniform vec4 shape = vec4(0.5, 0.2, 0.8, 0.0); // half size of the source, widening, kind: 0 lamp, 1 window, 2 torch, 3 bulb
instance uniform vec4 colour : source_color = vec4(1.0);
instance uniform float power = 1.0;
varying vec3 wp;
varying flat vec3 lo;
varying flat vec3 dim;
varying flat mat3 inv;
varying flat vec3 org;
void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; inv = inverse(mat3(MODEL_MATRIX)); org = MODEL_MATRIX[3].xyz; lo = inv * (CAMERA_POSITION_WORLD - org);
	dim = vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz));
}
float dust(vec3 p) { p += vec3(TIME * 0.05, TIME * 0.03, -TIME * 0.04); return 0.82 + 0.18 * sin(p.x * 2.3 + 1.7 * sin(p.z * 1.9 + p.y)) * sin(p.y * 2.9 + 1.3 * sin(p.x * 1.6)) + 0.14 * sin(p.x * 6.1 + p.z * 4.7 + p.y * 5.3); }
float dens(vec3 l) {
	if (shape.w < 0.5) { // soft pyramid under a ceiling lamp
		float s = (0.5 - l.y) * dim.y; vec2 h = shape.xy + shape.z * s; vec2 q = abs(l.xz * dim.xz) / h;
		vec2 e = 1.0 - smoothstep(0.25, 1.0, q); return e.x * e.y * (shape.x * shape.y + 0.05) / (h.x * h.y) * smoothstep(1.0, 0.55, 0.5 - l.y);
	}
	if (shape.w < 1.5) { // slanted shaft behind a window with a cross bar
		vec2 q = abs(l.xy) * 2.0; vec2 e = 1.0 - smoothstep(0.55, 1.0, q); float bar = smoothstep(0.0, 0.10, abs(fract(l.x * shape.x + 0.5) - 0.5) + (l.z + 0.5) * 0.12);
		return e.x * e.y * bar * smoothstep(0.5, -0.4, l.z);
	}
	if (shape.w < 2.5) { // hand lamp along -Z
		float s = (0.5 - l.z) * dim.z; float r = length(l.xy * dim.xy); float h = shape.x + shape.z * s; return (1.0 - smoothstep(0.2, 1.0, r / h)) * shape.x / h * smoothstep(1.0, 0.5, 0.5 - l.z);
	}
	float r = length(l * dim) / (dim.y * 0.5); return pow(max(0.0, 1.0 - r), 2.0) * 0.6;
}
void fragment() {
	vec3 d = wp - CAMERA_POSITION_WORLD; float len = length(d); d /= len; vec3 ld = inv * d; ld += vec3(lessThan(abs(ld), vec3(1e-5))) * 1e-5;
	vec3 a = (-0.5 - lo) / ld; vec3 b = (0.5 - lo) / ld; vec3 n = min(a, b); vec3 f = max(a, b);
	float t0 = max(max(max(n.x, n.y), n.z), 0.25); float t1 = min(min(f.x, f.y), f.z);
	vec2 dd = d.xz + vec2(lessThan(abs(d.xz), vec2(1e-5))) * 1e-5; vec2 ra = (clip.xy - CAMERA_POSITION_WORLD.xz) / dd; vec2 rb = (clip.zw - CAMERA_POSITION_WORLD.xz) / dd;
	vec2 rn = min(ra, rb); vec2 rf = max(ra, rb); t0 = max(t0, max(rn.x, rn.y)); t1 = min(t1, min(rf.x, rf.y));
	if (d.y < -1e-4) t1 = min(t1, -CAMERA_POSITION_WORLD.y / d.y);
	float sum = 0.0;
	if (t1 > t0) {
		float st = (t1 - t0) / float(steps); float j = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))));
		for (int i = 0; i < steps; i++) { float t = t0 + (float(i) + j) * st; vec3 p = CAMERA_POSITION_WORLD + d * t; sum += dens(lo + ld * t) * dust(p); }
		sum *= st;
	}
#ifdef INSIDE
	sum *= 0.45; // whoever stands in the light sees less of the haze than from the dark
#endif
	ALBEDO = colour.rgb * power * (1.0 - exp(-sum)) * (1.0 - nv * 0.75); ALPHA = 1.0;
}
