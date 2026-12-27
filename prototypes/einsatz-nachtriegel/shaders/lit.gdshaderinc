// PROTOTYPE - NOT FOR PRODUCTION
// Shared surface: albedo + (normal.xy, roughness) + baked irradiance.
uniform sampler2D tex_a : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D tex_n : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 tint = vec3(1.0);
uniform float uv_scale = 1.0;
uniform float rough_mul = 1.0;
uniform float metal = 0.0;
uniform float glow = 0.0;
