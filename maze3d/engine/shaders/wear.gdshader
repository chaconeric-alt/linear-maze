// What a place's later life left on it, laid over every surface in a worn part of a level as one more layer
// (GeometryInstance3D.material_overlay, put on by LevelWear): soot, char and embers where it burned, a tide line,
// silt, algae and mould where it flooded, moss and lichen where it was overgrown, peeling paint, rust and stains where
// it decayed. How much of each, cell by cell, comes from the level's damage map (wear_map); where the floor, the
// ceiling and the old water line are, from wear_room; shaped marks (a scorch burst, a soot plume up a wall, a leak,
// a painted sigil) from the marks. Everything is worked out from where the pixel is in the world, so it runs on
// across a wall and the desk in front of it alike, and needs no UVs or textures of the models.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled;    // (two-sided: some ceilings are seen from their backs)

uniform sampler2D wear_map : filter_linear, repeat_disable;      // r burn, g water, b growth, a decay (0 to 1)
uniform sampler2D wear_room : filter_nearest, repeat_disable;    // r floor y, g ceiling y, b the water line's y
uniform sampler2D wear_edge : filter_linear, repeat_disable;     // r how far to the nearest wall, metres
uniform vec2 wear_origin = vec2(0.0);                            // the map's corner, world x and z
uniform vec2 wear_size = vec2(1.0);                              // the map's size, world metres
uniform int mark_count = 0;
uniform vec4 mark_at[24];                                        // x, y, z (a floor or a wall's foot), size
uniform vec4 mark_kind[24];                                      // kind, the wall's outward x and z, strength
uniform bool on_thing = false;                                   // over furniture and machines, not the room's shell

float hash(vec3 q) {
	q = fract(q * 0.3183099 + 0.1);
	q *= 17.0;
	return fract(q.x * q.y * q.z * (q.x + q.y + q.z));
}
float noise(vec3 x) {
	vec3 i = floor(x);
	vec3 f = fract(x);
	f = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
	return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
float fbm(vec3 x) {
	return noise(x) * 0.5 + noise(x * 2.03) * 0.3 + noise(x * 4.37) * 0.2;
}
// the point pushed about by slow noise, so patches come out ragged and organic, never round blobs on a grid
vec3 warp(vec3 p) {
	return p + (vec3(noise(p * 0.45), noise(p * 0.45 + vec3(5.2)), noise(p * 0.45 + vec3(9.7))) - 0.5) * 2.2;
}

// layers are laid one over another, premultiplied: col and a so far, rough and emit carried with them
void lay(inout vec4 acc, inout float rough, vec3 c, float r, float alpha) {
	float al = clamp(alpha, 0.0, 1.0);
	acc.rgb = c * al + acc.rgb * (1.0 - al);
	acc.a = al + acc.a * (1.0 - al);
	rough = mix(rough, r, al);
}

void vertex() {
	VERTEX += NORMAL * 0.003;        // a hair off the surface it lies on, so the two never fight over a pixel
}

// Fire: a film of smoke over everything, heavier with height; the upper walls and the ceiling black with soot, its
// lower edge ragged in streaks, a brown halo of heat-stained paint under it; ash settled on floors and tops in drifts
// and specks; char where it faced up, in ragged patches.
void burned(inout vec4 acc, inout float rough, float b, vec3 p, vec3 n, float h, float hn) {
	float wall = 1.0 - abs(n.y);
	float up = smoothstep(0.2, 0.7, n.y);
	float down = smoothstep(-0.4, -0.8, n.y);
	float st = noise(vec3(p.x * 3.0, p.y * 0.25, p.z * 3.0)) * 0.6 + noise(vec3(p.x * 9.0, p.y * 0.6, p.z * 9.0)) * 0.4;
	lay(acc, rough, vec3(0.09, 0.08, 0.07), 0.95, (0.25 + 0.35 * hn) * b);
	float edge = 0.42 + (st - 0.5) * 0.55;
	float halo = (smoothstep(edge - 0.28, edge - 0.06, hn) - smoothstep(edge - 0.06, edge + 0.06, hn)) * wall;
	lay(acc, rough, vec3(0.32, 0.22, 0.11), 0.85, halo * b * 0.45);
	float soot = smoothstep(edge - 0.08, edge + 0.12, hn) * wall + down;
	lay(acc, rough, vec3(0.018, 0.016, 0.014), 0.97, clamp(soot, 0.0, 1.0) * b * 0.93);
	vec3 wp = warp(p * 1.3);
	float drift = smoothstep(0.42, 0.72, fbm(wp));
	lay(acc, rough, mix(vec3(0.045, 0.04, 0.036), vec3(0.3, 0.29, 0.27), drift * 0.8), 1.0, up * b * 0.8);
	lay(acc, rough, vec3(0.42, 0.41, 0.39), 1.0, smoothstep(0.86, 0.92, noise(p * 34.0)) * up * b * 0.6);
	lay(acc, rough, vec3(0.012, 0.01, 0.009), 0.9, smoothstep(0.5, 0.66, fbm(wp * 1.4 + vec3(3.1))) * up * b * 0.75);
	if (on_thing) {                               // what stood in it burned on every side: charred, blistered at the edges
		float cs = fbm(wp * 1.2 + vec3(7.0));
		lay(acc, rough, vec3(0.2, 0.13, 0.07), 0.9, (smoothstep(0.26, 0.31, cs) - smoothstep(0.31, 0.36, cs)) * wall * b * 0.6);
		lay(acc, rough, vec3(0.022, 0.018, 0.015), 0.92, smoothstep(0.31, 0.38, cs) * wall * b * 0.92);
	}
}

// Water: below the old water line brown silt, darker to the floor, algae at the foot, drips running down from the
// line; the line itself a dark wavy band with a pale crust on it; above it mould, in clusters thickest near the line.
void flooded(inout vec4 acc, inout float rough, float wv, vec3 p, vec3 n, float h, float d, float dep) {
	float wall = 1.0 - abs(n.y);
	float edge = d + (noise(vec3(p.x * 2.0, 0.0, p.z * 2.0)) - 0.5) * 0.1 + (noise(vec3(p.x * 9.0, 0.0, p.z * 9.0)) - 0.5) * 0.03;
	float below = 1.0 - smoothstep(-0.02, 0.02, edge);
	float deep = clamp(-edge / max(dep, 0.3), 0.0, 1.0);
	lay(acc, rough, mix(vec3(0.3, 0.25, 0.16), vec3(0.13, 0.11, 0.07), deep), 0.25, below * wv * (0.55 + 0.25 * deep));
	float drip = smoothstep(0.6, 0.82, noise(vec3(p.x * 11.0, p.y * 0.5, p.z * 11.0))) * (1.0 - smoothstep(0.0, 0.5, -edge)) * wall * below;
	lay(acc, rough, vec3(0.1, 0.075, 0.045), 0.4, drip * wv * 0.7);
	float algae = (1.0 - smoothstep(0.0, 0.5, h)) * smoothstep(0.45, 0.65, fbm(warp(p * 2.0))) * below;
	lay(acc, rough, vec3(0.07, 0.15, 0.04), 0.7, algae * wv * 0.8);
	lay(acc, rough, vec3(0.16, 0.12, 0.07), 0.6, (1.0 - smoothstep(0.0, 0.35, -edge)) * below * wall * wv * 0.6);
	lay(acc, rough, vec3(0.08, 0.055, 0.03), 0.7, (1.0 - smoothstep(0.05, 0.09, abs(edge))) * wv * 0.95);
	lay(acc, rough, vec3(0.46, 0.43, 0.36), 0.95, (smoothstep(0.085, 0.095, edge) - smoothstep(0.11, 0.16, edge)) * wv * 0.3 * wall);
	float mould = smoothstep(0.6, 0.72, fbm(warp(p * 3.0) + vec3(11.0)) + 0.3 * (1.0 - smoothstep(0.0, 0.7, edge)) - 0.12) * step(0.12, edge);
	lay(acc, rough, vec3(0.06, 0.075, 0.045), 0.95, mould * (0.55 + 0.45 * noise(p * 22.0)) * wv * 0.7);
}

// Growth: moss on what faces up, thickest near the walls and in the corners, creeping up the foot of the walls in a
// ragged fringe; damp darkening low down; a few lichen rosettes on the walls.
void overgrown(inout vec4 acc, inout float rough, float g, vec3 p, vec3 n, float h, float near) {
	float wall = 1.0 - abs(n.y);
	float up = smoothstep(0.3, 0.85, n.y);
	vec3 wp = warp(p * 1.1);
	lay(acc, rough, vec3(0.03, 0.035, 0.02), 0.9, (1.0 - smoothstep(0.0, 1.5, h)) * g * 0.35);
	float fringe = 1.0 - smoothstep(0.0, 1.1, h + (fbm(vec3(p.x * 1.5, p.y * 0.3, p.z * 1.5)) - 0.5) * 1.4);
	float bias = 0.35 * (1.0 - smoothstep(0.5, 4.0, near)) - 0.1;
	float moss = smoothstep(0.38, 0.6, fbm(wp) + bias + 0.05 * g) * clamp(up + wall * fringe, 0.0, 1.0);
	vec3 mc = mix(vec3(0.045, 0.085, 0.02), vec3(0.12, 0.17, 0.04), fbm(p * 6.0)) * (0.75 + 0.5 * noise(p * 18.0));
	lay(acc, rough, mc, 1.0, moss * g * 0.9);
	float lichen = smoothstep(0.88, 0.9, noise(p * 3.2 + vec3(2.0))) * smoothstep(0.4, 0.8, noise(p * 25.0)) * wall;
	lay(acc, rough, vec3(0.5, 0.53, 0.34), 0.9, lichen * g * 0.8);
}

// Decay: paint flaking off the walls in clusters, rust running down, grime at the foot, water rings on the ceiling.
void decayed(inout vec4 acc, inout float rough, float dc, vec3 p, vec3 n, float h, float hn) {
	float wall = 1.0 - abs(n.y);
	float band = smoothstep(0.05, 0.2, hn) * (1.0 - smoothstep(0.85, 0.98, hn));
	float cluster = smoothstep(0.55, 0.7, fbm(warp(p * 0.5) + vec3(13.0)));
	float flake = noise(p * 7.0);
	lay(acc, rough, vec3(0.06, 0.05, 0.045), 0.8, (smoothstep(0.55, 0.58, flake) - smoothstep(0.6, 0.63, flake)) * cluster * wall * band * dc * 0.7);
	lay(acc, rough, vec3(0.4, 0.38, 0.35), 0.9, smoothstep(0.6, 0.63, flake) * cluster * wall * band * dc * 0.6);
	float rust = smoothstep(0.68, 0.9, noise(vec3(p.x * 7.0, p.y * 0.35, p.z * 7.0))) * wall * smoothstep(0.3, 0.95, hn);
	lay(acc, rough, vec3(0.26, 0.12, 0.05), 0.7, rust * dc * 0.4);
	lay(acc, rough, vec3(0.07, 0.055, 0.04), 0.9, (1.0 - smoothstep(0.0, 0.6, h)) * dc * 0.3);
	float ring = fbm(warp(p * 0.7) + vec3(1.0));
	float stain = (smoothstep(0.58, 0.6, ring) - smoothstep(0.6, 0.64, ring)) * smoothstep(-0.4, -0.8, n.y);
	lay(acc, rough, vec3(0.3, 0.22, 0.12), 0.8, stain * dc * 0.5);
	lay(acc, rough, vec3(0.3, 0.24, 0.15), 0.8, smoothstep(0.6, 0.7, ring) * smoothstep(-0.4, -0.8, n.y) * dc * 0.18);
}

// The shaped marks, each projected on to whatever is there, a floor and the legs of a chair alike.
void marks(inout vec4 acc, inout float rough, inout vec3 emit, vec3 p, vec3 n, float ceil_y) {
	for (int i = 0; i < mark_count; i++) {
		vec4 at = mark_at[i];
		vec4 k = mark_kind[i];
		float s = at.w;
		vec3 q = p - at.xyz;
		int kind = int(k.x + 0.5);
		if (kind == 1) {                                   // scorch: a burst on the floor where a fire started
			float r = length(q.xz) / s + (fbm(p * 1.6) - 0.5) * 0.45;
			float m = (1.0 - smoothstep(0.3, 1.0, r)) * (1.0 - smoothstep(0.0, 1.6, q.y)) * k.w;
			lay(acc, rough, mix(vec3(0.3, 0.19, 0.09), vec3(0.012, 0.01, 0.009), smoothstep(0.95, 0.55, r)), 0.95, m);
			float ash = smoothstep(0.78, 0.82, noise(p * 7.0)) * (1.0 - smoothstep(0.2, 0.6, r));
			lay(acc, rough, vec3(0.42, 0.41, 0.4), 1.0, ash * m * 0.7);
			emit += vec3(1.0, 0.3, 0.04) * smoothstep(0.88, 0.96, noise(p * 11.0)) * (1.0 - smoothstep(0.1, 0.5, r)) * m * 3.0;
		} else if (kind == 2 || kind == 3) {               // soot up a wall from a fire against it; a leak's stain down one
			vec2 out_d = k.yz;
			vec2 along_d = vec2(-out_d.y, out_d.x);
			float t = dot(q.xz, along_d) / s;
			float depth = dot(q.xz, out_d);
			float reach = (1.0 - smoothstep(0.0, 2.2, depth)) * step(-0.4, depth);
			if (kind == 2) {
				float hh = q.y / max(ceil_y - at.y, 1.0);
				float wob = (noise(vec3(t * 2.5, q.y * 0.9, float(i))) - 0.5) * 0.5;
				float wid = 0.62 * pow(clamp(1.0 - hh * 0.75, 0.0, 1.0), 0.8) + wob;
				float m = (1.0 - smoothstep(wid - 0.15, wid + 0.05, abs(t))) * step(-0.2, q.y) * reach;
				float top = (1.0 - smoothstep(0.0, 1.4 * s, length(q.xz))) * smoothstep(-0.6, -0.9, n.y) * step(ceil_y - 0.6, p.y) * step(p.y, ceil_y + 0.3);
				lay(acc, rough, vec3(0.014, 0.012, 0.01), 0.97, max(m, top) * k.w);
			} else {
				float dn = ceil_y - p.y;
				float streak = smoothstep(0.45, 0.8, noise(vec3(t * 6.0, p.y * 0.35, float(i))) + 0.4 - dn * 0.18);
				float m = streak * (1.0 - smoothstep(0.55, 0.75, abs(t))) * reach * step(p.y, ceil_y + 0.3);
				float ringd = length(q.xz) / s;
				float top = smoothstep(0.75, 0.95, ringd + (fbm(p * 2.0) - 0.5) * 0.3) * (1.0 - smoothstep(0.95, 1.05, ringd)) * smoothstep(-0.6, -0.9, n.y);
				lay(acc, rough, vec3(0.3, 0.21, 0.1), 0.6, max(m * 0.6, top * 0.8) * k.w);
			}
		} else if (kind == 4) {                            // a sigil painted on the floor, and on whatever stood on it
			vec2 v = q.xz / s;
			float r = length(v);
			float line = abs(r - 0.92);
			line = min(line, abs(r - 0.78));
			for (int j = 0; j < 5; j++) {
				float a0 = 6.2831853 * float(j) / 5.0 - 1.5707963;
				float a1 = 6.2831853 * float(j + 2) / 5.0 - 1.5707963;
				vec2 pa = vec2(cos(a0), sin(a0)) * 0.78;
				vec2 pb = vec2(cos(a1), sin(a1)) * 0.78;
				vec2 ab = pb - pa;
				float tt = clamp(dot(v - pa, ab) / dot(ab, ab), 0.0, 1.0);
				line = min(line, length(v - pa - ab * tt));
			}
			float brush = 0.035 + (noise(p * 4.0) - 0.5) * 0.02;
			float m = (1.0 - smoothstep(brush, brush + 0.012, line)) * smoothstep(0.4, 0.8, n.y) * (1.0 - smoothstep(0.0, 1.3, q.y));
			float drip = smoothstep(0.7, 0.95, noise(p * 9.0)) * 0.3;
			lay(acc, rough, vec3(0.32, 0.015, 0.01) * (1.0 - drip), 0.35, m * k.w);
		}
	}
}

void fragment() {
	vec3 p = CAMERA_POSITION_WORLD + mat3(INV_VIEW_MATRIX) * VERTEX;
	vec3 n = normalize(mat3(INV_VIEW_MATRIX) * NORMAL);
	vec2 uv0 = (p.xz - wear_origin) / wear_size;
	vec4 room = texture(wear_room, uv0);
	vec2 jit = (vec2(fbm(p * 0.55), fbm(p * 0.55 + vec3(19.0))) - 0.5) * 2.4 / wear_size;
	vec4 w = texture(wear_map, uv0 + jit);
	float fl = room.r;
	float ce = max(room.g, fl + 1.0);
	float h = p.y - fl;
	float hn = clamp(h / (ce - fl), 0.0, 1.0);
	float inside = step(-0.25, h) * step(p.y, ce + 0.6);
	float near = texture(wear_edge, uv0).r;
	w *= inside;
	vec4 acc = vec4(0.0);
	float rough = 0.9;
	vec3 emit = vec3(0.0);
	if (w.a > 0.01) decayed(acc, rough, w.a, p, n, h, hn);
	if (w.g > 0.01) flooded(acc, rough, w.g, p, n, h, p.y - room.b, room.b - fl);
	if (w.b > 0.01) overgrown(acc, rough, w.b, p, n, h, near);
	if (w.r > 0.01) burned(acc, rough, w.r, p, n, h, hn);
	marks(acc, rough, emit, p, n, ce);
	if (acc.a < 0.003 && dot(emit, emit) < 0.0001) {
		discard;
	}
	ALBEDO = acc.rgb / max(acc.a, 0.001);
	ALPHA = acc.a;
	ROUGHNESS = rough;
	METALLIC = 0.0;
	EMISSION = emit;
}
