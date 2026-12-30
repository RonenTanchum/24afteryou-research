// A 48-frame field attached to the brush. The same scalar drives two effects.
// Integer hashing and a 1/16-unit grid make an independent CPU check simple.
fn knot(col: u32, tick: u32, seed: u32) -> f32 {
    var n = seed + col * 747796405u + (tick % 6u) * 2891336453u;
    n = (n ^ (n >> 16u)) * 2246822519u;
    n = (n ^ (n >> 13u)) * 3266489917u;
    return f32((n ^ (n >> 16u)) >> 20u) / 2048.0 - 1.0;
}

fn wave(x: f32, frame: f32, seed: u32) -> f32 {
    let q = vec2f(floor(x), frame) / 8.0;
    let i = u32(floor(q.x));
    let t = u32(floor(q.y));
    let s = smoothstep(vec2f(0.0), vec2f(1.0), fract(q));
    let a = mix(knot(i,t,seed), knot(i+1u,t,seed), s.x);
    let b = mix(knot(i,t+1u,seed), knot(i+1u,t+1u,seed), s.x);
    return floor(32.0 * mix(a,b,s.y) + 0.5) / 16.0;
}

// The upper reserve is at row 1, or row 3 in the inset control.
// A positive source offset moves the opening towards the top of the mask.
fn limit(d: f32, mode: u32) -> f32 {
    if mode == 1u { return d * 0.5; }
    if mode == 2u { return min(d, d * 0.5); }
    if mode == 3u && d > 0.5 {
        let u = clamp((2.0 - d) / 1.5, 0.0, 1.0);
        return 1.0 - 0.5 * u * u * u;
    }
    if mode == 4u { return min(d, 1.0); }
    if mode == 5u { return min(d, 0.0); }
    if mode == 7u {
        // Join slopes 1 and 1/5 continuously, keeping the two-unit endpoint at 1.
        let bend = clamp(d - 0.625, 0.0, 0.25);
        return d - 1.6 * bend * bend - 0.8 * max(d - 0.875, 0.0);
    }
    return d;
}

fn effect(p: vec2f, color: vec4f, frame: f32, seed: f32, policy: f32) -> vec4f {
    let mode = u32(policy);
    var d = wave(p.x, frame, u32(seed));
    if seed == 0.0 {
        let r = clamp(min(frame - 4.0, 44.0 - frame) / 8.0, 0.0, 2.0);
        d = select(-r, r, p.x >= 40.0);
    }
    // The transition lies inside uninterrupted blue in this specific fixture.
    let t = select(smoothstep(4.0, 10.0, p.y), 0.0, mode == 1u);
    let offset = mix(limit(d, mode), d, t);
    return source(p + vec2f(0.0, offset));
}

fn reach(frame: f32, seed: f32, policy: f32) -> f32 {
    return 2.0;
}
