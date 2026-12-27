// PROTOTYPE - NOT FOR PRODUCTION
// The low evening sun. Its light on the building is baked; this adds its glare, and the light on everything that moves.
global uniform vec3 sun_dir; // towards the sun
global uniform vec3 sun_col; // black at night
vec3 sun_glare(vec3 a, float me, float rough, vec3 n, vec3 v) {
	vec3 h = normalize(v + sun_dir); float r2 = max(rough * rough, 0.012); r2 *= r2; float nh = max(dot(n, h), 0.0); float lh = max(dot(sun_dir, h), 0.1); float d = nh * nh * (r2 - 1.0) + 1.00001;
	return sun_col * min(r2 / (d * d) * 0.25 / (lh * lh * (rough + 0.5)), 18.0) * mix(vec3(0.04), a, me) * max(dot(n, sun_dir), 0.0);
}
vec3 sun_on(vec3 a, float me, float rough, vec3 n, vec3 v, float vis) {
	if (vis <= 0.0 || sun_col.r <= 0.0) return vec3(0.0);
	return (a * (1.0 - me * 0.8) * sun_col * max(dot(n, sun_dir), 0.0) + sun_glare(a, me, rough, n, v)) * vis;
}
// is this baked light e that of the sun?
float in_sun(vec3 e, vec3 n) { float s = dot(sun_col, vec3(0.33)) * max(dot(n, sun_dir), 0.04); return smoothstep(0.75, 1.1, dot(e, vec3(0.33)) / s); }
