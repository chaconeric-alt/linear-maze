// A window's view going by: a picture strip scrolled by `offset` (set by TravelShow each frame), with a second picture
// (`glimpse`) mixed over it by `glimpse_mix`. Unshaded: it is lit from outside.
shader_type spatial;
render_mode unshaded, cull_disabled;

uniform sampler2D strip : source_color, repeat_enable, filter_linear_mipmap;
uniform sampler2D glimpse : source_color, filter_linear;
uniform vec2 offset = vec2(0.0);
uniform float glimpse_mix = 0.0;
uniform float bright = 1.0;

void fragment() {
	vec3 c = texture(strip, UV + offset).rgb;
	vec3 g = texture(glimpse, UV).rgb;
	ALBEDO = mix(c, g, glimpse_mix) * bright;
}
