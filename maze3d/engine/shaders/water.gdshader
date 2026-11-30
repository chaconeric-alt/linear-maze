shader_type spatial;
// Water in a fountain (the grand kit, SPEC 2.4): still in a basin, rings spreading and a slow swell ("flow" 0), or
// falling ("flow" 1), streaked and running down. Drawn in the model's own metres, so a sheet two metres tall is not a
// stretched one a metre tall; it does not need the level's fluid, which is a level's, not a model's.
render_mode blend_mix, cull_disabled, depth_draw_opaque, specular_schlick_ggx;
uniform vec4 albedo : source_color = vec4(0.22, 0.5, 0.6, 0.6);
uniform float flow = 0.0;
uniform float energy = 0.35;
varying vec3 lp;

void vertex() {
	lp = VERTEX;
}

float hash(float n) {
	return fract(sin(n * 12.9898) * 43758.5453);
}

void fragment() {
	float t = TIME;
	float fres = pow(1.0 - clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0), 3.0);
	float glint;
	if (flow > 0.5) {
		float x = (lp.x + lp.z) * 9.0;                       // streaks across the fall
		float lane = floor(x);
		float streak = sin(x + sin(x * 0.37) * 2.0) * 0.5 + 0.5;
		float run = fract(lp.y * 1.3 + t * (1.8 + hash(lane) * 0.8) + hash(lane + 7.0));
		glint = pow(streak, 6.0) * 0.6 + smoothstep(0.82, 1.0, run) * 0.5;
	} else {
		float r = length(lp.xz);                              // rings from the middle, where the water falls
		float ring = sin(r * 7.0 - t * 3.0) * 0.5 + 0.5;
		float swell = sin(lp.x * 2.3 + t * 0.7) * sin(lp.z * 1.9 - t * 0.6);
		glint = pow(ring, 8.0) * 0.4 + swell * 0.1 + 0.1;
	}
	ALBEDO = albedo.rgb * (0.7 + glint);
	ALPHA = clamp(albedo.a + fres * 0.4 + glint * 0.3, 0.0, 0.95);
	ROUGHNESS = 0.04;
	METALLIC = 0.0;
	EMISSION = albedo.rgb * energy * (0.3 + glint);
}
