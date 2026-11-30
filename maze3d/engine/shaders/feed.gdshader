// A wall of screens still running after three hundred years, for the grand kit's screen walls (the grandeur design's
// step 5: "a moving screen: signals, adverts, a dead executive's face"). The wall is cut into panels of `panel`
// metres, in the model's own space, so the screens of one wall show different things: rows of signals, an advert,
// a waveform, or the face of whoever ran the place, still talking; each panel changes now and then, and the odd
// one is dead. Unshaded: it lights itself.
shader_type spatial;
render_mode unshaded;
uniform vec4 albedo : source_color = vec4(0.01, 0.02, 0.03, 1.0);
uniform vec3 signal : source_color = vec3(0.15, 0.9, 0.8);
uniform vec3 advert : source_color = vec3(1.0, 0.25, 0.6);
uniform vec2 panel = vec2(1.95, 1.6);
uniform vec2 offset = vec2(0.0, 0.0);      // where in the model the first panel's corner is
uniform float energy = 1.5;
varying vec3 lp;
varying vec3 ln;
float h(vec2 q) { return fract(sin(dot(q, vec2(127.1, 311.7))) * 43758.5453); }
void vertex() { lp = VERTEX; ln = NORMAL; }

vec3 signals(vec2 p, float s) {
	float row = floor(p.y * 14.0);
	float t = TIME * (0.4 + h(vec2(row, s)) * 0.8);
	float chars = step(0.45, h(vec2(floor(p.x * 30.0 + t * 3.0 * step(0.7, h(vec2(row, 9.0)))), row)));
	float lenmask = step(p.x, 0.3 + 0.65 * h(vec2(row, s + 1.0)));
	return signal * (0.08 + chars * lenmask * step(0.25, fract(p.y * 14.0)));
}

vec3 ad(vec2 p, float s) {
	float t = TIME * 0.4 + s * 10.0;
	vec3 col = mix(advert, vec3(0.5, 0.25, 1.0), 0.5 + 0.5 * sin((p.x + p.y * 0.6) * 5.0 + t * 2.0));
	vec2 q = p - vec2(0.5, 0.58);
	float ring = smoothstep(0.03, 0.0, abs(length(q * vec2(1.0, 1.2)) - 0.22 - 0.03 * sin(t * 3.0)) - 0.015);
	return mix(col * 0.7, vec3(1.0, 0.92, 0.95), ring + step(p.y, 0.18) * step(0.5, h(vec2(floor(p.x * 12.0 - t * 3.0), 1.0))) * 0.8);
}

vec3 wave(vec2 p, float s) {
	float y = 0.5 + 0.3 * sin(p.x * 12.0 - TIME * 3.0 + s * 6.0) * sin(p.x * 3.1 + TIME * 0.7);
	float grid = step(0.96, fract(p.x * 8.0)) + step(0.94, fract(p.y * 6.0));
	return signal * (0.06 + grid * 0.12 + smoothstep(0.03, 0.0, abs(p.y - y)));
}

// A face: an oval, the eyes, a mouth that moves as it talks, all in scan lines, drifting a little.
vec3 face(vec2 p, float s) {
	vec2 q = (p - vec2(0.5 + 0.02 * sin(TIME * 0.7), 0.52)) * vec2(1.0, 0.8);
	float head = smoothstep(0.34, 0.32, length(q * vec2(1.25, 1.0)));
	float eyes = smoothstep(0.045, 0.03, length(vec2(abs(q.x) - 0.11, q.y - 0.06)));
	float talk = 0.015 + 0.02 * abs(sin(TIME * 7.0 + sin(TIME * 2.3) * 3.0));
	float mouth = smoothstep(0.012, 0.0, abs(q.y + 0.13) - talk) * step(abs(q.x), 0.09);
	vec3 skin = vec3(0.75, 0.82, 0.86) * (0.5 + 0.5 * smoothstep(-0.3, 0.3, q.y));
	vec3 col = mix(vec3(0.02, 0.05, 0.08), skin, head) * (1.0 - eyes * 0.9) * (1.0 - mouth * 0.85);
	return col * (0.8 + 0.2 * sin(p.y * 300.0));
}

void fragment() {
	vec3 a = abs(ln);
	vec2 uv = (a.z > a.x && a.z > a.y ? lp.xy : (a.x > a.y ? lp.zy : lp.xz)) - offset;
	vec2 id = floor(uv / panel);
	vec2 p = fract(uv / panel);
	float era = floor(TIME / 23.0 + h(id) * 5.0);                 // each panel changes now and then, not all at once
	float k = h(id + vec2(era, era * 0.37));
	vec3 col = k < 0.38 ? signals(p, k * 40.0) : (k < 0.66 ? ad(p, k) : (k < 0.84 ? wave(p, k) : face(p, k)));
	col *= step(0.06, h(id + vec2(5.0, 3.0)));                      // the odd panel dead
	float flick = 0.88 + 0.12 * sin(TIME * 29.0) * step(0.94, h(vec2(floor(TIME * 8.0), id.x + id.y * 7.0)));
	ALBEDO = (albedo.rgb + col * energy) * flick * (0.82 + 0.18 * sin(uv.y * 360.0));
}
