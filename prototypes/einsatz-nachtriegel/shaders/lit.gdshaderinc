// PROTOTYPE - NOT FOR PRODUCTION
// Shared surface: albedo + (normal.xy, roughness) + baked irradiance.
uniform sampler2D tex_a : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D tex_n : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 tint = vec3(1.0);
uniform float uv_scale = 1.0;
uniform float rough_mul = 1.0;
uniform float metal = 0.0;
uniform float glow = 0.0;
// Night vision: an invisible lamp on the helmet, everything it reaches glows back. 0 = goggles up.
global uniform float nv;
vec3 ir(vec3 a, vec3 n, vec3 v, vec3 p) { float d2 = dot(p, p); return nv > 0.0 ? nv * (a * 0.85 + 0.03) * (0.35 + 0.65 * clamp(dot(n, v), 0.0, 1.0)) / (1.0 + d2 * 0.022) : vec3(0.0); }

#include "res://shaders/pbr.gdshaderinc"
#include "res://shaders/layers.gdshaderinc"
