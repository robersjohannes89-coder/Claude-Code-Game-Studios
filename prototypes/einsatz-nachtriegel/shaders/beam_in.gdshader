// PROTOTYPE - NOT FOR PRODUCTION
shader_type spatial;
// Light made visible by the haze in a room. A box is drawn around the beam and the haze inside it is summed up in a few steps.
// BOTH variants come from this file: cull/depth are swapped by beams.gd when the camera stands inside the beam.
render_mode unshaded, blend_add, cull_front, depth_draw_never, depth_test_disabled, shadows_disabled, ambient_light_disabled, fog_disabled;
#define INSIDE
#include "res://shaders/beam.gdshaderinc"
