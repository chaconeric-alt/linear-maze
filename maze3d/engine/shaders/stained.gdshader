// Glass lit from behind, for the grand kit's tall windows (the grandeur design's step 5). Four looks, `look`:
// 0 a cathedral's stained glass (cells of rich colour in lead), 1 a ballroom's leaded diamonds (pale and warm),
// 2 a corporate atrium's big panes (a cool sky, bright at the top, a streak of reflection), 3 a works' wired
// glass in small panes (green-white, grimy at the foot, here and there one dark). Drawn in the model's own
// metres, so a window two storeys tall shows twice the glass, not the same glass stretched.
shader_type spatial;
render_mode unshaded, cull_disabled;
uniform int look = 0;
uniform vec3 c1 : source_color = vec3(0.75, 0.08, 0.06);
uniform vec3 c2 : source_color = vec3(0.08, 0.2, 0.8);
uniform vec3 c3 : source_color = vec3(0.95, 0.7, 0.12);
uniform vec3 c4 : source_color = vec3(0.1, 0.55, 0.25);
uniform vec3 lead : source_color = vec3(0.04, 0.035, 0.03);
uniform float energy = 1.6;
varying vec3 lp;
varying vec3 ln;
float h(vec2 q) { return fract(sin(dot(q, vec2(127.1, 311.7))) * 43758.5453); }
vec2 h2(vec2 q) { return vec2(h(q), h(q + vec2(17.3, 9.1))); }
vec3 pick(float k) { return k < 0.25 ? c1 : (k < 0.5 ? c2 : (k < 0.75 ? c3 : c4)); }
void vertex() { lp = VERTEX; ln = NORMAL; }

// The cathedral: the nearest of a jittered grid of points owns each spot; lead where two are nearly as near.
vec3 cells(vec2 uv) {
	vec2 g = uv / 0.38;
	vec2 i = floor(g);
	float d1 = 9.0, d2 = 9.0;
	vec2 own = vec2(0.0);
	for (int y = -1; y <= 1; y++) {
		for (int x = -1; x <= 1; x++) {
			vec2 c = i + vec2(float(x), float(y));
			float d = length(g - c - h2(c));
			if (d < d1) { d2 = d1; d1 = d; own = c; } else if (d < d2) { d2 = d; }
		}
	}
	vec3 col = pick(h(own + vec2(floor(uv.y / 2.2), 0.0)));
	col *= 0.75 + 0.5 * h(own * 1.7);
	return mix(lead, col, smoothstep(0.03, 0.08, d2 - d1));
}

// The ballroom: diamonds, pale and warm, a little uneven in tint.
vec3 diamonds(vec2 uv) {
	vec2 r = vec2(uv.x + uv.y, uv.y - uv.x) / 0.42;
	vec2 f = fract(r);
	float edge = min(min(f.x, 1.0 - f.x), min(f.y, 1.0 - f.y));
	vec3 col = mix(c3, vec3(1.0, 0.96, 0.86), 0.5 + 0.4 * h(floor(r)));
	return mix(lead, col, smoothstep(0.02, 0.06, edge));
}

// The atrium and the works: panes of `size`, each its own tint; the works' wired, grimy, now and then dark.
vec3 panes(vec2 uv, vec2 size, bool works) {
	vec2 g = uv / size;
	vec2 f = fract(g);
	vec2 i = floor(g);
	float edge = min(min(f.x, 1.0 - f.x) * size.x, min(f.y, 1.0 - f.y) * size.y);
	vec3 col;
	if (works) {
		col = mix(c4, vec3(0.92, 1.0, 0.9), 0.55 + 0.3 * h(i));
		vec2 wr = fract(vec2(uv.x + uv.y, uv.y - uv.x) / 0.06);
		col *= 0.88 + 0.12 * step(0.12, min(wr.x, wr.y));               // the wire in it
		col *= mix(0.45, 1.0, smoothstep(0.0, 2.5, uv.y));               // grime at the foot
		col *= step(0.08, h(i + vec2(3.0, 7.0)));                        // the odd pane boarded over
	} else {
		col = mix(c2, vec3(0.9, 0.97, 1.0), clamp(uv.y / 9.0, 0.0, 1.0)) * (0.9 + 0.2 * h(i));
		col += vec3(0.25) * smoothstep(0.96, 1.0, sin((uv.x - uv.y * 0.6) * 1.3 + i.x));    // a streak of reflection
	}
	return mix(lead, col, smoothstep(0.015, 0.04, edge));
}

void fragment() {
	vec3 a = abs(ln);
	vec2 uv = a.z > a.x && a.z > a.y ? lp.xy : (a.x > a.y ? lp.zy : lp.xz);
	vec3 col = look == 0 ? cells(uv) : (look == 1 ? diamonds(uv) : (look == 2 ? panes(uv, vec2(1.3, 1.0), false) : panes(uv, vec2(0.5, 0.4), true)));
	ALBEDO = col * energy;
}
