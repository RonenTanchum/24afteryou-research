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

// style 0: displacement. style 1: matte only. The mask belongs to the group.
fn effect(p: vec2f, color: vec4f, frame: f32, seed: f32, stepTest: f32,
          style: f32, gain: f32) -> vec4f {
    var d = wave(p.x, frame, u32(seed));
    if stepTest > 0.5 {
        d = select(-2.0, 2.0, p.x >= 40.0);
    }
    if style > 0.5 {
        return color * (1.0 - gain * (0.25 + d / 8.0));
    }
    return source(p + vec2f(0.0, d * gain));
}

fn reach(frame: f32, seed: f32, stepTest: f32, style: f32, gain: f32) -> f32 {
    return 2.0;
}
