// A conveyor belt's surface (engine/belt.gd): dark rubber with slats that run the way the belt does, at its speed,
// so a moving belt reads as moving and a stopped one as stopped. Its own x runs along the belt, in metres.
shader_type spatial;

uniform float speed = 1.8;
uniform vec4 rubber : source_color = vec4(0.12, 0.12, 0.13, 1.0);
uniform vec4 slat : source_color = vec4(0.55, 0.36, 0.16, 1.0);

varying vec3 local_pos;

void vertex() {
	local_pos = VERTEX;
}

void fragment() {
	float u = fract((local_pos.x - TIME * speed) / 0.5);
	float band = smoothstep(0.78, 0.82, u) - smoothstep(0.94, 0.98, u);
	float edge = smoothstep(1.55, 1.6, abs(local_pos.z));
	ALBEDO = mix(mix(rubber.rgb, slat.rgb, band * 0.7), vec3(0.85, 0.65, 0.1), edge);
	ROUGHNESS = 0.7;
	METALLIC = 0.3;
}
