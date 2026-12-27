// PROTOTYPE - NOT FOR PRODUCTION
shader_type spatial;
// The officer's own lamp in the haze: closed form of the light scattered towards the eye along each view ray.
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, depth_test_disabled, shadows_disabled, ambient_light_disabled, fog_disabled;
uniform float power = 1.0;
uniform float far = 6.0;
uniform vec3 at = vec3(0.08, -0.08, -0.25);
void vertex() { POSITION = vec4(VERTEX.xy * 2.0, 1.0, 1.0); }
void fragment() {
	vec3 d = normalize(VIEW * -1.0); vec4 q = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, 0.5, 1.0); d = normalize(q.xyz / q.w);
	float t0 = dot(at, d); float h = max(length(at - d * t0), 0.055); float s = (atan((far - t0) / h) - atan((0.30 - t0) / h)) / h;
	float ang = acos(clamp(-d.z, 0.0, 1.0)); float cone = 1.0 - smoothstep(0.10, 0.50, ang);
	vec3 p = (INV_VIEW_MATRIX * vec4(d * 1.6, 1.0)).xyz + vec3(TIME * 0.06, TIME * 0.03, 0.0); float n = 0.8 + 0.2 * sin(p.x * 4.1 + 2.0 * sin(p.z * 3.3)) * sin(p.y * 5.0 + 1.4 * sin(p.x * 2.6));
	ALBEDO = vec3(0.90, 0.95, 1.0) * power * s * cone * n; ALPHA = 1.0;
}
